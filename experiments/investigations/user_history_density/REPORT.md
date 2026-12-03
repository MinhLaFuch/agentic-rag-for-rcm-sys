# User-History Density: Our Corpus vs InstructRec/MemRec

**Date:** 2026-02 (post-v3 corpus) · **Status:** complete · **Artifacts:** `stats.json`

## Question

MemRec-style memory-augmented reranking assumes users have *rich interaction
histories* to summarize into preference facets. Does that precondition hold in
our multi-domain Amazon corpus — or do the published LLM-rerank results rest on
a user population our domain doesn't have?

## Method

1. **Our side:** for every user in the v3 corpus, counted causal fit-split
   interactions strictly before `as_of` (the validation timestamp) — i.e., the
   history a recommender could legitimately see at prediction time. Verified
   purchases only (v3 stage-1 filter). Full population: 17,758,454 users,
   44,766,139 fit interactions.
2. **MemRec side:** published InstructRec statistics (iAgent, ACL 2025 Findings,
   Table 1; MemRec, ACL 2026 uses the same benchmark unchanged).
3. **Eval-case slice:** history lengths for the 116 users in our rerank
   pool-eval case suite (`_load_rerank_cases`, campaign_005 exp_5 requests).

## Results

### Headline comparison

| | Our corpus (all users) | InstructRec-Books (MemRec) |
|---|---|---|
| users | 17.76M (unfiltered) | 7,377 (**filtered ≥5 actions**) |
| median history | **1** | ~27 at prediction time |
| mean | **2.5** | **28.2** |
| p90 | 5 | — |
| p99 | 18 | — |
| ≥10 interactions | 3.4% | most users |
| ≥28 interactions | ~1% | *average* |

### Even under InstructRec's own ≥5-action filter

| our ≥5-action subset | value |
|---|---|
| share of all users | 11.6% (2,068,704 users) |
| median / mean | 7 / 9.5 |
| p90 | 16 |
| ≥28 interactions | 3.0% |

The filtered dense tail of our corpus is still ~3× thinner than InstructRec
Books' *average* user.

### Full InstructRec domain table (published)

| dataset | users | items | interactions | density | avg/user |
|---|---|---|---|---|---|
| Books | 7,377 | 120,925 | 207,759 | 0.023% | 28.2 |
| Goodreads | 11,734 | 57,364 | 618,330 | 0.092% | 52.7 |
| MovieTV | 5,649 | 28,987 | 79,737 | 0.049% | 14.1 |
| Yelp | 2,950 | 31,636 | 63,142 | 0.068% | 21.4 |

### Our eval-case slice (the users rerank actually sees)

- 116 cases (`similar-sparse`, `similar-warm`, `personalized-sparse`,
  `personalized-warm`, `cold_text-cold`, `exclusion-*`): median history = **1**,
  only 3 users ≥10, max 92.
- First 48 cases (the diagnose/pool sample): 4 users ≥5 — which is why
  `listwise_profile` generated preference profiles for only 4/48 pools.

## Structural differences (why the numbers aren't comparable)

1. **Population filtering.** iAgent/MemRec construction *removes users and items
   with <5 actions* — survivorship toward dense users. We evaluate the full
   user distribution, including the cold-start mass papers never measure.
2. **Interaction definition.** We count verified purchases only; InstructRec
   counts all reviews. Ours is stricter → sparser.
3. **Domain repeat structure.** Books/G~oodreads/MovieTV/Yelp are
   high-repeat opinion domains; our multi-domain catalog (toys, games,
   electronics, home) is occasional-purchase — users buy a TV *once*.
4. **Candidate protocol.** MemRec ranks N=10 (1 target + 9 random negatives);
   our pool protocol uses 100. Different task difficulty.
5. **Eval protocol.** Leave-one-out next-item vs our temporal split with
   request kinds (exclusion/ambiguous/cold_text/descriptive/similar/
   personalized).

## Implications

- **MemRec's memory machinery isn't "better" — it's evaluated where its
  precondition holds.** Their average user has ~27 history items; ours has 1.
- Our negative results on `user_history_context`, the preference-profile
  variant, and memrec-style facet injection are not "the method failed" —
  they are "**the method's precondition is absent**." A taste profile cannot
  be summarized from one purchase.
- This *predicted* the experiment ledger before it ran: every
  memory/profile-based arm lost; every request-specification arm won.
- The viable signals in this regime need no user volume: request text/spec,
  item-item transitions (itemknn works with a single anchor item), and
  aggregate popularity.

## Proposed follow-up (not yet run)

**Dense-user slice eval:** restrict pool-eval cases to users with ≥5 (or ≥10)
pre-as_of interactions — 2.07M such users exist, so sampling is trivial. This
isolates *domain sparsity* from *method quality*: if LLM rerank / profile
methods work on the dense slice, the negative result is cleanly attributable
to cold-start prevalence rather than method inferiority.

## Caveats

- Our number is the *causal* history at validation `as_of`; theirs is
  leave-one-out full sequence minus 2. Both are "history available at
  prediction" but windows differ.
- Verified-purchase-only makes our count conservative; including unverified
  reviews would raise it somewhat (v2 corpus had ~640k more Video_Games
  interactions alone) but not by an order of magnitude.
- InstructRec numbers are as published; we did not re-derive them from the
  (undownloaded) pkl files.
