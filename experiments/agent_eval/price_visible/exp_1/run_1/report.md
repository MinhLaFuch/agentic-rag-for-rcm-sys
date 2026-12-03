# Agent Evaluation Report

**Generated**: 2026-11-28T21:50:11.121897+00:00

## Executive Summary

- **scored_rows**: 388
- **requests**: 388
- **agents**: planner
- **k**: 10

## Request Kind Analysis

| Request Kind | Metric | Mean | Std |
|--------------|--------|------|-----|
| planner/ambiguous | answer_status_ok | 0.0000 | 0.0000 |
| planner/ambiguous | asked_clarification | 1.0000 | 0.0000 |
| planner/ambiguous | first_attempt_ok | 1.0000 | 0.0000 |
| planner/ambiguous | invented_ids | 0.0000 | 0.0000 |
| planner/ambiguous | n_steps | 0.0000 | 0.0000 |
| planner/ambiguous | reflections | 0.0000 | 0.0000 |
| planner/ambiguous | task_success | 1.0000 | 0.0000 |
| planner/ambiguous | tool_selection_ok | 1.0000 | 0.0000 |
| planner/cold_text | answer_fallback | 0.0000 | 0.0000 |
| planner/cold_text | answer_grounded | 1.0000 | 0.0000 |
| planner/cold_text | answer_status_ok | 0.9000 | 0.3000 |
| planner/cold_text | asked_clarification | 0.0500 | 0.2179 |
| planner/cold_text | constraint_satisfaction | 0.9000 | 0.3000 |
| planner/cold_text | first_attempt_ok | 0.9500 | 0.2179 |
| planner/cold_text | hit_rate@10 | 0.0500 | 0.2179 |
| planner/cold_text | invented_ids | 0.0000 | 0.0000 |
| planner/cold_text | map@10 | 0.0071 | 0.0311 |
| planner/cold_text | mrr@10 | 0.0071 | 0.0311 |
| planner/cold_text | n_steps | 2.8500 | 0.6538 |
| planner/cold_text | ndcg@10 | 0.0167 | 0.0726 |
| planner/cold_text | precision@10 | 0.0050 | 0.0218 |
| planner/cold_text | recall@10 | 0.0500 | 0.2179 |
| planner/cold_text | reflections | 0.0000 | 0.0000 |
| planner/cold_text | task_success | 0.9000 | 0.3000 |
| planner/cold_text | tool_selection_ok | 0.9500 | 0.2179 |
| planner/constrained | answer_fallback | 0.0000 | 0.0000 |
| planner/constrained | answer_grounded | 1.0000 | 0.0000 |
| planner/constrained | answer_status_ok | 0.9250 | 0.2634 |
| planner/constrained | asked_clarification | 0.0000 | 0.0000 |
| planner/constrained | constraint_satisfaction | 0.9250 | 0.2634 |
| planner/constrained | first_attempt_ok | 0.9250 | 0.2634 |
| planner/constrained | hit_rate@10 | 0.3000 | 0.4583 |
| planner/constrained | invented_ids | 0.0000 | 0.0000 |
| planner/constrained | map@10 | 0.1634 | 0.3127 |
| planner/constrained | mrr@10 | 0.1634 | 0.3127 |
| planner/constrained | n_steps | 3.0000 | 0.0000 |
| planner/constrained | ndcg@10 | 0.1963 | 0.3329 |
| planner/constrained | precision@10 | 0.0300 | 0.0458 |
| planner/constrained | recall@10 | 0.3000 | 0.4583 |
| planner/constrained | reflections | 0.0000 | 0.0000 |
| planner/constrained | task_success | 0.9250 | 0.2634 |
| planner/constrained | tool_selection_ok | 1.0000 | 0.0000 |
| planner/descriptive | answer_fallback | 0.0000 | 0.0000 |
| planner/descriptive | answer_grounded | 1.0000 | 0.0000 |
| planner/descriptive | answer_status_ok | 0.4643 | 0.4987 |
| planner/descriptive | asked_clarification | 0.1122 | 0.3157 |
| planner/descriptive | first_attempt_ok | 0.5357 | 0.4987 |
| planner/descriptive | hit_rate@10 | 0.0510 | 0.2200 |
| planner/descriptive | invented_ids | 0.0306 | 0.1723 |
| planner/descriptive | map@10 | 0.0112 | 0.0513 |
| planner/descriptive | mrr@10 | 0.0112 | 0.0513 |
| planner/descriptive | n_steps | 1.5714 | 0.7954 |
| planner/descriptive | ndcg@10 | 0.0205 | 0.0896 |
| planner/descriptive | precision@10 | 0.0051 | 0.0220 |
| planner/descriptive | recall@10 | 0.0510 | 0.2200 |
| planner/descriptive | reflections | 0.0000 | 0.0000 |
| planner/descriptive | task_success | 0.4235 | 0.4941 |
| planner/descriptive | tool_selection_ok | 0.0000 | 0.0000 |
| planner/exclusion | answer_fallback | 0.0000 | 0.0000 |
| planner/exclusion | answer_grounded | 1.0000 | 0.0000 |
| planner/exclusion | answer_status_ok | 1.0000 | 0.0000 |
| planner/exclusion | asked_clarification | 0.0000 | 0.0000 |
| planner/exclusion | exclusion_compliance | 1.0000 | 0.0000 |
| planner/exclusion | first_attempt_ok | 1.0000 | 0.0000 |
| planner/exclusion | hit_rate@10 | 0.0000 | 0.0000 |
| planner/exclusion | invented_ids | 0.0000 | 0.0000 |
| planner/exclusion | map@10 | 0.0000 | 0.0000 |
| planner/exclusion | mrr@10 | 0.0000 | 0.0000 |
| planner/exclusion | n_steps | 3.0000 | 0.0000 |
| planner/exclusion | ndcg@10 | 0.0000 | 0.0000 |
| planner/exclusion | precision@10 | 0.0000 | 0.0000 |
| planner/exclusion | recall@10 | 0.0000 | 0.0000 |
| planner/exclusion | reflections | 0.0000 | 0.0000 |
| planner/exclusion | task_success | 1.0000 | 0.0000 |
| planner/exclusion | tool_selection_ok | 1.0000 | 0.0000 |
| planner/personalized | answer_fallback | 0.0000 | 0.0000 |
| planner/personalized | answer_grounded | 1.0000 | 0.0000 |
| planner/personalized | answer_status_ok | 1.0000 | 0.0000 |
| planner/personalized | asked_clarification | 0.0000 | 0.0000 |
| planner/personalized | first_attempt_ok | 1.0000 | 0.0000 |
| planner/personalized | hit_rate@10 | 0.0750 | 0.2634 |
| planner/personalized | invented_ids | 0.0000 | 0.0000 |
| planner/personalized | map@10 | 0.0069 | 0.0289 |
| planner/personalized | mrr@10 | 0.0275 | 0.1095 |
| planner/personalized | n_steps | 3.0500 | 0.3122 |
| planner/personalized | ndcg@10 | 0.0150 | 0.0565 |
| planner/personalized | precision@10 | 0.0075 | 0.0263 |
| planner/personalized | recall@10 | 0.0187 | 0.0684 |
| planner/personalized | reflections | 0.0000 | 0.0000 |
| planner/similar | answer_fallback | 0.0000 | 0.0000 |
| planner/similar | answer_grounded | 1.0000 | 0.0000 |
| planner/similar | answer_status_ok | 0.8500 | 0.3571 |
| planner/similar | asked_clarification | 0.0000 | 0.0000 |
| planner/similar | first_attempt_ok | 0.8500 | 0.3571 |
| planner/similar | hit_rate@10 | 0.0000 | 0.0000 |
| planner/similar | invented_ids | 0.0000 | 0.0000 |
| planner/similar | map@10 | 0.0000 | 0.0000 |
| planner/similar | mrr@10 | 0.0000 | 0.0000 |
| planner/similar | n_steps | 3.0000 | 0.0000 |
| planner/similar | ndcg@10 | 0.0000 | 0.0000 |
| planner/similar | precision@10 | 0.0000 | 0.0000 |
| planner/similar | recall@10 | 0.0000 | 0.0000 |
| planner/similar | reflections | 0.0000 | 0.0000 |
| planner/similar | task_success | 0.8500 | 0.3571 |
| planner/similar | tool_selection_ok | 1.0000 | 0.0000 |
| planner/unanswerable | answer_status_ok | 0.0000 | 0.0000 |
| planner/unanswerable | asked_clarification | 1.0000 | 0.0000 |
| planner/unanswerable | first_attempt_ok | 1.0000 | 0.0000 |
| planner/unanswerable | invented_ids | 0.0000 | 0.0000 |
| planner/unanswerable | n_steps | 0.0000 | 0.0000 |
| planner/unanswerable | reflections | 0.0000 | 0.0000 |
| planner/unanswerable | task_success | 1.0000 | 0.0000 |
| planner/unanswerable | tool_selection_ok | 1.0000 | 0.0000 |

## Confidence Intervals

Confidence Level: 95.0%

| Metric | Mean | Lower CI | Upper CI |
|--------|------|----------|----------|
| answer_fallback | 0.0000 | 0.0000 | 0.0000 |
| answer_grounded | 1.0000 | 1.0000 | 1.0000 |
| answer_status_ok | 0.6701 | 0.6211 | 0.7140 |
| asked_clarification | 0.0902 | 0.0619 | 0.1160 |
| constraint_satisfaction | 0.9167 | 0.8333 | 0.9833 |
| exclusion_compliance | 1.0000 | 1.0000 | 1.0000 |
| first_attempt_ok | 0.7397 | 0.6985 | 0.7810 |
| hit_rate@10 | 0.0741 | 0.0484 | 0.1026 |
| invented_ids | 0.0155 | 0.0052 | 0.0309 |
| map@10 | 0.0261 | 0.0139 | 0.0396 |
| mrr@10 | 0.0284 | 0.0167 | 0.0428 |
| n_steps | 2.1830 | 2.0851 | 2.2810 |
| ndcg@10 | 0.0365 | 0.0224 | 0.0517 |
| precision@10 | 0.0074 | 0.0046 | 0.0103 |
| recall@10 | 0.0677 | 0.0420 | 0.0928 |
| reflections | 0.0000 | 0.0000 | 0.0000 |
| task_success | 0.6437 | 0.5920 | 0.6983 |
| tool_selection_ok | 0.4339 | 0.3821 | 0.4856 |

## Failure Analysis

**Total Failures**: 124

- **planner:similar-sparse-9**: task_success=False
- **planner:similar-sparse-15**: task_success=False
- **planner:similar-warm-3**: task_success=False
- **planner:similar-warm-6**: task_success=False
- **planner:similar-warm-13**: task_success=False
- **planner:similar-warm-14**: task_success=False
- **planner:constrained-sparse-5**: task_success=False
- **planner:constrained-sparse-10**: task_success=False
- **planner:constrained-warm-1**: task_success=False
- **planner:cold_text-cold-5**: task_success=False
- ... and 114 more failures
