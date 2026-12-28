"""Aggregate pools.jsonl files into the dense-vs-sparse comparison stats.

Metrics per ranker (llm / itemknn / popularity), over ALL target rows:
  - top1 / top10 hit rate (0-based rank < k)
  - median rank (None ranks excluded; reported count too)
  - mean spearman_vs_prior across pools (llm-vs-itemknn agreement)
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

RANKERS = ("llm_rank", "itemknn_rank", "popularity_rank")


def load(path: Path) -> list[dict]:
    return [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines() if l.strip()]


def summarize(pools: list[dict], label: str) -> dict:
    targets = [t for p in pools for t in p["targets"]]
    out = {"label": label, "n_pools": len(pools), "n_targets": len(targets)}
    for rk in RANKERS:
        ranks = [t[rk] for t in targets if t.get(rk) is not None]
        out[rk.replace("_rank", "")] = {
            "n_ranked": len(ranks),
            "top1": round(sum(r == 0 for r in ranks) / len(ranks), 4) if ranks else None,
            "top10": round(sum(r < 10 for r in ranks) / len(ranks), 4) if ranks else None,
            "median": float(np.median(ranks)) if ranks else None,
            "mean": round(float(np.mean(ranks)), 2) if ranks else None,
        }
    sp = [p["score_stats"].get("spearman_vs_prior") for p in pools
          if p.get("score_stats", {}).get("spearman_vs_prior") is not None]
    out["spearman_vs_prior"] = {
        "n": len(sp),
        "mean": round(float(np.mean(sp)), 4) if sp else None,
        "median": round(float(np.median(sp)), 4) if sp else None,
    }
    # per-kind breakdown for llm top10
    by_kind: dict[str, dict] = {}
    for p in pools:
        k = p.get("kind", "?")
        d = by_kind.setdefault(k, {"n_targets": 0, "llm_top10": 0,
                                   "knn_top10": 0, "pop_top10": 0})
        for t in p["targets"]:
            d["n_targets"] += 1
            d["llm_top10"] += int(t.get("llm_rank") is not None and t["llm_rank"] < 10)
            d["knn_top10"] += int(t.get("itemknn_rank") is not None and t["itemknn_rank"] < 10)
            d["pop_top10"] += int(t.get("popularity_rank") is not None and t["popularity_rank"] < 10)
    out["by_kind"] = by_kind
    return out


def main() -> None:
    specs = []
    for arg in sys.argv[1:]:
        label, _, path = arg.partition("=")
        specs.append((label, Path(path)))
    results = [summarize(load(p), label) for label, p in specs]
    print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
