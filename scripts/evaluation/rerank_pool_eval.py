"""Offline eval of the LLM rerank stage on literature sampled-pool protocols.

For every (case, pool-spec, seed) pool — drawn bit-identically to
``evaluate_sampled_pools_rankers`` (rng seed 1000+seed, targets first then
negatives, same call order) — the LLM reranker scores every pool candidate
from corpus item text in ONE call per pool, and we report HR@k / Recall@k /
NDCG@k next to the same-run itemknn / popularity / same_category rankers.

Scope knobs keep runtime sane: --specs (default the 5 uniform/catneg specs),
--seeds (default [0, 1] — pool composition depends on the seed, so the LLM arm
is only compared within the same seeds), --workers for parallel LLM calls,
--limit-requests for smoke runs, --candidate-cap (default = largest pool, i.e.
score every pool item; the agent runtime default is 50).

    PYTHONPATH=. LLM_BASE_URL=... LLM_API_KEY=... python scripts/evaluation/rerank_pool_eval.py \
        --requests experiments/agent_eval/campaigns/campaign_005/exp_5_*/run_1/requests.jsonl \
        --model gemini-2.5-flash-lite --workers 8
"""

from __future__ import annotations

import argparse
import json
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np

from package.agents.rerank import ItemTextLoader, LLMReranker
from package.api import build_llm_provider, LLMProviderError
from package.config.load_config import load_config
from package.config.resolve_bundle_paths import resolve_bundle_paths
from package.data.manifest import verify_tag_manifest
from package.data.mapping import load_mappings
from package.data.split import load_splits
from package.evaluation.protocols import ProtocolContext
from package.evaluation.protocols.context import (
    DEFAULT_KS,
    SAMPLED_POOL_SPECS,
)
from package.evaluation.protocols.evaluate import _target_cats
from package.evaluation.protocols.metrics import aggregate_seed_rows, metrics_from_positions
from package.evaluation.recommender.analysis.build_core_model import build_core_model
from package.evaluation.recommender.config import select_fit_target
from package.evaluation.recommender.experiment import next_experiment_dir, save_experiment
from package.evaluation.recommender.utils import sha256_file
from package.tools.scoring import BaselineScorer
from package.utils import ensure_utf8_stdout

from scripts.evaluation.pool_ranking_eval import (
    _rank_of,
    make_itemknn_positions,
    popularity_positions,
    same_category_positions,
)
DEFAULT_SPECS = ("pool10_uniform", "pool20_uniform", "pool100_uniform",
                 "pool10_catneg", "pool100_catneg")
DEFAULT_SEEDS = (0, 1)


def _load_rerank_cases(requests_path: Path, item2id: dict[str, int]) -> list[dict]:
    """_load_cases plus the fields the LLM prompt needs (text/kind/seed)."""
    cases = []
    with requests_path.open(encoding="utf-8") as stream:
        for line in stream:
            if not line.strip():
                continue
            row = json.loads(line)
            targets = [int(t) for t in row.get("targets", []) if int(t) in set(item2id.values())]
            if targets:
                cases.append({
                    "request_id": row["request_id"],
                    "user_idx": int(row["user_idx"]),
                    "targets": targets,
                    "text": row.get("text") or "",
                    "kind": row.get("kind") or "unknown",
                    "seed_item_id": row.get("seed_item_id"),
                })
    return cases


def _draw_pools(ctx: ProtocolContext, cases: list[dict], spec_names: list[str],
                seeds: list[int]) -> list[dict]:
    """Precompute every (spec, seed, case) pool with the canonical draw order."""
    spec_map = {name: (size, variant) for name, size, variant in SAMPLED_POOL_SPECS}
    target_cats = _target_cats(ctx, cases)
    jobs: list[dict] = []
    for spec_name in spec_names:
        pool_size, variant = spec_map[spec_name]
        for seed in seeds:
            rng = np.random.default_rng(1000 + seed)
            for c in cases:
                targets = [int(t) for t in c["targets"]]
                m = len(targets)
                u_hist = ctx.history_items(int(c["user_idx"]))
                exclude = u_hist | set(targets)
                n_neg = max(0, pool_size - m)
                if variant == "catneg":
                    neg = ctx.draw_catneg(targets, target_cats, n_neg, rng, exclude)
                elif variant == "popneg":
                    neg = ctx.draw_popneg(n_neg, rng, exclude=exclude)
                else:
                    neg = ctx.draw_uniform(n_neg, rng, exclude=exclude)
                pool = np.concatenate([np.array(targets, dtype=np.int64), neg])
                rng.permutation(len(pool))  # keep the rng stream identical to evaluate_sampled_pools
                jobs.append({"spec": spec_name, "seed": seed, "case": c, "pool": pool})
    return jobs


def _user_context(ctx: ProtocolContext, loader: ItemTextLoader, user_idx: int,
                  max_items: int = 10) -> str | None:
    """Recent fit-history item titles as rerank user context (causal, pre-as_of)."""
    hist = ctx._hist.get(int(user_idx), [])  # (timestamp, item_idx) sorted by ts
    recent = [it for _, it in hist[-max_items:]]
    if not recent:
        return None
    names = [ctx.id2name.get(int(i)) for i in recent]
    names = [n for n in names if n]
    if not names:
        return None
    meta = loader.get_many(names)
    lines = []
    for n in names:
        title = (meta.get(n) or {}).get("title") or n
        lines.append(f"- {str(title).replace(chr(10), ' ')[:120]}")
    return "\n".join(lines)


def _assemble_candidates(ctx: ProtocolContext, loader: ItemTextLoader, pool: np.ndarray,
                         prior_scores: np.ndarray) -> list[dict[str, Any]]:
    """Pool -> candidate dicts sorted by (-prior_score, item_id): input-order-free."""
    names = [ctx.id2name.get(int(i)) for i in pool]
    names = [n if n is not None else str(int(i)) for n, i in zip(names, pool)]
    meta = loader.get_many(names)
    cands = []
    for pos, iid in enumerate(names):
        m = dict(meta.get(iid) or {})
        m.pop("item_id", None)
        cands.append({
            "item_id": iid,
            "prior_score": float(prior_scores[pos]),
            **{k: v for k, v in m.items() if v is not None},
        })
    cands.sort(key=lambda c: (-(c.get("prior_score") or 0.0), str(c["item_id"])))
    return cands


class _ThreadReranker:
    """One LLMReranker per worker thread (stats/last_usage are per-instance)."""

    def __init__(self, llm_cfg: dict[str, Any], model: str | None,
                 candidate_cap: int, features_chars: int, max_tokens: int) -> None:
        self._llm_cfg = llm_cfg
        self._model = model
        self._cap = candidate_cap
        self._features_chars = features_chars
        self._max_tokens = max_tokens
        self._local = threading.local()

    def _get(self) -> LLMReranker:
        r = getattr(self._local, "reranker", None)
        if r is None:
            cfg = dict(self._llm_cfg)
            if self._model:
                cfg["model"] = self._model
            llm = build_llm_provider(cfg)
            r = LLMReranker(
                llm, candidate_cap=self._cap, features_chars=self._features_chars,
                max_tokens=self._max_tokens, model=self._model,
            )
            self._local.reranker = r
        return r

def _positions_from_llm_order(pool: np.ndarray, ranked: list[dict[str, Any]],
                              targets: list[int], ctx: ProtocolContext) -> list[int]:
    order_ids = [str(c.get("item_id")) for c in ranked]
    rank_of_id = {iid: r for r, iid in enumerate(order_ids)}
    pos = []
    for t in targets:
        iid = ctx.id2name.get(int(t))
        pos.append(rank_of_id.get(iid, len(pool)) if iid is not None else len(pool))
    return pos


def main() -> None:
    ensure_utf8_stdout()
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--requests", type=Path, required=True,
                    help="requests.jsonl with request_id/user_idx/targets/text/kind")
    ap.add_argument("--eval-on", choices=["validation", "test"], default="validation")
    ap.add_argument("--domain", action="append",
                    help="Domain của bundle dữ liệu (lặp lại). Mặc định: tất cả -> multi_domain")
    ap.add_argument("--tag", help="Explicit existing bundle; does not bypass manifest validation")
    ap.add_argument("--specs", nargs="+", default=list(DEFAULT_SPECS),
                    choices=[n for n, _, _ in SAMPLED_POOL_SPECS],
                    help="Sampled-pool specs to evaluate (default: 5 uniform/catneg specs)")
    ap.add_argument("--seeds", type=int, nargs="+", default=list(DEFAULT_SEEDS),
                    help="Pool-draw seeds; the LLM arm is only compared within these seeds")
    ap.add_argument("--ks", type=int, nargs="+", default=list(DEFAULT_KS))
    ap.add_argument("--model", default=None,
                    help="LLM model override (default: agent/llm.yaml model). "
                         "Use a cheap capable model, e.g. gemini-2.5-flash-lite")
    ap.add_argument("--candidate-cap", type=int, default=100,
                    help="Max candidates per rerank call (default 100 = whole pool)")
    ap.add_argument("--features-chars", type=int, default=200)
    ap.add_argument("--max-tokens", type=int, default=4000)
    ap.add_argument("--workers", type=int, default=8, help="Parallel LLM calls")
    ap.add_argument("--limit-requests", type=int, default=None,
                    help="Smoke-run cap on cases")
    ap.add_argument("--user-history-items", type=int, default=10,
                    help="Max recent purchase titles shown as user context")
    ap.add_argument("--output", type=Path, help="Explicit output dir (default: experiments/rerank_eval/exp_N)")
    args = ap.parse_args()

    t_start = time.time()
    data_paths = resolve_bundle_paths(tag=args.tag, domains=args.domain)
    tag_manifest = verify_tag_manifest(data_paths, domains=args.domain or None)
    if tag_manifest["warnings"]:
        print(f"Manifest warnings: {tag_manifest['warnings']}", flush=True)

    train, val, test = load_splits(data_paths.splits_dir, ("user_idx", "item_idx", "timestamp"))
    fit_df, target_df = select_fit_target(train, val, test, args.eval_on)
    as_of = int(target_df["timestamp"].min())

    user2id, item2id = load_mappings(data_paths.mapped_dir)
    valid = set(item2id.values())
    cases = _load_rerank_cases(args.requests, item2id)
    if args.limit_requests:
        cases = cases[: args.limit_requests]
    users = {c["user_idx"] for c in cases}
    print(f"cases: {len(cases)} requests, {sum(len(c['targets']) for c in cases)} targets, "
          f"{len(users)} users, as_of={as_of}", flush=True)

    ctx = ProtocolContext(
        item2id=item2id, corpus_db=data_paths.corpus_path,
        fit_df=fit_df, as_of=as_of, users=users,
    )
    ctx.warm()
    print(f"universe: {ctx.universe_size:,} visible items ({ctx.num_items:,} mapped)", flush=True)

    # ---- deterministic rankers (same-run comparison arms) ----------------- #
    baselines_cfg = load_config("eval/baselines")["baselines"]
    knn_k = int(baselines_cfg["item_knn"]["k"])
    t0 = time.perf_counter()
    knn = build_core_model(data_paths, args.eval_on, knn_k, fit_df, user2id, item2id)
    scorer = BaselineScorer(knn)
    print(f"itemknn scorer: {scorer.name} (k={knn_k}, built in {time.perf_counter() - t0:.1f}s)", flush=True)
    itemknn_fn = make_itemknn_positions(scorer)

    # ---- pools (bit-identical draws) -------------------------------------- #
    jobs = _draw_pools(ctx, cases, list(args.specs), list(args.seeds))
    print(f"pools: {len(jobs)} = {len(cases)} cases x {len(args.specs)} specs x {len(args.seeds)} seeds", flush=True)

    # ---- item text + per-case user context -------------------------------- #
    loader = ItemTextLoader(data_paths.corpus_path)
    user_ctx_cache: dict[int, str | None] = {}

    def user_ctx(user_idx: int) -> str | None:
        if user_idx not in user_ctx_cache:
            user_ctx_cache[user_idx] = _user_context(ctx, loader, user_idx, args.user_history_items)
        return user_ctx_cache[user_idx]

    # ---- assemble LLM jobs ------------------------------------------------- #
    llm_jobs: list[dict[str, Any]] = []
    for job in jobs:
        pool = job["pool"]
        scores = np.asarray(scorer.score(int(job["case"]["user_idx"]), np.asarray(pool, dtype=np.int64)),
                            dtype=np.float64)
        cands = _assemble_candidates(ctx, loader, pool, scores)[: args.candidate_cap]
        llm_jobs.append({**job, "candidates": cands, "prior_scores": scores})
    print(f"llm jobs assembled ({sum(len(j['candidates']) for j in llm_jobs)} candidate rows)", flush=True)

    # ---- LLM arm (parallel) ------------------------------------------------ #
    llm_cfg = load_config("agent/llm")
    thread_reranker = _ThreadReranker(
        llm_cfg, model=args.model,
        candidate_cap=args.candidate_cap,
        features_chars=args.features_chars,
        max_tokens=args.max_tokens,
    )

    def run_llm(job: dict[str, Any]) -> dict[str, Any]:
        c = job["case"]
        request_context = {
            "request_text": c["text"], "kind": c["kind"],
            "user_context": user_ctx(int(c["user_idx"])),
            "seed_item_id": c.get("seed_item_id"),
        }
        rer = thread_reranker._get()
        before = dict(rer.stats)
        try:
            ranked = rer.rerank(request_context, job["candidates"])
            positions = _positions_from_llm_order(job["pool"], ranked, c["targets"], ctx)
            return {"positions": positions, "error": None,
                    "usage": dict(rer.last_usage),
                    "stats_delta": {k: rer.stats.get(k, 0) - before.get(k, 0)
                                    for k in rer.stats}}
        except Exception as exc:  # noqa: BLE001 — record and degrade to prior order
            # fallback: itemknn ordering for this pool (documented degradation)
            pos = itemknn_fn(ctx, c, job["pool"])
            return {"positions": [int(p) for p in pos], "error": f"{type(exc).__name__}: {exc}",
                    "usage": dict(rer.last_usage),
                    "stats_delta": {k: rer.stats.get(k, 0) - before.get(k, 0)
                                    for k in rer.stats}}

    results_llm: dict[int, dict[str, Any]] = {}
    done = 0
    with ThreadPoolExecutor(max_workers=args.workers) as pool_exec:
        for idx, res in enumerate(pool_exec.map(run_llm, llm_jobs)):
            results_llm[idx] = res
            done += 1
            if done % 100 == 0 or done == len(llm_jobs):
                print(f"  llm rerank {done}/{len(llm_jobs)}", flush=True)

    # ---- aggregate metrics -------------------------------------------------- #
    ranker_names = ("llm_rerank", "itemknn", "popularity", "same_category")
    llm_failures = 0
    llm_calls = 0
    prompt_tokens = 0
    completion_tokens = 0
    stat_totals: dict[str, int] = {}
    format_counts: dict[str, int] = {}
    rerank_seconds = 0.0
    llm_error_kinds: dict[str, int] = {}

    # deterministic arms (cheap), computed once per pool
    det_positions: dict[int, dict[str, list[int]]] = {}
    for job_idx, job in enumerate(jobs):
        c, pool = job["case"], job["pool"]
        det_positions[job_idx] = {
            "itemknn": [int(p) for p in itemknn_fn(ctx, c, pool)],
            "popularity": [int(p) for p in popularity_positions(ctx, c, pool)],
            "same_category": [int(p) for p in same_category_positions(ctx, c, pool)],
        }

    # per (spec, ranker): seed -> [per-request metric rows] for aggregate_seed_rows
    per_seed_rows: dict[str, dict[str, dict[int, list]]] = {
        spec: {r: {} for r in ranker_names} for spec in args.specs
    }
    for job_idx, job in enumerate(jobs):
        c, pool = job["case"], job["pool"]
        ks_eff = tuple(k for k in args.ks if k <= len(pool))
        spec, seed = job["spec"], job["seed"]
        llm_res = results_llm[job_idx]
        if llm_res["error"]:
            llm_failures += 1
            kind = llm_res["error"].split(":", 1)[0]
            llm_error_kinds[kind] = llm_error_kinds.get(kind, 0) + 1
        llm_calls += 1
        u = llm_res.get("usage") or {}
        prompt_tokens += int(u.get("prompt_tokens") or 0)
        completion_tokens += int(u.get("completion_tokens") or 0)
        rerank_seconds += float(u.get("rerank_seconds") or 0.0)
        fmt = u.get("format")
        if fmt:
            format_counts[fmt] = format_counts.get(fmt, 0) + 1
        for k, v in (llm_res.get("stats_delta") or {}).items():
            stat_totals[k] = stat_totals.get(k, 0) + int(v)
        positions = {
            "llm_rerank": llm_res["positions"],
            **det_positions[job_idx],
        }
        for rname, pos in positions.items():
            per_seed_rows[spec][rname].setdefault(seed, []).append(
                metrics_from_positions(pos, ks_eff)
            )

    results: dict[str, dict[str, Any]] = {}
    for spec in args.specs:
        results[spec] = {
            rname: aggregate_seed_rows([per_seed_rows[spec][rname][s] for s in sorted(per_seed_rows[spec][rname])])
            for rname in ranker_names
        }

    cost = {
        "llm_calls": llm_calls,
        "llm_failures": llm_failures,
        "failure_rate": llm_failures / llm_calls if llm_calls else 0.0,
        "llm_error_kinds": llm_error_kinds,
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "total_tokens": prompt_tokens + completion_tokens,
        "tokens_per_call": (prompt_tokens + completion_tokens) / llm_calls if llm_calls else 0.0,
        "rerank_seconds_total": round(rerank_seconds, 1),
        "format_usage": format_counts,
        "reranker_stats": stat_totals,
        "model": args.model or load_config("agent/llm").get("model"),
    }

    meta = {
        "as_of": as_of,
        "eval_on": args.eval_on,
        "seeds": args.seeds,
        "ks": args.ks,
        "specs": args.specs,
        "n_requests": len(cases),
        "n_targets": sum(len(c["targets"]) for c in cases),
        "universe_size": ctx.universe_size,
        "fit_rows": int(len(fit_df)),
        "history_excluded": True,
        "std_semantics": "std across seeds (per-seed request-level mean)",
        "seed_note": "pool composition depends on seed; LLM arm only compared within seeds [0,1]",
        "candidate_cap": args.candidate_cap,
        "features_chars": args.features_chars,
        "user_history_items": args.user_history_items,
        "llm_cost": cost,
        "item_text_columns": "schema-tolerant: title/store/price/ratings/main_category always; brand/features/release_date/description when present (v3)",
        "candidate_order": "sorted by (-itemknn prior_score, item_id) before the LLM call; unscored candidates keep that order at the tail",
        "failure_policy": "failed LLM call -> itemknn ordering for that pool (counted in llm_failures)",
        "requests_file": str(args.requests),
        "requests_sha256": sha256_file(args.requests),
    }
    payload = {"meta": meta, "protocols": results}

    out_dir = args.output or next_experiment_dir(data_paths.output_dir("rerank_eval"))
    exp_dir = save_experiment(
        out_dir,
        config={
            "requests": str(args.requests),
            "eval_on": args.eval_on,
            "tag": data_paths.tag,
            "specs": args.specs,
            "seeds": args.seeds,
            "ks": args.ks,
            "model": cost["model"],
            "candidate_cap": args.candidate_cap,
            "features_chars": args.features_chars,
            "workers": args.workers,
            "rankers": list(ranker_names),
        },
        metrics=payload,
        seed=int(args.seeds[0]) if args.seeds else 0,
        dataset_info={
            "tag": data_paths.tag,
            "eval_on": args.eval_on,
            "corpus_path": str(data_paths.corpus_path),
        },
        runtime_seconds=time.time() - t_start,
        notes="LLM rerank stage eval on sampled-pool protocols: one LLM call per (case,pool,spec,seed) scores candidates from corpus item text; HR/Recall/NDCG@k vs same-run itemknn/popularity/same_category. Pool draws identical to protocol_eval sampled pools.",
        exist_ok=args.output is not None,
    )
    print(f"\nsaved -> {exp_dir}")

    for pname in args.specs:
        print(f"\n== {pname} ==")
        for rname, mets in results[pname].items():
            line = f"  {rname:14s}"
            for k in ("HR@1", "HR@3", "HR@5", "HR@10", "HR@20", "Recall@10", "NDCG@10"):
                if k in mets:
                    line += f" {k}={mets[k]['mean']:.4f}±{mets[k]['std']:.4f}"
            print(line)
    print(f"\ncost: {json.dumps(cost, indent=2)}")


if __name__ == "__main__":
    main()
