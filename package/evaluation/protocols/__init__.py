"""Evaluation protocol pools and metrics (hard full-catalog vs soft category-constrained)."""

from .context import PoolSelection, ProtocolContext
from .metrics import aggregate_seed_rows, metrics_from_positions

__all__ = [
    "PoolSelection",
    "ProtocolContext",
    "aggregate_seed_rows",
    "metrics_from_positions",
]
