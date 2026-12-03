# Agent Evaluation Report

**Generated**: 2026-11-28T08:38:33.485553+00:00

## Executive Summary

- **scored_rows**: 86
- **requests**: 86
- **agents**: planner
- **k**: 10

## Request Kind Analysis

| Request Kind | Metric | Mean | Std |
|--------------|--------|------|-----|
| planner/descriptive | answer_fallback | 0.0000 | 0.0000 |
| planner/descriptive | answer_grounded | 1.0000 | 0.0000 |
| planner/descriptive | answer_status_ok | 0.3837 | 0.4863 |
| planner/descriptive | asked_clarification | 0.2907 | 0.4541 |
| planner/descriptive | first_attempt_ok | 0.6628 | 0.4728 |
| planner/descriptive | hit_rate@10 | 0.0000 | 0.0000 |
| planner/descriptive | invented_ids | 0.0233 | 0.1507 |
| planner/descriptive | map@10 | 0.0000 | 0.0000 |
| planner/descriptive | mrr@10 | 0.0000 | 0.0000 |
| planner/descriptive | n_steps | 1.2791 | 0.9357 |
| planner/descriptive | ndcg@10 | 0.0000 | 0.0000 |
| planner/descriptive | precision@10 | 0.0000 | 0.0000 |
| planner/descriptive | recall@10 | 0.0000 | 0.0000 |
| planner/descriptive | reflections | 0.0000 | 0.0000 |
| planner/descriptive | task_success | 0.3721 | 0.4834 |
| planner/descriptive | tool_selection_ok | 0.0000 | 0.0000 |

## Confidence Intervals

Confidence Level: 95.0%

| Metric | Mean | Lower CI | Upper CI |
|--------|------|----------|----------|
| answer_fallback | 0.0000 | 0.0000 | 0.0000 |
| answer_grounded | 1.0000 | 1.0000 | 1.0000 |
| answer_status_ok | 0.3837 | 0.2907 | 0.4767 |
| asked_clarification | 0.2907 | 0.1977 | 0.3953 |
| first_attempt_ok | 0.6628 | 0.5581 | 0.7674 |
| hit_rate@10 | 0.0000 | 0.0000 | 0.0000 |
| invented_ids | 0.0233 | 0.0000 | 0.0581 |
| map@10 | 0.0000 | 0.0000 | 0.0000 |
| mrr@10 | 0.0000 | 0.0000 | 0.0000 |
| n_steps | 1.2791 | 1.0814 | 1.4767 |
| ndcg@10 | 0.0000 | 0.0000 | 0.0000 |
| precision@10 | 0.0000 | 0.0000 | 0.0000 |
| recall@10 | 0.0000 | 0.0000 | 0.0000 |
| reflections | 0.0000 | 0.0000 | 0.0000 |
| task_success | 0.3721 | 0.2674 | 0.4767 |
| tool_selection_ok | 0.0000 | 0.0000 | 0.0000 |

## Failure Analysis

**Total Failures**: 54

- **planner:descriptive-warm-0**: task_success=False
- **planner:descriptive-cold-0**: task_success=False
- **planner:descriptive-sparse-0**: task_success=False
- **planner:descriptive-warm-1**: task_success=False
- **planner:descriptive-cold-2**: task_success=False
- **planner:descriptive-sparse-3**: task_success=False
- **planner:descriptive-warm-2**: task_success=False
- **planner:descriptive-sparse-4**: task_success=False
- **planner:descriptive-warm-3**: task_success=False
- **planner:descriptive-warm-4**: task_success=False
- ... and 44 more failures
