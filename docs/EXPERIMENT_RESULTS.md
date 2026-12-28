# Experiment Results — Complete Collection

Master index of every experiment result in `experiments/`. Written for report
compilation: **numbers appear once** — canonical values live in the linked
artifact docs; this file summarizes and points.

**Reading rule**: `campaign_009` is the definitive, shipped-config result.
Everything before it is either (a) a development series that produced a
component now inside campaign_009, or (b) a supporting evaluation surface.
Where series overlap, the **latest exp wins** — earlier cells are kept for
provenance only.

---

## 1. Definitive results

### 1.1 campaign_009 — full-factorial ablation (FINAL)

`experiments/agent_eval/campaigns/campaign_009/` — 8 cells
`exp_<agents><reflect><distill>`, 348 paired requests/cell on validation,
12 contrasts with bootstrap CI + McNemar. exp_111 = shipped config + pool_eval.

| finding | number | significance |
|---|---|---|
| distill_spec on descriptive | +0.56 to +0.87 task_success | p<0.001, all 4 cells |
| reflect on descriptive | +0.24 to +0.31 (only when distill on) | p<0.001 |
| planner_memory on exclusion | −0.43 to −0.78 (hurts) | p<0.001, all 4 cells |
| pool_eval pool10 domain-matched scorer | HR@5=0.799, MRR=0.639 | literature-comparable |

📄 Canonical writeup: [`investigations/POOL_EVAL_RESULTS.md`](investigations/POOL_EVAL_RESULTS.md)
📄 Per-contrast artifacts: `campaigns/campaign_009/ablation/<contrast>/`

### 1.2 protocol_eval — controlled ranker comparison (non-agent)

`experiments/protocol_eval/exp_{001,003,004}/` — same request suite scored
under literature protocols (pool10/20/100 × uniform/popneg/catneg, full_catalog,
category_*), rankers: random / popularity / same_category / itemknn /
agent_planner. Isolates ranking from agent planning.

Key cells (HR@5, pool10_uniform): popularity 0.88–0.96, itemknn 0.94,
same_category 0.88–0.99 — **popularity is a strong honest baseline**;
full_catalog collapses to ≤0.06 for all rankers (the honest-hard regime).
`agent_planner` arm registered 0.00 in exp_004 (not wired — superseded by
campaign_009 pool_eval which does this properly).

### 1.3 baselines / candidate_recall / rerank_eval / paper_baselines

| dir | what | headline |
|---|---|---|
| `baselines/exp_001` | random/popularity/itemknn full-catalog ranking | popularity HR@10 ≈ 0.01 — full catalog is the hard regime |
| `candidate_recall/exp_001–005` | candidate-generation recall@k by history type | target_in_pool ceilings feeding the funnel diagnostics |
| `rerank_eval/exp_001` | LLM reranker on protocol pools (1,160 calls, 0 failures) | per-seed pool ranking, LLM arm |
| `paper_baselines/toys_pilot/` | ItemRAG-style direct baselines on Toys domain | fixture/parity reports for literature comparison |

---

## 2. Development series (superseded by campaign_009 — provenance)

Each series iterated one component on the pre-campaign stack (single-domain
eval, smaller request sets, no JEV/pool_eval). Task_success shown per kind;
**bold** = best cell of the series.

### descriptive request kind (the hardest kind — drove distill_spec)

| series | exps | descriptive task_success arc | verdict |
|---|---|---|---|
| `descriptive_kind/` | exp_1→5 | 0.01 → 0.39 → 0.28 → 0.23 → **0.40** | kind stabilized; prompted distill work |
| `distill_spec/` | exp_1→4 | (kind n/a early) unanswerable 0.00→0.33→**1.00** | distill_spec adopted |
| `spec_repair/` | exp_1,2 | spec_category_repair variants | repair kept ON (auto-guarded) |
| `soft_filter/` | exp_1,2 | descriptive 0.55 (exp_2) | replication arm; noise-level effect |
| `prompt_fix/` | exp_1,2 | exclusion 0.15→0.25 | marginal, superseded |
| `temp_sweep/` | exp_1 | descriptive **0.81** @ temperature sweep | informed temp choice |
| `rerank_descriptive/` | exp_1 | descriptive 0.37 | rerank arm tested, not adopted |
| `union_ab/` | exp_1_union_prompt | cold_text 0.25 (regression) | union-candidates prompt rejected |
| `price_visible/` | exp_1 | descriptive 0.42, price capability arm | metadata_policy variant tested |
| `availability/` | exp_2,3 | exclusion 0.17 (availability_dates arm) | arm evaluated; not in final config |
| `combined/` | exp_1 | exclusion 0.975 (distill+availability) | combination check |
| `vi_translate_llm/` | exp_1 | descriptive 0.36 (VI→EN translate arm) | translation arm evaluated |
| `v3_baseline/` | exp_1 | descriptive 0.41 | v3 corpus baseline |
| `user_history/` | exp_1→5 | descriptive 0.46→0.28→0.27→—→**0.42** | history-conditioning series; fed planner_memory decision |
| `filter_ab/` | exp_1–4 | category-filter arms (always_category/inferred/gated) | inferred-cats gated adopted |
| `learned_scorer/` | exp_5 | cold_text 0.45 | learned scorer arm evaluated |
| `hybrid_scorer/` | exp_6 | cold_text 0.70 | hybrid scorer arm evaluated |
| `exp_001/` | single | early full-suite run | historical baseline |
| `dryrun_offline/` (+`_oracle`) | offline | pipeline smoke/oracle checks | infra validation, not a result |
| `reflect_rounds/` | exp_1 | reflect mechanism dev | → reflect bit in campaign_009 |
| `fast_tier/`, `vi_runtime_ab_*` | — | runtime/VI checks | infra validation |

---

## 3. Campaign history (superseded by campaign_009)

| campaign | scope | contribution |
|---|---|---|
| 001 | agents × inference_mode × reflect grid (12 cells) | established planner>type1, template≈llm mode; first real campaign |
| 002–004 | baseline_type1 subsets | early grid iterations, superseded |
| 005 | same 12-cell grid post-integrity-fixes + ablation/ | pre-distill factorial; `agent_eval/ablation/` contrasts |
| 007–008 | single-cell distill_spec=True pilots | validated distill before full campaign |
| **009** | **8-cell 3-bit factorial + pool_eval** | **the definitive result — see §1.1** |

Earlier `agent_eval/ablation/` contrasts (baseline_vs_full_agent,
reflect_effect_*, memory_effect_*) are the campaign_005-era versions —
campaign_009/ablation/ is the current canonical set.

---

## 4. Component benchmarks & multi-turn

- `experiments/agent_eval/component_benchmarks/` — planner/executor/grounding/
  integration/memory_correctness dataset scores (curated fixtures in
  `package/evaluation/component/benchmarks/`)
- `experiments/agent_eval/campaigns/*/multi_turn/` — multi-turn conversation eval
  per campaign cell
- JEV judge rows: `exp_*/run_1/jev_eval.jsonl` — faithfulness scores per cell
  (eligibility: answer_status=ok only; counts track distill on/off)

---

## 5. Investigation reports (already canonical docs)

`docs/investigations/` — distill phases 2/5/05_1, infra audit, retrieval_benchmark,
spec_benchmark, vi_retrieval, amazon_source_compare, descriptive_autopsy,
protocol_compare, rerank_diagnose*, user_history_density, BOTTLENECK_OPEN_QUESTIONS.
These are the analysis trail behind the numbers above — cite them for
*why*, cite this file for *what*.

---

## 6. Caveats for the report

- campaign_009 ran on **validation** split; test split remains pristine for the
  final shipped-config run if needed.
- Absolute task_success is not comparable to paper numbers (different task:
  NL request → recommendations vs history → next item). Pool-protocol rows are
  the comparable surface — see `POOL_PROTOCOL_LITERATURE.md` for the disclaimer
  wording.
- `protocol_eval` popularity/itemknn HR@5 ≈ 0.9 on pool10 must be disclosed
  alongside our pool_eval numbers — it is the honest strong baseline.
