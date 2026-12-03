"""Load ItemCorpus from SQLite file with validation."""

from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import time
from pathlib import Path

from ._sql import get_corpus_schema_fingerprint, CORPUS_LOGIC_VERSION
from .item_corpus import ItemCorpus
from ..recommenders.shared import file_hash, mapping_hash


def load_corpus(
    path: Path,
    meta_files: list[tuple[str, str]],
    item2id: dict[str, int],
    min_coverage: float,
    allow_missing_sources: bool = False,
) -> tuple[ItemCorpus, float]:
    """Load ItemCorpus from SQLite file with validation.

    Args:
        path: Path to the saved .sqlite file.
        meta_files: List of (domain, path) tuples for metadata files (for validation).
        item2id: Mapping from namespaced item_id to integer id (for validation).
        min_coverage: Minimum coverage threshold to validate against saved file.
        allow_missing_sources: Skip source-file checks only for missing paths; available sources, schema,
            mapping hash, item count, and saved corpus metadata are still validated.

    Returns:
        (corpus, coverage) where coverage is taken from the saved metadata.

    Raises:
        FileNotFoundError: If file or metadata file is missing.
        ValueError: If validation fails (schema mismatch, data hash mismatch, version mismatch, etc.).
    """
    t0 = time.perf_counter()

    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Corpus file not found: {path}")
    meta_path = path.with_suffix(".meta.json")
    if not meta_path.exists():
        raise FileNotFoundError(f"Corpus metadata file not found: {meta_path}")

    # Load metadata
    with open(meta_path, encoding="utf-8") as f:
        metadata = json.load(f)

    # Validate format version
    if metadata.get("format_version") not in (1, 2):
        raise ValueError(
            f"Unsupported format version {metadata.get('format_version')}, expected 1 or 2. "
            "Re-build with --save-corpus to generate a new file."
        )

    # Validate schema fingerprint
    current_fingerprint = get_corpus_schema_fingerprint()
    saved_fingerprint = metadata["schema_fingerprint"]
    if current_fingerprint != saved_fingerprint:
        raise ValueError(
            "Schema fingerprint mismatch: corpus file was built with a different schema version. "
            "Re-build with --save-corpus."
        )

    # Validate logic version
    if metadata["logic_version"] != CORPUS_LOGIC_VERSION:
        raise ValueError(
            f"Logic version mismatch: saved {metadata['logic_version']}, current {CORPUS_LOGIC_VERSION}. "
            "Re-build with --save-corpus."
        )
    if metadata.get("first_seen_protocol") != "minimum_timestamp_per_namespaced_item_in_all_cleaned_interactions_v1":
        raise ValueError("Corpus lacks the cleaned-interaction first_seen_ts provenance; rebuild corpus.")

    # Validate min_coverage
    if metadata["min_coverage"] != min_coverage:
        raise ValueError(
            f"min_coverage mismatch: saved {metadata['min_coverage']}, current {min_coverage}. "
            "Re-build with --save-corpus or adjust config."
        )

    version = metadata["format_version"]
    if version == 2 and (metadata.get("source_hash_protocol") != "sha256_file_bytes_v1"
                         or metadata.get("mapping_hash_protocol") != "sorted_key_index_json_v1"):
        raise ValueError("Corpus provenance hash protocol mismatch")
    if version == 2 and metadata.get("source_domains") != [d for d, _ in meta_files]:
        raise ValueError("Source metadata domain/order mismatch")

    # Validate source hashes
    current_hashes = []
    missing_sources = []
    for index, (domain, meta_path) in enumerate(meta_files):
        meta_path = Path(meta_path)
        if not meta_path.exists():
            if not allow_missing_sources:
                raise FileNotFoundError(f"Meta file not found: {meta_path}")
            missing_sources.append(str(meta_path))
            current_hashes.append(None)
            continue
        stat = meta_path.stat()
        file_key = f"{meta_path}:{stat.st_size}:{stat.st_mtime}"
        current_hashes.append(file_hash(meta_path) if version == 2 else hashlib.sha256(file_key.encode("utf-8")).hexdigest())

    saved_hashes = metadata["source_hashes"]
    if len(saved_hashes) != len(current_hashes):
        raise ValueError("Source metadata list mismatch: rebuild corpus with the current domain set.")
    mismatched_sources = [
        index for index, current in enumerate(current_hashes)
        if current is not None and current != saved_hashes[index]
    ]
    if mismatched_sources:
        raise ValueError(
            f"Source file metadata mismatch at indexes {mismatched_sources}: meta files have changed since corpus was saved. "
            "Re-build with --save-corpus."
        )
    if missing_sources:
        print("  Corpus source validation skipped for missing metadata files: " + ", ".join(missing_sources))

    # Validate mapping hash
    item_keys = sorted(item2id.keys())
    current_mapping_hash = mapping_hash(item2id) if version == 2 else hashlib.sha256("".join(item_keys).encode("utf-8")).hexdigest()
    if current_mapping_hash != metadata["mapping_hash"]:
        raise ValueError(
            "Mapping hash mismatch: item2id has changed since corpus was saved. "
            "Re-build with --save-corpus."
        )

    # Validate num_items
    if len(item2id) != metadata["num_items"]:
        raise ValueError(
            f"num_items mismatch: saved {metadata['num_items']}, current {len(item2id)}. "
            "Re-build with --save-corpus."
        )

    if version == 2 and file_hash(path) != metadata.get("artifact_sha256"):
        raise ValueError("Corpus artifact checksum mismatch")

    # Load corpus. Default: SQLite backup into memory (fast queries, ~4.5GB RAM).
    # CORPUS_IN_MEMORY=0 opens the artifact read-only in place instead — same
    # query_only/authorizer protections, zero copy, for RAM-constrained hosts.
    t_backup = time.perf_counter()
    in_memory = os.environ.get("CORPUS_IN_MEMORY", "1") != "0"
    if in_memory:
        mem_conn = sqlite3.connect(":memory:", check_same_thread=False)
        file_conn = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True)
        try:
            file_conn.backup(mem_conn)
            mem_conn.commit()
        finally:
            file_conn.close()
    else:
        mem_conn = sqlite3.connect(path.resolve().as_uri() + "?mode=ro", uri=True, check_same_thread=False)

    backup_time = time.perf_counter() - t_backup
    print(f"  Corpus backup: {backup_time:.2f}s" + ("" if in_memory else " (skipped: file-backed)"))

    # Validate table/index/FTS existence
    required_tables = ["items", "item_categories", "items_fts"]
    for table in required_tables:
        cur = mem_conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name=?", (table,))
        if cur.fetchone() is None:
            raise ValueError(f"Corpus file missing required table: {table}")

    first_seen_count = int(mem_conn.execute(
        "SELECT COUNT(*) FROM items WHERE first_seen_ts IS NOT NULL"
    ).fetchone()[0])
    if first_seen_count != int(metadata.get("num_items_with_first_seen_ts", -1)):
        raise ValueError("Corpus first_seen_ts coverage does not match saved provenance; rebuild corpus.")

    # Check indexes exist
    required_indexes = ["idx_items_id", "idx_items_domain", "idx_cat_item"]
    for idx in required_indexes:
        cur = mem_conn.execute("SELECT name FROM sqlite_master WHERE type='index' AND name=?", (idx,))
        if cur.fetchone() is None:
            raise ValueError(f"Corpus file missing required index: {idx}")

    # Create ItemCorpus (this will set query_only and authorizer)
    corpus = ItemCorpus(mem_conn)
    corpus._source_provenance = {"format_version": version,
        "source_hash_protocol": metadata.get("source_hash_protocol", "legacy_path_size_mtime"),
        "mapping_hash_protocol": metadata.get("mapping_hash_protocol", "legacy_keys_only"),
        "coverage_by_domain": metadata.get("coverage_by_domain", {}),
        "metadata_duplicates_dropped_by_domain": metadata.get("metadata_duplicates_dropped_by_domain", {}),
        "missing_sources": missing_sources,
        "metadata_temporal_validity": "first_seen proxy only; static metadata validity unverified"}

    load_time = time.perf_counter() - t0
    file_size_mb = path.stat().st_size / (1024 * 1024)
    print(f"  Corpus load total: {load_time:.2f}s ({file_size_mb:.1f} MB)")

    return corpus, metadata["coverage"]
