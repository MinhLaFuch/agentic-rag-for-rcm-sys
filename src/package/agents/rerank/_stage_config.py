"""rerank_stage settings from configs/agent/agent.yaml (cached, overlay-aware)."""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

from ...config import config_signature
from ...config.load_config import load_config


@dataclass(frozen=True)
class RerankStageConfig:
    enabled: bool
    kinds: tuple[str, ...]
    candidate_cap: int
    model: str | None
    features_chars: int
    max_tokens: int
    temperature: float


_DEFAULT_KINDS = ("descriptive", "personalized", "similar")


@lru_cache(maxsize=1)
def _cached_rerank_config() -> RerankStageConfig:
    cfg = load_config("agent/agent")["agent"].get("rerank_stage") or {}
    return RerankStageConfig(
        enabled=bool(cfg.get("enabled", False)),
        kinds=tuple(cfg.get("kinds") or _DEFAULT_KINDS),
        candidate_cap=int(cfg.get("candidate_cap", 50)),
        model=cfg.get("model") or None,
        features_chars=int(cfg.get("features_chars", 200)),
        max_tokens=int(cfg.get("max_tokens", 4000)),
        temperature=float(cfg.get("temperature", 0.0)),
    )


_signature: tuple | None = None


def get_rerank_config() -> RerankStageConfig:
    """Rerank stage config, refreshed when configs/agent/agent.yaml changes."""
    global _signature
    signature = config_signature("agent/agent")
    if signature != _signature:
        _signature = signature
        _cached_rerank_config.cache_clear()
    return _cached_rerank_config()


def clear_rerank_config_cache() -> None:
    _cached_rerank_config.cache_clear()
