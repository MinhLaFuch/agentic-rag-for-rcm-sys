# Agent Evaluation Report

**Generated**: 2026-11-29T19:48:12.306182+00:00

## Executive Summary

- **scored_rows**: 348
- **requests**: 348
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
| planner/cold_text | answer_status_ok | 0.9500 | 0.2179 |
| planner/cold_text | asked_clarification | 0.0000 | 0.0000 |
| planner/cold_text | constraint_satisfaction | 0.9500 | 0.2179 |
| planner/cold_text | first_attempt_ok | 0.9500 | 0.2179 |
| planner/cold_text | hit_rate@10 | 0.1000 | 0.3000 |
| planner/cold_text | invented_ids | 0.0000 | 0.0000 |
| planner/cold_text | map@10 | 0.0127 | 0.0384 |
| planner/cold_text | mrr@10 | 0.0127 | 0.0384 |
| planner/cold_text | n_steps | 3.0000 | 0.0000 |
| planner/cold_text | ndcg@10 | 0.0317 | 0.0953 |
| planner/cold_text | precision@10 | 0.0100 | 0.0300 |
| planner/cold_text | recall@10 | 0.1000 | 0.3000 |
| planner/cold_text | reflections | 0.0000 | 0.0000 |
| planner/cold_text | task_success | 0.9500 | 0.2179 |
| planner/cold_text | tool_selection_ok | 1.0000 | 0.0000 |
| planner/descriptive | answer_status_ok | 0.0000 | 0.0000 |
| planner/descriptive | asked_clarification | 0.2806 | 0.4493 |
| planner/descriptive | first_attempt_ok | 0.2806 | 0.4493 |
| planner/descriptive | hit_rate@10 | 0.0000 | 0.0000 |
| planner/descriptive | invented_ids | 0.0000 | 0.0000 |
| planner/descriptive | map@10 | 0.0000 | 0.0000 |
| planner/descriptive | mrr@10 | 0.0000 | 0.0000 |
| planner/descriptive | n_steps | 0.9031 | 0.6745 |
| planner/descriptive | ndcg@10 | 0.0000 | 0.0000 |
| planner/descriptive | precision@10 | 0.0000 | 0.0000 |
| planner/descriptive | recall@10 | 0.0000 | 0.0000 |
| planner/descriptive | reflections | 0.0153 | 0.1228 |
| planner/descriptive | task_success | 0.0000 | 0.0000 |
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
| planner/personalized | hit_rate@10 | 0.0500 | 0.2179 |
| planner/personalized | invented_ids | 0.0000 | 0.0000 |
| planner/personalized | map@10 | 0.0063 | 0.0288 |
| planner/personalized | mrr@10 | 0.0250 | 0.1090 |
| planner/personalized | n_steps | 3.0000 | 0.0000 |
| planner/personalized | ndcg@10 | 0.0122 | 0.0544 |
| planner/personalized | precision@10 | 0.0050 | 0.0218 |
| planner/personalized | recall@10 | 0.0125 | 0.0576 |
| planner/personalized | reflections | 0.0000 | 0.0000 |
| planner/similar | answer_fallback | 0.0000 | 0.0000 |
| planner/similar | answer_grounded | 1.0000 | 0.0000 |
| planner/similar | answer_status_ok | 0.8750 | 0.3307 |
| planner/similar | asked_clarification | 0.0250 | 0.1561 |
| planner/similar | first_attempt_ok | 0.8500 | 0.3571 |
| planner/similar | hit_rate@10 | 0.0000 | 0.0000 |
| planner/similar | invented_ids | 0.0000 | 0.0000 |
| planner/similar | map@10 | 0.0000 | 0.0000 |
| planner/similar | mrr@10 | 0.0000 | 0.0000 |
| planner/similar | n_steps | 2.8750 | 0.5562 |
| planner/similar | ndcg@10 | 0.0000 | 0.0000 |
| planner/similar | precision@10 | 0.0000 | 0.0000 |
| planner/similar | recall@10 | 0.0000 | 0.0000 |
| planner/similar | reflections | 0.1500 | 0.3571 |
| planner/similar | task_success | 0.8750 | 0.3307 |
| planner/similar | tool_selection_ok | 0.9250 | 0.2634 |
| planner/unanswerable | answer_status_ok | 0.0000 | 0.0000 |
| planner/unanswerable | asked_clarification | 1.0000 | 0.0000 |
| planner/unanswerable | first_attempt_ok | 0.0000 | 0.0000 |
| planner/unanswerable | invented_ids | 0.0000 | 0.0000 |
| planner/unanswerable | n_steps | 0.0000 | 0.0000 |
| planner/unanswerable | reflections | 1.0000 | 0.0000 |
| planner/unanswerable | task_success | 1.0000 | 0.0000 |
| planner/unanswerable | tool_selection_ok | 1.0000 | 0.0000 |

## Multi-turn Analysis

- **Turn Success Rate**: 100.00%
- **Conversation Success Rate**: 100.00%
- **Context Retention**: 1.0000

## Confidence Intervals

Confidence Level: 95.0%

| Metric | Mean | Lower CI | Upper CI |
|--------|------|----------|----------|
| answer_fallback | 0.0000 | 0.0000 | 0.0000 |
| answer_grounded | 1.0000 | 1.0000 | 1.0000 |
| answer_status_ok | 0.3851 | 0.3362 | 0.4368 |
| asked_clarification | 0.1954 | 0.1552 | 0.2385 |
| constraint_satisfaction | 0.9500 | 0.8500 | 1.0000 |
| exclusion_compliance | 1.0000 | 1.0000 | 1.0000 |
| first_attempt_ok | 0.5575 | 0.5057 | 0.6092 |
| hit_rate@10 | 0.0129 | 0.0032 | 0.0257 |
| invented_ids | 0.0000 | 0.0000 | 0.0000 |
| map@10 | 0.0016 | 0.0003 | 0.0035 |
| mrr@10 | 0.0040 | 0.0004 | 0.0091 |
| n_steps | 1.7011 | 1.5775 | 1.8305 |
| ndcg@10 | 0.0036 | 0.0006 | 0.0075 |
| precision@10 | 0.0013 | 0.0003 | 0.0026 |
| recall@10 | 0.0080 | 0.0005 | 0.0182 |
| reflections | 0.0431 | 0.0230 | 0.0661 |
| task_success | 0.3442 | 0.2890 | 0.3961 |
| tool_selection_ok | 0.3539 | 0.3019 | 0.4027 |

## Failure Analysis

**Total Failures**: 202

- **planner:similar-sparse-9**: task_success=False
- **planner:similar-sparse-15**: task_success=False
- **planner:similar-warm-3**: task_success=False
- **planner:similar-warm-6**: task_success=False
- **planner:similar-warm-13**: task_success=False
- **planner:cold_text-cold-6**: task_success=False
- **planner:descriptive-sparse-0**: task_success=False
- **planner:descriptive-warm-0**: task_success=False
- **planner:descriptive-warm-1**: task_success=False
- **planner:descriptive-cold-0**: task_success=False
- ... and 192 more failures
