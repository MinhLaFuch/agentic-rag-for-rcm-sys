# Failure Analysis Report

**Generated**: 2026-11-30T18:00:45.467535+00:00

**Total Failures**: 84

## Failures by Stage

### mixed
**Count**: 6

**planner_memory:similar-warm-13**
- Error: task_success=False
- Trace: `campaign_009_exp_111_run1_trajectories.jsonl`

**planner_memory:personalized-warm-3**
- Error: task_success=False
- Trace: `campaign_009_exp_111_run1_trajectories.jsonl`

**planner_memory:personalized-warm-4**
- Error: task_success=False
- Trace: `campaign_009_exp_111_run1_trajectories.jsonl`

**planner_memory:personalized-warm-5**
- Error: task_success=False
- Trace: `campaign_009_exp_111_run1_trajectories.jsonl`

**planner_memory:personalized-warm-9**
- Error: task_success=False
- Trace: `campaign_009_exp_111_run1_trajectories.jsonl`

... and 1 more failures in this stage

### pool
**Count**: 26

**planner_memory:personalized-sparse-0**
- Error: task_success=False
- Trace: `campaign_009_exp_111_run1_trajectories.jsonl`

**planner_memory:personalized-sparse-2**
- Error: task_success=False
- Trace: `campaign_009_exp_111_run1_trajectories.jsonl`

**planner_memory:personalized-sparse-8**
- Error: task_success=False
- Trace: `campaign_009_exp_111_run1_trajectories.jsonl`

**planner_memory:personalized-sparse-11**
- Error: task_success=False
- Trace: `campaign_009_exp_111_run1_trajectories.jsonl`

**planner_memory:personalized-sparse-14**
- Error: task_success=False
- Trace: `campaign_009_exp_111_run1_trajectories.jsonl`

... and 21 more failures in this stage

### retrieve
**Count**: 23

**planner_memory:similar-sparse-15**
- Error: task_success=False
- Trace: `campaign_009_exp_111_run1_trajectories.jsonl`

**planner_memory:similar-warm-3**
- Error: task_success=False
- Trace: `campaign_009_exp_111_run1_trajectories.jsonl`

**planner_memory:personalized-sparse-3**
- Error: task_success=False
- Trace: `campaign_009_exp_111_run1_trajectories.jsonl`

**planner_memory:personalized-sparse-5**
- Error: task_success=False
- Trace: `campaign_009_exp_111_run1_trajectories.jsonl`

**planner_memory:personalized-sparse-15**
- Error: task_success=False
- Trace: `campaign_009_exp_111_run1_trajectories.jsonl`

... and 18 more failures in this stage

### unknown
**Count**: 29

**planner_memory:similar-warm-6**
- Error: task_success=False
- Trace: `campaign_009_exp_111_run1_trajectories.jsonl`

**planner_memory:personalized-sparse-4**
- Error: ValueError: LLM did not return valid JSON: {"steps":[{"tool":"MemoryTool","args":{"user_id":"AGM22YTCNNCAL6CTFR2CS473VGKQ"}},{"tool":"FilterTool","args":{"filters":{"categories_any":"$1.top_categories
- Trace: `campaign_009_exp_111_run1_trajectories.jsonl`

**planner_memory:personalized-sparse-6**
- Error: task_success=False
- Trace: `campaign_009_exp_111_run1_trajectories.jsonl`

**planner_memory:personalized-sparse-9**
- Error: task_success=False
- Trace: `campaign_009_exp_111_run1_trajectories.jsonl`

**planner_memory:personalized-sparse-12**
- Error: task_success=False
- Trace: `campaign_009_exp_111_run1_trajectories.jsonl`

... and 24 more failures in this stage
