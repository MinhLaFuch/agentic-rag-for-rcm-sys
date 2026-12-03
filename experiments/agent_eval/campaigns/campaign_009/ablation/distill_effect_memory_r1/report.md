# Ablation Comparison: distill_effect_memory_r1

**Agent A:** planner_memory (group: exp_111)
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
| llm_latency_seconds | 2.7057 | 3.7238 | +1.0182 | [-0.2785, 3.3330] | 6 |
| completion_tokens | 29.0000 | 44.3333 | +15.3333 | [2.0000, 28.6667] | 6 |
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
| llm_latency_seconds | 8.1892 | 7.6031 | -0.5861 | [-2.0995, 0.9929] | 20 |
| completion_tokens | 178.8500 | 153.9000 | -24.9500 | [-60.9500, 9.8500] | 20 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 19 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |

### Kind: descriptive
⚠️ **ORACLE** (constraints from held-out items - upper bound, not real query)

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 0.8571 | 0.0000 | -0.8571 | [-0.9031, -0.8061] | 196 |
|  | McNemar: b=168.0, c=0.0, p=0.001 | | | | |
| recall@10 | 0.0918 | 0.0000 | -0.0918 | [-0.1327, -0.0561] | 196 |
| ndcg@10 | 0.0477 | 0.0000 | -0.0477 | [-0.0713, -0.0266] | 196 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 0.6480 | 0.0051 | -0.6429 | [-0.7092, -0.5765] | 196 |
|  | McNemar: b=126.0, c=0.0, p=0.001 | | | | |
| reflections | 0.3061 | 0.1276 | -0.1786 | [-0.2551, -0.1020] | 196 |
| llm_latency_seconds | 10.9311 | 8.7257 | -2.2053 | [-3.2840, -1.2002] | 196 |
| completion_tokens | 235.1173 | 121.3673 | -113.7500 | [-136.3469, -92.1735] | 196 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 5 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 196 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 196 |

### Kind: exclusion
⚠️ **ORACLE** (constraints from held-out items - upper bound, not real query)

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 0.5750 | 0.4250 | -0.1500 | [-0.3250, 0.0250] | 40 |
|  | McNemar: b=10.0, c=4.0, p=1.000 | | | | |
| recall@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 15 |
| ndcg@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 15 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 0.5250 | 0.4000 | -0.1250 | [-0.3000, 0.0500] | 40 |
|  | McNemar: b=10.0, c=5.0, p=1.000 | | | | |
| reflections | 0.1250 | 0.3250 | +0.2000 | [0.0000, 0.3750] | 40 |
| llm_latency_seconds | 12.4348 | 14.1317 | +1.6969 | [-0.8274, 4.2009] | 40 |
| completion_tokens | 359.0250 | 322.1750 | -36.8500 | [-97.0500, 22.8000] | 40 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 13 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 40 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 40 |

### Kind: similar

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 0.9000 | 0.8750 | -0.0250 | [-0.1250, 0.0500] | 40 |
| recall@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 40 |
| ndcg@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 40 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 0.8500 | 0.8500 | +0.0000 | [0.0000, 0.0000] | 40 |
| reflections | 0.1500 | 0.1500 | +0.0000 | [0.0000, 0.0000] | 40 |
| llm_latency_seconds | 7.5383 | 12.0723 | +4.5340 | [0.5923, 11.4162] | 40 |
| completion_tokens | 159.2250 | 185.4000 | +26.1750 | [0.0750, 54.4250] | 40 |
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
| first_attempt_ok | 1.0000 | 0.0000 | -1.0000 | [-1.0000, -1.0000] | 6 |
| reflections | 0.0000 | 1.0000 | +1.0000 | [1.0000, 1.0000] | 6 |
| llm_latency_seconds | 7.1068 | 15.4998 | +8.3930 | [4.9322, 12.9838] | 6 |
| completion_tokens | 69.6667 | 303.5000 | +233.8333 | [165.5000, 303.6667] | 6 |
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
| llm_latency_seconds | 2.7057 | 3.7238 | +1.0182 | [-0.2785, 3.3330] | 6 |
| completion_tokens | 29.0000 | 44.3333 | +15.3333 | [2.0000, 28.6667] | 6 |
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
| llm_latency_seconds | 8.1892 | 7.6031 | -0.5861 | [-2.0995, 0.9929] | 20 |
| completion_tokens | 178.8500 | 153.9000 | -24.9500 | [-60.9500, 9.8500] | 20 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 19 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |

### descriptive / cold
⚠️ **ORACLE** (constraints from held-out items - upper bound, not real query)

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 0.8148 | 0.0000 | -0.8148 | [-0.9630, -0.6667] | 27 |
|  | McNemar: b=22.0, c=0.0, p=0.001 | | | | |
| recall@10 | 0.0741 | 0.0000 | -0.0741 | [-0.1852, 0.0000] | 27 |
| ndcg@10 | 0.0328 | 0.0000 | -0.0328 | [-0.0842, 0.0000] | 27 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 0.5556 | 0.0000 | -0.5556 | [-0.7407, -0.3704] | 27 |
|  | McNemar: b=15.0, c=0.0, p=0.001 | | | | |
| reflections | 0.2963 | 0.2593 | -0.0370 | [-0.2593, 0.1852] | 27 |
| llm_latency_seconds | 10.9542 | 10.5485 | -0.4057 | [-2.7598, 2.1103] | 27 |
| completion_tokens | 275.2222 | 142.1852 | -133.0370 | [-190.6667, -75.1111] | 27 |
| answer_fallback | — | — | — | — | 0 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 27 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 27 |

### descriptive / sparse
⚠️ **ORACLE** (constraints from held-out items - upper bound, not real query)

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 0.7910 | 0.0000 | -0.7910 | [-0.8806, -0.6866] | 67 |
|  | McNemar: b=53.0, c=0.0, p=0.001 | | | | |
| recall@10 | 0.0896 | 0.0000 | -0.0896 | [-0.1642, -0.0299] | 67 |
| ndcg@10 | 0.0545 | 0.0000 | -0.0545 | [-0.1031, -0.0149] | 67 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 0.6418 | 0.0000 | -0.6418 | [-0.7612, -0.5224] | 67 |
|  | McNemar: b=43.0, c=0.0, p=0.001 | | | | |
| reflections | 0.3134 | 0.1045 | -0.2090 | [-0.3284, -0.1045] | 67 |
| llm_latency_seconds | 9.9652 | 8.8034 | -1.1618 | [-2.7744, 0.3953] | 67 |
| completion_tokens | 223.4179 | 120.5672 | -102.8507 | [-148.4627, -62.8806] | 67 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 3 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 67 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 67 |

### descriptive / warm
⚠️ **ORACLE** (constraints from held-out items - upper bound, not real query)

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 0.9118 | 0.0000 | -0.9118 | [-0.9608, -0.8529] | 102 |
|  | McNemar: b=93.0, c=0.0, p=0.001 | | | | |
| recall@10 | 0.0980 | 0.0000 | -0.0980 | [-0.1569, -0.0490] | 102 |
| ndcg@10 | 0.0471 | 0.0000 | -0.0471 | [-0.0798, -0.0202] | 102 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 0.6765 | 0.0098 | -0.6667 | [-0.7549, -0.5784] | 102 |
|  | McNemar: b=68.0, c=0.0, p=0.001 | | | | |
| reflections | 0.3039 | 0.1078 | -0.1961 | [-0.3039, -0.0882] | 102 |
| llm_latency_seconds | 11.5594 | 8.1922 | -3.3672 | [-4.9243, -1.9286] | 102 |
| completion_tokens | 232.1863 | 116.3824 | -115.8039 | [-143.2549, -89.1961] | 102 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 2 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 102 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 102 |

### exclusion / sparse
⚠️ **ORACLE** (constraints from held-out items - upper bound, not real query)

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 0.5500 | 0.4500 | -0.1000 | [-0.3500, 0.1500] | 20 |
| recall@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 3 |
| ndcg@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 3 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 0.5000 | 0.4500 | -0.0500 | [-0.2500, 0.1500] | 20 |
| reflections | 0.1000 | 0.2000 | +0.1000 | [-0.1500, 0.3500] | 20 |
| llm_latency_seconds | 12.8968 | 13.5813 | +0.6845 | [-2.1709, 3.5745] | 20 |
| completion_tokens | 366.7500 | 310.2500 | -56.5000 | [-124.8500, 14.7000] | 20 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 7 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |

### exclusion / warm
⚠️ **ORACLE** (constraints from held-out items - upper bound, not real query)

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 0.6000 | 0.4000 | -0.2000 | [-0.4500, 0.0500] | 20 |
| recall@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 12 |
| ndcg@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 12 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 0.5500 | 0.3500 | -0.2000 | [-0.5000, 0.1000] | 20 |
|  | McNemar: b=7.0, c=3.0, p=1.000 | | | | |
| reflections | 0.1500 | 0.4500 | +0.3000 | [0.0000, 0.5500] | 20 |
| llm_latency_seconds | 11.9727 | 14.6821 | +2.7094 | [-1.3647, 6.9752] | 20 |
| completion_tokens | 351.3000 | 334.1000 | -17.2000 | [-112.4000, 80.8000] | 20 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 6 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |

### similar / sparse

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 0.9500 | 0.9000 | -0.0500 | [-0.1500, 0.0000] | 20 |
| recall@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| ndcg@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 0.9000 | 0.9000 | +0.0000 | [0.0000, 0.0000] | 20 |
| reflections | 0.1000 | 0.1000 | +0.0000 | [0.0000, 0.0000] | 20 |
| llm_latency_seconds | 7.3274 | 14.1361 | +6.8087 | [-0.3161, 19.6783] | 20 |
| completion_tokens | 153.0500 | 155.3500 | +2.3000 | [-24.4500, 28.7500] | 20 |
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
| llm_latency_seconds | 7.7492 | 10.0085 | +2.2593 | [0.5079, 4.3321] | 20 |
| completion_tokens | 165.4000 | 215.4500 | +50.0500 | [7.7500, 95.5500] | 20 |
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
| first_attempt_ok | 1.0000 | 0.0000 | -1.0000 | [-1.0000, -1.0000] | 6 |
| reflections | 0.0000 | 1.0000 | +1.0000 | [1.0000, 1.0000] | 6 |
| llm_latency_seconds | 7.1068 | 15.4998 | +8.3930 | [4.9322, 12.9838] | 6 |
| completion_tokens | 69.6667 | 303.5000 | +233.8333 | [165.5000, 303.6667] | 6 |
| answer_fallback | — | — | — | — | 0 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 6 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 6 |
