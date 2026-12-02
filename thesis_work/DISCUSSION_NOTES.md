# Discussion Notes — experiment coverage & metric trim

Context for discussing with the writing agent. Based on audit of
`52300145_52300150.docx` (latest) vs `src/experiments/` artifacts and
`thesis_work/EXPERIMENTS_COLLECTION.md`.

## Verdict: coverage is sufficient

Every metric-bearing experiment is represented in the report. Remaining
unused items are diagnostic/raw-record runs (no metrics.json) whose findings
live in `src/docs/investigations/` — nothing quantitative is missing.

Focus areas (pool-vs-papers + ablation) are already well covered:
Ch5 §5.3–5.5 + Bảng 5.5–5.7 + appendix B.6/B.8/B.11–B.15.

## Keep/drop table for unused experiments

| item | verdict | reason |
|---|---|---|
| protocol_eval exp_001/003 detail | drop | popularity-baseline disclosure (HR@5≈0.88–0.96) already in ¶538; per-protocol breakdown adds noise |
| protocol_eval exp_004 (itemknn 0.941) | optional → appendix only | strengthens baseline story but complicates; only if space allows |
| rerank_eval numbers | drop | B.3 qualitative postmortem suffices |
| candidate_recall per-source | drop | Bảng 5.2 fusion headline is enough; no per-source claim is made |
| component_benchmarks | drop | component regression suite, not a task result |
| multi_turn results | drop | no data to report; future-work line (¶572) already covers it |
| **JEV faithfulness scores** | **add 1 line** | "grounding" is claimed in contribution #3 but has no number anywhere in the report — one sentence + artifact pointer suffices |
| campaigns 001–008 | drop | B.7 "stack trước v3" mention is enough |

## Metric-trim observation (user concern: "đống metric xài vài cái")

Report computes ~15 metrics; ~5 carry the argument:

**Keep as core**: task_success, Recall@K/Hit@K (full catalog),
HR/NDCG/MRR (pool), stage-loss/target_in_pool, cost/latency (1 short para).

**Demote to artifacts** (diagnostics, not report material):
Precision@K, MAP@K, constraint_satisfaction, args_valid_rate, plan_valid,
first_attempt_ok, answer_status_*, invented_ids, reflections,
completion_tokens, per-segment breakdowns.

**Concrete offender**: Bảng B.14 (per-kind detailed metrics) has 15+
columns where readers only use 3–4. Suggest trimming to the core set or
splitting "headline columns" vs "diagnostic columns".

Suggested framing sentence for the report: "Các chỉ số chẩn đoán chi tiết
được lưu trong artifact; báo cáo trình bày các chỉ số chính: task_success,
Recall@K, HR/NDCG/MRR trên pool và stage-loss."

## One open item (not experiment-related)

- Phụ lục C is fully covered in Ch5/B → safe to delete (verified item by
  item; mean-history 2.5 lives in Bảng B.8).
- TOC is stale (old B.x numbering, lists C which should go).
