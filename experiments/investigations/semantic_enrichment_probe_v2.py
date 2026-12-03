"""Refined semantic-enrichment probe (v2) — bge-m3 + descriptive_kind baseline.

Fixes the three strikes of semantic_enrichment_probe.py (MiniLM-L6 256-wordpiece
English-centric context, raw-VI queries were fine for MiniLM but not for it,
concat-only fusion):

  * Model: BAAI/bge-m3 (multilingual, ~8k-token context, CUDA).
  * Run: experiments/agent_eval/descriptive_kind/exp_5/run_1 (current best arm,
    includes 196 descriptive requests; prompt_fix/exp_2 had none).
  * Queries: raw Vietnamese request text — descriptive_kind requests have NO
    EN translations (request_translations.jsonl covers only the 152
    campaign_005 non-descriptive ids). bge-m3 is multilingual by design, so
    raw VI is the intended input; documented as the query-side choice.
  * Arms:
      title    — production doc format, title only (baseline)
      concat   — title doc + features + description/details (truncated)
      weighted — alpha*sim(title_doc) + (1-alpha)*sim(enrich-only doc),
                 alpha in {0.5, 0.7, 0.9}  (late fusion, no dilution)
      desc200  — title doc + first ~200 chars of description only

Missed-target methodology identical to the original probe: requests where
NOT (task_success AND recall@10>0); target missed if not in trajectory
"recommended". Headroom criterion per missed target: arm similarity of the
target exceeds the MINIMUM arm similarity over that request's recommended
items (i.e. it could plausibly crack top-10).

Read-only w.r.t. package code. Output: investigations/semantic_enrichment_probe_v2.json
"""
import gzip
import json
import sqlite3
import sys
import time
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).parent
SRC = HERE.parent
RUN = SRC / "experiments" / "agent_eval" / "descriptive_kind" / "exp_5" / "run_1"
CORPUS = SRC / "resource" / "corpus" / "multi_domain" / "corpus_multi_domain.sqlite"
RAW = SRC / "resource" / "raw"
ITEM2ID = SRC / "resource" / "mapped" / "multi_domain" / "item2id.json"
OUT = HERE / "semantic_enrichment_probe_v2.json"
MODEL_ID = "BAAI/bge-m3"
KIND = "descriptive"  # restrict to descriptive requests (the enrichment hypothesis)
CONCAT_CHAR_CAP = 16000  # ~4k tokens, well under bge-m3's 8k
ALPHAS = (0.5, 0.7, 0.9)

sys.path.insert(0, str(HERE))
from dropped_fields_probe import meta_text  # noqa: E402


def desc_text(row: dict) -> str:
    """Description field only (str or list), joined."""
    desc = row.get("description")
    if isinstance(desc, str):
        try:
            desc = json.loads(desc)
        except Exception:
            pass
    if isinstance(desc, list):
        return " ".join(str(d) for d in desc)
    return str(desc) if desc else ""


def doc_title(it: dict, cats: list[str]) -> str:
    return (f"{it.get('title') or ''}. Store: {it.get('store') or ''}. "
            f"Main: {it.get('main_category') or ''}. "
            f"Categories: {', '.join(sorted(cats))}.")


def load_missed(kind_filter: str | None):
    requests = {}
    for line in open(RUN / "requests.jsonl", encoding="utf-8"):
        r = json.loads(line)
        requests[r["request_id"]] = r
    recommended = {}
    for line in open(RUN / "trajectories.jsonl", encoding="utf-8"):
        t = json.loads(line)
        recommended[t["request_id"]] = t.get("recommended") or []
    scored = {}
    for line in open(RUN / "scored.jsonl", encoding="utf-8"):
        s = json.loads(line)
        scored[s["request_id"]] = s
    idx2id = {v: k for k, v in json.load(open(ITEM2ID)).items()}

    misses = []
    for rid, req in requests.items():
        if kind_filter and req.get("kind") != kind_filter:
            continue
        s = scored.get(rid, {})
        if s.get("task_success") and (s.get("recall@10") or 0) > 0:
            continue
        rec = set(recommended.get(rid, []))
        for tidx in req.get("targets") or []:
            tid = idx2id.get(int(tidx))
            if tid and tid not in rec:
                misses.append((rid, req.get("kind"), tid))
    return requests, recommended, misses


def scan_meta(needed: dict[str, set[str]]) -> dict[str, dict]:
    """tid -> {'enrich': meta_text, 'desc': description-only text}."""
    out = {}
    for dom, asins in needed.items():
        path = RAW / f"meta_{dom}.jsonl.gz"
        found = 0
        with gzip.open(path, "rt", encoding="utf-8") as f:
            for line in f:
                try:
                    row = json.loads(line)
                except json.JSONDecodeError:
                    continue
                asin = row.get("parent_asin")
                if asin in asins:
                    out[f"{dom}::{asin}"] = {
                        "enrich": meta_text(row),
                        "desc": desc_text(row),
                    }
                    found += 1
                    if found == len(asins):
                        break
        print(f"{dom}: {found}/{len(asins)} meta rows", flush=True)
    return out


def main() -> None:
    t0 = time.time()
    requests, recommended, misses = load_missed(KIND)
    print(f"missed {KIND} targets: {len(misses)} across "
          f"{len({m[0] for m in misses})} requests", flush=True)

    conn = sqlite3.connect(f"file:{CORPUS}?mode=ro", uri=True)
    items = {r[0]: dict(zip(("item_id", "domain", "original_item_id", "first_seen_ts",
                             "title", "store", "price", "average_rating",
                             "rating_number", "main_category"), r))
             for r in conn.execute("SELECT * FROM items")}
    cats = defaultdict(list)
    for iid, cat in conn.execute("SELECT item_id, category FROM item_categories"):
        cats[iid].append(cat)
    conn.close()

    miss_rids = sorted({m[0] for m in misses})
    rec_ids = sorted({iid for rid in miss_rids for iid in recommended.get(rid, [])})
    tgt_ids = sorted({tid for _, _, tid in misses})
    all_ids = sorted(set(rec_ids) | set(tgt_ids))
    print(f"items: {len(all_ids)} total ({len(tgt_ids)} targets, "
          f"{len(rec_ids)} recommended)", flush=True)

    # --- meta scan for targets AND recommended (enrich docs needed both sides)
    needed = defaultdict(set)
    for tid in all_ids:
        dom, asin = tid.split("::", 1)
        needed[dom].add(asin)
    meta = scan_meta(dict(needed))
    n_meta = sum(1 for t in all_ids if meta.get(t, {}).get("enrich"))
    print(f"meta found for {n_meta}/{len(all_ids)} items", flush=True)

    # --- build doc variants per item
    # variants: title, enrich, concat, desc200
    docs = defaultdict(dict)  # tid -> {variant: text}
    for tid in all_ids:
        it = items.get(tid)
        if not it:
            continue
        base = doc_title(it, cats.get(tid, []))
        m = meta.get(tid, {})
        enr = (m.get("enrich") or "").strip()
        desc = (m.get("desc") or "").strip()
        docs[tid]["title"] = base
        docs[tid]["enrich"] = enr
        docs[tid]["concat"] = (base + " " + enr)[:CONCAT_CHAR_CAP]
        docs[tid]["desc200"] = base + " " + desc[:200]

    # --- texts to embed
    texts, keys = [], []
    q_texts = {rid: requests[rid]["text"] for rid in miss_rids}
    for rid in miss_rids:
        texts.append(q_texts[rid]); keys.append(("q", rid))
    for tid in all_ids:
        for var in ("title", "enrich", "concat", "desc200"):
            d = docs.get(tid, {}).get(var)
            if d:
                texts.append(d); keys.append(("d", tid, var))
    print(f"embedding {len(texts)} texts with {MODEL_ID} ...", flush=True)

    from sentence_transformers import SentenceTransformer
    model = SentenceTransformer(MODEL_ID)
    emb = model.encode(texts, batch_size=32, normalize_embeddings=True,
                       show_progress_bar=True)
    vec = {k: emb[i] for i, k in enumerate(keys)}
    del emb

    def sim(qrid: str, tid: str, arm: str, alpha: float | None = None) -> float:
        qv = vec.get(("q", qrid))
        if qv is None:
            return -1.0
        if arm == "weighted":
            s_t = float(qv @ vec[("d", tid, "title")]) if ("d", tid, "title") in vec else -1.0
            s_e = float(qv @ vec[("d", tid, "enrich")]) if ("d", tid, "enrich") in vec else -1.0
            if s_t < 0 or s_e < 0:
                return -1.0
            return alpha * s_t + (1 - alpha) * s_e
        var = {"title": "title", "concat": "concat", "desc200": "desc200"}[arm]
        dv = vec.get(("d", tid, var))
        return float(qv @ dv) if dv is not None else -1.0

    arms = ["title", "concat", "desc200"] + \
           [("weighted", a) for a in ALPHAS]

    # per-request recommended item lists (only items with docs)
    rec_by_req = {rid: [t for t in recommended.get(rid, []) if t in docs]
                  for rid in miss_rids}

    results = []  # per missed target
    for rid, kind, tid in misses:
        if tid not in docs:
            continue
        row = {"request_id": rid, "kind": kind, "item_id": tid}
        for arm in arms:
            name = arm if isinstance(arm, str) else f"weighted_a{arm[1]}"
            alpha = arm[1] if isinstance(arm, tuple) else None
            s_t = sim(rid, tid, arm if isinstance(arm, str) else "weighted", alpha)
            rec_sims = [sim(rid, r, arm if isinstance(arm, str) else "weighted", alpha)
                        for r in rec_by_req.get(rid, [])]
            rec_sims = [s for s in rec_sims if s > -1]
            worst = min(rec_sims) if rec_sims else None
            row[name] = {"sim_target": round(s_t, 5),
                         "sim_worst_rec": round(worst, 5) if worst is not None else None,
                         "headroom": (worst is not None and s_t > worst)}
        results.append(row)

    # --- aggregate
    def agg(arm_name):
        deltas, improved, headroom = [], 0, 0
        n = 0
        for r in results:
            a, b = r.get("title"), r.get(arm_name)
            if not a or not b or a["sim_target"] is None or b["sim_target"] is None:
                continue
            if a["sim_worst_rec"] is None or b["sim_worst_rec"] is None:
                continue
            n += 1
            d_arm = b["sim_target"] - b["sim_worst_rec"]
            d_base = a["sim_target"] - a["sim_worst_rec"]
            deltas.append(d_arm - d_base)
            improved += int(d_arm > d_base)
            headroom += int(b["headroom"])
        return {"n": n,
                "mean_delta_vs_baseline": round(float(np.mean(deltas)), 5) if deltas else None,
                "pct_improved": round(100 * improved / n, 1) if n else None,
                "pct_headroom": round(100 * headroom / n, 1) if n else None,
                "mean_abs_delta_arm": None}

    summary = {}
    for arm in ["title", "concat", "desc200", "weighted_a0.5", "weighted_a0.7", "weighted_a0.9"]:
        summary[arm] = agg(arm)

    # target-sim deltas over ALL missed targets (incl. requests with empty
    # recommended lists where the ranking criterion is undefined)
    target_sim_delta = {}
    for arm_name in ["concat", "desc200", "weighted_a0.5", "weighted_a0.7", "weighted_a0.9"]:
        diffs = [r[arm_name]["sim_target"] - r["title"]["sim_target"]
                 for r in results
                 if r.get(arm_name) and r[arm_name]["sim_target"] is not None
                 and r["title"]["sim_target"] is not None]
        target_sim_delta[arm_name] = {
            "n": len(diffs),
            "mean": round(float(np.mean(diffs)), 5) if diffs else None,
            "median": round(float(np.median(diffs)), 5) if diffs else None,
            "pct_up": round(100 * float(np.mean([x > 0 for x in diffs])), 1) if diffs else None,
        }

    # baseline absolute stats
    base_d = [r["title"]["sim_target"] - r["title"]["sim_worst_rec"]
              for r in results
              if r.get("title") and r["title"]["sim_worst_rec"] is not None]
    summary["_baseline"] = {
        "n": len(base_d),
        "mean_delta_target_minus_worstrec": round(float(np.mean(base_d)), 5) if base_d else None,
        "pct_headroom_baseline": round(100 * sum(1 for r in results
            if r.get("title") and r["title"]["headroom"]) / max(len(results), 1), 1),
    }

    payload = {
        "run": str(RUN.relative_to(SRC)),
        "kind_filter": KIND,
        "model": MODEL_ID,
        "query_side": "raw Vietnamese request text (no EN translations exist for "
                      "descriptive_kind requests; bge-m3 is multilingual)",
        "concat_char_cap": CONCAT_CHAR_CAP,
        "n_missed": len(results),
        "n_requests": len(miss_rids),
        "n_items_embedded_docs": sum(len(v) for v in docs.values()),
        "elapsed_s": round(time.time() - t0, 1),
        "summary": summary,
        "target_sim_delta_all_missed": target_sim_delta,
        "per_target": results,
    }
    OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(summary, indent=1))
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
