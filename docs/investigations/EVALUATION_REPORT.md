# Evaluation Report — Agentic RAG for Recommender Systems

> **Purpose:** consolidated evaluation chapter evidence. Every number cites
> its artifact (`experiments/.../metrics.json` or `investigations/*.json`).
> Companion docs: `docs/BOTTLENECK.md` (running ledger),
> `docs/REPO_GUIDE.md` (system map),
> `docs/investigations/EVALUATION_DEEP_DIVES.md` (mechanism-level findings:
> rerank failure modes, descriptive autopsy, history-density comparison,
> data-quality incident, spec-repair + reflection resolution),
> `cloned_repos/investigations/framework_review/REPORT.md` (paper survey).
> Generated 2026-11-28, updated 2026-11-29, corpus v3, branch `tools-building`.

---

## 1. Research question and thesis claim

**RQ:** Where does an LLM-agent recommender actually lose target items —
request understanding, retrieval, catalog eligibility, ranking, or
intrinsic task difficulty?

**Claim tested:** the bottleneck is *request specification* (category-level
requests vs item-level targets), not retrieval mechanics or ranking. Every
alternative direction was implemented and measured; all closed.

**System under eval:** Type-2 planner agent — gpt-5.5 planner emits
structured plans; 7 tools (Lookup/Filter/SoftFilter/Search/Similar/
Rank/Memory); template answer composer; causal data protocols throughout.

---

## 2. Data and evaluation protocol

### 2.1 Corpus (v3, current)

| property | value |
|---|---|
| domains | Video_Games, Toys_and_Games, Electronics (Amazon Reviews 2023) |
| merged interactions | ~64M → train 48.77M / val 7.79M / test 7.51M |
| catalog | **2,637,776 items** |
| stage-1 filter | `only_verified_purchase: true` (verified reviews only) |
| temporal protocol | `temporal_train_core`: train < validation < test by timestamp |
| corpus store | SQLite ~4.5GB, schema v3; FTS5 cols = title, store, brand, main_category, categories |
| availability | `item_availability.parquet` (1.85M parsed "Date First Available") grants causal visibility earlier than `first_seen_ts` proxy |

### 2.2 Causality / leakage controls

- Visible universe at eval time `as_of`: `first_seen_ts <= as_of` **or**
  availability date ≤ `as_of` (`apply_metadata_policy`).
- Popularity, user histories, ItemKNN, splits all fit on **train split
  only** — no validation/test signal anywhere upstream.
- `data/leakage/` guards run in pipeline + eval: temporal order,
  no-duplicate-across-splits, fit⊆core, profile snapshot.
- Manifests verify config+code hashes per stage; `load_audit_profile`
  pins historical config snapshot.
- **Honest caveat:** `first_seen_ts` is a proxy → *under*-visibility bias
  only (hides items actually available), conservative direction.

### 2.3 Request kinds (238 requests on v3 validation)

| kind | n | description |
|---|---|---|
| personalized | 40 | next-item for user with history |
| similar | 40 | items similar to seed item |
| cold_text | 20 | category-level text query, cold user |
| exclusion | 40 | "everything except X" |
| descriptive | 86 | LLM-written VI item descriptions (oracle-derived text) |
| ambiguous | 6 | intentionally vague → should clarify |
| unanswerable | 6 | impossible → should refuse/clarify |

Segments warm/sparse/cold by history size. Descriptive queries live in
`investigations/retrieval_benchmark/descriptive_queries.jsonl`.

### 2.4 Metrics

- **task_success** — did the agent behave correctly (right tools,
  constraints, sensible list). Primary behavioral metric.
- **spec_*** — Spec v1 slot-F1 (category/exclusion/price extraction vs
  gold spec) — measures request understanding directly.
- **hit_rate/precision/recall/ndcg/map @10** — did recommended items
  contain the held-out target(s).
- **protocol pool metrics** (`category_history_coarse`,
  `category_query_implied`) — recall/hit restricted to deployable
  candidate pools + `targets_in_pool` coverage. Non-oracle only;
  oracle modes diagnostic.
- **answer_status_*** — ok / ask_user / tool_error / no_result /
  fallback; `answer_grounded` (claims ⊆ selected items), `invented_ids`.
- **cost/latency** — `cost_per_request` via `LLMPricing`, llm_latency,
  n_steps.

Full-catalog remains the **honesty anchor**; pool metrics give the
literature-comparable view (§7).

---

## 3. Main results — v3 baseline (`v3_baseline/exp_1`, flag-OFF best config)

`experiments/agent_eval/v3_baseline/exp_1/run_1/metrics.json`
(planner, template inference, reflect_rounds=0, seed 42,
distill_spec+availability_dates ON):

| kind | n | task_success | hit@10 | notes |
|---|---|---|---|---|
| ambiguous | 6 | **1.000** | — | clarifies correctly |
| unanswerable | 6 | **1.000** | — | refuses correctly |
| exclusion | 40 | **1.000** | 0.000 | behavior perfect; exact-target recall ~0 (expected) |
| cold_text | 20 | **0.950** | 0.100 | spec-driven retrieval works |
| similar | 40 | **0.850** | 0.000 | task-level success high |
| descriptive | 86 | **0.407** | 0.000 | hardest kind — see §5 |
| personalized | 40 | n/a | 0.013 recall | rec-kind: measured by hit metrics |

Pool-metric coverage (`targets_in_pool`): cold_text 0.75,
exclusion 0.467, personalized 0.525, similar 0.425–0.45,
descriptive 0.279.

> **⚠ Data-quality correction (post-hoc, RESOLVED):** all descriptive-kind
> *target-based* numbers in this report — `hit@10`, `targets_in_pool`,
> oracle retrieval rates, and the hit-rate columns in §6.1 — were measured
> against a **stale item_idx space** (pre-v3 `item2id`); the held-out
> "targets" pointed at unrelated items. Process-level `task_success`
> (0.407) remains valid. Fixed via
> `investigations/retrieval_benchmark/rebuild_descriptive_queries.py`
> (stable `Domain::ASIN` keying) — clean re-run COMPLETE, see §5 rows
> 19–21 and `EVALUATION_DEEP_DIVES.md` §4.

**Clean descriptive progression (corrected queries, n=196 descriptive,
348 requests/arm, repair/reflect per row):**

| arm | descriptive task_success | notes |
|---|---:|---|
| spec_repair/exp_1 (repair OFF, reflect OFF) | 0.480 | first target-aware baseline |
| spec_repair/exp_2 (repair ON, reflect OFF) | 0.587 | +10.7pp from category repair |
| **reflect_rounds/exp_1 (repair ON, reflect ON)** | **0.837** | +25pp — current default stack |
| soft_filter/exp_1 (repair ON, reflect OFF, soft_filter ON) | 0.648 | replication below baseline — noise |
| soft_filter/exp_2 (identical replication) | 0.551 | confirms OFF |
| price_visible/exp_1 (repair OFF snapshot, reflect OFF) | 0.423 | non-causal policy arm; constrained kind added |
| temp_sweep/exp_1 (temp 0.7, repair ON, reflect ON) | 0.806 | vs 0.837 @ temp 0 — within noise |

**Interpretation:** the agent *behaves* correctly almost everywhere
(task_success ≥0.85 on 5/7 kinds). Exact-target hits remain rare —
consistent with §4 diagnosis, not a behavior failure.

---

## 4. Bottleneck diagnosis (the funnel)

From `docs/BOTTLENECK.md` + `target_presence`/`pool_stage` probes:

```
348 requests (campaign_005 exp_5, v2 corpus — same structure on v3)
  → 72.5% of targets die at RETRIEVE  (never become candidates)
  → ~17% die at POOL               (temporal-hidden; improved by availability_dates)
  → ~0% reach RANK_INPUT           for missed targets
```

Key structural findings:

1. **Request specification gap** — requests are category-level
   ("find products in Baby Floats") while targets are item-level.
   Even faithful VI→EN translation leaves ~13% token overlap.
   Descriptive LLM-written queries reach r@10≈0.18 vs ≈0.000 for
   campaign text under identical retrieval — the gap is *query content*,
   not machinery.
2. **Planner never sees item text** — plan-first single-shot; ~125/191
   missed descriptive plans skip RankTool entirely (raw popularity
   order); 95.8% of missed targets never appear in ANY tool output.
   ⇒ No document-enrichment variant can reach the planner.
3. **Intrinsic unpredictability** — popularity r@10 = 0.0077 on
   next-item prediction (50k val users); the task has a hard entropy
   floor. Low hit rates on rec kinds measure *task difficulty*, not
   agent brokenness.

---

## 5. Experiment ledger — every arm measured

Full detail: `docs/BOTTLENECK.md` §3/§6. Condensed (all vs best-config
baseline unless noted):

| # | intervention | verdict |
|---|---|---|
| 1 | F3 always-category FilterTool prompt | **negative** task_success (0.589 vs 0.679) though spec_precision +0.335 — filter helps where it applies, hurts `similar` |
| 2 | F5 inferred categories (embedding kNN) | **negative** both variants — guessed cats pollute filter pools |
| 3 | Learned scorer (`mode: learned`) | **negative** — offline rescue ≠ live quality |
| 4 | HybridScorer w=4.0 | **mixed** — task_success up, target_reachable down; baseline kept |
| 5 | Union candidate pools | works, **zero recall gain** — pooling can't create recall |
| 6 | ItemKNN / BPR-MF / popularity baselines | popularity r@10 0.0077 > itemknn 0.0055 > bpr 0.0054 — **CF track closed** |
| 7 | Planner query replay (budget 500) | not the bottleneck — 5/464 request-runs gain targets |
| 8 | VI retrieval audit + translation | planner queries ~96% English already; VI is demo-path concern |
| 9 | FilterTool SQL fix (EXISTS→IN-subquery) | **fixed** — 38.6s timeouts → 0.37s |
| 10 | Q18 causal popularity (rating_number→train count) | **fixed** — was NULL-masking best signal |
| 11 | distill_spec (LLM spec extraction → planner prompt) | **POSITIVE — SHIPPED ON** — cold_text 0.15→1.00; unanswerable held 1.00 |
| 12 | availability_dates (`Date First Available`) | **POSITIVE — SHIPPED ON** — cold_text +35pp, personalized +30pp; exclusion −7.5pp proven sampling confound |
| 13 | Exclusion `exclude_categories` filters + prompt fix | **POSITIVE — SHIPPED** — exclusion task_success → 1.000 (v3), timeouts gone |
| 14 | Prompt v3 (clarify precedence) | **POSITIVE — SHIPPED** — descriptive-kind best arm exp_5 |
| 15 | Doc enrichment: features/description/review-text into embeddings | **negative all channels** — dense dilution (Δsim −0.03…−0.06), bm25 recall@200 .639→.529, ~1–2% new query-token signal |
| 16 | Title ad-stuffing cleaning | **skipped** — promo tokens 0.03% of titles, high collateral risk |
| 17 | **LLM rerank stage** (gpt-5.5 over real candidates) | **NEGATIVE ×2** — see §6 |
| 18 | **user_history_context** (fit-split titles → planner prompt) | **NEGATIVE** — see §6 |
| 19 | **spec_category_repair** (2nd-pass LLM category repair) | **POSITIVE — SHIPPED ON** — descriptive 0.480→0.587, unverified 107→2, clarify 9.7%→3.1% (`spec_repair/exp_{1,2}`) |
| 20 | **reflect_rounds=1** (planner self-correction) | **POSITIVE — DEFAULT ON** — descriptive 0.587→0.837 (+25pp); was default in agent.yaml but disabled by every eval overlay — historical numbers understated shipped config (`reflect_rounds/exp_1`) |
| 21 | **price_visible metadata policy** | **POSITIVE — coverage fix** — unblocks `constrained` kind (was dead code: price NULL-masked); n=40 task_success/constraint_satisfaction **0.925**; labeled non-causal (`price_visible/exp_1`) |
| 22 | **soft_filter + relax_on_empty** (isolated, ×2 runs) | **NEGATIVE — stays OFF** — descriptive 0.648 / 0.551 vs 0.587 baseline; replication below baseline, invented_ids inflated by `user_id` sentinel false-positives (fixed `dc83de0`), n_steps +~1 (`soft_filter/exp_{1,2}`) |
| 23 | **listwise_itemmem rerank** (candidate-side itemknn text) | **mechanism understood, stays OFF** — wins dense personalized 76.6% vs ~61% (first LLM>CF result) but loses sparse 26.9% vs ~33%; rerank adds value only where user context exists |
| 24 | **planner temperature 0.7** (vs 0.0, same stack) | **neutral** — descriptive 0.806 vs 0.837 (−3.1pp, within noise); determinism not load-bearing for reflect/repair wins (`temp_sweep/exp_1`) |

Shipped configuration = rows 11–14 + 19 + 20 ON (reflect_rounds was
already the agent.yaml default); row 21 is an eval-policy variant, not a
runtime flag; everything else OFF/default.

---

## 6. The two closing experiments (2026-11-28)

### 6.1 LLM rerank stage — negative under both protocols

Implementation (`a695964`): kind-gated LLM reranker over real retrieved
candidates (cap 50, gpt-5.5, sees title/brand/store/category/price/
rating/features≤200ch + prior_score) + SoftFilterTool + relax_on_empty.

**Eval A — sampled-pool floor check** (`experiments/rerank_eval/exp_001`,
gpt-5.5, 1160 pools, 11.5M tokens, v3 corpus):

| pool spec | llm_rerank HR@1 | itemknn | popularity |
|---|---|---|---|
| pool10_uniform | 0.285 | **0.349** | 0.332 |
| pool20_uniform | 0.172 | **0.211** | 0.207 |
| pool100_uniform | 0.047 | **0.086** | 0.073 |
| pool10_catneg | 0.319 | **0.358** | 0.336 |
| pool100_catneg | 0.056 | 0.047 | 0.035 |

HR@10 pool100_uniform: llm 0.306 vs itemknn 0.409, popularity 0.388.
Diagnosis: next-item pools give the LLM no query signal and none of the
CF behavioral data that wins this task.

**Eval B — production-path A/B** (`rerank_descriptive/exp_1`, same 86
descriptive requests as baseline subset, v3):

| metric | baseline | rerank ON |
|---|---|---|
| task_success | 0.349 | 0.372 (discordant **20W/18L**, p≈0.87) |
| hit_rate@10 | 3 hits | 0 *(corrupted targets — see §3 note)* |
| n_steps | 0.99 | 1.28 (+rerank step) |
| cost/request | — | +~$0.025 |

**Verdict:** no measurable benefit even on descriptive (its home turf).
`agent.rerank_stage.enabled` stays **OFF**; reported as negative result.

### 6.2 user_history_context — negative

`user_history/exp_5` vs `v3_baseline/exp_1` (238 req, identical
otherwise; 190/226 users received history injection):

- personalized: hit/recall@10 **0.013→0.000**, answer_ok −1, **zero
  discordant wins on any kind**
- similar: flat (task_success 0.85 both)
- Mechanism: plan-first single-shot planner cannot act on raw history
  titles — consistent with the "planner never sees item text" finding.

`agent_eval.user_history_context` stays **OFF**.

### 6.3 Rerank mechanism autopsy (2026-02, closes the chapter)

Four interface variants on identical pools + a dense-history control +
candidate-side item memory — full detail in `EVALUATION_DEEP_DIVES.md` §1:

| variant | sparse top10 | dense top10 | note |
|---|---:|---:|---|
| pointwise (production) | 29.2% | — | spearman(llm,prior) = −0.45 |
| listwise | 24.7% | 51.3% | forced ranking, seed→title, prior reframed |
| listwise+profile | — | 44.8% | memrec-style stats — hurts (vacuous on sparse: 4/48 cases ≥5 hist) |
| **listwise_itemmem** | 26.9% | **64.5%** | `also_bought=` itemknn neighbor titles — **beats CF on dense personalized (76.6% vs ~61%)**, loses elsewhere |

Baselines on the same pools: itemknn 60.5%/32.6%, popularity 62.5%/34.8%
(dense/sparse). Verdict: LLM rerank is a **signal-availability** problem,
not a ranking-quality problem — it wins exactly where user-side text
context exists. `rerank_stage` stays OFF.

### 6.4 History-density vs published benchmarks

`investigations/user_history_density/`: our median causal history = **1**
(mean 2.5, p99=18; 3.4% ≥10) vs InstructRec-Books avg **28.2** (users
filtered ≥5 actions). Even under the same filter our dense tail (mean
9.5) is ~3× thinner. Memory/profile methods are structurally starved in
occasional-purchase catalogs — explains every user-side negative (§6.1–6.2,
listwise_profile) before the experiments ran.

---

## 7. Literature-comparable pooled evaluation

Papers almost universally report top-k on **candidate pools** (10–100),
never full catalog. Our protocols mirror this while adding honesty:

| protocol | pool construction | oracle? |
|---|---|---|
| `full_catalog` | all visible items | — (honesty anchor) |
| `category_history_coarse` | user's history main category | no |
| `category_query_implied` | request/trajectory-implied cats ∪ history | no (DEFAULT) |
| `category_coarse`/`category_fine_min100` | target's own category | **yes — diagnostic only** |
| sampled pools (exp_004/rerank_eval) | 1 target + uniform/catneg/popneg negatives, seeds 0–1 | no |

Coverage on 196 targets: history_coarse 28.1%, query_implied 28.6%
in-pool — reported with `targets_in_pool` so pool metrics are never
read as full-catalog claims.

### vs published agents (framework_review survey)

| system | dataset/domain | catalog | user-history density | protocol | headline | vs trained baseline |
|---|---|---|---|---|---|---|
| RecMind | Amazon **Beauty** | ~22k | dense (filtered ≥5) | pool 100 | HR@10 0.156, NDCG@10 0.106 | **loses** to P5 0.216 |
| ItemRAG/MemRec/AgentCF++ | Amazon Books/Games/Movies/Yelp | small slices | **avg ~28 hist items** | pool 10 | HR/NDCG@k mid-range | mixed vs SASRec etc. |
| InteRecAgent | Amazon Beauty/Games, Steam, Reddit | small | n/a (session-based) | retrieval R@5 **full catalog** + pool-20 rank | — | beats MF baselines on retrieval task |
| **ours — llm_rerank** | Amazon **multi-domain** (Video_Games, Toys_and_Games, Electronics) | **2.64M** | **median 1 hist item** | pool 10–100 | HR@10 0.306 (pool100) | **loses** to itemknn/popularity |
| **ours — agent (task_success)** | same | same | same | full catalog | 0.85–1.00 on 5/7 kinds (0.837 descriptive on current stack) | n/a — behavioral metric |

**Domain-mismatch caveat (thesis-critical):** every published agent
number above comes from **review-heavy single-domain catalogs**
(Beauty/Books/Games/MovieTV/Yelp) where users accumulate dozens of
interactions — the precondition memory/profile methods need. Our corpus
is an **occasional-purchase multi-domain catalog** (TVs, consoles,
toys) where median history = 1 by domain nature (§6.4). Two consequences:

1. Their positive memory results are **not reproducible here by
   construction** — not a method failure, an absent precondition.
2. Conversely our full-catalog, temporal-split, verified-purchase-only,
   cold-start-inclusive protocol is *stricter* than anything published —
   comparability runs both directions and we say so explicitly rather
   than cherry-picking the flattering axis.

InteRecAgent additionally illustrates the other extreme: no temporal
protocol at all (static snapshot, SQL over unmasked price/`visited_num`),
which is why constraint handling was measurable for them and dead code
for us until `price_visible` (§5 row 21).

**Full domain-selection rationale + per-paper domain matrix:** see
`docs/investigations/DOMAIN_SELECTION.md` (thesis appendix) — why the
merge mimics real e-commerce, the 20.25% cross-domain user overlap that
justifies these 3 domains, and the complete literature domain table.

**Conclusion:** on the shared pooled protocol our LLM component behaves
like every published LLM agent — below the CF floor. No paper reports
full-catalog next-item on a 2.6M catalog; our full-catalog numbers are
not comparable by construction, which is why we report *both* protocols.

---

## 8. Threats to validity / limitations (thesis-ready)

1. **Request–target granularity mismatch** is the dominant threat —
   mitigated by descriptive-kind oracle queries (upper bound on query
   quality) and spec_* metrics (isolates understanding from retrieval).
2. **Intrinsic entropy floor** — rec-kind hit rates can't distinguish
   "agent wrong" from "task impossible"; task_success is the honest
   behavioral metric there.
3. **Single LLM** (gpt-5.5) — results may not transfer across model
   generations; temperature 0, single seed per arm; run-to-run noise
   ~10–15pp on small kinds (n=20–40) → <5pp treated as noise.
4. **VI→EN asymmetry** — eval requests are VI; planner queries ~96%
   English already; demo-path VI stack is separate.
5. **Pool-protocol coverage** — category pools cover only ~28% of
   targets; always reported with `targets_in_pool`.
6. **Corpus versioning** — all headline numbers are v3 (verified-
   purchase stage-1); pre-v3 campaign_005 numbers kept for archaeology
   only.
7. **exp_4 crash** — user_history first attempt died ~95%; the v3 re-run
   supersedes it (crash itself unexplained — silent process death,
   empty stderr; noted as engineering caveat, not a result). Related
   infra fragility observed 2026-02: end-of-run `MemoryError` in
   `mapping_hash(user2id)` (17.76M-user sort) when ≥2 eval processes hold
   corpora concurrently — trajectories + summaries survive; and hard
   0xC0000005 crashes under triple concurrent corpus loads.
8. **price_visible is labeled non-causal** — snapshot price drift over the
   val+test window is the accepted approximation; `rating_number`/
   `average_rating` remain masked behind causal fit-split proxies. The
   `constrained` kind exists only under this policy — causal arms cannot
   generate it by design.
9. **campaign_001 cells are old-stack** — planner_memory / LLM composer /
   multi_turn were evaluated 2026-11-10 pre-v3/pre-distill_spec; verdicts
   recorded in BOTTLENECK §7.3 as directional, not headline.
10. **reflect_rounds discovery** — `agent.yaml` defaulted it ON while
    every eval overlay disabled it; all pre-2026-02 numbers measured a
    degraded config. Current-stack descriptive = 0.837, not the 0.48–0.59
    earlier rows suggest.

---

## 9. Reproducibility

- Best-config baseline:
  `CONFIG_OVERLAY_PATH="<abs>/configs/profiles/multi_domain.overlay.yaml;<abs>/experiments/agent_eval/v3_baseline_exp_1_overlay.yaml" PYTHONPATH=. python scripts/evaluation/run_agent_eval.py --eval-on validation`
  (env: `LLM_*`, `JEV_*` from `src/.env`; absolute overlay paths —
  relative paths recurse in `_overlay_paths`).
- Pool eval:
  `PYTHONPATH=. python scripts/evaluation/rerank_pool_eval.py --requests <requests.jsonl> --model gpt-5.5 --candidate-cap 100 --features-chars 200 --workers 8`
- Pipeline rebuild: `python scripts/data_pipeline/run_pipeline.py --stages all --force`
- Key commits: `f41a6de` (FTS/embedding v3), `a695964` (rerank+soft
  filter), `36e84fd`+`51a786f` (manifest snapshots), `3285d3d`
  (protocol metrics), `4ed91e0` (rerank negative), `ea259aa` (v3 A/B),
  `7f8f8e3`/`f63d208`/`1d6c749` (price_visible policy),
  `82c7442` (spec_repair + reflect_rounds results).
- Every run dir contains `config.yaml` + `metrics.json` + `report.md`;
  manifests chain-verify before each eval.

---

## 10. Bottom line for the thesis

> The bottleneck in agentic recommendation on a real-scale catalog is
> **request specification**, not retrieval or ranking: 72.5% of targets
> never become candidates because category-level requests cannot identify
> item-level targets. We shipped the fixes that *do* work — spec
> distillation, availability-aware eligibility, exclusion filters,
> prompt precedence, **spec-category repair** (hallucinated catalog
> labels → verified mappings, +10.7pp descriptive) and **planner
> reflection** (self-correction on failed plans, +25pp descriptive,
> task_success 0.837 on the hardest kind) — and measured-and-closed every
> alternative (enrichment, learned rankers, CF substitution, LLM
> reranking under four interface variants, history injection, user-memory
> profiles) with two literature-comparable protocols. The remaining gap
> is intrinsic next-item entropy plus catalog-visibility ceilings, which
> we quantify honestly — and the domain itself (occasional-purchase,
> median history = 1) explains *why* memory-based methods cannot transfer
> from the review-heavy benchmarks they were built for.
