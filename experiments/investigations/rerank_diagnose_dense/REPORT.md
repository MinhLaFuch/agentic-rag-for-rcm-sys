# Dense-User Rerank Diagnostic: Does History Availability Rescue LLM Reranking?

**Date:** 2026-02 · **Status:** complete · **Artifacts:** `stats.json`, `pools.jsonl` (128 pool records, both variants), `requests_dense.jsonl`, `listwise/pools.jsonl`, `profile/pools.jsonl`, `build_dense_cases.py`, `probe_dense_users.py`, `analyze_pools.py`

## Question

Prior finding (`investigations/user_history_density/`): our eval suite's users
have median causal history = 1 interaction, so memory/profile-based rerank
variants are starved — InstructRec/MemRec evaluate on users averaging ~28
history items. **Does LLM reranking work when user history actually exists?**

## Case selection

The original 116-case suite (`campaign_005/exp_5` requests.jsonl) is capped by
`per_segment=20` per (kind, segment) over a population where most
target-users have 1–2 fit rows → only 3 case-users have ≥10 history items.

`build_requests` itself *can* produce more cases (it is driven by
`seg_of`/`target_by_user`/`per_segment`), but the binding constraint is the
user population, not the cap: only ~123k of 4.89M target-users have ≥15 fit
rows, and the original rng draw simply didn't pick them densely.

**Method** (`build_dense_cases.py`): replicated the corpus-free kinds of
`build_requests` — `personalized` and `similar` — over users with
**≥15 causal fit rows** (the same rows `ProtocolContext._hist` materializes:
train split, pre-`as_of`) **and** held-out validation targets. Sampled 32
users via `default_rng(0)` from 123,378 eligible → **64 cases** (32
personalized + 32 similar, `segment="warm"`, vi templates, k=10,
`seed_item_id` = most recent fit item for similar). Request texts are
identical in form to production requests — no templated fallback was needed.

**Deviations from `build_requests` (documented):**
- dense users only; seeded RNG sample instead of segment permutation;
- only `personalized` + `similar` kinds (2 cases/user). `constrained`/
  `cold_text`/`exclusion` need corpus price/category lookups, and
  `cold_text` targets cold users by construction — irrelevant to the
  history-availability question.

History sizes of picked users: min 15, **median 19**, max 55 (15 users ≥20,
5 ≥30, 1 ≥50). Requests file: `requests_dense.jsonl`.

## Runs

`rerank_diagnose.py --requests requests_dense.jsonl --n-cases 64 --spec
pool100_uniform --seed 0`, two variants (128 LLM calls total, gpt-5.5):
- `listwise/` — fixed listwise interface, user_context = 10 recent fit-item titles
- `profile/` — listwise + memrec-style aggregate preference profile
  (categories/brands/price band; requires ≥5 history items — all dense users qualify)

Baselines (itemknn prior, fit-popularity) are computed on the same pools and
are identical across variants.

## Results — dense slice (64 pools, 154 targets)

| ranker | top1 | top10 | median rank | mean rank |
|---|---|---|---|---|
| **LLM listwise** | 18/154 (11.7%) | **79/154 (51.3%)** | **8.5** | 23.3 |
| **LLM listwise+profile** | 16/154 (10.4%) | **69/154 (44.8%)** | **11.0** | 23.1 |
| itemknn | 24/154 (15.6%) | 93/154 (60.4%) | 5.0 | 17.6 |
| popularity | 32/154 (20.8%) | 96/154 (62.3%) | 4.5 | 24.7 |

Per-kind top10 (listwise):

| kind | n_targets | llm | itemknn | popularity |
|---|---|---|---|---|
| personalized | 77 | **48 (62.3%)** | 47 (61.0%) | 48 (62.3%) |
| similar | 77 | 31 (40.3%) | 46 (59.7%) | 48 (62.3%) |

Paired per-pool (mean target rank, llm − itemknn): dense_listwise mean +7.3,
median +1.2; llm better on 27/64 pools, knn better on 34, tie 3.
`spearman_vs_prior` ≈ **−0.42** (unchanged from sparse −0.45): the LLM still
does not follow the collaborative prior even with rich history.

## Dense vs sparse (same protocol, original 48 pools / 89 targets)

| metric | sparse listwise | dense listwise | Δ |
|---|---|---|---|
| llm top10 | 22/89 (24.7%) | 79/154 (51.3%) | **+26.6pp** |
| llm median rank | 32 | 8.5 | −23.5 |
| itemknn top10 | 29/89 (32.6%) | 93/154 (60.4%) | +27.8pp |
| popularity top10 | 31/89 (34.8%) | 96/154 (62.3%) | +27.5pp |
| llm − knn top10 gap | −8.0pp | −9.1pp | ~flat |
| llm − pop top10 gap | −10.1pp | −11.0pp | ~flat |
| paired mean rank diff | +10.5 | +7.3 | narrowed |

Sparse references (recomputed from `investigations/rerank_diagnose*/pools.jsonl`):
listwise llm 24.7%/med 32; listwise_profile llm 23.6%/med 31; pointwise v2
llm 29.2%/med 27 — all vs itemknn 32.6%/med 18, popularity 34.8%/med 17.

## Verdict: PARTIAL — history helps the LLM a lot, but helps the baselines at least as much

1. **History availability does rescue LLM rerank in absolute terms.** Top10
   hit rate doubles (24.7% → 51.3%), median target rank drops 32 → 8.5, and
   the per-pool rank gap vs itemknn narrows (mean diff 10.5 → 7.3).
2. **But it does not change the ordering.** itemknn and popularity improve
   *more* on dense users (both ~+27pp top10, median ~5), so the LLM still
   trails by ~9–11pp top10. Dense users have more repeated/relevant items →
   collaborative signals get stronger too. The deficit is not purely a
   cold-start artifact.
3. **The one place the LLM matches the baselines is `personalized`** — the
   kind that most directly exercises user history: 62.3% top10 vs 61.0%
   (itemknn) / 62.3% (popularity). On `similar` (seed-anchored) it lags
   badly (40% vs ~60%) — item-item transition signal dominates there.
4. **The aggregate preference profile does NOT help — it hurts.**
   listwise+profile (44.8%) < plain listwise (51.3%) on identical pools.
   The 10 recent titles already in `user_context` carry the personalization
   signal; the category/brand/price aggregate appears to dilute it. This is
   evidence *against* the MemRec-style memory-facet approach even where its
   precondition (≥5 history items) fully holds.
5. `spearman_vs_prior` stays ≈ −0.42: even with dense history the LLM
   ranking remains nearly orthogonal/opposed to the collaborative prior —
   it is not learning to defer to itemknn where the prior is informative.

**Bottom line:** the earlier negative result was *partly* a starved-history
artifact — with ≥15-item histories the LLM reranker becomes genuinely
competitive (parity on personalized requests). But "competitive" ≠ "better":
on this corpus the collaborative/popularity baselines scale with history
density at least as fast, so LLM rerank still loses overall, and the
memrec-style profile variant is a net negative even in the dense regime.

## Caveats

- 64 cases / 154 targets is a modest slice; per-kind cells are 77 targets.
  Differences of a few pp are within noise; the ~9pp overall gap is not.
- Dense slice = users with ≥15 fit rows *and* held-out targets; still far
  below InstructRec's ~28 avg (our median here is 19) — the corpus simply
  lacks a MemRec-scale dense population (only ~0.7% of target-users ≥20).
- Only pool100_uniform seed 0, kinds personalized+similar; no pointwise arm
  on dense (budget: 128/150 LLM calls used).
- Case texts/kinds replicate `build_requests` exactly for the two emitted
  kinds; no synthetic/deviant request text was used.

## Code changes

- `scripts/evaluation/rerank_diagnose.py`: **unchanged** — the existing
  `--requests` flag accepted the synthesized requests.jsonl directly.
- New investigation artifacts only: `build_dense_cases.py`,
  `probe_dense_users.py`, `analyze_pools.py`, `requests_dense.jsonl`,
  `listwise/`, `profile/`, `pools.jsonl`, `stats.json`, this report.

---

## Addendum (2026-02): candidate-side item memory — `listwise_itemmem`

**Variant:** new `--variant listwise_itemmem` in `rerank_diagnose.py`. Each
candidate line gains `also_bought=` — titles of its top-5 fit-split itemknn
neighbors ("users who bought this also bought…"), computed from
`knn.similarity` rows (causal, pre-as_of). Needs **zero user history** — the
only memory mechanism that sidesteps cold-start entirely. Same 64 dense
pools, 63 completed (1 LLM timeout), 152 targets; artifact
`itemmem/pools.jsonl`.

| ranker | top1 | top10 | median | mean |
|---|---|---|---|---|
| **LLM listwise+itemmem** | 16.5% | **64.5%** | **5.5** | 12.1 |
| popularity | 20.4% | 62.5% | 4.5 | 24.9 |
| itemknn | 15.8% | 60.5% | 5.0 | 17.7 |
| LLM listwise | 11.7% | 51.3% | 8.5 | 23.3 |
| LLM listwise+profile | 10.4% | 44.8% | 11.0 | 23.1 |

Per-kind (top10): **personalized** llm 59/77 (76.6%) vs itemknn 61.0% /
popularity 62.3% — the LLM *beats both baselines decisively*; **similar**
llm 39/75 (52.0%) vs 60.0% / 62.7% — still loses (seed-anchored transitions
dominate).

`spearman_vs_prior` = −0.23 (vs −0.42 plain listwise): itemmem moves the LLM
*toward* the collaborative signal but it still doesn't defer to it.

**Sparse control** (`rerank_diagnose_itemmem/`, original 48-case suite,
89 targets): llm top10 26.97% / median 24 — better than listwise (24.7/32)
and pointwise-vs-top10 similar (29.2/27), still below itemknn 32.6% /
popularity 34.8%. On `similar` (n=77) it loses 26% vs ~31–35%; `personalized`
cell is tiny (n=12, 4 vs 5/4 — tie).

**Interpretation — the rerank chapter's closing result:**

1. Candidate-side item memory is the **only** memory mechanism that works
   here, precisely because it requires no user history — CF signal
   translated to item-side text is usable by the LLM.
2. But it only pays off **where user context exists to condition on**
   (dense personalized: +15pp over baselines). On the full sparse
   distribution it remains a net loss — the domain-sparsity verdict stands.
3. Practical implication: `rerank_stage` stays OFF for production, but the
   mechanism is now understood at the mechanism level — LLM rerank is not
   "worse at ranking," it is "unable to add value without user-side signal,
   and even with item-side signal only where user-side text exists."
