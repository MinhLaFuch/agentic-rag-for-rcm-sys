"""SoftFilterTool: soft-constraint retrieval inspired by InteRecAgent's SimilarItemTool.

Hard vs soft (see configs/agent/prompts.yaml ``soft_filter_block``):

- HARD constraints are exact, SQL-checkable facts — FilterTool excludes
  non-matching items entirely (and can return an empty pool).
- SOFT constraints are preferences, similarity, or taste. This tool NEVER
  hard-excludes on them: every constraint becomes a per-candidate score in
  [0, 1], candidates are ranked by a blend of seed similarity and soft
  satisfaction, and the result degrades to top-popular/top-similar instead of
  coming back empty. The only exceptions are the ``exclude_*`` filter keys,
  which stay hard exclusions ("never show me X" is a hard intent).

Candidate pool sources, in priority order:
  1. ``candidates`` — an earlier step's output ("$1.candidates", "$union.candidates")
  2. ``items`` — seed item ids; the pool is their top ItemKNN neighbours
  3. neither — a popularity-ordered slice of the catalog (``query``/``filters``
     still re-rank it, so a purely descriptive request works too)
"""

from __future__ import annotations

import re
from typing import Any, Sequence

import numpy as np
from scipy import sparse

from ..base import (
    Tool,
    ToolCallLogger,
    ToolInputError,
    candidate_ids,
    check_top_k,
    validate_list_like,
)
from .._limits import ITEM_CF_DEFAULT_TOP_K, MAX_CANDIDATES
from .._schema import FILTER_KEYS, ITEM_COLUMNS
from ..sql.compile_filters import _as_float, _as_int, _as_list
from .candidate_trace import record_generation
from package.corpus import ItemCorpus

# IN-clause batch size for attribute fetches (mirrors corpus._schema.QUERY_CHUNK_SIZE;
# kept local so tools never import a `_` module of another package — layout rule).
_ID_CHUNK = 500

# Soft-satisfaction weight vs seed-similarity weight when both signals exist.
_SIM_WEIGHT = 0.5
_SOFT_WEIGHT = 0.5

# Filter keys applied as HARD exclusions even in soft mode: "never recommend X".
_HARD_EXCLUDE_KEYS = ("exclude_item_ids", "exclude_categories_any", "exclude_categories_all")

_TOKEN_RE = re.compile(r"[\w]+", re.UNICODE)


def _tokens(text: str) -> list[str]:
    return [t for t in _TOKEN_RE.findall(text.lower()) if len(t) >= 3]


class SoftFilterTool(Tool):
    """
    Retrieve candidates by SOFT constraints: seed-item similarity (ItemKNN),
    partial satisfaction of FilterTool-style ``filters``, and keyword overlap
    with ``query``. Unlike FilterTool nothing is excluded for missing a soft
    constraint — items simply score lower — so the tool degrades to
    top-similar/top-popular candidates instead of returning an empty pool.

    ``exclude_item_ids`` / ``exclude_categories_any`` /
    ``exclude_categories_all`` remain hard exclusions.
    """

    name = "SoftFilterTool"
    description = (
        "Retrieve candidates by SOFT intent: similarity to seed items, partial matches on "
        "preference filters (same keys as FilterTool filters), and keyword overlap with `query`. "
        "Soft filters only lower a candidate's score — they never exclude it — so this tool "
        "rarely returns empty. Use it for 'similar to / style of / something like / vibe' requests "
        "and descriptive preferences; use FilterTool for hard requirements (exact category, hard "
        "price limit, exclusions). exclude_* filter keys still exclude for real. "
        "Output `candidates` feeds RankTool like FilterTool's."
    )
    input_schema = {
        "items": "list[str] | None  -- seed item ids for similarity (e.g. '$S.shown_items', a LookupTool result); optional",
        "candidates": "list[str | {item_id: str}] | None  -- re-score an earlier pool, e.g. '$1.candidates' or '$union.candidates'; optional",
        "filters": "dict | None  -- same keys as FilterTool filters, but scored as soft preferences; exclude_* keys stay hard",
        "query": "str | None  -- a few keywords describing the vibe/style; boosts candidates whose text contains them",
        "top_k": f"int (<= {MAX_CANDIDATES}, default {ITEM_CF_DEFAULT_TOP_K})",
    }
    output_schema = {
        "candidates": "list[{item_id, ..., score, similarity?, soft_score?, domain}]  -- best soft match first",
        "pool_size": "int  -- candidates considered before the top_k cut",
        "scored_count": "int",
        "unknown_items": "list[str]  -- seed ids unknown to the CF model",
        "dropped_by_hard_excludes": "int",
        "note": "str | None  -- explanation when candidates are empty or degraded",
    }

    def __init__(
        self,
        model: Any,
        item2id: dict[str, int],
        corpus: ItemCorpus,
        logger: ToolCallLogger | None = None,
    ) -> None:
        super().__init__(logger)
        similarity = getattr(model, "similarity", None)
        if similarity is None:
            raise TypeError("model must be a fitted ItemKNNRecommender (missing `.similarity`)")
        self.similarity: sparse.csr_matrix = similarity.tocsr()
        self.item2id = item2id
        valid_idx = [v for v in item2id.values() if v >= 0]
        if len(valid_idx) != len(set(valid_idx)):
            raise ValueError("item2id has duplicate indices: every item must map to a unique index")
        self.idx2item: dict[int, str] = {v: k for k, v in item2id.items()}
        self.corpus = corpus

    # ------------------------------------------------------------------ #
    # public entry point
    # ------------------------------------------------------------------ #

    def execute(
        self,
        items: Any = None,
        candidates: Any = None,
        filters: dict[str, Any] | None = None,
        query: str | None = None,
        top_k: int = ITEM_CF_DEFAULT_TOP_K,
    ) -> dict[str, Any]:
        top_k = check_top_k(top_k, name="top_k")

        seeds = self._validate_seeds(items)
        pool_ids = self._input_pool_ids(candidates)
        soft_filters = self._validate_filters(filters)
        keywords = self._validate_query(query)

        if not seeds and pool_ids is None and not soft_filters and keywords is None:
            raise ToolInputError(
                "SoftFilterTool needs at least one signal: `items` (seeds), `candidates` "
                "(a previous step's pool), `filters` (soft preferences), or `query` (keywords)."
            )

        # Similarity signal over the whole vocabulary (same reduction as SimilarTool).
        sim_by_id, unknown_items = self._seed_similarities(seeds)

        pool_n = min(max(top_k * 5, 50), MAX_CANDIDATES)
        pool = self._build_pool(pool_ids, sim_by_id, pool_n)

        rows, cats = self._fetch_attributes(pool)
        hard_dropped = self._apply_hard_excludes(rows, cats, soft_filters)
        if not rows:
            # Never return empty while the catalog has items: retry once with the
            # popularity pool ignoring the (possibly over-specific) candidate list.
            pool = self._fallback_pool(pool_n)
            rows, cats = self._fetch_attributes(pool)
            hard_dropped = self._apply_hard_excludes(rows, cats, soft_filters)

        scored = self._score(rows, cats, sim_by_id, soft_filters, keywords)
        scored.sort(key=lambda e: (-e["score"], e["item_id"]))
        out_candidates = scored[:top_k]

        note = None
        if not out_candidates:
            note = "no candidates survived the hard exclude_* filters"
        elif len(scored) < len(pool):
            note = (
                f"{len(pool) - len(scored)} pool item(s) were not in the item catalog "
                "or were removed by the hard exclude_* filters"
            )

        result = {
            "candidates": out_candidates,
            "pool_size": len(pool),
            "scored_count": len(scored),
            "unknown_items": unknown_items,
            "dropped_by_hard_excludes": hard_dropped,
            "note": note,
        }
        return record_generation(
            result, "soft_filtered", item_ids=[c["item_id"] for c in out_candidates]
        )

    # ------------------------------------------------------------------ #
    # input validation
    # ------------------------------------------------------------------ #

    def _validate_seeds(self, items: Any) -> list[str]:
        if items is None:
            return []
        items = validate_list_like(items, "items")
        bad = [s for s in items if not isinstance(s, str) or not s.strip()]
        if bad:
            raise ToolInputError(f"`items` must be a list of non-empty item id strings, got invalid element(s): {bad!r}")
        return list(dict.fromkeys(items))

    def _input_pool_ids(self, candidates: Any) -> list[str] | None:
        """None = no pool given; [] = explicitly empty pool (treated as no pool)."""
        if candidates is None:
            return None
        ids = candidate_ids(candidates)
        return ids or None

    def _validate_filters(self, filters: Any) -> dict[str, Any]:
        if filters is None:
            return {}
        if not isinstance(filters, dict):
            raise ToolInputError(f"`filters` must be a dictionary, got {type(filters).__name__}")
        unknown = set(filters) - FILTER_KEYS
        if unknown:
            raise ToolInputError(f"unknown filter(s) {sorted(unknown)}; allowed: {sorted(FILTER_KEYS)}")
        # Light type validation on the values we actually read; unknown category
        # names simply score 0 (soft!) instead of raising like FilterTool does.
        for key in ("price_min", "price_max", "min_rating", "min_rating_number"):
            if filters.get(key) is not None:
                _as_float(filters[key], key) if key != "min_rating_number" else _as_int(filters[key], key)
        if filters.get("include_missing_price") is not None and not isinstance(filters["include_missing_price"], bool):
            raise ToolInputError(f"include_missing_price must be a boolean, got {filters['include_missing_price']!r}")
        if filters.get("title_contains") is not None and not isinstance(filters["title_contains"], str):
            raise ToolInputError(f"title_contains must be a string, got {type(filters['title_contains']).__name__}")
        return filters

    def _validate_query(self, query: Any) -> list[str] | None:
        if query is None:
            return None
        if not isinstance(query, str):
            raise ToolInputError(f"`query` must be a string, got {type(query).__name__}")
        tokens = list(dict.fromkeys(_tokens(query)))
        return tokens or None

    # ------------------------------------------------------------------ #
    # pool construction
    # ------------------------------------------------------------------ #

    def _seed_similarities(self, seeds: list[str]) -> tuple[dict[str, float], list[str]]:
        """Summed ItemKNN similarity per item id (same reduction as SimilarTool)."""
        if not seeds:
            return {}, []
        n = self.similarity.shape[0]
        temporal_policy = getattr(self.corpus, "_evaluation_metadata_policy", None) or {}
        visible = (set(self.corpus.item_domains(seeds))
                   if temporal_policy.get("first_seen_filter") else set())
        enforce = temporal_policy.get("first_seen_filter")

        def is_row(s: str) -> bool:
            return (s in self.item2id and 0 <= self.item2id[s] < n
                    and (not enforce or s in visible))

        seed_idx = [self.item2id[s] for s in seeds if is_row(s)]
        unknown = [s for s in seeds if not is_row(s)]
        if not seed_idx:
            return {}, unknown

        coo = self.similarity[seed_idx].tocoo()
        cols, inverse = np.unique(coo.col, return_inverse=True)
        scores = np.bincount(inverse, weights=coo.data, minlength=len(cols))
        out = {
            self.idx2item[int(c)]: float(s)
            for c, s in zip(cols, scores)
            if int(c) in self.idx2item
        }
        # A seed's similarity to itself is ~0 anyway (diag removed at fit); drop
        # exact seed ids so "similar to X" never returns X itself.
        for s in seeds:
            out.pop(s, None)
        return out, unknown

    def _build_pool(
        self,
        pool_ids: list[str] | None,
        sim_by_id: dict[str, float],
        pool_n: int,
    ) -> list[str]:
        if pool_ids:
            return list(dict.fromkeys(pool_ids))
        if sim_by_id:
            order = sorted(sim_by_id, key=lambda i: (-sim_by_id[i], i))
            return order[:pool_n]
        return self._fallback_pool(pool_n)

    def _fallback_pool(self, pool_n: int) -> list[str]:
        """Popularity-ish slice of the catalog; ordering degrades to item_id when masked."""
        policy = getattr(self.corpus, "_evaluation_metadata_policy", None) or {}
        masked = set(policy.get("masked_fields") or ())
        if "rating_number" in masked:
            # No causal popularity ordering implemented here: deterministic order.
            sql = f"SELECT {', '.join(ITEM_COLUMNS)} FROM items ORDER BY item_id"
        else:
            sql = (
                f"SELECT {', '.join(ITEM_COLUMNS)} FROM items "
                "ORDER BY rating_number IS NULL, rating_number DESC, item_id"
            )
        rows, _ = self.corpus.select(sql, (), max_rows=pool_n)
        return [r["item_id"] for r in rows]

    # ------------------------------------------------------------------ #
    # attribute fetch + hard excludes
    # ------------------------------------------------------------------ #

    def _fetch_attributes(self, pool: list[str]) -> tuple[dict[str, dict[str, Any]], dict[str, set[str]]]:
        rows: dict[str, dict[str, Any]] = {}
        ids = list(dict.fromkeys(pool))
        for i in range(0, len(ids), _ID_CHUNK):
            chunk = ids[i : i + _ID_CHUNK]
            marks = ",".join("?" * len(chunk))
            fetched, _ = self.corpus.select(
                f"SELECT {', '.join(ITEM_COLUMNS)} FROM items WHERE item_id IN ({marks})",
                chunk,
                max_rows=len(chunk),
            )
            for r in fetched:
                rows[r["item_id"]] = r
        cats: dict[str, set[str]] = {iid: set() for iid in rows}
        for i in range(0, len(ids), _ID_CHUNK):
            chunk = ids[i : i + _ID_CHUNK]
            marks = ",".join("?" * len(chunk))
            fetched, _ = self.corpus.select(
                f"SELECT item_id, category FROM item_categories WHERE item_id IN ({marks})",
                chunk,
                max_rows=50_000,
            )
            for r in fetched:
                if r["item_id"] in cats:
                    cats[r["item_id"]].add(r["category"])
        return rows, cats

    def _norm_categories(self, cats: Sequence[Any]) -> list[str]:
        """Best-effort case normalization; unknown names are kept (they score 0)."""
        out = []
        for c in _as_list(cats, "categories"):
            if not isinstance(c, str):
                continue
            canonical = self.corpus.normalize_category_case(c)
            out.append(canonical if canonical else c)
        return list(dict.fromkeys(out))

    def _apply_hard_excludes(
        self,
        rows: dict[str, dict[str, Any]],
        cats: dict[str, set[str]],
        filters: dict[str, Any],
    ) -> int:
        """Drop rows matching exclude_* keys. Returns the number dropped."""
        drop_ids = set(_as_list(filters.get("exclude_item_ids") or [], "exclude_item_ids"))
        excl_any = set(self._norm_categories(filters.get("exclude_categories_any") or []))
        excl_all_raw = list(dict.fromkeys(_as_list(filters.get("exclude_categories_all") or [], "exclude_categories_all")))
        excl_all = set(self._norm_categories(excl_all_raw))
        dropped = 0
        for iid in list(rows):
            item_cats = cats.get(iid, set())
            if iid in drop_ids or (excl_any and item_cats & excl_any):
                del rows[iid]
                dropped += 1
                continue
            if excl_all and excl_all <= item_cats:
                del rows[iid]
                dropped += 1
        return dropped

    # ------------------------------------------------------------------ #
    # soft scoring
    # ------------------------------------------------------------------ #

    def _group_scores(
        self,
        row: dict[str, Any],
        cats: set[str],
        filters: dict[str, Any],
    ) -> tuple[list[float], int]:
        """Score each present soft filter group in [0, 1]; returns (scores, n_groups)."""
        scores: list[float] = []
        f = filters

        if f.get("domain"):
            domains = {d for d in _as_list(f["domain"], "domain") if isinstance(d, str)}
            if domains:
                scores.append(1.0 if row.get("domain") in domains else 0.0)

        if f.get("categories_any"):
            want = self._norm_categories(f["categories_any"])
            if want:
                scores.append(len(set(want) & cats) / len(want))
        if f.get("categories_all"):
            want = self._norm_categories(f["categories_all"])
            if want:
                scores.append(len(set(want) & cats) / len(want))

        price_min = f.get("price_min")
        price_max = f.get("price_max")
        if price_min is not None or price_max is not None:
            price = row.get("price")
            if price is None:
                scores.append(1.0 if f.get("include_missing_price") else 0.0)
            else:
                ok = True
                if price_min is not None and not (float(price) >= _as_float(price_min, "price_min")):
                    ok = False
                if price_max is not None and not (float(price) <= _as_float(price_max, "price_max")):
                    ok = False
                scores.append(1.0 if ok else 0.0)

        if f.get("min_rating") is not None:
            rating = row.get("average_rating")
            scores.append(1.0 if rating is not None and float(rating) >= _as_float(f["min_rating"], "min_rating") else 0.0)
        if f.get("min_rating_number") is not None:
            rn = row.get("rating_number")
            scores.append(1.0 if rn is not None and float(rn) >= _as_int(f["min_rating_number"], "min_rating_number") else 0.0)

        if f.get("store"):
            stores = {_ascii_lower(s) for s in _as_list(f["store"], "store") if isinstance(s, str)}
            store = row.get("store")
            scores.append(1.0 if isinstance(store, str) and _ascii_lower(store) in stores else 0.0)

        if f.get("title_contains"):
            needle = str(f["title_contains"]).lower()
            title = str(row.get("title") or "").lower()
            scores.append(1.0 if needle and needle in title else 0.0)

        return scores, len(scores)

    def _text_overlap(self, row: dict[str, Any], cats: set[str], keywords: list[str] | None) -> float | None:
        if not keywords:
            return None
        blob = " ".join(
            str(row.get(c) or "")
            for c in ("title", "store", "brand", "main_category", "features")
        ).lower() + " " + " ".join(sorted(cats)).lower()
        hits = sum(1 for t in keywords if t in blob)
        return hits / len(keywords)

    def _score(
        self,
        rows: dict[str, dict[str, Any]],
        cats: dict[str, set[str]],
        sim_by_id: dict[str, float],
        filters: dict[str, Any],
        keywords: list[str] | None,
    ) -> list[dict[str, Any]]:
        max_sim = max(sim_by_id.values()) if sim_by_id else 0.0
        out: list[dict[str, Any]] = []
        for iid, row in rows.items():
            group_scores, n_groups = self._group_scores(row, cats.get(iid, set()), filters)
            overlap = self._text_overlap(row, cats.get(iid, set()), keywords)
            if overlap is not None:
                group_scores.append(overlap)
                n_groups += 1
            soft_score = sum(group_scores) / n_groups if n_groups else None

            sim = sim_by_id.get(iid)
            sim_norm = (sim / max_sim) if (sim is not None and max_sim > 0) else None

            weight = 0.0
            acc = 0.0
            if sim_norm is not None:
                weight += _SIM_WEIGHT
                acc += _SIM_WEIGHT * sim_norm
            if soft_score is not None:
                weight += _SOFT_WEIGHT
                acc += _SOFT_WEIGHT * soft_score
            score = acc / weight if weight else 0.0

            entry = dict(row)
            entry["score"] = float(score)
            if sim is not None:
                entry["similarity"] = float(sim)
            if soft_score is not None:
                entry["soft_score"] = float(soft_score)
                entry["soft_groups"] = n_groups
            out.append(entry)
        return out


_ASCII_LOWER = {c: c + 32 for c in range(ord("A"), ord("Z") + 1)}


def _ascii_lower(text: str) -> str:
    """Lower-case ASCII letters only: exactly what SQLite's LOWER() does."""
    return text.translate(_ASCII_LOWER)
