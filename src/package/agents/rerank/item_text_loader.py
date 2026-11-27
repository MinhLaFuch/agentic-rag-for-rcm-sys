"""Schema-tolerant item metadata loader over the corpus sqlite.

``source`` is either a path to the corpus .sqlite (opened read-only) or an
ItemCorpus-like object exposing ``.select(sql, params, max_rows)`` and
``._conn`` (used for PRAGMA table_info). Only columns that exist are
selected, so schema v2 and the pending v3 both work.
"""

from __future__ import annotations

import sqlite3
import threading
from pathlib import Path
from typing import Any

from .rerank_error import RerankError

# Columns always selected when present in the corpus `items` table; optional
# v3 columns (brand, features, release_date, description) are added only when
# the schema actually has them so the same code runs on schema v2 and v3.
_BASE_ITEM_COLUMNS = (
    "item_id", "domain", "title", "store", "price",
    "average_rating", "rating_number", "main_category",
)
_OPTIONAL_ITEM_COLUMNS = ("brand", "features", "release_date", "description")


class ItemTextLoader:
    """item_id -> metadata row dicts for the LLM rerank prompt."""

    def __init__(self, source: str | Path | Any) -> None:
        self._path = Path(source) if isinstance(source, (str, Path)) else None
        self._corpus = None if self._path is not None else source
        self._conn: sqlite3.Connection | None = None
        self._conn_lock = threading.Lock()
        self._columns: set[str] | None = None
        self._select_cols: list[str] = []

    def _ensure_conn(self) -> sqlite3.Connection:
        if self._conn is None:
            assert self._path is not None
            # check_same_thread=False + _conn_lock: eval workers share one
            # loader across threads; sqlite3 serializes statements anyway.
            self._conn = sqlite3.connect(
                f"file:{self._path}?mode=ro", uri=True, check_same_thread=False
            )
        return self._conn

    def _raw_columns(self) -> set[str]:
        if self._columns is not None:
            return self._columns
        if self._corpus is not None:
            conn = getattr(self._corpus, "_conn", None)
            if conn is None:
                raise RerankError("ItemCorpus source has no _conn for PRAGMA table_info")
            self._columns = {
                r[1] for r in conn.execute("PRAGMA table_info(items)")
            }
        else:
            with self._conn_lock:
                self._columns = {
                    r[1] for r in self._ensure_conn().execute("PRAGMA table_info(items)")
                }
        if "item_id" not in self._columns:
            raise RerankError("corpus items table has no item_id column")
        wanted = [c for c in (*_BASE_ITEM_COLUMNS, *_OPTIONAL_ITEM_COLUMNS) if c in self._columns]
        # Keep a stable, documented order; item_id first.
        self._select_cols = ["item_id"] + [c for c in wanted if c != "item_id"]
        return self._columns

    def get_many(self, item_ids: list[str]) -> dict[str, dict[str, Any]]:
        """item_id -> row dict for the given ids (missing ids are absent)."""
        ids = [str(i) for i in dict.fromkeys(item_ids) if i]
        if not ids:
            return {}
        self._raw_columns()
        cols = ", ".join(self._select_cols)
        out: dict[str, dict[str, Any]] = {}
        for start in range(0, len(ids), 500):
            chunk = ids[start : start + 500]
            placeholders = ",".join("?" for _ in chunk)
            sql = f"SELECT {cols} FROM items WHERE item_id IN ({placeholders})"
            if self._corpus is not None:
                rows, _truncated = self._corpus.select(sql, tuple(chunk), max_rows=len(chunk))
            else:
                with self._conn_lock:
                    cur = self._ensure_conn().execute(sql, tuple(chunk))
                    names = [d[0] for d in cur.description]
                    rows = [dict(zip(names, r)) for r in cur.fetchall()]
            for row in rows:
                out[str(row["item_id"])] = row
        return out

    def close(self) -> None:
        if self._conn is not None:
            self._conn.close()
            self._conn = None
