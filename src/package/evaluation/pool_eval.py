"""Pool-protocol evaluation: literature-style candidate-pool ranking metrics.

Complements the full-catalog protocol. For each request we construct pools
exactly like published agentic-rec evals — 1 target + N sampled negatives
(MemRec/ItemRAG/AgentCF++/SRLF pool-10, DRDT pool-20, RecMind pool-100) —
then rank the pool two ways:

- ``scorer``: the run's eval scorer (HybridScorer/ItemKNN) — isolates the
  ranking function, directly comparable to papers' reranker numbers.
- ``agent``:  the LLM ranks pool items from metadata — comparable to
  LLM-as-reranker evals (RecMind, MemRec Stage-Rerank).

Negative policies:
- ``domain_matched``: negatives drawn from the target's domain bucket of the
  causal visible universe — the faithful analog of papers' single-domain
  catalogs, where "random" is trivially domain-matched.
- ``global_random``: negatives drawn from the whole visible universe —
  robustness control (cross-domain distractors included).

Negatives exclude the request's targets and the user's seen (fit-history)
items: a past purchase cannot be the held-out next purchase. Pool item order
is shuffled so target position carries no signal (DRDT-style).

Everything is seeded deterministically per (eval_seed, request_id, policy,
pool_size) — reruns reproduce identical pools.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
from collections.abc import Iterable, Mapping, Sequence
from pathlib import Path
from typing import Any

import numpy as np

from package.api import LLMMessage

POOL_KS = (1, 3, 5)
DEFAULT_POOL_SIZES = (10, 20, 50)
DEFAULT_NEGATIVE_POLICIES = ("domain_matched", "global_random")
DEFAULT_RANKERS = ("scorer", "agent")

_AGENT_MAX_TOKENS = 2048
_AGENT_HISTORY_ITEMS = 15
_META_FIELDS = "item_id, title, main_category, price, brand, domain"


# --------------------------------------------------------------------------- #
# pool construction
# --------------------------------------------------------------------------- #

def _pool_seed(master_seed: int, request_id: str, policy: str, size: int) -> int:
    digest = hashlib.sha256(
        f"{master_seed}:{request_id}:{policy}:{size}".encode("utf-8")
    ).hexdigest()
    return int(digest[:16], 16)


def _exclude_mask(candidates: np.ndarray, exclude: set[int]) -> np.ndarray:
    if not exclude:
        return candidates
    ex = np.fromiter(exclude, dtype=np.int64, count=len(exclude))
    mask = np.isin(candidates, ex, assume_unique=False, invert=True)
    return candidates[mask]


def sample_pool(
    targets: Sequence[int],
    *,
    policy: str,
    size: int,
    ctx: Any,
    rng: np.random.Generator,
    extra_exclude: set[int] | None = None,
) -> np.ndarray:
    """Return a shuffled item_idx pool: targets + (size - len(targets)) negatives.

    ``domain_matched`` samples from the union of the targets' domain buckets;
    ``global_random`` samples from the whole visible universe. Falls back to
    the other scope when a bucket cannot fill the pool. ``extra_exclude``
    (e.g. the user's seen items) is removed from the negative candidate set.
    """
    targets_arr = np.asarray(sorted(set(int(t) for t in targets)), dtype=np.int64)
    n_neg = max(0, int(size) - len(targets_arr))
    if n_neg == 0:
        return targets_arr.copy()

    exclude = set(int(t) for t in targets_arr) | set(extra_exclude or ())

    def draw(candidates: np.ndarray) -> np.ndarray:
        avail = _exclude_mask(candidates, exclude)
        if len(avail) <= n_neg:
            return avail
        picked = rng.choice(avail, size=n_neg, replace=False)
        return np.asarray(picked, dtype=np.int64)

    if policy == "domain_matched":
        domains = {ctx.domain_of_idx(int(t)) for t in targets_arr}
        domains.discard(None)
        buckets = [ctx.domain_members(d) for d in sorted(domains)]
        buckets = [b for b in buckets if len(b)]
        if buckets:
            merged = np.unique(np.concatenate(buckets))
            neg = draw(merged)
            if len(neg) >= n_neg:
                pool = np.concatenate([targets_arr, neg])
                rng.shuffle(pool)
                return pool.astype(np.int64)
        # fall through to global when domain buckets are too small
    neg = draw(ctx.universe_indices)
    pool = np.concatenate([targets_arr, neg])
    rng.shuffle(pool)
    return pool.astype(np.int64)


# --------------------------------------------------------------------------- #
# ranking metrics (binary relevance, multi-target aware)
# --------------------------------------------------------------------------- #

def _dcg(rels: Sequence[int], k: int) -> float:
    return float(sum(r / math.log2(i + 2) for i, r in enumerate(rels[:k]) if r))


def _ndcg_at_k(order: Sequence[int], targets: set[int], k: int) -> float:
    rels = [1 if int(i) in targets else 0 for i in order]
    idcg = _dcg(sorted(rels, reverse=True), k)
    return _dcg(rels, k) / idcg if idcg > 0 else 0.0


def ranking_metrics(order: Sequence[int], targets: Sequence[int]) -> dict[str, float]:
    """HR/NDCG/Recall@1/3/5 + MRR for one ranked pool (best-first order)."""
    tset = {int(t) for t in targets}
    pos = {int(i): r for r, i in enumerate(order)}
    first_rank = min((pos[t] for t in tset if t in pos), default=None)
    out: dict[str, float] = {
        "mrr": (1.0 / (first_rank + 1)) if first_rank is not None else 0.0,
    }
    for k in POOL_KS:
        top = [int(i) for i in order[:k]]
        hits = sum(1 for i in top if i in tset)
        out[f"hr@{k}"] = 1.0 if hits else 0.0
        out[f"recall@{k}"] = hits / len(tset) if tset else 0.0
        out[f"ndcg@{k}"] = _ndcg_at_k(order, tset, k)
    return out


# --------------------------------------------------------------------------- #
# rankers
# --------------------------------------------------------------------------- #

def scorer_order(scorer: Any, user_idx: int | None, pool: np.ndarray) -> list[int]:
    """Rank pool items by the eval scorer, best-first."""
    uidx = int(user_idx) if user_idx is not None else -1
    scores = scorer.score(uidx, pool)
    order = np.argsort(-scores, kind="stable")
    return [int(pool[i]) for i in order]


def _fmt_price(v: Any) -> str:
    try:
        f = float(v)
        return f"${f:.2f}" if math.isfinite(f) else ""
    except (TypeError, ValueError):
        return ""


def _pool_item_lines(meta: Mapping[str, Mapping[str, Any]], pool_ids: Sequence[str]) -> list[str]:
    lines = []
    for iid in pool_ids:
        m = meta.get(iid, {})
        parts = [str(m.get("title") or "").strip() or iid]
        extras = []
        if m.get("main_category"):
            extras.append(str(m["main_category"]))
        if m.get("brand"):
            extras.append(str(m["brand"]))
        price = _fmt_price(m.get("price"))
        if price:
            extras.append(price)
        if m.get("domain"):
            extras.append(str(m["domain"]))
        suffix = f" ({'; '.join(extras)})" if extras else ""
        lines.append(f"- [{iid}] {parts[0]}{suffix}")
    return lines


def _history_lines(ctx: Any, user_idx: int | None, meta: Mapping[str, Mapping[str, Any]]) -> list[str]:
    if user_idx is None:
        return []
    hist = sorted(ctx.history_items(int(user_idx)))[:_AGENT_HISTORY_ITEMS]
    lines = []
    for it in hist:
        iid = ctx.id2name.get(int(it))
        if not iid:
            continue
        title = str(meta.get(iid, {}).get("title") or "").strip()
        lines.append(f"- {title or iid}")
    return lines


_AGENT_SYSTEM = (
    "You are a recommendation ranker for an e-commerce assistant. Given a user "
    "request, the user's recent purchases, and a candidate item list, rank the "
    "candidates by how likely each is to satisfy the request. Output ONLY a JSON "
    "object {\"ranking\": [\"<item_id>\", ...]} with item_ids best-first. You may "
    "omit candidates you consider irrelevant; omitted items are ranked last in "
    "list order. Never invent item_ids."
)


def agent_order(
    llm: Any,
    request_text: str,
    pool_ids: Sequence[str],
    meta: Mapping[str, Mapping[str, Any]],
    history: Sequence[str],
    *,
    max_tokens: int = _AGENT_MAX_TOKENS,
) -> tuple[list[str] | None, dict[str, Any]]:
    """LLM ranks pool item_ids best-first; returns (ordered_ids, info).

    ``ordered_ids`` is None on provider failure; on parse failure it falls
    back to pool order with ``info["parse_ok"]=False``. Unlisted pool items
    are appended in pool order (least relevant).
    """
    info: dict[str, Any] = {"ok": False}
    cand = "\n".join(_pool_item_lines(meta, pool_ids))
    hist = "\n".join(history) if history else "(no history)"
    user = (
        f"User request: {request_text}\n\n"
        f"User's recent purchases:\n{hist}\n\n"
        f"Candidate items:\n{cand}\n\n"
        "Rank the candidates. JSON only."
    )
    try:
        resp = llm.complete(
            [LLMMessage(role="system", content=_AGENT_SYSTEM),
             LLMMessage(role="user", content=user)],
            temperature=0.0,
            max_tokens=max_tokens,
            response_format_json=True,
        )
    except Exception as exc:  # provider failure -> caller falls back
        info["error"] = f"{type(exc).__name__}: {exc}"
        return None, info
    info["prompt_tokens"] = resp.prompt_tokens
    info["completion_tokens"] = resp.completion_tokens
    text = resp.text or ""
    match = re.search(r"\{.*\}", text, re.DOTALL)
    ranking_ids: list[str] = []
    parse_ok = False
    if match:
        try:
            parsed = json.loads(match.group(0))
            raw = parsed.get("ranking") if isinstance(parsed, dict) else parsed
            if isinstance(raw, list):
                ranking_ids = [str(x) for x in raw]
                parse_ok = True
        except (json.JSONDecodeError, AttributeError):
            pass
    info["parse_ok"] = parse_ok
    valid = [i for i in ranking_ids if i in set(pool_ids)]
    # de-dup preserving order, append unlisted pool items in pool order
    seen: set[str] = set()
    ordered_ids = [i for i in valid if not (i in seen or seen.add(i))]
    ordered_ids += [i for i in pool_ids if i not in set(ordered_ids)]
    info["n_ranked"] = len(valid)
    info["ok"] = True
    return ordered_ids, info


# --------------------------------------------------------------------------- #
# driver
# --------------------------------------------------------------------------- #

def _load_pool_meta(corpus: Any, item_ids: Iterable[str]) -> dict[str, dict[str, Any]]:
    ids = sorted(set(item_ids))
    meta: dict[str, dict[str, Any]] = {}
    for i in range(0, len(ids), 500):
        chunk = ids[i:i + 500]
        placeholders = ",".join("?" for _ in chunk)
        rows, _ = corpus.select(
            f"SELECT {_META_FIELDS} FROM items WHERE item_id IN ({placeholders})",
            tuple(chunk),
        )
        for r in rows:
            meta[r["item_id"]] = dict(r)
    return meta


def run_pool_eval(
    pool_cfg: Mapping[str, Any],
    requests: Sequence[Any],
    *,
    corpus: Any,
    ctx: Any,
    scorer: Any,
    llm: Any,
    item2id: Mapping[str, int],
    idx2name: Mapping[int, str],
    master_seed: int,
    max_requests: int | None = None,
) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    """Run the pool protocol over target-bearing requests.

    Returns ``(info, rows)``; rows have one entry per
    (request, policy, pool_size, ranker). Agent-ranker rows carry
    ``agent_ok``/token usage; provider failures degrade to pool order and are
    counted, never fatal.
    """
    sizes = [int(s) for s in pool_cfg.get("pool_sizes", DEFAULT_POOL_SIZES)]
    policies = [str(p) for p in pool_cfg.get("negative_policies", DEFAULT_NEGATIVE_POLICIES)]
    rankers = [str(r) for r in pool_cfg.get("rankers", DEFAULT_RANKERS)]
    if "agent" in rankers and llm is None:
        rankers = [r for r in rankers if r != "agent"]

    eligible = [r for r in requests if getattr(r, "targets", None)]
    if max_requests is not None:
        eligible = eligible[: int(max_requests)]

    rows: list[dict[str, Any]] = []
    n_agent_calls = 0
    agent_errors = 0

    for req in eligible:
        rid = req.request_id
        targets = [int(t) for t in req.targets]
        uidx = req.user_idx
        # exclusions: targets + user's seen items cannot be negatives
        seen = ctx.history_items(int(uidx)) if uidx is not None else set()

        # union of all pool item_ids for this request -> one metadata fetch
        combos = [(p, s) for p in policies for s in sizes]
        pools: dict[tuple[str, int], np.ndarray] = {}
        all_ids: list[str] = []
        for policy, size in combos:
            if size < len(targets):
                continue
            rng = np.random.default_rng(_pool_seed(master_seed, rid, policy, size))
            pool = sample_pool(
                targets, policy=policy, size=size, ctx=ctx, rng=rng,
                extra_exclude=seen,
            )
            pools[(policy, size)] = pool
            all_ids.extend(idx2name.get(int(i), "") for i in pool)

        meta = _load_pool_meta(corpus, [i for i in all_ids if i])

        for (policy, size), pool in pools.items():
            pool_ids = [idx2name.get(int(i), "") for i in pool]
            base = {
                "request_id": rid,
                "kind": getattr(req, "kind", None),
                "segment": getattr(req, "segment", None),
                "policy": policy,
                "pool_size": int(size),
                "n_targets": len(targets),
            }
            for ranker in rankers:
                row = dict(base)
                row["ranker"] = ranker
                if ranker == "scorer":
                    order_idx = scorer_order(scorer, uidx, pool)
                    row.update(ranking_metrics(order_idx, targets))
                else:
                    ordered_ids, ainfo = agent_order(
                        llm, getattr(req, "text", "") or "", pool_ids, meta,
                        _history_lines(ctx, uidx, meta),
                    )
                    n_agent_calls += 1
                    agent_errors += 0 if ainfo.get("ok") else 1
                    row["agent_ok"] = bool(ainfo.get("ok"))
                    row["agent_parse_ok"] = bool(ainfo.get("parse_ok"))
                    row["agent_prompt_tokens"] = ainfo.get("prompt_tokens")
                    row["agent_completion_tokens"] = ainfo.get("completion_tokens")
                    if ordered_ids is None:
                        ordered_ids = pool_ids  # provider failure -> pool order
                    order_idx = [item2id[i] for i in ordered_ids if i in item2id]
                    row.update(ranking_metrics(order_idx, targets))
                rows.append(row)

    info = {
        "enabled": True,
        "status": "success",
        "n_requests": len(eligible),
        "n_rows": len(rows),
        "n_agent_calls": n_agent_calls,
        "agent_errors": agent_errors,
        "pool_sizes": sizes,
        "negative_policies": policies,
        "rankers": rankers,
        "ks": list(POOL_KS),
    }
    return info, rows


def summarize_pool_rows(rows: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    """Aggregate pool-eval rows into per-(policy,size,ranker) metric means.

    Shape: {"<policy>|<size>|<ranker>": {"overall": {...}, "<kind>": {...}}}.
    """
    groups: dict[tuple[str, int, str], list[Mapping[str, Any]]] = {}
    for r in rows:
        groups.setdefault((r["policy"], int(r["pool_size"]), r["ranker"]), []).append(r)

    metric_keys = [f"{m}@{k}" for k in POOL_KS for m in ("hr", "ndcg", "recall")] + ["mrr"]
    out: dict[str, Any] = {}
    for (policy, size, ranker), rs in sorted(groups.items()):
        key = f"{policy}|pool{size}|{ranker}"
        entry: dict[str, Any] = {"n": len(rs)}
        for scope in ["overall"] + sorted({str(r.get("kind")) for r in rs}):
            sub = rs if scope == "overall" else [r for r in rs if r.get("kind") == scope]
            if not sub:
                continue
            entry[scope] = {
                m: float(np.mean([float(r.get(m, 0.0) or 0.0) for r in sub]))
                for m in metric_keys
            }
        out[key] = entry
    return out
