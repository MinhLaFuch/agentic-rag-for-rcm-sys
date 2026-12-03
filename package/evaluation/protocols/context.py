"""Protocol pool context: visible universe, category buckets, popularity, histories.

Ported from investigations/protocol_compare/protocol_emulation.py and
parameterized so run_agent_eval / candidate_recall / CLI can share it.

Data anchors (same as run_agent_eval, eval_on=validation):
  - universe = corpus items with first_seen_ts <= as_of (visibility gate)
  - popularity = per-item interaction count in the fit split (causal pre-as_of)
  - categories = deepest item_categories row per item; (domain, main_category)
    and domain buckets over the visible universe
"""

from __future__ import annotations

import sqlite3
from collections import Counter
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

_EMPTY_IDX = np.array([], dtype=np.int64)

DEFAULT_KS = (1, 3, 5, 10, 20)
DEFAULT_SEEDS = tuple(range(5))
DEFAULT_MIN_POOL_SIZE = 100

POOL_MODES = (
    "full_catalog",            # hard: rank the whole visible universe
    "category_coarse",         # soft: primary target's (domain, main_category)
    "category_fine_min100",    # soft: leaf cat, steps up when pool < min_pool_size
    "category_history_coarse", # soft non-oracle: user's majority (domain, main_category)
    "category_query_implied",  # soft non-oracle: request/trajectory-implied categories ∪ history main cat
)

# sampled-pool literature references
SAMPLED_POOL_SPECS = (
    ("pool10_uniform", 10, "uniform"),
    ("pool20_uniform", 20, "uniform"),
    ("pool100_uniform", 100, "uniform"),
    ("pool10_popneg", 10, "popneg"),
    ("pool100_popneg", 100, "popneg"),
    ("pool10_catneg", 10, "catneg"),
    ("pool100_catneg", 100, "catneg"),
)


@dataclass(frozen=True)
class PoolSelection:
    """Resolved evaluation pool for one request."""

    key: tuple
    members: np.ndarray  # item_idx values inside the pool (visible universe subset)
    resolution: str      # how the pool was resolved (leaf_category, fallback_domain, ...)


class ProtocolContext:
    """Shared read-only view of corpus visibility + categories + fit statistics.

    Heavy structures (universe scan, category buckets) are built lazily on the
    first pool selection. User histories are materialized only for users passed
    to ``prepare_users`` / ``ensure_users`` — fit_df can be the full split.
    """

    def __init__(
        self,
        *,
        item2id: Mapping[str, int],
        corpus_db: str | Path,
        fit_df: pd.DataFrame | None = None,
        as_of: int,
        users: Iterable[int] | None = None,
    ) -> None:
        self.item2id = dict(item2id)
        self.id2name = {v: k for k, v in self.item2id.items()}
        self.num_items = len(self.item2id)
        self.corpus_db = str(corpus_db)
        self.as_of = int(as_of)
        self._fit = fit_df
        self._loaded = False

        # lazily built corpus structures
        self._univ_idx: np.ndarray | None = None
        self._cat_map: dict[str, str] = {}
        self._main_cat_map: dict[str, tuple[str, str]] = {}
        self._domain_map: dict[str, str] = {}
        self._univ_cat: np.ndarray | None = None
        self._cat_code: dict[str, int] = {}
        self._code2cat: dict[int, str] = {}
        self._main_members: dict[tuple[str, str], np.ndarray] = {}
        self._domain_members: dict[str, np.ndarray] = {}
        self._cat_members_cache: dict[str | None, np.ndarray] = {}
        self._cat_any_members: dict[str, np.ndarray] = {}
        self._univ_mask: np.ndarray | None = None
        self._sorted_pool_cache: dict[tuple, tuple[np.ndarray, dict[int, int]]] = {}
        self._cat_ranks_cache: dict[tuple, list[int]] = {}

        # lazily built fit structures
        self._pop: np.ndarray | None = None
        self._pop_cdf: np.ndarray | None = None
        self._hist: dict[int, list[tuple[int, int]]] = {}
        self._user_attr_cache: dict[tuple, object] = {}

        if users is not None:
            self.ensure_users(users)

    # ------------------------------------------------------------------ #
    # loading
    # ------------------------------------------------------------------ #

    def _load_corpus(self) -> None:
        if self._loaded:
            return
        conn = sqlite3.connect(f"file:{self.corpus_db}?mode=ro", uri=True)
        try:
            vis_names: list[str] = []
            main_cat_map: dict[str, tuple[str, str]] = {}
            domain_map: dict[str, str] = {}
            for iid, ts, mc, dom in conn.execute(
                "SELECT item_id, first_seen_ts, main_category, domain FROM items"
            ):
                if dom:
                    domain_map[iid] = dom
                    if mc:
                        main_cat_map[iid] = (dom, mc)
                if ts is not None and int(ts) <= self.as_of:
                    vis_names.append(iid)
            # deepest category = last row per item (browse-path order root -> leaf)
            cat_map: dict[str, str] = {}
            cur_item, cur_cat = None, None
            for iid, cat in conn.execute(
                "SELECT item_id, category FROM item_categories ORDER BY item_id, rowid"
            ):
                if iid != cur_item:
                    cur_item, cur_cat = iid, cat
                else:
                    cur_cat = cat
                cat_map[cur_item] = cur_cat  # type: ignore[index]
        finally:
            conn.close()

        self._cat_map = cat_map
        self._main_cat_map = main_cat_map
        self._domain_map = domain_map

        univ_idx = np.array(
            [self.item2id[n] for n in vis_names if n in self.item2id], dtype=np.int64
        )
        self._univ_idx = univ_idx
        n = len(univ_idx)
        univ_cat = np.empty(n, dtype=np.int64)
        main_buckets: dict[tuple[str, str], list[int]] = {}
        domain_buckets: dict[str, list[int]] = {}
        cat_code: dict[str, int] = {}
        for p, i in enumerate(univ_idx):
            iid = self.id2name[int(i)]
            c = cat_map.get(iid)
            if c is None:
                univ_cat[p] = -1
            else:
                if c not in cat_code:
                    cat_code[c] = len(cat_code)
                univ_cat[p] = cat_code[c]
            mc = main_cat_map.get(iid)
            if mc is not None:
                main_buckets.setdefault(mc, []).append(int(i))
            dom = domain_map.get(iid)
            if dom is not None:
                domain_buckets.setdefault(dom, []).append(int(i))
        self._univ_cat = univ_cat
        self._cat_code = cat_code
        self._code2cat = {v: k for k, v in cat_code.items()}
        self._main_members = {
            k: np.array(v, dtype=np.int64) for k, v in main_buckets.items()
        }
        self._domain_members = {
            k: np.array(v, dtype=np.int64) for k, v in domain_buckets.items()
        }
        self._loaded = True
        self._update_pop_cdf()

    def _update_pop_cdf(self) -> None:
        """Build the universe popularity CDF once both pop and universe exist.

        ``_load_popularity`` may run before ``_load_corpus`` (e.g. via
        ``ensure_users`` in ``__init__``); without this the CDF would stay
        None forever and ``draw_popneg`` would silently degrade to uniform.
        """
        if self._pop_cdf is not None or self._pop is None or self._univ_idx is None:
            return
        w = self._pop[self._univ_idx].astype(np.float64)
        w_sum = float(w.sum())
        if w_sum > 0:
            self._pop_cdf = np.cumsum(w) / w_sum

    def _load_popularity(self) -> None:
        if self._pop is not None:
            return
        if self._fit is None:
            self._pop = np.zeros(self.num_items, dtype=np.int64)
            return
        pop = np.zeros(self.num_items, dtype=np.int64)
        vc = self._fit["item_idx"].value_counts()
        pop[vc.index.to_numpy()] = vc.to_numpy()
        self._pop = pop
        self._update_pop_cdf()

    # ------------------------------------------------------------------ #
    # public accessors
    # ------------------------------------------------------------------ #

    @property
    def universe_size(self) -> int:
        self._load_corpus()
        return int(len(self._univ_idx))  # type: ignore[arg-type]

    @property
    def universe_indices(self) -> np.ndarray:
        """item_idx array of the visible universe (first_seen_ts <= as_of)."""
        self._load_corpus()
        return self._univ_idx  # type: ignore[return-value]

    @property
    def popularity_vector(self) -> np.ndarray:
        """Fit-split interaction count per item_idx (causal pre-as_of)."""
        self._load_popularity()
        return self._pop  # type: ignore[return-value]

    def warm(self) -> None:
        """Pre-build corpus + popularity structures."""
        self._load_corpus()
        self._load_popularity()

    def ensure_users(self, users: Iterable[int]) -> None:
        """Materialize fit histories for users not yet loaded."""
        self._load_popularity()
        missing = [int(u) for u in users if int(u) not in self._hist]
        if not missing or self._fit is None:
            for u in missing:
                self._hist.setdefault(int(u), [])
            return
        sub = self._fit[self._fit["user_idx"].isin(missing)]
        if "timestamp" in sub.columns:
            sub = sub.sort_values("timestamp")
        grouped = (
            sub.groupby("user_idx")
            .apply(lambda g: list(zip(g["timestamp"].tolist(), g["item_idx"].tolist())), include_groups=False)
            .to_dict()
        )
        for u in missing:
            self._hist[int(u)] = grouped.get(int(u), [])

    def history_items(self, user_idx: int) -> set[int]:
        return {int(it) for _, it in self._hist.get(int(user_idx), [])}

    def popularity(self, item_idx: int) -> int:
        self._load_popularity()
        return int(self._pop[item_idx])  # type: ignore[index]

    def members_for_category(self, cat: str) -> np.ndarray:
        """Visible-universe items having ANY item_categories row equal to ``cat``.

        Unlike :meth:`members_of_leaf` (deepest row per item only), this matches
        FilterTool ``categories_any`` semantics — request/trajectory-implied
        categories can sit at any taxonomy depth.
        """
        self._load_corpus()
        if cat not in self._cat_any_members:
            conn = sqlite3.connect(f"file:{self.corpus_db}?mode=ro", uri=True)
            try:
                names = [
                    r[0]
                    for r in conn.execute(
                        "SELECT item_id FROM item_categories WHERE category = ?", (cat,)
                    )
                ]
            finally:
                conn.close()
            if self._univ_mask is None:
                mask = np.zeros(self.num_items, dtype=bool)
                mask[self._univ_idx] = True  # type: ignore[index]
                self._univ_mask = mask
            idxs = [self.item2id[n] for n in names if n in self.item2id]
            self._cat_any_members[cat] = np.array(
                [i for i in idxs if self._univ_mask[i]], dtype=np.int64  # type: ignore[index]
            )
        return self._cat_any_members[cat]

    def cat_of_idx(self, item_idx: int) -> str | None:
        return self._cat_map.get(self.id2name.get(int(item_idx), ""))

    def main_cat_of_idx(self, item_idx: int) -> tuple[str, str] | None:
        return self._main_cat_map.get(self.id2name.get(int(item_idx), ""))

    def domain_of_idx(self, item_idx: int) -> str | None:
        return self._domain_map.get(self.id2name.get(int(item_idx), ""))

    def domain_members(self, domain: str) -> np.ndarray:
        """Visible-universe item_idx members of ``domain`` (empty if unknown)."""
        self._load_corpus()
        return self._domain_members.get(domain, _EMPTY_IDX)

    def _majority_attr(self, rows_: list[tuple[int, int]], attr_fn) -> object:
        cnt: Counter = Counter()
        for _, it in rows_:
            val = attr_fn(it)
            if val is not None:
                cnt[val] += 1
        if not cnt:
            return None
        best = max(cnt.values())
        tied = {v for v, n in cnt.items() if n == best}
        if len(tied) == 1:
            return next(iter(tied))
        return next(
            (attr_fn(it) for _, it in reversed(rows_) if attr_fn(it) in tied),
            next(iter(tied)),
        )

    def user_leaf_cat(self, user_idx: int) -> str | None:
        key = ("leaf", int(user_idx))
        if key not in self._user_attr_cache:
            self._user_attr_cache[key] = self._majority_attr(
                self._hist.get(int(user_idx), []), self.cat_of_idx
            )
        return self._user_attr_cache[key]  # type: ignore[return-value]

    def user_main_cat(self, user_idx: int) -> tuple[str, str] | None:
        key = ("main", int(user_idx))
        if key not in self._user_attr_cache:
            self._user_attr_cache[key] = self._majority_attr(
                self._hist.get(int(user_idx), []), self.main_cat_of_idx
            )
        return self._user_attr_cache[key]  # type: ignore[return-value]

    def user_domain(self, user_idx: int) -> str | None:
        key = ("domain", int(user_idx))
        if key not in self._user_attr_cache:
            self._user_attr_cache[key] = self._majority_attr(
                self._hist.get(int(user_idx), []), self.domain_of_idx
            )
        return self._user_attr_cache[key]  # type: ignore[return-value]

    # ------------------------------------------------------------------ #
    # pools
    # ------------------------------------------------------------------ #

    def members_of_leaf(self, cat: str | None) -> np.ndarray:
        self._load_corpus()
        if cat not in self._cat_members_cache:
            code = self._cat_code.get(cat) if cat is not None else None
            mem = (
                self._univ_idx[self._univ_cat == code]  # type: ignore[index]
                if code is not None
                else np.empty(0, dtype=np.int64)
            )
            self._cat_members_cache[cat] = mem
        return self._cat_members_cache[cat]

    def sorted_pool(self, key: tuple, members: np.ndarray) -> tuple[np.ndarray, dict[int, int]]:
        """Popularity-sorted pool (pop desc, item_idx asc) + rank lookup."""
        self._load_popularity()
        if key not in self._sorted_pool_cache:
            o = np.lexsort((members, -self._pop[members]))
            mem_s = members[o]
            self._sorted_pool_cache[key] = (
                mem_s,
                {int(i): r for r, i in enumerate(mem_s)},
            )
        return self._sorted_pool_cache[key]

    def cat_ranks_in_pool(
        self, key: tuple, cat: str, pool_rank_of: dict[int, int]
    ) -> list[int]:
        """Sorted pool-ranks of pool members whose leaf category == cat."""
        ckey = (key, cat)
        if ckey not in self._cat_ranks_cache:
            self._cat_ranks_cache[ckey] = sorted(
                pool_rank_of[int(x)]
                for x in self.members_of_leaf(cat)
                if int(x) in pool_rank_of
            )
        return self._cat_ranks_cache[ckey]

    def select_pool(
        self,
        user_idx: int,
        targets: Sequence[int],
        mode: str,
        *,
        min_pool_size: int = DEFAULT_MIN_POOL_SIZE,
        implied_cats: Sequence[str] | None = None,
    ) -> PoolSelection:
        """Resolve the evaluation pool for one request.

        ``targets`` are item_idx values; the primary target (first) drives
        oracle modes. ``category_history_coarse`` is the non-oracle variant
        driven only by the user's fit history. ``category_query_implied``
        unions the request/trajectory-implied categories (``implied_cats``)
        with the user's majority main category — non-oracle because every
        implied category comes from the request text, its seed item, or the
        agent's own filter arguments, never from the targets.
        """
        self._load_corpus()
        univ = self._univ_idx  # type: ignore[assignment]
        if mode == "full_catalog":
            return PoolSelection(("full",), univ, "full_catalog")

        primary_t = int(targets[0]) if targets else -1

        if mode == "category_history_coarse":
            mc = self.user_main_cat(user_idx)
            if mc is not None and len(self._main_members.get(mc, ())) > 0:
                return PoolSelection(("main", mc), self._main_members[mc], "history_main_category")
            dom = self.user_domain(user_idx)
            if dom is not None and len(self._domain_members.get(dom, ())) > 0:
                return PoolSelection(("domain", dom), self._domain_members[dom], "history_domain_fallback")
            return PoolSelection(("full",), univ, "cold_full_catalog_fallback")

        if mode == "category_query_implied":
            cats = [c for c in dict.fromkeys(implied_cats or ()) if c]
            parts = [self.members_for_category(c) for c in cats]
            used_implied = any(len(p) > 0 for p in parts)
            parts = [p for p in parts if len(p) > 0]
            mc = self.user_main_cat(user_idx)
            used_hist = mc is not None and len(self._main_members.get(mc, ())) > 0
            if used_hist:
                parts.append(self._main_members[mc])  # type: ignore[index]
            if parts:
                members = np.unique(np.concatenate(parts))
                resolution = "+".join(
                    s
                    for s, ok in (
                        ("query_implied", used_implied),
                        ("history_main", used_hist),
                    )
                    if ok
                )
                return PoolSelection(
                    ("implied", tuple(sorted(set(cats))), mc), members, resolution
                )
            dom = self.user_domain(user_idx)
            if dom is not None and len(self._domain_members.get(dom, ())) > 0:
                return PoolSelection(("domain", dom), self._domain_members[dom], "history_domain_fallback")
            return PoolSelection(("full",), univ, "cold_full_catalog_fallback")

        if mode == "category_fine_min100":
            lc = self.cat_of_idx(primary_t)
            lmem = self.members_of_leaf(lc) if lc is not None else np.empty(0, dtype=np.int64)
            if lc is not None and len(lmem) >= min_pool_size:
                return PoolSelection(("leaf", lc), lmem, "leaf_category")
            mc = self.main_cat_of_idx(primary_t)
            mmem = self._main_members.get(mc, np.empty(0, dtype=np.int64)) if mc is not None else np.empty(0, dtype=np.int64)
            if mc is not None and len(mmem) >= min_pool_size:
                return PoolSelection(("main", mc), mmem, "fallback_main_category")
            dom = self.domain_of_idx(primary_t)
            if dom is not None and len(self._domain_members.get(dom, ())) > 0:
                return PoolSelection(("domain", dom), self._domain_members[dom], "fallback_domain")
            return PoolSelection(("full",), univ, "fallback_full_catalog")

        if mode == "category_coarse":
            mc = self.main_cat_of_idx(primary_t)
            mmem = self._main_members.get(mc, np.empty(0, dtype=np.int64)) if mc is not None else np.empty(0, dtype=np.int64)
            if mc is not None and len(mmem) > 0:
                return PoolSelection(("main", mc), mmem, "main_category")
            dom = self.domain_of_idx(primary_t)
            if dom is not None and len(self._domain_members.get(dom, ())) > 0:
                return PoolSelection(("domain", dom), self._domain_members[dom], "fallback_domain")
            return PoolSelection(("full",), univ, "fallback_full_catalog")

        raise ValueError(f"unknown pool mode: {mode!r} (expected one of {POOL_MODES})")

    # ------------------------------------------------------------------ #
    # negative samplers for literature sampled-pool protocols
    # ------------------------------------------------------------------ #

    def draw_uniform(
        self, n: int, rng: np.random.Generator, exclude: set[int] | None = None
    ) -> np.ndarray:
        self._load_corpus()
        univ = self._univ_idx  # type: ignore[assignment]
        seen = set(exclude) if exclude else set()
        res: list[int] = []
        n_univ = len(univ)
        while len(res) < n:
            out = rng.integers(0, n_univ, size=(n - len(res)) * 2)
            for it in univ[out]:
                i = int(it)
                if i not in seen:
                    seen.add(i)
                    res.append(i)
                    if len(res) == n:
                        return np.array(res, dtype=np.int64)
        return np.array(res, dtype=np.int64)

    def draw_popneg(
        self, n: int, rng: np.random.Generator, exclude: set[int] | None = None
    ) -> np.ndarray:
        self._load_popularity()
        self._update_pop_cdf()
        if self._pop_cdf is None:
            return self.draw_uniform(n, rng, exclude=exclude)
        univ = self._univ_idx  # type: ignore[assignment]
        res: list[int] = []
        seen = set(exclude) if exclude else set()
        while len(res) < n:
            u = rng.random((n - len(res)) * 3)
            pos = np.clip(np.searchsorted(self._pop_cdf, u), 0, len(univ) - 1)
            for it in univ[pos]:
                i = int(it)
                if self._pop[i] > 0 and i not in seen:  # type: ignore[index]
                    seen.add(i)
                    res.append(i)
                    if len(res) == n:
                        return np.array(res, dtype=np.int64)
        return np.array(res, dtype=np.int64)

    def draw_catneg(
        self,
        targets: Sequence[int],
        target_cats: Mapping[int, str | None],
        n: int,
        rng: np.random.Generator,
        exclude: set[int],
    ) -> np.ndarray:
        avail_set: list[int] = []
        seen_avail: set[int] = set()
        for t in targets:
            for x in self.members_of_leaf(target_cats.get(int(t))):
                xi = int(x)
                if xi not in exclude and xi not in seen_avail:
                    seen_avail.add(xi)
                    avail_set.append(xi)
        take = min(n, len(avail_set))
        out = [avail_set[i] for i in rng.choice(len(avail_set), size=take, replace=False)] if take else []
        if take < n:
            out.extend(
                self.draw_uniform(n - take, rng, exclude=exclude | set(out)).tolist()
            )
        return np.array(out[:n], dtype=np.int64)
