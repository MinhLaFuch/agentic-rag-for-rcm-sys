# Experiment Context — Complete Collection + Discussion Points

Single self-contained file for discussing report coverage with the writing
agent. Part 1 = every experiment result (write-up level). Part 2 = audit of
what the current docx uses vs. what's available + open questions.
Nothing here is a rejection — every item is on the table; Part 2 only marks
priority, the decision belongs to the discussion.

Canonical artifact root: `src/experiments/` (paths below relative to it).
Deep-dive docs: `src/docs/investigations/POOL_EVAL_RESULTS.md`,
`src/docs/EXPERIMENT_RESULTS.md`.

## Reading rules

- **campaign_009 is definitive.** Earlier work = component dev-series
  (provenance) or supporting eval surfaces. Latest exp wins per series.
- Cell naming `exp_<a><r><d>`: a = agents (0 planner / 1 planner_memory),
  r = reflect (0/1), d = distill_spec (0/1). `exp_111` = shipped config.
- `task_success` = task contract completion; `recall/hit@10` = held-out
  target in final top-10. Different things — high task_success + ~0 recall
  is normal when the auto-generated target isn't what the request implies.
- ⚠️ = ORACLE-derived kind (constraints mined from held-out targets —
  upper bound): descriptive, cold_text, exclusion.
- campaign_009: 348 paired validation requests/cell, 7 kinds
  (ambiguous 6, unanswerable 6, cold_text 20, similar 40, exclusion 40,
  descriptive 196, personalized 40), 1 run each, 10k bootstrap 95% CI,
  McNemar.

---

# PART 1 — ALL EXPERIMENT RESULTS

## A. Definitive results

### A.1 campaign_009 — 8-cell factorial + pool_eval (FINAL)

`agent_eval/campaigns/campaign_009/` — 8 cells × 348 requests + 12 ablation
contrasts + pool_eval on exp_111.

**Full task_success matrix** (all kinds, all cells):

| cell | agents | refl | dist | ambi | unan | cold⚠ | simi | excl⚠ | desc⚠ | pers* |
|---|---|---|---|---|---|---|---|---|---|---|
| 000 | planner | 0 | 0 | 1.00 | 0.00 | 0.95 | 0.85 | 1.00 | 0.00 | — |
| 001 | planner | 0 | 1 | 1.00 | 1.00 | 0.95 | 0.85 | 1.00 | 0.56 | — |
| 010 | planner | 1 | 0 | 1.00 | 1.00 | 0.95 | 0.88 | 1.00 | 0.00 | — |
| 011 | planner | 1 | 1 | 1.00 | 1.00 | 0.95 | 0.95 | 1.00 | **0.87** | — |
| 100 | p_memory | 0 | 0 | 1.00 | 0.00 | 0.95 | 0.85 | 0.23 | 0.00 | 0.15 |
| 101 | p_memory | 0 | 1 | 1.00 | 1.00 | 0.95 | 0.85 | 0.43 | 0.62 | 0.05 |
| 110 | p_memory | 1 | 0 | 1.00 | 0.50 | 0.95 | 0.88 | 0.43 | 0.00 | 0.10 |
| 111 | p_memory | 1 | 1 | 1.00 | 1.00 | 0.95 | 0.90 | 0.58 | 0.86 | 0.15 |

\* task_success null for personalized in planner cells (metric needs the
memory path); use task_success_relevant or ranking metrics there.

**Ablation main effects** (ON − OFF, 95% CI, paired n=348):

| factor | effect | where | stats |
|---|---|---|---|
| distill_spec | **+0.56 to +0.87** | descriptive, all 4 cells | p<0.001, McNemar c≈0; off → descriptive = 0.000 everywhere (tool_error floor); rescues unanswerable in 3/4 cells |
| reflect | **+0.24 to +0.31** | descriptive, **only when distill on** | p<0.001; zero at distill-off floor (interaction). Rescue rates: descriptive 0.623, exclusion 0.105, personalized 0.029 |
| planner_memory | **−0.43 to −0.78** | exclusion, all 4 cells | p<0.001 — never helps anywhere; sparse history (median 1) + history-bias vs negation constraints |

**Pool evaluation** (exp_111, 311 target-bearing requests, 1,862 agent
LLM calls, 100% parse):

Headline `domain_matched | pool10 | scorer`: HR@1 0.489 / HR@3 0.728 /
HR@5 **0.799** / NDCG@5 0.647 / MRR **0.639**.

Full 12-cell table + per-kind + agent-vs-scorer analysis:
`src/docs/investigations/POOL_EVAL_RESULTS.md`.
Qualitative: agent ≈ scorer only when request text carries signal
(descriptive/global_random: agent HR@5 0.864 > scorer 0.812); scorer wins
personalized/similar/exclusion on domain_matched. Structural cause: agent
sees titles only; scorer uses the CF interaction matrix.

**exp_111 per-kind detail** (task_success / recall@10 / hit@10 / target_in_pool /
target_reachable / tool_error / cost / wall p50):

| kind | n | ts | r@10 | hit@10 | tip | treach | tool_err | $/req | p50 s |
|---|---|---|---|---|---|---|---|---|---|
| ambiguous | 6 | 1.00 | — | — | — | — | 0.00 | 0.018 | 4.9 |
| unanswerable | 6 | 1.00 | — | — | — | — | 0.00 | 0.021 | 16.6 |
| cold_text⚠ | 20 | 0.95 | 0.10 | 0.10 | 1.00 | 0.26 | 0.05 | 0.025 | 21.2 |
| similar | 40 | 0.90 | 0.00 | 0.00 | 0.93 | 0.00 | 0.08 | 0.030 | 12.9 |
| exclusion⚠ | 40 | 0.58 | 0.00 | 0.00 | 0.93 | 0.00 | 0.43 | 0.044 | 44.7 |
| descriptive⚠ | 196 | 0.86 | 0.09 | 0.09 | 0.89 | 0.15 | 0.12 | 0.038 | 22.2 |
| personalized | 40 | 0.15 | 0.00 | 0.00 | 0.95 | 0.08 | 0.35 | 0.055 | 70.5 |

Reading notes: task_success ≠ target hit; personalized is weakest (targets
reach pool 0.95 but die before ranking; tool_error 0.35, slowest/most
expensive); exclusion failures are tool_error-dominated (0.43), consistent
with memory×exclusion.

**Stage-loss** (exp_111, where target dies): cold_text retrieve 14/rank 3;
descriptive retrieve 137/pool 25/survived 18; exclusion retrieve 8/pool 4;
personalized pool 15/retrieve 13/mixed 6; similar retrieve 24/pool 8/mixed 7.
Per-path target-in-pool (descriptive): semantic = SQL 0.888 > ItemCF 0.658.

Artifacts: `campaigns/campaign_009/exp_*/run_1/{metrics.json,pool_eval.jsonl}`,
`campaigns/campaign_009/ablation/<12 contrasts>/{report.md,comparison.json}`.

### A.2 protocol_eval — controlled ranker comparison (non-agent)

`protocol_eval/exp_{001,003,004}/` — same suite under literature protocols;
rankers: random / popularity / same_category / itemknn / agent_planner.

**exp_001 (test, n=312 req, 5 seeds)** — HR@5:

| protocol | random | popularity | same_category |
|---|---|---|---|
| pool10_uniform | 0.560 | 0.960 | 0.987 |
| pool20_uniform | 0.306 | 0.909 | 0.948 |
| pool100_uniform | 0.063 | 0.695 | 0.789 |
| pool10_catneg | 0.558 | 0.957 | 0.956 |
| full_catalog | 0.000 | 0.006 | 0.064 |
| category_fine_min100 | 0.003 | 0.144 | 0.151 |

**exp_003 (validation, n=116)** — pool10_uniform HR@5: random 0.624,
popularity 0.878, same_category 0.878.

**exp_004 (validation, +itemknn +agent_planner)** — HR@5:

| protocol | popularity | same_cat | itemknn | agent_planner |
|---|---|---|---|---|
| pool10_uniform | 0.878 | 0.878 | **0.941** | 0.000 ⚠not-wired |
| pool10_catneg | 0.874 | 0.874 | **0.931** | 0.000 |
| pool10_popneg | 0.490 | 0.490 | 0.474 | 0.000 |
| pool100_uniform | 0.633 | 0.593 | 0.602 | 0.000 |

Takeaways: popularity is a strong honest baseline on sampled pools;
full_catalog collapses all rankers to ≤0.064 (honest-hard regime);
agent_planner arm = wiring bug, superseded by campaign_009 pool_eval.

### A.3 Other eval surfaces

| dir | what | headline |
|---|---|---|
| `baselines/exp_001` | random/pop/itemknn/BPR-MF full-catalog | popularity HR@10=0.0107 > itemknn 0.0073 > bpr 0.0071; random 0 |
| `candidate_recall/exp_001–005` | candidate recall@100 by segment (cold/sparse/warm, n=1000/seg) | warm: union_all 0.033 > pop 0.020 > semantic 0.010 > item_cf 0.007; sparse: union_all 0.022; cold: all ≈0.020 (CF/semantic=0 no history) |
| `rerank_eval/exp_001` | LLM reranker vs baselines, protocol pools (val, n=116) | pool10_uniform HR@5: itemknn 0.819 > llm_rerank 0.806 > same_cat 0.789 > pop 0.784 — LLM rerank loses to CF |
| `paper_baselines/toys_pilot/` | ItemRAG-style baselines, Toys domain | fixture/parity reports; pilot: ItemRAG HR@5=0.780/NDCG 0.538/MRR 0.488 on 50-req cohort (below train-popularity) |

---

## B. Development series (provenance; smaller request sets than c009)

Values = task_success per kind; "—" = kind absent. n: descriptive 196
(later exps 86), others standard.

### B.1 descriptive_kind/ — hardest kind stabilization

| exp | ambi | unan | cold⚠ | simi | excl⚠ | desc⚠ | pers |
|---|---|---|---|---|---|---|---|
| 1 | 1.00 | 1.00 | 0.95 | 0.95 | 1.00 | 0.01 | 0.03 |
| 2 | 1.00 | 1.00 | 0.30 | 0.95 | 1.00 | 0.39 | 0.03 |
| 3 | 1.00 | 1.00 | 0.15 | 0.82 | 0.97 | 0.28 | 0.03 |
| 4 | 1.00 | 0.33 | 1.00 | 0.95 | 0.97 | 0.23 | 0.03 |
| 5 | 1.00 | 1.00 | 1.00 | 0.95 | 0.97 | **0.40** | 0.03 |

### B.2 distill_spec/

| exp | ambi | unan | cold⚠ | simi | excl⚠ | pers | note |
|---|---|---|---|---|---|---|---|
| 1 | 1.00 | 0.00 | 1.00 | 0.95 | 0.45 | 0.03 | off baseline |
| 2 | 1.00 | 0.33 | 0.90 | 0.95 | 0.50 | 0.00 | v1 |
| 3 | — | — | — | — | — | — | trajectory-only |
| 4 | 1.00 | **1.00** | 0.95 | 0.93 | 0.57 | 0.03 | adopted |

### B.3 spec_repair/ — trajectory-only runs; verdict: repair kept ON,
descriptive 0.480→0.587 in sequential track (Bảng 5.5).

### B.4 user_history/ (5 exps)

| exp | ambi | unan | cold⚠ | simi | excl⚠ | desc⚠ | pers |
|---|---|---|---|---|---|---|---|
| 1 | 1.00 | 1.00 | 1.00 | 0.97 | 1.00 | 0.46 | 0.00 |
| 2 | 1.00 | 1.00 | 1.00 | 0.95 | 1.00 | 0.28 | 0.00 |
| 3 | 1.00 | 1.00 | 1.00 | 0.95 | 0.95 | 0.27 | 0.00 |
| 4 | 1.00 | 1.00 | 1.00 | 0.95 | 0.97 | 0.35 | 0.00 |
| 5 | 1.00 | 1.00 | 0.95 | 0.85 | 1.00 | 0.42 | 0.00 |

pers ≈ 0.00 throughout — history injection never helped personalized;
corroborates campaign_009 memory finding.

### B.5 filter_ab/ (4 arms)

| exp | arm | ambi | unan | cold⚠ | simi | excl⚠ | pers |
|---|---|---|---|---|---|---|---|
| 1 always_category | FilterTool always-on | 1.00 | 0.00 | 1.00 | **0.53** | 0.47 | 0.03 |
| 2 baseline | — | 1.00 | 0.00 | 0.65 | 0.95 | 0.47 | 0.03 |
| 3 inferred_cats | inferred | 1.00 | 0.00 | 0.40 | 0.95 | 0.23 | 0.00 |
| 4 inferred_gated | inferred+gated | 1.00 | 0.00 | 0.70 | 0.95 | 0.30 | 0.03 |

always-on hurt similar badly; gated-inferred least-bad.

### B.6 learned_scorer/exp_5 & hybrid_scorer/exp_6

| group | ambi | unan | cold⚠ | simi | excl⚠ | pers | verdict |
|---|---|---|---|---|---|---|---|
| learned_scorer | 1.00 | 0.00 | 0.45 | 0.95 | 0.42 | 0.00 | offline rescue ≠ real quality — rejected |
| hybrid_scorer | 1.00 | 0.00 | 0.70 | 0.95 | 0.55 | 0.03 | mixed: ts↑ but target_reachable↓ — kept optional |

### B.7 availability/ — exp_1 trajectory-only; exp_2=exp_3:
ambi 1.00, unan 0.00, cold 1.00, simi 0.95, **excl 0.17**, pers 0.03.
Arm positive for cold/personalized in its track but hurt exclusion;
not shipped as-is.

### B.8 combined/exp_1 — distill+availability check:
ambi 1.00, unan 1.00, cold 1.00, simi 0.95, **excl 0.975**, pers 0.03.

### B.9 prompt_fix/ — exp_1→2: exclusion 0.15→0.25, unan 0.17→0.33;
marginal, superseded.

### B.10 temp_sweep/exp_1 — best dev-series descriptive:
**desc 0.81** (n=196), all others ≥0.85. Later arm: temp 0.7 vs 0.0 →
0.806 vs 0.837, neutral.

### B.11 rerank_descriptive/exp_1 — desc 0.37 (n=86, desc-only run).
Consistent with rerank_eval: LLM rerank loses to CF scorer.

### B.12 union_ab/exp_1_union_prompt — cold **0.25** regression → rejected.

### B.13 price_visible/exp_1 — desc 0.42, excl 1.00, pers 0.07.
POSITIVE: unlocked price-constrained kinds (was NULL dead code).

### B.14 soft_filter/ — exp_1 trajectory-only; exp_2: desc **0.55**
vs ~0.59 baseline → kept OFF.

### B.15 reflect_rounds/exp_1 — trajectory-only; dev precursor to the
campaign_009 reflect bit.

### B.16 v3_baseline/exp_1 — desc 0.41 (n=86), cold 0.95, excl 1.00.
`exp_001/` smoke (3 kinds, ts=1.00, has pool_eval.jsonl).
`dryrun_offline/` + `_oracle` — infra validation only.

### B.17 vi_translate_llm/exp_1 — desc **0.357**, cold 1.00, excl 0.975.
Arm evaluated; VI→EN bridge later validated in Ch5.2.4 (NDCG 0.059→0.801
on 40 cold-start VI queries).

### B.18 component_benchmarks/ — planner/executor/grounding/integration/
memory fixture scores (`package/evaluation/component/benchmarks/`).
Component regression suite, not task-level results.

### B.19 Raw-record diagnostic dirs (no metrics.json — findings in
investigations docs)
`policy_chain_eval/exp_{001,002}`, `semantic_candidate_eval/exp_{004,005}`,
`sparse_content_eval/exp_{001–004}` (+hit_loss_diagnosis.json in 002/004),
`sparse_content_replay`, `sparse_guard_replay`, `sparse_ranking_replay`,
`sparse_seed_eval/exp_{001,002}`. Intermediate analysis runs.

## C. Campaign history

| campaign | scope | contribution |
|---|---|---|
| 001 | agents × inference_mode × reflect (12 cells) | planner>type1, template≈llm |
| 002–004 | baseline_type1 subsets | superseded |
| 005 | 12-cell grid + agent_eval/ablation/ | pre-distill factorial (superseded by c009/ablation) |
| 006 | distill-era yaml | lineage → c009 |
| 007–008 | single-cell distill pilots | validated distill pre-factorial |
| **009** | **8-cell 3-bit factorial + pool_eval** | **definitive — A.1** |

Each campaign has `multi_turn/` evals + `jev_eval.jsonl` faithfulness rows
(eligibility: answer_status=ok).

## D. Supporting analyses

`src/docs/investigations/` (~20 dirs): distill phases, infra audit,
retrieval/spec benchmarks, vi_retrieval, amazon_source_compare,
descriptive_autopsy, protocol_compare, rerank_diagnose, user_history_density.
Index: `docs/EXPERIMENT_RESULTS.md` §5.

## E. Caveats (attach to any use)

- campaign_009 = validation split, 1 run/cell; ±0.05 = noise.
- descriptive/cold_text/exclusion ORACLE (upper bound).
- personalized task_success undefined for planner cells.
- protocol_eval popularity/itemknn HR@5 ≈ 0.88–0.96 pool10 = honest strong
  baseline — disclose with pool_eval numbers.
- Full-catalog metrics low by construction (~11% targets never enter any
  pool; 2.6M catalog, median history 1).
- Dev-series numbers NOT comparable to campaign_009 — provenance only.

---

# PART 2 — REPORT COVERAGE AUDIT + DISCUSSION POINTS

Audit of `52300145_52300150.docx` (latest revision) vs Part 1.

## What's already in the report (verified)

- **Ch5 §5.1**: corpus/split, baselines, candidate sources, 348-req suite,
  7 kinds + ORACLE flags, task_success def, metrics, stage-loss, 2×2×2
  design (bit naming explained), auxiliary interventions list.
- **Ch5 §5.2 RQ1**: baselines Recall@10 (Bảng 5.1), fusion Recall@100 + CI
  (Bảng 5.2), HNSW/BM25 latency, LTR vs hybrid_w4 (Bảng 5.3), VI→EN bridge.
- **Ch5 §5.3 RQ2**: exp_111 per-kind (Bảng 5.4), spec bottleneck + ORACLE
  recall, factorial effects + rescue rates (Bảng 5.5/5.6), negatives.
- **Ch5 §5.4 RQ3**: stage-loss, per-path target_in_pool, index-id incident,
  template vs LLM inference.
- **Ch5 §5.5**: pool_eval numbers + popularity-baseline disclosure +
  Bảng 5.7 vs ItemRAG/MemRec/AgentCF++ (protocol + headline numbers).
- **Ch5 §5.6–5.7**: cost/latency + synthesis + limitations.
- **Ch6**: recaps intervention chain (0.480→0.587→0.837), factorial, pool.
- **App.B**: B.1 24-intervention catalog (= all dev-series), B.2 domain
  rationale + literature domains, B.3 LLM-rerank postmortem, B.4 descriptive
  diagnosis + data incident, B.5 history density, B.6 pool protocols +
  12-cell table + ItemRAG pilot, B.7 infra caveats, B.8 factorial matrix
  (Bảng B.12 full 7-kind), B.9 data verification + Bảng B.14 per-kind
  metrics + Bảng B.15 stage-loss.
- **Deleted**: Phụ lục C (ORACLE/limits — verified fully covered in Ch5/B)
  and Phụ lục D (was duplicate of B.5).

## Available-but-unused — options to discuss (NOT rejections)

User position: dropping comparison results is not acceptable — treat all
of these as candidates, decide by space/argument needs.

| item | what's available | case FOR including | case AGAINST |
|---|---|---|---|
| protocol_eval exp_001/003 detail | full HR@1/3/5/10, NDCG per protocol × ranker, 5 seeds ±std | strongest evidence for "popularity is a serious baseline" claim; shows protocol sensitivity (pool10→100 collapse) | long tables; only the 0.88–0.96 disclosure currently cited |
| protocol_eval exp_004 | itemknn HR@5=0.941 > popularity on pool10 | if included, baseline story gets stronger not weaker | adds a 4th ranker column; agent_planner=0.00 needs explaining or omitting |
| rerank_eval numbers | llm_rerank HR@5=0.806 vs itemknn 0.819 (pool10) | quantitative backing for B.3's qualitative "LLM loses" claim | B.3 already makes the point; numbers are close (0.806 vs 0.819) — could look like a tie |
| candidate_recall per-source | warm union_all 0.033 vs pop 0.020 vs semantic 0.010 vs item_cf 0.007 | supports "multi-source fusion matters" (RQ1) at the *candidate* level, not just fused headline | Bảng 5.2 already shows fusion-vs-BM25; per-source adds a second table for same claim |
| JEV faithfulness scores | per-cell faithfulness on answer_status=ok rows | backs the "grounding" claim in contribution #3 — currently NO number in report | scores are judge-based, eligibility-filtered; needs careful framing |
| multi_turn results | per-campaign conversation evals | only if report claims multi-turn capability — currently doesn't | no headline numbers extracted yet; future-work line exists |
| component_benchmarks | planner/executor/grounding fixture scores | engineering-rigor evidence | not a recommendation-quality result; appendix filler at best |
| campaigns 001–008 detail | grid histories, first factorial | shows iterative methodology | superseded; B.7 mention suffices |

## Metric-trim discussion (user concern: many metrics, few used)

Core argument needs ~5: task_success, Recall@K (catalog), HR/NDCG/MRR
(pool), stage-loss/target_in_pool, cost/latency (1 para).

Diagnostics that could stay in artifacts only: Precision@K, MAP@K,
constraint_satisfaction, args_valid_rate, plan_valid, first_attempt_ok,
answer_status_*, invented_ids, reflections, completion_tokens,
per-segment breakdowns.

Offender: Bảng B.14 has 15+ columns; readers use 3–4. Options: trim to
core columns, or split headline/diagnostic column groups.

## Open items

- TOC refresh needed (stale B.x numbering).
- If JEV line is added: §5.4 or §5.1, one sentence + artifact pointer.
- Full per-kind ablation matrix (8 cells × 7 kinds) is in docx table 44 —
  verify it renders correctly (11 columns is wide).
