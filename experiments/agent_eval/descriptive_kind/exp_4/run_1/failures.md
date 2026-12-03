# Failure Analysis Report

**Generated**: 2026-11-25T20:32:11.702296+00:00

**Total Failures**: 158

## Failures by Stage

### pool
**Count**: 11

**planner:descriptive-sparse-2**
- Error: task_success=False
- Trace: `descriptive_kind_exp_4_run1_trajectories.jsonl`

**planner:descriptive-warm-16**
- Error: task_success=False
- Trace: `descriptive_kind_exp_4_run1_trajectories.jsonl`

**planner:descriptive-sparse-17**
- Error: task_success=False
- Trace: `descriptive_kind_exp_4_run1_trajectories.jsonl`

**planner:descriptive-sparse-20**
- Error: task_success=False
- Trace: `descriptive_kind_exp_4_run1_trajectories.jsonl`

**planner:descriptive-cold-7**
- Error: task_success=False
- Trace: `descriptive_kind_exp_4_run1_trajectories.jsonl`

... and 6 more failures in this stage

### retrieve
**Count**: 4

**planner:similar-sparse-14**
- Error: task_success=False
- Trace: `descriptive_kind_exp_4_run1_trajectories.jsonl`

**planner:similar-warm-8**
- Error: task_success=False
- Trace: `descriptive_kind_exp_4_run1_trajectories.jsonl`

**planner:descriptive-sparse-55**
- Error: task_success=False
- Trace: `descriptive_kind_exp_4_run1_trajectories.jsonl`

**planner:descriptive-warm-91**
- Error: task_success=False
- Trace: `descriptive_kind_exp_4_run1_trajectories.jsonl`

### unknown
**Count**: 143

**planner:exclusion-warm-19**
- Error: LLMProviderError: LLM request failed: HTTP Error 503: Service Unavailable
- Trace: `descriptive_kind_exp_4_run1_trajectories.jsonl`

**planner:unanswerable-none-0**
- Error: LLMProviderError: LLM request failed: HTTP Error 503: Service Unavailable
- Trace: `descriptive_kind_exp_4_run1_trajectories.jsonl`

**planner:unanswerable-none-1**
- Error: LLMProviderError: LLM request failed: HTTP Error 503: Service Unavailable
- Trace: `descriptive_kind_exp_4_run1_trajectories.jsonl`

**planner:unanswerable-none-2**
- Error: LLMProviderError: LLM request failed: HTTP Error 503: Service Unavailable
- Trace: `descriptive_kind_exp_4_run1_trajectories.jsonl`

**planner:unanswerable-none-3**
- Error: LLMProviderError: LLM request failed: HTTP Error 503: Service Unavailable
- Trace: `descriptive_kind_exp_4_run1_trajectories.jsonl`

... and 138 more failures in this stage
