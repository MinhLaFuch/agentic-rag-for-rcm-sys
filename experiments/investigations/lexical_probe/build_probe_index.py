"""Build probe FTS5 indexes predicting the post-8d6c2dc corpus schema.

Arms (all porter unicode61, same tokenizer as production items_fts):
  fts_brand      : title, store, brand, main_category, categories          (+brand only)
  fts_feat       : title, store, brand, main_category, categories, features (+brand+features)
  fts_feat_desc  : fts_feat columns + desc snippet (first DESC_CHARS chars)

Universe: all rows of items in corpus_multi_domain.sqlite (same universe
retrieval_benchmark/run_bm25.py used). Arm A (current production index) is the
existing items_fts table and is queried in place — not rebuilt here.

brand/features/desc are extracted from resource/raw/meta_<Domain>.jsonl.gz with
the SAME helpers the corpus build uses (extract_details_field,
normalize_features) so the simulated schema matches what a rebuild produces.
features is stored as the normalized "; "-joined string; the raw meta value is
a list, matching normalize_features() input in prepare_item_columns.

Output: investigations/lexical_probe/probe_fts.sqlite
"""
from __future__ import annotations

import gzip
import json
import os
import sqlite3
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE.parent.parent
RAW = SRC / "resource" / "raw"
CORPUS = SRC / "resource" / "corpus" / "multi_domain" / "corpus_multi_domain.sqlite"
OUT = HERE / "probe_fts.sqlite"
DESC_CHARS = 1000
BATCH = 5000

sys.path.insert(0, str(SRC))
from package.corpus._helper import extract_details_field, normalize_features  # noqa: E402

BRAND_KEYS = ("Brand", "brand", "Brand Name")


def desc_text(row: dict) -> str:
    desc = row.get("description")
    if isinstance(desc, str):
        try:
            desc = json.loads(desc)
        except Exception:
            pass
    if isinstance(desc, list):
        return " ".join(str(d) for d in desc)
    return str(desc) if desc else ""


def phase_meta(conn: sqlite3.Connection) -> None:
    """Scan meta_*.jsonl.gz, fill doc_extra(item_id, brand, features, desc)."""
    conn.execute(
        "CREATE TABLE IF NOT EXISTS doc_extra("
        "item_id TEXT PRIMARY KEY, brand TEXT, features TEXT, desc TEXT)"
    )
    conn.execute("CREATE INDEX IF NOT EXISTS idx_extra_item ON doc_extra(item_id)")
    have = conn.execute("SELECT COUNT(*) FROM doc_extra").fetchone()[0]
    if have:
        print(f"doc_extra already populated ({have:,} rows) — skipping meta scan",
              flush=True)
        return
    domains = [r[0] for r in conn.execute("SELECT DISTINCT domain FROM items")]
    for dom in domains:
        asins = {r[0] for r in conn.execute(
            "SELECT original_item_id FROM items WHERE domain=?", (dom,))}
        path = RAW / f"meta_{dom}.jsonl.gz"
        print(f"[{dom}] {len(asins):,} asins; scanning {path.name}", flush=True)
        t0 = time.time()
        buf = []
        seen = 0
        with gzip.open(path, "rt", encoding="utf-8", errors="ignore") as f:
            for line in f:
                try:
                    row = json.loads(line)
                except json.JSONDecodeError:
                    continue
                asin = row.get("parent_asin")
                if asin not in asins:
                    continue
                item_id = f"{dom}::{asin}"
                brand = extract_details_field(row.get("details"), BRAND_KEYS)
                feats = normalize_features(row.get("features"))
                desc = desc_text(row)[:DESC_CHARS] or None
                if brand or feats or desc:
                    buf.append((item_id, brand, feats, desc))
                seen += 1
                if len(buf) >= BATCH:
                    conn.executemany(
                        "INSERT OR REPLACE INTO doc_extra VALUES (?,?,?,?)", buf)
                    conn.commit()
                    buf.clear()
        if buf:
            conn.executemany("INSERT OR REPLACE INTO doc_extra VALUES (?,?,?,?)", buf)
            conn.commit()
        print(f"[{dom}] matched {seen:,} meta rows in {time.time()-t0:.0f}s", flush=True)


def phase_tables(conn: sqlite3.Connection) -> None:
    """Copy items/categories and precompute per-item category text."""
    conn.execute("ATTACH DATABASE ? AS src",
                 (f"file:{CORPUS.as_posix()}?mode=ro",))
    conn.execute("DROP TABLE IF EXISTS main.items")
    conn.execute(
        "CREATE TABLE main.items AS SELECT item_id, title, store, main_category, "
        "rating_number FROM src.items")
    conn.execute("CREATE INDEX idx_items_id ON items(item_id)")
    conn.execute("DROP TABLE IF EXISTS main.item_categories")
    conn.execute("CREATE TABLE main.item_categories AS SELECT * FROM src.item_categories")
    conn.execute("CREATE INDEX idx_ic_item ON item_categories(item_id)")
    conn.execute("DETACH DATABASE src")
    conn.execute("DROP TABLE IF EXISTS main.cats")
    conn.execute(
        "CREATE TABLE main.cats AS SELECT item_id, group_concat(category,' ') AS cats "
        "FROM main.item_categories GROUP BY item_id")
    conn.execute("CREATE INDEX idx_cats_item ON cats(item_id)")
    conn.commit()
    print("items/cats copied", flush=True)


def phase_fts(conn: sqlite3.Connection) -> None:
    """Build the three probe FTS5 tables."""
    specs = {
        "fts_brand": ("item_id UNINDEXED, title, store, brand, main_category, categories",
                      "SELECT i.item_id, i.title, i.store, COALESCE(e.brand,''), "
                      "i.main_category, COALESCE(c.cats,'') "
                      "FROM items i LEFT JOIN doc_extra e ON e.item_id=i.item_id "
                      "LEFT JOIN cats c ON c.item_id=i.item_id"),
        "fts_feat": ("item_id UNINDEXED, title, store, brand, main_category, categories, features",
                     "SELECT i.item_id, i.title, i.store, COALESCE(e.brand,''), "
                     "i.main_category, COALESCE(c.cats,''), COALESCE(e.features,'') "
                     "FROM items i LEFT JOIN doc_extra e ON e.item_id=i.item_id "
                     "LEFT JOIN cats c ON c.item_id=i.item_id"),
        "fts_feat_desc": ("item_id UNINDEXED, title, store, brand, main_category, categories, features, desc",
                          "SELECT i.item_id, i.title, i.store, COALESCE(e.brand,''), "
                          "i.main_category, COALESCE(c.cats,''), COALESCE(e.features,''), "
                          "COALESCE(e.desc,'') "
                          "FROM items i LEFT JOIN doc_extra e ON e.item_id=i.item_id "
                          "LEFT JOIN cats c ON c.item_id=i.item_id"),
    }
    for name, (cols, select) in specs.items():
        t0 = time.time()
        n_exist = conn.execute(
            f"SELECT COUNT(*) FROM {name}").fetchone()[0] \
            if conn.execute(
                "SELECT COUNT(*) FROM sqlite_master WHERE name=?",
                (name,)).fetchone()[0] else 0
        if n_exist:
            print(f"{name}: already built ({n_exist:,} docs) — skipping", flush=True)
            continue
        conn.execute(f"DROP TABLE IF EXISTS {name}")
        conn.execute(
            f"CREATE VIRTUAL TABLE {name} USING fts5({cols}, tokenize='porter unicode61')")
        col_names = ",".join(c.strip().split()[0] for c in cols.split(","))
        conn.execute(f"INSERT INTO {name}({col_names}) {select}")
        conn.commit()
        n = conn.execute(f"SELECT COUNT(*) FROM {name}").fetchone()[0]
        print(f"{name}: {n:,} docs in {time.time()-t0:.0f}s", flush=True)


def main() -> None:
    t0 = time.time()
    resume = OUT.exists() and os.environ.get("REBUILD") != "1"
    if OUT.exists() and not resume:
        OUT.unlink()
    conn = sqlite3.connect(f"file:{OUT.as_posix()}?mode=rwc", uri=True)
    conn.execute("PRAGMA journal_mode=OFF")
    conn.execute("PRAGMA synchronous=OFF")
    conn.execute("PRAGMA cache_size=-2000000")
    # items needed for asin sets before copying tables: query corpus directly
    src = sqlite3.connect(f"file:{CORPUS}?mode=ro", uri=True)
    domains = [r[0] for r in src.execute("SELECT DISTINCT domain FROM items")]
    asins_by_dom = {d: {r[0] for r in src.execute(
        "SELECT original_item_id FROM items WHERE domain=?", (d,))} for d in domains}
    src.close()

    # skeleton items only needed when doc_extra is empty (meta scan pending)
    doc_extra_exists = conn.execute(
        "SELECT COUNT(*) FROM sqlite_master WHERE name='doc_extra'").fetchone()[0]
    have_extra = doc_extra_exists and conn.execute(
        "SELECT COUNT(*) FROM doc_extra").fetchone()[0]
    if not have_extra:
        conn.execute("DROP TABLE IF EXISTS items")
        conn.execute("CREATE TABLE items(item_id TEXT, domain TEXT, original_item_id TEXT, "
                     "title TEXT, store TEXT, main_category TEXT, rating_number REAL)")
        conn.executemany(
            "INSERT INTO items(item_id,domain,original_item_id) VALUES (?,?,?)",
            [(f"{d}::{a}", d, a) for d, s in asins_by_dom.items() for a in s])
        conn.commit()
        print(f"items skeleton: {conn.execute('SELECT COUNT(*) FROM items').fetchone()[0]:,}",
              flush=True)

    phase_meta(conn)
    phase_tables(conn)   # recreates items with title/store/etc + categories
    phase_fts(conn)
    print(f"done in {time.time()-t0:.0f}s -> {OUT}", flush=True)


if __name__ == "__main__":
    main()
