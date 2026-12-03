# Ablation Comparison: reflect_effect_planner_distill_on

**Agent A:** planner (group: exp_001)
**Agent B:** planner (group: exp_011)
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
| llm_latency_seconds | 3.1822 | 2.7550 | -0.4272 | [-0.7710, -0.0938] | 6 |
| completion_tokens | 33.6667 | 34.1667 | +0.5000 | [-0.3333, 1.6667] | 6 |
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
| llm_latency_seconds | 6.9148 | 6.7961 | -0.1187 | [-1.0007, 0.6484] | 20 |
| completion_tokens | 156.2000 | 145.3500 | -10.8500 | [-30.5500, 3.8000] | 20 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 19 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |

### Kind: descriptive
⚠️ **ORACLE** (constraints from held-out items - upper bound, not real query)

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 0.5612 | 0.8673 | +0.3061 | [0.2245, 0.3827] | 196 |
|  | McNemar: b=11.0, c=71.0, p=0.001 | | | | |
| recall@10 | 0.0918 | 0.0918 | +0.0000 | [-0.0306, 0.0306] | 196 |
| ndcg@10 | 0.0532 | 0.0493 | -0.0039 | [-0.0234, 0.0146] | 196 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 0.6020 | 0.6224 | +0.0204 | [-0.0510, 0.0918] | 196 |
|  | McNemar: b=24.0, c=28.0, p=1.000 | | | | |
| reflections | 0.0000 | 0.3163 | +0.3163 | [0.2500, 0.3827] | 196 |
| llm_latency_seconds | 8.5570 | 9.7680 | +1.2111 | [0.5017, 1.9140] | 196 |
| completion_tokens | 212.3776 | 246.5459 | +34.1684 | [13.8214, 54.5663] | 196 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 105 |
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
| llm_latency_seconds | 7.1164 | 6.8390 | -0.2774 | [-0.9006, 0.2910] | 40 |
| completion_tokens | 172.4500 | 168.7250 | -3.7250 | [-12.1750, 2.8500] | 40 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 40 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 40 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 40 |

### Kind: personalized

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | — | — | — | — | 0 |
| recall@10 | 0.0125 | 0.0187 | +0.0062 | [0.0000, 0.0187] | 40 |
| ndcg@10 | 0.0122 | 0.0150 | +0.0028 | [0.0000, 0.0085] | 40 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 1.0000 | 1.0000 | +0.0000 | [0.0000, 0.0000] | 40 |
| reflections | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 40 |
| llm_latency_seconds | 7.3281 | 7.6667 | +0.3387 | [-0.2707, 0.9531] | 40 |
| completion_tokens | 145.8250 | 157.9250 | +12.1000 | [3.9500, 20.7500] | 40 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 40 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 40 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 40 |

### Kind: similar

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 0.8500 | 0.9500 | +0.1000 | [0.0250, 0.2000] | 40 |
| recall@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 40 |
| ndcg@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 40 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 0.8500 | 0.8500 | +0.0000 | [0.0000, 0.0000] | 40 |
| reflections | 0.0000 | 0.1500 | +0.1500 | [0.0500, 0.2750] | 40 |
| llm_latency_seconds | 5.2735 | 6.8758 | +1.6023 | [0.4816, 2.8874] | 40 |
| completion_tokens | 124.8500 | 168.9250 | +44.0750 | [15.4750, 78.6250] | 40 |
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
| llm_latency_seconds | 7.2267 | 6.0780 | -1.1487 | [-2.7453, 0.4112] | 6 |
| completion_tokens | 80.3333 | 65.6667 | -14.6667 | [-49.8333, 10.0000] | 6 |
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
| llm_latency_seconds | 3.1822 | 2.7550 | -0.4272 | [-0.7710, -0.0938] | 6 |
| completion_tokens | 33.6667 | 34.1667 | +0.5000 | [-0.3333, 1.6667] | 6 |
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
| llm_latency_seconds | 6.9148 | 6.7961 | -0.1187 | [-1.0007, 0.6484] | 20 |
| completion_tokens | 156.2000 | 145.3500 | -10.8500 | [-30.5500, 3.8000] | 20 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 19 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |

### descriptive / cold
⚠️ **ORACLE** (constraints from held-out items - upper bound, not real query)

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 0.5556 | 0.9259 | +0.3704 | [0.1481, 0.5556] | 27 |
|  | McNemar: b=1.0, c=11.0, p=0.010 | | | | |
| recall@10 | 0.0370 | 0.0741 | +0.0370 | [0.0000, 0.1111] | 27 |
| ndcg@10 | 0.0143 | 0.0328 | +0.0185 | [0.0000, 0.0556] | 27 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 0.6667 | 0.6667 | +0.0000 | [-0.1852, 0.1852] | 27 |
| reflections | 0.0000 | 0.2963 | +0.2963 | [0.1481, 0.4815] | 27 |
| llm_latency_seconds | 9.1330 | 9.8588 | +0.7257 | [-1.5021, 3.0214] | 27 |
| completion_tokens | 249.3333 | 261.0000 | +11.6667 | [-64.8148, 77.9630] | 27 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 15 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 27 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 27 |

### descriptive / sparse
⚠️ **ORACLE** (constraints from held-out items - upper bound, not real query)

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 0.6269 | 0.8209 | +0.1940 | [0.0448, 0.3433] | 67 |
|  | McNemar: b=7.0, c=20.0, p=0.050 | | | | |
| recall@10 | 0.1343 | 0.1194 | -0.0149 | [-0.0746, 0.0448] | 67 |
| ndcg@10 | 0.0818 | 0.0652 | -0.0166 | [-0.0571, 0.0145] | 67 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 0.6567 | 0.6418 | -0.0149 | [-0.1493, 0.1194] | 67 |
|  | McNemar: b=10.0, c=9.0, p=1.000 | | | | |
| reflections | 0.0000 | 0.2388 | +0.2388 | [0.1343, 0.3433] | 67 |
| llm_latency_seconds | 8.3729 | 9.2918 | +0.9189 | [-0.2413, 2.1132] | 67 |
| completion_tokens | 208.3881 | 219.0149 | +10.6269 | [-19.9254, 42.0896] | 67 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 36 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 67 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 67 |

### descriptive / warm
⚠️ **ORACLE** (constraints from held-out items - upper bound, not real query)

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 0.5196 | 0.8824 | +0.3627 | [0.2549, 0.4608] | 102 |
|  | McNemar: b=3.0, c=40.0, p=0.001 | | | | |
| recall@10 | 0.0784 | 0.0784 | +0.0000 | [-0.0392, 0.0392] | 102 |
| ndcg@10 | 0.0447 | 0.0432 | -0.0016 | [-0.0262, 0.0262] | 102 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 0.5490 | 0.5980 | +0.0490 | [-0.0490, 0.1471] | 102 |
|  | McNemar: b=11.0, c=16.0, p=1.000 | | | | |
| reflections | 0.0000 | 0.3725 | +0.3725 | [0.2745, 0.4706] | 102 |
| llm_latency_seconds | 8.5254 | 10.0569 | +1.5315 | [0.5878, 2.4697] | 102 |
| completion_tokens | 205.2157 | 260.8039 | +55.5882 | [28.2941, 82.7843] | 102 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 54 |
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
| llm_latency_seconds | 7.5556 | 6.7812 | -0.7744 | [-1.8002, 0.1794] | 20 |
| completion_tokens | 180.9500 | 169.3500 | -11.6000 | [-26.4000, 0.1500] | 20 |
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
| llm_latency_seconds | 6.6773 | 6.8968 | +0.2195 | [-0.3560, 0.7663] | 20 |
| completion_tokens | 163.9500 | 168.1000 | +4.1500 | [-1.0000, 9.0000] | 20 |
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
| llm_latency_seconds | 7.1672 | 7.5568 | +0.3896 | [-0.2564, 1.0709] | 20 |
| completion_tokens | 144.5500 | 155.1000 | +10.5500 | [0.6000, 20.3000] | 20 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |

### personalized / warm

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | — | — | — | — | 0 |
| recall@10 | 0.0250 | 0.0375 | +0.0125 | [0.0000, 0.0375] | 20 |
| ndcg@10 | 0.0244 | 0.0300 | +0.0056 | [0.0000, 0.0169] | 20 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 1.0000 | 1.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| reflections | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| llm_latency_seconds | 7.4889 | 7.7766 | +0.2877 | [-0.7224, 1.3095] | 20 |
| completion_tokens | 147.1000 | 160.7500 | +13.6500 | [0.5500, 28.0000] | 20 |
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
| llm_latency_seconds | 5.0501 | 6.8960 | +1.8460 | [0.4569, 3.6295] | 20 |
| completion_tokens | 124.8500 | 163.4500 | +38.6000 | [1.5500, 92.7000] | 20 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 18 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |

### similar / warm

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 0.8000 | 1.0000 | +0.2000 | [0.0500, 0.4000] | 20 |
| recall@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| ndcg@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 0.8000 | 0.8000 | +0.0000 | [0.0000, 0.0000] | 20 |
| reflections | 0.0000 | 0.2000 | +0.2000 | [0.0500, 0.4000] | 20 |
| llm_latency_seconds | 5.4969 | 6.8555 | +1.3587 | [-0.2840, 3.2445] | 20 |
| completion_tokens | 124.8500 | 174.4000 | +49.5500 | [11.6000, 95.5000] | 20 |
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
| llm_latency_seconds | 7.2267 | 6.0780 | -1.1487 | [-2.7453, 0.4112] | 6 |
| completion_tokens | 80.3333 | 65.6667 | -14.6667 | [-49.8333, 10.0000] | 6 |
| answer_fallback | — | — | — | — | 0 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 6 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 6 |
