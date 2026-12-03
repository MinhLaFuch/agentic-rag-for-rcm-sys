# Ablation Comparison: reflect_effect_memory_distill_on

**Agent A:** planner_memory (group: exp_101)
**Agent B:** planner_memory (group: exp_111)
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
| llm_latency_seconds | 3.8772 | 2.7057 | -1.1715 | [-2.7367, -0.0465] | 6 |
| completion_tokens | 58.0000 | 29.0000 | -29.0000 | [-52.0000, -6.0000] | 6 |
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
| llm_latency_seconds | 6.8407 | 8.1892 | +1.3485 | [-0.1733, 2.9335] | 20 |
| completion_tokens | 152.1500 | 178.8500 | +26.7000 | [0.0000, 56.0500] | 20 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 19 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |

### Kind: descriptive
⚠️ **ORACLE** (constraints from held-out items - upper bound, not real query)

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 0.6173 | 0.8571 | +0.2398 | [0.1684, 0.3112] | 196 |
|  | McNemar: b=8.0, c=55.0, p=0.001 | | | | |
| recall@10 | 0.0867 | 0.0918 | +0.0051 | [-0.0306, 0.0408] | 196 |
| ndcg@10 | 0.0418 | 0.0477 | +0.0059 | [-0.0079, 0.0203] | 196 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 0.6327 | 0.6480 | +0.0153 | [-0.0510, 0.0816] | 196 |
|  | McNemar: b=20.0, c=23.0, p=1.000 | | | | |
| reflections | 0.0000 | 0.3061 | +0.3061 | [0.2398, 0.3724] | 196 |
| llm_latency_seconds | 7.7267 | 10.9311 | +3.2043 | [2.3066, 4.1581] | 196 |
| completion_tokens | 174.5867 | 235.1173 | +60.5306 | [37.2806, 83.7857] | 196 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 115 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 196 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 196 |

### Kind: exclusion
⚠️ **ORACLE** (constraints from held-out items - upper bound, not real query)

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 0.4250 | 0.5750 | +0.1500 | [-0.0500, 0.3500] | 40 |
|  | McNemar: b=5.0, c=11.0, p=1.000 | | | | |
| recall@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 15 |
| ndcg@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 15 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 0.4250 | 0.5250 | +0.1000 | [-0.1000, 0.3000] | 40 |
|  | McNemar: b=6.0, c=10.0, p=1.000 | | | | |
| reflections | 0.0000 | 0.1250 | +0.1250 | [0.0250, 0.2250] | 40 |
| llm_latency_seconds | 12.4657 | 12.4348 | -0.0310 | [-1.5400, 1.5023] | 40 |
| completion_tokens | 360.7750 | 359.0250 | -1.7500 | [-49.4750, 44.5000] | 40 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 13 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 40 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 40 |

### Kind: similar

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 0.8500 | 0.9000 | +0.0500 | [0.0000, 0.1250] | 40 |
| recall@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 40 |
| ndcg@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 40 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 0.8500 | 0.8500 | +0.0000 | [0.0000, 0.0000] | 40 |
| reflections | 0.0000 | 0.1500 | +0.1500 | [0.0500, 0.2750] | 40 |
| llm_latency_seconds | 7.0281 | 7.5383 | +0.5102 | [-0.7468, 1.7731] | 40 |
| completion_tokens | 150.1000 | 159.2250 | +9.1250 | [-17.3250, 35.6000] | 40 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 34 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 40 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 40 |

### Kind: unanswerable

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 1.0000 | 1.0000 | +0.0000 | [0.0000, 0.0000] | 6 |
| recall@10 | — | — | — | — | 0 |
| ndcg@10 | — | — | — | — | 0 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 1.0000 | 1.0000 | +0.0000 | [0.0000, 0.0000] | 6 |
| reflections | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 6 |
| llm_latency_seconds | 6.1352 | 7.1068 | +0.9717 | [-0.8827, 2.9017] | 6 |
| completion_tokens | 54.3333 | 69.6667 | +15.3333 | [-8.5000, 43.5000] | 6 |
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
| llm_latency_seconds | 3.8772 | 2.7057 | -1.1715 | [-2.7367, -0.0465] | 6 |
| completion_tokens | 58.0000 | 29.0000 | -29.0000 | [-52.0000, -6.0000] | 6 |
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
| llm_latency_seconds | 6.8407 | 8.1892 | +1.3485 | [-0.1733, 2.9335] | 20 |
| completion_tokens | 152.1500 | 178.8500 | +26.7000 | [0.0000, 56.0500] | 20 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 19 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |

### descriptive / cold
⚠️ **ORACLE** (constraints from held-out items - upper bound, not real query)

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 0.5926 | 0.8148 | +0.2222 | [0.0000, 0.4444] | 27 |
|  | McNemar: b=3.0, c=9.0, p=1.000 | | | | |
| recall@10 | 0.0370 | 0.0741 | +0.0370 | [0.0000, 0.1111] | 27 |
| ndcg@10 | 0.0143 | 0.0328 | +0.0185 | [0.0000, 0.0556] | 27 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 0.6296 | 0.5556 | -0.0741 | [-0.2593, 0.1111] | 27 |
| reflections | 0.0000 | 0.2963 | +0.2963 | [0.1481, 0.4815] | 27 |
| llm_latency_seconds | 8.1511 | 10.9542 | +2.8031 | [1.0942, 4.5509] | 27 |
| completion_tokens | 201.0000 | 275.2222 | +74.2222 | [16.5556, 133.3333] | 27 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 13 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 27 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 27 |

### descriptive / sparse
⚠️ **ORACLE** (constraints from held-out items - upper bound, not real query)

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 0.6418 | 0.7910 | +0.1493 | [0.0448, 0.2537] | 67 |
|  | McNemar: b=3.0, c=13.0, p=0.050 | | | | |
| recall@10 | 0.1045 | 0.0896 | -0.0149 | [-0.0597, 0.0299] | 67 |
| ndcg@10 | 0.0562 | 0.0545 | -0.0017 | [-0.0210, 0.0175] | 67 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 0.6567 | 0.6418 | -0.0149 | [-0.1343, 0.1045] | 67 |
|  | McNemar: b=8.0, c=7.0, p=1.000 | | | | |
| reflections | 0.0000 | 0.3134 | +0.3134 | [0.2090, 0.4328] | 67 |
| llm_latency_seconds | 7.4720 | 9.9652 | +2.4932 | [1.1982, 3.8406] | 67 |
| completion_tokens | 163.1343 | 223.4179 | +60.2836 | [23.0746, 100.5821] | 67 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 40 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 67 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 67 |

### descriptive / warm
⚠️ **ORACLE** (constraints from held-out items - upper bound, not real query)

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 0.6078 | 0.9118 | +0.3039 | [0.2059, 0.4020] | 102 |
|  | McNemar: b=2.0, c=33.0, p=0.001 | | | | |
| recall@10 | 0.0882 | 0.0980 | +0.0098 | [-0.0490, 0.0686] | 102 |
| ndcg@10 | 0.0396 | 0.0471 | +0.0076 | [-0.0131, 0.0304] | 102 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 0.6176 | 0.6765 | +0.0588 | [-0.0294, 0.1471] | 102 |
|  | McNemar: b=8.0, c=14.0, p=1.000 | | | | |
| reflections | 0.0000 | 0.3039 | +0.3039 | [0.2157, 0.3922] | 102 |
| llm_latency_seconds | 7.7817 | 11.5594 | +3.7777 | [2.4128, 5.2774] | 102 |
| completion_tokens | 175.1176 | 232.1863 | +57.0686 | [24.7059, 89.8431] | 102 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 62 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 102 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 102 |

### exclusion / sparse
⚠️ **ORACLE** (constraints from held-out items - upper bound, not real query)

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 0.2500 | 0.5500 | +0.3000 | [0.0500, 0.5500] | 20 |
| recall@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 3 |
| ndcg@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 3 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 0.2500 | 0.5000 | +0.2500 | [0.0000, 0.5000] | 20 |
| reflections | 0.0000 | 0.1000 | +0.1000 | [0.0000, 0.2500] | 20 |
| llm_latency_seconds | 14.3704 | 12.8968 | -1.4735 | [-3.5382, 0.5920] | 20 |
| completion_tokens | 410.8500 | 366.7500 | -44.1000 | [-106.6500, 13.6000] | 20 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 5 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |

### exclusion / warm
⚠️ **ORACLE** (constraints from held-out items - upper bound, not real query)

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 0.6000 | 0.6000 | +0.0000 | [-0.2500, 0.3000] | 20 |
| recall@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 12 |
| ndcg@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 12 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 0.6000 | 0.5500 | -0.0500 | [-0.3000, 0.2000] | 20 |
| reflections | 0.0000 | 0.1500 | +0.1500 | [0.0000, 0.3000] | 20 |
| llm_latency_seconds | 10.5611 | 11.9727 | +1.4116 | [-0.6817, 3.4751] | 20 |
| completion_tokens | 310.7000 | 351.3000 | +40.6000 | [-26.1500, 106.2000] | 20 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 8 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |

### similar / sparse

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 0.9000 | 0.9500 | +0.0500 | [0.0000, 0.1500] | 20 |
| recall@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| ndcg@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 0.9000 | 0.9000 | +0.0000 | [0.0000, 0.0000] | 20 |
| reflections | 0.0000 | 0.1000 | +0.1000 | [0.0000, 0.2500] | 20 |
| llm_latency_seconds | 7.2507 | 7.3274 | +0.0767 | [-1.7873, 1.9354] | 20 |
| completion_tokens | 145.5500 | 153.0500 | +7.5000 | [-27.3500, 42.4500] | 20 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 18 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |

### similar / warm

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 0.8000 | 0.8500 | +0.0500 | [0.0000, 0.1500] | 20 |
| recall@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| ndcg@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 0.8000 | 0.8000 | +0.0000 | [0.0000, 0.0000] | 20 |
| reflections | 0.0000 | 0.2000 | +0.2000 | [0.0500, 0.4000] | 20 |
| llm_latency_seconds | 6.8056 | 7.7492 | +0.9436 | [-0.6298, 2.6146] | 20 |
| completion_tokens | 154.6500 | 165.4000 | +10.7500 | [-29.3500, 51.7000] | 20 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 16 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |

### unanswerable / none

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 1.0000 | 1.0000 | +0.0000 | [0.0000, 0.0000] | 6 |
| recall@10 | — | — | — | — | 0 |
| ndcg@10 | — | — | — | — | 0 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 1.0000 | 1.0000 | +0.0000 | [0.0000, 0.0000] | 6 |
| reflections | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 6 |
| llm_latency_seconds | 6.1352 | 7.1068 | +0.9717 | [-0.8827, 2.9017] | 6 |
| completion_tokens | 54.3333 | 69.6667 | +15.3333 | [-8.5000, 43.5000] | 6 |
| answer_fallback | — | — | — | — | 0 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 6 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 6 |
