"""
Agent evaluation: does the agent layer add anything over the plain recommender, and where?

One run builds a fixed set of simulated requests from held-out data, sends the SAME requests to every agent
listed in configs/agent/agent_eval.yaml and scores them (ranking metrics + agent metrics).  Request kinds:
  similar / personalized   built from the user's fit history only (honest)
  constrained / cold_text / exclusion   constraints (or the excluded item+category) taken from held-out items = ORACLE scenario, an upper bound
  ambiguous                missing information; the right move is to ask back instead of inventing ids
Agents: baseline (ItemKNN, no LLM) | type1 (fixed plan, no LLM) | planner (LLM, E6) | planner_memory (+MemoryTool, E7).
By default, target-informed oracle request kinds are excluded (agent_eval.request_scope); set it to ``oracle``
to run only those cases.  ALL tunables live in YAML — there are no override flags:
configs/agent/agent_eval.yaml (agents, per_segment, request_scope, trajectory_file, ...),
configs/agent/agent.yaml (reflect_rounds), configs/agent/inference.yaml (mode), configs/eval/baselines.yaml (seed).

Inference (final answer, package/inference): after type1 / planner / planner_memory the agent's outcome is turned into a text answer.
It only PRESENTS what the agent chose, so `recommended`, task_success, recall... are unchanged; the answer is judged by its own columns
(answer_grounded, answer_fallback, answer_status_*, inference_* tokens/latency, kept apart from the planner's `usage`).
inference.mode=llm writes the answer with the LLM (checked against the tool data, template fallback; <= 1 + llm_retries extra calls
per answered request), inference.mode=template is deterministic and calls no LLM. The baseline has no answer.

Reads splits/mappings from resource/ (data_paths.yaml) and meta_<Domain>.jsonl.gz from resource/raw/.
Trajectories are appended to a file as they finish, so an interrupted run continues with --resume.
Nothing here touches the test split unless you pass --eval-on test.

    PYTHONPATH=. python scripts/evaluation/run_agent_eval.py --eval-on validation
    PYTHONPATH=. python scripts/evaluation/run_agent_eval.py --resume
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import time
from collections.abc import Mapping
from dataclasses import asdict
from itertools import islice
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from package.agents import PlanExecutor, Type1Agent, build_tools, Session, validate_tool_names
from package.agents import extract_recommendations, get_agent_limits, get_session_limits
from package.agents.distill import make_spec_extractor
from package.agents.rerank import ItemTextLoader, LLMReranker, apply_llm_rerank, get_rerank_config
from package.evaluation import (
    AGENTS,
    INFERENCE_AGENTS,
    ORACLE_KINDS,
    PLANNER_AGENTS,
    AgentRequest,
    build_requests,
    filter_requests_by_scope,
)
from package.evaluation import EVAL_SCHEMA_VERSION
from package.evaluation.trajectory import score_trajectory, summarize
from package.evaluation.diagnostics import error_taxonomy, pool_stage_diagnostics, reflection_diagnostics
from package.evaluation.reporting import (
    build_report_results,
    generate_all_charts,
    generate_csv_export,
    generate_failure_report,
    generate_markdown_report,
)
from package.evaluation.provenance import build_run_provenance
from package.config import get_data_paths, get_domains, load_config
from package.config.load_config import ConfigError
from package.data import ITEM_ID_SEPARATOR, build_first_seen_timestamps
from package.data.leakage import check_profile_snapshot
from package.data.manifest import verify_tag_manifest
from package.data.mapping import load_mappings
from package.data.pipeline import build_meta_files
from package.data.split import load_splits
from package.api import build_llm_provider
from package.api import LLMProviderError
from package.inference import compose_answer, get_inference_limits, outcome_from_plan_results, outcome_from_type1
from package.tools import BaselineScorer, HybridScorer, LearnedScorer, ToolCallLogger
from package.tools.retrieval.candidate_trace import attach_candidate_trace, trace_candidates
from package.recommenders.offline.hybrid_item_knn_recommender import HybridItemKNNRecommender
from package.recommenders.offline.item_knn_matrix_recommender import ItemKNNMatrixRecommender
from package.corpus.build_corpus import build_corpus
from package.corpus.load_corpus import load_corpus
from package.evaluation.recommender.experiment import next_experiment_dir, save_experiment
from package.evaluation.recommender.config import segment_users_by_history, select_fit_target
from package.evaluation.recommender.utils import sha256_file
from package.embeddings.build_runtime_retrieval import build_runtime_retrieval
from package.recommenders.runtime.item_knn_recommender import ItemKNNRecommender
from package.recommenders.shared import item_knn_data_hash, mapping_hash
from package.recommenders.shared.load_item_knn import load_item_knn
from package.recommenders.shared.save_item_knn import save_item_knn
from package.utils import ensure_utf8_stdout
from package.corpus.apply_metadata_policy import apply_metadata_policy
from package.evaluation.recommender.core.evaluation_protocol import evaluation_protocol
from package.evaluation.recommender.analysis.cohort_policy_for_paths import cohort_policy_for_paths
from package.evaluation.recommender.analysis.build_core_model import build_core_model
from package.evaluation.protocols import ProtocolContext
from package.evaluation.pool_eval import run_pool_eval, summarize_pool_rows
from package.evaluation.protocols.context import POOL_MODES

SUMMARY_COLUMNS = (  # printed per (agent, kind); the full set is in metrics.json
    "task_success", "precision@{k}", "recall@{k}", "ndcg@{k}", "map@{k}", "constraint_satisfaction", "tool_selection_ok",
    "asked_clarification", "invented_ids", "n_steps", "first_attempt_ok", "reflections", "llm_latency_seconds", "completion_tokens",
    "answer_status_ok", "answer_grounded", "answer_fallback",
)

# Request kinds where purchase history is the personalization signal itself;
# exp_3 showed injecting it into descriptive requests costs ~0.13 task_success
# (irrelevant purchases distract retrieval planning), so other kinds stay clean.
_HISTORY_CONTEXT_KINDS = frozenset({"personalized", "similar"})


def _soft_protocol_metrics(
    request: AgentRequest,
    trajectory: dict[str, Any],
    ctx: ProtocolContext,
    modes: list[str],
    *,
    item2id: dict[str, int],
    k: int,
) -> dict[str, Any]:
    """Soft (category-constrained) recall/hit-rate per enabled pool mode.

    The existing recall@k / hit_rate@k columns remain the hard full-catalog
    metrics; these columns re-score the same top-k against only the targets
    that fall inside the request's protocol pool, isolating ranking quality
    from category discovery. None when the request has no usable pool.
    """
    out: dict[str, Any] = {}
    targets = [int(t) for t in (request.targets or [])]
    rec_ids = list(dict.fromkeys(trajectory.get("recommended") or []))[:k]
    topk_idx = {item2id[i] for i in rec_ids if i in item2id}
    implied_cats = _implied_categories(request, trajectory, ctx, item2id) if (
        "category_query_implied" in modes
    ) else None
    for mode in modes:
        prefix = f"{mode}_"
        if request.user_idx is None or not targets:
            out[f"{prefix}targets_in_pool"] = None
            out[f"{prefix}targets_total"] = len(targets) if targets else None
            out[f"{prefix}recall@{k}"] = None
            out[f"{prefix}hit_rate@{k}"] = None
            continue
        try:
            sel = ctx.select_pool(
                int(request.user_idx), targets, mode, implied_cats=implied_cats
            )
            _, pool_rank_of = ctx.sorted_pool(sel.key, sel.members)
        except Exception:
            out[f"{prefix}targets_in_pool"] = None
            out[f"{prefix}targets_total"] = len(targets)
            out[f"{prefix}recall@{k}"] = None
            out[f"{prefix}hit_rate@{k}"] = None
            continue
        in_pool = {t for t in targets if t in pool_rank_of}
        out[f"{prefix}targets_in_pool"] = len(in_pool)
        out[f"{prefix}targets_total"] = len(targets)
        if not in_pool:
            out[f"{prefix}recall@{k}"] = None
            out[f"{prefix}hit_rate@{k}"] = None
            continue
        hits = len(topk_idx & in_pool)
        out[f"{prefix}recall@{k}"] = hits / len(in_pool)
        out[f"{prefix}hit_rate@{k}"] = float(hits > 0)
    return out


def _implied_categories(
    request: AgentRequest,
    trajectory: dict[str, Any],
    ctx: ProtocolContext,
    item2id: dict[str, int],
) -> list[str]:
    """Categories the request/trajectory implies — non-oracle pool inputs.

    Sources: the request's own ``category`` field (verbatim in the request
    text), the similar-kind ``seed_item_id``'s deepest category, and the
    ``categories_any``/``categories_all`` arguments the agent actually used
    in FilterTool/SearchTool steps. ``exclude_categories_*`` never counts —
    an exclusion is not an implied pool member.
    """
    out: list[str] = []
    if request.category:
        out.append(str(request.category))
    if request.seed_item_id:
        sidx = item2id.get(str(request.seed_item_id))
        if sidx is not None:
            leaf = ctx.cat_of_idx(int(sidx))
            if leaf:
                out.append(leaf)
    for step in trajectory.get("steps") or []:
        args = step.get("args") or {}
        holders = [args]
        filters = args.get("filters")
        if isinstance(filters, dict):
            holders.append(filters)
        for holder in holders:
            for key in ("categories_any", "categories_all"):
                value = holder.get(key)
                if isinstance(value, str):
                    out.append(value)
                elif isinstance(value, (list, tuple)):
                    out.extend(str(x) for x in value)
    return out


def empty_trajectory(request: AgentRequest, agent: str, tools_available: list[str]) -> dict[str, Any]:
    return {
        "request_id": request.request_id, "agent": agent, "text": request.text, "tools_available": tools_available,
        "plan": [], "ask_user": None, "steps": [], "recommended": [], "usage": {}, "error": None,
        "provider_error": False, "truncated": False, "wall_seconds": 0.0,
        "reflections": 0, "first_attempt_ok": None, "reflect_rounds": None,
        # Session state (if enabled)
        "session_enabled": False, "session_state": None,
        # Inference (None / {} = this agent has no answer, e.g. the baseline); answer_fallback = why the template replaced the LLM text
        "answer": None, "answer_status": None, "answer_grounded": None, "answer_composer": None, "answer_fallback": None,
        "answer_reason": None, "inference_usage": {}, "inference_mode": None,
    }


def attach_answer(traj: dict[str, Any], answer: Any, inference_mode: str) -> None:
    """Copy an Inference Answer into the trajectory; the planner's `usage` and `recommended` are never touched."""
    traj.update(
        answer=answer.text, answer_status=answer.status, answer_grounded=answer.grounded, answer_composer=answer.composer,
        answer_fallback=answer.fallback_reason, answer_reason=answer.reason, inference_usage=dict(answer.usage),
        inference_mode=inference_mode,
    )


def is_resumable(
    rec: dict[str, Any], text_of: dict[str, str], agents: list[str], reflect_rounds: int, inference_mode: str | None = None,
    protocol_hash: str | None = None, session_enabled: bool = False,
) -> bool:
    """
    A saved trajectory is reused only for the same request text, a requested agent and (planners) the same reflect_rounds.
    Agents that get an answer (type1, planners) also need the same inference_mode, so LLM and template answers never mix in one
    experiment; a record without the field was written before Inference existed: it is reused and its answer columns stay empty.
    Session state must also match if enabled.
    """
    if protocol_hash is not None and rec.get("evaluation_protocol_hash") != protocol_hash:
        return False
    if text_of.get(rec["request_id"]) != rec["text"] or rec["agent"] not in agents:
        return False
    if inference_mode is not None and rec["agent"] in INFERENCE_AGENTS and rec.get("inference_mode", inference_mode) != inference_mode:
        return False
    if rec["agent"] in PLANNER_AGENTS and rec.get("reflect_rounds", 0) != reflect_rounds:
        return False
    # Session state must match
    if rec.get("session_enabled", False) != session_enabled:
        return False
    return True


def _error_chars() -> int:
    """Step/plan errors are cut to this many characters in the trajectory file (agent_eval.trajectory_error_chars)."""
    chars = int(load_config("agent/agent_eval")["agent_eval"]["trajectory_error_chars"])
    if chars <= 0:
        raise ConfigError("configs/agent/agent_eval.yaml: trajectory_error_chars must be > 0")
    return chars


def _itemcf_reachable(similarity: Any, item2id: Mapping[str, int], *,
                      visible_item_ids: set[str] | None = None) -> set[int]:
    """Item indices ItemCF can return from at least one valid seed.

    Mirrors SimilarTool: candidates are the nonzero columns of the kept
    (top-k per row, asymmetric) similarity rows, counted only over rows that
    are valid seeds. Under the temporal metadata policy seeds must be
    corpus-visible (visible_item_ids); without it any mapped index in bounds
    is a valid seed (visible_item_ids=None).
    """
    n = similarity.shape[0]
    if visible_item_ids is None:
        seed_idx = sorted({idx for idx in item2id.values() if 0 <= idx < n})
    else:
        seed_idx = sorted({item2id[i] for i in visible_item_ids if i in item2id and 0 <= item2id[i] < n})
    if not seed_idx:
        return set()
    return {int(col) for col, cnt in enumerate(similarity[seed_idx].getnnz(axis=0)) if cnt > 0}


def _itemcf_reachable_for_seeds(
    similarity: Any,
    seed_item_ids: set[str],
    item2id: Mapping[str, int],
    id2item: Mapping[int, str],
    *,
    visible_item_ids: set[str] | None = None,
) -> set[int]:
    """Item indices reachable as ItemCF candidates from the given seed items only.

    Same candidate semantics as _itemcf_reachable (nonzero similarity columns over
    valid seed rows), but restricted to the seeds a trajectory actually used.
    Under the temporal policy both seeds and candidates must be corpus-visible,
    mirroring SimilarTool.execute.
    """
    n = similarity.shape[0]
    seed_idx = sorted({
        item2id[s] for s in seed_item_ids
        if s in item2id and 0 <= item2id[s] < n
        and (visible_item_ids is None or s in visible_item_ids)
    })
    if not seed_idx:
        return set()
    cols = {int(c) for c, cnt in enumerate(similarity[seed_idx].getnnz(axis=0)) if cnt > 0}
    if visible_item_ids is not None:
        cols = {c for c in cols if id2item.get(c) in visible_item_ids}
    return cols


def _trajectory_itemcf_seeds(trajectory: dict[str, Any]) -> tuple[set[str], bool] | None:
    """(seed item ids, all_recovered) from a trajectory's ok SimilarTool steps.

    Returns None when no SimilarTool step ran (path unexercised). all_recovered
    is False when a step's `items` arg was truncated by args simplification,
    making the true seed set unknowable.
    """
    seeds: set[str] = set()
    saw = False
    complete = True
    for step in trajectory.get("steps") or []:
        if step.get("tool") == "SimilarTool" and step.get("ok"):
            saw = True
            items = (step.get("args") or {}).get("items")
            if isinstance(items, list):
                seeds.update(i for i in items if isinstance(i, str))
            else:
                complete = False
    if not saw:
        return None
    return seeds, complete


def _build_user_history_context(
    fit_df: pd.DataFrame,
    user_indices: set[int],
    id2item: dict[int, str],
    corpus: Any,
    max_items: int,
) -> tuple[dict[int, str], dict[int, frozenset[str]]]:
    """Per-user causal purchase-history lines (most recent first) for planner context.

    Returns (prompt_text_by_user_idx, catalog_item_ids_by_user_idx); the id set
    whitelists history items for the planner's invented-id guard so SimilarTool
    can seed from purchases the user actually made. fit_df is the causal fit
    split (pre-as_of by construction); item titles come from the corpus `items`
    table, items missing from the corpus are skipped.
    """
    if not user_indices:
        return {}, {}
    sub = fit_df[fit_df["user_idx"].isin(user_indices)]
    if sub.empty:
        return {}, {}
    sub = sub.sort_values("timestamp", kind="stable")
    recent = sub.groupby("user_idx", sort=False).tail(max_items)
    recent = recent.sort_values(["user_idx", "timestamp"], ascending=[True, False], kind="stable")

    per_user: dict[int, list[str]] = {}
    item_ids: set[str] = set()
    for row in recent.itertuples(index=False):
        item_id = id2item.get(int(row.item_idx))
        if item_id is None:
            continue
        per_user.setdefault(int(row.user_idx), []).append(item_id)
        item_ids.add(item_id)
    if not item_ids:
        return {}, {}

    meta: dict[str, tuple[str, str | None]] = {}
    ids = sorted(item_ids)
    for i in range(0, len(ids), 500):
        chunk = ids[i:i + 500]
        placeholders = ",".join("?" for _ in chunk)
        rows, _ = corpus.select(
            f"SELECT item_id, title, main_category FROM items WHERE item_id IN ({placeholders})",
            tuple(chunk),
        )
        for r in rows:
            meta[r["item_id"]] = (r.get("title") or "", r.get("main_category"))

    contexts: dict[int, str] = {}
    context_ids: dict[int, frozenset[str]] = {}
    for uidx, iids in per_user.items():
        lines = []
        seen: list[str] = []
        for iid in dict.fromkeys(iids):
            title, main_cat = meta.get(iid, ("", None))
            label = (title or iid).replace("\n", " ").strip()
            if main_cat:
                label = f"{label} ({main_cat})"
            lines.append(f"- {label} [{iid}]")
            seen.append(iid)
        if lines:
            contexts[uidx] = "\n".join(lines)
            context_ids[uidx] = frozenset(seen)
    return contexts, context_ids


def run_planner(
    executor: PlanExecutor, request: AgentRequest, agent: str, k: int, *, answerer: Any = None, inference_mode: str | None = None,
    session_enabled: bool = False, user_context: str | None = None,
    context_ids: set[str] | None = None,
    reranker: LLMReranker | None = None, item_loader: ItemTextLoader | None = None,
    rerank_kinds: tuple[str, ...] = (),
) -> dict[str, Any]:
    """
    One planner trajectory. `answerer(AgentOutcome) -> Answer` (compose_answer bound to the LLM and mode) adds the final answer;
    it runs after the agent's own timing (wall_seconds keeps its old meaning) and never touches recommended / usage.
    If session_enabled=True, a fresh Session is created for this request (multi-turn conversations share a session
    across turns by reusing the same executor; single-turn requests with session_enabled get isolated sessions).
    """
    traj = empty_trajectory(request, agent, sorted(executor.tools))
    error_chars = _error_chars()
    started = time.perf_counter()
    results: list[dict[str, Any]] = []
    
    # For multi-turn evaluation (agent_eval.enable_session), create a fresh session per request
    # to prevent cross-request contamination. The executor's session is replaced temporarily.
    original_session = executor.session
    if session_enabled:
        executor.session = Session(**asdict(get_session_limits()))
    try:
        results = executor.run(request.text, user_context=user_context, context_ids=context_ids)
        traj["steps"] = [
            {**{key: r.get(key) for key in ("tool", "ok", "invented_ids", "latency_seconds", "args", "output_summary", "note", "error_kind")},
             "data": r.get("data") or {},
             "error": None if r.get("error") is None else str(r["error"])[:error_chars]}
            for r in results
        ]
        traj["recommended"] = extract_recommendations(results, k)
    except (ValueError, LLMProviderError) as exc:  # unparsable plan after retries, or the endpoint failed
        traj["error"] = f"{type(exc).__name__}: {exc}"[:error_chars]
        traj["provider_error"] = isinstance(exc, LLMProviderError)
    traj.update(plan=executor.last_plan, ask_user=executor.last_question, truncated=executor.last_truncated,
                usage=dict(executor.last_usage), reflections=executor.last_reflections, reflect_rounds=executor.reflect_rounds,
                first_attempt_ok=executor.last_first_attempt_ok and traj["error"] is None)
    if executor.last_distill is not None:
        traj["distilled_spec"] = executor.last_distill
    if user_context:
        traj["user_history_items"] = user_context.count("\n") + 1
    traj["wall_seconds"] = round(time.perf_counter() - started, 3)

    # Capture session state if enabled
    if executor.session is not None:
        traj["session_enabled"] = True
        traj["session_state"] = executor.session.to_dict()

    # Restore original session (which is None for single-turn evaluation)
    executor.session = original_session

    # Optional LLM rerank stage (agent.rerank_stage, default off): reorders the
    # recommendation source rows before recommended[] is finalized and before
    # the answer composer sees the outcome. Kind-gated like user_context.
    if (
        reranker is not None and item_loader is not None
        and request.kind in rerank_kinds and results
    ):
        results, rerank_info = apply_llm_rerank(
            results,
            {"request_text": request.text, "kind": request.kind,
             "user_context": user_context, "seed_item_id": request.seed_item_id},
            reranker=reranker, item_loader=item_loader,
        )
        traj["llm_rerank"] = rerank_info
        if rerank_info.get("applied"):
            traj["recommended"] = extract_recommendations(results, k)

    if answerer is not None:
        outcome = outcome_from_plan_results(request.text, results, question=executor.last_question, plan_error=traj["error"])
        attach_answer(traj, answerer(outcome), inference_mode)
    return traj


def run_type1(
    runner: Type1Agent, request: AgentRequest, k: int, *, answerer: Any = None, inference_mode: str | None = None,
) -> dict[str, Any]:
    """One type1 trajectory (fixed plan, no LLM for the recommendation); `answerer` as in run_planner."""
    traj = empty_trajectory(request, "type1", [])
    started = time.perf_counter()
    try:
        out = runner.recommend(request.user_id, [request.seed_item_id], top_k=k)
    except Exception as exc:
        out = {"ok": False, "stage": "exception", "error": f"{type(exc).__name__}: {exc}"}
    calls = list(getattr(runner, "last_tool_calls", []))
    traj["tools_available"] = ["SimilarTool", "RankTool", "LookupTool"]
    traj["tool_calls"] = calls
    traj["steps"] = [dict(tool=c["tool"], ok=c["output"]["ok"],
                          args=c.get("input"), input_hash=c.get("input_hash"),
                          timestamp=c.get("timestamp"), action=c.get("action"),
                          latency_seconds=c["latency_seconds"], output_summary=c["output"],
                          data=c.get("data") or {}, error=c["output"].get("error"),
                          invented_ids=[], error_kind=None if c["output"]["ok"] else "tool_error")
                     for c in calls]
    if out["ok"]:
        traj["recommended"] = [it["item_id"] for it in out["items"]][:k]
    else:
        traj["error"] = f"{out.get('stage')}: {out.get('error')}"
    traj["wall_seconds"] = round(time.perf_counter() - started, 3)
    if answerer is not None:
        attach_answer(traj, answerer(outcome_from_type1(request.text, out)), inference_mode)
    return traj


def _resume_agent_config(cfg: dict[str, Any]) -> dict[str, Any]:
    """agent_eval config as hashed into resume_identity.

    ``multi_turn``, ``campaign_id``, ``jev`` and ``pool_eval`` are excluded:
    none affects trajectories (campaign_id is provenance — the trajectory_file
    name already carries it; jev/pool_eval are post-hoc passes over saved
    trajectories), so toggling them must not invalidate --resume.
    """
    return {k: v for k, v in cfg.items()
            if k not in ("multi_turn", "campaign_id", "jev", "pool_eval")}


def run_optional_multi_turn(cfg: dict[str, Any], exp_dir_candidate: Path) -> dict[str, Any] | None:
    """Run the yaml-gated multi-turn step; never let it sink the main eval.

    Returns None when ``agent_eval.multi_turn.enabled`` is false (nothing
    changes downstream — metrics.json stays byte-identical). Any failure in
    the step itself is captured as ``status: "error"`` so the already-paid
    agent evaluation is still saved.
    """
    mt_cfg = cfg.get("multi_turn") or {}
    if not mt_cfg.get("enabled"):
        return None
    default_out = exp_dir_candidate / "multi_turn.json"
    try:
        from package.evaluation.multi_turn import run_multi_turn_for_eval

        return run_multi_turn_for_eval(mt_cfg, default_out)
    except Exception as exc:
        return {
            "status": "error",
            "resumed": False,
            "output_path": str(default_out),
            "summary": None,
            "error": f"{type(exc).__name__}: {exc}",
        }


def run_optional_jev(
    cfg: dict[str, Any],
    trajectories: list[dict[str, Any]],
    requests_by_id: Mapping[str, Any],
    corpus: Any,
    output_dir: Path,
) -> tuple[dict[str, Any] | None, list[dict[str, Any]]]:
    """Jev judge pass over answered trajectories; never let it sink the main eval.

    Returns ``(info, rows)``. ``info`` is None when ``agent_eval.jev.enabled``
    is false (nothing changes downstream). Missing credentials ->
    ``skipped_no_credentials``; judge failures per-answer surface inside each
    row's ``evaluation_state``; a crash of the pass itself -> ``error``.
    """
    jev_cfg = cfg.get("jev") or {}
    if not jev_cfg.get("enabled"):
        return None, []
    info: dict[str, Any] = {
        "enabled": True,
        "status": "success",
        "n_cases": 0,
        "output_path": str(output_dir / "jev_eval.jsonl"),
    }
    try:
        from package.evaluation.judge import (
            evaluate_trajectories_with_jev,
            jev_credentials_configured,
        )

        if not jev_credentials_configured():
            info["status"] = "skipped_no_credentials"
            info["reason"] = (
                "no Jev credential: set JEV_API_KEY (or TYPESAFE_API_KEY / OPENROUTER_API_KEY)"
            )
            return info, []
        rows = evaluate_trajectories_with_jev(
            trajectories,
            requests_by_id,
            corpus,
            max_requests=jev_cfg.get("max_requests"),
        )
        info["n_cases"] = len(rows)
        return info, rows
    except Exception as exc:
        info["status"] = "error"
        info["error"] = f"{type(exc).__name__}: {exc}"
        return info, []


def _multi_turn_report_scalars(mt_info: dict[str, Any] | None) -> dict[str, Any] | None:
    """Extract the scalar metrics the report's multi_turn section expects.

    Reads the multi_turn.json written by the optional step; returns None when
    absent/unreadable so the report simply omits the section. None-valued
    scalars are dropped — the markdown renderer cannot format them.
    """
    if not mt_info or not mt_info.get("output_path"):
        return None
    path = Path(mt_info["output_path"])
    if not path.exists():
        return None
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return None
    retention = data.get("context_retention_metrics") or {}
    ctx_vals = [float(v) for v in retention.values() if isinstance(v, (int, float))]
    scalars = {
        "turn_success_rate": data.get("turn_success_rate"),
        "conversation_success_rate": data.get("conversation_success_rate"),
        "context_retention": sum(ctx_vals) / len(ctx_vals) if ctx_vals else None,
    }
    scalars = {k: v for k, v in scalars.items() if isinstance(v, (int, float))}
    return scalars or None


def main() -> None:
    ensure_utf8_stdout()
    ap = argparse.ArgumentParser()
    ap.add_argument("--domain", action="append",
                    help="Domain của bundle dữ liệu + meta để nạp (lặp lại). "
                         "Mặc định: tất cả domains.yaml -> bundle 'multi_domain'. "
                         "Đúng 1 domain -> bundle tên domain đó; tập con khác bị từ chối.")
    ap.add_argument("--eval-on", choices=["validation", "test"], default="validation")
    ap.add_argument("--resume", action="store_true", help="Dùng lại trajectory đã ghi của lần chạy trước (cùng request text)")
    args = ap.parse_args()

    cfg = load_config("agent/agent_eval")["agent_eval"]
    baselines = load_config("eval/baselines")["baselines"]
    scoring_cfg = load_config("agent/scoring")["scoring"]
    scorer_mode = scoring_cfg["mode"]
    scorer_weight = float(scoring_cfg["hybrid_popularity_weight"])
    learned_weights = scoring_cfg.get("learned_weights")
    if (scorer_mode not in ("baseline", "hybrid", "learned")
            or not np.isfinite(scorer_weight) or scorer_weight < 0):
        raise SystemExit("agent/scoring.yaml: mode must be baseline/hybrid/learned and hybrid_popularity_weight finite and nonnegative")
    k, seed = int(cfg["k"]), int(baselines["seed"])
    agents = [str(a) for a in cfg["agents"]]
    if set(agents) - set(AGENTS):
        raise SystemExit(f"Unknown agent(s) {sorted(set(agents) - set(AGENTS))}; choose from {list(AGENTS)}")
    per_segment = int(cfg["per_segment"])
    # Optional tool subset for ablations (e.g. exclude_tools: [RankTool]);
    # empty/absent = full toolset, unchanged behaviour. Hashed into
    # resume_identity via _resume_agent_config.
    exclude_tools = validate_tool_names(cfg.get("exclude_tools") or [])
    distill_spec = bool(cfg.get("distill_spec"))
    spec_category_repair = bool(cfg.get("spec_category_repair")) and distill_spec
    # Soft protocol metrics (category-constrained pools); each mode adds
    # <mode>_recall@k / <mode>_hit_rate@k columns scored within the pool.
    protocol_modes = [str(m) for m in (cfg.get("protocol_metrics") or [])]
    unknown_modes = [m for m in protocol_modes if m not in POOL_MODES]
    if unknown_modes:
        raise SystemExit(f"agent_eval.protocol_metrics has unknown modes {unknown_modes}; expected subset of {POOL_MODES}")
    reflect_rounds = get_agent_limits().reflect_rounds
    inference_mode = get_inference_limits().mode
    request_scope = str(cfg["request_scope"])
    session_enabled = bool(cfg["enable_session"])
    use_prebuilt = bool(cfg["use_prebuilt_corpus"])
    allow_missing = bool(cfg["allow_missing_corpus_sources"])
    metadata_policy_name = str(cfg["metadata_policy"])
    sparse_max = load_config("eval/segment_thresholds")["segment_thresholds"]["sparse_max_history"]

    data_paths = get_data_paths(domains=args.domain)
    tag_manifest = verify_tag_manifest(data_paths, domains=args.domain or get_domains())
    if tag_manifest["status"] == "legacy_unmanifested":
        print("!!! WARNING: tag has legacy artifacts without pipeline manifests; results will be marked legacy_unmanifested.", flush=True)
    elif tag_manifest["warnings"]:
        print(f"!!! WARNING: tag manifest chain has warnings: {tag_manifest['warnings']}", flush=True)
    meta_files = build_meta_files(data_paths, args.domain)
    t_start = time.time()

    # ---- splits, mapping, fit/target (same protocol as run_baselines.py / candidate_recall.py)
    train, val, test = load_splits(data_paths.splits_dir, ("user_idx", "item_idx", "timestamp", "rating"))
    fit_df, target_df = select_fit_target(train, val, test, args.eval_on)
    if "timestamp" not in fit_df.columns:
        raise SystemExit("Splits have no `timestamp` column: re-run python scripts/data_pipeline/run_pipeline.py --stages 3")
    as_of = int(target_df["timestamp"].min())
    check_profile_snapshot(as_of_timestamp=as_of, source_interactions=fit_df)  # nothing the agent can read is from the future

    user2id, item2id = load_mappings(data_paths.mapped_dir)
    if not any(ITEM_ID_SEPARATOR in key for key in islice(item2id, 1000)):
        raise SystemExit("Mapping has plain item ids; the tools need namespaced 'Domain::asin' ids (run the multi-domain pipeline)")
    id2item, id2user = {v: k_ for k_, v in item2id.items()}, {v: k_ for k_, v in user2id.items()}
    num_users = len(user2id)

    target_by_user = target_df.groupby("user_idx")["item_idx"].apply(set).to_dict()
    hist_size = np.bincount(fit_df.drop_duplicates(["user_idx", "item_idx"])["user_idx"].to_numpy(), minlength=num_users)
    seg_of = segment_users_by_history(target_by_user, hist_size, sparse_max)
    latest = fit_df[fit_df["user_idx"].isin(list(target_by_user))].sort_values("timestamp").drop_duplicates("user_idx", keep="last")
    last_item_of = dict(zip(latest["user_idx"].tolist(), latest["item_idx"].tolist()))

    # ---- corpus + models + tools
    knn_artifact_status = "fit_fresh_no_prebuilt"
    if not use_prebuilt:
        print("Build corpus in RAM (agent_eval.use_prebuilt_corpus: false)")
        first_seen_ts = build_first_seen_timestamps([(d, data_paths.cleaned_path(d)) for d, _ in meta_files])
        corpus, meta, coverage, build_times = build_corpus(meta_files, item2id, float(cfg["min_metadata_coverage"]), timing=True, first_seen_ts=first_seen_ts)
        print(f"Corpus: built in {sum(build_times.values()):.2f}s")
    else:
        corpus_path = data_paths.corpus_path
        if not corpus_path.exists():
            raise SystemExit(
                f"Corpus file not found: {corpus_path}\n"
                f"Run: python scripts/data_pipeline/run_pipeline.py --stages 4 "
                f"(tag {data_paths.tag!r} derives from --domain; merged = all domains)\n"
                f"Or set agent_eval.use_prebuilt_corpus: false to build in RAM (slower, for debug or small datasets)"
            )
        print(f"Load corpus from {corpus_path}")
        corpus, coverage = load_corpus(
            corpus_path, meta_files, item2id, float(cfg["min_metadata_coverage"]),
            allow_missing_sources=allow_missing,
        )
        file_size_mb = corpus_path.stat().st_size / (1024 * 1024)
        print(f"Corpus: loaded from {corpus_path} in (see backup time above) ({file_size_mb:.1f} MB)")

    # Causal popularity proxy for masked mutable fields: interaction counts from
    # the fit split only (pre-as_of by construction). Exposed as `popularity`
    # so FilterTool can order candidates without leaking post-cutoff metadata.
    idx2name = {v: k for k, v in item2id.items()}
    fit_counts = fit_df["item_idx"].value_counts()
    popularity = {idx2name[i]: int(c) for i, c in fit_counts.items() if i in idx2name}
    # Causal mean-rating proxy for masked average_rating: mean of fit-split
    # ratings per item (pre-as_of by construction). Splits without a rating
    # column simply leave the proxy unavailable.
    ratings = None
    if "rating" in fit_df.columns:
        fit_means = fit_df.groupby("item_idx")["rating"].mean()
        ratings = {idx2name[i]: float(m) for i, m in fit_means.items() if i in idx2name}
    # Inferred categories for the uncategorized tail (Q2): optional artifact
    # produced by investigations/q2_build_inferred_categories.py. Absent file
    # simply leaves the tail unreachable by category filters, as before.
    inferred_categories = None
    _corpus_file = data_paths.corpus_path
    inferred_path = _corpus_file.parent / "item_categories_inferred.parquet" \
        if _corpus_file is not None else None
    if inferred_path is not None and inferred_path.exists():
        inferred_df = pd.read_parquet(inferred_path, columns=["item_id", "category"])
        inferred_categories = {
            r.item_id: r.category for r in inferred_df.itertuples(index=False)
        }
        print(f"Inferred categories: {len(inferred_categories)} items "
              f"from {inferred_path.name}", flush=True)
    # Availability dates ('Date First Available', causal fixed fact) as an
    # additional visibility source: optional corpus-adjacent artifact built by
    # scripts/data_pipeline/build_item_availability.py. Absent file simply
    # leaves first_seen_ts as the only visibility gate, as before.
    availability = None
    availability_sha256 = None
    if bool(cfg.get("availability_dates")):
        avail_path = _corpus_file.parent / "item_availability.parquet" \
            if _corpus_file is not None else None
        if avail_path is not None and avail_path.exists():
            with avail_path.open("rb") as source:
                availability_sha256 = hashlib.file_digest(source, "sha256").hexdigest()
                source.seek(0)
                avail_df = pd.read_parquet(source, columns=["item_id", "avail_ts"])
            availability = {
                r.item_id: int(r.avail_ts) for r in avail_df.itertuples(index=False)
            }
            print(f"Availability dates: {len(availability)} items "
                  f"from {avail_path.name}", flush=True)
        else:
            print("WARNING: agent_eval.availability_dates=true but "
                  f"{avail_path} missing — continuing without availability dates",
                  flush=True)
    metadata_policy = apply_metadata_policy(
        corpus, metadata_policy_name, as_of_timestamp=as_of,
        popularity=popularity, ratings=ratings,
        inferred_categories=inferred_categories, availability=availability)
    # Agent request cohorts are recorded separately after request construction.
    protocol_manifest = evaluation_protocol(eval_on=args.eval_on, tag=data_paths.tag, fit_df=fit_df,
        target_df=target_df, user2id=user2id, item2id=item2id, segments=seg_of,
        sampled={}, metadata_policy=metadata_policy, evaluation_kind="agent",
        cohort_policy=cohort_policy_for_paths(data_paths))
    if availability_sha256 is not None:
        protocol_manifest["availability_sha256"] = availability_sha256

    knn_k = int(baselines["item_knn"]["k"])
    fit_pairs = fit_df[["user_idx", "item_idx"]]
    knn_fit_data_hash = item_knn_data_hash(fit_pairs)
    knn_cache_data_hash = None
    item_knn_path = data_paths.item_knn_path(args.eval_on)
    cache_meta_path = item_knn_path.with_suffix(".meta.json")
    if cache_meta_path.exists():
        knn_cache_data_hash = json.loads(cache_meta_path.read_text(encoding="utf-8")).get("data_hash")

    # item_knn_reuse_cache (campaign overlay): fit once per cache location, then
    # siblings load the artifact — but only after load_item_knn validates
    # data_hash + fit provenance (mappings/split/tag) + k + sha256. Any mismatch
    # falls back to a fresh fit, which is always the gold standard.
    reuse_cache = bool(cfg.get("item_knn_reuse_cache", False))
    knn = None
    core_knn = build_core_model(data_paths, args.eval_on, knn_k, fit_df, user2id, item2id)
    if core_knn is not None:
        knn = core_knn
        knn_artifact_status = knn._evaluation_artifact_status
        knn_fit_data_hash = knn._fit_data_hash
        print(f"ItemKNN: {knn_artifact_status} (train_core)", flush=True)
    if knn is None and reuse_cache and item_knn_path.exists():
        try:
            t0 = time.perf_counter()
            knn = load_item_knn(
                item_knn_path, knn_k, fit_pairs,
                user2id=user2id, item2id=item2id,
                eval_on=args.eval_on, tag=data_paths.tag,
            )
            knn_artifact_status = "loaded_cache"
            print(f"ItemKNN: loaded validated cache from {item_knn_path} ({time.perf_counter() - t0:.1f}s)")
        except Exception as exc:
            print(f"ItemKNN cache rejected ({exc}); fitting fresh")
            knn = None
    if knn is None:
        if reuse_cache:
            knn_artifact_status = "fit_fresh_cache_pending_save"
        else:
            print("Fit ItemKNN on current fit split (prebuilt cache ignored for evaluation provenance)")
            knn_artifact_status = "fit_fresh_cache_ignored"
        t0 = time.perf_counter()
        knn = ItemKNNRecommender(knn_k).fit(fit_pairs)
        fit_time = time.perf_counter() - t0
        knn._fit_time = fit_time
        print(f"ItemKNN: fitted in {fit_time:.1f}s")
        if reuse_cache:
            try:
                save_item_knn(
                    knn, item_knn_path, knn_k, fit_pairs,
                    user2id=user2id, item2id=item2id,
                    eval_on=args.eval_on, tag=data_paths.tag,
                )
                knn_artifact_status = "fit_fresh_cache_saved"
                print(f"ItemKNN: saved cache to {item_knn_path}")
            except Exception as exc:
                knn_artifact_status = "fit_fresh_cache_save_failed"
                print(f"ItemKNN cache save failed ({exc}); siblings will refit")

    logger = ToolCallLogger()  # shared; cleared after every request so it never grows
    if scorer_mode == "learned":
        scorer = LearnedScorer(knn, tuple(learned_weights) if learned_weights else None)
    else:
        scorer = HybridScorer(knn, scorer_weight) if scorer_mode == "hybrid" else BaselineScorer(knn)
    baseline_model = knn
    if scorer_mode == "hybrid":
        cf = ItemKNNMatrixRecommender(k=knn_k)
        cf.train_matrix = knn.user_items
        cf.num_users, cf.num_items = knn.user_items.shape
        cf.similarity = knn.similarity.T.tocsr()
        baseline_model = HybridItemKNNRecommender(cf, knn.user_items, scorer_weight)
    scorer_provenance = {
        "mode": scorer_mode, "name": scorer.name,
        "popularity_weight": scorer_weight if scorer_mode == "hybrid" else scorer.popularity_weight,
        "learned_weights": list(scorer.weights) if scorer_mode == "learned" else None,
        "popularity_source": "full pre-target unique user-item history" if scorer_mode == "hybrid" else "CF fit popularity",
        "cf_normalization": "per-user full-catalog max before exclusion" if scorer_mode == "hybrid" else "none",
        "cf_provenance": protocol_manifest["item_knn"],
        "history_splits": ["train"] if args.eval_on == "validation" else ["train", "validation"],
        "candidate_ties": "input order (RecoModelTool)", "baseline_ties": "global item index",
    }
    protocol_manifest["scorer"] = scorer_provenance

    # Use the same retrieval assembly as the demo; evaluation never silently falls back.
    retrieval_cfg = dict(load_config("agent/demo")["demo"])
    retrieval_cfg["fallback_to_bm25"] = False
    dense_cfg = load_config("eval/dense_retrieval")["dense_retrieval"]
    if dense_cfg.get("enabled") and (not dense_cfg.get("artifacts_dir") or not dense_cfg.get("encoder_lock")):
        raise SystemExit(
            "dense_retrieval.enabled=true requires artifacts_dir and encoder_lock "
            "in configs/eval/dense_retrieval.yaml"
        )
    retrieval_options, dense_provenance = build_runtime_retrieval(
        retrieval_cfg,
        dense_cfg,
        corpus_path=data_paths.corpus_path,
        default_embeddings=data_paths.corpus_dir / f"item_embeddings_{data_paths.tag}.npz",
    )
    protocol_manifest["dense_retrieval"] = dense_provenance
    protocol_manifest["distill_spec"] = {"enabled": distill_spec}
    rerank_cfg = get_rerank_config()
    protocol_manifest["rerank_stage"] = {
        "enabled": rerank_cfg.enabled, "kinds": list(rerank_cfg.kinds),
        "candidate_cap": rerank_cfg.candidate_cap, "model": rerank_cfg.model,
    } if rerank_cfg.enabled else {"enabled": False}
    protocol_manifest["protocol_metrics"] = {
        "modes": protocol_modes,
        "hard": "full_catalog",   # existing recall@k / hit_rate@k score top-k over the whole visible universe
        "soft": protocol_modes,   # <mode>_recall@k / <mode>_hit_rate@k score top-k within category-constrained pools
    }

    llm = None
    needs_llm = any(a in PLANNER_AGENTS for a in agents) or (inference_mode == "llm" and any(a in INFERENCE_AGENTS for a in agents))
    if needs_llm:
        llm = build_llm_provider(load_config("agent/llm"))
        if not llm.health_check():
            raise SystemExit("LLM health check failed: check configs/agent/llm.yaml and LLM_API_KEY "
                             "(or set agent_eval.agents to baseline,type1 and inference.mode to template in YAML)")
    if retrieval_options.get("vi_translate_mode") == "llm":
        if llm is None:
            print("[vi_translate] mode=llm but no LLM provider (agents need none) — dict fallback", flush=True)
        else:
            retrieval_options["vi_query_llm"] = llm
            print("[vi_translate] mode=llm — AdaptiveViTranslator active", flush=True)
    retrieval_options.pop("vi_translate_mode", None)  # consumed above; build_tools takes vi_query_llm

    tools = build_tools(
        knn, scorer, user2id, item2id, fit_df, corpus, logger=logger, as_of_timestamp=as_of,
        **retrieval_options,
    )

    runners: dict[str, Any] = {}
    if "type1" in agents:
        runners["type1"] = Type1Agent(tools.item_cf, tools.reco, tools.query)
    if any(a in PLANNER_AGENTS for a in agents):
        # Single-turn evaluation: no session (session=None).
        # Multi-turn evaluation (agent_eval.enable_session): a fresh Session is created per request inside run_planner.
        # This prevents cross-request contamination of shown_items/candidates/constraints.
        planner_tool_list = tools.for_planner(exclude_tools=exclude_tools)
        planner_memory_tool_list = tools.for_planner_memory(exclude_tools=exclude_tools)
        spec_extractor = (make_spec_extractor(llm, corpus=corpus,
                                              repair_categories=spec_category_repair)
                          if distill_spec else None)
        runners["planner"] = PlanExecutor(llm, planner_tool_list, reflect_rounds=reflect_rounds, session=None,
                                          spec_extractor=spec_extractor)
        runners["planner_memory"] = PlanExecutor(llm, planner_memory_tool_list, reflect_rounds=reflect_rounds, session=None,
                                                  spec_extractor=spec_extractor)

    # Build provenance (hashes of prompts, tool schemas, git state, limits)
    provenance = build_run_provenance(
        planner_tools=tools.for_planner(exclude_tools=exclude_tools),
        memory_tools=tools.for_planner_memory(exclude_tools=exclude_tools) if "planner_memory" in agents else None,
    )

    # Optional LLM rerank stage (agent.rerank_stage in agent.yaml, default off).
    # One extra LLM call per eligible request reorders the retrieved candidate
    # set before answer composition; failures keep the tool order.
    reranker: LLMReranker | None = None
    item_loader: ItemTextLoader | None = None
    if rerank_cfg.enabled:
        rerank_llm = llm
        if rerank_cfg.model and llm is not None:
            rerank_llm_cfg = dict(load_config("agent/llm"))
            rerank_llm_cfg["model"] = rerank_cfg.model
            rerank_llm = build_llm_provider(rerank_llm_cfg)
        if rerank_llm is None:
            print("[rerank_stage] enabled but no LLM provider (agents need none) — stage skipped", flush=True)
        else:
            reranker = LLMReranker(
                rerank_llm,
                candidate_cap=rerank_cfg.candidate_cap,
                features_chars=rerank_cfg.features_chars,
                max_tokens=rerank_cfg.max_tokens,
                temperature=rerank_cfg.temperature,
                model=rerank_cfg.model,
            )
            item_loader = ItemTextLoader(corpus)
            print(f"[rerank_stage] enabled: kinds={list(rerank_cfg.kinds)} "
                  f"cap={rerank_cfg.candidate_cap} model={reranker.model}", flush=True)

    def answerer(outcome: Any) -> Any:
        return compose_answer(outcome, llm, mode=inference_mode)

    # ---- requests (deterministic given the seed, or an explicit requests_file override)
    # and the trajectory file. requests_file: JSONL of AgentRequest dicts — used for
    # eval sets that cannot be produced by build_requests (e.g. LLM-descriptive queries).
    requests_file = cfg.get("requests_file")
    if requests_file:
        requests = []
        request_id_lines: dict[str, int] = {}
        with Path(requests_file).open(encoding="utf-8") as source:
            for line_number, line in enumerate(source, start=1):
                if not line.strip():
                    continue
                request = AgentRequest(**json.loads(line))
                if request.request_id in request_id_lines:
                    first_line = request_id_lines[request.request_id]
                    raise ValueError(
                        f"{requests_file}:{line_number}: duplicate request_id "
                        f"{request.request_id!r} (first seen on line {first_line})"
                    )
                request_id_lines[request.request_id] = line_number
                requests.append(request)
        print(f"Loaded {len(requests)} requests from {requests_file}", flush=True)
    else:
        descriptive_queries = None
        dq_path = cfg.get("descriptive_queries_path")
        if dq_path:
            descriptive_queries = {
                int(json.loads(line)["item_idx"]): json.loads(line)["query"]
                for line in Path(dq_path).read_text(encoding="utf-8").splitlines() if line.strip()
            }
            print(f"Loaded {len(descriptive_queries)} descriptive queries from {dq_path}", flush=True)
        requests = build_requests(
            seg_of=seg_of, target_by_user=target_by_user, last_item_of=last_item_of, id2user=id2user, id2item=id2item,
            item2id=item2id, corpus=corpus, per_segment=per_segment, n_ambiguous=int(cfg["n_ambiguous"]),
            language=cfg["language"], k=k, price_slack=float(cfg["price_slack"]), price_round_to=float(cfg["price_round_to"]),
            rng=np.random.default_rng(seed), descriptive_queries=descriptive_queries,
        )
    requests = filter_requests_by_scope(requests, request_scope)
    request_kinds = cfg.get("request_kinds")
    if request_kinds:
        allowed = set(request_kinds)
        requests = [r for r in requests if r.kind in allowed]
        print(f"request_kinds filter {sorted(allowed)} -> {len(requests)} requests", flush=True)
    protocol_manifest["request_ids"] = [r.request_id for r in requests]
    protocol_manifest["request_scope"] = request_scope
    protocol_manifest["request_content_sha256"] = hashlib.sha256(
        json.dumps([r.to_dict() for r in requests], sort_keys=True, default=str).encode()).hexdigest()
    # Resume identity includes implementation, dataset, inputs and temporal policy.
    from package.evaluation.recommender.experiment.save_experiment import _source_fingerprint
    resume_identity = {
        "protocol": protocol_manifest, "fit_data_hash": knn_fit_data_hash,
        "source_fingerprint": _source_fingerprint(), "seed": seed, "neighbors": knn_k,
        "k": k, "reflect_rounds": reflect_rounds, "inference_mode": inference_mode,
        "agent_config": _resume_agent_config(cfg),
        "llm_config": load_config("agent/llm"),
        "metadata_content_hashes": {d: sha256_file(p) if Path(p).exists() else None for d,p in meta_files},
        "requests": [r.to_dict() for r in requests],
    }
    protocol_hash = hashlib.sha256(json.dumps(resume_identity, sort_keys=True, default=str).encode()).hexdigest()
    protocol_manifest["resume_identity_sha256"] = protocol_hash
    counts = pd.Series([f"{r.kind}/{r.segment}" for r in requests]).value_counts().sort_index()
    print("requests:", ", ".join(f"{name}={n}" for name, n in counts.items()), f"| agents: {agents}")
    text_of = {r.request_id: r.text for r in requests}

    # Optional personalization context: causal fit-split purchase history injected
    # into the planner system prompt (agent_eval.user_history_context).
    history_ctx: dict[int, str] = {}
    history_ids: dict[int, frozenset[str]] = {}
    if bool(cfg.get("user_history_context")):
        hist_max = int(cfg.get("user_history_max_items") or 10)
        req_uids: set[int] = set()
        for r in requests:
            uidx = r.user_idx if r.user_idx is not None else user2id.get(r.user_id or "")
            if uidx is not None:
                req_uids.add(int(uidx))
        history_ctx, history_ids = _build_user_history_context(fit_df, req_uids, id2item, corpus, hist_max)
        protocol_manifest["user_history_context"] = {
            "enabled": True, "max_items": hist_max, "users_with_history": len(history_ctx),
        }
        print(f"user_history_context: {len(history_ctx)}/{len(req_uids)} users got history lines", flush=True)

    trajectory_name = str(cfg["trajectory_file"])
    if Path(trajectory_name).name != trajectory_name or not trajectory_name.endswith(".jsonl"):
        raise SystemExit("agent_eval.trajectory_file must be a simple .jsonl filename")
    # Campaign runs pin experiment_dir -> keep the trajectory log inside the run
    # dir so deleting the campaign removes its trajectories too (no global
    # log_dir residue, no cross-campaign filename collisions). Legacy campaign
    # logs still in log_dir remain a valid resume source and are migrated on
    # the next --resume; standalone runs keep the log_dir location.
    exp_dir_override = cfg.get("experiment_dir")
    traj_path = (
        Path(exp_dir_override) / trajectory_name if exp_dir_override
        else data_paths.log_dir / trajectory_name
    )
    legacy_traj_path = (
        data_paths.log_dir / trajectory_name
        if exp_dir_override and traj_path != data_paths.log_dir / trajectory_name
        else None
    )
    traj_path.parent.mkdir(parents=True, exist_ok=True)
    source_path = traj_path if traj_path.exists() else (
        legacy_traj_path
        if legacy_traj_path is not None and legacy_traj_path.exists()
        else None
    )
    if source_path is not None and not args.resume:
        raise SystemExit(f"Trajectory already exists: {source_path}; use --resume with the identical protocol or set a new agent_eval.trajectory_file")
    done: dict[tuple[str, str], dict[str, Any]] = {}
    if args.resume and source_path is not None:
        for line in source_path.read_text(encoding="utf-8").splitlines():
            rec = json.loads(line)
            if rec.get("evaluation_protocol_hash") != protocol_hash:
                raise SystemExit("Resume protocol mismatch or legacy trajectory: source log preserved; set a new agent_eval.trajectory_file")
            if is_resumable(rec, text_of, agents, reflect_rounds, inference_mode, protocol_hash, session_enabled=session_enabled):  # drop stale records (other text / agent / reflect_rounds / session)
                done[(rec["request_id"], rec["agent"])] = rec
    traj_path.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in done.values()), encoding="utf-8")
    print(f"resumed {len(done)} trajectories" if done else "starting from scratch")

    # ---- run
    trajectories: list[dict[str, Any]] = []
    errors_in_a_row, total = 0, len(requests) * len(agents)
    with open(traj_path, "a", encoding="utf-8") as sink:
        for request in requests:
            for agent in agents:
                key = (request.request_id, agent)
                applicable = {
                    "baseline": request.user_idx is not None,
                    "type1": request.kind == "similar",
                    "planner": True,
                    "planner_memory": True,
                }[agent]
                if not applicable:
                    continue
                if key in done:
                    trajectories.append(done[key])
                    continue
                if agent in PLANNER_AGENTS or agent == "type1":
                    with trace_candidates(id2item[t] for t in request.targets if t in id2item) as trace:
                        if agent in PLANNER_AGENTS:
                            req_uidx = request.user_idx if request.user_idx is not None else user2id.get(request.user_id or "")
                            hist_ok = req_uidx is not None and request.kind in _HISTORY_CONTEXT_KINDS
                            traj = run_planner(runners[agent], request, agent, k, answerer=answerer, inference_mode=inference_mode,
                                               session_enabled=session_enabled,
                                               user_context=history_ctx.get(req_uidx) if hist_ok else None,
                                               context_ids=history_ids.get(req_uidx) if hist_ok else None,
                                               reranker=reranker, item_loader=item_loader,
                                               rerank_kinds=rerank_cfg.kinds)
                        else:
                            traj = run_type1(runners["type1"], request, k, answerer=answerer, inference_mode=inference_mode)
                    attach_candidate_trace(traj["steps"], trace)
                else:
                    assert request.user_idx is not None
                    traj = empty_trajectory(request, agent, [])
                    started = time.perf_counter()
                    if isinstance(baseline_model, HybridItemKNNRecommender):
                        predicted = baseline_model.recommend(request.user_idx, k, exclude=knn.user_items)
                    else:
                        predicted = baseline_model.recommend(request.user_idx, k)
                    traj["recommended"] = [id2item[int(i)] for i in predicted[:k] if int(i) in id2item]
                    traj["wall_seconds"] = round(time.perf_counter() - started, 3)
                logger.records.clear()
                traj["evaluation_protocol_hash"] = protocol_hash
                traj["metadata_policy"] = metadata_policy_name
                trajectories.append(traj)
                sink.write(json.dumps(traj, ensure_ascii=False) + "\n")
                sink.flush()
                errors_in_a_row = errors_in_a_row + 1 if traj["provider_error"] else 0
                print(f"[{len(trajectories)}/{total}] {agent:<14} {request.request_id:<22} rec={len(traj['recommended']):>2} "
                      f"steps={len(traj['steps'])} {traj['wall_seconds']:.1f}s" +
                      (f" ans={traj['answer_status']}/{traj['answer_composer']}" + ("!" if traj["answer_fallback"] else "") if traj["answer_status"] else "") + (f"  ERROR {traj['error'][:80]}" if traj["error"] else ""))
                if errors_in_a_row >= int(cfg["max_consecutive_llm_errors"]):
                    raise SystemExit(f"{errors_in_a_row} LLM errors in a row: stopping. Fix the endpoint, then re-run with --resume")

    # ---- score + report
    by_id = {r.request_id: r for r in requests}
    # ItemCF pool = item indices reachable as a candidate from at least one valid
    # seed (nonzero similarity column over valid seed rows), the same candidate
    # space SimilarTool can return. Under the temporal policy, hidden items can
    # be neither seeds nor candidates, so seed rows are restricted to the
    # corpus-visible catalog the tools actually see.
    visible_item_ids = None
    if (metadata_policy or {}).get("first_seen_filter"):
        n_visible = corpus.count("1=1", ())
        visible_rows, truncated = corpus.select("SELECT item_id FROM items", max_rows=n_visible)
        if truncated:
            raise SystemExit("corpus item listing truncated; cannot establish the ItemCF seed universe")
        visible_item_ids = {r["item_id"] for r in visible_rows}
    itemcf_reachable = _itemcf_reachable(knn.similarity, item2id, visible_item_ids=visible_item_ids)

    # ---- optional soft protocol metrics (category-constrained pools) ----
    # recall@k / hit_rate@k remain the hard full-catalog metrics; each enabled
    # mode re-scores top-k against in-pool targets only.
    protocol_ctx = None
    if protocol_modes:
        proto_users = {int(r.user_idx) for r in requests if r.user_idx is not None and r.targets}
        protocol_ctx = ProtocolContext(
            item2id=item2id,
            corpus_db=data_paths.corpus_path,
            fit_df=fit_df,
            as_of=as_of,
            users=proto_users,
        )
        print(f"Protocol metrics enabled: {protocol_modes} "
              f"({len(proto_users)} users with histories)", flush=True)

    rows = []
    for t in trajectories:
        # Request-specific ItemCF reachability: candidate space of the seeds this
        # trajectory actually passed to SimilarTool (None when unexercised or the
        # seed list was truncated in the logged args).
        itemcf_reachable_request = None
        seed_info = _trajectory_itemcf_seeds(t)
        if seed_info is not None:
            seeds, complete = seed_info
            if complete:
                itemcf_reachable_request = _itemcf_reachable_for_seeds(
                    knn.similarity, seeds, item2id, id2item, visible_item_ids=visible_item_ids
                )
        row = score_trajectory(by_id[t["request_id"]], t, item2id=item2id, corpus=corpus, k=k,
                               id2item=id2item, itemcf_reachable=itemcf_reachable,
                               itemcf_reachable_request=itemcf_reachable_request)
        if protocol_ctx is not None:
            row.update(_soft_protocol_metrics(
                by_id[t["request_id"]], t, protocol_ctx, protocol_modes,
                item2id=item2id, k=k,
            ))
            # explicit hard labels aliasing the full-catalog metrics
            row["hard_recall@{}".format(k)] = row.get(f"recall@{k}")
            row["hard_hit_rate@{}".format(k)] = row.get(f"hit_rate@{k}")
        rows.append(row)
    summary = summarize(rows)
    columns = [c.format(k=k) for c in SUMMARY_COLUMNS]
    soft_columns = [
        c for pm in protocol_modes
        for c in (f"{pm}_recall@{k}", f"{pm}_hit_rate@{k}", f"{pm}_targets_in_pool")
    ]
    for agent, per_kind in summary.items():
        for kind, per_segment_stats in per_kind.items():
            stats = per_segment_stats["all"]
            shown = "  ".join(f"{c}={stats[c]:.3f}" for c in columns + soft_columns if c in stats)
            print(f"{agent:<14} {kind:<13} n={stats['n']:<4} {shown}")

    metadata_source_records = {
        domain: {
            "path": path,
            "exists": Path(path).exists(),
            "size_bytes": Path(path).stat().st_size if Path(path).exists() else None,
            "sha256": sha256_file(path) if Path(path).exists() else None,
        }
        for domain, path in meta_files
    }
    # ---- optional multi-turn step (yaml-gated; runs after the main eval) ----
    # output_dir=None -> <exp_dir>/multi_turn.json; a configured path (the
    # campaign overlay sets campaigns/<id>/multi_turn/) writes there instead,
    # so the artifact exists in exactly one place. Disabled -> mt_info is None
    # and nothing below changes (metrics.json stays byte-identical).
    # experiment_dir override (campaign overlay) pins artifacts to the run dir;
    # otherwise allocate the next exp_NNN under outputs.agent_eval.
    exp_dir_override = cfg.get("experiment_dir")
    exp_dir_candidate = (
        Path(exp_dir_override) if exp_dir_override
        else next_experiment_dir(data_paths.output_dir("agent_eval"))
    )
    mt_info = run_optional_multi_turn(cfg, exp_dir_candidate)

    # ---- optional Jev judge pass (yaml-gated; runs after trajectory scoring) ----
    # Writes <exp_dir>/jev_eval.jsonl next to scored.jsonl; disabled ->
    # jev_info is None and nothing below changes.
    jev_info, jev_rows = run_optional_jev(cfg, trajectories, by_id, corpus, exp_dir_candidate)

    # ---- optional pool-protocol pass (yaml-gated; literature-style pool ranking) ----
    # Agent-invariant: pools depend only on requests + seed, rankers on the
    # shared scorer / LLM — identical across campaign cells sharing a scorer.
    # Writes <exp_dir>/pool_eval.jsonl; disabled -> pool_info is None.
    pool_cfg = cfg.get("pool_eval") or {}
    pool_info, pool_rows, pool_summary = None, [], None
    if pool_cfg.get("enabled"):
        try:
            pool_ctx = protocol_ctx
            if pool_ctx is None:
                pool_users = {
                    int(r.user_idx) for r in requests
                    if getattr(r, "user_idx", None) is not None and getattr(r, "targets", None)
                }
                pool_ctx = ProtocolContext(
                    item2id=item2id,
                    corpus_db=data_paths.corpus_path,
                    fit_df=fit_df,
                    as_of=as_of,
                    users=pool_users,
                )
            ran_ids = {t["request_id"] for t in trajectories}
            pool_requests = [r for r in requests if r.request_id in ran_ids]
            pool_info, pool_rows = run_pool_eval(
                pool_cfg,
                pool_requests,
                corpus=corpus,
                ctx=pool_ctx,
                scorer=scorer,
                llm=llm,
                item2id=item2id,
                idx2name=idx2name,
                master_seed=int(seed),
                max_requests=pool_cfg.get("max_requests"),
            )
            pool_summary = summarize_pool_rows(pool_rows)
        except Exception as exc:  # noqa: BLE001 — auxiliary pass must not sink eval
            pool_info = {"enabled": True, "status": "error",
                         "error": f"{type(exc).__name__}: {exc}"}

    # ---- diagnostics (always-on; cheap aggregation, no extra LLM calls) ----
    # error_taxonomy reads trajectory steps, so kind is injected from the
    # request lookup on copies — trajectories.jsonl stays unchanged.
    # metrics.json gains a top-level "diagnostics" block; campaign metric
    # flattening only reads "summary", so these never enter comparisons.
    diagnostics = {
        "error_taxonomy": error_taxonomy(
            [{**t, "kind": by_id[t["request_id"]].kind} for t in trajectories]
        ),
        "reflection": reflection_diagnostics(rows),
        "pool_stage": pool_stage_diagnostics(rows),
    }

    exp_config = {"manifest_status": tag_manifest["status"], "manifest_sha256": tag_manifest["manifest_sha256"],
                "protocol": protocol_manifest, "agents": agents, "k": k, "per_segment": per_segment, "n_ambiguous": cfg["n_ambiguous"], "language": cfg["language"],
                "request_scope": request_scope,
                "price_slack": cfg["price_slack"], "price_round_to": cfg["price_round_to"], "sparse_max": sparse_max,
                "item_knn_k": baselines["item_knn"]["k"], "reflect_rounds": reflect_rounds if any(a in PLANNER_AGENTS for a in agents) else None,
                "inference_mode": inference_mode if any(a in INFERENCE_AGENTS for a in agents) else None,
                "trajectory_log": str(traj_path),
                "llm_model": load_config("agent/llm").get("model"), "knn_artifact_status": knn_artifact_status,
                "knn_fit_data_hash": knn_fit_data_hash, "knn_cache_data_hash": knn_cache_data_hash,
                "knn_cache_used": knn_artifact_status == "loaded_cache",
                "scorer": scorer_provenance,
                "eval_schema_version": EVAL_SCHEMA_VERSION,
                "provenance": provenance,
                "corpus_artifacts": {
                    "mode": "built_from_metadata_in_memory" if not use_prebuilt else "loaded_prebuilt",
                    "metadata_sources": metadata_source_records,
                    "sqlite_path": None if not use_prebuilt else str(data_paths.corpus_path),
                    "sqlite_sha256": sha256_file(data_paths.corpus_path) if data_paths.corpus_path.exists() and use_prebuilt else None,
                    "manifest_path": str(data_paths.corpus_path.with_suffix(".meta.json")),
                    "manifest_sha256": sha256_file(data_paths.corpus_path.with_suffix(".meta.json")) if data_paths.corpus_path.with_suffix(".meta.json").exists() and use_prebuilt else None,
                    "source_hash_semantics": getattr(corpus, "_source_provenance", {"source_hash_protocol": "built_from_current_sources"}),
                    "missing_sources": [path for _, path in meta_files if not Path(path).exists()],
                    "allow_missing_sources": allow_missing,
                }}
    if cfg.get("campaign_id"):
        exp_config["campaign_id"] = cfg["campaign_id"]
    if mt_info is not None:
        exp_config["multi_turn"] = {
            "enabled": True,
            "status": mt_info["status"],
            "output_path": mt_info["output_path"],
            "dataset": (cfg.get("multi_turn") or {}).get("dataset"),
        }
    if jev_info is not None:
        exp_config["jev"] = jev_info
    if pool_info is not None:
        exp_config["pool_eval"] = pool_info
    metrics_payload: dict[str, Any] = {"k": k, "summary": summary, "diagnostics": diagnostics}
    if pool_info is not None and pool_summary is not None:
        metrics_payload["pool_eval"] = {"info": pool_info, "summary": pool_summary}
    exp_dir = save_experiment(
        exp_dir_candidate,
        config=exp_config,
        metrics=metrics_payload,
        seed=seed,
        dataset_info={"tag": data_paths.tag, "splits_dir": str(data_paths.splits_dir), "eval_on": args.eval_on, "num_users": num_users,
                      "num_items": len(item2id), "metadata_coverage": round(coverage, 4), "n_requests": len(requests),
                      "profile_as_of_timestamp": as_of,
                      "mapping_hash": mapping_hash(item2id), "user_mapping_hash": mapping_hash(user2id),
                      "mapping_hash_protocol": "sorted_key_index_json_v1",
                      "split_files": {name: {"path": str(data_paths.split_path(name)),
                                             "size_bytes": data_paths.split_path(name).stat().st_size,
                                             "mtime_ns": data_paths.split_path(name).stat().st_mtime_ns, "sha256": sha256_file(data_paths.split_path(name))}
                                      for name in ("train", "validation", "test")}},
        runtime_seconds=time.time() - t_start,
        exist_ok=mt_info is not None or bool(exp_dir_override),
        notes=(f"Kinds {list(ORACLE_KINDS)} take their constraints/exclusions from held-out items: an ORACLE upper bound, "
               "never report them as real-query results. 'similar' and 'personalized' use fit history only. "
               "Ambiguous requests have no ground truth; their success = the agent asked a question instead of acting."),
    )
    shutil.copyfile(traj_path, exp_dir / "trajectories.jsonl")
    (exp_dir / "requests.jsonl").write_text("".join(json.dumps(r.to_dict(), ensure_ascii=False) + "\n" for r in requests), encoding="utf-8")
    (exp_dir / "scored.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
    if jev_rows:
        (exp_dir / "jev_eval.jsonl").write_text(
            "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in jev_rows), encoding="utf-8"
        )
    if pool_rows:
        (exp_dir / "pool_eval.jsonl").write_text(
            "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in pool_rows), encoding="utf-8"
        )
    (exp_dir / "diagnostics.json").write_text(
        json.dumps(diagnostics, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # ---- human-readable report (always-on; pure rendering, no LLM calls) ----
    # A rendering failure must not sink a completed eval — warn and continue.
    try:
        report_results = build_report_results(
            rows,
            trajectories,
            k=k,
            trajectory_path=traj_path.name,
            multi_turn=_multi_turn_report_scalars(mt_info),
        )
        generate_markdown_report(report_results, exp_dir / "report.md")
        generate_csv_export(report_results, exp_dir / "report.csv")
        if report_results["failures"]:
            generate_failure_report(report_results["failures"], exp_dir / "failures.md")
        generate_all_charts(report_results, exp_dir / "charts")
    except Exception as exc:  # noqa: BLE001 — reporting is auxiliary
        print(f"warning: report generation failed ({exc}); eval artifacts are unaffected")

    print(f"\nsaved -> {exp_dir}")
    if mt_info is not None:
        print(f"multi_turn -> {mt_info['output_path']} [{mt_info['status']}]")
    if jev_info is not None:
        print(f"jev -> {jev_info['output_path']} [{jev_info['status']}] n={jev_info['n_cases']}")
    if pool_info is not None:
        print(f"pool_eval -> {exp_dir / 'pool_eval.jsonl'} [{pool_info.get('status')}] "
              f"n={pool_info.get('n_rows', 0)} agent_calls={pool_info.get('n_agent_calls', 0)}")


if __name__ == "__main__":
    main()
