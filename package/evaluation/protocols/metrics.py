"""Per-request ranking metrics shared by protocol evaluation.

Positions are 0-based ranks of relevant targets inside the evaluated pool.
Aggregation reports mean ± std across seeds (per-seed request-level means
first, matching protocol_emulation semantics).
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np


def metrics_from_positions(
    positions: Sequence[int], ks: Sequence[int]
) -> dict[str, float]:
    """HR@k / Recall@k / NDCG@k for one request's target positions."""
    positions = [int(p) for p in positions]
    m = len(positions)
    out: dict[str, float] = {}
    for k in ks:
        hits = [p for p in positions if p < k]
        out[f"HR@{k}"] = float(len(hits) > 0)
        out[f"Recall@{k}"] = float(len(hits) / m) if m else 0.0
        dcg = sum(1.0 / np.log2(p + 2) for p in hits)
        idcg = sum(1.0 / np.log2(i + 2) for i in range(min(m, k)))
        out[f"NDCG@{k}"] = float(dcg / idcg) if idcg > 0 else 0.0
    return out


def aggregate_seed_rows(rows_by_seed: list[list[dict]]) -> dict[str, dict[str, float]]:
    """mean ± std across seeds of per-seed request-level means."""
    keys = rows_by_seed[0][0].keys()
    out: dict[str, dict[str, float]] = {}
    for k in keys:
        seed_means = [
            float(np.mean([r[k] for r in seed_rows])) for seed_rows in rows_by_seed
        ]
        out[k] = {
            "mean": float(np.mean(seed_means)),
            "std": float(np.std(seed_means)),
        }
    return out
