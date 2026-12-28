# Agent Evaluation Report

**Generated**: 2026-11-26T10:25:45.096991+00:00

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
| planner/cold_text | answer_status_ok | 1.0000 | 0.0000 |
| planner/cold_text | asked_clarification | 0.0000 | 0.0000 |
| planner/cold_text | constraint_satisfaction | 1.0000 | 0.0000 |
| planner/cold_text | first_attempt_ok | 1.0000 | 0.0000 |
| planner/cold_text | hit_rate@10 | 0.1000 | 0.3000 |
| planner/cold_text | invented_ids | 0.0000 | 0.0000 |
| planner/cold_text | map@10 | 0.0225 | 0.0680 |
| planner/cold_text | mrr@10 | 0.0225 | 0.0680 |
| planner/cold_text | n_steps | 3.0000 | 0.0000 |
| planner/cold_text | ndcg@10 | 0.0409 | 0.1228 |
| planner/cold_text | precision@10 | 0.0100 | 0.0300 |
| planner/cold_text | recall@10 | 0.1000 | 0.3000 |
| planner/cold_text | reflections | 0.0000 | 0.0000 |
| planner/cold_text | task_success | 1.0000 | 0.0000 |
| planner/cold_text | tool_selection_ok | 1.0000 | 0.0000 |
| planner/descriptive | answer_fallback | 0.0000 | 0.0000 |
| planner/descriptive | answer_grounded | 1.0000 | 0.0000 |
| planner/descriptive | answer_status_ok | 0.4694 | 0.4991 |
| planner/descriptive | asked_clarification | 0.2653 | 0.4415 |
| planner/descriptive | first_attempt_ok | 0.5204 | 0.4996 |
| planner/descriptive | hit_rate@10 | 0.0357 | 0.1856 |
| planner/descriptive | invented_ids | 0.1378 | 0.3865 |
| planner/descriptive | map@10 | 0.0143 | 0.0897 |
| planner/descriptive | mrr@10 | 0.0143 | 0.0897 |
| planner/descriptive | n_steps | 1.4286 | 1.0833 |
| planner/descriptive | ndcg@10 | 0.0195 | 0.1085 |
| planner/descriptive | precision@10 | 0.0036 | 0.0186 |
| planner/descriptive | recall@10 | 0.0357 | 0.1856 |
| planner/descriptive | reflections | 0.2602 | 0.4387 |
| planner/descriptive | task_success | 0.4592 | 0.4983 |
| planner/descriptive | tool_selection_ok | 0.0102 | 0.1005 |
| planner/exclusion | answer_fallback | 0.0000 | 0.0000 |
| planner/exclusion | answer_grounded | 1.0000 | 0.0000 |
| planner/exclusion | answer_status_ok | 1.0000 | 0.0000 |
| planner/exclusion | asked_clarification | 0.0000 | 0.0000 |
| planner/exclusion | exclusion_compliance | 1.0000 | 0.0000 |
| planner/exclusion | first_attempt_ok | 0.9750 | 0.1561 |
| planner/exclusion | hit_rate@10 | 0.0000 | 0.0000 |
| planner/exclusion | invented_ids | 0.0000 | 0.0000 |
| planner/exclusion | map@10 | 0.0000 | 0.0000 |
| planner/exclusion | mrr@10 | 0.0000 | 0.0000 |
| planner/exclusion | n_steps | 3.0000 | 0.0000 |
| planner/exclusion | ndcg@10 | 0.0000 | 0.0000 |
| planner/exclusion | precision@10 | 0.0000 | 0.0000 |
| planner/exclusion | recall@10 | 0.0000 | 0.0000 |
| planner/exclusion | reflections | 0.0250 | 0.1561 |
| planner/exclusion | task_success | 1.0000 | 0.0000 |
| planner/exclusion | tool_selection_ok | 1.0000 | 0.0000 |
| planner/personalized | answer_fallback | 0.0000 | 0.0000 |
| planner/personalized | answer_grounded | 1.0000 | 0.0000 |
| planner/personalized | answer_status_ok | 0.0250 | 0.1561 |
| planner/personalized | asked_clarification | 0.0000 | 0.0000 |
| planner/personalized | first_attempt_ok | 0.0250 | 0.1561 |
| planner/personalized | hit_rate@10 | 0.0000 | 0.0000 |
| planner/personalized | invented_ids | 3.9250 | 2.6305 |
| planner/personalized | map@10 | 0.0000 | 0.0000 |
| planner/personalized | mrr@10 | 0.0000 | 0.0000 |
| planner/personalized | n_steps | 3.0000 | 0.0000 |
| planner/personalized | ndcg@10 | 0.0000 | 0.0000 |
| planner/personalized | precision@10 | 0.0000 | 0.0000 |
| planner/personalized | recall@10 | 0.0000 | 0.0000 |
| planner/personalized | reflections | 0.0000 | 0.0000 |
| planner/similar | answer_fallback | 0.0000 | 0.0000 |
| planner/similar | answer_grounded | 1.0000 | 0.0000 |
| planner/similar | answer_status_ok | 0.9750 | 0.1561 |
| planner/similar | asked_clarification | 0.0000 | 0.0000 |
| planner/similar | first_attempt_ok | 0.9500 | 0.2179 |
| planner/similar | hit_rate@10 | 0.0000 | 0.0000 |
| planner/similar | invented_ids | 0.0000 | 0.0000 |
| planner/similar | map@10 | 0.0000 | 0.0000 |
| planner/similar | mrr@10 | 0.0000 | 0.0000 |
| planner/similar | n_steps | 3.0000 | 0.0000 |
| planner/similar | ndcg@10 | 0.0000 | 0.0000 |
| planner/similar | precision@10 | 0.0000 | 0.0000 |
| planner/similar | recall@10 | 0.0000 | 0.0000 |
| planner/similar | reflections | 0.0500 | 0.2179 |
| planner/similar | task_success | 0.9750 | 0.1561 |
| planner/similar | tool_selection_ok | 0.9750 | 0.1561 |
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
| answer_status_ok | 0.5517 | 0.5029 | 0.6006 |
| asked_clarification | 0.1839 | 0.1437 | 0.2270 |
| constraint_satisfaction | 1.0000 | 1.0000 | 1.0000 |
| exclusion_compliance | 1.0000 | 1.0000 | 1.0000 |
| first_attempt_ok | 0.6092 | 0.5603 | 0.6609 |
| hit_rate@10 | 0.0288 | 0.0096 | 0.0481 |
| invented_ids | 0.5287 | 0.3764 | 0.6810 |
| map@10 | 0.0104 | 0.0030 | 0.0200 |
| mrr@10 | 0.0104 | 0.0033 | 0.0196 |
| n_steps | 2.0115 | 1.8907 | 2.1379 |
| ndcg@10 | 0.0149 | 0.0057 | 0.0256 |
| precision@10 | 0.0029 | 0.0010 | 0.0048 |
| recall@10 | 0.0288 | 0.0128 | 0.0481 |
| reflections | 0.1552 | 0.1178 | 0.1925 |
| task_success | 0.6526 | 0.5974 | 0.7045 |
| tool_selection_ok | 0.3669 | 0.3117 | 0.4188 |

## Failure Analysis

**Total Failures**: 107

- **planner:similar-sparse-14**: task_success=False
- **planner:descriptive-sparse-0**: task_success=False
- **planner:descriptive-warm-1**: task_success=False
- **planner:descriptive-cold-0**: task_success=False
- **planner:descriptive-warm-2**: task_success=False
- **planner:descriptive-sparse-1**: task_success=False
- **planner:descriptive-cold-2**: task_success=False
- **planner:descriptive-warm-3**: task_success=False
- **planner:descriptive-sparse-5**: task_success=False
- **planner:descriptive-sparse-6**: task_success=False
- ... and 97 more failures
