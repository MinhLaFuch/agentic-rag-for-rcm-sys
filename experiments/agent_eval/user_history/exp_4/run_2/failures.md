# Failure Analysis Report

**Generated**: 2026-11-27T15:38:31.646679+00:00

**Total Failures**: 132

## Failures by Stage

### pool
**Count**: 21

**planner:descriptive-sparse-2**
- Error: task_success=False
- Trace: `user_history_run4_trajectories.jsonl`

**planner:descriptive-sparse-3**
- Error: task_success=False
- Trace: `user_history_run4_trajectories.jsonl`

**planner:descriptive-sparse-4**
- Error: task_success=False
- Trace: `user_history_run4_trajectories.jsonl`

**planner:descriptive-warm-16**
- Error: task_success=False
- Trace: `user_history_run4_trajectories.jsonl`

**planner:descriptive-warm-20**
- Error: task_success=False
- Trace: `user_history_run4_trajectories.jsonl`

... and 16 more failures in this stage

### retrieve
**Count**: 3

**planner:similar-sparse-14**
- Error: task_success=False
- Trace: `user_history_run4_trajectories.jsonl`

**planner:similar-warm-8**
- Error: task_success=False
- Trace: `user_history_run4_trajectories.jsonl`

**planner:descriptive-warm-47**
- Error: task_success=False
- Trace: `user_history_run4_trajectories.jsonl`

### unknown
**Count**: 108

**planner:personalized-warm-3**
- Error: LLMProviderError: LLM request failed: HTTP Error 500: Internal Server Error
- Trace: `user_history_run4_trajectories.jsonl`

**planner:exclusion-warm-14**
- Error: LLMProviderError: LLM request failed: HTTP Error 500: Internal Server Error
- Trace: `user_history_run4_trajectories.jsonl`

**planner:descriptive-sparse-0**
- Error: task_success=False
- Trace: `user_history_run4_trajectories.jsonl`

**planner:descriptive-warm-0**
- Error: task_success=False
- Trace: `user_history_run4_trajectories.jsonl`

**planner:descriptive-warm-1**
- Error: task_success=False
- Trace: `user_history_run4_trajectories.jsonl`

... and 103 more failures in this stage
