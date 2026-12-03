"""Pool-ranking evaluation: score OUR ranker under literature sampled-pool protocols.

For every sampled pool (target set + N-1 negatives, drawn with the same seeds
and call order as ``evaluate_sampled_pools`` in protocol_eval.py) our offline
rankers score every pool item and we report HR@k / Recall@k / NDCG@k — the
literature-comparable "comparison" column alongside the full-catalog primary
protocol and the exp_003 baseline references.

Rankers (all offline, no LLM):
  popularity    fit-split interaction count per item (same signal as the
                popularity baseline; included so every spec has the floor)
  same_category user's majority leaf category over fit history, then popularity
                (same signal as the same_category baseline)
  itemknn       the agent's RankTool scorer: BaselineScorer over the ItemKNN
                model built exactly as run_agent_eval builds it
                (build_core_model: train-core similarity + full pre-target
                user history; scorer mode "baseline" per configs/agent/scoring)
  agent_planner the agent's actual final recommendation list from a
                trajectories.jsonl (--trajectories), restricted to pool
                membership; misses rank at len(pool). Coverage stats are
                reported alongside.

    PYTHONPATH=. python scripts/evaluation/pool_ranking_eval.py \
        --requests experiments/agent_eval/campaigns/campaign_005/exp_5_*/run_1/requests.jsonl \
        --trajectories experiments/agent_eval/campaigns/campaign_005/exp_5_*/run_1/trajectories.jsonl
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path
from typing import Any

import numpy as np

from package.config.load_config import load_config
from package.config.resolve_bundle_paths import resolve_bundle_paths
from package.data.manifest import verify_tag_manifest
from package.data.mapping import load_mappings
from package.data.split import load_splits
from package.evaluation.protocols import ProtocolContext
from package.evaluation.protocols.context import DEFAULT_KS, DEFAULT_SEEDS, SAMPLED_POOL_SPECS
from package.evaluation.protocols.evaluate import evaluate_sampled_pools_rankers
from package.evaluation.recommender.analysis.build_core_model import build_core_model
from package.evaluation.recommender.config import select_fit_target
from package.evaluation.recommender.experiment import next_experiment_dir, save_experiment
from package.evaluation.recommender.utils import sha256_file
from package.tools.scoring import BaselineScorer
from package.utils import ensure_utf8_stdout

from scripts.evaluation.protocol_eval import _load_cases

RankerFn = Any  # fn(ctx, case, pool) -> positions (0-based ranks of case["targets"])


def _rank_of(pool: np.ndarray, order) -> dict[int, int]:
    """item_idx -> 0-based rank for a best-first ordering of pool positions."""
    return {int(pool[pos]): r for r, pos in enumerate(order)}


def popularity_positions(ctx: ProtocolContext, case: dict, pool: np.ndarray) -> list[int]:
    pop = ctx.popularity_vector
    order = sorted(
        range(len(pool)),
        key=lambda i: (-int(pop[int(pool[i])]), int(pool[i])),
    )
    rank_of = _rank_of(pool, order)
    return [rank_of[int(t)] for t in case["targets"]]


def same_category_positions(ctx: ProtocolContext, case: dict, pool: np.ndarray) -> list[int]:
    C = ctx.user_leaf_cat(int(case["user_idx"]))
    order = sorted(
        range(len(pool)),
        key=lambda i: (
            0 if C is not None and ctx.cat_of_idx(int(pool[i])) == C else 1,
            -ctx.popularity(int(pool[i])),
            int(pool[i]),
        ),
    )
    rank_of = _rank_of(pool, order)
    return [rank_of[int(t)] for t in case["targets"]]


def make_itemknn_positions(scorer: BaselineScorer) -> RankerFn:
    def itemknn_positions(ctx: ProtocolContext, case: dict, pool: np.ndarray) -> list[int]:
        # RankTool contract: one score per candidate. Ties are broken by item_idx
        # (deterministic, input-order-free) instead of RankTool's stable input
        # order, which would favour targets since they lead the pool.
        scores = np.asarray(
            scorer.score(int(case["user_idx"]), np.asarray(pool, dtype=np.int64)),
            dtype=np.float64,
        )
        order = np.lexsort((pool, -scores)).tolist()
        rank_of = _rank_of(pool, order)
        return [rank_of[int(t)] for t in case["targets"]]

    return itemknn_positions


def make_trajectory_positions(recs: dict[str, list[int]]) -> RankerFn:
    def trajectory_positions(ctx: ProtocolContext, case: dict, pool: np.ndarray) -> list[int]:
        rec_idxs = recs.get(case.get("request_id"), [])
        pool_set = {int(x) for x in pool}
        rec_in_pool = [i for i in rec_idxs if i in pool_set]
        rank_of = {it: r for r, it in enumerate(rec_in_pool)}
        miss = len(pool)
        return [rank_of.get(int(t), miss) for t in case["targets"]]

    return trajectory_positions


def _load_recommendations(trajectories_path: Path, item2id: dict[str, int]) -> dict[str, list[int]]:
    """request_id -> ordered unique item_idx list from trajectory `recommended`."""
    recs: dict[str, list[int]] = {}
    with trajectories_path.open(encoding="utf-8") as stream:
        for line in stream:
            if not line.strip():
                continue
            row = json.loads(line)
            rid = row.get("request_id")
            if rid is None:
                continue
            idxs = [item2id[i] for i in (row.get("recommended") or []) if i in item2id]
            recs[str(rid)] = list(dict.fromkeys(int(i) for i in idxs))
    return recs


def _trajectory_coverage(cases: list[dict], recs: dict[str, list[int]]) -> dict[str, float]:
    n_rec = sum(1 for c in cases if recs.get(c["request_id"]))
    req_cov = sum(
        1 for c in cases
        if any(int(t) in set(recs.get(c["request_id"], [])) for t in c["targets"])
    )
    tgt_total = sum(len(c["targets"]) for c in cases)
    tgt_cov = sum(
        sum(1 for t in c["targets"] if int(t) in set(recs.get(c["request_id"], [])))
        for c in cases
    )
    return {
        "n_requests_with_recommendations": float(n_rec),
        "request_coverage_any_target": req_cov / len(cases) if cases else 0.0,
        "target_coverage_in_list": tgt_cov / tgt_total if tgt_total else 0.0,
    }


def _pool_coverage_from_sink(
    sink: dict[str, list], ranker: str, pool_sizes: dict[str, int]
) -> dict[str, dict[str, float]]:
    """Per-spec mean±std (across seeds) of P(>=1 target ranked inside the pool)."""
    entries = sink.get(ranker, [])
    by_spec_seed: dict[tuple[str, int], list[float]] = {}
    for spec, seed, pos in entries:
        p_len = pool_sizes[spec]
        by_spec_seed.setdefault((spec, seed), []).append(
            1.0 if any(p < p_len for p in pos) else 0.0
        )
    seeds = sorted({seed for _, seed in by_spec_seed})
    out: dict[str, dict[str, float]] = {}
    for spec in {spec for spec, _ in by_spec_seed}:
        seed_means = [
            float(np.mean(by_spec_seed[(spec, s)])) for s in seeds if (spec, s) in by_spec_seed
        ]
        out[spec] = {"mean": float(np.mean(seed_means)), "std": float(np.std(seed_means))}
    return out


def main() -> None:
    ensure_utf8_stdout()
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--requests", type=Path, required=True,
                    help="requests.jsonl with request_id/user_idx/targets (item_idx)")
    ap.add_argument("--trajectories", type=Path, default=None,
                    help="trajectories.jsonl with per-request `recommended` item_id lists")
    ap.add_argument("--eval-on", choices=["validation", "test"], default="validation")
    ap.add_argument("--domain", action="append",
                    help="Domain của bundle dữ liệu (lặp lại). Mặc định: tất cả -> multi_domain")
    ap.add_argument("--tag", help="Explicit existing bundle; does not bypass manifest validation")
    ap.add_argument("--seeds", type=int, nargs="+", default=list(DEFAULT_SEEDS))
    ap.add_argument("--ks", type=int, nargs="+", default=list(DEFAULT_KS))
    ap.add_argument("--output", type=Path, help="Explicit output dir (default: experiments/protocol_eval/exp_N)")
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
    cases = _load_cases(args.requests, item2id)
    users = {c["user_idx"] for c in cases}
    print(f"cases: {len(cases)} requests, {sum(len(c['targets']) for c in cases)} targets, "
          f"{len(users)} users, as_of={as_of}", flush=True)

    ctx = ProtocolContext(
        item2id=item2id,
        corpus_db=data_paths.corpus_path,
        fit_df=fit_df,
        as_of=as_of,
        users=users,
    )
    print(f"universe: {ctx.universe_size:,} visible items "
          f"({ctx.num_items:,} mapped)", flush=True)

    # ---- OUR rankers ----------------------------------------------------- #
    rankers: dict[str, RankerFn] = {
        "popularity": popularity_positions,
        "same_category": same_category_positions,
    }
    scorer_provenance: dict[str, Any] = {"mode": "unavailable"}
    try:
        baselines_cfg = load_config("eval/baselines")["baselines"]
        knn_k = int(baselines_cfg["item_knn"]["k"])
        t0 = time.perf_counter()
        knn = build_core_model(data_paths, args.eval_on, knn_k, fit_df, user2id, item2id)
        if knn is None:
            raise RuntimeError("build_core_model returned None (legacy tag without train_core)")
        scorer = BaselineScorer(knn)
        scorer_provenance = {
            "mode": "baseline",
            "name": scorer.name,
            "knn_k": knn_k,
            "popularity_weight": scorer.popularity_weight,
            "artifact_status": getattr(knn, "_evaluation_artifact_status", None),
            "cf_provenance": getattr(knn, "_evaluation_fit_provenance", None),
            "build_seconds": round(time.perf_counter() - t0, 2),
        }
        print(f"itemknn scorer: {scorer.name} (k={knn_k}, "
              f"{scorer_provenance['artifact_status']}, "
              f"built in {scorer_provenance['build_seconds']}s)", flush=True)
        rankers["itemknn"] = make_itemknn_positions(scorer)
    except Exception as exc:  # noqa: BLE001 — report and continue without CF arm
        print(f"itemknn scorer unavailable ({type(exc).__name__}: {exc}); skipping", flush=True)

    trajectory_coverage = None
    if args.trajectories is not None:
        recs = _load_recommendations(args.trajectories, item2id)
        trajectory_coverage = _trajectory_coverage(cases, recs)
        print(f"agent trajectory: {trajectory_coverage['n_requests_with_recommendations']:.0f}/"
              f"{len(cases)} requests have recommendations; "
              f"request_coverage={trajectory_coverage['request_coverage_any_target']:.4f} "
              f"target_coverage={trajectory_coverage['target_coverage_in_list']:.4f}", flush=True)
        rankers["agent_planner"] = make_trajectory_positions(recs)

    positions_sink: dict[str, list] = {}
    results = evaluate_sampled_pools_rankers(
        ctx, cases, rankers,
        seeds=args.seeds, ks=args.ks,
        positions_sink=positions_sink,
    )
    pool_sizes = {name: int(size) for name, size, _ in SAMPLED_POOL_SPECS}
    if "agent_planner" in rankers:
        cov_all = _pool_coverage_from_sink(positions_sink, "agent_planner", pool_sizes)
        for spec in results:
            if "agent_planner" in results[spec] and spec in cov_all:
                results[spec]["agent_planner"]["pool_coverage"] = cov_all[spec]
    print("ranker eval done", flush=True)

    meta = {
        "as_of": as_of,
        "eval_on": args.eval_on,
        "seeds": args.seeds,
        "ks": args.ks,
        "n_requests": len(cases),
        "n_targets": sum(len(c["targets"]) for c in cases),
        "universe_size": ctx.universe_size,
        "fit_rows": int(len(fit_df)),
        "history_excluded": True,
        "std_semantics": "std across seeds (per-seed request-level mean)",
        "rankers": sorted(rankers),
        "scorer": scorer_provenance,
        "trajectory_coverage": trajectory_coverage,
        "pool_draws": "identical to evaluate_sampled_pools (rng seed 1000+seed, targets first then negatives)",
        "tie_break": "score desc, item_idx asc (input-order-free; RankTool uses stable input order)",
        "miss_position": "len(pool) for trajectory ranker; full ordering for score rankers",
        "requests_file": str(args.requests),
        "requests_sha256": sha256_file(args.requests),
        "trajectories_file": str(args.trajectories) if args.trajectories else None,
        "trajectories_sha256": sha256_file(args.trajectories) if args.trajectories else None,
    }
    payload = {"meta": meta, "protocols": results}

    out_dir = args.output or next_experiment_dir(
        data_paths.output_dir("protocol_eval")
    )
    exp_dir = save_experiment(
        out_dir,
        config={
            "requests": str(args.requests),
            "trajectories": str(args.trajectories) if args.trajectories else None,
            "eval_on": args.eval_on,
            "tag": data_paths.tag,
            "seeds": args.seeds,
            "ks": args.ks,
            "rankers": sorted(rankers),
            "scorer": scorer_provenance,
        },
        metrics=payload,
        seed=int(args.seeds[0]) if args.seeds else 0,
        dataset_info={
            "tag": data_paths.tag,
            "eval_on": args.eval_on,
            "corpus_path": str(data_paths.corpus_path),
        },
        runtime_seconds=time.time() - t_start,
        notes="Literature sampled-pool ranking eval: our offline rankers (popularity, same_category, itemknn RankTool scorer, agent trajectory) score every pool item; HR/Recall/NDCG@k mean±std across seeds, same pool draws as protocol_eval baselines.",
        exist_ok=args.output is not None,
    )
    print(f"\nsaved -> {exp_dir}")

    for pname, prot in results.items():
        print(f"\n== {pname} ==")
        for rname, mets in prot.items():
            line = f"  {rname:16s}"
            for k in ("HR@1", "HR@10", "Recall@10", "NDCG@10"):
                if k in mets:
                    line += f" {k}={mets[k]['mean']:.4f}±{mets[k]['std']:.4f}"
            if "pool_coverage" in mets:
                line += f" pool_cov={mets['pool_coverage']['mean']:.4f}"
            print(line)


if __name__ == "__main__":
    main()
