"""Build item_images.parquet — per-item product image URL sidecar for the demo UI.

Scans resource/raw/meta_<Domain>.jsonl.gz, extracts the best image URL
(``images[].large`` preferred, ``thumb`` fallback), and writes a parquet
with columns ``item_id`` (``Domain::parent_asin``) and ``image_url``.
Rows are filtered to item_ids present in the mapped ``item2id.json`` so the
sidecar only covers items the demo can actually show.

This is a demo-only sidecar (SIDECAR approach): no corpus rebuild needed.

Usage:
    python scripts/data_pipeline/build_item_images.py \
        --raw-dir resource/raw \
        --mapped resource/mapped/multi_domain/item2id.json \
        --out resource/corpus/multi_domain/item_images.parquet
"""
from __future__ import annotations

import argparse
import gzip
import json
from pathlib import Path

import pandas as pd

from package.config import get_data_paths


def iter_meta(path: Path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                yield json.loads(line)
            except json.JSONDecodeError:
                continue


def extract_image_url(row: dict) -> str | None:
    images = row.get("images")
    if not isinstance(images, list):
        return None
    thumb = None
    for img in images:
        if not isinstance(img, dict):
            continue
        large = img.get("large")
        if isinstance(large, str) and large:
            return large
        if thumb is None:
            t = img.get("thumb")
            if isinstance(t, str) and t:
                thumb = t
    return thumb


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--raw-dir", type=Path, default=get_data_paths().raw_dir)
    ap.add_argument("--mapped", type=Path,
                    default=get_data_paths().mapped_dir / "item2id.json",
                    help="item2id.json used to filter item_ids (pass empty string to skip)")
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--domains", nargs="*", default=None,
                    help="domain names (file stems minus meta_); default = all meta_*.jsonl.gz")
    args = ap.parse_args()

    keep: set[str] | None = None
    if args.mapped and str(args.mapped) != "":
        print(f"loading item ids from {args.mapped} ...", flush=True)
        keep = set(json.load(open(args.mapped, encoding="utf-8")).keys())
        print(f"  {len(keep):,} mapped item ids", flush=True)

    if args.domains:
        files = [args.raw_dir / f"meta_{d}.jsonl.gz" for d in args.domains]
    else:
        files = sorted(args.raw_dir.glob("meta_*.jsonl.gz"))

    rows = []
    for path in files:
        if not path.exists():
            print(f"skip missing {path}", flush=True)
            continue
        domain = path.name[len("meta_"):-len(".jsonl.gz")]
        n = kept = 0
        seen = set()
        for r in iter_meta(path):
            n += 1
            asin = r.get("parent_asin")
            if not asin:
                continue
            item_id = f"{domain}::{asin}"
            if item_id in seen:
                continue
            url = extract_image_url(r)
            if not url:
                continue
            if keep is not None and item_id not in keep:
                continue
            seen.add(item_id)
            rows.append((item_id, url))
            kept += 1
        print(f"{domain}: {n:,} rows -> {kept:,} image urls", flush=True)

    df = pd.DataFrame(rows, columns=["item_id", "image_url"])
    df = df.drop_duplicates("item_id", keep="first")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    df.to_parquet(args.out, index=False)
    print(f"saved {len(df):,} items -> {args.out}", flush=True)


if __name__ == "__main__":
    main()
