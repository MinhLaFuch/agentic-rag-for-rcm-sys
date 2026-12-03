# Agent Evaluation Report

**Generated**: 2026-11-26T08:36:45.782245+00:00

## Executive Summary

- **scored_rows**: 256
- **requests**: 256
- **agents**: planner
- **k**: 10

## Request Kind Analysis

| Request Kind | Metric | Mean | Std |
|--------------|--------|------|-----|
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
| planner/descriptive | answer_status_ok | 0.3724 | 0.4835 |
| planner/descriptive | asked_clarification | 0.2602 | 0.4387 |
| planner/descriptive | first_attempt_ok | 0.6173 | 0.4860 |
| planner/descriptive | hit_rate@10 | 0.0153 | 0.1228 |
| planner/descriptive | invented_ids | 0.0408 | 0.1979 |
| planner/descriptive | map@10 | 0.0046 | 0.0410 |
| planner/descriptive | mrr@10 | 0.0046 | 0.0410 |
| planner/descriptive | n_steps | 1.2857 | 0.9897 |
| planner/descriptive | ndcg@10 | 0.0071 | 0.0591 |
| planner/descriptive | precision@10 | 0.0015 | 0.0123 |
| planner/descriptive | recall@10 | 0.0153 | 0.1228 |
| planner/descriptive | reflections | 0.0000 | 0.0000 |
| planner/descriptive | task_success | 0.3571 | 0.4792 |
| planner/descriptive | tool_selection_ok | 0.0000 | 0.0000 |
| planner/exclusion | answer_fallback | 0.0000 | 0.0000 |
| planner/exclusion | answer_grounded | 1.0000 | 0.0000 |
| planner/exclusion | answer_status_ok | 0.9750 | 0.1561 |
| planner/exclusion | asked_clarification | 0.0000 | 0.0000 |
| planner/exclusion | exclusion_compliance | 1.0000 | 0.0000 |
| planner/exclusion | first_attempt_ok | 0.9750 | 0.1561 |
| planner/exclusion | hit_rate@10 | 0.0000 | 0.0000 |
| planner/exclusion | invented_ids | 0.0250 | 0.1561 |
| planner/exclusion | map@10 | 0.0000 | 0.0000 |
| planner/exclusion | mrr@10 | 0.0000 | 0.0000 |
| planner/exclusion | n_steps | 3.0000 | 0.0000 |
| planner/exclusion | ndcg@10 | 0.0000 | 0.0000 |
| planner/exclusion | precision@10 | 0.0000 | 0.0000 |
| planner/exclusion | recall@10 | 0.0000 | 0.0000 |
| planner/exclusion | reflections | 0.0000 | 0.0000 |
| planner/exclusion | task_success | 0.9750 | 0.1561 |
| planner/exclusion | tool_selection_ok | 1.0000 | 0.0000 |

## Confidence Intervals

Confidence Level: 95.0%

| Metric | Mean | Lower CI | Upper CI |
|--------|------|----------|----------|
| answer_fallback | 0.0000 | 0.0000 | 0.0000 |
| answer_grounded | 1.0000 | 1.0000 | 1.0000 |
| answer_status_ok | 0.5156 | 0.4492 | 0.5742 |
| asked_clarification | 0.1992 | 0.1522 | 0.2500 |
| constraint_satisfaction | 1.0000 | 1.0000 | 1.0000 |
| exclusion_compliance | 1.0000 | 1.0000 | 1.0000 |
| first_attempt_ok | 0.7031 | 0.6406 | 0.7617 |
| hit_rate@10 | 0.0216 | 0.0043 | 0.0431 |
| invented_ids | 0.0352 | 0.0156 | 0.0586 |
| map@10 | 0.0058 | 0.0011 | 0.0116 |
| mrr@10 | 0.0058 | 0.0011 | 0.0120 |
| n_steps | 1.6875 | 1.5468 | 1.8282 |
| ndcg@10 | 0.0095 | 0.0019 | 0.0192 |
| precision@10 | 0.0022 | 0.0004 | 0.0043 |
| recall@10 | 0.0216 | 0.0043 | 0.0431 |
| reflections | 0.0000 | 0.0000 | 0.0000 |
| task_success | 0.5039 | 0.4414 | 0.5625 |
| tool_selection_ok | 0.2344 | 0.1836 | 0.2852 |

## Failure Analysis

**Total Failures**: 127

- **planner:exclusion-warm-1**: task_success=False
- **planner:descriptive-sparse-0**: task_success=False
- **planner:descriptive-warm-0**: task_success=False
- **planner:descriptive-warm-1**: task_success=False
- **planner:descriptive-cold-0**: task_success=False
- **planner:descriptive-sparse-1**: task_success=False
- **planner:descriptive-cold-3**: task_success=False
- **planner:descriptive-sparse-2**: task_success=False
- **planner:descriptive-sparse-3**: task_success=False
- **planner:descriptive-sparse-4**: task_success=False
- ... and 117 more failures
