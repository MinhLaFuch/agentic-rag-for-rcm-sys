# Agent Evaluation Report

**Generated**: 2026-11-30T12:11:50.945004+00:00

## Executive Summary

- **scored_rows**: 348
- **requests**: 348
- **agents**: planner_memory
- **k**: 10

## Request Kind Analysis

| Request Kind | Metric | Mean | Std |
|--------------|--------|------|-----|
| planner_memory/ambiguous | answer_status_ok | 0.0000 | 0.0000 |
| planner_memory/ambiguous | asked_clarification | 1.0000 | 0.0000 |
| planner_memory/ambiguous | first_attempt_ok | 1.0000 | 0.0000 |
| planner_memory/ambiguous | invented_ids | 0.0000 | 0.0000 |
| planner_memory/ambiguous | n_steps | 0.0000 | 0.0000 |
| planner_memory/ambiguous | reflections | 0.0000 | 0.0000 |
| planner_memory/ambiguous | task_success | 1.0000 | 0.0000 |
| planner_memory/ambiguous | tool_selection_ok | 1.0000 | 0.0000 |
| planner_memory/cold_text | answer_fallback | 0.0000 | 0.0000 |
| planner_memory/cold_text | answer_grounded | 1.0000 | 0.0000 |
| planner_memory/cold_text | answer_status_ok | 0.9500 | 0.2179 |
| planner_memory/cold_text | asked_clarification | 0.0000 | 0.0000 |
| planner_memory/cold_text | constraint_satisfaction | 0.9500 | 0.2179 |
| planner_memory/cold_text | first_attempt_ok | 0.9500 | 0.2179 |
| planner_memory/cold_text | hit_rate@10 | 0.1000 | 0.3000 |
| planner_memory/cold_text | invented_ids | 0.0000 | 0.0000 |
| planner_memory/cold_text | map@10 | 0.0127 | 0.0384 |
| planner_memory/cold_text | mrr@10 | 0.0127 | 0.0384 |
| planner_memory/cold_text | n_steps | 3.3500 | 0.4770 |
| planner_memory/cold_text | ndcg@10 | 0.0317 | 0.0953 |
| planner_memory/cold_text | precision@10 | 0.0100 | 0.0300 |
| planner_memory/cold_text | recall@10 | 0.1000 | 0.3000 |
| planner_memory/cold_text | reflections | 0.0000 | 0.0000 |
| planner_memory/cold_text | task_success | 0.9500 | 0.2179 |
| planner_memory/cold_text | tool_selection_ok | 1.0000 | 0.0000 |
| planner_memory/descriptive | answer_fallback | 0.0000 | 0.0000 |
| planner_memory/descriptive | answer_grounded | 1.0000 | 0.0000 |
| planner_memory/descriptive | answer_status_ok | 0.0255 | 0.1577 |
| planner_memory/descriptive | asked_clarification | 0.0051 | 0.0712 |
| planner_memory/descriptive | first_attempt_ok | 0.0051 | 0.0712 |
| planner_memory/descriptive | hit_rate@10 | 0.0000 | 0.0000 |
| planner_memory/descriptive | invented_ids | 0.0000 | 0.0000 |
| planner_memory/descriptive | map@10 | 0.0000 | 0.0000 |
| planner_memory/descriptive | mrr@10 | 0.0000 | 0.0000 |
| planner_memory/descriptive | n_steps | 1.1786 | 0.4446 |
| planner_memory/descriptive | ndcg@10 | 0.0000 | 0.0000 |
| planner_memory/descriptive | precision@10 | 0.0000 | 0.0000 |
| planner_memory/descriptive | recall@10 | 0.0000 | 0.0000 |
| planner_memory/descriptive | reflections | 0.1276 | 0.3336 |
| planner_memory/descriptive | task_success | 0.0000 | 0.0000 |
| planner_memory/descriptive | tool_selection_ok | 0.0051 | 0.0712 |
| planner_memory/exclusion | answer_fallback | 0.0000 | 0.0000 |
| planner_memory/exclusion | answer_grounded | 1.0000 | 0.0000 |
| planner_memory/exclusion | answer_status_ok | 0.4250 | 0.4943 |
| planner_memory/exclusion | asked_clarification | 0.0000 | 0.0000 |
| planner_memory/exclusion | exclusion_compliance | 1.0000 | 0.0000 |
| planner_memory/exclusion | first_attempt_ok | 0.4000 | 0.4899 |
| planner_memory/exclusion | hit_rate@10 | 0.0000 | 0.0000 |
| planner_memory/exclusion | invented_ids | 0.0000 | 0.0000 |
| planner_memory/exclusion | map@10 | 0.0000 | 0.0000 |
| planner_memory/exclusion | mrr@10 | 0.0000 | 0.0000 |
| planner_memory/exclusion | n_steps | 4.0000 | 0.0000 |
| planner_memory/exclusion | ndcg@10 | 0.0000 | 0.0000 |
| planner_memory/exclusion | precision@10 | 0.0000 | 0.0000 |
| planner_memory/exclusion | recall@10 | 0.0000 | 0.0000 |
| planner_memory/exclusion | reflections | 0.3250 | 0.4684 |
| planner_memory/exclusion | task_success | 0.4250 | 0.4943 |
| planner_memory/exclusion | tool_selection_ok | 1.0000 | 0.0000 |
| planner_memory/personalized | answer_fallback | 0.0000 | 0.0000 |
| planner_memory/personalized | answer_grounded | 1.0000 | 0.0000 |
| planner_memory/personalized | answer_status_ok | 0.2500 | 0.4330 |
| planner_memory/personalized | asked_clarification | 0.0000 | 0.0000 |
| planner_memory/personalized | first_attempt_ok | 0.0500 | 0.2179 |
| planner_memory/personalized | hit_rate@10 | 0.0000 | 0.0000 |
| planner_memory/personalized | invented_ids | 0.0000 | 0.0000 |
| planner_memory/personalized | map@10 | 0.0000 | 0.0000 |
| planner_memory/personalized | mrr@10 | 0.0000 | 0.0000 |
| planner_memory/personalized | n_steps | 4.1500 | 0.3571 |
| planner_memory/personalized | ndcg@10 | 0.0000 | 0.0000 |
| planner_memory/personalized | precision@10 | 0.0000 | 0.0000 |
| planner_memory/personalized | recall@10 | 0.0000 | 0.0000 |
| planner_memory/personalized | reflections | 0.8500 | 0.3571 |
| planner_memory/personalized | task_success | 0.1000 | 0.3000 |
| planner_memory/personalized | tool_selection_ok | 0.9000 | 0.3000 |
| planner_memory/similar | answer_fallback | 0.0000 | 0.0000 |
| planner_memory/similar | answer_grounded | 1.0000 | 0.0000 |
| planner_memory/similar | answer_status_ok | 0.9000 | 0.3000 |
| planner_memory/similar | asked_clarification | 0.0000 | 0.0000 |
| planner_memory/similar | first_attempt_ok | 0.8500 | 0.3571 |
| planner_memory/similar | hit_rate@10 | 0.0000 | 0.0000 |
| planner_memory/similar | invented_ids | 0.0000 | 0.0000 |
| planner_memory/similar | map@10 | 0.0000 | 0.0000 |
| planner_memory/similar | mrr@10 | 0.0000 | 0.0000 |
| planner_memory/similar | n_steps | 3.1750 | 0.4409 |
| planner_memory/similar | ndcg@10 | 0.0000 | 0.0000 |
| planner_memory/similar | precision@10 | 0.0000 | 0.0000 |
| planner_memory/similar | recall@10 | 0.0000 | 0.0000 |
| planner_memory/similar | reflections | 0.1500 | 0.3571 |
| planner_memory/similar | task_success | 0.8750 | 0.3307 |
| planner_memory/similar | tool_selection_ok | 0.9750 | 0.1561 |
| planner_memory/unanswerable | answer_status_ok | 0.0000 | 0.0000 |
| planner_memory/unanswerable | asked_clarification | 0.5000 | 0.5000 |
| planner_memory/unanswerable | first_attempt_ok | 0.0000 | 0.0000 |
| planner_memory/unanswerable | invented_ids | 0.0000 | 0.0000 |
| planner_memory/unanswerable | n_steps | 2.0000 | 2.0000 |
| planner_memory/unanswerable | reflections | 1.0000 | 0.0000 |
| planner_memory/unanswerable | task_success | 0.5000 | 0.5000 |
| planner_memory/unanswerable | tool_selection_ok | 1.0000 | 0.0000 |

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
| answer_status_ok | 0.2500 | 0.2040 | 0.2989 |
| asked_clarification | 0.0287 | 0.0143 | 0.0489 |
| constraint_satisfaction | 0.9500 | 0.8500 | 1.0000 |
| exclusion_compliance | 1.0000 | 1.0000 | 1.0000 |
| first_attempt_ok | 0.2241 | 0.1810 | 0.2701 |
| hit_rate@10 | 0.0064 | 0.0000 | 0.0161 |
| invented_ids | 0.0000 | 0.0000 | 0.0000 |
| map@10 | 0.0008 | 0.0000 | 0.0021 |
| mrr@10 | 0.0008 | 0.0000 | 0.0021 |
| n_steps | 2.1925 | 2.0517 | 2.3363 |
| ndcg@10 | 0.0020 | 0.0000 | 0.0053 |
| precision@10 | 0.0006 | 0.0000 | 0.0016 |
| recall@10 | 0.0064 | 0.0000 | 0.0161 |
| reflections | 0.2414 | 0.1954 | 0.2845 |
| task_success | 0.2414 | 0.1954 | 0.2846 |
| tool_selection_ok | 0.4253 | 0.3736 | 0.4770 |

## Failure Analysis

**Total Failures**: 264

- **planner_memory:similar-sparse-9**: task_success=False
- **planner_memory:similar-sparse-15**: task_success=False
- **planner_memory:similar-warm-6**: task_success=False
- **planner_memory:similar-warm-13**: task_success=False
- **planner_memory:similar-warm-14**: task_success=False
- **planner_memory:personalized-sparse-0**: task_success=False
- **planner_memory:personalized-sparse-1**: task_success=False
- **planner_memory:personalized-sparse-3**: task_success=False
- **planner_memory:personalized-sparse-4**: task_success=False
- **planner_memory:personalized-sparse-5**: task_success=False
- ... and 254 more failures
