"""LLM rerank stage: final ranking over retrieved candidates (type-2-single agent).

The planner never sees item text; this stage runs AFTER tool execution, takes
the candidate/recommendation set (RankTool ``ranked`` / retrieval ``candidates``
rows, which carry prior_score), shows the LLM the item metadata, and reorders
the list by the LLM's relevance scores before answer composition.
"""

from ._stage_config import RerankStageConfig, get_rerank_config
from .apply_llm_rerank import apply_llm_rerank
from .item_text_loader import ItemTextLoader
from .llm_reranker import LLMReranker
from .rerank_error import RerankError

__all__ = [
    "ItemTextLoader",
    "LLMReranker",
    "RerankError",
    "RerankStageConfig",
    "apply_llm_rerank",
    "get_rerank_config",
]
