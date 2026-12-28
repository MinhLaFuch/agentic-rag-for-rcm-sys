# Agent Evaluation Report

**Generated**: 2026-11-30T18:00:45.177010+00:00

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
| planner_memory/cold_text | n_steps | 3.2000 | 0.5099 |
| planner_memory/cold_text | ndcg@10 | 0.0317 | 0.0953 |
| planner_memory/cold_text | precision@10 | 0.0100 | 0.0300 |
| planner_memory/cold_text | recall@10 | 0.1000 | 0.3000 |
| planner_memory/cold_text | reflections | 0.0000 | 0.0000 |
| planner_memory/cold_text | task_success | 0.9500 | 0.2179 |
| planner_memory/cold_text | tool_selection_ok | 0.9500 | 0.2179 |
| planner_memory/descriptive | answer_fallback | 0.0000 | 0.0000 |
| planner_memory/descriptive | answer_grounded | 1.0000 | 0.0000 |
| planner_memory/descriptive | answer_status_ok | 0.8622 | 0.3446 |
| planner_memory/descriptive | asked_clarification | 0.0102 | 0.1005 |
| planner_memory/descriptive | first_attempt_ok | 0.6480 | 0.4776 |
| planner_memory/descriptive | hit_rate@10 | 0.0918 | 0.2888 |
| planner_memory/descriptive | invented_ids | 0.0051 | 0.0712 |
| planner_memory/descriptive | map@10 | 0.0337 | 0.1297 |
| planner_memory/descriptive | mrr@10 | 0.0337 | 0.1297 |
| planner_memory/descriptive | n_steps | 1.7347 | 0.5161 |
| planner_memory/descriptive | ndcg@10 | 0.0477 | 0.1607 |
| planner_memory/descriptive | precision@10 | 0.0092 | 0.0289 |
| planner_memory/descriptive | recall@10 | 0.0918 | 0.2888 |
| planner_memory/descriptive | reflections | 0.3061 | 0.4609 |
| planner_memory/descriptive | task_success | 0.8571 | 0.3499 |
| planner_memory/descriptive | tool_selection_ok | 0.0000 | 0.0000 |
| planner_memory/exclusion | answer_fallback | 0.0000 | 0.0000 |
| planner_memory/exclusion | answer_grounded | 1.0000 | 0.0000 |
| planner_memory/exclusion | answer_status_ok | 0.5750 | 0.4943 |
| planner_memory/exclusion | asked_clarification | 0.0000 | 0.0000 |
| planner_memory/exclusion | exclusion_compliance | 1.0000 | 0.0000 |
| planner_memory/exclusion | first_attempt_ok | 0.5250 | 0.4994 |
| planner_memory/exclusion | hit_rate@10 | 0.0000 | 0.0000 |
| planner_memory/exclusion | invented_ids | 0.0250 | 0.1561 |
| planner_memory/exclusion | map@10 | 0.0000 | 0.0000 |
| planner_memory/exclusion | mrr@10 | 0.0000 | 0.0000 |
| planner_memory/exclusion | n_steps | 3.5750 | 1.2018 |
| planner_memory/exclusion | ndcg@10 | 0.0000 | 0.0000 |
| planner_memory/exclusion | precision@10 | 0.0000 | 0.0000 |
| planner_memory/exclusion | recall@10 | 0.0000 | 0.0000 |
| planner_memory/exclusion | reflections | 0.1250 | 0.3307 |
| planner_memory/exclusion | task_success | 0.5750 | 0.4943 |
| planner_memory/exclusion | tool_selection_ok | 0.8750 | 0.3307 |
| planner_memory/personalized | answer_fallback | 0.0000 | 0.0000 |
| planner_memory/personalized | answer_grounded | 1.0000 | 0.0000 |
| planner_memory/personalized | answer_status_ok | 0.6500 | 0.4770 |
| planner_memory/personalized | asked_clarification | 0.0000 | 0.0000 |
| planner_memory/personalized | first_attempt_ok | 0.1250 | 0.3307 |
| planner_memory/personalized | hit_rate@10 | 0.0000 | 0.0000 |
| planner_memory/personalized | invented_ids | 0.0000 | 0.0000 |
| planner_memory/personalized | map@10 | 0.0000 | 0.0000 |
| planner_memory/personalized | mrr@10 | 0.0000 | 0.0000 |
| planner_memory/personalized | n_steps | 4.3500 | 1.1079 |
| planner_memory/personalized | ndcg@10 | 0.0000 | 0.0000 |
| planner_memory/personalized | precision@10 | 0.0000 | 0.0000 |
| planner_memory/personalized | recall@10 | 0.0000 | 0.0000 |
| planner_memory/personalized | reflections | 0.5250 | 0.4994 |
| planner_memory/personalized | task_success | 0.1500 | 0.3571 |
| planner_memory/personalized | tool_selection_ok | 0.8500 | 0.3571 |
| planner_memory/similar | answer_fallback | 0.0000 | 0.0000 |
| planner_memory/similar | answer_grounded | 1.0000 | 0.0000 |
| planner_memory/similar | answer_status_ok | 0.9000 | 0.3000 |
| planner_memory/similar | asked_clarification | 0.0250 | 0.1561 |
| planner_memory/similar | first_attempt_ok | 0.8500 | 0.3571 |
| planner_memory/similar | hit_rate@10 | 0.0000 | 0.0000 |
| planner_memory/similar | invented_ids | 0.0000 | 0.0000 |
| planner_memory/similar | map@10 | 0.0000 | 0.0000 |
| planner_memory/similar | mrr@10 | 0.0000 | 0.0000 |
| planner_memory/similar | n_steps | 3.0500 | 0.5895 |
| planner_memory/similar | ndcg@10 | 0.0000 | 0.0000 |
| planner_memory/similar | precision@10 | 0.0000 | 0.0000 |
| planner_memory/similar | recall@10 | 0.0000 | 0.0000 |
| planner_memory/similar | reflections | 0.1500 | 0.3571 |
| planner_memory/similar | task_success | 0.9000 | 0.3000 |
| planner_memory/similar | tool_selection_ok | 0.9250 | 0.2634 |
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
| answer_status_ok | 0.7845 | 0.7385 | 0.8247 |
| asked_clarification | 0.0431 | 0.0230 | 0.0662 |
| constraint_satisfaction | 0.9500 | 0.8500 | 1.0000 |
| exclusion_compliance | 1.0000 | 1.0000 | 1.0000 |
| first_attempt_ok | 0.6264 | 0.5776 | 0.6753 |
| hit_rate@10 | 0.0643 | 0.0386 | 0.0932 |
| invented_ids | 0.0057 | 0.0000 | 0.0144 |
| map@10 | 0.0220 | 0.0119 | 0.0334 |
| mrr@10 | 0.0220 | 0.0112 | 0.0341 |
| n_steps | 2.4224 | 2.2902 | 2.5575 |
| ndcg@10 | 0.0321 | 0.0190 | 0.0476 |
| precision@10 | 0.0064 | 0.0039 | 0.0093 |
| recall@10 | 0.0643 | 0.0386 | 0.0932 |
| reflections | 0.2644 | 0.2155 | 0.3132 |
| task_success | 0.7586 | 0.7126 | 0.8017 |
| tool_selection_ok | 0.3937 | 0.3448 | 0.4483 |

## Failure Analysis

**Total Failures**: 84

- **planner_memory:similar-sparse-15**: task_success=False
- **planner_memory:similar-warm-3**: task_success=False
- **planner_memory:similar-warm-6**: task_success=False
- **planner_memory:similar-warm-13**: task_success=False
- **planner_memory:personalized-sparse-0**: task_success=False
- **planner_memory:personalized-sparse-2**: task_success=False
- **planner_memory:personalized-sparse-3**: task_success=False
- **planner_memory:personalized-sparse-4**: ValueError: LLM did not return valid JSON: {"steps":[{"tool":"MemoryTool","args":{"user_id":"AGM22YTCNNCAL6CTFR2CS473VGKQ"}},{"tool":"FilterTool","args":{"filters":{"categories_any":"$1.top_categories
- **planner_memory:personalized-sparse-5**: task_success=False
- **planner_memory:personalized-sparse-6**: task_success=False
- ... and 74 more failures
