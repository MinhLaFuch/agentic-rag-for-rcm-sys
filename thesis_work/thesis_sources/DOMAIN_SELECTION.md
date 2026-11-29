# Appendix — Domain Selection and Literature Domain Comparison

> **Purpose:** thesis appendix justifying (a) why the corpus merges exactly
> Video_Games + Toys_and_Games + Electronics, and (b) how our domain choice
> positions the evaluation relative to published agentic recommenders, which
> almost all use different (review-heavy, single-domain) benchmarks.
> Evidence: `corpus_multi_domain.meta.json`, `BOTTLENECK_OPEN_QUESTIONS.md`
> Q11, `user_history_density` investigation, `framework_review/REPORT.md` §4–5.

---

## A.1 Why merge domains at all

The design goal is to mimic a **real e-commerce experience**: a shopper does
not browse one Amazon category — they move across electronics, toys, and
games in the same session, with the same account. A single-domain catalog
cannot express this: category-level requests ("find me a gift under $30")
are only meaningful when domains *collide* in one catalog, and cross-domain
user history is the norm, not the exception.

This immediately raises the sharper question: **why these 3 domains and not
all ~30 in Amazon Reviews 2023?** The answer is **user overlap** — a merge
is only a real multi-domain catalog if the same users appear in multiple
domains. Domains with disjoint user populations would just be unrelated
catalogs stapled together.

## A.2 The overlap is real and quantified

From the cleaned interaction data (`BOTTLENECK_OPEN_QUESTIONS.md` Q11,
`investigations/q11_collision_proxy.json`):

| statistic | value |
|---|---|
| train users total | 18,743,004 |
| users active in **>1 domain** | **3,794,676 (20.25%)** |
| identity basis | raw Amazon reviewer IDs are **account-level** → same ID = same person (no collision evidence; per-domain rating means consistent 4.21/4.20/4.40) |

So ~1 in 5 users genuinely shops across our chosen domains — the merge
reflects real cross-domain behavior, not an artifact.

The merge also creates a measurable phenomenon worth reporting: among eval
users, **38.6% have multi-domain history**, mean **26.9%** of a user's
train history sits *outside* the request's domain, and 28 requests have the
target domain as the *minority* history domain (Q11). Cross-domain history
pollution is a real confound we document rather than hide — and single-domain
papers never face it.

## A.3 Why these 3 specifically

| domain | catalog items | role in the design |
|---|---:|---|
| Electronics | 1,535,611 | **high-ticket, long consideration cycle** — sparse reviews per item, high price variance; stresses price/constraint handling |
| Toys_and_Games | 855,903 | **gift/occasional purchase** — the median-1-history regime; generates the user-sparsity finding rather than assuming it |
| Video_Games | 129,039 | **densest review volume** — the "easy" end of the spectrum; gives the catalog a high-signal anchor domain |

Together they span the **purchase-cycle spectrum**: frequent-review digital
goods → occasional gift purchases → considered high-ticket buys. This
heterogeneity is what makes the history-density measurement
(`user_history_density`: median causal history = 1) a property of the
*domain mix*, not an accident of one benchmark's filtering.

Catalog scale after merge: **2,637,776 items** (2,520,553 with
`first_seen_ts`) — one to two orders of magnitude larger than any published
agent eval catalog (RecMind Beauty ≈ 22k; ItemRAG/InteRecAgent use small
single-domain slices).

**Honest bound:** 3 of ~30 domains is a compute/storage practicality bound,
not a claim of optimality. The corpus SQLite is already 4.5 GB; each added
domain multiplies pipeline time, ItemKNN build, and eval cost.

## A.4 Literature domain comparison

Survey source: `cloned_repos/investigations/framework_review/REPORT.md`
(§4 category×paper matrix, §5 protocol groups). Only papers with readable
full texts were included.

| system | dataset / domains | Amazon version | catalog | user-history density | protocol |
|---|---|---|---|---|---|
| RecMind | Amazon Beauty (+Sports, Toys for some tasks), Yelp | 2018 | ~22k | filtered ≥5 interactions | pool 100 |
| ItemRAG | Amazon Beauty, Toys&Games, Sports, Arts&Crafts | "latest" (likely 2023, unverified) | small slices | dense | pool 10 |
| MemRec / InstructRec family | Amazon Books, Movietv, Goodreads, Yelp | unverified (pre-2023) | small | **avg ~28 hist items** | pool 10 / provided lists |
| AgentCF++ | Amazon Books, CDs&Vinyl, Movies, Video Games | 2014 | small | ≥10 interactions filter | pool 10 |
| InteRecAgent | Amazon Beauty/Games, Steam, MovieLens-10M, Reddit | unverified | small | session-based | retrieval R@5 **full catalog** + pool-20 rank |
| ECPO | Amazon Game, Book | **2023 (only confirmed)** | small | multi-turn sim | simulator |
| RAH / BiLLP / T-PRA | Amazon Books/Movies/Games + others | 2018 | small | sequential env | environment return, not top-k |
| **ours** | **Video_Games + Toys_and_Games + Electronics, merged** | **2023** | **2.64M** | **median 1 (mean 2.5)** | **full catalog + temporal causal split** |

### What the comparison shows

1. **Domain coverage is ours alone.** Electronics — our largest domain —
   appears in no published agent eval on a verifiable corpus version.
   Multi-domain *merged* evaluation is absent from the literature entirely;
   papers that use multiple domains (ItemRAG, AgentCF++) keep them as
   separate benchmarks, never one catalog.
2. **Data vintage.** Only ECPO confirms Amazon Reviews 2023; most papers
   are on 2014/2018 snapshots. Ours is the newest and the only one with a
   timestamp-clean temporal protocol.
3. **History density is the hidden axis.** Every published memory/profile
   method is evaluated where users have ~10–28 interactions. Our median is
   1 — the precondition those methods need does not exist in an
   occasional-purchase catalog (§A.3). Their positive results are not
   reproducible here *by construction*.
4. **Protocol strictness runs against us.** No paper uses a temporal
   train→val→test split with causal visibility masking; InteRecAgent's
   "full catalog" retrieval is a static snapshot where price/popularity
   columns leak freely. Our numbers are therefore not directly comparable
   — we report pool-restricted metrics alongside full-catalog precisely
   because of this asymmetry.

### Caveat

Comparability cuts both ways: our stricter protocol and harder domain mix
mean our absolute numbers will look worse than published ones, and that is
a feature of the evaluation, not a defect of the system. The fair claim is
*relative*: within our protocol, the measured fixes (spec repair,
reflection) and the measured closures (rerank, memory) are internally
consistent A/B results.
