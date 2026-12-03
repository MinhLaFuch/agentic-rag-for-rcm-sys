"""Offline probe: did missed targets ever appear in planner-agent tool outputs?

Reads experiments/agent_eval/descriptive_kind/exp_5/run_1/{requests,trajectories,scored}.jsonl
and resource/mapped/multi_domain/item2id.json. No LLM calls.

For each request we classify each target item id by the furthest pipeline stage it
reached inside the recorded tool `data` (full tool outputs are stored in steps[].data):
  - retrieval: SearchTool/FilterTool/SimilarTool data.candidates[].item_id
  - rank_in:  RankTool data.candidate_item_ids (scorable input pool)
  - ranked:   RankTool data.ranked[].item_id (within top_k returned)
  - fetched:  LookupTool data.items[].item_id (final shown items)
  - never:    not seen in any tool output
"""
import json, collections, os

RUN = "experiments/agent_eval/descriptive_kind/exp_5/run_1"
ITEM2ID = "resource/mapped/multi_domain/item2id.json"

# idx -> namespaced id
id2idx = json.load(open(ITEM2ID, encoding="utf8"))
idx2id = {v: k for k, v in id2idx.items()}

requests = {}
for line in open(f"{RUN}/requests.jsonl", encoding="utf8"):
    r = json.loads(line)
    requests[r["request_id"]] = r

scored = {}
for line in open(f"{RUN}/scored.jsonl", encoding="utf8"):
    r = json.loads(line)
    scored[r["request_id"]] = r

RETRIEVAL = {"SearchTool", "FilterTool", "SimilarTool"}

def collect(step):
    """Return dict stage->set(item_id) for one trajectory step."""
    tool, data = step.get("tool"), step.get("data") or {}
    out = collections.defaultdict(set)
    if tool in RETRIEVAL:
        for c in data.get("candidates") or []:
            if isinstance(c, dict) and c.get("item_id"):
                out["retrieval"].add(c["item_id"])
    elif tool == "RankTool":
        for c in data.get("candidate_item_ids") or []:
            out["rank_in"].add(c)
        for r_ in data.get("ranked") or []:
            if isinstance(r_, dict) and r_.get("item_id"):
                out["ranked"].add(r_["item_id"])
    elif tool == "LookupTool":
        for it in data.get("items") or []:
            if isinstance(it, dict) and it.get("item_id"):
                out["fetched"].add(it["item_id"])
    return out

STAGES = ["retrieval", "rank_in", "ranked", "fetched", "never"]
def stage_of(target, seen):
    if target in seen["fetched"]: return "fetched"
    if target in seen["ranked"]: return "ranked"
    if target in seen["rank_in"]: return "rank_in"
    if target in seen["retrieval"]: return "retrieval"
    return "never"

# per-request target stage table
req_rows = []
for line in open(f"{RUN}/trajectories.jsonl", encoding="utf8"):
    t = json.loads(line)
    rid = t["request_id"]
    req = requests.get(rid)
    sc = scored.get(rid)
    if req is None or sc is None:
        continue
    targets = [idx2id.get(i, f"?{i}") for i in (req.get("targets") or [])]
    seen = collections.defaultdict(set)
    per_tool = collections.defaultdict(set)
    for step in t.get("steps") or []:
        if not step.get("ok"):
            continue
        s = collect(step)
        for k, v in s.items():
            seen[k] |= v
        # per-tool detail for retrieval steps
        tool = step.get("tool")
        data = step.get("data") or {}
        if tool in RETRIEVAL:
            for c in data.get("candidates") or []:
                if isinstance(c, dict) and c.get("item_id"):
                    per_tool[tool].add(c["item_id"])
        elif tool == "RankTool":
            for c in data.get("candidate_item_ids") or []:
                per_tool["RankTool_in"].add(c)
            for r_ in data.get("ranked") or []:
                if isinstance(r_, dict) and r_.get("item_id"):
                    per_tool["RankTool_out"].add(r_["item_id"])
        elif tool == "LookupTool":
            for it in data.get("items") or []:
                if isinstance(it, dict) and it.get("item_id"):
                    per_tool["LookupTool"].add(it["item_id"])

    miss = (sc.get("task_success") == 0) or (sc.get("recall@10") == 0)
    row = {
        "request_id": rid, "kind": req.get("kind"), "segment": req.get("segment"),
        "miss": miss, "task_success": sc.get("task_success"),
        "recall@10": sc.get("recall@10"),
        "n_targets": len(targets),
        "targets": {},
        "plan_tools": [s.get("tool") for s in t.get("steps") or []],
    }
    for tid in targets:
        row["targets"][tid] = {
            "stage": stage_of(tid, seen),
            "in_tools": sorted(k for k, v in per_tool.items() if tid in v),
        }
    req_rows.append(row)

# ---- aggregate ----
def agg(rows):
    c = collections.Counter()
    tgt_total = 0
    for r in rows:
        for tid, info in r["targets"].items():
            tgt_total += 1
            c[info["stage"]] += 1
    return c, tgt_total

all_rows = req_rows
miss_rows = [r for r in req_rows if r["miss"]]
hit_rows = [r for r in req_rows if not r["miss"]]

print(f"requests with trajectories+scored: {len(req_rows)}  missed(task_success=0 or recall@10=0): {len(miss_rows)}")
for name, rows in [("ALL", all_rows), ("MISSED", miss_rows), ("HIT", hit_rows)]:
    c, tot = agg(rows)
    print(f"\n== {name}: {len(rows)} requests, {tot} targets ==")
    for s in STAGES:
        print(f"  {s:10s}: {c[s]:4d}  ({100*c[s]/tot:.1f}%)" if tot else "")

# per kind, missed only
print("\n== MISSED by kind (target-stage counts) ==")
by_kind = collections.defaultdict(list)
for r in miss_rows:
    by_kind[r["kind"]].append(r)
for kind, rows in sorted(by_kind.items()):
    c, tot = agg(rows)
    print(f"  {kind:14s} reqs={len(rows):3d} targets={tot:3d} | " +
          " ".join(f"{s}={c[s]}" for s in STAGES))

# request-level: of missed requests, fraction where >=1 target reached retrieval/rank/fetch
print("\n== MISSED request-level: best stage reached by ANY target ==")
rank = {s: i for i, s in enumerate(STAGES)}
req_best = collections.Counter()
for r in miss_rows:
    best = max((rank[info["stage"]] for info in r["targets"].values()), default=4)
    req_best[STAGES[best]] += 1
for s in STAGES:
    print(f"  best={s:10s}: {req_best[s]}")

# how many targets per request, and did ANY target get fetched (i.e., shown to user)
print("\n== Missed requests: n_targets distribution ==")
print(collections.Counter(r["n_targets"] for r in miss_rows))

# dump full table for inspection
out = f"investigations/target_presence_exp5.json"
json.dump(req_rows, open(out, "w", encoding="utf8"), ensure_ascii=False, indent=1)
print(f"\nwrote {out}")
