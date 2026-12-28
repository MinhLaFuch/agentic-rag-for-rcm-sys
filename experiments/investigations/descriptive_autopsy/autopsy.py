"""Descriptive-kind failure-stage autopsy for the v3 baseline eval.

Read-only probe. For every `descriptive` request in
experiments/agent_eval/v3_baseline/exp_1/run_1 we determine the furthest stage
the held-out target item(s) reached, and for task_success=False requests we
assign a failure stage:

  SPEC        - request spec/distillation wrong (invented/invalid category that
                tools reject; or applied filters exclude the target)
  PLAN        - plan called clarify (ask_user) or used invalid args
                (empty/unknown user_id, invented ids) unrelated to spec
  RETRIEVE    - tools ran but target absent from every tool output
                (eligible-but-cut by FilterTool top-N, or tool timeout/error)
  FILTER_RANK - target in retrieval candidates but dropped before `recommended`
  ANSWER      - target in final candidates but answer/composition failed
  POOL        - target not present in the visible catalog at all
                (unanswerable by construction; upstream of everything)
  OK          - task_success True (target stage still recorded for context)

Target stage evidence, in priority order:
  1. scored.jsonl `target_stage_detail` per-path best_stage (pool / retrieve /
     rank_input / rank_unexored / rank_topk / final / survived).
  2. Direct scan of trajectory step `data` payloads (candidates / ranked /
     candidate_item_ids / items) for the namespaced target item_id.
  3. Corpus replay: for each ok FilterTool step, recompile the recorded
     `applied_filters` (or args.filters) through package's compile_filters and
     test whether each target satisfies the WHERE clause -> distinguishes
     "excluded by spec filters" (SPEC) from "eligible but cut by top-N"
     (RETRIEVE). The temp `items`/`item_categories` schema replicates
     apply_metadata_policy('historical_static_catalog', as_of=...) including
     the availability-dates visibility extension and masked mutable fields.

No LLM calls. Run from src/:  PYTHONPATH=. python investigations/descriptive_autopsy/autopsy.py
"""

from __future__ import annotations

import collections
import json
import re
import sqlite3
from pathlib import Path

import pandas as pd

from package.tools.sql.compile_filters import compile_filters

SRC = Path(__file__).resolve().parents[2]
RUN = SRC / "experiments/agent_eval/v3_baseline/exp_1/run_1"
CORPUS_DB = SRC / "resource/corpus/multi_domain/corpus_multi_domain.sqlite"
AVAIL_PARQUET = SRC / "resource/corpus/multi_domain/item_availability.parquet"
ITEM2ID = SRC / "resource/mapped/multi_domain/item2id.json"
OUT_DIR = Path(__file__).resolve().parent

AS_OF = 1617737606549  # profile_as_of_timestamp from run config.yaml
AVAIL_MIN_TS = 788918400000  # 1995-01-01, same as apply_metadata_policy
MASKED = ("price", "average_rating", "rating_number")

STAGE_ORDER = {
    "pool": 0,
    "retrieve": 1,
    "rank_input": 2,
    "rank_unscored": 3,
    "rank_excluded_seen": 3,
    "rank_topk": 4,
    "final": 5,
    "survived": 6,
}
FAIL_STAGE_ORDER = ["SPEC", "PLAN", "RETRIEVE", "FILTER_RANK", "ANSWER", "POOL"]


def load_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in open(path, encoding="utf8")]


def setup_corpus_views(conn: sqlite3.Connection) -> None:
    """Replicate apply_metadata_policy(historical_static_catalog) temp schema."""
    conn.execute("PRAGMA query_only = OFF")
    # availability extras (same predicate as apply_metadata_policy)
    conn.execute(
        "CREATE TEMP TABLE item_availability (item_id TEXT PRIMARY KEY, avail_ts INTEGER)"
    )
    avail = pd.read_parquet(AVAIL_PARQUET, columns=["item_id", "avail_ts"])
    conn.executemany(
        "INSERT INTO item_availability VALUES (?, ?)",
        ((r.item_id, int(r.avail_ts)) for r in avail.itertuples(index=False)),
    )
    conn.execute("CREATE TEMP TABLE avail_extra (item_id TEXT PRIMARY KEY)")
    conn.execute(
        "INSERT INTO avail_extra(item_id) "
        "SELECT a.item_id FROM temp.item_availability AS a "
        "JOIN main.items AS i ON i.item_id = a.item_id "
        f"WHERE a.avail_ts >= {AVAIL_MIN_TS} "
        f"AND a.avail_ts <= {AS_OF} "
        "AND (i.first_seen_ts IS NULL OR i.first_seen_ts > "
        f"{AS_OF}) "
        "AND (i.first_seen_ts IS NULL OR a.avail_ts <= i.first_seen_ts)"
    )
    columns = [row[1] for row in conn.execute("PRAGMA main.table_info(items)")]
    projection = ", ".join(
        f'NULL AS "{c}"' if c in MASKED else f'"{c}"' for c in columns
    )
    conn.execute(
        "CREATE TEMP VIEW items AS "
        f"SELECT rowid AS rowid, {projection} FROM main.items "
        f"WHERE (first_seen_ts IS NOT NULL AND first_seen_ts <= {AS_OF}) "
        "OR item_id IN (SELECT item_id FROM temp.avail_extra)"
    )
    conn.execute(
        "CREATE TEMP TABLE item_categories AS "
        "SELECT c.rowid AS rowid, c.item_id, c.category FROM main.item_categories AS c "
        "JOIN temp.items AS i ON i.item_id = c.item_id"
    )
    conn.execute(
        "CREATE INDEX idx_tc_item ON item_categories(item_id)"
    )
    conn.execute("PRAGMA query_only = ON")


def compile_where(filters: dict, domains_known: set[str]):
    """Return (where_sql, params) or None when uncompilable."""
    try:
        where, params, _norm = compile_filters(dict(filters), domains_known, corpus=None)
        return where, params
    except Exception:
        return None


def step_item_ids(step: dict) -> dict[str, set[str]]:
    """item_ids per evidence bucket for one trajectory step."""
    data = step.get("data") or {}
    out: dict[str, set[str]] = collections.defaultdict(set)
    tool = step.get("tool")
    if not isinstance(data, dict):
        return out
    if tool in ("SearchTool", "FilterTool", "SimilarTool", "SoftFilterTool"):
        for c in data.get("candidates") or []:
            iid = c.get("item_id") if isinstance(c, dict) else (c if isinstance(c, str) else None)
            if iid:
                out["retrieval"].add(iid)
    elif tool == "RankTool":
        for c in data.get("candidate_item_ids") or []:
            if isinstance(c, str):
                out["rank_in"].add(c)
        for r in data.get("ranked") or []:
            if isinstance(r, dict) and r.get("item_id"):
                out["ranked"].add(r["item_id"])
    elif tool == "LookupTool":
        for it in data.get("items") or []:
            if isinstance(it, dict) and it.get("item_id"):
                out["fetched"].add(it["item_id"])
    return out


def furthest_stage(seen: dict[str, set[str]], item_id: str) -> str:
    if item_id in seen["fetched"]:
        return "fetched"
    if item_id in seen["ranked"]:
        return "ranked"
    if item_id in seen["rank_in"]:
        return "rank_in"
    if item_id in seen["retrieval"]:
        return "retrieval"
    return "never"


CATEGORY_ERR = re.compile(r"category '([^']+)' not found")


def classify_request(rec: dict, traj: dict, spec: dict | None,
                     target_matches: dict[str, dict],
                     target_in_catalog: dict[str, bool | None]) -> tuple[str, str]:
    """Return (stage, cause) for one request."""
    if rec["task_success"]:
        return "OK", "success"

    steps = traj.get("steps") or []
    answer_status = traj.get("answer_status")
    asked = bool(traj.get("ask_user")) or answer_status == "ask_user" or rec.get("answer_status_ask_user")

    spec_text = json.dumps(spec, ensure_ascii=False) if spec else ""
    spec_unverified = bool((spec or {}).get("category_unverified"))

    if asked:
        cause = "spec_unverified_category" if spec_unverified else "clarify_or_ambiguous"
        return "PLAN", cause

    # root failing step: first non-bad_reference failure (bad_reference is a cascade)
    root = None
    for s in steps:
        if not s.get("ok") and s.get("error_kind") != "bad_reference":
            root = s
            break
    if root is None and steps:
        root = next((s for s in steps if not s.get("ok")), None)

    err = (root or {}).get("error") or ""
    tool = (root or {}).get("tool")

    if "not found in the catalog" in err:
        m = CATEGORY_ERR.search(err)
        bad = m.group(1) if m else ""
        # category invented by distillation/spec vs planner's own guess
        if bad and bad in spec_text:
            return "SPEC", f"invalid_category:{bad}"
        return "SPEC", f"invalid_category:{bad or '?'} (not literally in spec)"

    if "time budget" in err:
        return "RETRIEVE", "timeout_overbroad_query"

    if "user_id" in err or "invented" in err.lower():
        return "PLAN", f"{tool or '?'}:{(root or {}).get('error_kind')}"

    if root is None:
        # all steps ok (or none ran) yet task_success False -> empty recommendations
        if steps and all(s.get("ok") for s in steps):
            return "ANSWER", "no_recommendations"
        return "PLAN", "no_steps_no_answer"

    # generic tool_error on a retrieval tool
    if tool in ("SearchTool", "FilterTool", "SimilarTool"):
        return "RETRIEVE", f"{tool}:{(root or {}).get('error_kind')}"
    return "PLAN", f"{tool or '?'}:{(root or {}).get('error_kind')}"


def main() -> None:
    requests = {r["request_id"]: r for r in load_jsonl(RUN / "requests.jsonl")}
    scored = {r["request_id"]: r for r in load_jsonl(RUN / "scored.jsonl")}
    trajs = {t["request_id"]: t for t in load_jsonl(RUN / "trajectories.jsonl")}

    id2idx = json.load(open(ITEM2ID, encoding="utf8"))
    idx2id = {v: k for k, v in id2idx.items()}

    conn = sqlite3.connect(f"file:{CORPUS_DB}?mode=ro", uri=True)
    setup_corpus_views(conn)
    domains_known = {
        r[0] for r in conn.execute("SELECT DISTINCT domain FROM items")
    }

    rows = []
    for rid, req in requests.items():
        if req.get("kind") != "descriptive":
            continue
        traj = trajs.get(rid) or {}
        rec = scored.get(rid) or {}
        spec = (traj.get("distilled_spec") or {}).get("spec")
        targets_idx = req.get("targets") or []
        targets = [idx2id.get(i, f"?{i}") for i in targets_idx]

        # --- evidence scan over step payloads ---
        seen = collections.defaultdict(set)
        per_target_stage = {}
        for tid in targets:
            tseen = collections.defaultdict(set)
            for step in traj.get("steps") or []:
                if not step.get("ok"):
                    continue
                for k, v in step_item_ids(step).items():
                    tseen[k] |= v
            for k, v in tseen.items():
                seen[k] |= v
            per_target_stage[tid] = furthest_stage(tseen, tid) if tid in idx2id.values() else "unmapped"

        # --- corpus replay of FilterTool WHERE clauses ---
        target_matches = {}   # tid -> {"matches": bool|None, "total": int|None, "limit": int|None, "truncated": bool|None}
        filter_steps = [
            s for s in (traj.get("steps") or [])
            if s.get("tool") == "FilterTool" and s.get("ok")
        ]
        for s in filter_steps:
            data = s.get("data") or {}
            filters = data.get("applied_filters") or (s.get("args") or {}).get("filters") or {}
            # applied_filters drops empties; keep raw filters when applied missing
            if not filters:
                filters = (s.get("args") or {}).get("filters") or {}
            compiled = compile_where(filters, domains_known)
            total = data.get("total_matches")
            limit = (s.get("args") or {}).get("limit")
            truncated = data.get("truncated")
            for tid in targets:
                entry = target_matches.setdefault(tid, {"steps": []})
                if compiled is None:
                    entry["steps"].append({"matches": None, "reason": "uncompilable"})
                    continue
                where, params = compiled
                try:
                    n = conn.execute(
                        f"SELECT COUNT(*) FROM items WHERE {where}", params
                    ).fetchone()[0]
                except sqlite3.Error:
                    n = None
                m = None
                if tid and not tid.startswith("?"):
                    try:
                        m = conn.execute(
                            f"SELECT 1 FROM items WHERE {where} AND items.item_id = ? LIMIT 1",
                            (*params, tid),
                        ).fetchone() is not None
                    except sqlite3.Error:
                        m = None
                entry["steps"].append({
                    "matches": m, "total_matches": n if n is not None else total,
                    "limit": limit, "truncated": truncated,
                    "filters": filters,
                })

        # request-level target catalog visibility (scored pool verdicts)
        pool_detail = rec.get("target_pool_detail") or {}
        target_in_catalog = {
            tid_idx: any(
                v is True for v in (pool_detail.get(str(tid_idx)) or {}).values()
            ) if str(tid_idx) in pool_detail else None
            for tid_idx in targets_idx
        }

        # best stage from scored diagnostics (per-target best_stage, request max)
        tsd = rec.get("target_stage_detail") or {}
        best_scored = None
        for tkey, tinfo in tsd.items():
            bs = (tinfo or {}).get("best_stage")
            if bs and (best_scored is None or STAGE_ORDER.get(bs, -1) > STAGE_ORDER.get(best_scored, -1)):
                best_scored = bs

        stage, cause = classify_request(rec, traj, spec, target_matches, target_in_catalog)

        # refine: requests that reached an ok FilterTool but target absent ->
        # check filter satisfaction to split SPEC vs RETRIEVE
        ok_filter = filter_steps[-1] if filter_steps else None
        any_match = None
        if ok_filter is not None:
            vals = [
                st.get("matches")
                for tm in target_matches.values() for st in tm.get("steps", [])
                if st.get("matches") is not None
            ]
            any_match = any(vals) if vals else None

        rows.append({
            "request_id": rid,
            "text": req.get("text"),
            "segment": req.get("segment"),
            "targets_idx": targets_idx,
            "targets": targets,
            "task_success": bool(rec.get("task_success")),
            "task_success_relevant": rec.get("task_success_relevant"),
            "answer_status": traj.get("answer_status"),
            "answer_status_ask_user": rec.get("answer_status_ask_user"),
            "asked_clarification": rec.get("asked_clarification"),
            "n_steps": len(traj.get("steps") or []),
            "tools": [s.get("tool") for s in (traj.get("steps") or [])],
            "n_tool_errors": sum(1 for s in (traj.get("steps") or []) if not s.get("ok")),
            "n_recommended": len(traj.get("recommended") or []),
            "candidate_generation_count": rec.get("candidate_generation_count"),
            "retrieved_count": rec.get("retrieved_count"),
            "ranked_count": rec.get("ranked_count"),
            "stage_lost_scored": rec.get("stage_lost"),
            "best_stage_scored": best_scored,
            "target_reachable_scored": rec.get("target_reachable"),
            "target_in_any_path_pool": rec.get("target_in_any_path_pool"),
            "retrieved_by_sql": rec.get("retrieved_by_sql"),
            "per_target_stage": per_target_stage,
            "per_target_catalog": {
                str(k): v for k, v in target_in_catalog.items()
            },
            "target_matches_filters": {
                tid: [
                    {k: v for k, v in st.items() if k != "filters"}
                    for st in tm.get("steps", [])
                ]
                for tid, tm in target_matches.items()
            },
            "target_matches_filters_raw": {
                tid: tm.get("steps", []) for tid, tm in target_matches.items()
            },
            "any_target_matches_filters": any_match,
            "stage": stage,
            "cause": cause,
            "spec_category_leaf": (spec or {}).get("category_leaf"),
            "spec_category_unverified": (spec or {}).get("category_unverified"),
            "hit_rate@10": rec.get("hit_rate@10"),
            "recall@10": rec.get("recall@10"),
        })

    conn.close()

    # ---------- aggregates ----------
    desc = rows
    fails = [r for r in desc if not r["task_success"]]
    succ = [r for r in desc if r["task_success"]]

    def count_stage(rs):
        return dict(collections.Counter(r["stage"] for r in rs))

    # refine RETRIEVE split using filter-match evidence
    retrieve_split = collections.Counter()
    for r in fails:
        if r["stage"] == "RETRIEVE":
            m = r["any_target_matches_filters"]
            if m is True:
                retrieve_split["eligible_but_not_in_output"] += 1
            elif m is False:
                retrieve_split["excluded_by_filters"] += 1
            else:
                retrieve_split["unmeasurable"] += 1

    stats = {
        "run": str(RUN.relative_to(SRC)),
        "n_descriptive": len(desc),
        "n_task_success": len(succ),
        "n_failed": len(fails),
        "task_success_rate": len(succ) / len(desc),
        "stage_distribution_all": count_stage(desc),
        "stage_distribution_failed": count_stage(fails),
        "stage_distribution_success": count_stage(succ),
        "failure_causes": dict(collections.Counter(r["cause"] for r in fails)),
        "retrieve_split_failed": dict(retrieve_split),
        "target_hit_rate_at_10": {
            "any_target_in_top10": sum(1 for r in desc if (r["hit_rate@10"] or 0) > 0),
        },
        "task_success_relevant_true": sum(
            1 for r in desc if r["task_success_relevant"] is True
        ),
        "best_stage_scored_failed": dict(
            collections.Counter(str(r["best_stage_scored"]) for r in fails)
        ),
        "best_stage_scored_success": dict(
            collections.Counter(str(r["best_stage_scored"]) for r in succ)
        ),
        "per_request": [
            {k: v for k, v in r.items() if k != "target_matches_filters_raw"}
            for r in desc
        ],
    }

    out = OUT_DIR / "stats.json"
    out.write_text(json.dumps(stats, ensure_ascii=False, indent=1), encoding="utf8")
    print(json.dumps({k: v for k, v in stats.items() if k != "per_request"},
                     ensure_ascii=False, indent=1))
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
