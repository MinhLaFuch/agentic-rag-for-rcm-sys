# Failure Analysis Report

**Generated**: 2026-11-25T18:22:57.968331+00:00

**Total Failures**: 167

## Failures by Stage

### pool
**Count**: 19

**planner:cold_text-cold-7**
- Error: task_success=False
- Trace: `descriptive_kind_exp_3_run1_trajectories.jsonl`

**planner:cold_text-cold-11**
- Error: task_success=False
- Trace: `descriptive_kind_exp_3_run1_trajectories.jsonl`

**planner:descriptive-cold-0**
- Error: task_success=False
- Trace: `descriptive_kind_exp_3_run1_trajectories.jsonl`

**planner:descriptive-sparse-3**
- Error: task_success=False
- Trace: `descriptive_kind_exp_3_run1_trajectories.jsonl`

**planner:descriptive-sparse-4**
- Error: task_success=False
- Trace: `descriptive_kind_exp_3_run1_trajectories.jsonl`

... and 14 more failures in this stage

### retrieve
**Count**: 6

**planner:similar-sparse-14**
- Error: task_success=False
- Trace: `descriptive_kind_exp_3_run1_trajectories.jsonl`

**planner:similar-warm-8**
- Error: task_success=False
- Trace: `descriptive_kind_exp_3_run1_trajectories.jsonl`

**planner:cold_text-cold-8**
- Error: task_success=False
- Trace: `descriptive_kind_exp_3_run1_trajectories.jsonl`

**planner:cold_text-cold-12**
- Error: task_success=False
- Trace: `descriptive_kind_exp_3_run1_trajectories.jsonl`

**planner:descriptive-warm-76**
- Error: task_success=False
- Trace: `descriptive_kind_exp_3_run1_trajectories.jsonl`

... and 1 more failures in this stage

### unknown
**Count**: 142

**planner:similar-sparse-9**
- Error: LLMProviderError: LLM request failed: HTTP Error 503: Service Unavailable
- Trace: `descriptive_kind_exp_3_run1_trajectories.jsonl`

**planner:similar-sparse-10**
- Error: LLMProviderError: LLM request failed: HTTP Error 503: Service Unavailable
- Trace: `descriptive_kind_exp_3_run1_trajectories.jsonl`

**planner:similar-sparse-11**
- Error: LLMProviderError: LLM request failed: HTTP Error 503: Service Unavailable
- Trace: `descriptive_kind_exp_3_run1_trajectories.jsonl`

**planner:similar-sparse-12**
- Error: LLMProviderError: LLM request failed: HTTP Error 503: Service Unavailable
- Trace: `descriptive_kind_exp_3_run1_trajectories.jsonl`

**planner:similar-sparse-13**
- Error: LLMProviderError: LLM request failed: HTTP Error 503: Service Unavailable
- Trace: `descriptive_kind_exp_3_run1_trajectories.jsonl`

... and 137 more failures in this stage
