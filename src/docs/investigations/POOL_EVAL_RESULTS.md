# Pool-Eval Results — campaign_009 / exp_111 (shipped config)

Date: 2026-11-30. Run: `experiments/agent_eval/campaigns/campaign_009/exp_111/run_1/`
Artifacts: `pool_eval.jsonl` (3,724 rows), `metrics.json["pool_eval"]`.

Protocol recap: see `POOL_PROTOCOL_LITERATURE.md`. Pool = 1 target + N−1
negatives, position-shuffled; negatives exclude the user's causal history.
`domain_matched` samples negatives within the target's domain (≈ the effective
setup of single-domain papers like MemRec/ItemRAG); `global_random` samples
from the full 3-domain catalog. `scorer` = the run's CF/ItemKNN scorer;
`agent` = LLM ranks pool item titles given request + history titles.

Scale: 311 target-bearing requests, 1,862 agent-ranker LLM calls,
`agent_ok`/`agent_parse_ok` = 100%, 0 provider errors.

## Overall metrics (all kinds)

| negatives | pool | ranker | HR@1 | HR@3 | HR@5 | NDCG@5 | MRR |
|---|---|---|---|---|---|---|---|
| domain_matched | 10 | scorer | 0.489 | 0.728 | **0.799** | 0.647 | **0.639** |
| domain_matched | 10 | agent  | 0.362 | 0.628 | 0.767 | 0.561 | 0.538 |
| domain_matched | 20 | scorer | 0.428 | 0.640 | 0.698 | 0.555 | 0.564 |
| domain_matched | 20 | agent  | 0.260 | 0.476 | 0.595 | 0.413 | 0.414 |
| domain_matched | 50 | scorer | 0.286 | 0.508 | 0.572 | 0.424 | 0.427 |
| domain_matched | 50 | agent  | 0.206 | 0.305 | 0.373 | 0.274 | 0.303 |
| global_random | 10 | scorer | 0.528 | 0.718 | 0.812 | 0.664 | 0.658 |
| global_random | 10 | agent  | 0.495 | 0.754 | **0.864** | 0.681 | 0.654 |
| global_random | 20 | scorer | 0.412 | 0.627 | 0.698 | 0.552 | 0.552 |
| global_random | 20 | agent  | 0.367 | 0.605 | 0.714 | 0.530 | 0.520 |
| global_random | 50 | scorer | 0.286 | 0.505 | 0.598 | 0.433 | 0.429 |
| global_random | 50 | agent  | 0.238 | 0.402 | 0.527 | 0.369 | 0.369 |

Pool-10 numbers sit in the range reported by MemRec/ItemRAG-style pool
evaluations — the literature-comparable row is
`domain_matched | pool10 | scorer` (HR@5 = 0.799, MRR = 0.639).

## Published pool-protocol numbers (extracted from paper texts)

Source texts: `docs/literature/framework_review/texts/`. Both papers use
pool-10-style candidate sets (1 target + 9 negatives); ItemRAG negatives are
random, MemRec/AgentCF++ negatives are same-domain — closest analogues to our
`global_random` and `domain_matched` policies respectively.

**ItemRAG** (SIGIR'26; leave-one-out next-item, LLM ranks 10 candidates,
GPT-4.1-mini; metrics ×100):

| domain | H@1 | H@3 | H@5 | N@5 |
|---|---|---|---|---|
| Toys & Games | 0.481 | 0.731 | 0.835 | 0.670 |
| Beauty & Personal Care | 0.477 | 0.701 | 0.839 | 0.666 |
| Sports & Outdoors | 0.507 | 0.741 | 0.879 | 0.698 |
| Arts, Crafts & Sewing | 0.562 | 0.822 | 0.910 | 0.750 |

ItemRAG's own non-LLM baselines on Toys: SASRec H@5=0.751, LightGCN=0.815.
Our `domain_matched|pool10|scorer` row (HR@1=0.489, HR@3=0.728, HR@5=0.799,
NDCG@5=0.647) sits between those baselines and ItemRAG itself — HR@3 matches
ItemRAG-Toys almost exactly (0.728 vs 0.731).

**MemRec** (ACL'26; InstructRec splits, candidate list N=10, gpt-4o-mini):

| model (Books) | H@1 | H@3 | H@5 | N@5 |
|---|---|---|---|---|
| SASRec | 0.091 | 0.283 | 0.485 | 0.282 |
| i2Agent (best baseline) | 0.346 | 0.606 | 0.771 | 0.614 |
| **MemRec** | **0.512** | **0.692** | **0.801** | **0.660** |

MemRec's headline Books row is nearly identical to ours (H@1 0.512 vs 0.489,
H@5 0.801 vs 0.799, N@5 0.660 vs 0.647) — expected, since both are
"agentic pipeline + collaborative ranking over pool-10".

**AgentCF++** (SIGIR'25; pool-10 same-domain negatives, reports MRR only):
AgentCF++ MRR ≈ 0.32–0.40 across five cross-domain splits (SASRec ≈ 0.30–0.38).
Not directly comparable to our MRR=0.639 — their task is user-agent
interaction simulation on cross-domain catalogs, a harder/different setting;
cite protocol only, not numbers.

**Comparability caveat (required in report):** these papers evaluate
history→next-item single-target prediction; we evaluate request-conditioned
multi-target recommendation under a causal temporal protocol. Our task is a
superset in conditioning but different in target structure — present numbers
as "same ballpark, different task", never as direct SOTA comparison.

## Per-kind breakdown, pool10

| kind | policy | ranker | HR@1 | HR@3 | HR@5 | NDCG@5 | MRR |
|---|---|---|---|---|---|---|---|
| descriptive  | domain_matched | scorer | 0.459 | 0.719 | 0.786 | 0.642 | 0.620 |
| descriptive  | domain_matched | agent  | 0.429 | 0.724 | **0.832** | 0.644 | 0.604 |
| descriptive  | global_random  | scorer | 0.520 | 0.704 | 0.816 | 0.673 | 0.651 |
| descriptive  | global_random  | agent  | **0.628** | **0.857** | **0.929** | **0.793** | **0.757** |
| cold_text    | domain_matched | scorer | 0.500 | 0.750 | 0.850 | 0.686 | 0.653 |
| cold_text    | domain_matched | agent  | 0.300 | 0.550 | 0.800 | 0.546 | 0.492 |
| cold_text    | global_random  | scorer | 0.450 | 0.700 | 0.750 | 0.623 | 0.616 |
| cold_text    | global_random  | agent  | 0.350 | 0.650 | 0.750 | 0.576 | 0.550 |
| personalized | domain_matched | scorer | 0.525 | 0.725 | 0.800 | 0.617 | 0.661 |
| personalized | domain_matched | agent  | 0.250 | 0.425 | 0.575 | 0.353 | 0.408 |
| personalized | global_random  | scorer | 0.525 | 0.775 | 0.850 | 0.641 | 0.677 |
| personalized | global_random  | agent  | 0.325 | 0.675 | 0.875 | 0.553 | 0.537 |
| similar      | domain_matched | scorer | 0.553 | 0.763 | 0.868 | 0.676 | 0.687 |
| similar      | domain_matched | agent  | 0.263 | 0.526 | 0.789 | 0.488 | 0.458 |
| similar      | global_random  | scorer | 0.605 | 0.789 | 0.816 | 0.679 | 0.704 |
| similar      | global_random  | agent  | 0.237 | 0.500 | 0.737 | 0.455 | 0.449 |
| exclusion    | domain_matched | scorer | 0.600 | 0.733 | 0.733 | 0.673 | 0.692 |
| exclusion    | domain_matched | agent  | 0.133 | 0.267 | 0.333 | 0.229 | 0.279 |
| exclusion    | global_random  | scorer | 0.533 | 0.600 | 0.733 | 0.624 | 0.641 |
| exclusion    | global_random  | agent  | 0.067 | 0.400 | 0.467 | 0.271 | 0.286 |

## Agent vs scorer — why the LLM ranker loses on domain-matched pools

Paired per-request comparison, `domain_matched | pool10` (agent wins / scorer
wins / tie on HR@5; mean per-request MRR diff):

| kind | W | L | T | mean ΔMRR |
|---|---|---|---|---|
| descriptive  | 26 | 17 | 153 | −0.016 |
| personalized | 1  | 10 | 29  | −0.253 |
| exclusion    | 0  | 6  | 9   | −0.413 |
| similar      | 2  | 5  | 31  | −0.229 |
| cold_text    | 2  | 3  | 15  | −0.161 |

(`global_random | pool10` flips descriptive to 32W/10L, ΔMRR = **+0.106**.)

Structural explanation (`package/evaluation/pool_eval.py:200-238`):

- **agent ranker** sees item *titles only* + request text + history titles —
  a cold LLM with no interaction data.
- **scorer** ranks by CF/ItemKNN over the user-item interaction matrix —
  real collaborative signal.

On domain-matched pools the negatives are same-domain items with similar
titles; discriminating them requires user-specific taste that exists only in
the interaction matrix. The per-kind pattern confirms it:

- `descriptive`: the request text carries the discriminative signal
  ("cozy game for rainy weekends") → LLM title-matching is competitive, and
  dominant on global_random pools (semantic domain filtering).
- `personalized` / `similar` / `exclusion`: the signal lives in history and
  constraints, reaching the agent only as flat title lists → scorer wins,
  worst on exclusion (ΔMRR −0.41; the LLM applies negation poorly over
  title lists).
- Pool-50/domain_matched flips even descriptive (35W/47L): more same-domain
  distractors overwhelm title-level semantics.

## Ablation context (campaign_009, 8-cell factorial, validation split)

`task_success` diffs, B−A, 348 paired requests, 10k bootstrap, 95% CI:

- **distill_spec**: +0.56 to +0.87 on descriptive across all four
  reflect×memory cells (p<0.001, McNemar c≈0); without it descriptive
  task_success = 0.000 everywhere (tool_error floor). Also rescues
  unanswerable in 3/4 cells.
- **reflect**: +0.24 to +0.31 on descriptive **only when distill is on**
  (p<0.001); zero effect at the distill-off floor — a real interaction.
- **planner_memory**: no gain anywhere; **−0.43 to −0.78 on exclusion**
  (p<0.001 in all four cells) — memory biases toward history-consistent
  items, colliding with exclusion constraints.

Artifacts: `campaign_009/ablation/<contrast>/{report.md,comparison.json,
comparison.csv,disagreements.jsonl}`; `campaign_result.json` patched.

## Thesis framing

- Literature table: `domain_matched | pool10 | scorer` row vs published
  numbers in "Published pool-protocol numbers" above, with disclosed
  conditioning difference
  (request+history vs history-only; ours is a superset).
- Ranker result: *"the LLM ranker is competitive only when request text
  carries the discriminative signal; when preference signal resides in user
  history the CF scorer dominates — the two rankers are complementary."*
- Ablation: distill is necessary for descriptive; reflect compounds it;
  memory hurts exclusion — an interaction only visible in the full
  factorial.
