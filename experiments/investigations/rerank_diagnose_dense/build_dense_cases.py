"""Build a dense-user requests.jsonl for the rerank pool diagnostic.

Replicates the parts of package/evaluation/requests/build_requests.py that
need NO corpus access — kinds "personalized" and "similar" only — restricted
to users whose causal fit history (train split, pre-as_of; the same rows
ProtocolContext._hist materializes) has >= --min-hist interactions and who
own held-out validation targets.

Deviation from build_requests (documented in REPORT.md):
  * case set = dense users only (the original suite is dominated by
    sparse/cold users because per_segment caps each kind at 20 and most
    target-users have 1-2 fit rows);
  * sampling = seeded RNG over the dense-user pool instead of the
    cold/sparse/warm segment permutation;
  * only kinds personalized + similar are emitted (2 cases per user) —
    constrained/cold_text/exclusion need corpus price/category lookups and
    cold_text targets cold users by construction.

Output rows are AgentRequest.to_dict()-compatible JSONL, consumed by
scripts/evaluation/rerank_diagnose.py --requests.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

from package.agents import TEMPLATES
from package.config.load_config import load_config
from package.config.resolve_bundle_paths import resolve_bundle_paths
from package.data.manifest import verify_tag_manifest
from package.data.mapping import load_mappings
from package.data.split import load_splits
from package.evaluation.recommender.config import select_fit_target


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--min-hist", type=int, default=15,
                    help="minimum causal fit interaction rows per user")
    ap.add_argument("--n-users", type=int, default=32,
                    help="number of dense users to sample")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--kinds", nargs="+", default=["personalized", "similar"],
                    choices=["personalized", "similar"])
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()

    data_paths = resolve_bundle_paths()
    verify_tag_manifest(data_paths)
    train, val, test = load_splits(data_paths.splits_dir, ("user_idx", "item_idx", "timestamp"))
    fit_df, target_df = select_fit_target(train, val, test, "validation")
    user2id, item2id = load_mappings(data_paths.mapped_dir)
    id2user = {v: k for k, v in user2id.items()}
    id2item = {v: k for k, v in item2id.items()}

    k = int(load_config("agent/agent_eval")["agent_eval"]["k"])
    language = str(load_config("agent/agent_eval")["agent_eval"]["language"])
    templates = TEMPLATES[language]

    target_by_user = target_df.groupby("user_idx")["item_idx"].apply(set).to_dict()

    # causal fit history size per user (rows, matching ProtocolContext._hist)
    fit_users = fit_df[fit_df["user_idx"].isin(target_by_user)]
    hist_size = fit_users.groupby("user_idx").size()
    dense = sorted(int(u) for u in hist_size.index
                   if int(hist_size[u]) >= args.min_hist and int(u) in target_by_user)
    print(f"dense users (hist>={args.min_hist}, has targets): {len(dense):,}", flush=True)

    rng = np.random.default_rng(args.seed)
    picked = [int(u) for u in rng.permutation(np.array(dense, dtype=np.int64))[: args.n_users]]
    picked.sort()

    # most recent fit item per user (build_requests.last_item_of equivalent)
    latest = (fit_df[fit_df["user_idx"].isin(picked)]
              .sort_values("timestamp").drop_duplicates("user_idx", keep="last"))
    last_item_of = dict(zip(latest["user_idx"].tolist(), latest["item_idx"].tolist()))

    requests = []
    for i, u in enumerate(picked):
        targets = sorted(int(t) for t in target_by_user[u])
        for kind in args.kinds:
            if kind == "similar":
                if u not in last_item_of:
                    continue
                seed = id2item[int(last_item_of[u])]
                text = templates["similar"].format(user_id=id2user[u], item_id=seed, k=k)
            else:  # personalized
                seed = None
                text = templates["personalized"].format(user_id=id2user[u], k=k)
            requests.append({
                "request_id": f"{kind}-dense-{i}",
                "kind": kind,
                "segment": "warm",
                "text": text,
                "user_id": id2user[u],
                "user_idx": int(u),
                "seed_item_id": seed,
                "targets": targets,
                "price_max": None,
                "category": None,
                "excluded_item_ids": [],
                "excluded_categories": [],
                "oracle": False,
                "hist_size": int(hist_size[u]),
            })

    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", encoding="utf-8") as f:
        for r in requests:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    hists = sorted(int(hist_size[u]) for u in picked)
    print(f"wrote {len(requests)} cases ({len(picked)} users) -> {args.output}")
    print(f"hist sizes: min={hists[0]} median={hists[len(hists)//2]} max={hists[-1]}")
    print("hist histogram:", {b: sum(1 for h in hists if h >= b) for b in (10, 15, 20, 30, 50)})


if __name__ == "__main__":
    main()
