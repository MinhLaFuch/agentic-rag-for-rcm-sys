# Ablation Comparison: memory_effect_r1_distill_off

**Agent A:** planner (group: exp_010)
**Agent B:** planner_memory (group: exp_110)
**Bootstrap resamples:** 10000
**Confidence level:** 95.0%
**k:** 10

**Number of paired requests:** 348

**Variance:** Only 1 run per group, cannot compute variance

## Results by Kind (aggregated across segments)

### Kind: ambiguous

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 1.0000 | 1.0000 | +0.0000 | [0.0000, 0.0000] | 6 |
| recall@10 | — | — | — | — | 0 |
| ndcg@10 | — | — | — | — | 0 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 1.0000 | 1.0000 | +0.0000 | [0.0000, 0.0000] | 6 |
| reflections | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 6 |
| llm_latency_seconds | 4.0598 | 3.7238 | -0.3360 | [-1.3047, 0.4868] | 6 |
| completion_tokens | 101.0000 | 44.3333 | -56.6667 | [-107.0000, -6.3333] | 6 |
| answer_fallback | — | — | — | — | 0 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 6 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 6 |

### Kind: cold_text
⚠️ **ORACLE** (constraints from held-out items - upper bound, not real query)

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 0.9500 | 0.9500 | +0.0000 | [0.0000, 0.0000] | 20 |
| recall@10 | 0.1000 | 0.1000 | +0.0000 | [0.0000, 0.0000] | 20 |
| ndcg@10 | 0.0317 | 0.0317 | +0.0000 | [0.0000, 0.0000] | 20 |
| constraint_satisfaction | 0.9500 | 0.9500 | +0.0000 | [0.0000, 0.0000] | 20 |
| first_attempt_ok | 0.9500 | 0.9500 | +0.0000 | [0.0000, 0.0000] | 20 |
| reflections | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| llm_latency_seconds | 8.0899 | 7.6031 | -0.4868 | [-1.8216, 0.9414] | 20 |
| completion_tokens | 155.6000 | 153.9000 | -1.7000 | [-25.2000, 22.4000] | 20 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 19 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |

### Kind: descriptive
⚠️ **ORACLE** (constraints from held-out items - upper bound, not real query)

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 196 |
| recall@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 196 |
| ndcg@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 196 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 0.2806 | 0.0051 | -0.2755 | [-0.3418, -0.2092] | 196 |
|  | McNemar: b=55.0, c=1.0, p=0.001 | | | | |
| reflections | 0.0153 | 0.1276 | +0.1122 | [0.0612, 0.1633] | 196 |
| llm_latency_seconds | 9.4049 | 8.7257 | -0.6792 | [-1.3141, 0.0018] | 196 |
| completion_tokens | 167.3061 | 121.3673 | -45.9388 | [-57.1888, -34.7296] | 196 |
| answer_fallback | — | — | — | — | 0 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 196 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 196 |

### Kind: exclusion
⚠️ **ORACLE** (constraints from held-out items - upper bound, not real query)

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 1.0000 | 0.4250 | -0.5750 | [-0.7250, -0.4250] | 40 |
|  | McNemar: b=23.0, c=0.0, p=0.001 | | | | |
| recall@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 15 |
| ndcg@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 15 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 1.0000 | 0.4000 | -0.6000 | [-0.7500, -0.4500] | 40 |
|  | McNemar: b=24.0, c=0.0, p=0.001 | | | | |
| reflections | 0.0000 | 0.3250 | +0.3250 | [0.1750, 0.4750] | 40 |
| llm_latency_seconds | 7.6149 | 14.1317 | +6.5168 | [4.4462, 8.6641] | 40 |
| completion_tokens | 182.0000 | 322.1750 | +140.1750 | [96.2250, 185.9500] | 40 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 17 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 40 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 40 |

### Kind: similar

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 0.8750 | 0.8750 | +0.0000 | [-0.0750, 0.0750] | 40 |
| recall@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 40 |
| ndcg@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 40 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 0.8500 | 0.8500 | +0.0000 | [0.0000, 0.0000] | 40 |
| reflections | 0.1500 | 0.1500 | +0.0000 | [0.0000, 0.0000] | 40 |
| llm_latency_seconds | 8.7109 | 12.0723 | +3.3614 | [-0.1323, 9.6543] | 40 |
| completion_tokens | 175.2000 | 185.4000 | +10.2000 | [-7.1250, 30.9250] | 40 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 34 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 40 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 40 |

### Kind: unanswerable

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 1.0000 | 0.5000 | -0.5000 | [-0.8333, -0.1667] | 6 |
| recall@10 | — | — | — | — | 0 |
| ndcg@10 | — | — | — | — | 0 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 6 |
| reflections | 1.0000 | 1.0000 | +0.0000 | [0.0000, 0.0000] | 6 |
| llm_latency_seconds | 16.4788 | 15.4998 | -0.9790 | [-6.0362, 5.7837] | 6 |
| completion_tokens | 269.8333 | 303.5000 | +33.6667 | [-33.0000, 130.5000] | 6 |
| answer_fallback | — | — | — | — | 0 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 6 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 6 |

## Results by Kind × Segment

### ambiguous / none

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 1.0000 | 1.0000 | +0.0000 | [0.0000, 0.0000] | 6 |
| recall@10 | — | — | — | — | 0 |
| ndcg@10 | — | — | — | — | 0 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 1.0000 | 1.0000 | +0.0000 | [0.0000, 0.0000] | 6 |
| reflections | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 6 |
| llm_latency_seconds | 4.0598 | 3.7238 | -0.3360 | [-1.3047, 0.4868] | 6 |
| completion_tokens | 101.0000 | 44.3333 | -56.6667 | [-107.0000, -6.3333] | 6 |
| answer_fallback | — | — | — | — | 0 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 6 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 6 |

### cold_text / cold
⚠️ **ORACLE** (constraints from held-out items - upper bound, not real query)

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 0.9500 | 0.9500 | +0.0000 | [0.0000, 0.0000] | 20 |
| recall@10 | 0.1000 | 0.1000 | +0.0000 | [0.0000, 0.0000] | 20 |
| ndcg@10 | 0.0317 | 0.0317 | +0.0000 | [0.0000, 0.0000] | 20 |
| constraint_satisfaction | 0.9500 | 0.9500 | +0.0000 | [0.0000, 0.0000] | 20 |
| first_attempt_ok | 0.9500 | 0.9500 | +0.0000 | [0.0000, 0.0000] | 20 |
| reflections | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| llm_latency_seconds | 8.0899 | 7.6031 | -0.4868 | [-1.8216, 0.9414] | 20 |
| completion_tokens | 155.6000 | 153.9000 | -1.7000 | [-25.2000, 22.4000] | 20 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 19 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |

### descriptive / cold
⚠️ **ORACLE** (constraints from held-out items - upper bound, not real query)

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 27 |
| recall@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 27 |
| ndcg@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 27 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 0.1111 | 0.0000 | -0.1111 | [-0.2593, 0.0000] | 27 |
| reflections | 0.0000 | 0.2593 | +0.2593 | [0.1111, 0.4444] | 27 |
| llm_latency_seconds | 9.4641 | 10.5485 | +1.0843 | [-1.2586, 3.8487] | 27 |
| completion_tokens | 180.4074 | 142.1852 | -38.2222 | [-72.1481, -3.1852] | 27 |
| answer_fallback | — | — | — | — | 0 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 27 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 27 |

### descriptive / sparse
⚠️ **ORACLE** (constraints from held-out items - upper bound, not real query)

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 67 |
| recall@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 67 |
| ndcg@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 67 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 0.3284 | 0.0000 | -0.3284 | [-0.4478, -0.2090] | 67 |
|  | McNemar: b=22.0, c=0.0, p=0.001 | | | | |
| reflections | 0.0149 | 0.1045 | +0.0896 | [0.0149, 0.1791] | 67 |
| llm_latency_seconds | 9.0967 | 8.8034 | -0.2933 | [-1.2461, 0.6912] | 67 |
| completion_tokens | 160.5075 | 120.5672 | -39.9403 | [-57.2985, -22.4478] | 67 |
| answer_fallback | — | — | — | — | 0 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 67 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 67 |

### descriptive / warm
⚠️ **ORACLE** (constraints from held-out items - upper bound, not real query)

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 102 |
| recall@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 102 |
| ndcg@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 102 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 0.2941 | 0.0098 | -0.2843 | [-0.3725, -0.1961] | 102 |
|  | McNemar: b=30.0, c=1.0, p=0.001 | | | | |
| reflections | 0.0196 | 0.1078 | +0.0882 | [0.0294, 0.1569] | 102 |
| llm_latency_seconds | 9.5917 | 8.1922 | -1.3995 | [-2.2604, -0.5196] | 102 |
| completion_tokens | 168.3039 | 116.3824 | -51.9216 | [-68.2353, -35.8039] | 102 |
| answer_fallback | — | — | — | — | 0 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 102 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 102 |

### exclusion / sparse
⚠️ **ORACLE** (constraints from held-out items - upper bound, not real query)

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 1.0000 | 0.4500 | -0.5500 | [-0.7500, -0.3500] | 20 |
|  | McNemar: b=11.0, c=0.0, p=0.010 | | | | |
| recall@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 3 |
| ndcg@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 3 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 1.0000 | 0.4500 | -0.5500 | [-0.7500, -0.3500] | 20 |
|  | McNemar: b=11.0, c=0.0, p=0.010 | | | | |
| reflections | 0.0000 | 0.2000 | +0.2000 | [0.0500, 0.4000] | 20 |
| llm_latency_seconds | 8.2078 | 13.5813 | +5.3735 | [3.0249, 8.0405] | 20 |
| completion_tokens | 186.6000 | 310.2500 | +123.6500 | [70.1500, 186.0500] | 20 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 9 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |

### exclusion / warm
⚠️ **ORACLE** (constraints from held-out items - upper bound, not real query)

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 1.0000 | 0.4000 | -0.6000 | [-0.8000, -0.4000] | 20 |
|  | McNemar: b=12.0, c=0.0, p=0.010 | | | | |
| recall@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 12 |
| ndcg@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 12 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 1.0000 | 0.3500 | -0.6500 | [-0.8500, -0.4500] | 20 |
|  | McNemar: b=13.0, c=0.0, p=0.001 | | | | |
| reflections | 0.0000 | 0.4500 | +0.4500 | [0.2500, 0.6500] | 20 |
| llm_latency_seconds | 7.0220 | 14.6821 | +7.6601 | [4.4654, 11.0539] | 20 |
| completion_tokens | 177.4000 | 334.1000 | +156.7000 | [89.3500, 226.0000] | 20 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 8 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |

### similar / sparse

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 0.9000 | 0.9000 | +0.0000 | [0.0000, 0.0000] | 20 |
| recall@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| ndcg@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 0.9000 | 0.9000 | +0.0000 | [0.0000, 0.0000] | 20 |
| reflections | 0.1000 | 0.1000 | +0.0000 | [0.0000, 0.0000] | 20 |
| llm_latency_seconds | 8.5032 | 14.1361 | +5.6329 | [-0.9576, 17.6608] | 20 |
| completion_tokens | 163.5000 | 155.3500 | -8.1500 | [-25.3500, 10.0000] | 20 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 18 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |

### similar / warm

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 0.8500 | 0.8500 | +0.0000 | [-0.1500, 0.1500] | 20 |
| recall@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| ndcg@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 0.8000 | 0.8000 | +0.0000 | [0.0000, 0.0000] | 20 |
| reflections | 0.2000 | 0.2000 | +0.0000 | [0.0000, 0.0000] | 20 |
| llm_latency_seconds | 8.9187 | 10.0085 | +1.0899 | [-0.0494, 2.3250] | 20 |
| completion_tokens | 186.9000 | 215.4500 | +28.5500 | [0.3000, 63.5000] | 20 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 16 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |

### unanswerable / none

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 1.0000 | 0.5000 | -0.5000 | [-0.8333, -0.1667] | 6 |
| recall@10 | — | — | — | — | 0 |
| ndcg@10 | — | — | — | — | 0 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 6 |
| reflections | 1.0000 | 1.0000 | +0.0000 | [0.0000, 0.0000] | 6 |
| llm_latency_seconds | 16.4788 | 15.4998 | -0.9790 | [-6.0362, 5.7837] | 6 |
| completion_tokens | 269.8333 | 303.5000 | +33.6667 | [-33.0000, 130.5000] | 6 |
| answer_fallback | — | — | — | — | 0 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 6 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 6 |
