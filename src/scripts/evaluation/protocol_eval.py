"""Protocol evaluation CLI: hard (full-catalog) vs soft (category-constrained) baselines.

Runs the package/evaluation/protocols baseline emulation on a requests.jsonl
(e.g. a campaign run's requests) over the causal fit split, and saves metrics
through the standard experiment artifact layout.

    PYTHONPATH=. python scripts/evaluation/protocol_eval.py \
        --requests experiments/agent_eval/campaigns/campaign_005/exp_5_*/run_1/requests.jsonl
"""

from __future__ import annotations

import argparse
import json
import time
from pathlib import Path

from package.config.resolve_bundle_paths import resolve_bundle_paths
from package.data.manifest import verify_tag_manifest
from package.data.mapping import load_mappings
from package.data.split import load_splits
from package.evaluation.protocols import ProtocolContext
from package.evaluation.protocols.context import DEFAULT_KS, DEFAULT_SEEDS, POOL_MODES
from package.evaluation.protocols.evaluate import evaluate_all_protocols
from package.evaluation.recommender.config import select_fit_target
from package.evaluation.recommender.experiment import next_experiment_dir, save_experiment
from package.evaluation.recommender.utils import sha256_file
from package.utils import ensure_utf8_stdout


def _load_cases(requests_path: Path, item2id: dict[str, int]) -> list[dict]:
    valid = set(item2id.values())
    cases = []
    with requests_path.open(encoding="utf-8") as stream:
        for line in stream:
            if not line.strip():
                continue
            row = json.loads(line)
            targets = [int(t) for t in row.get("targets", []) if int(t) in valid]
            if targets:
                cases.append({
                    "request_id": row["request_id"],
                    "user_idx": int(row["user_idx"]),
                    "targets": targets,
                })
    return cases


def main() -> None:
    ensure_utf8_stdout()
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--requests", type=Path, required=True,
                    help="requests.jsonl with request_id/user_idx/targets (item_idx)")
    ap.add_argument("--eval-on", choices=["validation", "test"], default="validation")
    ap.add_argument("--domain", action="append",
                    help="Domain của bundle dữ liệu (lặp lại). Mặc định: tất cả -> multi_domain")
    ap.add_argument("--tag", help="Explicit existing bundle; does not bypass manifest validation")
    ap.add_argument("--seeds", type=int, nargs="+", default=list(DEFAULT_SEEDS))
    ap.add_argument("--ks", type=int, nargs="+", default=list(DEFAULT_KS))
    ap.add_argument("--min-pool-size", type=int, default=100)
    ap.add_argument("--protocols", nargs="+", default=None,
                    help=f"Subset of protocols to run. Choices: {', '.join(POOL_MODES)} + sampled pool names + 'all'")
    ap.add_argument("--no-sampled-pools", action="store_true",
                    help="Skip literature sampled-pool references (pool10/20/100_*)")
    ap.add_argument("--output", type=Path, help="Explicit output dir (default: experiments/protocol_eval/exp_N)")
    args = ap.parse_args()

    t_start = time.time()
    data_paths = resolve_bundle_paths(tag=args.tag, domains=args.domain)
    tag_manifest = verify_tag_manifest(data_paths, domains=args.domain or None)
    if tag_manifest["warnings"]:
        print(f"Manifest warnings: {tag_manifest['warnings']}", flush=True)

    train, val, test = load_splits(data_paths.splits_dir, ("user_idx", "item_idx", "timestamp"))
    fit_df, target_df = select_fit_target(train, val, test, args.eval_on)
    as_of = int(target_df["timestamp"].min())

    user2id, item2id = load_mappings(data_paths.mapped_dir)
    cases = _load_cases(args.requests, item2id)
    users = {c["user_idx"] for c in cases}
    print(f"cases: {len(cases)} requests, {sum(len(c['targets']) for c in cases)} targets, "
          f"{len(users)} users, as_of={as_of}", flush=True)

    ctx = ProtocolContext(
        item2id=item2id,
        corpus_db=data_paths.corpus_path,
        fit_df=fit_df,
        as_of=as_of,
        users=users,
    )
    print(f"universe: {ctx.universe_size:,} visible items "
          f"({ctx.num_items:,} mapped)", flush=True)

    wanted = set(args.protocols) if args.protocols else None
    include_sampled = not args.no_sampled_pools
    if wanted is not None:
        sampled_names = {"pool10_uniform", "pool20_uniform", "pool100_uniform",
                         "pool10_popneg", "pool100_popneg", "pool10_catneg", "pool100_catneg"}
        include_sampled = bool(wanted & sampled_names) and not args.no_sampled_pools
        keep_modes = wanted & set(POOL_MODES)

    results = evaluate_all_protocols(
        ctx, cases,
        seeds=args.seeds, ks=args.ks,
        min_pool_size=args.min_pool_size,
        include_sampled_pools=include_sampled,
    )
    if wanted is not None:
        results = {k: v for k, v in results.items()
                   if k in wanted or (k in POOL_MODES and k in keep_modes) or k in wanted}

    meta = {
        "as_of": as_of,
        "eval_on": args.eval_on,
        "seeds": args.seeds,
        "ks": args.ks,
        "n_requests": len(cases),
        "n_targets": sum(len(c["targets"]) for c in cases),
        "universe_size": ctx.universe_size,
        "fit_rows": int(len(fit_df)),
        "history_excluded": True,
        "std_semantics": "std across seeds (per-seed request-level mean)",
        "metric_difficulty": {
            "hard": ["full_catalog"],
            "soft": ["category_coarse", "category_fine_min100", "category_history_coarse"],
            "literature_reference": sorted(
                k for k in results
                if k.startswith("pool") and k not in POOL_MODES
            ),
        },
        "popularity": "fit-split interaction count per item_idx (causal pre-as_of)",
        "universe": "items.first_seen_ts <= as_of",
        "requests_file": str(args.requests),
        "requests_sha256": sha256_file(args.requests),
    }
    payload = {"meta": meta, "protocols": results}

    out_dir = args.output or next_experiment_dir(
        data_paths.output_dir("protocol_eval")
    )
    exp_dir = save_experiment(
        out_dir,
        config={
            "requests": str(args.requests),
            "eval_on": args.eval_on,
            "tag": data_paths.tag,
            "seeds": args.seeds,
            "ks": args.ks,
            "min_pool_size": args.min_pool_size,
            "protocols": sorted(results),
            "metric_difficulty": meta["metric_difficulty"],
        },
        metrics=payload,
        seed=int(args.seeds[0]) if args.seeds else 0,
        dataset_info={
            "tag": data_paths.tag,
            "eval_on": args.eval_on,
            "corpus_path": str(data_paths.corpus_path),
        },
        runtime_seconds=time.time() - t_start,
        notes="Baseline emulation under hard (full-catalog) and soft (category-constrained) protocols; per-request metrics, mean ± std across seeds.",
        exist_ok=args.output is not None,
    )
    print(f"\nsaved -> {exp_dir}")

    for pname, prot in results.items():
        print(f"\n== {pname} ==")
        if "pool_stats" in prot:
            ps = prot["pool_stats"]
            print(
                f"  [pool_stats] median={ps['pool_size_median']:.0f} "
                f"(min={ps['pool_size_min']}, max={ps['pool_size_max']}) "
                f"in_pool={ps['targets_in_pool']}/{ps['targets_total']} "
                f"resolutions={ps['resolution_counts']}"
            )
        for b, mets in prot.items():
            if b == "pool_stats":
                continue
            line = f"  {b:14s}"
            for k in ("HR@1", "Recall@5", "Recall@10", "NDCG@10"):
                if k in mets:
                    line += f" {k}={mets[k]['mean']:.4f}±{mets[k]['std']:.4f}"
            print(line)


if __name__ == "__main__":
    main()
