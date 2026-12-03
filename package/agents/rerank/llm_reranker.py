"""LLM reranker: score retrieved candidates with item text, return best-first order.

Contract (mirrors cloned_repos/memrec/src/models/reranker_llm.py):
  - input: request context (text/kind/user context) + candidate dicts carrying
    item_id, optional prior_score and item metadata (title/store/brand/features/...)
  - one LLM call per rerank() -> strict JSON {"scores": [{item_id, score, rationale}]}
    with score anchored to [0, 1]
  - output: candidate dicts sorted by LLM score desc; items the LLM did not
    score keep their input (prior-score) order at the tail — never fabricated.

Portability: tries response_format json_schema (strict) first via the
provider's optional ``complete_with_response_format`` hook, then json_object,
then a plain-text call with prompt-side JSON extraction. A call that yields no
valid scores raises RerankError — callers must decide the fallback explicitly.
"""

from __future__ import annotations

import json
import re
import time
from typing import Any

from ...api import LLMMessage, LLMProvider, LLMProviderError, LLMResponse
from .rerank_error import RerankError

_RERANK_SCHEMA = {
    "type": "json_schema",
    "json_schema": {
        "name": "llm_rerank_scores",
        "strict": True,
        "schema": {
            "type": "object",
            "properties": {
                "scores": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "properties": {
                            "item_id": {"type": "string"},
                            "score": {"type": "number"},
                            "rationale": {"type": "string"},
                        },
                        "required": ["item_id", "score", "rationale"],
                        "additionalProperties": False,
                    },
                }
            },
            "required": ["scores"],
            "additionalProperties": False,
        },
    },
}

_SCORE_KEYS = ("scores", "ranking", "results")


def _truncate(text: Any, limit: int) -> str:
    s = " ".join(str(text).split()) if text is not None else ""
    return s if len(s) <= limit else s[: limit - 1].rstrip() + "…"


def _candidate_line(cand: dict[str, Any], features_chars: int) -> str:
    """One prompt line per candidate; tolerant to missing/extra fields."""
    parts = [f"Item {cand.get('item_id')}:"]
    title = _truncate(cand.get("title"), 160)
    parts.append(title or "(no title)")
    for key, label in (
        ("brand", "brand"), ("store", "store"), ("main_category", "category"),
        ("domain", "domain"),
    ):
        val = cand.get(key)
        if val:
            parts.append(f"{label}={_truncate(val, 60)}")
    price = cand.get("price")
    if price is not None:
        parts.append(f"price={price}")
    rating = cand.get("average_rating")
    if rating is not None:
        parts.append(f"rating={rating}")
    prior = cand.get("prior_score")
    if prior is not None:
        parts.append(f"prior_score={prior}")
    features = cand.get("features") or cand.get("description")
    if features:
        parts.append(f"features={_truncate(features, features_chars)}")
    return " | ".join(parts)


def _extract_json_object(text: str) -> dict[str, Any] | None:
    """Pull the first JSON object out of a possibly chatty response."""
    text = text.strip()
    try:
        obj = json.loads(text)
        if isinstance(obj, dict):
            return obj
    except json.JSONDecodeError:
        pass
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        try:
            obj = json.loads(match.group(0))
            if isinstance(obj, dict):
                return obj
        except json.JSONDecodeError:
            return None
    return None


def _parse_scores(payload: Any, valid_ids: set[str]) -> dict[str, tuple[float, str]]:
    """Validate the {"scores": [...]} payload; returns item_id -> (score, rationale)."""
    if not isinstance(payload, dict):
        raise ValueError("response is not a JSON object")
    scores = None
    for key in _SCORE_KEYS:
        if isinstance(payload.get(key), list):
            scores = payload[key]
            break
    if scores is None:
        raise ValueError(f"no scores list in response keys {sorted(payload)}")
    out: dict[str, tuple[float, str]] = {}
    for entry in scores:
        if not isinstance(entry, dict):
            continue
        item_id = entry.get("item_id")
        if item_id is None:
            continue
        item_id = str(item_id)
        if item_id not in valid_ids or item_id in out:
            continue
        try:
            score = float(entry.get("score"))
        except (TypeError, ValueError):
            continue
        if score != score:  # NaN
            continue
        score = min(1.0, max(0.0, score))
        out[item_id] = (score, str(entry.get("rationale") or ""))
    if not out:
        raise ValueError("no valid score entries for candidate ids")
    return out


class LLMReranker:
    """One LLM call scores a candidate list; returns it best-first.

    ``llm`` is any package.api.LLMProvider. ``model`` is accepted for
    provenance/logging only — the provider already carries its model; build a
    dedicated provider (build_llm_provider with a model override) when the
    rerank model must differ from the planner's.
    """

    def __init__(
        self,
        llm: LLMProvider,
        *,
        candidate_cap: int = 50,
        features_chars: int = 200,
        temperature: float = 0.0,
        max_tokens: int = 4000,
        model: str | None = None,
    ) -> None:
        if candidate_cap <= 0:
            raise ValueError("candidate_cap must be > 0")
        self.llm = llm
        self.candidate_cap = int(candidate_cap)
        self.features_chars = int(features_chars)
        self.temperature = float(temperature)
        self.max_tokens = int(max_tokens)
        self.model = model or getattr(llm, "model_name", None) or getattr(llm, "_model", None)
        self.last_usage: dict[str, Any] = {}
        self.stats: dict[str, int] = {
            "calls": 0, "requests": 0, "parse_failures": 0,
            "schema_attempts": 0, "json_object_attempts": 0, "text_attempts": 0,
        }

    # ------------------------------------------------------------------ #
    # prompt
    # ------------------------------------------------------------------ #

    def _system_prompt(self) -> str:
        return (
            "You are the final ranking stage of a recommender system. "
            "Score how well each candidate item matches the user's request, "
            "using the request text, the user's context/history when given, "
            "and each item's metadata (title, brand, store, category, price, "
            "rating, features, and the prior retrieval score).\n"
            "Anchor scores to [0, 1]: 1.0 = perfect match for this request, "
            "0.5 = plausible but generic, 0.0 = irrelevant. "
            "Use the full range; do not cluster everything near 0.5.\n"
            'Respond with ONLY a JSON object: {"scores": [{"item_id": "...", '
            '"score": <0..1>, "rationale": "<short reason>"}, ...]} '
            "containing exactly one entry per candidate item_id."
        )

    def build_messages(
        self,
        request_context: dict[str, Any],
        candidates: list[dict[str, Any]],
    ) -> list[LLMMessage]:
        ctx_lines = [f"Request kind: {request_context.get('kind') or 'unknown'}"]
        text = request_context.get("request_text") or request_context.get("text") or ""
        ctx_lines.append(f"User request: {text}")
        user_ctx = request_context.get("user_context")
        if user_ctx:
            ctx_lines.append("User context (recent purchases/interactions):")
            ctx_lines.append(str(user_ctx))
        seed = request_context.get("seed_item_id")
        if seed:
            ctx_lines.append(f"Reference/seed item the user mentioned: {seed}")

        lines = [_candidate_line(c, self.features_chars) for c in candidates]
        user = "\n".join(ctx_lines) + "\n\nCandidates:\n" + "\n".join(lines)
        return [
            LLMMessage(role="system", content=self._system_prompt()),
            LLMMessage(role="user", content=user),
        ]

    # ------------------------------------------------------------------ #
    # LLM call with response-format fallback chain
    # ------------------------------------------------------------------ #

    def _try_complete(self, messages: list[LLMMessage], response_format: Any) -> LLMResponse:
        """One completion attempt; ``response_format`` is a raw API dict or None."""
        if response_format is not None:
            hook = getattr(self.llm, "complete_with_response_format", None)
            if hook is not None:
                return hook(
                    messages,
                    response_format=response_format,
                    temperature=self.temperature,
                    max_tokens=self.max_tokens,
                )
            # Provider without the hook: only json_object is expressible.
            if response_format.get("type") == "json_object":
                return self.llm.complete(
                    messages, temperature=self.temperature,
                    max_tokens=self.max_tokens, response_format_json=True,
                )
            raise LLMProviderError(
                f"{type(self.llm).__name__} cannot send response_format {response_format.get('type')!r}"
            )
        return self.llm.complete(
            messages, temperature=self.temperature,
            max_tokens=self.max_tokens, response_format_json=False,
        )

    def _score_candidates(
        self, messages: list[LLMMessage], valid_ids: set[str]
    ) -> dict[str, tuple[float, str]]:
        """Fallback chain: json_schema strict -> json_object -> prompt-parse."""
        attempts = [
            (_RERANK_SCHEMA, "schema_attempts"),
            ({"type": "json_object"}, "json_object_attempts"),
            (None, "text_attempts"),
        ]
        last_exc: Exception | None = None
        for response_format, stat_key in attempts:
            try:
                resp = self._try_complete(messages, response_format)
            except LLMProviderError as exc:
                last_exc = exc
                continue
            self.stats["calls"] += 1
            self.stats[stat_key] += 1
            self.last_usage = {
                "prompt_tokens": resp.prompt_tokens,
                "completion_tokens": resp.completion_tokens,
                "latency_seconds": resp.latency_seconds,
                "model": resp.model_name,
                "format": (response_format or {}).get("type", "text"),
            }
            try:
                payload = _extract_json_object(resp.text) if response_format is None else json.loads(resp.text)
                return _parse_scores(payload, valid_ids)
            except (json.JSONDecodeError, ValueError) as exc:
                self.stats["parse_failures"] += 1
                last_exc = exc
                continue
        raise RerankError(
            f"LLM rerank failed after {len(attempts)} format attempts: {last_exc}"
        )

    # ------------------------------------------------------------------ #
    # public API
    # ------------------------------------------------------------------ #

    def rerank(
        self,
        request_context: dict[str, Any],
        candidates: list[dict[str, Any]],
    ) -> list[dict[str, Any]]:
        """Return candidates best-first per LLM scores.

        ``candidates`` items need ``item_id``; ``prior_score``/metadata fields
        are used for the prompt and for ordering candidates the LLM did not
        score (they keep input order at the tail — no fabricated 0.5 scores).
        Raises RerankError when no valid score set can be obtained.
        """
        if not candidates:
            return []
        capped = list(candidates[: self.candidate_cap])
        valid_ids = {str(c.get("item_id")) for c in capped if c.get("item_id") is not None}
        if not valid_ids:
            return list(capped)

        self.stats["requests"] += 1
        t0 = time.perf_counter()
        messages = self.build_messages(request_context, capped)
        scores = self._score_candidates(messages, valid_ids)
        self.last_usage["rerank_seconds"] = round(time.perf_counter() - t0, 3)
        self.last_usage["n_scored"] = len(scores)
        self.last_usage["n_candidates"] = len(capped)

        scored = []
        unscored = []
        for i, cand in enumerate(capped):
            iid = str(cand.get("item_id"))
            if iid in scores:
                score, rationale = scores[iid]
                scored.append((score, i, {**cand, "llm_score": score, "llm_rationale": rationale}))
            else:
                unscored.append({**cand, "llm_score": None})
        scored.sort(key=lambda t: (-t[0], t[1]))
        return [c for _, _, c in scored] + unscored
