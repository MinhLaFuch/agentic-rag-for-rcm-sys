# Ablation Comparison: reflect_effect_planner_distill_off

**Agent A:** planner (group: exp_000)
**Agent B:** planner (group: exp_010)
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
| llm_latency_seconds | 2.8567 | 4.0598 | +1.2032 | [-1.5182, 4.7760] | 6 |
| completion_tokens | 33.0000 | 101.0000 | +68.0000 | [11.1667, 126.3333] | 6 |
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
| llm_latency_seconds | 7.4273 | 8.0899 | +0.6626 | [-0.6418, 1.9876] | 20 |
| completion_tokens | 204.1000 | 155.6000 | -48.5000 | [-75.9500, -23.4500] | 20 |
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
| first_attempt_ok | 0.0306 | 0.2806 | +0.2500 | [0.1837, 0.3163] | 196 |
|  | McNemar: b=4.0, c=53.0, p=0.001 | | | | |
| reflections | 0.0000 | 0.0153 | +0.0153 | [0.0000, 0.0357] | 196 |
| llm_latency_seconds | 5.3709 | 9.4049 | +4.0341 | [3.4969, 4.5411] | 196 |
| completion_tokens | 99.0918 | 167.3061 | +68.2143 | [54.3367, 82.0561] | 196 |
| answer_fallback | — | — | — | — | 0 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 196 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 196 |

### Kind: exclusion
⚠️ **ORACLE** (constraints from held-out items - upper bound, not real query)

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 1.0000 | 1.0000 | +0.0000 | [0.0000, 0.0000] | 40 |
| recall@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 15 |
| ndcg@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 15 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 1.0000 | 1.0000 | +0.0000 | [0.0000, 0.0000] | 40 |
| reflections | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 40 |
| llm_latency_seconds | 6.9769 | 7.6149 | +0.6380 | [-0.2112, 1.4320] | 40 |
| completion_tokens | 198.2000 | 182.0000 | -16.2000 | [-33.7250, 0.1250] | 40 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 40 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 40 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 40 |

### Kind: personalized

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | — | — | — | — | 0 |
| recall@10 | 0.0125 | 0.0125 | +0.0000 | [0.0000, 0.0000] | 40 |
| ndcg@10 | 0.0122 | 0.0122 | +0.0000 | [0.0000, 0.0000] | 40 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 1.0000 | 1.0000 | +0.0000 | [0.0000, 0.0000] | 40 |
| reflections | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 40 |
| llm_latency_seconds | 5.4653 | 7.5159 | +2.0507 | [1.6336, 2.4694] | 40 |
| completion_tokens | 169.4750 | 161.6000 | -7.8750 | [-17.5000, 0.4750] | 40 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 40 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 40 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 40 |

### Kind: similar

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 0.8500 | 0.8750 | +0.0250 | [0.0000, 0.0750] | 40 |
| recall@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 40 |
| ndcg@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 40 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 0.8500 | 0.8500 | +0.0000 | [0.0000, 0.0000] | 40 |
| reflections | 0.0000 | 0.1500 | +0.1500 | [0.0500, 0.2750] | 40 |
| llm_latency_seconds | 4.8895 | 8.7109 | +3.8214 | [2.6613, 5.1883] | 40 |
| completion_tokens | 122.9000 | 175.2000 | +52.3000 | [22.4750, 88.6500] | 40 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 34 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 40 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 40 |

### Kind: unanswerable

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 0.0000 | 1.0000 | +1.0000 | [1.0000, 1.0000] | 6 |
| recall@10 | — | — | — | — | 0 |
| ndcg@10 | — | — | — | — | 0 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 6 |
| reflections | 0.0000 | 1.0000 | +1.0000 | [1.0000, 1.0000] | 6 |
| llm_latency_seconds | 6.8855 | 16.4788 | +9.5933 | [6.1275, 12.9447] | 6 |
| completion_tokens | 133.0000 | 269.8333 | +136.8333 | [87.5000, 179.6667] | 6 |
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
| llm_latency_seconds | 2.8567 | 4.0598 | +1.2032 | [-1.5182, 4.7760] | 6 |
| completion_tokens | 33.0000 | 101.0000 | +68.0000 | [11.1667, 126.3333] | 6 |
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
| llm_latency_seconds | 7.4273 | 8.0899 | +0.6626 | [-0.6418, 1.9876] | 20 |
| completion_tokens | 204.1000 | 155.6000 | -48.5000 | [-75.9500, -23.4500] | 20 |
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
| first_attempt_ok | 0.0000 | 0.1111 | +0.1111 | [0.0000, 0.2593] | 27 |
| reflections | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 27 |
| llm_latency_seconds | 5.6152 | 9.4641 | +3.8489 | [2.5122, 5.1839] | 27 |
| completion_tokens | 101.5185 | 180.4074 | +78.8889 | [44.2963, 112.5926] | 27 |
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
| first_attempt_ok | 0.0299 | 0.3284 | +0.2985 | [0.1791, 0.4179] | 67 |
|  | McNemar: b=1.0, c=21.0, p=0.001 | | | | |
| reflections | 0.0000 | 0.0149 | +0.0149 | [0.0000, 0.0448] | 67 |
| llm_latency_seconds | 5.2096 | 9.0967 | +3.8870 | [3.1930, 4.5551] | 67 |
| completion_tokens | 103.8060 | 160.5075 | +56.7015 | [33.8060, 79.0448] | 67 |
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
| first_attempt_ok | 0.0392 | 0.2941 | +0.2549 | [0.1569, 0.3529] | 102 |
|  | McNemar: b=3.0, c=29.0, p=0.001 | | | | |
| reflections | 0.0000 | 0.0196 | +0.0196 | [0.0000, 0.0490] | 102 |
| llm_latency_seconds | 5.4121 | 9.5917 | +4.1797 | [3.3780, 4.9609] | 102 |
| completion_tokens | 95.3529 | 168.3039 | +72.9510 | [52.9902, 93.0980] | 102 |
| answer_fallback | — | — | — | — | 0 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 102 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 102 |

### exclusion / sparse
⚠️ **ORACLE** (constraints from held-out items - upper bound, not real query)

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 1.0000 | 1.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| recall@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 3 |
| ndcg@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 3 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 1.0000 | 1.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| reflections | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| llm_latency_seconds | 6.3235 | 8.2078 | +1.8843 | [0.9190, 2.7186] | 20 |
| completion_tokens | 190.8000 | 186.6000 | -4.2000 | [-22.9000, 12.6000] | 20 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |

### exclusion / warm
⚠️ **ORACLE** (constraints from held-out items - upper bound, not real query)

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 1.0000 | 1.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| recall@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 12 |
| ndcg@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 12 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 1.0000 | 1.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| reflections | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| llm_latency_seconds | 7.6304 | 7.0220 | -0.6084 | [-1.7866, 0.4596] | 20 |
| completion_tokens | 205.6000 | 177.4000 | -28.2000 | [-57.7500, -1.3000] | 20 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |

### personalized / sparse

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | — | — | — | — | 0 |
| recall@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| ndcg@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 1.0000 | 1.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| reflections | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| llm_latency_seconds | 5.6063 | 7.5868 | +1.9806 | [1.3928, 2.5743] | 20 |
| completion_tokens | 177.5000 | 166.3000 | -11.2000 | [-26.2500, 2.9500] | 20 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |

### personalized / warm

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | — | — | — | — | 0 |
| recall@10 | 0.0250 | 0.0250 | +0.0000 | [0.0000, 0.0000] | 20 |
| ndcg@10 | 0.0244 | 0.0244 | +0.0000 | [0.0000, 0.0000] | 20 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 1.0000 | 1.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| reflections | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| llm_latency_seconds | 5.3243 | 7.4451 | +2.1208 | [1.5480, 2.7038] | 20 |
| completion_tokens | 161.4500 | 156.9000 | -4.5500 | [-14.7500, 4.0000] | 20 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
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
| reflections | 0.0000 | 0.1000 | +0.1000 | [0.0000, 0.2500] | 20 |
| llm_latency_seconds | 4.9836 | 8.5032 | +3.5196 | [2.0393, 5.3406] | 20 |
| completion_tokens | 123.0500 | 163.5000 | +40.4500 | [11.6500, 82.2000] | 20 |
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
| llm_latency_seconds | 4.7954 | 8.9187 | +4.1233 | [2.3867, 6.2240] | 20 |
| completion_tokens | 122.7500 | 186.9000 | +64.1500 | [13.1500, 124.3000] | 20 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 16 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |

### unanswerable / none

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 0.0000 | 1.0000 | +1.0000 | [1.0000, 1.0000] | 6 |
| recall@10 | — | — | — | — | 0 |
| ndcg@10 | — | — | — | — | 0 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 6 |
| reflections | 0.0000 | 1.0000 | +1.0000 | [1.0000, 1.0000] | 6 |
| llm_latency_seconds | 6.8855 | 16.4788 | +9.5933 | [6.1275, 12.9447] | 6 |
| completion_tokens | 133.0000 | 269.8333 | +136.8333 | [87.5000, 179.6667] | 6 |
| answer_fallback | — | — | — | — | 0 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 6 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 6 |
