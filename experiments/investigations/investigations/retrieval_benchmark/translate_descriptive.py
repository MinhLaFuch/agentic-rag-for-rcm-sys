"""Regenerate EN translations for the 196 descriptive VI queries.

Reads descriptive_queries.jsonl ({item_idx, query}), resolves item_idx ->
item_id via resource/mapped/multi_domain/item2id.json, translates each VI
query to short EN search keywords, writes target_query_translations.jsonl
({item_id, en_query}) — same contract as gen_queries.py's translate step.

Resumable: re-run skips item_ids already present in the output file.
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from package.api import LLMMessage, build_llm_provider  # noqa: E402
from package.config import load_config  # noqa: E402

BATCH = 10


def chat(provider, system: str, user: str, max_tokens: int = 2000) -> str:
    for attempt in range(3):
        try:
            r = provider.complete(
                [LLMMessage(role="system", content=system),
                 LLMMessage(role="user", content=user)],
                temperature=0.2, max_tokens=max_tokens)
            return r.text
        except Exception as exc:  # noqa: BLE001
            print(f"  llm error attempt {attempt}: {exc}", file=sys.stderr, flush=True)
            time.sleep(5 * (attempt + 1))
    raise RuntimeError("LLM failed 3x")


def parse_json(text: str):
    return json.loads(text[text.index("{"):text.rindex("}") + 1])


def main() -> None:
    provider = build_llm_provider(load_config("agent/llm"))
    idx2id = {int(v): k for k, v in
              json.loads((ROOT / "resource/mapped/multi_domain/item2id.json")
                         .read_text()).items()}
    rows = []
    for line in (OUT / "descriptive_queries.jsonl").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        r = json.loads(line)
        iid = idx2id.get(int(r["item_idx"]))
        if iid:
            rows.append({"item_id": iid, "vi_query": r["query"]})
    print(f"{len(rows)} descriptive queries resolved to item_ids", flush=True)

    out_path = OUT / "target_query_translations.jsonl"
    done = set()
    if out_path.exists():
        for line in out_path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                done.add(json.loads(line)["item_id"])
    todo = [x for x in rows if x["item_id"] not in done]
    print(f"EN translations: {len(done)} done, {len(todo)} todo", flush=True)

    system = ("Translate each Vietnamese e-commerce request into natural English "
              "search keywords/phrases a shopper would use. Keep it short "
              "(2-8 words). Reply JSON only: "
              "{\"translations\": [{\"item_id\": \"...\", \"en_query\": \"...\"}, ...]}")
    with out_path.open("a", encoding="utf-8") as f:
        for i in range(0, len(todo), BATCH):
            batch = todo[i:i + BATCH]
            user = "Queries:\n" + json.dumps(batch, ensure_ascii=False, indent=1)
            text = chat(provider, system, user)
            try:
                for t in parse_json(text)["translations"]:
                    f.write(json.dumps(t, ensure_ascii=False) + "\n")
                f.flush()
            except Exception as exc:  # noqa: BLE001
                print(f"  batch {i//BATCH} parse fail: {exc}\n{text[:300]}",
                      file=sys.stderr, flush=True)
            print(f"  EN batch {i//BATCH + 1}/{(len(todo)+BATCH-1)//BATCH}", flush=True)
    print("done", flush=True)


if __name__ == "__main__":
    sys.exit(main())
