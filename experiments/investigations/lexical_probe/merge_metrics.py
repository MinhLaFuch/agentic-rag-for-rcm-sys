"""Merge ranks_*.csv shards -> arm x qvar metrics + paired deltas -> results.json"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
TOP_FETCH = 1500
MISS_RANK = TOP_FETCH + 1


def metrics(sub: pd.DataFrame) -> dict:
    r = sub["rank"].astype(int)
    n = len(sub)
    if n == 0:
        return {"n": 0}
    return {
        "n": n,
        "recall@10": round(float((r <= 10).mean()), 4),
        "recall@50": round(float((r <= 50).mean()), 4),
        "recall@200": round(float((r <= 200).mean()), 4),
        "mean_rank_censored1501": round(float(r.clip(upper=MISS_RANK).mean()), 1),
        "n_in_top1500": int((r <= TOP_FETCH).sum()),
    }


def main() -> None:
    dfs = [pd.read_csv(p) for p in sorted(HERE.glob("ranks_*.csv"))]
    df = pd.concat(dfs, ignore_index=True).drop_duplicates(
        subset=["request_id", "arm", "qvar"], keep="first")
    print(f"merged {len(df)} rows from {len(dfs)} shards; "
          f"coverage: {df.groupby(['arm','qvar']).size().to_dict()}")

    summary = {}
    for qv in ("dict_en", "bench_en", "vi_raw"):
        for arm in ("prod", "brand", "feat", "feat_desc"):
            summary[f"{arm}|{qv}"] = metrics(df[(df.arm == arm) & (df.qvar == qv)])

    # paired deltas vs prod within each qvar (lower rank = better; delta = base-arm)
    deltas = {}
    for qv in ("dict_en", "bench_en", "vi_raw"):
        base = df[(df.arm == "prod") & (df.qvar == qv)].set_index("request_id")["rank"]
        for arm in ("brand", "feat", "feat_desc"):
            sub = df[(df.arm == arm) & (df.qvar == qv)].set_index("request_id")["rank"]
            common = base.index.intersection(sub.index)
            d = base.loc[common] - sub.loc[common]
            deltas[f"{arm}|{qv}"] = {
                "n": int(len(common)),
                "mean_rank_delta": round(float(d.mean()), 2),
                "median_rank_delta": round(float(d.median()), 2),
                "pct_improved": round(float((d > 0).mean()) * 100, 1),
                "pct_worse": round(float((d < 0).mean()) * 100, 1),
                "flips_into_top200": int(((sub.loc[common] <= 200) & (base.loc[common] > 200)).sum()),
                "flips_out_of_top200": int(((sub.loc[common] > 200) & (base.loc[common] <= 200)).sum()),
            }

    # feat vs brand isolates the features effect (brand held constant)
    fd = {}
    for qv in ("dict_en", "bench_en", "vi_raw"):
        b = df[(df.arm == "brand") & (df.qvar == qv)].set_index("request_id")["rank"]
        f = df[(df.arm == "feat") & (df.qvar == qv)].set_index("request_id")["rank"]
        common = b.index.intersection(f.index)
        d = b.loc[common] - f.loc[common]
        fd[f"feat_vs_brand|{qv}"] = {
            "n": int(len(common)),
            "mean_rank_delta": round(float(d.mean()), 2),
            "pct_improved": round(float((d > 0).mean()) * 100, 1),
            "pct_worse": round(float((d < 0).mean()) * 100, 1),
            "flips_into_top200": int(((f.loc[common] <= 200) & (b.loc[common] > 200)).sum()),
            "flips_out_of_top200": int(((f.loc[common] > 200) & (b.loc[common] <= 200)).sum()),
        }

    payload = {
        "n_targets": int(df.request_id.nunique()),
        "top_fetch": TOP_FETCH,
        "miss_sentinel": MISS_RANK,
        "mean_rank_note": "mean over ranks with >1500 censored to 1501",
        "metrics_arm_x_qvar": summary,
        "paired_deltas_vs_prod": deltas,
        "paired_deltas_feat_vs_brand": fd,
        "query_notes": {
            "dict_en": "VI request text -> VietnameseQueryTranslator dict path "
                       "(production fallback; no LLM env configured)",
            "bench_en": "EN keywords, LLM-translated per-target descriptive "
                        "query from retrieval_benchmark (semi-oracle upper bound)",
            "vi_raw": "untranslated VI request text",
        },
        "arm_notes": {
            "prod": "current items_fts (title,store,main_category,categories)",
            "brand": "rebuild schema minus features (title,store,brand,main_category,categories)",
            "feat": "rebuild schema (adds features) — commit 8d6c2dc",
            "feat_desc": "feat + first 1000 chars of description (exploratory; "
                         "NOT in the committed schema)",
        },
    }
    (HERE / "results.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(summary, indent=1))
    print(json.dumps(fd, indent=1))
    print("wrote results.json")


if __name__ == "__main__":
    main()
