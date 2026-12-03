"""Rank missed descriptive targets under lexical index arms (shardable).

Missed targets: investigations/semantic_enrichment_probe_v2.json per_target
(191 missed descriptive targets, run experiments/agent_eval/descriptive_kind/
exp_5/run_1). Query sources:

  dict_en  — request 'text' (VI) through production VietnameseQueryTranslator
             (deterministic dict path; no LLM env configured, so
             AdaptiveViTranslator would fall back to dict anyway)
  bench_en — EN keywords from retrieval_benchmark/target_query_translations.jsonl
             (LLM translation of the benchmark's per-target VI descriptive
             query; covers all 191 missed targets; semi-oracle: the VI source
             query was generated FROM the target item, so treat as upper bound)
  vi_raw   — untranslated Vietnamese request text (reference floor)

Index arms (all porter unicode61 FTS5, top-1500, bm25 ASC + rating_number DESC
+ item_id ASC — same ordering contract as production items_fts):
  prod      — existing items_fts in corpus_multi_domain.sqlite (current prod)
  brand     — probe fts_brand  (+brand; isolates brand effect of new schema)
  feat      — probe fts_feat   (+brand+features — what 8d6c2dc rebuild yields)
  feat_desc — probe fts_feat_desc (+features+1000-char desc snippet; exploratory)

Usage: python run_probe.py --arms feat,feat_desc --qvars dict_en,bench_en --tag f_fd
Writes ranks_<tag>.csv; merge with merge_metrics.py.
"""
from __future__ import annotations

import argparse
import json
import sqlite3
import sys
import time
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
SRC = HERE.parent.parent
RUN = SRC / "experiments" / "agent_eval" / "descriptive_kind" / "exp_5" / "run_1"
CORPUS = SRC / "resource" / "corpus" / "multi_domain" / "corpus_multi_domain.sqlite"
V2 = SRC / "investigations" / "semantic_enrichment_probe_v2.json"
BENCH_EN = SRC / "investigations" / "retrieval_benchmark" / "target_query_translations.jsonl"
PROBE_DB = HERE / "probe_fts.sqlite"
TOP_FETCH = 1500
MISS_RANK = TOP_FETCH + 1

sys.path.insert(0, str(SRC))
from package.tools.retrieval._helper import _tokenize  # noqa: E402
from package.tools.retrieval.vietnamese_query_translator import (  # noqa: E402
    VietnameseQueryTranslator,
)

ARMS = {
    "prod": ("corpus", "items_fts",
             "SELECT items.item_id FROM items_fts JOIN items ON items.rowid = items_fts.rowid "
             "WHERE items_fts MATCH ? ORDER BY -bm25(items_fts) DESC, "
             "items.rating_number DESC, items.item_id "),
    "brand": ("probe", "fts_brand",
              "SELECT f.item_id FROM fts_brand f JOIN items i ON i.item_id=f.item_id "
              "WHERE fts_brand MATCH ? ORDER BY bm25(fts_brand) ASC, "
              "i.rating_number DESC, f.item_id "),
    "feat": ("probe", "fts_feat",
             "SELECT f.item_id FROM fts_feat f JOIN items i ON i.item_id=f.item_id "
             "WHERE fts_feat MATCH ? ORDER BY bm25(fts_feat) ASC, "
             "i.rating_number DESC, f.item_id "),
    "feat_desc": ("probe", "fts_feat_desc",
                  "SELECT f.item_id FROM fts_feat_desc f JOIN items i ON i.item_id=f.item_id "
                  "WHERE fts_feat_desc MATCH ? ORDER BY bm25(fts_feat_desc) ASC, "
                  "i.rating_number DESC, f.item_id "),
}


def load_targets() -> tuple[dict, dict]:
    v2 = json.loads(V2.read_text(encoding="utf-8"))
    targets = {p["request_id"]: p["item_id"] for p in v2["per_target"]}
    requests = {}
    for line in open(RUN / "requests.jsonl", encoding="utf-8"):
        r = json.loads(line)
        requests[r["request_id"]] = r
    return targets, requests


def load_bench_en() -> dict[str, str]:
    out = {}
    for line in open(BENCH_EN, encoding="utf-8"):
        if line.strip():
            d = json.loads(line)
            out[d["item_id"]] = d.get("en_query") or ""
    return out


def match_of(query: str) -> str:
    return " OR ".join(f'"{t}"' for t in _tokenize(query))


def rank_of(conn: sqlite3.Connection, sql_head: str, match: str,
            target: str) -> int:
    if not match:
        return MISS_RANK
    for i, (iid,) in enumerate(
            conn.execute(sql_head + f"LIMIT {TOP_FETCH}", (match,)), start=1):
        if iid == target:
            return i
    return MISS_RANK


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--arms", default=",".join(ARMS))
    ap.add_argument("--qvars", default="dict_en,bench_en,vi_raw")
    ap.add_argument("--tag", required=True)
    args = ap.parse_args()
    arms = [a for a in args.arms.split(",") if a in ARMS]
    qvars = [q for q in args.qvars.split(",") if q in ("dict_en", "bench_en", "vi_raw")]

    t0 = time.time()
    targets, requests = load_targets()
    bench_en = load_bench_en()
    translator = VietnameseQueryTranslator()

    # precompute match strings per (rid, qvar)
    qmatch: dict[tuple[str, str], str] = {}
    n_bench = 0
    for rid, tid in targets.items():
        text = requests[rid]["text"]
        if "dict_en" in qvars:
            q_en = str(translator.translate(text).get("translated") or text).strip()
            qmatch[(rid, "dict_en")] = match_of(q_en)
        if "bench_en" in qvars and tid in bench_en:
            n_bench += 1
            qmatch[(rid, "bench_en")] = match_of(bench_en[tid])
        if "vi_raw" in qvars:
            qmatch[(rid, "vi_raw")] = match_of(text)
    print(f"targets={len(targets)} bench_en covered={n_bench} "
          f"arms={arms} qvars={qvars}", flush=True)

    conns = {
        "corpus": sqlite3.connect(f"file:{CORPUS.as_posix()}?mode=ro", uri=True),
        "probe": sqlite3.connect(f"file:{PROBE_DB.as_posix()}?mode=ro", uri=True),
    }
    for c in conns.values():
        c.execute("PRAGMA cache_size=-100000")  # 100MB — 15GB RAM box, many shards

    rows = []
    jobs = [(rid, tid, arm, qv) for rid, tid in sorted(targets.items())
            for qv in qvars for arm in arms]
    for i, (rid, tid, arm, qv) in enumerate(jobs):
        match = qmatch.get((rid, qv), "")
        kind, _table, sql_head = ARMS[arm]
        rank = rank_of(conns[kind], sql_head, match, tid)
        rows.append({"request_id": rid, "item_id": tid, "arm": arm,
                     "qvar": qv, "rank": rank})
        if (i + 1) % 50 == 0:
            print(f"  {args.tag}: {i+1}/{len(jobs)} ({time.time()-t0:.0f}s)",
                  flush=True)

    out = HERE / f"ranks_{args.tag}.csv"
    pd.DataFrame(rows).to_csv(out, index=False)
    print(f"wrote {out} ({len(rows)} rows) in {time.time()-t0:.0f}s", flush=True)


if __name__ == "__main__":
    main()
