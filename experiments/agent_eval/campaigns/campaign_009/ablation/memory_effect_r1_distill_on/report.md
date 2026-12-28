# Ablation Comparison: memory_effect_r1_distill_on

**Agent A:** planner (group: exp_011)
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
| llm_latency_seconds | 2.7550 | 2.7057 | -0.0493 | [-0.8358, 0.8675] | 6 |
| completion_tokens | 34.1667 | 29.0000 | -5.1667 | [-11.0000, 0.0000] | 6 |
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
| llm_latency_seconds | 6.7961 | 8.1892 | +1.3930 | [0.1367, 2.6899] | 20 |
| completion_tokens | 145.3500 | 178.8500 | +33.5000 | [7.8500, 59.7500] | 20 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 19 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |

### Kind: descriptive
⚠️ **ORACLE** (constraints from held-out items - upper bound, not real query)

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 0.8673 | 0.8571 | -0.0102 | [-0.0714, 0.0510] | 196 |
|  | McNemar: b=19.0, c=17.0, p=1.000 | | | | |
| recall@10 | 0.0918 | 0.0918 | +0.0000 | [-0.0306, 0.0306] | 196 |
| ndcg@10 | 0.0493 | 0.0477 | -0.0016 | [-0.0229, 0.0187] | 196 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 0.6224 | 0.6480 | +0.0255 | [-0.0459, 0.0969] | 196 |
|  | McNemar: b=22.0, c=27.0, p=1.000 | | | | |
| reflections | 0.3163 | 0.3061 | -0.0102 | [-0.0765, 0.0561] | 196 |
| llm_latency_seconds | 9.7680 | 10.9311 | +1.1630 | [0.1880, 2.2255] | 196 |
| completion_tokens | 246.5459 | 235.1173 | -11.4286 | [-35.1786, 12.8010] | 196 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 156 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 196 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 196 |

### Kind: exclusion
⚠️ **ORACLE** (constraints from held-out items - upper bound, not real query)

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 1.0000 | 0.5750 | -0.4250 | [-0.5750, -0.2750] | 40 |
|  | McNemar: b=17.0, c=0.0, p=0.001 | | | | |
| recall@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 15 |
| ndcg@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 15 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 1.0000 | 0.5250 | -0.4750 | [-0.6250, -0.3250] | 40 |
|  | McNemar: b=19.0, c=0.0, p=0.001 | | | | |
| reflections | 0.0000 | 0.1250 | +0.1250 | [0.0250, 0.2250] | 40 |
| llm_latency_seconds | 6.8390 | 12.4348 | +5.5957 | [4.2151, 7.0094] | 40 |
| completion_tokens | 168.7250 | 359.0250 | +190.3000 | [146.4500, 235.5750] | 40 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 23 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 40 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 40 |

### Kind: similar

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 0.9500 | 0.9000 | -0.0500 | [-0.1500, 0.0500] | 40 |
| recall@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 40 |
| ndcg@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 40 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 0.8500 | 0.8500 | +0.0000 | [0.0000, 0.0000] | 40 |
| reflections | 0.1500 | 0.1500 | +0.0000 | [0.0000, 0.0000] | 40 |
| llm_latency_seconds | 6.8758 | 7.5383 | +0.6625 | [-0.2476, 1.6319] | 40 |
| completion_tokens | 168.9250 | 159.2250 | -9.7000 | [-32.3000, 10.3750] | 40 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 35 |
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
| llm_latency_seconds | 6.0780 | 7.1068 | +1.0288 | [-0.9060, 3.4898] | 6 |
| completion_tokens | 65.6667 | 69.6667 | +4.0000 | [-19.5000, 28.0000] | 6 |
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
| llm_latency_seconds | 2.7550 | 2.7057 | -0.0493 | [-0.8358, 0.8675] | 6 |
| completion_tokens | 34.1667 | 29.0000 | -5.1667 | [-11.0000, 0.0000] | 6 |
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
| llm_latency_seconds | 6.7961 | 8.1892 | +1.3930 | [0.1367, 2.6899] | 20 |
| completion_tokens | 145.3500 | 178.8500 | +33.5000 | [7.8500, 59.7500] | 20 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 19 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |

### descriptive / cold
⚠️ **ORACLE** (constraints from held-out items - upper bound, not real query)

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 0.9259 | 0.8148 | -0.1111 | [-0.2963, 0.0741] | 27 |
| recall@10 | 0.0741 | 0.0741 | +0.0000 | [0.0000, 0.0000] | 27 |
| ndcg@10 | 0.0328 | 0.0328 | +0.0000 | [0.0000, 0.0000] | 27 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 0.6667 | 0.5556 | -0.1111 | [-0.2593, 0.0370] | 27 |
| reflections | 0.2963 | 0.2963 | +0.0000 | [-0.1481, 0.1481] | 27 |
| llm_latency_seconds | 9.8588 | 10.9542 | +1.0954 | [-1.0819, 3.1850] | 27 |
| completion_tokens | 261.0000 | 275.2222 | +14.2222 | [-43.8889, 77.1111] | 27 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 21 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 27 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 27 |

### descriptive / sparse
⚠️ **ORACLE** (constraints from held-out items - upper bound, not real query)

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 0.8209 | 0.7910 | -0.0299 | [-0.1194, 0.0597] | 67 |
|  | McNemar: b=6.0, c=4.0, p=1.000 | | | | |
| recall@10 | 0.1194 | 0.0896 | -0.0299 | [-0.0746, 0.0000] | 67 |
| ndcg@10 | 0.0652 | 0.0545 | -0.0108 | [-0.0353, 0.0059] | 67 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 0.6418 | 0.6418 | +0.0000 | [-0.1343, 0.1343] | 67 |
|  | McNemar: b=10.0, c=10.0, p=1.000 | | | | |
| reflections | 0.2388 | 0.3134 | +0.0746 | [-0.0448, 0.2090] | 67 |
| llm_latency_seconds | 9.2918 | 9.9652 | +0.6734 | [-0.8178, 2.2266] | 67 |
| completion_tokens | 219.0149 | 223.4179 | +4.4030 | [-39.0448, 53.6269] | 67 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 49 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 67 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 67 |

### descriptive / warm
⚠️ **ORACLE** (constraints from held-out items - upper bound, not real query)

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 0.8824 | 0.9118 | +0.0294 | [-0.0490, 0.1176] | 102 |
|  | McNemar: b=8.0, c=11.0, p=1.000 | | | | |
| recall@10 | 0.0784 | 0.0980 | +0.0196 | [-0.0294, 0.0784] | 102 |
| ndcg@10 | 0.0432 | 0.0471 | +0.0039 | [-0.0353, 0.0412] | 102 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 0.5980 | 0.6765 | +0.0784 | [-0.0098, 0.1765] | 102 |
|  | McNemar: b=8.0, c=16.0, p=1.000 | | | | |
| reflections | 0.3725 | 0.3039 | -0.0686 | [-0.1569, 0.0196] | 102 |
| llm_latency_seconds | 10.0569 | 11.5594 | +1.5025 | [0.0956, 3.0840] | 102 |
| completion_tokens | 260.8039 | 232.1863 | -28.6176 | [-58.2255, 2.1176] | 102 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 86 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 102 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 102 |

### exclusion / sparse
⚠️ **ORACLE** (constraints from held-out items - upper bound, not real query)

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 1.0000 | 0.5500 | -0.4500 | [-0.6500, -0.2500] | 20 |
| recall@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 3 |
| ndcg@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 3 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 1.0000 | 0.5000 | -0.5000 | [-0.7000, -0.3000] | 20 |
|  | McNemar: b=10.0, c=0.0, p=0.010 | | | | |
| reflections | 0.0000 | 0.1000 | +0.1000 | [0.0000, 0.2500] | 20 |
| llm_latency_seconds | 6.7812 | 12.8968 | +6.1157 | [4.5853, 7.6252] | 20 |
| completion_tokens | 169.3500 | 366.7500 | +197.4000 | [145.1000, 246.3500] | 20 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 11 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |

### exclusion / warm
⚠️ **ORACLE** (constraints from held-out items - upper bound, not real query)

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 1.0000 | 0.6000 | -0.4000 | [-0.6000, -0.2000] | 20 |
| recall@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 12 |
| ndcg@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 12 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 1.0000 | 0.5500 | -0.4500 | [-0.6500, -0.2500] | 20 |
| reflections | 0.0000 | 0.1500 | +0.1500 | [0.0000, 0.3000] | 20 |
| llm_latency_seconds | 6.8968 | 11.9727 | +5.0758 | [2.7954, 7.5400] | 20 |
| completion_tokens | 168.1000 | 351.3000 | +183.2000 | [110.3000, 258.6500] | 20 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 12 |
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
| reflections | 0.1000 | 0.1000 | +0.0000 | [0.0000, 0.0000] | 20 |
| llm_latency_seconds | 6.8960 | 7.3274 | +0.4314 | [-0.8107, 1.7876] | 20 |
| completion_tokens | 163.4500 | 153.0500 | -10.4000 | [-48.9000, 20.6500] | 20 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 18 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |

### similar / warm

| Metric | Mean A | Mean B | Diff (B-A) | 95% CI | n |
|--------|--------|--------|-----------|--------|---|
| task_success | 1.0000 | 0.8500 | -0.1500 | [-0.3000, 0.0000] | 20 |
| recall@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| ndcg@10 | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 20 |
| constraint_satisfaction | — | — | — | — | 0 |
| first_attempt_ok | 0.8000 | 0.8000 | +0.0000 | [0.0000, 0.0000] | 20 |
| reflections | 0.2000 | 0.2000 | +0.0000 | [0.0000, 0.0000] | 20 |
| llm_latency_seconds | 6.8555 | 7.7492 | +0.8937 | [-0.4032, 2.2084] | 20 |
| completion_tokens | 174.4000 | 165.4000 | -9.0000 | [-33.8000, 16.4000] | 20 |
| answer_fallback | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 17 |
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
| llm_latency_seconds | 6.0780 | 7.1068 | +1.0288 | [-0.9060, 3.4898] | 6 |
| completion_tokens | 65.6667 | 69.6667 | +4.0000 | [-19.5000, 28.0000] | 6 |
| answer_fallback | — | — | — | — | 0 |
| inference_latency_seconds | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 6 |
| inference_completion_tokens | 0.0000 | 0.0000 | +0.0000 | [0.0000, 0.0000] | 6 |
