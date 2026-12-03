# Agent Evaluation Report

**Generated**: 2026-11-30T07:07:13.539140+00:00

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
| planner/descriptive | answer_fallback | 0.0000 | 0.0000 |
| planner/descriptive | answer_grounded | 1.0000 | 0.0000 |
| planner/descriptive | answer_status_ok | 0.8980 | 0.3027 |
| planner/descriptive | asked_clarification | 0.0306 | 0.1723 |
| planner/descriptive | first_attempt_ok | 0.6224 | 0.4848 |
| planner/descriptive | hit_rate@10 | 0.0918 | 0.2888 |
| planner/descriptive | invented_ids | 0.0000 | 0.0000 |
| planner/descriptive | map@10 | 0.0362 | 0.1457 |
| planner/descriptive | mrr@10 | 0.0362 | 0.1457 |
| planner/descriptive | n_steps | 1.5816 | 0.6132 |
| planner/descriptive | ndcg@10 | 0.0493 | 0.1704 |
| planner/descriptive | precision@10 | 0.0092 | 0.0289 |
| planner/descriptive | recall@10 | 0.0918 | 0.2888 |
| planner/descriptive | reflections | 0.3163 | 0.4650 |
| planner/descriptive | task_success | 0.8673 | 0.3392 |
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
| planner/personalized | n_steps | 3.0000 | 0.0000 |
| planner/personalized | ndcg@10 | 0.0150 | 0.0565 |
| planner/personalized | precision@10 | 0.0075 | 0.0263 |
| planner/personalized | recall@10 | 0.0187 | 0.0684 |
| planner/personalized | reflections | 0.0000 | 0.0000 |
| planner/similar | answer_fallback | 0.0000 | 0.0000 |
| planner/similar | answer_grounded | 1.0000 | 0.0000 |
| planner/similar | answer_status_ok | 0.9500 | 0.2179 |
| planner/similar | asked_clarification | 0.0000 | 0.0000 |
| planner/similar | first_attempt_ok | 0.8500 | 0.3571 |
| planner/similar | hit_rate@10 | 0.0000 | 0.0000 |
| planner/similar | invented_ids | 0.0000 | 0.0000 |
| planner/similar | map@10 | 0.0000 | 0.0000 |
| planner/similar | mrr@10 | 0.0000 | 0.0000 |
| planner/similar | n_steps | 2.9750 | 0.3527 |
| planner/similar | ndcg@10 | 0.0000 | 0.0000 |
| planner/similar | precision@10 | 0.0000 | 0.0000 |
| planner/similar | recall@10 | 0.0000 | 0.0000 |
| planner/similar | reflections | 0.1500 | 0.3571 |
| planner/similar | task_success | 0.9500 | 0.2179 |
| planner/similar | tool_selection_ok | 0.9250 | 0.2634 |
| planner/unanswerable | answer_status_ok | 0.0000 | 0.0000 |
| planner/unanswerable | asked_clarification | 1.0000 | 0.0000 |
| planner/unanswerable | first_attempt_ok | 1.0000 | 0.0000 |
| planner/unanswerable | invented_ids | 0.0000 | 0.0000 |
| planner/unanswerable | n_steps | 0.0000 | 0.0000 |
| planner/unanswerable | reflections | 0.0000 | 0.0000 |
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
| answer_status_ok | 0.8994 | 0.8649 | 0.9310 |
| asked_clarification | 0.0517 | 0.0287 | 0.0747 |
| constraint_satisfaction | 0.9500 | 0.8500 | 1.0000 |
| exclusion_compliance | 1.0000 | 1.0000 | 1.0000 |
| first_attempt_ok | 0.7672 | 0.7241 | 0.8103 |
| hit_rate@10 | 0.0740 | 0.0482 | 0.1061 |
| invented_ids | 0.0000 | 0.0000 | 0.0000 |
| map@10 | 0.0245 | 0.0132 | 0.0386 |
| mrr@10 | 0.0272 | 0.0148 | 0.0421 |
| n_steps | 2.0948 | 2.0057 | 2.1868 |
| ndcg@10 | 0.0350 | 0.0196 | 0.0528 |
| precision@10 | 0.0074 | 0.0045 | 0.0103 |
| recall@10 | 0.0667 | 0.0399 | 0.0962 |
| reflections | 0.1954 | 0.1552 | 0.2414 |
| task_success | 0.9058 | 0.8734 | 0.9351 |
| tool_selection_ok | 0.3539 | 0.3051 | 0.4091 |

## Failure Analysis

**Total Failures**: 29

- **planner:similar-sparse-9**: task_success=False
- **planner:similar-sparse-15**: task_success=False
- **planner:cold_text-cold-6**: task_success=False
- **planner:descriptive-sparse-1**: task_success=False
- **planner:descriptive-sparse-2**: task_success=False
- **planner:descriptive-sparse-5**: task_success=False
- **planner:descriptive-sparse-6**: task_success=False
- **planner:descriptive-sparse-13**: task_success=False
- **planner:descriptive-sparse-21**: task_success=False
- **planner:descriptive-sparse-23**: task_success=False
- ... and 19 more failures
