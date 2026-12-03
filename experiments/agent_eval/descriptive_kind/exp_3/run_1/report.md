# Agent Evaluation Report

**Generated**: 2026-11-25T18:22:57.696241+00:00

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
| planner/cold_text | answer_status_ok | 0.2500 | 0.4330 |
| planner/cold_text | asked_clarification | 0.1000 | 0.3000 |
| planner/cold_text | constraint_satisfaction | 0.1500 | 0.3571 |
| planner/cold_text | first_attempt_ok | 0.3500 | 0.4770 |
| planner/cold_text | hit_rate@10 | 0.0000 | 0.0000 |
| planner/cold_text | invented_ids | 0.0000 | 0.0000 |
| planner/cold_text | map@10 | 0.0000 | 0.0000 |
| planner/cold_text | mrr@10 | 0.0000 | 0.0000 |
| planner/cold_text | n_steps | 2.7000 | 0.9000 |
| planner/cold_text | ndcg@10 | 0.0000 | 0.0000 |
| planner/cold_text | precision@10 | 0.0000 | 0.0000 |
| planner/cold_text | recall@10 | 0.0000 | 0.0000 |
| planner/cold_text | reflections | 0.0000 | 0.0000 |
| planner/cold_text | task_success | 0.1500 | 0.3571 |
| planner/cold_text | tool_selection_ok | 0.9000 | 0.3000 |
| planner/descriptive | answer_fallback | 0.0000 | 0.0000 |
| planner/descriptive | answer_grounded | 1.0000 | 0.0000 |
| planner/descriptive | answer_status_ok | 0.2908 | 0.4541 |
| planner/descriptive | asked_clarification | 0.4337 | 0.4956 |
| planner/descriptive | first_attempt_ok | 0.7092 | 0.4541 |
| planner/descriptive | hit_rate@10 | 0.0306 | 0.1723 |
| planner/descriptive | invented_ids | 0.0153 | 0.1228 |
| planner/descriptive | map@10 | 0.0065 | 0.0432 |
| planner/descriptive | mrr@10 | 0.0065 | 0.0432 |
| planner/descriptive | n_steps | 0.9796 | 0.9528 |
| planner/descriptive | ndcg@10 | 0.0120 | 0.0703 |
| planner/descriptive | precision@10 | 0.0031 | 0.0172 |
| planner/descriptive | recall@10 | 0.0306 | 0.1723 |
| planner/descriptive | reflections | 0.0000 | 0.0000 |
| planner/descriptive | task_success | 0.2755 | 0.4468 |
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
| planner/exclusion | n_steps | 2.9500 | 0.3122 |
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
| planner/personalized | n_steps | 3.0500 | 0.3122 |
| planner/personalized | ndcg@10 | 0.0108 | 0.0672 |
| planner/personalized | precision@10 | 0.0025 | 0.0156 |
| planner/personalized | recall@10 | 0.0250 | 0.1561 |
| planner/personalized | reflections | 0.0000 | 0.0000 |
| planner/similar | answer_fallback | 0.0000 | 0.0000 |
| planner/similar | answer_grounded | 1.0000 | 0.0000 |
| planner/similar | answer_status_ok | 0.8250 | 0.3800 |
| planner/similar | asked_clarification | 0.0000 | 0.0000 |
| planner/similar | first_attempt_ok | 0.8250 | 0.3800 |
| planner/similar | hit_rate@10 | 0.0000 | 0.0000 |
| planner/similar | invented_ids | 0.0000 | 0.0000 |
| planner/similar | map@10 | 0.0000 | 0.0000 |
| planner/similar | mrr@10 | 0.0000 | 0.0000 |
| planner/similar | n_steps | 2.6250 | 0.9922 |
| planner/similar | ndcg@10 | 0.0000 | 0.0000 |
| planner/similar | precision@10 | 0.0000 | 0.0000 |
| planner/similar | recall@10 | 0.0000 | 0.0000 |
| planner/similar | reflections | 0.0000 | 0.0000 |
| planner/similar | task_success | 0.8250 | 0.3800 |
| planner/similar | tool_selection_ok | 0.8750 | 0.3307 |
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
| answer_status_ok | 0.5000 | 0.4483 | 0.5489 |
| asked_clarification | 0.2845 | 0.2414 | 0.3362 |
| constraint_satisfaction | 0.1500 | 0.0000 | 0.3000 |
| exclusion_compliance | 1.0000 | 1.0000 | 1.0000 |
| first_attempt_ok | 0.7759 | 0.7328 | 0.8218 |
| hit_rate@10 | 0.0224 | 0.0064 | 0.0417 |
| invented_ids | 0.0086 | 0.0000 | 0.0201 |
| map@10 | 0.0049 | 0.0014 | 0.0093 |
| mrr@10 | 0.0049 | 0.0014 | 0.0096 |
| n_steps | 1.6983 | 1.5689 | 1.8362 |
| ndcg@10 | 0.0089 | 0.0033 | 0.0169 |
| precision@10 | 0.0022 | 0.0010 | 0.0038 |
| recall@10 | 0.0224 | 0.0064 | 0.0385 |
| reflections | 0.0000 | 0.0000 | 0.0000 |
| task_success | 0.4578 | 0.3961 | 0.5130 |
| tool_selection_ok | 0.3377 | 0.2825 | 0.3864 |

## Failure Analysis

**Total Failures**: 167

- **planner:similar-sparse-9**: LLMProviderError: LLM request failed: HTTP Error 503: Service Unavailable
- **planner:similar-sparse-10**: LLMProviderError: LLM request failed: HTTP Error 503: Service Unavailable
- **planner:similar-sparse-11**: LLMProviderError: LLM request failed: HTTP Error 503: Service Unavailable
- **planner:similar-sparse-12**: LLMProviderError: LLM request failed: HTTP Error 503: Service Unavailable
- **planner:similar-sparse-13**: LLMProviderError: LLM request failed: HTTP Error 503: Service Unavailable
- **planner:similar-sparse-14**: task_success=False
- **planner:similar-warm-8**: task_success=False
- **planner:cold_text-cold-0**: task_success=False
- **planner:cold_text-cold-1**: task_success=False
- **planner:cold_text-cold-2**: task_success=False
- ... and 157 more failures
