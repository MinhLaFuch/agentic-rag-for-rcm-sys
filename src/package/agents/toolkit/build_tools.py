"""Xây dựng AgentTools từ các dependencies."""

from __future__ import annotations

from typing import Any
import pandas as pd

from .agent_tools import AgentTools
from ...memory.memory_tool import MemoryTool
from ...corpus import ItemCorpus
from ...tools import SimilarTool, LookupTool, RankTool, SearchTool, FilterTool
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
) -> AgentTools:
    """knn: nguồn similarity cho SimilarTool; scorer: cho RankTool; as_of_timestamp: mốc chống leakage cho MemoryTool."""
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
        sql=FilterTool(corpus, logger=logger),
        memory=MemoryTool(interactions, user2id, item2id, corpus, logger=logger, as_of_timestamp=as_of_timestamp),
    )
