"""Probe: dict vs LLM VI->EN translation quality through the production BM25 leg.

For each of the 196 descriptive VI queries (descriptive_queries.jsonl):
  - raw_vi    : untranslated VI text
  - dict_trans: VietnameseQueryTranslator (phrase-map) output
  - llm_trans : AdaptiveViTranslator LLM fallback output (real LLM calls)
  - batch_en  : translate_descriptive.py's batch EN translations (reference)

Each arm is ranked by the same FTS5 bm25 path SearchTool uses
(_tokenize -> OR-match -> bm25(items_fts)); metric = rank of the target
item_id -> recall@10 / MRR. Answers "is the LLM translator good enough"
without an agent-loop run.
"""
from __future__ import annotations

import json
import sqlite3
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from package.api import build_llm_provider  # noqa: E402
from package.config import load_config  # noqa: E402
from package.tools.retrieval._helper import _tokenize  # noqa: E402
from package.tools.retrieval.vietnamese_query_translator import (  # noqa: E402
    AdaptiveViTranslator,
    VietnameseQueryTranslator,
)

DB = ROOT / "resource/corpus/multi_domain/corpus_multi_domain.sqlite"
TOP_FETCH = 1500


def bm25_rank(conn: sqlite3.Connection, query: str, target_id: str) -> float:
    tokens = _tokenize(query)
    if not tokens:
        return np.nan
    match = " OR ".join(f'"{t}"' for t in tokens)
    sql = (
        "SELECT items.item_id FROM items_fts JOIN items ON items.rowid = items_fts.rowid "
        "WHERE items_fts MATCH ? ORDER BY -bm25(items_fts) DESC, items.rating_number DESC, items.item_id "
        f"LIMIT {TOP_FETCH}"
    )
    for i, (iid,) in enumerate(conn.execute(sql, (match,)), start=1):
        if iid == target_id:
            return float(i)
    return np.nan


def main() -> None:
    item2id = {int(v): k for k, v in
               json.loads((ROOT / "resource/mapped/multi_domain/item2id.json")
                          .read_text(encoding="utf-8")).items()}
    queries = [json.loads(l) for l in
               (OUT / "descriptive_queries.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]

    batch_en = {json.loads(l)["item_id"]: json.loads(l)["en_query"]
                for l in (OUT / "target_query_translations.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()}

    llm = build_llm_provider(load_config("agent/llm"))
    dict_tr = VietnameseQueryTranslator()
    adaptive = AdaptiveViTranslator(dict_tr, llm=llm)

    rows = []
    t0 = time.time()
    for i, q in enumerate(queries):
        item_id = item2id.get(int(q["item_idx"]))
        vi = q["query"]
        d_info = dict_tr.translate(vi)
        a_info = adaptive.translate(vi)
        arms = {
            "raw_vi": vi,
            "dict_trans": str(d_info.get("translated") or vi),
            "llm_trans": str(a_info.get("translated") or d_info.get("translated") or vi),
            "batch_en": batch_en.get(item_id, ""),
        }
        rows.append({"item_id": item_id, "backend": a_info.get("translated_by"),
                     **{f"q_{k}": v for k, v in arms.items()}})
        if (i + 1) % 20 == 0:
            print(f"  translated {i+1}/{len(queries)} ({time.time()-t0:.0f}s)", flush=True)
    qdf = pd.DataFrame(rows)
    qdf.to_parquet(OUT / "vi_translate_probe_queries.parquet", index=False)

    conn = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    conn.execute("PRAGMA cache_size=-2000000")
    ranks = []
    jobs = []
    for r in qdf.itertuples(index=False):
        for arm in ("raw_vi", "dict_trans", "llm_trans", "batch_en"):
            qtext = getattr(r, f"q_{arm}")
            if qtext:
                jobs.append((arm, qtext, r.item_id))
    print(f"bm25 jobs: {len(jobs)}", flush=True)
    for i, (arm, query, target) in enumerate(jobs):
        ranks.append({"arm": arm, "item_id": target, "rank": bm25_rank(conn, query, target)})
        if (i + 1) % 200 == 0:
            print(f"  bm25 {i+1}/{len(jobs)} ({time.time()-t0:.0f}s)", flush=True)
    rdf = pd.DataFrame(ranks)
    rdf.to_parquet(OUT / "vi_translate_probe_ranks.parquet", index=False)

    print("\n=== BM25 recall (target = held-out descriptive item) ===")
    for arm in ("raw_vi", "dict_trans", "llm_trans", "batch_en"):
        sub = rdf[rdf.arm == arm]["rank"].dropna()
        n = len(sub)
        print(f"{arm:10s} n={n:3d} recall@10={float((sub <= 10).mean()):.3f} "
              f"recall@50={float((sub <= 50).mean()):.3f} mrr={float((1 / sub).mean()):.4f}")

    backend_counts = qdf["backend"].value_counts().to_dict()
    print("\ntranslator backends:", backend_counts)


if __name__ == "__main__":
    sys.exit(main())
