# Agent Evaluation Report

**Generated**: 2026-11-29T06:30:07.897509+00:00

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
| planner/descriptive | answer_status_ok | 0.5969 | 0.4905 |
| planner/descriptive | asked_clarification | 0.0867 | 0.2814 |
| planner/descriptive | first_attempt_ok | 0.6378 | 0.4806 |
| planner/descriptive | hit_rate@10 | 0.0867 | 0.2814 |
| planner/descriptive | invented_ids | 0.0969 | 0.2959 |
| planner/descriptive | map@10 | 0.0261 | 0.1185 |
| planner/descriptive | mrr@10 | 0.0261 | 0.1185 |
| planner/descriptive | n_steps | 2.5510 | 1.0558 |
| planner/descriptive | ndcg@10 | 0.0399 | 0.1450 |
| planner/descriptive | precision@10 | 0.0087 | 0.0281 |
| planner/descriptive | recall@10 | 0.0867 | 0.2814 |
| planner/descriptive | reflections | 0.0000 | 0.0000 |
| planner/descriptive | task_success | 0.5510 | 0.4974 |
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
| planner/personalized | n_steps | 3.0500 | 0.3122 |
| planner/personalized | ndcg@10 | 0.0122 | 0.0544 |
| planner/personalized | precision@10 | 0.0050 | 0.0218 |
| planner/personalized | recall@10 | 0.0125 | 0.0576 |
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
| answer_status_ok | 0.7184 | 0.6753 | 0.7644 |
| asked_clarification | 0.0833 | 0.0574 | 0.1121 |
| constraint_satisfaction | 0.9500 | 0.8500 | 1.0000 |
| exclusion_compliance | 1.0000 | 1.0000 | 1.0000 |
| first_attempt_ok | 0.7759 | 0.7299 | 0.8190 |
| hit_rate@10 | 0.0675 | 0.0418 | 0.0965 |
| invented_ids | 0.0546 | 0.0316 | 0.0805 |
| map@10 | 0.0181 | 0.0089 | 0.0302 |
| mrr@10 | 0.0205 | 0.0098 | 0.0331 |
| n_steps | 2.6494 | 2.5575 | 2.7501 |
| ndcg@10 | 0.0288 | 0.0165 | 0.0427 |
| precision@10 | 0.0068 | 0.0042 | 0.0096 |
| recall@10 | 0.0627 | 0.0370 | 0.0917 |
| reflections | 0.0000 | 0.0000 | 0.0000 |
| task_success | 0.6916 | 0.6364 | 0.7403 |
| tool_selection_ok | 0.3636 | 0.3149 | 0.4156 |

## Failure Analysis

**Total Failures**: 95

- **planner:similar-sparse-9**: task_success=False
- **planner:similar-sparse-15**: task_success=False
- **planner:similar-warm-3**: task_success=False
- **planner:similar-warm-6**: task_success=False
- **planner:similar-warm-13**: task_success=False
- **planner:similar-warm-14**: task_success=False
- **planner:cold_text-cold-6**: task_success=False
- **planner:descriptive-sparse-0**: task_success=False
- **planner:descriptive-warm-0**: task_success=False
- **planner:descriptive-cold-0**: task_success=False
- ... and 85 more failures
