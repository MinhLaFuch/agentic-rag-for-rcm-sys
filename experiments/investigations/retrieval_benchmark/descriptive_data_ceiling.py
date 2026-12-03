"""Data-ceiling probe for the `descriptive` request kind.

Question: for the 196 descriptive targets, how much of each query's content
is even present in the fields the pipeline indexes (title + categories),
vs only in DROPPED raw fields (features/description/details/brand), vs
nowhere (hallucinated attributes)?

Query side uses the EN translations (VI tokens can't overlap EN catalog
text). Also correlates visible-coverage with exp_5 task_success to test
whether the data ceiling explains the ~0.40 plateau.

Read-only inputs; output: investigations/descriptive_data_ceiling.json
"""
from __future__ import annotations

import gzip
import json
import re
import sqlite3
from pathlib import Path

HERE = Path(__file__).parent
SRC = HERE.parents[1]  # src/ root
RUN = SRC / "experiments" / "agent_eval" / "descriptive_kind" / "exp_5" / "run_1"
CORPUS = SRC / "resource" / "corpus" / "multi_domain" / "corpus_multi_domain.sqlite"
RAW = SRC / "resource" / "raw"
ITEM2ID = SRC / "resource" / "mapped" / "multi_domain" / "item2id.json"
OUT = HERE / "descriptive_data_ceiling.json"

TOKEN_RE = re.compile(r"[a-zA-Z0-9]+")
STOP = set("""
a an the and or of for to in on at with by from is are was were be been being
this that these those it its as not no do does did have has had will would can
could should may might you your my our we i he she they them his her their
new best top buy get find want need like use used using work works make makes
set kit pack pcs pc piece pieces inch inches cm mm gb tb mb oz lb ml liter
""".split())


def tokens(text: str) -> set[str]:
    out = set()
    for t in TOKEN_RE.findall(text or ""):
        t = t.lower()
        if len(t) < 2 or t in STOP:
            continue
        out.add(t)
        if t.endswith("s") and len(t) > 3:
            out.add(t[:-1])  # naive deplural
    return out


def meta_text(row: dict) -> str:
    parts = []
    feats = row.get("features")
    if isinstance(feats, str):
        try:
            feats = json.loads(feats)
        except Exception:
            feats = [feats]
    if isinstance(feats, list):
        parts.extend(str(f) for f in feats)
    desc = row.get("description")
    if isinstance(desc, str):
        try:
            desc = json.loads(desc)
        except Exception:
            pass
    if isinstance(desc, list):
        parts.extend(str(d) for d in desc)
    elif desc:
        parts.append(str(desc))
    det = row.get("details")
    if isinstance(det, str):
        try:
            det = json.loads(det)
        except Exception:
            det = {}
    if isinstance(det, dict):
        parts.extend(str(v) for v in det.values())
    elif isinstance(det, list):
        parts.extend(str(v) for _, v in det)
    if row.get("brand"):
        parts.append(str(row["brand"]))
    return " ".join(parts)


def main() -> None:
    # item_idx -> VI query; item2id idx->id
    vi = {int(json.loads(l)["item_idx"]): json.loads(l)["query"]
          for l in (HERE / "descriptive_queries.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()}
    idx2id = {int(v): k for k, v in json.loads(ITEM2ID.read_text()).items()}
    en = {json.loads(l)["item_id"]: json.loads(l)["en_query"]
          for l in (HERE / "target_query_translations.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()}

    # exp_5 outcome per descriptive request (match request text -> VI query -> item_idx)
    outcome = {}  # item_idx -> task_success bool
    q2idx = {q: i for i, q in vi.items()}
    for line in open(RUN / "requests.jsonl", encoding="utf-8"):
        r = json.loads(line)
        if r.get("kind") != "descriptive":
            continue
        for q, i in q2idx.items():
            if q in (r.get("text") or ""):
                outcome[i] = None  # filled below via scored
                break
    scored = {}
    for line in open(RUN / "scored.jsonl", encoding="utf-8"):
        s = json.loads(line)
        scored[s["request_id"]] = s
    # requests.jsonl rows have request_id; rescore match
    for line in open(RUN / "requests.jsonl", encoding="utf-8"):
        r = json.loads(line)
        if r.get("kind") != "descriptive":
            continue
        text = r.get("text") or ""
        hit = [i for q, i in q2idx.items() if q in text]
        if hit and r["request_id"] in scored:
            outcome[hit[0]] = bool(scored[r["request_id"]].get("task_success"))

    conn = sqlite3.connect(f"file:{CORPUS}?mode=ro", uri=True)
    items = {r[0]: {"title": r[1] or "", "main": r[2] or ""}
             for r in conn.execute("SELECT item_id, title, main_category FROM items")}
    cats = {}
    for iid, cat in conn.execute("SELECT item_id, category FROM item_categories"):
        cats.setdefault(iid, []).append(cat)
    conn.close()

    needed = {}
    for idx, iid in idx2id.items():
        if idx in vi and iid in en:
            dom, asin = iid.split("::", 1)
            needed.setdefault(dom, {})[asin] = idx

    meta = {}
    for dom, m in needed.items():
        path = RAW / f"meta_{dom}.jsonl.gz"
        if not path.exists():
            continue
        with gzip.open(path, "rt", encoding="utf-8") as f:
            for line in f:
                try:
                    row = json.loads(line)
                except json.JSONDecodeError:
                    continue
                asin = row.get("parent_asin")
                if asin in m:
                    meta[f"{dom}::{asin}"] = row
        print(f"{dom}: needed={len(m)} found={sum(1 for k in meta if k.startswith(dom+'::'))}", flush=True)

    rows = []
    for idx, q_vi in sorted(vi.items()):
        iid = idx2id.get(idx)
        if not iid or iid not in en:
            continue
        qt = tokens(en[iid])
        if not qt:
            continue
        it = items.get(iid, {})
        visible = tokens((it.get("title") or "") + " " + (it.get("main") or "")
                         + " " + " ".join(cats.get(iid, [])))
        row = meta.get(iid)
        drop_toks = tokens(meta_text(row)) if row else set()
        vis_hit = qt & visible
        drop_only = (qt & drop_toks) - visible
        nowhere = qt - visible - drop_toks
        rows.append({
            "item_idx": idx, "item_id": iid,
            "en_query": en[iid], "vi_query": q_vi[:120],
            "n_qtoks": len(qt),
            "visible_coverage": round(len(vis_hit) / len(qt), 3),
            "dropped_only_coverage": round(len(drop_only) / len(qt), 3),
            "nowhere_coverage": round(len(nowhere) / len(qt), 3),
            "visible_tokens": sorted(vis_hit), "dropped_only_tokens": sorted(drop_only),
            "nowhere_tokens": sorted(nowhere),
            "task_success": outcome.get(idx),
            "title": (it.get("title") or "")[:100],
        })

    def agg(sub, key):
        v = [r[key] for r in sub if r.get(key) is not None]
        return round(sum(v) / len(v), 3) if v else None

    ok = [r for r in rows if r.get("task_success") is True]
    fail = [r for r in rows if r.get("task_success") is False]
    report = {
        "method": "EN-translated query tokens vs indexed fields (title+main_category+categories) "
                  "vs dropped raw fields (features/description/details/brand). naive token match + deplural.",
        "n": len(rows),
        "mean_visible_coverage": agg(rows, "visible_coverage"),
        "mean_dropped_only_coverage": agg(rows, "dropped_only_coverage"),
        "mean_nowhere_coverage": agg(rows, "nowhere_coverage"),
        "pct_visible_ge_50": round(100 * sum(1 for r in rows if r["visible_coverage"] >= 0.5) / len(rows), 1),
        "pct_dropped_only_ge_30": round(100 * sum(1 for r in rows if r["dropped_only_coverage"] >= 0.3) / len(rows), 1),
        "pct_nowhere_ge_30": round(100 * sum(1 for r in rows if r["nowhere_coverage"] >= 0.3) / len(rows), 1),
        "by_outcome": {
            "task_success": {"n": len(ok), "mean_visible": agg(ok, "visible_coverage"),
                             "mean_dropped_only": agg(ok, "dropped_only_coverage"),
                             "mean_nowhere": agg(ok, "nowhere_coverage")},
            "task_fail": {"n": len(fail), "mean_visible": agg(fail, "visible_coverage"),
                          "mean_dropped_only": agg(fail, "dropped_only_coverage"),
                          "mean_nowhere": agg(fail, "nowhere_coverage")},
        },
        "worst_visible": sorted(rows, key=lambda r: r["visible_coverage"])[:15],
        "rows": rows,
    }
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "rows"}, ensure_ascii=False, indent=1)[:3000])
    print(f"-> {OUT}")


if __name__ == "__main__":
    main()
