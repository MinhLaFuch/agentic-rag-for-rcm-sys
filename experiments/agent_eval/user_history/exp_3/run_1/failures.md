# Failure Analysis Report

**Generated**: 2026-11-26T14:59:40.650258+00:00

**Total Failures**: 147

## Failures by Stage

### pool
**Count**: 23

**planner:descriptive-sparse-2**
- Error: task_success=False
- Trace: `user_history_run3_trajectories.jsonl`

**planner:descriptive-cold-5**
- Error: task_success=False
- Trace: `user_history_run3_trajectories.jsonl`

**planner:descriptive-warm-14**
- Error: task_success=False
- Trace: `user_history_run3_trajectories.jsonl`

**planner:descriptive-warm-19**
- Error: task_success=False
- Trace: `user_history_run3_trajectories.jsonl`

**planner:descriptive-warm-22**
- Error: task_success=False
- Trace: `user_history_run3_trajectories.jsonl`

... and 18 more failures in this stage

### retrieve
**Count**: 11

**planner:similar-sparse-14**
- Error: task_success=False
- Trace: `user_history_run3_trajectories.jsonl`

**planner:similar-warm-8**
- Error: task_success=False
- Trace: `user_history_run3_trajectories.jsonl`

**planner:exclusion-warm-1**
- Error: task_success=False
- Trace: `user_history_run3_trajectories.jsonl`

**planner:descriptive-cold-2**
- Error: task_success=False
- Trace: `user_history_run3_trajectories.jsonl`

**planner:descriptive-warm-7**
- Error: task_success=False
- Trace: `user_history_run3_trajectories.jsonl`

... and 6 more failures in this stage

### unknown
**Count**: 113

**planner:exclusion-sparse-10**
- Error: LLMProviderError: LLM request failed: HTTP Error 500: Internal Server Error
- Trace: `user_history_run3_trajectories.jsonl`

**planner:descriptive-sparse-0**
- Error: task_success=False
- Trace: `user_history_run3_trajectories.jsonl`

**planner:descriptive-warm-0**
- Error: task_success=False
- Trace: `user_history_run3_trajectories.jsonl`

**planner:descriptive-warm-1**
- Error: task_success=False
- Trace: `user_history_run3_trajectories.jsonl`

**planner:descriptive-warm-2**
- Error: task_success=False
- Trace: `user_history_run3_trajectories.jsonl`

... and 108 more failures in this stage
