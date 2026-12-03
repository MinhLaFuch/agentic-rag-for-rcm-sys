# Evaluation Deep-Dives: Mechanism-Level Findings

**Date:** 2026-02 · **Status:** complete · **Audience:** thesis evaluation chapter
**Companion docs:** `EVALUATION_REPORT.md` (headline results), `docs/BOTTLENECK.md` (experiment ledger), `REPO_GUIDE.md`

This document consolidates four mechanism-level investigations that explain
*why* the system behaves as it does — going beyond "metric X went up/down" to
the causal layer. Together they support the central claim: **the bottleneck is
request specification and catalog coverage, not ranking; and the benchmark
population itself (occasional-purchase, cold-start-dominated) determines which
algorithm families can work at all.**

---

## 1. Why LLM reranking fails — three interface variants, one structural verdict

### 1.1 Setup

The production `LLMReranker` (pointwise 0–1 scoring, mirrors memrec's
`reranker_llm.py`) was diagnosed on 48 sampled pools (`pool100_uniform`, seed 0)
with full per-candidate detail: LLM score + rationale, itemknn `prior_score`,
real popularity (`rating_number`, fit-count), and held-out target ranks under
each ranker. Three prompt/interface variants were tested on the *same* pools:

| variant | change vs production |
|---|---|
| `pointwise` | production LLMReranker, unchanged |
| `listwise` | forced best-first `{"ranking": [...]}` output (no 0–1 scale); seed ASIN resolved to title/brand/category; `reviews=` (rating_number) shown per candidate; `collaborative_prior` reframed as "strong signal — trust unless text contradicts" |
| `listwise_profile` | listwise + memrec-style user preference profile (top categories/brands/price band/rating) aggregated from last-50 fit interactions |

Artifacts: `investigations/rerank_diagnose_v2/`, `rerank_diagnose_listwise/`,
`rerank_diagnose_profile/` (`pools.jsonl` each); harness
`scripts/evaluation/rerank_diagnose.py`.

### 1.2 Results (same 89 held-out targets)

| variant | llm top1 | llm top10 | median target rank | spearman(llm, prior) |
|---|---|---|---|---|
| pointwise | 4/89 | 26/89 (29%) | 27 | −0.45 |
| listwise | 4/89 | 22/89 (25%) | 32 | −0.45 |
| listwise_profile | 3/89 | 21/89 (24%) | 31 | −0.45 |
| *itemknn* | 4/89 | 29/89 (33%) | 18 | — |
| *popularity* | 6/89 | 31/89 (35%) | 17 | — |

### 1.3 Five identified failure mechanisms

1. **Score compression.** Mean LLM score = 0.111 — the prompt anchors
   "1.0 = perfect match" and on random pools nothing qualifies, so the LLM
   hedges everything near zero. The ranking is then decided by noise-level
   differences. (Listwise output format did not fix this — see below.)
2. **Anti-correlation with the working signal.** Spearman(llm_score,
   prior_score) = **−0.45**: the LLM systematically prefers items the
   collaborative prior ranks *low*. Telling it to "trust the prior" in the
   prompt did not change the correlation — the instruction is ignored because
   the LLM cannot interpret a bare float as behavioral evidence.
3. **Popularity blindness.** LLM top-10 picks had median `rating_number` = 29
   vs targets' median 178 — it selects niche, descriptive, premium-sounding
   products; users actually buy popular ones. "Looks like a good product" ≠
   "what people buy."
4. **Literal-match reasoning vs behavioral targets.** Rationales show the LLM
   solving text matching ("sibling-themed teddy match", "iPad 9.7 case") while
   the graded outcome is an idiosyncratic next purchase that only
   interaction data encodes.
5. **Interface bug (found & fixed):** `seed_item_id` was rendered as an opaque
   ASIN. All three later variants resolve it to title/brand/category — no
   measurable effect, confirming the deficit is not an artifact of missing
   fields.

### 1.4 The memrec comparison — CF-as-text

memrec (`cloned_repos/memrec/src/models/reranker_llm.py`) uses the *same*
pointwise scoring format, but its prompt carries **collaborative signal
rendered as natural language**: "User Preferences (Extracted from Collaborative
Memories)" facets with confidence scores, and per-item memory texts. Its
`vanilla_mode` ablation (no memory) exists precisely because the authors know
the CF-derived context is what makes reranking work. AgentCF++'s LLMRank
baseline similarly shows full item metadata *including rating_number*.

Our `listwise_profile` variant tested the user-side half of this idea — and
was **nearly vacuous**: only 4/48 cases had ≥5 usable history items (see §3).
There was no behavioral mass to summarize.

### 1.5 Dense-user slice — the control experiment

To separate *domain sparsity* from *method quality*, 64 additional cases were
built over users with ≥15 causal fit interactions (median history 19, max 55)
using the same request templates (`personalized` + `similar`, real seed items)
— `investigations/rerank_diagnose_dense/` (`build_dense_cases.py`,
`requests_dense.jsonl`, `REPORT.md`, `stats.json`).

| ranker | sparse slice top10 (89 targets) | dense slice top10 (154 targets) | dense median rank |
|---|---|---|---|
| LLM listwise | 24.7% | **51.3%** | 8.5 |
| LLM listwise+profile | 24.7% | 44.8% | 11.0 |
| itemknn | 32.6% | 60.4% | 5.0 |
| popularity | 34.8% | 62.3% | 4.5 |

**Verdict: PARTIAL.** History availability roughly *doubles* LLM top-10 hit rate
— part of the deficit was a starved-history artifact. But the CF baselines
improve *more* under dense history (popularity 34.8→62.3%), so a residual
~9–11pp gap remains that is not explained by cold-start. On `personalized`
requests the LLM **ties** the baselines (62.3% vs 61.0%/62.3%); on `similar`
it lags (40% vs ~60%). The aggregate profile variant *hurts* even with dense
history (44.8% < 51.3%) — the 10-title `user_context` already carries the
signal; facet statistics dilute it. spearman vs prior stays ≈ −0.42.

### 1.6 Candidate-side item memory — the closing variant (2026-02)

`listwise_itemmem` adds per-candidate `also_bought=` text: titles of each
candidate's top-5 **fit-split itemknn neighbors** — CF signal translated to
item-side language, requiring **zero user history**. Same dense pools:

| ranker | top10 | median |
|---|---:|---:|
| **LLM + itemmem** | **64.5%** | 5.5 |
| popularity | 62.5% | 4.5 |
| itemknn | 60.5% | 5.0 |
| LLM listwise | 51.3% | 8.5 |

First LLM win over CF — driven entirely by `personalized` (76.6% vs ~61%;
`similar` still loses 52% vs ~61%). Sparse control suite: 26.9% vs 32.6%/34.8%
— still a net loss where user context is thin.

### 1.7 Rerank verdict for the thesis

> LLM reranking was evaluated under two protocols (1,160 sampled pools +
> 86 real trajectories), four interface variants, and a dense-history
> control slice. User-side memory mechanisms (raw titles, aggregate profiles)
> starve on this domain's shallow histories; candidate-side item memory —
> the only variant needing no user history — wins decisively on dense
> personalized requests but remains a net loss on the full sparse
> distribution. LLM rerank adds value only where user-side text context
> exists; we retain the simpler retrieve→rank pipeline.

---

## 2. Descriptive-kind autopsy — where the 0.407 actually dies

51 of 86 descriptive requests failed task_success in `v3_baseline/exp_1`.
Each failure was traced to its furthest reached stage
(`investigations/descriptive_autopsy/` — `REPORT.md`, `stats.json`,
`autopsy.py`):

| stage | n | mechanism |
|---|---:|---|
| SPEC (distillation) | 18 | distiller invents non-existent `category_leaf` values (15/18) → FilterTool/SearchTool `tool_error` at step 1, cascading `bad_reference` |
| PLAN | 27 | 22× `ask_user` clarify — all had `spec.uncategorized_ok=true`, i.e., the planner ignored the spec's own fallback signal; 3× RankTool bad args |
| RETRIEVE | 6 | SQL time-budget timeouts on over-broad fallback queries; all had unverified spec categories |
| FILTER/RANK, ANSWER | **0** | never reached |

**90% of failures (46/51) trace to the specification layer** — specifically the
distiller emitting catalog categories that don't exist. Zero failures died at
ranking or answer composition. This sharpens the bottleneck claim: it is not
retrieval *quality* but *specification validity* — the system asks the catalog
for categories it doesn't have, then either errors or asks the user
unnecessarily.

Two secondary findings:

- **SearchTool (semantic path) failed on all 6 calls** in these trajectories;
  FilterTool's SQL path is the only working retrieval channel.
- **RankTool failed all 5 calls** on argument errors (`user_id=''/'unknown'`).

### 2.1 Resolution — spec repair + reflection (2026-02)

Two measured fixes attack exactly the stages above:

1. **`spec_category_repair`** (§4 addendum): kills the SPEC-layer
   hallucinated categories — `category_unverified` 107→2, descriptive
   task_success 0.480→0.587.
2. **`reflect_rounds=1`** (`reflect_rounds/exp_1`, never before A/B'd):
   the planner re-plans after failed steps using the error report —
   descriptive task_success **0.837** vs 0.587 (+25pp), triggered on
   64/196 descriptive requests; discordant analysis shows error-cascade→
   empty-rec cases converting to clean successes. Notably `agent.yaml`
   already defaulted `reflect_rounds: 1` — every prior eval arm had
   explicitly disabled it, so historical numbers understated the shipped
   config. Current default stack ≈ repair ON + reflect ON.

Residual descriptive failures after both fixes are no longer spec-layer —
they are FilterTool SQL timeouts and remaining retrieve-stage misses.

---

## 3. Benchmark population mismatch — why memory methods can't transfer

`investigations/user_history_density/` (`REPORT.md`, `stats.json`) compares
causal per-user history lengths at prediction time:

| | our corpus (17.76M users, unfiltered) | InstructRec-Books (MemRec) |
|---|---|---|
| median history | **1** | ~27 |
| mean | **2.5** | **28.2** |
| p90 | 5 | — |
| ≥10 interactions | 3.4% of users | most users |

Even under InstructRec's own ≥5-action construction filter, our dense tail
(2.07M users, mean 9.5) is ~3× thinner than their *average*. Structural
differences: population filtering (they drop <5-action users/items), verified-
purchase-only interactions on our side, occasional-purchase vs review-heavy
domains, N=10 vs pool-100 candidates, leave-one-out vs temporal kind splits.

**Implication:** memrec-style memory machinery is evaluated where its
precondition (rich histories) holds by construction. Our negative results on
`user_history_context` and preference profiles are not method failures — the
substrate doesn't exist. This *predicted* the experiment ledger: every
memory/profile arm lost; every spec-layer arm won.

The dense-slice rerank experiment (§1.5) is the control confirming this
interpretation: give the method its precondition and performance roughly
doubles — though CF baselines benefit equally, leaving a residual method gap.

---

## 4. Data-quality incident — stale index space in descriptive queries

The descriptive autopsy surfaced a pipeline bug: all 86 descriptive requests
had held-out targets pointing at *unrelated items* (e.g., "Joy-Con grip case"
→ 8TB external HDD; "Skylanders figures" → Logitech mouse).

**Root cause:** `descriptive_queries.jsonl` was built 2026-11-25 against the
pre-v3 `item2id` index space; the v3 corpus rebuild (2026-11-28) reassigned
`item_idx` values. The join `item2id.get(item_id, fallback_idx)` silently
resolved stale indices — dense index space means stale values still map to
*valid but wrong* items, with no error.

**Recovery:** the intended item set survived as `target_item_ids.json` (196
stable `Domain::ASIN` ids, all present in v3 item2id) and
`target_query_translations.jsonl` (item_id → en_query, verified semantically
consistent with item titles). The VI queries (`target_queries.jsonl`) were
lost (gitignored, never committed).

**Fix:** `investigations/retrieval_benchmark/rebuild_descriptive_queries.py`
regenerates VI queries via LLM and re-derives `item_idx` from the *current*
item2id → new `descriptive_queries.jsonl` (196 rows, spot-verified 6/6
query↔title matches). The stale file is preserved as
`descriptive_queries.STALE_pre_v3.jsonl`.

**Impact on reported numbers:** every descriptive *target-based* metric
(`hit_rate@10`, `task_success_relevant`, oracle retrieval numbers) in all runs
using the stale file — including `v3_baseline/exp_1` and the `descriptive_kind`
arms — measured a corrupted target. Process-level `task_success` (0.407) is
unaffected in interpretation but the kind should be re-run on the corrected
queries for clean numbers. **Any future eval automatically picks up the fixed
file** via `descriptive_queries_path` config.

**Lesson for the thesis (methods contribution):** silent index-space drift
between artifact generation and corpus rebuilds is a real reproducibility
hazard; the fix pattern is to key persistent artifacts by stable IDs
(`Domain::ASIN`), never by positional indices.

**Clean re-run (2026-02, `spec_repair/exp_{1,2}`):** first target-aware
descriptive metrics on the corrected file — baseline `task_success` **0.480**
(n=196; the old 0.407 was process-level on corrupted targets). This run doubled
as the `spec_category_repair` A/B (§4 addendum): repair ON → **0.587**
(+10.7pp), spec `category_unverified` 107→2, `ask_user` 9.7%→3.1%, FilterTool
category-not-found ~40→14, SQL timeouts 19→2, no kind regression → flag
default flipped ON. Residual descriptive failures are now FilterTool timeouts
and LookupTool `bad_reference` cascades — the spec layer is no longer the
binding constraint for this kind.

---

## 5. Synthesis — what the mechanisms jointly imply

| finding | supports |
|---|---|
| 90% of descriptive failures die at spec/distillation (invalid `category_leaf`, ignored `uncategorized_ok`) | bottleneck = specification *validity*, upstream of retrieval |
| LLM rerank loses under every interface variant and both history regimes | ranking is not the binding constraint; CF signal can't be replaced by text judgment |
| Dense-slice: history doubles LLM rerank but CF improves equally | residual method gap is real but small; cold-start prevalence is the dominant factor |
| Median user history = 1 vs papers' ~28 | memory/profile methods are structurally starved in this domain — a benchmark-population finding, not a method finding |
| Stale item_idx silently corrupted a whole request kind | eval-infrastructure hazard; fixed by stable-ID keying |

**Bottom line for the thesis:** the system's failures concentrate where the
*request meets the catalog* — invalid spec categories, unanswerable
constrained requests handled correctly (exclusion/ambiguous = 1.000), and a
user population too sparse for personalization machinery. The ranking layer,
including an LLM reranker given every interface advantage we could construct,
is not where the losses are.
