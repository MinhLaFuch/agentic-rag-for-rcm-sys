# Agent Evaluation Report

**Generated**: 2026-11-25T20:32:11.410186+00:00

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
| planner/descriptive | answer_status_ok | 0.2551 | 0.4359 |
| planner/descriptive | asked_clarification | 0.5204 | 0.4996 |
| planner/descriptive | first_attempt_ok | 0.7500 | 0.4330 |
| planner/descriptive | hit_rate@10 | 0.0102 | 0.1005 |
| planner/descriptive | invented_ids | 0.0000 | 0.0000 |
| planner/descriptive | map@10 | 0.0030 | 0.0296 |
| planner/descriptive | mrr@10 | 0.0030 | 0.0296 |
| planner/descriptive | n_steps | 0.8469 | 0.9567 |
| planner/descriptive | ndcg@10 | 0.0047 | 0.0469 |
| planner/descriptive | precision@10 | 0.0010 | 0.0100 |
| planner/descriptive | recall@10 | 0.0102 | 0.1005 |
| planner/descriptive | reflections | 0.0000 | 0.0000 |
| planner/descriptive | task_success | 0.2296 | 0.4206 |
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
| planner/personalized | answer_status_ok | 1.0000 | 0.0000 |
| planner/personalized | asked_clarification | 0.0000 | 0.0000 |
| planner/personalized | first_attempt_ok | 1.0000 | 0.0000 |
| planner/personalized | hit_rate@10 | 0.0250 | 0.1561 |
| planner/personalized | invented_ids | 0.0000 | 0.0000 |
| planner/personalized | map@10 | 0.0063 | 0.0390 |
| planner/personalized | mrr@10 | 0.0063 | 0.0390 |
| planner/personalized | n_steps | 3.1000 | 0.4359 |
| planner/personalized | ndcg@10 | 0.0108 | 0.0672 |
| planner/personalized | precision@10 | 0.0025 | 0.0156 |
| planner/personalized | recall@10 | 0.0250 | 0.1561 |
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
| planner/unanswerable | asked_clarification | 0.3333 | 0.4714 |
| planner/unanswerable | first_attempt_ok | 0.3333 | 0.4714 |
| planner/unanswerable | invented_ids | 0.0000 | 0.0000 |
| planner/unanswerable | n_steps | 0.0000 | 0.0000 |
| planner/unanswerable | reflections | 0.0000 | 0.0000 |
| planner/unanswerable | task_success | 0.3333 | 0.4714 |
| planner/unanswerable | tool_selection_ok | 1.0000 | 0.0000 |

## Confidence Intervals

Confidence Level: 95.0%

| Metric | Mean | Lower CI | Upper CI |
|--------|------|----------|----------|
| answer_fallback | 0.0000 | 0.0000 | 0.0000 |
| answer_grounded | 1.0000 | 1.0000 | 1.0000 |
| answer_status_ok | 0.5374 | 0.4828 | 0.5891 |
| asked_clarification | 0.3161 | 0.2672 | 0.3650 |
| constraint_satisfaction | 1.0000 | 1.0000 | 1.0000 |
| exclusion_compliance | 1.0000 | 1.0000 | 1.0000 |
| first_attempt_ok | 0.8391 | 0.7989 | 0.8793 |
| hit_rate@10 | 0.0160 | 0.0032 | 0.0321 |
| invented_ids | 0.0000 | 0.0000 | 0.0000 |
| map@10 | 0.0041 | 0.0008 | 0.0081 |
| mrr@10 | 0.0041 | 0.0008 | 0.0078 |
| n_steps | 1.6868 | 1.5402 | 1.8218 |
| ndcg@10 | 0.0070 | 0.0014 | 0.0135 |
| precision@10 | 0.0016 | 0.0003 | 0.0032 |
| recall@10 | 0.0160 | 0.0032 | 0.0321 |
| reflections | 0.0000 | 0.0000 | 0.0000 |
| task_success | 0.4870 | 0.4318 | 0.5422 |
| tool_selection_ok | 0.3604 | 0.3116 | 0.4188 |

## Failure Analysis

**Total Failures**: 158

- **planner:similar-sparse-14**: task_success=False
- **planner:similar-warm-8**: task_success=False
- **planner:exclusion-warm-19**: LLMProviderError: LLM request failed: HTTP Error 503: Service Unavailable
- **planner:unanswerable-none-0**: LLMProviderError: LLM request failed: HTTP Error 503: Service Unavailable
- **planner:unanswerable-none-1**: LLMProviderError: LLM request failed: HTTP Error 503: Service Unavailable
- **planner:unanswerable-none-2**: LLMProviderError: LLM request failed: HTTP Error 503: Service Unavailable
- **planner:unanswerable-none-3**: LLMProviderError: LLM request failed: HTTP Error 503: Service Unavailable
- **planner:descriptive-sparse-0**: task_success=False
- **planner:descriptive-warm-0**: task_success=False
- **planner:descriptive-warm-1**: task_success=False
- ... and 148 more failures
