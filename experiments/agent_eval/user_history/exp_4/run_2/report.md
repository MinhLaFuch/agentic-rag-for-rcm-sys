# Agent Evaluation Report

**Generated**: 2026-11-27T15:38:31.369490+00:00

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
| planner/descriptive | answer_status_ok | 0.3520 | 0.4776 |
| planner/descriptive | asked_clarification | 0.2296 | 0.4206 |
| planner/descriptive | first_attempt_ok | 0.5765 | 0.4941 |
| planner/descriptive | hit_rate@10 | 0.0102 | 0.1005 |
| planner/descriptive | invented_ids | 0.0000 | 0.0000 |
| planner/descriptive | map@10 | 0.0038 | 0.0397 |
| planner/descriptive | mrr@10 | 0.0038 | 0.0397 |
| planner/descriptive | n_steps | 1.1276 | 0.7948 |
| planner/descriptive | ndcg@10 | 0.0054 | 0.0543 |
| planner/descriptive | precision@10 | 0.0010 | 0.0100 |
| planner/descriptive | recall@10 | 0.0102 | 0.1005 |
| planner/descriptive | reflections | 0.0000 | 0.0000 |
| planner/descriptive | task_success | 0.3469 | 0.4760 |
| planner/descriptive | tool_selection_ok | 0.0000 | 0.0000 |
| planner/exclusion | answer_fallback | 0.0000 | 0.0000 |
| planner/exclusion | answer_grounded | 1.0000 | 0.0000 |
| planner/exclusion | answer_status_ok | 0.9750 | 0.1561 |
| planner/exclusion | asked_clarification | 0.0000 | 0.0000 |
| planner/exclusion | exclusion_compliance | 1.0000 | 0.0000 |
| planner/exclusion | first_attempt_ok | 0.9750 | 0.1561 |
| planner/exclusion | hit_rate@10 | 0.0000 | 0.0000 |
| planner/exclusion | invented_ids | 0.0000 | 0.0000 |
| planner/exclusion | map@10 | 0.0000 | 0.0000 |
| planner/exclusion | mrr@10 | 0.0000 | 0.0000 |
| planner/exclusion | n_steps | 2.9250 | 0.4684 |
| planner/exclusion | ndcg@10 | 0.0000 | 0.0000 |
| planner/exclusion | precision@10 | 0.0000 | 0.0000 |
| planner/exclusion | recall@10 | 0.0000 | 0.0000 |
| planner/exclusion | reflections | 0.0000 | 0.0000 |
| planner/exclusion | task_success | 0.9750 | 0.1561 |
| planner/exclusion | tool_selection_ok | 0.9750 | 0.1561 |
| planner/personalized | answer_fallback | 0.0000 | 0.0000 |
| planner/personalized | answer_grounded | 1.0000 | 0.0000 |
| planner/personalized | answer_status_ok | 0.9750 | 0.1561 |
| planner/personalized | asked_clarification | 0.0000 | 0.0000 |
| planner/personalized | first_attempt_ok | 0.9750 | 0.1561 |
| planner/personalized | hit_rate@10 | 0.0000 | 0.0000 |
| planner/personalized | invented_ids | 0.0000 | 0.0000 |
| planner/personalized | map@10 | 0.0000 | 0.0000 |
| planner/personalized | mrr@10 | 0.0000 | 0.0000 |
| planner/personalized | n_steps | 2.9250 | 0.4684 |
| planner/personalized | ndcg@10 | 0.0000 | 0.0000 |
| planner/personalized | precision@10 | 0.0000 | 0.0000 |
| planner/personalized | recall@10 | 0.0000 | 0.0000 |
| planner/personalized | reflections | 0.0000 | 0.0000 |
| planner/similar | answer_fallback | 0.0000 | 0.0000 |
| planner/similar | answer_grounded | 1.0000 | 0.0000 |
| planner/similar | answer_status_ok | 0.9500 | 0.2179 |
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
| planner/similar | reflections | 0.0000 | 0.0000 |
| planner/similar | task_success | 0.9500 | 0.2179 |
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
| answer_status_ok | 0.5891 | 0.5374 | 0.6379 |
| asked_clarification | 0.1638 | 0.1264 | 0.2040 |
| constraint_satisfaction | 1.0000 | 1.0000 | 1.0000 |
| exclusion_compliance | 1.0000 | 1.0000 | 1.0000 |
| first_attempt_ok | 0.7500 | 0.6983 | 0.7960 |
| hit_rate@10 | 0.0128 | 0.0032 | 0.0288 |
| invented_ids | 0.0000 | 0.0000 | 0.0000 |
| map@10 | 0.0038 | 0.0006 | 0.0087 |
| mrr@10 | 0.0038 | 0.0006 | 0.0083 |
| n_steps | 1.8247 | 1.7098 | 1.9425 |
| ndcg@10 | 0.0060 | 0.0012 | 0.0125 |
| precision@10 | 0.0013 | 0.0003 | 0.0029 |
| recall@10 | 0.0128 | 0.0032 | 0.0288 |
| reflections | 0.0000 | 0.0000 | 0.0000 |
| task_success | 0.5747 | 0.5195 | 0.6267 |
| tool_selection_ok | 0.3604 | 0.3084 | 0.4123 |

## Failure Analysis

**Total Failures**: 132

- **planner:similar-sparse-14**: task_success=False
- **planner:similar-warm-8**: task_success=False
- **planner:personalized-warm-3**: LLMProviderError: LLM request failed: HTTP Error 500: Internal Server Error
- **planner:exclusion-warm-14**: LLMProviderError: LLM request failed: HTTP Error 500: Internal Server Error
- **planner:descriptive-sparse-0**: task_success=False
- **planner:descriptive-warm-0**: task_success=False
- **planner:descriptive-warm-1**: task_success=False
- **planner:descriptive-warm-2**: task_success=False
- **planner:descriptive-sparse-1**: task_success=False
- **planner:descriptive-cold-3**: task_success=False
- ... and 122 more failures
