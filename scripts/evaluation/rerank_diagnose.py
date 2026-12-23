"""Diagnostic: WHY does llm_rerank lose to itemknn/popularity on sampled pools?

Re-runs a small slice of pool100_uniform (seed 0) pools through the exact
same machinery as rerank_pool_eval.py, but dumps per-candidate detail:
LLM score + rationale, prior_score (itemknn), real popularity
(rating_number + fit-count), and where the held-out target landed under
each ranker. Output: investigations/rerank_diagnose/pools.jsonl

    PYTHONPATH=. python scripts/evaluation/rerank_diagnose.py --n-cases 48
"""

from __future__ import annotations

import argparse
import json
import threading
import time
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np

from package.agents.rerank import ItemTextLoader, LLMReranker
from package.agents.rerank.llm_reranker import _extract_json_object
from package.api import LLMMessage, build_llm_provider
from package.config.get_data_paths import get_data_paths
from package.config.load_config import load_config
from package.config.resolve_bundle_paths import resolve_bundle_paths
from package.data.manifest import verify_tag_manifest
from package.data.mapping import load_mappings
from package.data.split import load_splits
from package.evaluation.protocols import ProtocolContext
from package.evaluation.recommender.analysis.build_core_model import build_core_model
from package.evaluation.recommender.config import select_fit_target
from package.tools.scoring import BaselineScorer
from package.utils import ensure_utf8_stdout

from scripts.evaluation.pool_ranking_eval import (
    make_itemknn_positions,
    popularity_positions,
)
from scripts.evaluation.rerank_pool_eval import (
    _assemble_candidates,
    _draw_pools,
    _load_rerank_cases,
    _user_context,
)


# --------------------------------------------------------------------------- #
# Listwise variant — fixes the three interface failure modes found in v2:
#   1. pointwise score compression  -> forced best-first ranking (no 0-1 scale)
#   2. opaque seed ASIN             -> seed item resolved to title/brand/cat
#   3. popularity invisible         -> rating_number rendered per candidate
#   4. prior_score ignored (-0.45)  -> reframed as "collaborative prior"
# --------------------------------------------------------------------------- #


def _line_v2(cand: dict, features_chars: int) -> str:
    parts = [f"Item {cand.get('item_id')}:"]
    parts.append(_truncate(cand.get("title"), 160) or "(no title)")
    for key, label in (("brand", "brand"), ("store", "store"),
                       ("main_category", "category"), ("domain", "domain")):
        val = cand.get(key)
        if val:
            parts.append(f"{label}={_truncate(val, 60)}")
    if cand.get("price") is not None:
        parts.append(f"price={cand.get('price')}")
    if cand.get("average_rating") is not None:
        parts.append(f"rating={cand.get('average_rating')}")
    if cand.get("rating_number") is not None:
        parts.append(f"reviews={cand.get('rating_number')}")
    prior = cand.get("prior_score")
    if prior is not None:
        parts.append(f"collaborative_prior={prior}")
    features = cand.get("features") or cand.get("description")
    if features:
        parts.append(f"features={_truncate(features, features_chars)}")
    also_bought = cand.get("also_bought")
    if also_bought:
        parts.append(f"also_bought={_truncate(also_bought, 200)}")
    return " | ".join(parts)


def _truncate(text, limit: int) -> str:
    s = " ".join(str(text).split()) if text is not None else ""
    return s if len(s) <= limit else s[: limit - 1].rstrip() + "…"


class ListwiseReranker(LLMReranker):
    """Same provider/limits as LLMReranker but listwise output + fixed prompt."""

    def _system_prompt(self) -> str:
        return (
            "You are the final ranking stage of a recommender system. "
            "Rank ALL candidate items from BEST to WORST match for what this "
            "specific user is likely to want next.\n"
            "Evidence available per item: title, brand, store, category, "
            "price, average rating, review count (popularity proxy), a "
            "collaborative_prior score (strong signal from aggregate user "
            "behavior — trust it unless item text clearly contradicts it), "
            "and product features.\n"
            "Judge by likely user choice, not just textual similarity: "
            "popular, well-matched items should outrank niche or merely "
            "topical items.\n"
            'Respond with ONLY a JSON object: {"ranking": ["<item_id>", ...]} '
            "containing EVERY candidate item_id exactly once, best first."
        )


class ListwiseItemMemReranker(ListwiseReranker):
    """Listwise + candidate-side itemknn neighbors rendered as text.

    Each candidate gets `also_bought=` — titles of its top fit-split itemknn
    neighbors ("users who bought this also bought…"). Needs zero user
    history, so it tests whether CF signal translated to *item-side* text
    helps where user-side memory is starved.
    """

    def _system_prompt(self) -> str:
        base = super()._system_prompt()
        return base.replace(
            "and product features.",
            "product features, and also_bought (titles of items frequently "
            "co-purchased with this item — a collaborative signal computed "
            "from other users' behavior, not this user's).",
        )

    def build_messages(self, request_context, candidates):
        ctx_lines = [f"Request kind: {request_context.get('kind') or 'unknown'}"]
        text = request_context.get("request_text") or request_context.get("text") or ""
        ctx_lines.append(f"User request: {text}")
        user_ctx = request_context.get("user_context")
        if user_ctx:
            ctx_lines.append("User context (recent purchases/interactions):")
            ctx_lines.append(str(user_ctx))
        profile = request_context.get("user_profile")
        if profile:
            ctx_lines.append("User preference profile (aggregated from purchase history):")
            ctx_lines.append(str(profile))
        seed = request_context.get("seed_details")
        if seed:
            ctx_lines.append(f"Reference item the user mentioned: {seed}")
        lines = [_line_v2(c, self.features_chars) for c in candidates]
        user = "\n".join(ctx_lines) + "\n\nCandidates:\n" + "\n".join(lines)
        return [
            LLMMessage(role="system", content=self._system_prompt()),
            LLMMessage(role="user", content=user),
        ]

    def rerank(self, request_context, candidates):
        if not candidates:
            return []
        capped = list(candidates[: self.candidate_cap])
        valid_ids = {str(c.get("item_id")) for c in capped if c.get("item_id") is not None}
        if not valid_ids:
            return list(capped)
        self.stats["requests"] += 1
        t0 = time.perf_counter()
        messages = self.build_messages(request_context, capped)
        resp = self.llm.complete(messages, temperature=self.temperature,
                                 max_tokens=self.max_tokens, response_format_json=True)
        self.stats["calls"] += 1
        self.stats["json_object_attempts"] += 1
        self.last_usage = {
            "prompt_tokens": resp.prompt_tokens,
            "completion_tokens": resp.completion_tokens,
            "latency_seconds": resp.latency_seconds,
            "model": resp.model_name,
            "format": "listwise_json",
        }
        payload = _extract_json_object(resp.text)
        order_ids: list[str] = []
        if isinstance(payload, dict):
            raw = payload.get("ranking") or payload.get("order") or payload.get("scores")
            if isinstance(raw, list):
                for e in raw:
                    iid = str(e.get("item_id")) if isinstance(e, dict) else str(e)
                    if iid in valid_ids and iid not in order_ids:
                        order_ids.append(iid)
        by_id = {str(c.get("item_id")): c for c in capped}
        out = [{**by_id[iid], "llm_score": 1.0 - r / max(1, len(order_ids)),
                "llm_rationale": ""} for r, iid in enumerate(order_ids)]
        seen = set(order_ids)
        out += [{**c, "llm_score": None} for c in capped if str(c.get("item_id")) not in seen]
        self.last_usage["rerank_seconds"] = round(time.perf_counter() - t0, 3)
        self.last_usage["n_scored"] = len(order_ids)
        self.last_usage["n_candidates"] = len(capped)
        return out


def _user_profile(ctx: ProtocolContext, loader: ItemTextLoader, user_idx: int,
                  max_hist: int = 50, min_items: int = 5) -> str | None:
    """Aggregate fit-history into a memrec-style preference profile (causal).

    Stats over the last `max_hist` fit interactions; falls back to None for
    cold users so the caller can keep titles-only context.
    """
    hist = ctx._hist.get(int(user_idx), [])
    recent_idx = [int(it) for _, it in hist[-max_hist:]]
    names = [ctx.id2name.get(i) for i in recent_idx]
    names = [n for n in names if n]
    if len(names) < min_items:
        return None
    meta_all = loader.get_many(names)
    metas = [meta_all.get(n) or {} for n in names]
    metas = [m for m in metas if m.get("title") or m.get("main_category")]
    if len(metas) < min_items:
        return None

    n = len(metas)
    cats = Counter(str(m.get("main_category") or "uncategorized") for m in metas)
    brands = Counter(str(m["brand"]) for m in metas
                     if m.get("brand") and str(m.get("brand")).lower() not in ("unknown", "n/a"))
    prices = []
    for m in metas:
        try:
            p = float(m["price"])
            if p > 0:
                prices.append(p)
        except (TypeError, ValueError):
            continue
    prices.sort()
    ratings = [float(m["average_rating"]) for m in metas
               if m.get("average_rating") is not None]

    lines = []
    top_cats = ", ".join(f"{c} ({cnt / n:.0%})" for c, cnt in cats.most_common(5))
    lines.append(f"- Top categories: {top_cats}")
    if brands:
        lines.append(f"- Top brands: {', '.join(b for b, _ in brands.most_common(5))}")
    if prices:
        med = float(np.median(prices))
        lo, hi = float(np.percentile(prices, 25)), float(np.percentile(prices, 75))
        lines.append(f"- Typical price: ${lo:.0f}–${hi:.0f} (median ${med:.0f})")
    if ratings:
        lines.append(f"- Average rating of typical purchases: {np.mean(ratings):.1f}")
    return "\n".join(lines)


def main() -> None:
    ensure_utf8_stdout()
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--requests", type=Path,
                    default=get_data_paths().experiments_dir / "agent_eval/campaigns/campaign_005/exp_5_agents_planner_inference_mode_template_reflect_rounds_0_multi_turn_True/run_1/requests.jsonl")
    ap.add_argument("--n-cases", type=int, default=48)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--spec", default="pool100_uniform")
    ap.add_argument("--model", default="gpt-5.5")
    ap.add_argument("--variant", choices=["pointwise", "listwise", "listwise_profile",
                                          "listwise_itemmem"],
                    default="pointwise",
                    help="pointwise = production; listwise = fixed interface; "
                         "listwise_profile = listwise + CF-as-text preference profile; "
                         "listwise_itemmem = listwise + per-candidate itemknn "
                         "neighbor titles (also_bought)")
    ap.add_argument("--output", type=Path,
                    default=get_data_paths().experiments_dir / "investigations/rerank_diagnose")
    args = ap.parse_args()

    data_paths = resolve_bundle_paths()
    verify_tag_manifest(data_paths)
    train, val, test = load_splits(data_paths.splits_dir, ("user_idx", "item_idx", "timestamp"))
    fit_df, target_df = select_fit_target(train, val, test, "validation")
    as_of = int(target_df["timestamp"].min())
    user2id, item2id = load_mappings(data_paths.mapped_dir)

    cases = _load_rerank_cases(args.requests, item2id)[: args.n_cases]
    users = {c["user_idx"] for c in cases}
    ctx = ProtocolContext(item2id=item2id, corpus_db=data_paths.corpus_path,
                          fit_df=fit_df, as_of=as_of, users=users)
    ctx.warm()

    knn_k = int(load_config("eval/baselines")["baselines"]["item_knn"]["k"])
    knn = build_core_model(data_paths, "validation", knn_k, fit_df, user2id, item2id)
    scorer = BaselineScorer(knn)
    itemknn_fn = make_itemknn_positions(scorer)

    loader = ItemTextLoader(data_paths.corpus_path)
    jobs = _draw_pools(ctx, cases, [args.spec], [args.seed])
    print(f"{len(jobs)} pools ({args.spec} seed {args.seed}, {len(cases)} cases)", flush=True)

    llm_cfg = dict(load_config("agent/llm"))
    llm_cfg["model"] = args.model
    _local = threading.local()

    rerank_cls = {"pointwise": LLMReranker, "listwise": ListwiseReranker,
                  "listwise_profile": ListwiseReranker,
                  "listwise_itemmem": ListwiseItemMemReranker}[args.variant]

    def _reranker() -> LLMReranker:
        r = getattr(_local, "reranker", None)
        if r is None:
            r = rerank_cls(build_llm_provider(dict(llm_cfg)), candidate_cap=100,
                           features_chars=200, max_tokens=8000, model=args.model)
            _local.reranker = r
        return r

    # ---- phase 1: assemble all inputs (CPU-side, deterministic) ----------- #
    t0 = time.time()

    # itemmem: precompute also_bought text for every unique pool item.
    # knn.similarity row i = top-k fit-split co-purchase neighbors of item i.
    itemmem_text: dict[int, str] = {}
    if args.variant == "listwise_itemmem" and getattr(knn, "similarity", None) is not None:
        sim = knn.similarity.tocsr()
        unique_idx = sorted({int(i) for job in jobs for i in job["pool"]})
        nbr_idx: dict[int, list[int]] = {}
        for ii in unique_idx:
            if 0 <= ii < sim.shape[0]:
                row = sim.getrow(ii)
                order = np.argsort(-row.data)[:8]
                nbr_idx[ii] = [int(row.indices[j]) for j in order if row.data[j] > 0]
        all_nbr_names = {n for v in nbr_idx.values() for n in v}
        name_of = {i: ctx.id2name.get(i) for i in all_nbr_names}
        metas = loader.get_many([n for n in name_of.values() if n])
        for ii, nbrs in nbr_idx.items():
            titles = []
            for ni in nbrs:
                nm = name_of.get(ni)
                title = ((metas.get(nm) or {}).get("title") if nm else None) or (nm or "")
                if title:
                    titles.append(str(title)[:60])
            itemmem_text[ii] = "; ".join(titles[:5])
        print(f"itemmem: {len(itemmem_text)} items with neighbor text", flush=True)

    prepared = []
    for job in jobs:
        c, pool = job["case"], job["pool"]
        scores = np.asarray(scorer.score(int(c["user_idx"]), np.asarray(pool, dtype=np.int64)),
                            dtype=np.float64)
        cands = _assemble_candidates(ctx, loader, pool, scores)
        if itemmem_text:
            for cand in cands:
                idx = item2id.get(str(cand.get("item_id")))
                ab = itemmem_text.get(idx) if idx is not None else None
                if ab:
                    cand["also_bought"] = ab
        pop_of = {}
        for cand in cands:
            iid_str = str(cand["item_id"])
            idx = item2id.get(iid_str)
            pop_of[iid_str] = int(ctx.popularity(idx)) if idx is not None else 0
        uctx = _user_context(ctx, loader, int(c["user_idx"]))
        profile = (_user_profile(ctx, loader, int(c["user_idx"]))
                   if args.variant == "listwise_profile" else None)
        seed_details = None
        seed_id = c.get("seed_item_id")
        if seed_id:
            meta = loader.get_many([str(seed_id)]).get(str(seed_id)) or {}
            if meta:
                seed_details = (
                    f"{meta.get('title') or seed_id} "
                    f"(brand={meta.get('brand')}, category={meta.get('main_category')}, "
                    f"price={meta.get('price')}, rating={meta.get('average_rating')})"
                )
        request_context = {
            "request_text": c["text"], "kind": c["kind"],
            "user_context": uctx, "seed_item_id": c.get("seed_item_id"),
            "seed_details": seed_details, "user_profile": profile,
        }
        pop_vec = ctx.popularity_vector
        prepared.append({"job": job, "cands": cands, "pop_of": pop_of,
                         "request_context": request_context, "scores": scores,
                         "knn_order": np.lexsort((pool, -scores)).tolist(),
                         "pop_order": sorted(
                             range(len(pool)),
                             key=lambda i: (-int(pop_vec[int(pool[i])]), int(pool[i])))})
    print(f"assembled {len(prepared)} pool inputs", flush=True)

    # ---- phase 2: parallel LLM calls --------------------------------------- #
    def _call(p: dict) -> dict | None:
        try:
            return {"ranked": _reranker().rerank(p["request_context"], p["cands"]),
                    "usage": dict(_reranker().last_usage), "error": None}
        except Exception as exc:  # noqa: BLE001
            return {"ranked": None, "error": f"{type(exc).__name__}: {exc}", "usage": {}}

    results: list[dict | None] = [None] * len(prepared)
    done = 0
    with ThreadPoolExecutor(max_workers=8) as ex:
        for i, res in enumerate(ex.map(_call, prepared)):
            results[i] = res
            done += 1
            if done % 10 == 0 or done == len(prepared):
                print(f"  llm {done}/{len(prepared)} ({time.time() - t0:.0f}s)", flush=True)

    # ---- phase 3: assemble + write ----------------------------------------- #
    out_path = args.output / "pools.jsonl"
    args.output.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as out:
        for p, res in zip(prepared, results):
            if res is None or res["ranked"] is None:
                print(f"skip {p['job']['case']['request_id']}: {res and res['error']}", flush=True)
                continue
            job, cands = p["job"], p["cands"]
            c, pool = job["case"], job["pool"]
            ranked = res["ranked"]
            llm_rank = {str(cand.get("item_id")): r for r, cand in enumerate(ranked)}
            # full orderings -> item_idx -> 0-based rank (same contract as
            # pool_ranking_eval._rank_of)
            knn_rank_idx = {int(pool[pos]): r for r, pos in enumerate(p["knn_order"])}
            pop_rank_idx = {int(pool[pos]): r for r, pos in enumerate(p["pop_order"])}

            def _rr(rank_map, iid):
                idx = item2id.get(iid)
                return rank_map.get(idx) if idx is not None else None

            # LLM score calibration vs prior_score across the whole pool
            scored_pairs = [(float(cd.get("llm_score") or 0.0), float(cd.get("prior_score") or 0.0))
                            for cd in ranked if cd.get("llm_score") is not None]
            llm_scores = np.array([s for s, _ in scored_pairs])
            prior_scores = np.array([pr for _, pr in scored_pairs])
            if len(llm_scores) > 2 and llm_scores.std() > 0 and prior_scores.std() > 0:
                spearman = float(np.corrcoef(
                    np.argsort(np.argsort(llm_scores)),
                    np.argsort(np.argsort(prior_scores)))[0, 1])
            else:
                spearman = None
            score_stats = {
                "mean": round(float(llm_scores.mean()), 3) if len(llm_scores) else None,
                "std": round(float(llm_scores.std()), 3) if len(llm_scores) else None,
                "max": round(float(llm_scores.max()), 3) if len(llm_scores) else None,
                "n_scored": len(llm_scores),
                "spearman_vs_prior": round(spearman, 3) if spearman is not None else None,
            }
            rows = []
            for cand in ranked[:15]:
                iid = str(cand["item_id"])
                rows.append({
                    "item_id": iid,
                    "llm_score": cand.get("llm_score"),
                    "rationale": (cand.get("llm_rationale") or "")[:200],
                    "prior_score": cand.get("prior_score"),
                    "rating_number": cand.get("rating_number"),
                    "average_rating": cand.get("average_rating"),
                    "price": cand.get("price"),
                    "brand": cand.get("brand"),
                    "title": str(cand.get("title") or "")[:100],
                    "fit_popularity": p["pop_of"].get(iid),
                    "itemknn_rank": _rr(knn_rank_idx, iid),
                    "popularity_rank": _rr(pop_rank_idx, iid),
                })
            targets = []
            for t in c["targets"]:
                nm = ctx.id2name.get(int(t))
                tcand = next((x for x in cands if str(x["item_id"]) == nm), None)
                targets.append({
                    "item_id": nm,
                    "llm_rank": llm_rank.get(nm),
                    "llm_score": (tcand or {}).get("llm_score"),
                    "itemknn_rank": _rr(knn_rank_idx, nm),
                    "popularity_rank": _rr(pop_rank_idx, nm),
                    "prior_score": (tcand or {}).get("prior_score"),
                    "rating_number": (tcand or {}).get("rating_number"),
                    "average_rating": (tcand or {}).get("average_rating"),
                    "price": (tcand or {}).get("price"),
                    "brand": (tcand or {}).get("brand"),
                    "title": str((tcand or {}).get("title") or "")[:100],
                    "fit_popularity": p["pop_of"].get(nm),
                })
            rec = {
                "request_id": c["request_id"], "kind": c["kind"],
                "request_text": c["text"][:200],
                "llm_top15": rows, "targets": targets,
                "score_stats": score_stats,
                "n_scored": res["usage"].get("n_scored"),
                "n_candidates": res["usage"].get("n_candidates"),
            }
            out.write(json.dumps(rec, ensure_ascii=False) + "\n")
    print(f"saved -> {out_path} ({time.time() - t0:.0f}s)", flush=True)


if __name__ == "__main__":
    main()
