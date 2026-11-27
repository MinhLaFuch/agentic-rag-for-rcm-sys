"""Xây dựng AgentTools từ các dependencies."""

from __future__ import annotations

from typing import Any
import pandas as pd

from .agent_tools import AgentTools
from ...memory.memory_tool import MemoryTool
from ...corpus import ItemCorpus
from ...tools import SimilarTool, LookupTool, RankTool, SearchTool, FilterTool, SoftFilterTool
from ...config.load_config import load_config
from ...tools.scoring import CandidateScorer
from ...recommenders.shared.recommender import Recommender
from ...embeddings import VectorStore


def build_tools(
    knn: Recommender,
    scorer: CandidateScorer,
    user2id: dict[str, int],
    item2id: dict[str, int],
    interactions: pd.DataFrame,
    corpus: ItemCorpus,
    logger=None,
    as_of_timestamp: int | None = None,
    vector_store: VectorStore | None = None,
    query_encoder: Any | None = None,
    rrf_k: int = 60,
    dense_search: Any | None = None,
    fallback_to_bm25: bool = False,
    bm25_index: Any | None = None,
    translate_vietnamese: bool = False,
    vi_query_llm: Any | None = None,
    soft_filter: bool | None = None,
) -> AgentTools:
    """knn: nguồn similarity cho SimilarTool/SoftFilterTool; scorer: cho RankTool; as_of_timestamp: mốc chống leakage cho MemoryTool.

    soft_filter: None (mặc định) đọc cờ ``agent.soft_filter`` trong
    configs/agent/agent.yaml — ``enabled`` thêm SoftFilterTool vào toolkit của
    planner, ``relax_on_empty`` bật tự-nới-1-constraint của FilterTool khi trả
    về 0 candidate. Truyền bool để override (chủ yếu cho test)."""
    soft_cfg = (load_config("agent/agent").get("agent") or {}).get("soft_filter") or {}
    soft_enabled = bool(soft_cfg.get("enabled", False)) if soft_filter is None else bool(soft_filter)
    relax_on_empty = bool(soft_cfg.get("relax_on_empty", False))
    return AgentTools(
        item_cf=SimilarTool(knn, item2id, corpus=corpus, logger=logger),
        reco=RankTool(scorer, user2id, item2id, corpus=corpus, logger=logger),
        query=LookupTool(corpus, logger=logger),
        search=SearchTool(
            corpus,
            logger=logger,
            vector_store=vector_store,
            query_encoder=query_encoder,
            rrf_k=rrf_k,
            dense_search=dense_search,
            fallback_to_bm25=fallback_to_bm25,
            bm25_index=bm25_index,
            translate_vietnamese=translate_vietnamese,
            vi_llm=vi_query_llm,
        ),
        sql=FilterTool(corpus, logger=logger, relax_on_empty=relax_on_empty),
        memory=MemoryTool(interactions, user2id, item2id, corpus, logger=logger, as_of_timestamp=as_of_timestamp),
        soft=(SoftFilterTool(knn, item2id, corpus=corpus, logger=logger) if soft_enabled else None),
    )
