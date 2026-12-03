"""Rebuild descriptive_queries.jsonl against the CURRENT (v3) item2id.

Bug being fixed: the original descriptive_queries.jsonl (2026-11-25) was built
against the pre-v3 item2id index space. The v3 corpus rebuild (2026-11-28)
reassigned item_idx values, so every descriptive request's target silently
pointed at an unrelated item (verified: Joy-Con case query -> 8TB HDD target).
The intended item set survives as target_item_ids.json (196 stable
'Domain::ASIN' ids); this script re-derives item_idx from the current mapping
and regenerates the missing target_queries.jsonl (VI queries per item_id)
so the whole chain is reproducible.

Outputs:
  target_queries.jsonl       {item_id, vi_query}   (restored artifact)
  descriptive_queries.jsonl  {item_idx, query}     (corrected, sorted by idx)

    set -a && source .env && set +a
    PYTHONPATH=. python investigations/retrieval_benchmark/rebuild_descriptive_queries.py
"""
from __future__ import annotations

import json
import sqlite3
import sys
import time
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from package.api import LLMMessage, build_llm_provider  # noqa: E402
from package.config import load_config  # noqa: E402

DB = ROOT / "resource/corpus/multi_domain/corpus_multi_domain.sqlite"
ITEM2ID = ROOT / "resource/mapped/multi_domain/item2id.json"
BATCH = 10

EXEMPLARS = [
    "Tôi muốn tìm tai nghe chụp tai chống ồn để đi làm mỗi ngày.",
    "Cần một cái loa bluetooth nhỏ gọn, pin dùng được cả ngày.",
    "Tôi đang tìm đồ chơi xếp hình cho bé khoảng 3 tuổi.",
    "Cho tôi xin gợi ý bàn phím cơ không dây tầm giá 1-2 triệu.",
    "Cần mua ổ cứng ngoài để backup ảnh, dung lượng lớn.",
]


def llm():
    return build_llm_provider(load_config("agent/llm"))


def chat(provider, system: str, user: str, max_tokens: int = 2000) -> str:
    for attempt in range(3):
        try:
            r = provider.complete(
                [LLMMessage(role="system", content=system),
                 LLMMessage(role="user", content=user)],
                temperature=0.7, max_tokens=max_tokens)
            return r.text
        except Exception as exc:  # noqa: BLE001
            print(f"  llm error attempt {attempt}: {exc}", file=sys.stderr, flush=True)
            time.sleep(5 * (attempt + 1))
    raise RuntimeError("LLM failed 3x")


def parse_json(text: str):
    return json.loads(text[text.index("{"):text.rindex("}") + 1])


def load_item_meta(item_ids: list[str]) -> pd.DataFrame:
    conn = sqlite3.connect(f"file:{DB}?mode=ro", uri=True)
    rows = []
    for iid in item_ids:
        row = conn.execute(
            "SELECT item_id, domain, title, store, price, main_category "
            "FROM items WHERE item_id = ?", (iid,)).fetchone()
        if row is None:
            continue
        cats = [c for (c,) in conn.execute(
            "SELECT category FROM item_categories WHERE item_id = ? ORDER BY category",
            (iid,))]
        rows.append({"item_id": row[0], "domain": row[1], "title": row[2],
                     "store": row[3], "price": row[4], "main_category": row[5],
                     "categories": cats})
    conn.close()
    return pd.DataFrame(rows)


def gen_vi(provider, df: pd.DataFrame) -> dict[str, str]:
    out_path = OUT / "target_queries.jsonl"
    done: dict[str, str] = {}
    if out_path.exists():
        for line in out_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                r = json.loads(line)
                done[r["item_id"]] = r["vi_query"]
    todo = df[~df["item_id"].isin(done)]
    print(f"VI queries: {len(done)} done, {len(todo)} todo", flush=True)

    system = (
        "You write realistic Vietnamese e-commerce shopping requests for an "
        "Amazon-like catalog. For EACH item below, write ONE natural Vietnamese "
        "request a shopper would type, describing what they want WITHOUT copying "
        "the English product title, brand names, or model numbers. Vary phrasing "
        "like these examples:\n" + "\n".join(f"- {e}" for e in EXEMPLARS) +
        "\nReply with JSON only: {\"queries\": [{\"item_id\": \"...\", \"vi_query\": \"...\"}, ...]}"
    )
    rows = list(todo.itertuples(index=False))
    with out_path.open("a", encoding="utf-8") as f:
        for i in range(0, len(rows), BATCH):
            batch = rows[i:i + BATCH]
            payload = [{"item_id": r.item_id, "title": r.title,
                        "main_category": r.main_category,
                        "categories": list(r.categories)[:4], "price": r.price}
                       for r in batch]
            text = chat(provider, system,
                        "Items:\n" + json.dumps(payload, ensure_ascii=False, indent=1))
            try:
                for q in parse_json(text)["queries"]:
                    f.write(json.dumps(q, ensure_ascii=False) + "\n")
                    done[q["item_id"]] = q["vi_query"]
                f.flush()
            except Exception as exc:  # noqa: BLE001
                print(f"  batch {i//BATCH} parse fail: {exc}\n{text[:300]}",
                      file=sys.stderr, flush=True)
            print(f"  VI batch {i//BATCH + 1}/{(len(rows)+BATCH-1)//BATCH}", flush=True)
    return done


def main() -> None:
    item2id = {k: int(v) for k, v in
               json.loads(ITEM2ID.read_text(encoding="utf-8")).items()}
    intended = json.loads((OUT / "target_item_ids.json").read_text(encoding="utf-8"))

    meta = load_item_meta(intended)
    print(f"metadata rows: {len(meta)}/{len(intended)}", flush=True)
    missing_meta = sorted(set(intended) - set(meta["item_id"]))
    if missing_meta:
        print(f"WARNING no corpus metadata for: {missing_meta[:10]}", flush=True)

    provider = llm()
    vi = gen_vi(provider, meta)

    rows = []
    skipped = []
    for iid in intended:
        q = vi.get(iid)
        idx = item2id.get(iid)
        if not q or idx is None:
            skipped.append(iid)
            continue
        rows.append({"item_idx": int(idx), "query": q})
    rows.sort(key=lambda r: r["item_idx"])

    out = OUT / "descriptive_queries.jsonl"
    out.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows),
                   encoding="utf-8")
    print(f"wrote {len(rows)} queries -> {out} (skipped {len(skipped)})", flush=True)
    if skipped:
        print("skipped:", skipped[:10], flush=True)


if __name__ == "__main__":
    sys.exit(main())
