# Handoff Context — Thesis Update (agentic-rag-for-rcm-sys evaluation chapter)

> **For the thesis-editing agent.** Read this fully before touching the
> document. The user prefers: verified numbers only, appendix-heavy detail,
> nothing invented. When in doubt, put detail in the appendix and cite the
> source doc — do NOT compress it into the main text.

## 1. What this project is (one paragraph for the thesis)

An LLM-agent recommender (Type-2 planner + 7 tools) evaluated on Amazon
Reviews 2023, three merged domains (Video_Games, Toys_and_Games,
Electronics), 2.64M-item catalog, temporal train→val→test split with
causal visibility masking. Research question: *where does an agentic
recommender lose target items — request understanding, retrieval,
catalog eligibility, ranking, or intrinsic difficulty?* Answer: the
bottleneck is **request specification**, not retrieval or ranking.

## 2. Source-of-truth documents — LOCAL COPIES

Everything needed is copied into `thesis_work/thesis_sources/` (this
folder, next to this file). Use these copies — the `src/docs/` originals
are the live versions but you don't need repo access:

| local file | original | use for |
|---|---|---|
| `thesis_sources/EVALUATION_REPORT.md` | `src/docs/investigations/EVALUATION_REPORT.md` | **primary source** — consolidated eval chapter: protocol, metrics, ledger of all 24 experiment arms, literature comparison, threats to validity, bottom line |
| `thesis_sources/EVALUATION_DEEP_DIVES.md` | `src/docs/investigations/EVALUATION_DEEP_DIVES.md` | mechanism-level findings: rerank failure autopsy (4 variants), descriptive-kind failure autopsy, user-history-density vs published benchmarks, data-quality incident |
| `thesis_sources/DOMAIN_SELECTION.md` | `src/docs/investigations/DOMAIN_SELECTION.md` | **appendix material** — why 3 domains, cross-domain user overlap (20.25%), per-paper literature domain matrix |
| `thesis_sources/BOTTLENECK.md` | `src/docs/BOTTLENECK.md` | running ledger — infra caveats (MemoryError, crashes), deferred items, full arm history |
| `thesis_sources/REPO_GUIDE.md` | `src/docs/REPO_GUIDE.md` | system map if architecture chapter needs it |
| `thesis_sources/SURVEY_REPORT.md` | `cloned_repos/investigations/framework_review/REPORT.md` | paper survey (Vietnamese) — per-paper details, dataset/protocol/metric tables; summarize, don't translate wholesale |

Raw metrics artifacts live in the repo at
`src/experiments/agent_eval/<arm>/exp_*/run_1/metrics.json` if a specific
number needs verification (trajectory `.jsonl` files are git-ignored but
exist locally).

## 3. Headline verified numbers (safe to put in main text)

Descriptive-kind task_success progression (corrected queries, n=196,
348 requests/arm, all vs same suite):

| config | task_success |
|---|---:|
| baseline (repair OFF, reflect OFF) | 0.480 |
| + spec_category_repair | 0.587 |
| **+ reflect_rounds (shipped default)** | **0.837** |
| temp 0.7 sensitivity check | 0.806 (within noise) |

Other kinds on shipped stack: ambiguous 1.000, unanswerable 1.000,
exclusion 1.000, cold_text 0.950, similar 0.850–0.950.
Constrained kind (price_visible policy only): n=40, task_success +
constraint_satisfaction 0.925.

Shipped configuration = spec distillation + availability_dates +
exclusion filters + prompt v3 + spec_category_repair + reflect_rounds.
Everything else measured OFF (rerank ×4 variants, soft_filter ×2,
user-history injection, memory/profile methods, enrichment, learned
rankers).

## 4. Placement rules — READ CAREFULLY

**Main text gets:** research question, system overview (one figure/table
max), the bottleneck claim, the headline progression table above, the
shipped-config list, threats to validity (short), and the bottom-line
paragraph (EVALUATION_REPORT §10 is already thesis-ready prose — adapt,
don't invent).

**Appendix gets (do not inline):**
- Full 24-row experiment ledger (EVALUATION_REPORT §5)
- Per-paper literature domain matrix + domain-mismatch caveat
  (DOMAIN_SELECTION.md — the whole doc is appendix-grade)
- Rerank mechanism autopsy details, dense-slice numbers (§6.3)
- History-density stats vs InstructRec/MemRec benchmarks (§6.4)
- Infra caveats: end-of-run MemoryError, 0xC0000005 crashes, exp_4
  silent crash (threats §8 items 7)
- campaign_001 old-stack caveat (threats §8 item 9)
- price_visible non-causal labeling (threats §8 item 8)

**Never:**
- Present pre-correction descriptive numbers (0.407 etc.) as results —
  they were measured on corrupted targets; only the progression above is valid
- Claim comparability with published agent numbers — our protocol is
  stricter (full catalog, temporal, causal); the report says this
  explicitly, keep that framing
- Invent citations/DOIs — the survey is `thesis_sources/SURVEY_REPORT.md`
  (Vietnamese; summarize, don't translate wholesale)
- Mention git commits/hashes in the thesis body — keep them in a
  reproducibility footnote at most

## 5. Open items (mark as such if mentioned)

- `cleanup/unused-agent-arms` branch: undecided
- Final headline campaign on shipped config: optional, not yet run —
  current numbers are per-arm A/B results, which is actually the stronger
  evidence form
- Language: thesis docs appear Vietnamese — match the document's existing
  language; the source docs are English so translate faithfully, don't
  paraphrase numbers

## 6. One-paragraph elevator version (if the thesis needs a summary)

> We built and evaluated an LLM-agent recommender on a causal temporal
> split of Amazon Reviews 2023 (3 merged domains, 2.64M items) — a
> protocol stricter than any published agent eval. The bottleneck proved
> to be request specification, not retrieval or ranking: category-level
> requests can't identify item-level targets. Two mechanism fixes
> (spec-category repair, planner reflection) raised task success on the
> hardest query kind from 0.48 to 0.84; every alternative direction —
> LLM reranking (4 variants), user-memory profiles, soft filtering,
> document enrichment — was implemented, measured, and closed, largely
> because this domain's sparse purchase histories starve the signals
> those methods need.
