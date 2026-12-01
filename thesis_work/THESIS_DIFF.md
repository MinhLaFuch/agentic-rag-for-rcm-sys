# Thesis v4 → current-state diff (for update session)

Source thesis: `thesis_work/52300145_52300150_v4.docx` (dated ~2026-10-20).
Extracted text: `thesis_work/_extracted.txt` (1597 paragraphs, searchable).
Everything below is NEW or CHANGED since v4. Items already covered correctly are NOT listed.

---

## A. New system components (add to Ch3 — architecture/tools/agent layer)

1. **LLM rerank stage** (`package/agents/rerank/`) — the headline addition.
   - After tools produce candidates, an LLM scores each candidate
     `{item_id, score, rationale}` (strict JSON, 0–1 rubric, memrec-style)
     using item text: title + brand + features (≤200ch) + prior_score.
   - Flag-gated: `agent.rerank_stage` (enabled=false, kinds
     [descriptive, personalized, similar], candidate_cap=50).
   - Portability chain: json_schema strict → json_object → prompt-parse;
     failures degrade to tool order, never fabricate scores.
   - This is the **type-2-single** contribution: "LLM performs the final
     recommendation/rerank judgment, single agent" — the gap confirmed by
     the DACNTT survey matching (see D).
   - Files: `llm_reranker.py`, `apply.py`, `_config.py`,
     `scripts/evaluation/rerank_pool_eval.py`.

2. **SoftFilterTool + relax_on_empty** (`package/tools/retrieval/soft_filter_tool.py`)
   - Hard/soft constraint taxonomy (InteRecAgent-inspired): hard =
     domain/categories/exclude/price-rating-as-requirements (SQL facts);
     soft = seed similarity, vibe/occasion words, descriptive attributes
     as preferences → per-candidate scores in [0,1], never returns empty.
   - `FilterTool(relax_on_empty)`: on 0-row result drops lowest-priority
     constraint once and retries — the empty-pool safety net.
   - Motivation: 72.5% of targets die at retrieve stage (thesis already
     reports this funnel — now there's a designed fix to describe).
   - Flag: `agent.soft_filter` (enabled=false, relax_on_empty=false).

3. **user_history_context** (kind-gated purchase-history injection)
   - Injects user's last-N fit-split purchases (`title (category) [item_id]`)
     into planner system prompt — ONLY for personalized/similar kinds
     (`_HISTORY_CONTEXT_KINDS` gate in run_agent_eval.py).
   - Default OFF pending eval verdict (exp_4 run_2 done: descriptive 0.347
     vs ~0.40 baseline — inconclusive, folded into final eval).
   - Experiments exp_1–4 document the failure→fix arc (hallucinated IDs →
     invented-id guard → ungated regression → kind-gated).

4. **Catalog schema v3** (merged `8d6c2dc`, rebuild pending)
   - items + FTS gain `brand`, `release_date`, `features` columns
     (CORPUS_LOGIC_VERSION 3); `only_verified_purchase` cleaning flag.
   - ItemCorpus/§3.2.3 description needs updating when rebuild lands.

5. **Item images in demo** (`item_images.parquet` sidecar, 2.64M URLs,
   99.98% coverage) + `gr.Gallery` in Gradio Response tab — Ch6 demo
   section / §3.6 or demo description.

6. **Request template rephrase** — "Tôi là user {ID}" →
   "Tôi là khách hàng {user_id}" / "I am customer {user_id}" across 12
   templates + demo injection. Appendix A prompts are now stale.

7. **vi_translate_mode=llm** (AdaptiveViTranslator) — implemented, eval'd
   NEUTRAL on fast-tier (descriptive 0.357 vs 0.403 baseline, p≈0.17).
   Thesis currently only describes `vi_bridge_hybrid` dictionary mode.

## B. New evaluation methodology (add to Ch4 — evaluation design)

8. **Protocol evaluation suite** (`package/evaluation/protocols/` +
   `scripts/evaluation/protocol_eval.py`, `pool_ranking_eval.py`):
   - Hard protocol: full-catalog (~2.0M visible items), history excluded.
   - Soft protocols: category_coarse / category_fine_min100 /
     category_history_coarse (deterministic category pools).
   - **Sampled-pool literature protocols**: pool10/20/100 ×
     uniform/popneg/catneg negatives — directly comparable to
     InteRecAgent/memrec-style evals. This is NEW vs thesis's
     candidate-recall/agent-eval framing.
   - Baselines: random / popularity (causal fit-count) / same_category.

9. **exp_004 results** (experiments/protocol_eval/exp_004/, 116 cases /
   196 targets, 5 seeds): our ItemKNN ranker ≈ popularity floor under
   sampled pools (pool20_uniform NDCG@10 0.695 vs popularity 0.685;
   WORSE on popneg); agent_planner = 0 everywhere. Key numbers for a
   "protocol sensitivity" analysis subsection.

10. **Protocol-sensitivity finding** (thesis-worthy contribution):
    popularity baseline HR@1 = 0.685 on pool10_uniform — the papers'
    headline numbers are reachable by a popularity prior; pool protocols
    measure popularity, not recommendation quality. pool100_popneg is
    the discriminating spec (popularity HR@1 = 0.005).

## C. New/updated results (update Ch5 tables)

11. **descriptive kind**: thesis reports 0.388 (exp_2, prompt-fix arc
    F–K). Current best = **prompt v3 exp_5: descriptive task_success
    0.403**, cold_text 1.000, unanswerable 1.000, exclusion 0.975,
    similar 0.950, ambiguous 1.000, sql-budget hits 6. The prompt
    iteration exp_1→exp_5 (0.010→0.403) is a clean narrative arc.

12. **user_history exp_4/run_2**: descriptive 0.347, personalized/
    similar/exclusion behavioral metrics 0.95+, but hit_rate@10 = 0.000
    everywhere — feature proven harmless, value unproven. Include as
    an ablation row once final eval confirms.

13. **Enrichment negative results** (all in docs/BOTTLENECK.md +
    investigations/): description/features→dense (2 probes, negative),
    features→FTS5 (recall@200 .639→.529, negative), review text (junk
    tokens), planner never sees item text (95.8% of missed targets never
    in tool outputs). These are "investigated and rejected" results —
    valuable for the limitations/threats section.

14. **candidate_recall exp_005**: warm union_all recall@200 —
    hard 0.042 → category_coarse 0.058 / fine_min100 0.059 /
    history_coarse 0.046; oracle pools targets_in_pool 0.59–0.79 but
    category_history_coarse only 0.17–0.22.

15. **F10 intrinsic unpredictability** — ALREADY in thesis (Bảng 5.2,
    popularity r@10=0.0077). Keep; it now also motivates why
    sampled-pool protocols flatter systems.

## D. Related work / literature (update Ch2 + TÀI LIỆU THAM KHẢO)

16. **DACNTT taxonomy + matching** (`cloned_repos/DACNTT_2627.xlsx` +
    `xlsx_match.json`): survey classifies agentic RS into Type 1
    (traditional ranker), Type 2 single (LLM does recommendation, one
    agent), Type 2 multi, Type 3. Our system = Type 2 single candidate
    (once rerank lands). 23 papers match (Amazon Review'23 + type1/2-
    single); ~11 are type-2-single with PDFs in cloned_repos/papers/.

17. **Deep-dived systems** (analysis artifacts exist; add citations):
    - **memrec** (ACL'26): closest LLM-rerank design — strict JSON
      {item_id,score,rationale}, 3-stage memory; BUT eval = target+9
      random negatives, no real retriever.
    - **ToolRec** (SIGIR'24): LLM rerank action over RecBole top-K,
      shows retriever scores to LLM; free-text parsing bugs.
    - **InteRecAgent** (TOIS'25, microsoft/RecAI): plan-first agent,
      CandidateBuffer of IDs, UniRec ranking — NO LLM rerank; our
      architecture is structurally similar (independent convergence).
    - **BiLLP/T-PRA**: generate-then-ground paradigm (LLM names items,
      embedding grounds to IDs) — contrasting approach, no candidate pool.
    - **RecLM-gen** (ACL'24): fine-tuned LLM-as-ranker, fuzzy title
      matching fragile, catalog-memorization bound.
    - ** positioning sentence**: nobody combines real large-catalog
      retrieval + LLM rerank on Amazon Review'23 — that is the gap.

18. **New references to add** (papers now in cloned_repos/papers/):
    memrec, ToolRec/Let-Me-Do-It-For-You, InteRecAgent (Huang et al.
    2024), BiLLP, T-PRA, RecLM-gen (Lu et al. 2024), DRDT, RecMind,
    BiLLP, RAH, CoRAL, AgentCF++, ItemRAG, iAgent, AgenticRAG, ECPO,
    MoRE, Re2LLM, SRLF, T-PRA, R4EC, RuleAgent, PUMA, AgentDR —
    pick the ones actually cited in new related-work text.

## E. Stale bits to fix

19. **TOC tool names** (lines ~116-121): SemanticSearchTool/ItemCFTool/
    SQLTool/RecoModelTool/QueryTool — body already uses
    SearchTool/SimilarTool/FilterTool/RankTool/LookupTool/MemoryTool;
    TOC field codes need refresh. ADD SoftFilterTool if enabled in final
    config.

20. **Appendix A prompts**: all request templates changed
    ("khách hàng" rephrase); spec_block/soft_filter_block/memory_guidance
    blocks may need adding if those flags ship enabled.

21. **§3.5.6 "multi-turn incomplete" note** — Session eval (Thí nghiệm L)
    exists; check if note still accurate.

22. **Ch6 improvement plans** (6.1.x): several items now DONE —
    candidate-set quality (rerank stage), tool reliability (soft filter),
    demo images, cost measurement (rerank token accounting). Update
    status markers.

## F. Already covered — do NOT re-add

- Five-layer eval architecture, ORACLE kinds, trajectory diagnostics ✓
- Funnel 72.5% retrieve / 17% pool / 0% rank_input ✓
- F10 baselines, popularity r@10=0.0077, CF-closed finding ✓
- distill_spec arc, availability_dates, combined config, exclusion fix ✓
- Session/multi-turn eval, Jev judge, component benchmarks ✓
- vi_bridge_hybrid results (NDCG 0.08→0.80) ✓
- Learned scorers negative results (G ablation) ✓
