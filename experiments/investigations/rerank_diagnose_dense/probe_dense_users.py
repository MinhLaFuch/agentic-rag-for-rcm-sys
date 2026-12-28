"""Probe: how many users have dense causal fit history AND held-out targets?

Counts per-user fit-split interaction rows (the same rows ProtocolContext._hist
materializes) for users that own validation targets, then reports the
>=5/>=10/>=20/>=50 buckets. Read-only; writes nothing.
"""

from __future__ import annotations

import numpy as np

from package.config.resolve_bundle_paths import resolve_bundle_paths
from package.data.manifest import verify_tag_manifest
from package.data.mapping import load_mappings
from package.data.split import load_splits
from package.evaluation.recommender.config import select_fit_target


def main() -> None:
    data_paths = resolve_bundle_paths()
    verify_tag_manifest(data_paths)
    train, val, test = load_splits(data_paths.splits_dir, ("user_idx", "item_idx", "timestamp"))
    fit_df, target_df = select_fit_target(train, val, test, "validation")
    user2id, item2id = load_mappings(data_paths.mapped_dir)

    target_users = set(target_df["user_idx"].unique())
    fit_users = fit_df[fit_df["user_idx"].isin(target_users)]
    rows_per_user = fit_users.groupby("user_idx").size()
    dedup_per_user = fit_users.drop_duplicates(["user_idx", "item_idx"]).groupby("user_idx").size()

    n_targets_users = len(target_users)
    print(f"users with held-out targets: {n_targets_users}")
    print(f"fit rows total: {len(fit_df):,}; rows for target-users: {len(fit_users):,}")
    for name, s in (("rows", rows_per_user), ("dedup", dedup_per_user)):
        vals = s.to_numpy()
        print(f"\n[{name}] n_users_with_fit={len(vals):,}")
        for thr in (1, 3, 5, 10, 15, 20, 30, 50):
            print(f"  >={thr}: {(vals >= thr).sum():,}")
        qs = np.percentile(vals, [50, 75, 90, 95, 99])
        print(f"  p50/p75/p90/p95/p99 = {qs}")
        top = np.sort(vals)[-10:]
        print(f"  top10 = {top}")


if __name__ == "__main__":
    main()
