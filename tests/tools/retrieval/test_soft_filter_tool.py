"""SoftFilterTool: soft constraints score candidates, never hard-exclude (except exclude_*).

Uses the shared "tiny world" fixture (tests/tools/conftest.py):

    idx  item_id        title                      categories              price  rating  n_ratings  store
    0    Games::A1      Quiet Mechanical Keyboard  [Computers, Keyboards]  49.99  4.5     120        Keychron
    1    Games::B2      Wireless Gaming Mouse      "Computers"             29.5   4.3     80         Logi
    2    Games::C3      Gaming Headset             [Audio]                 NULL   4.0     40         Logi
    3    Games::D4      Retro Console              None                    99.0   NULL    NULL       None
    4    Toys::A1       Wooden Puzzle Game         [Puzzles, Toys]         15.0   4.7     300        Hape
    5    Toys::E5       Building Blocks Set        "Toys"                  22.0   4.6     500        Hape
"""

import pandas as pd
import pytest

from package.recommenders import ItemKNNRecommender
from package.tools import FilterTool, SoftFilterTool

GAMES = ["Games::A1", "Games::B2", "Games::C3", "Games::D4"]
TOYS = ["Toys::A1", "Toys::E5"]


@pytest.fixture
def soft_tool(world):
    knn = ItemKNNRecommender(5).fit(world.interactions)
    return SoftFilterTool(knn, world.item2id, corpus=world.corpus)


def _ids(result):
    assert result.ok, result.error
    return [c["item_id"] for c in result.data["candidates"]]


# ------------------------------------------------------------------ seeds
def test_seed_similarity_returns_neighbors_without_seed(soft_tool):
    res = soft_tool(items=["Toys::A1"], top_k=3)
    ids = _ids(res)
    assert ids and "Toys::A1" not in ids  # a seed is never its own recommendation
    assert all("similarity" in c for c in res.data["candidates"])
    # candidates come back best-similarity-first; the co-interacted toy is in the pool
    sims = [c["similarity"] for c in res.data["candidates"]]
    assert sims == sorted(sims, reverse=True)
    assert "Toys::E5" in ids


def test_unknown_seed_reported_not_fatal(soft_tool):
    res = soft_tool(items=["Games::A1", "Games::nope"], top_k=3)
    assert res.ok
    assert res.data["unknown_items"] == ["Games::nope"]
    assert res.data["candidates"]


# ------------------------------------------------------- soft filters
def test_soft_category_filter_never_returns_empty(soft_tool):
    # No Games item has the Puzzles category; a hard FilterTool would return [].
    res = soft_tool(filters={"domain": "Games", "categories_any": ["Puzzles"]}, top_k=4)
    ids = _ids(res)
    assert len(ids) == 4  # degraded to top candidates instead of empty
    top = res.data["candidates"][0]
    assert top["soft_score"] == pytest.approx(0.5)  # domain satisfied, category not


def test_soft_filter_prefers_matching_candidate(soft_tool):
    res = soft_tool(filters={"categories_any": ["Puzzles"]}, top_k=3)
    assert _ids(res)[0] == "Toys::A1"  # the only Puzzles item scores highest
    assert res.data["candidates"][0]["soft_score"] == pytest.approx(1.0)


def test_query_keywords_boost_matching_title(soft_tool):
    res = soft_tool(candidates=["Games::A1", "Toys::A1"], query="puzzle wooden", top_k=2)
    assert _ids(res)[0] == "Toys::A1"
    assert res.data["candidates"][0]["soft_score"] == pytest.approx(1.0)


def test_hard_excludes_still_exclude(soft_tool):
    res = soft_tool(
        candidates=["Games::A1", "Games::B2", "Toys::A1"],
        filters={"exclude_item_ids": ["Toys::A1"], "exclude_categories_any": ["Keyboards"]},
        top_k=5,
    )
    ids = _ids(res)
    assert "Toys::A1" not in ids and "Games::A1" not in ids  # Toys excluded by id, A1 by category
    assert ids == ["Games::B2"]  # the only survivor of the provided pool
    assert res.data["dropped_by_hard_excludes"] == 2


def test_fallback_pool_still_honors_hard_excludes(soft_tool):
    # The provided pool is fully excluded -> the popularity fallback runs, and
    # the same hard excludes apply there too (Games::D4 has no categories).
    res = soft_tool(
        candidates=["Games::A1"],
        filters={"exclude_categories_any": ["Computers", "Audio", "Puzzles", "Toys"]},
        top_k=3,
    )
    assert res.ok
    ids = _ids(res)
    assert ids == ["Games::D4"]  # the only catalog item with none of those categories
    assert "Games::A1" not in ids


def test_no_signal_is_rejected(soft_tool):
    assert not soft_tool().ok
    assert not soft_tool(filters={}, query="   ").ok


def test_unknown_filter_key_rejected(soft_tool):
    res = soft_tool(filters={"not_a_filter": 1})
    assert not res.ok and "unknown filter" in res.error


def test_output_feeds_ranktool_contract(soft_tool, world):
    """candidates entries are dicts with item_id + score — RankTool/$union compatible."""
    res = soft_tool(filters={"categories_any": ["Toys"]}, top_k=2)
    for c in res.data["candidates"]:
        assert isinstance(c["item_id"], str) and isinstance(c["score"], float)
    # every returned id exists in the corpus
    domains = world.corpus.item_domains(_ids(res))
    assert set(domains.values()) == {"Toys"}


# ------------------------------------------------- FilterTool relax_on_empty
def test_filter_tool_relax_on_empty_recovers_pool(world):
    filters = {"domain": "Games", "categories_any": ["Keyboards"], "price_max": 10}
    strict = FilterTool(world.corpus)(filters=filters)
    assert strict.ok and strict.data["candidates"] == []  # Games::A1 costs 49.99

    relaxed = FilterTool(world.corpus, relax_on_empty=True)(filters=filters)
    assert relaxed.ok
    assert _ids(relaxed) == ["Games::A1"]
    assert relaxed.data["relaxed"] is True
    assert relaxed.data["relaxed_filter"] == "price_max"  # lowest-priority constraint dropped
    assert "relaxed" in relaxed.data["note"]


def test_filter_tool_relax_drops_only_once(world):
    # Two independent blockers: only the first (lowest-priority) is dropped.
    filters = {"domain": "Games", "categories_any": ["Puzzles"], "price_max": 10}
    res = FilterTool(world.corpus, relax_on_empty=True)(filters=filters)
    assert res.ok and res.data["candidates"] == []
    assert res.data["relaxed_filter"] == "price_max"  # categories_any is never reached


def test_filter_tool_relax_never_drops_domain_or_excludes(world):
    # Only never-relax keys constrain the query -> stays empty, no 'relaxed' flag.
    filters = {"domain": "Games", "exclude_item_ids": GAMES + TOYS}
    res = FilterTool(world.corpus, relax_on_empty=True)(filters=filters)
    assert res.ok and res.data["candidates"] == []
    assert "relaxed" not in res.data


# ------------------------------------------------------------- wiring
def test_agent_tools_soft_gating(world):
    from package.agents.toolkit.agent_tools import AgentTools
    from package.tools import BaselineScorer

    knn = ItemKNNRecommender(5).fit(world.interactions)
    scorer = BaselineScorer(knn)
    interactions = world.interactions
    user2id, item2id = world.user2id, world.item2id
    corpus = world.corpus

    # default (flag off): no SoftFilterTool anywhere
    from package.agents.toolkit.build_tools import build_tools
    tools = build_tools(knn, scorer, user2id, item2id, interactions, corpus, soft_filter=False)
    assert tools.soft is None
    assert "SoftFilterTool" not in [t.name for t in tools.for_planner()]
    assert "SoftFilterTool" not in [t.name for t in tools.for_planner_memory()]

    # flag on: planner + planner_memory both expose it, exclude_tools still works
    tools = build_tools(knn, scorer, user2id, item2id, interactions, corpus, soft_filter=True)
    assert tools.soft is not None
    assert "SoftFilterTool" in [t.name for t in tools.for_planner()]
    assert "SoftFilterTool" in [t.name for t in tools.for_planner_memory()]
    assert "SoftFilterTool" not in [
        t.name for t in tools.for_planner(exclude_tools=["SoftFilterTool"])
    ]

    # dataclass default keeps old construction style working (soft=None -> hidden)
    stub = lambda name: type(name, (), {})()
    plain = AgentTools(
        item_cf=stub("SimilarTool"), reco=stub("RankTool"), query=stub("LookupTool"),
        search=stub("SearchTool"), sql=stub("FilterTool"), memory=stub("MemoryTool"),
    )
    assert [type(t).__name__ for t in plain.for_planner()] == [
        "SimilarTool", "RankTool", "LookupTool", "SearchTool", "FilterTool",
    ]


def test_planner_prompt_block_gated():
    """The hard/soft guidance exists and is appended only when SoftFilterTool is present."""
    from package.agents.planner.plan_executor import SYSTEM_PROMPT, SOFT_FILTER_BLOCK

    assert "{soft_filter_block}" not in SYSTEM_PROMPT  # appended conditionally, not a placeholder
    assert "SoftFilterTool" in SOFT_FILTER_BLOCK
    assert "Hard vs soft constraints" in SOFT_FILTER_BLOCK
