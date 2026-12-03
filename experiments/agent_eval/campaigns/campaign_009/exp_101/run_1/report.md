# Agent Evaluation Report

**Generated**: 2026-11-30T08:03:09.615144+00:00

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
| planner_memory/descriptive | answer_status_ok | 0.6276 | 0.4835 |
| planner_memory/descriptive | asked_clarification | 0.0153 | 0.1228 |
| planner_memory/descriptive | first_attempt_ok | 0.6327 | 0.4821 |
| planner_memory/descriptive | hit_rate@10 | 0.0867 | 0.2814 |
| planner_memory/descriptive | invented_ids | 0.0000 | 0.0000 |
| planner_memory/descriptive | map@10 | 0.0283 | 0.1224 |
| planner_memory/descriptive | mrr@10 | 0.0283 | 0.1224 |
| planner_memory/descriptive | n_steps | 1.5969 | 0.5766 |
| planner_memory/descriptive | ndcg@10 | 0.0418 | 0.1498 |
| planner_memory/descriptive | precision@10 | 0.0087 | 0.0281 |
| planner_memory/descriptive | recall@10 | 0.0867 | 0.2814 |
| planner_memory/descriptive | reflections | 0.0000 | 0.0000 |
| planner_memory/descriptive | task_success | 0.6173 | 0.4860 |
| planner_memory/descriptive | tool_selection_ok | 0.0000 | 0.0000 |
| planner_memory/exclusion | answer_fallback | 0.0000 | 0.0000 |
| planner_memory/exclusion | answer_grounded | 1.0000 | 0.0000 |
| planner_memory/exclusion | answer_status_ok | 0.4500 | 0.4975 |
| planner_memory/exclusion | asked_clarification | 0.0000 | 0.0000 |
| planner_memory/exclusion | exclusion_compliance | 1.0000 | 0.0000 |
| planner_memory/exclusion | first_attempt_ok | 0.4250 | 0.4943 |
| planner_memory/exclusion | hit_rate@10 | 0.0000 | 0.0000 |
| planner_memory/exclusion | invented_ids | 0.0500 | 0.3122 |
| planner_memory/exclusion | map@10 | 0.0000 | 0.0000 |
| planner_memory/exclusion | mrr@10 | 0.0000 | 0.0000 |
| planner_memory/exclusion | n_steps | 2.9250 | 1.8081 |
| planner_memory/exclusion | ndcg@10 | 0.0000 | 0.0000 |
| planner_memory/exclusion | precision@10 | 0.0000 | 0.0000 |
| planner_memory/exclusion | recall@10 | 0.0000 | 0.0000 |
| planner_memory/exclusion | reflections | 0.0000 | 0.0000 |
| planner_memory/exclusion | task_success | 0.4250 | 0.4943 |
| planner_memory/exclusion | tool_selection_ok | 0.7250 | 0.4465 |
| planner_memory/personalized | answer_fallback | 0.0000 | 0.0000 |
| planner_memory/personalized | answer_grounded | 1.0000 | 0.0000 |
| planner_memory/personalized | answer_status_ok | 0.5750 | 0.4943 |
| planner_memory/personalized | asked_clarification | 0.0000 | 0.0000 |
| planner_memory/personalized | first_attempt_ok | 0.0500 | 0.2179 |
| planner_memory/personalized | hit_rate@10 | 0.0000 | 0.0000 |
| planner_memory/personalized | invented_ids | 0.0000 | 0.0000 |
| planner_memory/personalized | map@10 | 0.0000 | 0.0000 |
| planner_memory/personalized | mrr@10 | 0.0000 | 0.0000 |
| planner_memory/personalized | n_steps | 4.5250 | 0.4994 |
| planner_memory/personalized | ndcg@10 | 0.0000 | 0.0000 |
| planner_memory/personalized | precision@10 | 0.0000 | 0.0000 |
| planner_memory/personalized | recall@10 | 0.0000 | 0.0000 |
| planner_memory/personalized | reflections | 0.0000 | 0.0000 |
| planner_memory/personalized | task_success | 0.0500 | 0.2179 |
| planner_memory/personalized | tool_selection_ok | 0.9500 | 0.2179 |
| planner_memory/similar | answer_fallback | 0.0000 | 0.0000 |
| planner_memory/similar | answer_grounded | 1.0000 | 0.0000 |
| planner_memory/similar | answer_status_ok | 0.8500 | 0.3571 |
| planner_memory/similar | asked_clarification | 0.0000 | 0.0000 |
| planner_memory/similar | first_attempt_ok | 0.8500 | 0.3571 |
| planner_memory/similar | hit_rate@10 | 0.0000 | 0.0000 |
| planner_memory/similar | invented_ids | 0.0000 | 0.0000 |
| planner_memory/similar | map@10 | 0.0000 | 0.0000 |
| planner_memory/similar | mrr@10 | 0.0000 | 0.0000 |
| planner_memory/similar | n_steps | 3.2250 | 0.4176 |
| planner_memory/similar | ndcg@10 | 0.0000 | 0.0000 |
| planner_memory/similar | precision@10 | 0.0000 | 0.0000 |
| planner_memory/similar | recall@10 | 0.0000 | 0.0000 |
| planner_memory/similar | reflections | 0.0000 | 0.0000 |
| planner_memory/similar | task_success | 0.8500 | 0.3571 |
| planner_memory/similar | tool_selection_ok | 1.0000 | 0.0000 |
| planner_memory/unanswerable | answer_status_ok | 0.0000 | 0.0000 |
| planner_memory/unanswerable | asked_clarification | 1.0000 | 0.0000 |
| planner_memory/unanswerable | first_attempt_ok | 1.0000 | 0.0000 |
| planner_memory/unanswerable | invented_ids | 0.0000 | 0.0000 |
| planner_memory/unanswerable | n_steps | 0.0000 | 0.0000 |
| planner_memory/unanswerable | reflections | 0.0000 | 0.0000 |
| planner_memory/unanswerable | task_success | 1.0000 | 0.0000 |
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
| answer_status_ok | 0.6236 | 0.5747 | 0.6782 |
| asked_clarification | 0.0431 | 0.0230 | 0.0661 |
| constraint_satisfaction | 0.9500 | 0.8500 | 1.0000 |
| exclusion_compliance | 1.0000 | 1.0000 | 1.0000 |
| first_attempt_ok | 0.5977 | 0.5460 | 0.6466 |
| hit_rate@10 | 0.0611 | 0.0354 | 0.0900 |
| invented_ids | 0.0057 | 0.0000 | 0.0172 |
| map@10 | 0.0186 | 0.0087 | 0.0305 |
| mrr@10 | 0.0186 | 0.0090 | 0.0302 |
| n_steps | 2.3190 | 2.1667 | 2.4770 |
| ndcg@10 | 0.0284 | 0.0159 | 0.0431 |
| precision@10 | 0.0061 | 0.0035 | 0.0087 |
| recall@10 | 0.0611 | 0.0354 | 0.0868 |
| reflections | 0.0000 | 0.0000 | 0.0000 |
| task_success | 0.5891 | 0.5374 | 0.6408 |
| tool_selection_ok | 0.3994 | 0.3448 | 0.4511 |

## Failure Analysis

**Total Failures**: 143

- **planner_memory:similar-sparse-9**: task_success=False
- **planner_memory:similar-sparse-15**: task_success=False
- **planner_memory:similar-warm-3**: task_success=False
- **planner_memory:similar-warm-6**: task_success=False
- **planner_memory:similar-warm-13**: task_success=False
- **planner_memory:similar-warm-14**: task_success=False
- **planner_memory:personalized-sparse-0**: task_success=False
- **planner_memory:personalized-sparse-2**: task_success=False
- **planner_memory:personalized-sparse-3**: task_success=False
- **planner_memory:personalized-sparse-4**: task_success=False
- ... and 133 more failures
