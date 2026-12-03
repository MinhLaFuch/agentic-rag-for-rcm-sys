"""Baseline evaluation under hard/soft retrieval protocols.

Baselines: random, popularity (causal fit count, item_idx tiebreak),
same_category_as_history (user's majority deepest category over fit history
first, then popularity). Metrics per request, aggregated mean ± std across
seeds — same semantics as investigations/protocol_compare/protocol_emulation.py.
"""

from __future__ import annotations

from bisect import bisect_left
from collections import Counter
from collections.abc import Callable, Mapping, Sequence

import numpy as np

from .context import DEFAULT_KS, DEFAULT_SEEDS, SAMPLED_POOL_SPECS, ProtocolContext
from .metrics import aggregate_seed_rows, metrics_from_positions

BASELINES = ("random", "popularity", "same_category")


def _target_cats(ctx: ProtocolContext, cases: Sequence[Mapping]) -> dict[int, str | None]:
    return {
        int(t): ctx.cat_of_idx(int(t))
        for c in cases
        for t in c["targets"]
    }


def _implied_cats(ctx: ProtocolContext, case: Mapping) -> list[str]:
    """Request-implied categories for ``category_query_implied`` pools.

    Sources are all non-oracle: the request's own ``category`` field (it
    appears verbatim in the request text for constrained/cold_text kinds)
    and the ``seed_item_id``'s deepest category (the similar-kind seed is
    part of the request). ``implied_categories`` may also be precomputed
    by callers that have trajectory access.
    """
    out: list[str] = []
    cat = case.get("category")
    if cat:
        out.append(str(cat))
    out.extend(str(x) for x in (case.get("implied_categories") or ()))
    seed = case.get("seed_item_id")
    if seed:
        sidx = ctx.item2id.get(str(seed))
        if sidx is not None:
            leaf = ctx.cat_of_idx(int(sidx))
            if leaf:
                out.append(leaf)
    return out


def _history_excluded_positions(
    ctx: ProtocolContext,
    user_idx: int,
    targets: Sequence[int],
    rank_of: Mapping[int, int],
    universe_n: int,
) -> tuple[list[int], list[int], list[int]]:
    """Popularity ranks of targets after removing the user's fit history.

    Returns (pop_positions, hist_in_univ, hist_items) — hist_in_univ are the
    history items present in rank_of, used by callers for same_category math.
    """
    hist_items = ctx.history_items(user_idx)
    hist_in = [h for h in hist_items if h in rank_of]
    pop_positions = []
    for t in targets:
        t = int(t)
        if t not in rank_of:
            pop_positions.append(universe_n)
        else:
            r = rank_of[t]
            hist_above = sum(1 for h in hist_in if rank_of[h] < r)
            pop_positions.append(r - hist_above)
    return pop_positions, hist_in, sorted(hist_items)


def evaluate_sampled_pools(
    ctx: ProtocolContext,
    cases: Sequence[Mapping],
    *,
    seeds: Sequence[int] = DEFAULT_SEEDS,
    ks: Sequence[int] = DEFAULT_KS,
) -> dict:
    """Literature sampled-pool references (1 positive + N-1 negatives)."""
    ctx.warm()
    target_cats = _target_cats(ctx, cases)
    results: dict = {}
    for name, pool_size, variant in SAMPLED_POOL_SPECS:
        ks_eff = tuple(k for k in ks if k <= pool_size)
        rows_by_seed = {b: [] for b in BASELINES}
        for seed in seeds:
            rng = np.random.default_rng(1000 + seed)
            seed_rows = {b: [] for b in BASELINES}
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
                p_len = len(pool)
                C = ctx.user_leaf_cat(int(c["user_idx"]))

                perm = rng.permutation(p_len)
                pos_map = {int(perm[j]): j for j in range(p_len)}
                seed_rows["random"].append(
                    metrics_from_positions([pos_map[idx] for idx in range(m)], ks_eff)
                )

                order = sorted(range(p_len), key=lambda i: (-ctx.popularity(int(pool[i])), int(pool[i])))
                rank_in_order = {idx: r for r, idx in enumerate(order)}
                seed_rows["popularity"].append(
                    metrics_from_positions([rank_in_order[idx] for idx in range(m)], ks_eff)
                )

                order = sorted(
                    range(p_len),
                    key=lambda i: (
                        0 if C is not None and ctx.cat_of_idx(int(pool[i])) == C else 1,
                        -ctx.popularity(int(pool[i])),
                        int(pool[i]),
                    ),
                )
                rank_in_order = {idx: r for r, idx in enumerate(order)}
                seed_rows["same_category"].append(
                    metrics_from_positions([rank_in_order[idx] for idx in range(m)], ks_eff)
                )
            for b in rows_by_seed:
                rows_by_seed[b].append(seed_rows[b])
        results[name] = {b: aggregate_seed_rows(v) for b, v in rows_by_seed.items()}
    return results


def evaluate_sampled_pools_rankers(
    ctx: ProtocolContext,
    cases: Sequence[Mapping],
    rankers: Mapping[str, Callable[..., Sequence[int]]],
    *,
    seeds: Sequence[int] = DEFAULT_SEEDS,
    ks: Sequence[int] = DEFAULT_KS,
    positions_sink: dict[str, list] | None = None,
) -> dict:
    """Literature sampled pools scored by arbitrary per-pool rankers.

    Each ranker is ``fn(ctx, case, pool) -> positions`` returning the 0-based
    rank of every target (``case["targets"]``, ``case["user_idx"]``,
    ``case["request_id"]``) inside ``pool`` (``len(pool)`` = miss, matching
    the baseline convention of worst-rank misses). Pool draws use the same
    seeds and call order as :func:`evaluate_sampled_pools`, so results are
    directly comparable to the random/popularity/same_category references.

    ``positions_sink`` (optional) collects ``(spec_name, seed, positions)`` per
    ranker for downstream coverage analysis.
    """
    ctx.warm()
    target_cats = _target_cats(ctx, cases)
    results: dict = {}
    for name, pool_size, variant in SAMPLED_POOL_SPECS:
        ks_eff = tuple(k for k in ks if k <= pool_size)
        rows_by_seed = {r: [] for r in rankers}
        for seed in seeds:
            rng = np.random.default_rng(1000 + seed)
            seed_rows = {r: [] for r in rankers}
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
                # Keep the rng stream in lock-step with evaluate_sampled_pools,
                # which draws a permutation per case for its random baseline —
                # this makes the sampled pools bit-identical across both runs.
                rng.permutation(len(pool))
                for rname, fn in rankers.items():
                    pos = [int(p) for p in fn(ctx, c, pool)]
                    if positions_sink is not None:
                        positions_sink.setdefault(rname, []).append((name, seed, pos))
                    seed_rows[rname].append(metrics_from_positions(pos, ks_eff))
            for r in rows_by_seed:
                rows_by_seed[r].append(seed_rows[r])
        results[name] = {r: aggregate_seed_rows(v) for r, v in rows_by_seed.items()}
    return results


def evaluate_full_catalog(
    ctx: ProtocolContext,
    cases: Sequence[Mapping],
    *,
    seeds: Sequence[int] = DEFAULT_SEEDS,
    ks: Sequence[int] = DEFAULT_KS,
) -> dict:
    """Protocol 1 (hard): rank the whole visible universe, history excluded."""
    ctx.warm()
    univ = ctx.universe_indices
    n_univ = len(univ)
    pop = ctx.popularity_vector
    target_cats = _target_cats(ctx, cases)

    order = np.lexsort((univ, -pop[univ]))
    sorted_items = univ[order]
    rank_of = {int(i): r for r, i in enumerate(sorted_items)}
    cat_sorted: dict[str, tuple[np.ndarray, list]] = {}

    def cat_sorted_keys(cat: str):
        if cat not in cat_sorted:
            mem = ctx.members_of_leaf(cat)
            o = np.lexsort((mem, -pop[mem]))
            mem_s = mem[o]
            cat_sorted[cat] = (mem_s, [(-int(pop[i]), int(i)) for i in mem_s])
        return cat_sorted[cat]

    rows_by_seed = {b: [] for b in BASELINES}
    for seed in seeds:
        rng = np.random.default_rng(2000 + seed)
        seed_rows = {b: [] for b in BASELINES}
        for c in cases:
            targets = [int(t) for t in c["targets"]]
            user_idx = int(c["user_idx"])
            u_hist = ctx.history_items(user_idx)
            hist_in_univ = [h for h in u_hist if h in rank_of]
            n_avail = max(1, n_univ - len(hist_in_univ))
            C = ctx.user_leaf_cat(user_idx)

            rand_pos = rng.choice(n_avail, size=min(len(targets), n_avail), replace=False).tolist()
            if len(rand_pos) < len(targets):
                rand_pos.extend([n_avail] * (len(targets) - len(rand_pos)))
            seed_rows["random"].append(metrics_from_positions(rand_pos, ks))

            pop_positions, _, _ = _history_excluded_positions(
                ctx, user_idx, targets, rank_of, n_univ
            )
            seed_rows["popularity"].append(metrics_from_positions(pop_positions, ks))

            if C is None:
                cat_positions = pop_positions
            else:
                mem_s, keys = cat_sorted_keys(C)
                nC = len(mem_s)
                hist_in_C = [h for h in hist_in_univ if ctx.cat_of_idx(h) == C]
                hist_out_C = [h for h in hist_in_univ if ctx.cat_of_idx(h) != C]
                nC_avail = nC - len(hist_in_C)
                cat_positions = []
                for t in targets:
                    t = int(t)
                    if t not in rank_of:
                        cat_positions.append(n_univ)
                        continue
                    r = rank_of[t]
                    c_above = bisect_left(keys, (-int(pop[t]), int(t)))
                    if target_cats.get(t) == C:
                        hist_c_above = sum(1 for h in hist_in_C if rank_of[h] < r)
                        cat_positions.append(c_above - hist_c_above)
                    else:
                        hist_out_above = sum(1 for h in hist_out_C if rank_of[h] < r)
                        cat_positions.append(
                            nC_avail + max(0, (r - c_above) - hist_out_above)
                        )
            seed_rows["same_category"].append(metrics_from_positions(cat_positions, ks))
        for b in rows_by_seed:
            rows_by_seed[b].append(seed_rows[b])
    return {b: aggregate_seed_rows(v) for b, v in rows_by_seed.items()}


def evaluate_category_constrained(
    ctx: ProtocolContext,
    cases: Sequence[Mapping],
    mode: str,
    *,
    min_pool_size: int = 100,
    seeds: Sequence[int] = DEFAULT_SEEDS,
    ks: Sequence[int] = DEFAULT_KS,
) -> dict:
    """Protocol 2 (soft): deterministic category pool, no negative sampling."""
    target_cats = _target_cats(ctx, cases)

    pool_sizes: list[int] = []
    resolution_counts: Counter = Counter()
    targets_total = 0
    targets_in_pool = 0
    req_selections = []
    for c in cases:
        implied = _implied_cats(ctx, c)
        sel = ctx.select_pool(
            int(c["user_idx"]),
            c["targets"],
            mode,
            min_pool_size=min_pool_size,
            implied_cats=implied or None,
        )
        pool_s, pool_rank_of = ctx.sorted_pool(sel.key, sel.members)
        u_hist = ctx.history_items(int(c["user_idx"]))
        hist_in_pool = [h for h in u_hist if h in pool_rank_of]
        n_avail = max(1, len(pool_s) - len(hist_in_pool))
        pool_sizes.append(n_avail)
        resolution_counts[sel.resolution] += 1
        for t in c["targets"]:
            targets_total += 1
            if int(t) in pool_rank_of:
                targets_in_pool += 1
        req_selections.append((c, sel, pool_s, pool_rank_of, hist_in_pool, n_avail))

    rows_by_seed = {b: [] for b in BASELINES}
    for seed in seeds:
        rng = np.random.default_rng(3000 + seed)
        seed_rows = {b: [] for b in BASELINES}
        for c, sel, pool_s, pool_rank_of, hist_in_pool, n_avail in req_selections:
            targets = [int(t) for t in c["targets"]]
            n_pool = len(pool_s)
            user_idx = int(c["user_idx"])
            C = ctx.user_leaf_cat(user_idx)

            rand_pos = rng.choice(n_avail, size=min(len(targets), n_avail), replace=False).tolist()
            if len(rand_pos) < len(targets):
                rand_pos.extend([n_avail] * (len(targets) - len(rand_pos)))
            seed_rows["random"].append(metrics_from_positions(rand_pos, ks))

            pop_positions = []
            for t in targets:
                if t not in pool_rank_of:
                    pop_positions.append(n_pool)
                else:
                    r = pool_rank_of[t]
                    hist_above = sum(1 for h in hist_in_pool if pool_rank_of[h] < r)
                    pop_positions.append(r - hist_above)
            seed_rows["popularity"].append(metrics_from_positions(pop_positions, ks))

            if C is None:
                cat_positions = pop_positions
            else:
                c_ranks = ctx.cat_ranks_in_pool(sel.key, C, pool_rank_of)
                nC = len(c_ranks)
                hist_in_C = [h for h in hist_in_pool if ctx.cat_of_idx(h) == C]
                hist_out_C = [h for h in hist_in_pool if ctx.cat_of_idx(h) != C]
                nC_avail = nC - len(hist_in_C)
                cat_positions = []
                for t in targets:
                    if t not in pool_rank_of:
                        cat_positions.append(n_pool)
                        continue
                    r = pool_rank_of[t]
                    c_above = bisect_left(c_ranks, r)
                    if target_cats.get(t) == C:
                        hist_c_above = sum(1 for h in hist_in_C if pool_rank_of[h] < r)
                        cat_positions.append(c_above - hist_c_above)
                    else:
                        hist_out_above = sum(1 for h in hist_out_C if pool_rank_of[h] < r)
                        cat_positions.append(
                            nC_avail + max(0, (r - c_above) - hist_out_above)
                        )
            seed_rows["same_category"].append(metrics_from_positions(cat_positions, ks))
        for b in rows_by_seed:
            rows_by_seed[b].append(seed_rows[b])

    out = {b: aggregate_seed_rows(v) for b, v in rows_by_seed.items()}
    out["pool_stats"] = {
        "min_pool_size_threshold": min_pool_size if mode == "category_fine_min100" else None,
        "pool_size_min": int(np.min(pool_sizes)) if pool_sizes else 0,
        "pool_size_p25": float(np.percentile(pool_sizes, 25)) if pool_sizes else 0.0,
        "pool_size_median": float(np.median(pool_sizes)) if pool_sizes else 0.0,
        "pool_size_mean": float(np.mean(pool_sizes)) if pool_sizes else 0.0,
        "pool_size_p75": float(np.percentile(pool_sizes, 75)) if pool_sizes else 0.0,
        "pool_size_max": int(np.max(pool_sizes)) if pool_sizes else 0.0,
        "targets_total": targets_total,
        "targets_in_pool": targets_in_pool,
        "targets_in_pool_rate": float(targets_in_pool / targets_total) if targets_total else 0.0,
        "resolution_counts": dict(resolution_counts),
    }
    return out


def evaluate_all_protocols(
    ctx: ProtocolContext,
    cases: Sequence[Mapping],
    *,
    seeds: Sequence[int] = DEFAULT_SEEDS,
    ks: Sequence[int] = DEFAULT_KS,
    min_pool_size: int = 100,
    include_sampled_pools: bool = True,
) -> dict:
    """Run every protocol; returns {protocol_name: {baseline: metrics}}."""
    results: dict = {}
    if include_sampled_pools:
        results.update(evaluate_sampled_pools(ctx, cases, seeds=seeds, ks=ks))
    results["full_catalog"] = evaluate_full_catalog(ctx, cases, seeds=seeds, ks=ks)
    for name, mode in (
        ("category_coarse", "category_coarse"),
        ("category_fine_min100", "category_fine_min100"),
        ("category_history_coarse", "category_history_coarse"),
        ("category_query_implied", "category_query_implied"),
    ):
        results[name] = evaluate_category_constrained(
            ctx, cases, mode, min_pool_size=min_pool_size, seeds=seeds, ks=ks
        )
    return results
