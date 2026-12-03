"""Flag-gated LLM rerank applied to PlanExecutor results before composition.

Runs after tool execution, before answer composition: finds the step whose
rows ``extract_recommendations`` would show the user, scores those candidates
with the LLM (item text via ItemTextLoader), and rewrites the step's row list
in LLM-score order so both ``traj["recommended"]`` and the answer composer see
the reranked order. Any failure leaves the original order untouched and is
reported in the returned info dict — the rerank stage never sinks a request.
"""

from __future__ import annotations

from typing import Any

from ...api import LLMProviderError
from ..results.extract_recommendations import _GROUPS, _ROWS_KEY
from .item_text_loader import ItemTextLoader
from .llm_reranker import LLMReranker
from .rerank_error import RerankError


def _find_source(results: list[dict[str, Any]]) -> tuple[dict[str, Any], str] | None:
    """The (step, row_key) extract_recommendations would read, or None."""
    for group in _GROUPS:
        for r in reversed(results):
            if r.get("ok") and r.get("tool") in group:
                key = _ROWS_KEY.get(r["tool"], "candidates")
                rows = (r.get("data") or {}).get(key)
                if isinstance(rows, list) and any(
                    isinstance(x, dict) and isinstance(x.get("item_id"), str) for x in rows
                ):
                    return r, key
    return None


def apply_llm_rerank(
    results: list[dict[str, Any]],
    request_context: dict[str, Any],
    *,
    reranker: LLMReranker,
    item_loader: ItemTextLoader,
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """Rerank the recommendation source rows in-place; return (results, info).

    ``info`` always records what happened: ``applied`` False + ``reason`` when
    the stage was skipped or failed, ``usage``/``n_candidates`` on success.
    """
    info: dict[str, Any] = {"applied": False, "reason": None}
    found = _find_source(results)
    if found is None:
        info["reason"] = "no_recommendation_source"
        return results, info
    step, row_key = found
    rows = [r for r in (step.get("data") or {}).get(row_key) or [] if isinstance(r, dict)]
    item_ids = [str(r["item_id"]) for r in rows if isinstance(r.get("item_id"), str)]
    if not item_ids:
        info["reason"] = "no_item_ids"
        return results, info

    try:
        meta = item_loader.get_many(item_ids[: reranker.candidate_cap])
    except Exception as exc:  # noqa: BLE001 — metadata fetch must not sink the agent
        info.update(reason=f"item_text_error:{type(exc).__name__}:{exc}")
        return results, info

    candidates = []
    for row in rows[: reranker.candidate_cap]:
        iid = row.get("item_id")
        if not isinstance(iid, str):
            continue
        m = meta.get(iid, {})
        candidates.append({
            "item_id": iid,
            "prior_score": row.get("score"),
            **{k: v for k, v in m.items() if k != "item_id" and v is not None},
        })
    if not candidates:
        info["reason"] = "no_candidates"
        return results, info

    try:
        ranked = reranker.rerank(request_context, candidates)
    except (RerankError, LLMProviderError, ValueError) as exc:
        info.update(reason=f"rerank_error:{type(exc).__name__}:{exc}", usage=dict(reranker.last_usage))
        return results, info
    except Exception as exc:  # noqa: BLE001 — last-resort guard for the eval path
        info.update(reason=f"rerank_error:{type(exc).__name__}:{exc}", usage=dict(reranker.last_usage))
        return results, info

    # Rewrite the step's rows: LLM-scored items first (score desc), then rows
    # the LLM did not score, keeping their original order. `rank` fields are
    # renumbered so downstream consumers see a consistent ordering.
    order = {str(c["item_id"]): i for i, c in enumerate(ranked)}
    llm_score = {str(c["item_id"]): c.get("llm_score") for c in ranked}

    # Scored rows sort by LLM score desc (ties -> LLM rank); unscored/unknown
    # rows keep their original relative order at the tail.
    def keyed(item: tuple[int, dict[str, Any]]) -> tuple[int, float, int]:
        idx, row = item
        iid = str(row.get("item_id"))
        pos = order.get(iid)
        if pos is None:
            return (1, 0.0, idx)
        score = llm_score.get(iid)
        return (0, -(score if score is not None else 0.0), pos)

    new_rows = [row for _, row in sorted(enumerate(rows), key=keyed)]
    for rank, row in enumerate(new_rows, start=1):
        if "rank" in row:
            row["rank"] = rank
    step.setdefault("data", {})[row_key] = new_rows
    info.update(
        applied=True,
        n_candidates=len(candidates),
        n_rows=len(new_rows),
        usage=dict(reranker.last_usage),
        stats=dict(reranker.stats),
    )
    return results, info
