# Bottleneck investigation — consolidated context

**Updated:** 2026-11-24 · **Branch:** `distill-phase05-1` (all work uncommitted, no push/merge)
**Supersedes:** the former root files `RETRIEVAL_RANKING_BOTTLENECK.md`,
`BOTTLENECK_OPEN_QUESTIONS.md`, `TODO.md`, `context.md`, `idea.md` — merged here.
**Evidence:** per-experiment JSONs/MDs under `investigations/`; reports under
`docs/investigations/`. Fixed eval set: campaign_005 exp_5, 152 requests /
196 held-out targets, seed 42, `historical_static_catalog` policy,
as_of=1617737606549.

---

## 1. The question and the verdict

**Why do recommendation targets disappear in the agent pipeline** — retrieval,
ranking, temporal masking, preprocessing, request generation, or eval design?

**Verdict: the bottleneck is request/task specification, not retrieval
mechanics.** Campaign requests are category-level ("find 10 products in group
'Baby Floats'" — category holds 547–18,873 items, exactly 1 is the target);
targets are item-level. The request literally does not contain enough
information to identify the target. Direct benchmark on the same 196 targets:
campaign request text retrieves r@10 ≈ 0.000–0.005 under EVERY arm incl. full
catalog; LLM-written *descriptive* queries for the same targets reach
r@10 ≈ 0.18 (BM25 full catalog) / 0.37 (e5base restricted). Retrieval works
when the query is informative.

Caveat (product framing): descriptive queries measure SEARCH quality. For
recommendation kinds the information gap is intrinsic — F10 popularity
r@10 = 0.0077 on 50k validation users; low exact-target recall there may be
*correct*, not a bug. Do not mix the two metrics.

## 2. Measured bottleneck stack (ranked)

| rank | layer | loss | status |
|---|---|---|---|
| 1 | Request specification | category-level request vs item-level target; token overlap 13.3% even after faithful VI→EN; peer-rank ~1% under best arm | **the bottleneck** — no retrieval fix exists |
| 2 | Intrinsic next-item unpredictability | popularity r@10 = 0.0077 (F10 baselines) | research-level, no quick fix |
| 3 | Catalog eligibility | `first_seen` proxy hides ~17–24% of targets at pool stage | data ceiling; ~7pp vs availability-date protocol (q13d). **`details["Date First Available"]` exists in raw meta (93.6% VG coverage) and is causal-safe — pipeline currently drops it** (see amazon_source_compare) |
| 4 | Retrieval mechanics | given weak queries, EN-BM25+dense near achievable; VI stack is demo-path only | mostly exhausted |
| 5 | Ranking/scoring | all 3 learned variants fail live A/B; LLM rerank stage negative on both pool + trajectory evals; baseline best measured | **closed** — no ranking-side fix found |

Stage funnel (campaign_005 exp_5): 72.5% of targets die at `retrieve`,
17% at `pool` (temporal-hidden), **zero reach `rank_input`**.

## 3. Experiment ledger — everything live-tested

| arm / intervention | vs baseline | verdict |
|---|---|---|
| F3 always-category FilterTool prompt | exp_2_baseline | task_success 0.589 vs 0.679 — **negative**; but spec_precision@10 0.935 vs 0.600 (**+0.335, CI excl. 0**) — filter works where it applies, hurts `similar` |
| F5 inferred categories (embedding kNN labels) | exp_2_baseline | **negative both variants** — guessed cats pollute filter pools; disabled |
| Learned scorer (`mode: learned`) | exp_2_baseline | **negative** — offline rescue didn't capture whole-list quality cost; reverted to `baseline` |
| HybridScorer w=4.0 (`mode: hybrid`) | exp_2_baseline | **mixed** — task_success up, target_reachable down; baseline stays |
| Union candidate pools ($union.candidates) | exp_5 | works as designed, **zero recall gain** — pooling can't create recall |
| ItemKNN / BPR-MF / popularity (F10 baselines, 50k users) | — | popularity r@10 0.0077 > item_knn 0.0055 > bpr_mf 0.0054 — **CF track closed** |
| Planner query replay, budget 500 | recorded limits | not the bottleneck — 5/464 request-runs gain targets |
| VI retrieval audit + translation | — | planner queries already ~96% English; VI problem is demo-path only |
| FilterTool SQL fix (correlated EXISTS → IN-subquery) | — | **fixed** — category filters 38.6s timeout → 0.37s |
| Q18 causal popularity (`rating_number`→train-count proxy) | — | **fixed** (`dc100d1`) — was NULL-masking the best ordering signal |
| Q9 causal `average_rating` proxy | — | implemented; price/rating_number correctly stay fail-loud |
| Prompt fix (`categories_exclude` bogus example → `exclude_item_ids`) | exp_2_baseline | preventative — invented-key rate was already 0; exp_2 rerun complete |
| **distill_spec (Phase 5, this branch)** | prompt_fix exp_2 | **net positive** — see §5 |
| LLM rerank stage (`a695964`, flag OFF) | pool eval exp_001 + rerank_descriptive exp_1 | **negative both** — loses to itemknn/popularity on sampled pools; 20W/18L noise on real descriptive trajectories — §6.4 |
| user_history_context (kind-gated personalized/similar) | v3_baseline exp_1 vs user_history exp_5 (238 req, v3) | **negative** — personalized hit/recall@10 0.013→0, answer_ok −1, zero wins anywhere; similar flat 0.85=0.85; flag stays OFF — §6.2 |

## 4. Investigation Q&A digest (Q1–Q23 + E-Q1–E-Q11)

All questions answered with measured evidence; full detail in
`docs/investigations/INVESTIGATION_REPORT.md` + per-item JSONs in
`investigations/`. Condensed:

- **Q1** FilterTool always-on: negative (see ledger). Baseline prompt kept.
- **Q2** Uncategorized tail (~24% of targets, 230k items): inferred-category
  enrichment negative → disabled; remains a retrieval dead-end.
- **Q3** SearchTool timeouts: root cause = same FilterTool EXISTS bug (fixed);
  FTS itself ≤2.9s.
- **Q4** Filter ordering: `rating_number` r@200=38.7% ≫ price 16.8% ≫ recency
  7.7% ≫ item_id 0.65% (eval's masked order) — popularity ordering correct,
  masking was the bug.
- **Q5–Q7** Scorers: popularity is the dominant usable signal (pure pop 60.3%
  vs baseline 31.75% injection rescue); learned pop+cat_match 71.4% offline —
  but live A/B negative. `scoring.yaml` stays `mode: baseline`;
  `LearnedScorer`/`mode: learned`/`hybrid` remain wired for future refits —
  **any enable requires a fresh live A/B**.
- **Q8** CF models: closed by F10 — nothing beats popularity.
- **Q9** Temporal masking: field audit done; rating proxy implemented;
  `first_seen` stays a proxy (~7pp ceiling cost); `snapshot`/`no_filter`
  sensitivity run still optional.
- **Q10** Metric: exact-item hits = 0/196; category-hit adopted as secondary.
  Realistic exact-recall ceiling ≈ 62%.
- **Q11** Cross-domain users: merge deliberate; ~21–39% of requests have
  majority-outside-domain history — measurable pollution, ablation untested.
- **Q12** k-core K: exonerated — co-occurrence flat at every K; signal absent.
- **Q13** `first_seen` proxy: 36/196 targets hidden (18.4%); "Date First
  Available" meta exists (causal-safe) but Toys coverage only 18.4% + junk
  dates — candidate replacement, not wired.
- **Q14** Catalog integrity: clean — 0 cross-domain ASIN dupes.
- **Q15** Missing categories: source-data gap, preprocessing loss = 0.
- **Q16** `rating_number` = Amazon rating count, Spearman 0.73 vs interactions.
- **Q17** Dedup/leakage: clean; 2,669 train∩val pairs are repeat purchases.
- **Q18** Masking bug: CONFIRMED + FIXED (see ledger).
- **Q19** Embeddings: doc text = title+store+main_category+categories;
  description/features unused; query/doc format mismatch real.
- **Q20** Split boundaries: clean, 0 violations.
- **Q21/Q22** Commit/PR scope: still open — git tree has pre-existing WIP +
  `stash@{0}`; stage carefully.
- **Q23** Sample size: n=152 → <~5pp deltas are noise (measured noise
  ~10–15pp on n=20–40 kinds, ~17pp on n=6 — see A_REPORT addendum).

## 5. Spec-satisfaction arc (idea.md → Phase 5)

**Idea:** score requests by whether output satisfies the *stated spec*
(category/price/exclusion membership) instead of hidden-item identity —
deterministic, no judge. Conventions locked: empty `recommended` →
`spec_precision@k` = 0 and stays in denominator; violation rates ship with
result-coverage; scalar-only metrics.

| phase | deliverable | result |
|---|---|---|
| 0.5/1 infra audit + Spec v1 | `package/evaluation/spec/` (pydantic Spec, kind-conditional validator, `spec_from_request` gold converter, `coarse_label` leaf-up ≥1000 + `main_category` fallback); 26 tests | done — reports `docs/investigations/distill_infra_audit/`, `distill_phase05_1/` |
| 2 backfill | `spec_*` on 7 existing arms | **F3 only significant spec gain** (cold_text +0.335 CI excl. 0) but loses via `similar`; learned scorer exclusion violations +0.10 sig. Report `docs/investigations/distill_phase2/` |
| 3 extractor benchmark | gold specs × 5 variants (760 LLM calls) | struct 100%, kind_acc 91–95% faithful, cold_text cat_f1=1.0; weaknesses: similar granularity, code_mix language slot, unanswerable oracle-bound. Report `docs/investigations/spec_benchmark/` |
| 4 ablation | variance + oracle-vs-predicted spec filtering | variance negligible; **predicted ≈ oracle** (cold_text 0.64 vs 0.60); taxonomy is a DAG → label→coarse via `label_coarse_map.json`. `docs/investigations/spec_benchmark/PHASE4.md` |
| **5 live A/B** | `distill_spec` flag → pre-planner spec injection (`package/agents/distill.py`, `PlanExecutor(spec_extractor=)`, `distilled_spec_block` prompt) | **net positive** — see below |

### Phase 5 result (`distill_spec/exp_1` vs `prompt_fix/exp_2`, same 152 requests)

| kind | baseline | distill | verdict |
|---|---|---|---|
| cold_text task_success | 0.65 | **1.00** | +35pp; spec_precision@10 +0.20 CI [0.06,0.37] excl. 0 — **real** |
| exclusion task_success | 0.25 | 0.45 | +20pp inside noise band — suggestive |
| personalized answer_ok | 0.70 | 0.975 | +27.5pp, no task_success metric |
| similar | 0.95 | 0.95 | unchanged — no F3-style collateral |
| unanswerable | 0.33 | **0.00** | −33pp n=6, likely real: spec suppresses clarification-seeking |

Distill cold_text spec_precision@10 = **0.935 — identical to F3's
always-filter score**, without F3's `similar` collapse. Cost: +152 extractor
calls (<$0.5). Flag stays **off** by default; overlay
`experiments/agent_eval/distill_spec_overlay.yaml`.

**Mitigation applied 2026-11-24:** `distilled_spec_block` now warns the spec
may be wrong/over-confident — trust the user, ask clarification when the spec
can't express the request.

### Phase 5 exp_2 — clarify-hint replicate (`distill_spec/exp_2`, same 152 requests)

| kind | exp_1 | exp_2 | promptfix |
|---|---|---|---|
| cold_text task_success | 1.00 | **0.90** | 0.65 |
| exclusion task_success | 0.45 | **0.50** | 0.25 |
| personalized answer_ok | 0.975 | **0.125** ⚠ | 0.70 |
| unanswerable task_success | 0.00 | **0.333** ✓ | 0.333 |

- **Clarify-hint worked for unanswerable**: 0.00 → 0.333 = baseline level
  (asked_clarification 0 → 0.333). cold_text/exclusion stayed strong.
- **personalized collapsed — root cause found, NOT the spec or the hint:**
  the planner system prompt statically instructs MemoryTool usage + shows 3
  MemoryTool few-shot examples, but the `planner` agent toolkit has no
  MemoryTool (only `planner_memory` does). exp_2 drew 35/40 MemoryTool-first
  plans → "unknown tool" cascade → answer_ok 0.125. promptfix baseline had
  the same latent bug at 7/40. **Fix:** MemoryTool rules/examples moved to
  `memory_guidance` block, injected only when the toolkit contains
  MemoryTool (`plan_executor.py`, `build_run_provenance.py` hashes match).
  exp_3 running to validate.
- Lesson reinforced: single-run deltas on n≤40 kinds are unreliable —
  exp_1 vs exp_2 differ hugely on personalized purely from planner sampling.

### In-flight (2026-11-24, post-merge `tools-building`)

- **`distill_spec/exp_3`** (`--resume`, ~88 left): validates clarify-hint +
  MemoryTool-conditional fix **and now `category_unverified`** — extractor
  post-checks labels against the catalog (`distill.py`), flags fake
  categories so the planner clarifies instead of forcing retrieval.
  Targets the residual unanswerable gap honestly (verify-then-clarify,
  not oracle guessing).
- **`availability/exp_2` DONE — mixed, exclusion arm contaminated by a
  NEW perf bug**: cold_text task_success **1.00** (vs 0.65), personalized
  answer_ok **1.00** (vs 0.70), similar flat 0.95; spec_* backfill:
  cold_text spec_precision@10 0.935 vs 0.735, paired diff **+0.20
  CI[0.06,0.37] excludes 0** — real spec-level gain, consistent with the
  13/36 hidden-target recovery. BUT exclusion collapsed to 0.175 (vs
  0.25): **32/40 requests hit the 5s SQL budget** (vs ~8 in promptfix) —
  even "light" catalog-scan queries timed out 29× vs 4×. Root cause
  hypothesis: the view predicate `first_seen_ts <= as_of OR item_id IN
  (avail_extra)` adds a per-row probe over 2.6M rows, pushing borderline
  queries over budget (avail_extra = 141,239 items; +7% visible rows).
  exp_1 had been contaminated by the JOIN version of the same bug;
  exp_2's `avail_extra` precompute fixed `count()` (0.9s) but NOT the
  per-row OR cost on heavy scans. **Perf probe running**
  (`investigations/avail_view_perf_probe.py`) to confirm before fix.
  Candidate fix: materialize `items` as a TEMP TABLE at setup (visibility
  baked in, like `item_categories` already is) so per-query scans skip
  the OR entirely.
- **`availability/exp_3` DONE — exclusion collapse was NOT the view**:
  materialized `items` TEMP TABLE verified faster than baseline
  (count 0.01s vs 0.23s, light filter 0.51s vs 0.41s real corpus) yet
  exclusion still 0.175 with 33 tool_error — IDENTICAL spec metrics to
  exp_2. Root cause refined: exclusion timeouts are dominated by the
  planner's heavy anti-join SQL (correlated NOT EXISTS >5s even on the
  materialized table — inherent query-shape problem, documented in
  bad_reference_analysis) PLUS clarify-sampling variance: avail runs
  drew clarify=0/40 while promptfix exp_2 drew 21/40 (clarify rates
  vary 0–21 across ALL arms — pure planner sampling, not config).
  Availability verdict: cold_text 1.00 (spec_precision +0.20 CI excl.
  0, replicated identically in exp_2 AND exp_3), personalized ok 1.00,
  similar flat — real gains hold; exclusion delta is confounded by
  clarify luck, not the feature. **No further availability runs
  needed** — flag decision can proceed on non-inferiority reading.
- **`distill_spec/exp_4` DONE — ALL §6.2 flip criteria MET, flag flipped
  ON** (`agent_eval.distill_spec: true`): unanswerable task_success
  **1.000** (clarify 6/6 — clarify-hint + category_unverified worked;
  was 0.00 exp_1 / 0.333 exp_2 / 0.333 baseline), cold_text **0.950**
  (≥0.95 threshold), similar 0.925 vs 0.95 (−2.5pp, inside 10pp bound).
  Bonus: **exclusion 0.575 — best of ANY arm** (baseline 0.25, distill
  exp_1 0.45, exp_2 0.50; spec_result_coverage 0.625 vs 0.35), personalized
  answer_status_ok 1.000 vs 0.70. spec_* backfill: cold_text
  spec_precision@10 0.885 vs 0.735 (+0.15, CI includes 0 at n=20 —
  task_success carries the signal). Three-replicate picture:
  exp_1 cold_text 1.00/excl 0.45/unans 0.00 → exp_2 0.90/0.50/0.333 →
  exp_4 0.95/0.575/1.000 — monotone improvement as fixes landed.
- **`combined/exp_1` DONE 2026-11-25 — BEST ARM EVER, shipped-config
  metric** (`combined_overlay.yaml`, both flags ON): the run accidentally
  also validated the exclusion fix — tools were imported lazily after
  `8851c6f` landed, so all 40 exclusion plans used the new
  `exclude_categories_any` filter (0 NOT EXISTS, tool_err 0.03).
  Results: **exclusion task_success 0.975** (prior best 0.575; baseline
  0.25 — the timeout collapse is gone, exclusion_compliance 1.000),
  cold_text 1.000, personalized answer_ok 1.000, similar 0.950,
  unanswerable 1.000 (6/6 clarify), ambiguous 1.000. tool_error ≈ 0
  across all kinds. Caveat: single run, n=40 kinds — exclusion gain is
  mechanistic (query-shape fix) not sampling, but a replicate would
  firm the number.
- **Offline analyses done**: spec_* backfill extended to **11 arms**
  (`distill2`, `avail2`, `avail3`, `distill4`); `bad_reference` cascades root-caused
  (`investigations/bad_reference_analysis.md` — first-failures are
  MemoryTool hallucination [fixed], SQL timeouts, empty candidates);
  enrichment question **fully closed** (meta lexical ~1–2%, meta semantic
  negative, review text junk tokens — `dropped_fields_probe`,
  `semantic_enrichment_probe`, `review_text_probe`).
- **Infra**: `scripts/evaluation/run_agent_eval_resilient.py` auto-resumes
  on transient 5xx (today's 502/402 deaths cost two manual restarts).
- **Commits on `tools-building`**: `1bc8f78` avail_extra fix, `899a880`
  review probe, `d4867b8` category_unverified + wrapper + analyses,
  `ca9e74e` materialized items + dep-direction exception, `3d680ed`
  exp_3 verdict + wrapper fatal-abort. Both A/B flags now default ON
  (`distill_spec`, `availability_dates`) — see §6.2.

## 6. Open decisions (priority order)

1. **Request-content gap** — the root decision: which product is being built?
   (a) `descriptive` kind implemented (`descriptive_kind_overlay.yaml`, 196
   queries ready, eval pending — needs LLM key); (b) category-level scoring;
   (c) accept ceiling, optimize `task_success`. Supersedes embedding urgency
   for the *eval* question (still relevant for demo VI queries).
   **descriptive_kind exp_1 DONE 2026-11-25 — request-content gap is
   REAL**: descriptive task_success **0.010**, tool_err 0.709 (141/196
   SearchTool SQL timeouts on ~58-char NL queries; 80 LookupTool
   bad_reference cascades). Spec extractor worked perfectly (196/196
   correct specs) — failure is planner behavior, not retrieval.
   Secondary: planner passed spec `category_leaf` ("Nintendo Switch
   Games") to categories_any — not a catalog label (distill fuzzy
   fallback at 0.8 passes labels tools reject). **Fix committed
   `5e5e22c`**: planner prompt now requires short SearchTool queries +
   FilterTool-driven retrieval from spec for descriptive requests +
   warns spec labels are unverified guesses. **exp_2** (contended by a
   concurrent backfill): descriptive 0.388 but cold_text collapsed
   0.95→0.30. **exp_3 clean rerun proved it was the PROMPT, not
   contention**: cold_text 0.150 — v1 rule demanded planner verify
   exact catalog labels it cannot see → dropped ALL category filters
   → domain-only SearchTool timeouts. **Prompt v2 `aff8f4b`** (leaf-
   first: category_leaf always → categories_any, FilterTool
   self-validates): **exp_4** cold_text **1.000**, similar 0.950,
   exclusion 0.975, descriptive SQL-budget hits 54→11 — but
   unanswerable regressed 1.00→0.33 (leaf-first overrode clarify
   guidance → retrieval attempted on fake categories). **Prompt v3
   `239b5b1`** (clarify only when leaf AND coarse both unverified):
   **exp_5 = best arm ever on this eval** — unanswerable **1.000**,
   cold_text **1.000**, descriptive task_success **0.403** (best;
   exp_1 0.010 → exp_2 0.388 → exp_3 0.276 → exp_4 0.230 → exp_5
   0.403), sql budget hits **6**, clarify 0.29, exclusion 0.975,
   similar 0.950, ambiguous 1.000. Request-content gap CLOSED at
   prompt level; remaining descriptive headroom is retrieval quality
   (task_success_relevant ≈ target-hit over 2M catalog — see
   protocol_compare/REPORT.md for why absolute numbers stay low vs
   papers). Iteration infra: `request_kinds` allowlist
   (`agent_eval.request_kinds`, `experiments/agent_eval/
   fast_tier_overlay.yaml` = descriptive+cold_text+exclusion, 256
   reqs ~65min) for fast prompt experiments; full 348 for milestones.
   **vi_translate_llm exp_1 DONE 2026-11-26 — NEUTRAL, mechanism never
   engaged**: `vi_translate_mode=llm` (AdaptiveViTranslator, commit
   5b44e92) on the same 256 fast-tier requests → descriptive
   task_success 0.357 vs exp_5 0.403 (paired sign test p≈0.17, run
   variance), cold_text 1.000, exclusion 0.975 — all within noise.
   Cause: planner routes descriptive retrieval through FilterTool +
   distilled spec, NOT SearchTool — only **4/256 trajectories called
   SearchTool**, so the VI→EN translator had nothing to translate.
   The earlier "VI→EN retrieval gap" (BM25 0.005 / dense 0.32 recall@10
   in retrieval_benchmark) applies to channels the agent doesn't use
   for this kind. Descriptive residual failures remain FilterTool
   category-label near-misses (~61 tool_errors) + clarify draws.
   `vi_translate_mode` stays opt-in (default dict); revisit only if
   SearchTool usage grows. Also DONE same day: descriptive data-ceiling
   probe (`descriptive_data_ceiling.json`) — 78.7% of EN-translated
   query tokens already live in indexed fields and coverage is
   identical for successes vs failures → ceiling is MATCHING, not
   missing description/features data. And `user_history_context`
   implemented (commit e5d5971, default OFF): causal fit-split purchase
   titles injected into planner system prompt — fixes the
   history-withheld oversight vs papers; `user_history_overlay.yaml`
   (full 348) queued for eval. **exp_4 run_1 CRASHED 2026-11-27 ~95%
   (330/348 trajectories written to `user_history_run4_trajectories.jsonl`,
   all valid JSON; process died silently — stderr.log empty, stdout.log
   buffered tail at [273/348], no metrics.json/scored.jsonl/report.md;
   no run_agent_eval process alive ~19h later). Re-run DONE on corpus v3
   (`user_history/exp_5` vs `v3_baseline/exp_1`, 238 req): NEGATIVE —
   personalized hit/recall@10 0.013→0.000, answer_status_ok −1, zero
   discordant wins on any kind; similar flat (0.85 both). Mechanism:
   plan-first single-shot planner can't act on raw history titles.
   `agent_eval.user_history_context` stays OFF — see §3 ledger.**
2. **distill_spec flag-default — DECIDED 2026-11-25: ON** — exp_4 met all
   pre-staged criteria (unanswerable 1.00 ≥0.33, cold_text 0.95 ≥0.95, no
   kind regression >10pp); `agent_eval.distill_spec: true` committed.
   **availability_dates flag-default — PENDING USER CALL**: exp_3 vs
   prompt_fix exp_2 shows cold_text +35pp, personalized +30pp, similar
   flat, exclusion −7.5pp. The exclusion delta is PROVEN confounded
   (identical spec metrics exp_2=exp_3; clarify draws 0 vs 21/40 — pure
   planner sampling; heavy NOT EXISTS timeouts occur on any access
   path). Pre-staged criterion was non-inferiority ≥−5pp — strictly
   read it fails on exclusion, but the failure is not feature-caused.
   **DECIDED 2026-11-25: ON** (user call) — `agent_eval.
   availability_dates: true` committed; materialized-items implementation
   means the flag now also makes catalog scans FASTER than the old view.
3. **Commit/PR scope (Q21/Q22)** — large uncommitted WIP across the whole arc;
   `configs/historical/.../baselines.yaml` LF fix must be included;
   `stash@{0}` must not be touched. Run GitNexus `detect_changes` first.
4. **Dropped source fields / `Date First Available` (2026-11-24)** —
   `amazon_source_compare` confirms UCSD=HF=local raw identical; the
   pipeline itself drops `details` (97.5%, incl. `Date First Available`),
   `features` (71%), `description` (62%) at corpus build and review
   `text`/`title`/`helpful_vote`/`verified_purchase` at stage 1.
   **Coverage probe DONE** (`investigations/date_available_probe.json` +
   `q13b_date_available.parquet`): parseable coverage Electronics 93.7%,
   Video_Games 93.6%, Toys 18.4%; cleaning rule `1995-01-01 ≤ date ≤
   first_seen_ts` yields 1,633,637 valid dates; recovers **13/36 hidden
   eval targets** (Electronics 10, Toys 3, VG 0 — VG genuinely new),
   hidden rate 18.4%→11.7%, median visibility −227 days. ~3–4pp
   reachability-ceiling gain expected (eligibility, not recall).
   **Implementation DONE (flag-off)**: `scripts/data_pipeline/
   build_item_availability.py` → `resource/corpus/multi_domain/
   item_availability.parquet` (1,801,894 items); `apply_metadata_policy
   (availability=)` grants visibility when a plausible avail_ts ≤ as_of
   even if `first_seen_ts` is later; `agent_eval.availability_dates`
   flag + `experiments/agent_eval/availability_overlay.yaml` (vs
   prompt_fix exp_2). **A/B DONE (exp_2 view-perf bug → materialized
   items fix → exp_3 clean)**: gains replicate (cold_text 1.00, spec_
   precision +0.20 CI excl. 0, personalized ok 1.00); exclusion −7.5pp
   proven planner-sampling confound, not feature-caused. Flag flipped
   ON by user decision — see §6.2.
   **features/description enrichment PROBED — no headroom for this eval**
   (`investigations/dropped_fields_probe.py/.json`): 195 missed targets,
   100% have dropped fields, but new query-token signal from them is
   ~1–2% (cold_text 1.3%, 0% of missed targets ≥15% new signal) —
   recommendation-style queries don't lexically match product text.
   **Semantic channel also probed — negative**
   (`semantic_enrichment_probe.py/.json`, all-MiniLM-L6-v2, production
   doc format): appending features/description DILUTES the embedding —
   mean Δsim −0.03…−0.06 across kinds, only ~10–20% of targets improve;
   cold_text mean sim drops 0.354→0.297. "beats worst rec" rates are
   inflated for personalized/similar (their query↔item sims ≈ 0 anyway).
   Verdict: enrichment not justified for this eval on either channel;
   revisit only for a VI/search product. **Review text also probed —
   closed** (`review_text_probe.py/.json`): cold_text mean new-signal
   5.2% (0% ≥15%); personalized/similar apparent hits are junk tokens
   ("user", "electronics") matching review boilerplate, not product
   signal. Enrichment question fully closed — do not pursue further
   for this eval. verified_purchase/helpful_vote stay speculative.
   **2026-11-27 re-probes (post catalog-v3 merge `8d6c2dc`) — still
   closed, now on both retrieval channels:**
   - Dense, fair retest (`semantic_enrichment_probe_v2.py/.json`,
     bge-m3 multilingual + raw VI queries, 191 missed descriptive
     targets, concat vs field-weighted α vs desc200): concat −0.0066,
     weighted fusion negative at every α, desc200 neutral. Structural
     finding: 114/191 misses had EMPTY candidate pools — upstream
     retrieval failure, doc content can't fix it.
   - FTS/BM25 (`investigations/lexical_probe/`, probe_fts.sqlite +
     results.json, 2.64M items, top-1500): adding `features` to FTS5
     HURTS — recall@200 drops .639→.529 (bench_en), .126→.105
     (dict_en); paired 55% worse vs 35.6% better. `brand`-only ≈
     neutral. Long bullet lists dilute bm25 precision. **Action for
     corpus rebuild: keep `features`/`brand`/`release_date` as items
     columns but EXCLUDE `features` (and description) from
     FTS_TABLE_SCHEMA/FTS_POPULATE_SQL in package/corpus/_sql.py.**
   - Planner visibility (`target_presence_exp5.py/.json`): 95.8% of
     missed targets never appeared in ANY tool output; ~125/191
     missed descriptive plans had no RankTool (raw popularity order).
     Planner is plan-first single-shot — it never sees item text at
     all; only the post-hoc answer composer does, post-selection.
     ⇒ No doc-enrichment variant can reach the planner; the only
     surviving direction is an LLM rerank stage over real candidate
     pools (see sampled-pool eval for literature-comparable numbers).
   **LLM rerank stage — IMPLEMENTED then CLOSED NEGATIVE 2026-11-28**
   (`a695964`, flag-gated OFF by default): `package/agents/rerank/`
   reorders real retrieved candidates (kind-gated, candidate_cap,
   gpt-5.5, sees title/brand/store/category/price/rating/features≤200ch
   + prior_score) plus SoftFilterTool/relax_on_empty for the retrieve
   death. Two evals, both negative:
   - Sampled-pool floor check (`rerank_eval/exp_001`, gpt-5.5, 1160
     pools, v3 corpus): llm_rerank loses to itemknn/popularity on
     nearly every spec/metric (pool10_uniform HR@1 0.285 vs itemknn
     0.349; pool100_uniform 0.047 vs 0.086); only marginal pool100_catneg
     HR@1 edge within noise. Diagnosis: next-item pools give the LLM no
     query signal and no CF/popularity behavioral data — text plausibility
     can't replace collaboration.
   - Production-path A/B (`rerank_descriptive/exp_1`, same 86
     descriptive requests as descriptive_kind/exp_5 subset, v3 corpus):
     task_success 0.372 vs 0.349 baseline but discordant 20W/18L
     (McNemar p≈0.87 — noise); hit_rate@10 3→0 hits; n_steps +0.29;
     cost +~$0.025/req. No measurable benefit even on descriptive,
     its home turf.
   ⇒ `agent.rerank_stage.enabled` stays **OFF**; reported as a negative
   result. SoftFilterTool/relax_on_empty remain available flag-gated
   (untested in isolation — separate question from rerank).
   **Mechanism closed 2026-02 — `listwise_itemmem` variant**: candidate-side
   itemknn neighbor titles (`also_bought=`, zero user history needed) is the
   ONLY memory mechanism that works here — dense personalized top10 76.6%
   vs itemknn 61.0%/pop 62.3% (first LLM win over CF), but sparse suite still
   loses (26.9% vs 32.6%/34.8%). LLM rerank adds value only where user-side
   text context exists; on the full distribution the domain-sparsity verdict
   stands. `investigations/rerank_diagnose_{dense/itemmem,itemmem}/`.
   Report:
   `docs/investigations/amazon_source_compare/REPORT.md`.
5. **Exclusion SQL timeouts — ROOT-CAUSED + FIXED 2026-11-25**
   (`8851c6f`): exclusion requests have no positive category constraint,
   so the planner wrote raw LookupTool SQL with correlated
   `NOT EXISTS (item_categories)` anti-joins — 32/40 timeouts (avail
   arms), 12/40 (distill exp_4), same failure on ANY access path
   (materialized items didn't help; it's query shape, not the view).
   FilterTool had `exclude_item_ids` but no category-exclusion filter
   (prompt even said "there is no category-exclusion filter"). Added
   `exclude_categories_any`/`exclude_categories_all` to FILTER_KEYS +
   compile_filters (uncorrelated `NOT IN` subquery — same rewrite
   categories_any already uses after the 20–40s EXISTS lesson) +
   planner/spec-prompt guidance. 177 sql + 401 agent/corpus tests pass.
   **VALIDATED accidentally by `combined/exp_1`**: all 40 exclusion plans
   used the new filter, task_success 0.975 (best arm ever), tool_err
   0.03 — the timeout collapse is gone. Single-run caveat noted above.
6. Standing: embedding-model decision (demo/VI only), F7/Q23 protocol
   (snapshot/no_filter sensitivity, larger eval set for decision-critical
   changes), optional scorer refit, embedding-based category completion
   (parked — prior A/B negative, F3 check shows uncategorized items reach
   recommendations at baseline rate).
   Title ad-stuffing cleaning — DECIDED SKIP (2026-11-27): promo-badge
   tokens only 0.03% of titles; safely-cleanable promo-only fraction <1%
   with high collateral risk on spec/compat titles (New Vegas, iPad Pro
   2020); revisit only if retrieval A/B shows title noise hurting.
7. **Metric protocol direction (decided 2026-11-27, IMPLEMENTED 2026-11-28)**:
   full-catalog stays the honesty anchor; category pools are diagnostics, not
   primary. DONE: (a) `category_history_coarse` + new `category_query_implied`
   are now the DEFAULT `agent_eval.protocol_metrics` (non-oracle modes only;
   oracle modes stay overlay-gated); (b) query-implied pools implemented —
   pool = union of request/trajectory-implied categories (request.category,
   seed_item deepest cat, FilterTool/SearchTool categories_any/all args —
   never exclude_*, never targets) ∪ user's history main category, with
   `members_for_category` any-row item_categories matching (FilterTool
   semantics, not deepest-row) and history→domain→full fallback chain.
   Offline coverage on campaign_005 exp_5 requests (196 targets):
   history_coarse 55/196 (28.1%) vs query_implied 56/196 (28.6%) — marginal
   gain from request fields alone (cold_text already 100% via history;
   trajectory FilterTool cats in agent_eval runs are the richer source).
   Pool semantics differ where it matters: cold_text pools = the request's
   own category (deployable constraint), not the user's majority cat.
   Oracle modes (`category_coarse`, `category_fine_min100`) stay
   diagnostic-only — pools built from the target's own category leak the
   answer. Wiring: `run_agent_eval._soft_protocol_metrics` +
   `protocols/context.select_pool(implied_cats=)` + `protocol_eval` case
   fields (category, seed_item_id), verified live on exp_5 requests.

## 7. Dropped / deferred / not-useful inventory

Everything evaluated-and-rejected or deliberately parked, in one place —
for the thesis "what we tried and why it doesn't work" section. Detail +
evidence per item in §3 ledger and §6.

### 7.1 Measured negative — do NOT re-run without new evidence

| direction | why it fails | evidence |
|---|---|---|
| **Doc enrichment** (features/description/review-text → embeddings) | dense dilution Δsim −0.03…−0.06; only ~10–20% targets improve | `semantic_enrichment_probe*.json` |
| **Doc enrichment → FTS/BM25** | `features` in FTS5: recall@200 .639→.529 (bench_en); long bullets dilute bm25 | `investigations/lexical_probe/` |
| **Review-text enrichment** | 5.2% new signal cold_text; personalized/similar "hits" are boilerplate junk tokens | `review_text_probe.json` |
| **F5 inferred categories** (embedding-kNN labels → FilterTool) | guessed cats pollute filter pools; negative both variants | ledger §3 |
| **F3 always-category prompt** | task_success 0.589 vs 0.679; helps spec_precision but hurts `similar` | ledger §3 |
| **Learned scorer** (`mode: learned`) | offline rescue doesn't capture live whole-list cost | ledger §3 |
| **HybridScorer w=4.0** | mixed — task_success up but target_reachable down | ledger §3 |
| **MultiSignalReranker / LTR** (`train_ltr_reranker.py`) | same family — fails live A/B | `tools/scoring/` |
| **Union candidate pools** | mechanism works, zero recall gain — pooling can't create recall | ledger §3 |
| **CF substitution** (ItemKNN/BPR-MF/popularity as agent ranker) | popularity r@10 0.0077 ceiling; agent path adds nothing | F10 baselines |
| **VI→EN query translator (planner path)** | planner queries already ~96% English; neutral | VI audit |
| **Planner query replay / bigger budget** | 5/464 request-runs gain targets — not the bottleneck | ledger §3 |
| **LLM rerank stage** | loses to itemknn/popularity on 1160 sampled pools AND noise-level (20W/18L) on real descriptive trajectories; +$0.025/req | `rerank_eval/exp_001`, `rerank_descriptive/exp_1` + `investigations/rerank_diagnose_{v2,listwise,profile}/` (3 interface variants, all lose) + `rerank_diagnose_dense/` (dense slice: deficit halves but CF improves equally) + `listwise_itemmem` (candidate-side itemknn text: WINS dense personalized 76.6% vs ~61%, still loses sparse 26.9% vs ~33%) |
| **user_history_context** | personalized recall@10 0.013→0, zero discordant wins anywhere; plan-first planner can't use raw titles | `user_history/exp_5` vs `v3_baseline/exp_1` |
| **Dense retrieval leg (runtime)** | hybrid/dense did not beat BM25 (recall@100 warm 0.008 vs 0.010) → kept opt-in OFF | `candidate_recall/exp_002` |
| **Title ad-stuffing cleaning** | promo tokens 0.03% of titles; <1% safely-cleanable; high collateral risk | DECIDED SKIP §6.4 |

### 7.2 Shipped-but-flagged-OFF (available, unproven alone)

| item | state |
|---|---|
| `agent.rerank_stage` | OFF — negative on both evals (§6.4); dense-history slice halves the deficit but CF improves equally (`rerank_diagnose_dense`); code retained for reproducibility |
| `agent.soft_filter` + `relax_on_empty` | **A/B'd + replicated 2026-02 — NEGATIVE, stays OFF** (`soft_filter/exp_{1,2}` identical config, repair ON, reflect OFF): descriptive task_success 0.648 / **0.551** vs `spec_repair/exp_2` baseline 0.587 — replication fell *below* baseline; invented_ids 4.6%/9.7% (later traced to `user_id:"unknown"` sentinels — metric false-positive, fixed in `dc83de0`), n_steps +~1. exp_1's +6.1pp was noise. No kind regression either arm |
| `agent_eval.user_history_context` | OFF — negative (§6.2) |
| `agent_eval.spec_category_repair` | **ON (default flipped)** — A/B on corrected descriptive queries (n=196 descriptive, 348 reqs/arm): task_success 0.480→0.587 (+10.7pp), spec `category_unverified` 107→2, ask_user 9.7%→3.1%, FilterTool category-not-found ~40→14, SQL timeouts 19→2; no kind regression (exclusion 1.00, similar 0.85, unanswerable 1.00 both arms). Residual descriptive failures now dominated by FilterTool timeouts + LookupTool bad_reference cascades, not spec layer. Runs: `spec_repair/exp_{1,2}` |
| `multi_turn` eval | disabled in all arms |
| dense retrieval (`dense_retrieval.yaml`) | opt-in, OFF at runtime |
| VI translator (`vi_translate_llm`) | demo-path only |
| oracle pool modes (`category_coarse`, `category_fine_min100`) | diagnostic-only by design — leak the answer if used as metrics |

### 7.3 Deferred / parked (not rejected — awaiting reason to revisit)

- **Scorer refit** — optional; baseline scorer still best measured.
- **Embedding-based category completion** for uncategorized tail —
  parked: prior A/B negative + F3 check shows uncategorized items reach
  recommendations at baseline rate.
- **`verified_purchase`/`helpful_vote` review fields** — dropped at
  stage 1; speculative usefulness, never probed for signal.
- **Embedding-model decision** — demo/VI path only; all-MiniLM vs
  bge-m3 already probed (bge-m3 no better on enrichment retest).
- **F7/Q23 protocol sensitivity** — snapshot/no_filter ablations +
  larger eval set for decision-critical changes; not blocking.
- **§6.7 residual** — `category_query_implied` coverage gain was
  marginal offline (28.6% vs 28.1%); richer signal expected from
  trajectory FilterTool cats in real runs. Oracle modes stay gated.
- **`cleanup/unused-agent-arms` branch** — merge/delete decision pending.
- **exp_4 silent crash** (~95%, empty stderr) — unexplained; superseded
  by v3 re-run; worth a note if it recurs.
- **Commit/PR scope (Q21/Q22)** — WIP commits now landed through
  `261e6ab`; `stash@{0}` untouched per constraint; final PR/merge is a
  user decision (branches are never pushed/merged by agents).
- **reflect_rounds>0** — RESOLVED 2026-02, biggest single win of the
  investigation: `reflect_rounds/exp_1` (reflect=1, repair ON, same 348-req
  suite) vs `spec_repair/exp_2` (reflect=0): **descriptive task_success
  0.837 vs 0.587 (+25pp)**, answer_status_ok 0.867 vs 0.643; reflection
  triggered on 64/196 descriptive + 6/40 similar requests; discordant
  analysis shows error-cascade→empty-rec cases converting to clean
  successes. No kind regression (exclusion/unanswerable 1.00, similar
  0.875 vs 0.850). NOTE: `agent.yaml` default was already
  `reflect_rounds: 1` — every prior eval arm had explicitly disabled it;
  current default stack = repair ON + reflect ON ≈ 0.837 descriptive.
- **planner temperature sensitivity** — RESOLVED 2026-02:
  `temp_sweep/exp_1` (planner temp 0.7, otherwise identical to
  reflect_rounds/exp_1 stack) vs reflect_rounds/exp_1 (temp 0):
  descriptive task_success **0.806 vs 0.837** (−3.1pp, within ~5pp noise
  on n=196); similar improved 0.85→0.95, invented_ids 2.0%,
  reflections 32.7% of descriptive. Determinism at temp 0 is NOT
  load-bearing for the reflect/repair wins — sampling noise costs ~3pp.
- **planner_memory / LLM composer / multi_turn** — CORRECTION 2026-02:
  these WERE evaluated in `campaigns/campaign_001` (2026-11-10, git
  880bf5c5 — pre-v3 corpus, pre-distill_spec, pre-corrected queries,
  small kind set). Verdicts there: planner_memory ≈ planner (no gain);
  inference.mode=llm ≈ template (unanswerable fixed by reflect, exclusion
  slightly worse); multi_turn mechanics work (turn_success ~1.0). Old
  stack differs enough that directional re-validation on the current
  stack is optional, not required.
- **descriptive_queries index-space bug** — FIXED 2026-02: stale pre-v3
  `item_idx` silently corrupted all descriptive targets; rebuilt via
  `investigations/retrieval_benchmark/rebuild_descriptive_queries.py`
  (stable Domain::ASIN keying); clean re-run COMPLETE via spec_repair
  arms (first target-aware descriptive metrics: task_success 0.480/0.587).
- **End-of-run MemoryError** — `run_agent_eval.py:1285 mapping_hash(user2id)`
  sorts 17.76M users in RAM after scoring; crashes when ≥2 eval processes
  hold corpora concurrently (seen on both spec_repair arms at completion —
  trajectories + stdout summary intact, only final artifact write lost).
  Workaround: run evals sequentially near completion, or stream/hash
  user2id lazily. Also: `--resume` is invalidated by ANY source change —
  `_source_fingerprint()` hashes all of package/+scripts/+configs.
- **`constrained` kind coverage hole** — RESOLVED + MEASURED 2026-02:
  price was NULL-masked with the behavioral aggregates, but it is
  merchant-catalog metadata (same class as title/store, already shown
  unverified) with no causal reconstruction; only `average_rating`/
  `rating_number` genuinely leak future interactions. New `price_visible`
  policy masks just those two (causal `item_popularity`/`item_rating`
  proxies still apply). First-ever constrained arm `price_visible/exp_1`
  (n=40, repair OFF snapshot): **task_success 0.925,
  constraint_satisfaction 0.925** — the agent handles `price_max`
  correctly when the field exists. Caveat: descriptive read 0.423 on this
  arm (repair OFF, pre-flip config) vs 0.480 same-config baseline —
  within run noise but worth watching whether visible price perturbs
  FilterTool ordering. InteRecAgent precedent: price is an ordinary
  queryable catalog column there — their eval has no temporal protocol
  so leakage never arose.

### 7.4 The one-line summary

> Every mechanism that could plausibly close the retrieve/rank gap has
> been built and measured; the survivors are prompt-level fixes
> (distill_spec, availability_dates, exclusion filters, clarify
> precedence). Everything else is either negative (§7.1) or parked
> pending new evidence (§7.3) — none are blockers for the thesis.

## 8. Conventions & constraints

- Work on separate branches; **NO push, NO merge**. Code under `src/`.
- GitNexus `impact` before editing existing symbols; `detect_changes` before
  committing; `risk: UNKNOWN` = unresolved → confirm by text search.
- Every claim needs `file:line`/command evidence; uncertain → "chưa xác
  minh". No secrets in reports/artifacts.
- `summarize` crashes on non-scalar metric values; new `spec_`-prefixed
  metrics are registered in `evaluation/reporting/_adapter.py`
  `_DYNAMIC_PREFIXES`.
- Metric noise floor: n=152 requests → treat <~5pp as noise; measured
  run-to-run ~10–15pp on n=20–40 kinds.
- Overlay chains: `CONFIG_OVERLAY_PATH` = profile overlay FIRST, then
  experiment overlay (experiment wins).

## 9. Evidence index

| what | path |
|---|---|
| Consolidated investigation report | `docs/investigations/INVESTIGATION_REPORT.md` |
| Per-question JSONs + probe scripts | `investigations/q*.json`, `investigations/q*.py`, `investigations/eq*.json` |
| Bottleneck analysis (detailed, code-verified) | `docs/investigations/RETRIEVAL_RANKING_BOTTLENECK.md` |
| Open-questions log (Q1–Q23 detail) | `docs/investigations/BOTTLENECK_OPEN_QUESTIONS.md` |
| VI retrieval audit | `docs/investigations/vi_retrieval/REPORT.md` |
| Direct retrieval benchmark | `docs/investigations/retrieval_benchmark/REPORT.md` |
| Request-content analysis | `docs/investigations/request_content_analysis.md` |
| Source-vs-pipeline field audit | `docs/investigations/amazon_source_compare/REPORT.md` |
| Distill infra audit | `docs/investigations/distill_infra_audit/REPORT.md` |
| Distill phases 0.5/1 (A–E + summary) | `docs/investigations/distill_phase05_1/` |
| Distill phase 2 (spec_* backfill, 7 arms) | `docs/investigations/distill_phase2/REPORT.md` |
| Spec benchmark phases 3+4 | `docs/investigations/spec_benchmark/{REPORT,PHASE4}.md` |
| Distill phase 5 (live A/B) | `docs/investigations/distill_phase5/REPORT.md` |
| Spec package | `package/evaluation/spec/` (26+ tests) |
| Extractor + injection | `package/agents/distill.py`, `PlanExecutor(spec_extractor=)` |
| Eval artifacts | `experiments/agent_eval/{prompt_fix,distill_spec,filter_ab,learned_scorer,hybrid_scorer,union_ab,descriptive_kind,v3_baseline,user_history,rerank_descriptive}/` |
| **Repo guide (module→function map)** | `docs/REPO_GUIDE.md` |
| **Evaluation report (thesis eval chapter)** | `docs/investigations/EVALUATION_REPORT.md` |
| Rerank evals | `experiments/rerank_eval/exp_001/`, `experiments/agent_eval/rerank_descriptive/exp_1/` |
| Sampled-pool eval | `experiments/candidate_recall/exp_004/` |
| Paper survey (35 frameworks) | `cloned_repos/investigations/framework_review/REPORT.md` |
| User-history density vs InstructRec/MemRec | `investigations/user_history_density/REPORT.md` + `stats.json` |
| LLM-rerank failure diagnosis (3 variants) | `investigations/rerank_diagnose_v2/`, `rerank_diagnose_listwise/`, `rerank_diagnose_profile/` + `scripts/evaluation/rerank_diagnose.py` |
| Dense-history rerank control slice | `investigations/rerank_diagnose_dense/` (64 dense cases, 3 rankers) |
| Descriptive-kind failure autopsy | `investigations/descriptive_autopsy/` (51 failures staged; spec-layer root cause) |
| Descriptive target corruption fix | `investigations/retrieval_benchmark/rebuild_descriptive_queries.py` + `descriptive_queries.STALE_pre_v3.jsonl` |
| **Mechanism-level deep dives (thesis)** | `docs/investigations/EVALUATION_DEEP_DIVES.md` |
