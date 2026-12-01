# Repository Guide — agentic-rag-for-rcm-sys

> **Purpose:** complete module → function map for thesis writing and code
> navigation. Every claim cites `file path`; function names are the public
> surface (leading-underscore helpers omitted unless load-bearing).
> Generated 2026-11-28 on `tools-building` @ `ea259aa`+.
>
> **Supersedes** `docs/repo_reading.md` (dated 2026-11-14 snapshot; kept for
> history). Canonical investigation results live in `docs/BOTTLENECK.md`.

---

## 0. What this system is

An **LLM-agent product recommender** over Amazon Reviews 2023 (3 domains:
Video_Games, Toys_and_Games, Electronics; merged catalog ≈ **2.64M items**,
≈64M interactions). The LLM planner decides *what to do*; deterministic
tools execute controlled operations; `ItemCorpus` (SQLite) is the item
knowledge base; recommenders supply CF signals; the inference layer writes
the final user-facing answer **using only items the agent selected**.

**Architectural principle** (from repo docs): the LLM never touches the
catalog directly — it emits structured plans (`PlanExecutor`), tools return
bounded candidate sets, and the answer composer is grounded to selected
item IDs only.

```
user request (VI or EN)
  → Session / PlanExecutor  (planner LLM: gpt-5.5 via api.xah.io)
  → tools: LookupTool · FilterTool · SoftFilterTool · SearchTool
           · SimilarTool · RankTool · MemoryTool
  → candidate pools → scorers (popularity / ItemKNN / learned) → rerank (optional, OFF)
  → inference: outcome classify → compose answer (template|LLM) → grounding check
  → AgentOutcome(answer, items, trace)
```

Two agent types exist: **Type-2 planner agent** (the evaluated system,
`package/agents/planner/`) and a simpler **Type-1 agent**
(`package/agents/type1/`, single-shot intent→recommend, used by demo/tests).

---

## 1. Repository layout

```
agentic-rag-for-rcm-sys/
├── src/                        # ALL code lives here
│   ├── package/                # the library (412 .py files)
│   │   ├── agents/             # planner, session, distill, rerank, type1, toolkit
│   │   ├── api/                # LLM provider abstraction (OpenAI-compatible, Jev judge)
│   │   ├── config/             # YAML config loader + overlay system + schemas
│   │   ├── corpus/             # ItemCorpus: SQLite catalog, FTS5, metadata policy
│   │   ├── data/               # data pipeline: clean→merge→split→artifacts, manifests
│   │   ├── demo/               # demo backend/view/samples (Streamlit-ish adapter)
│   │   ├── embeddings/         # dense encoder, vector store, BM25, ANN benchmarks
│   │   ├── evaluation/         # the entire eval harness (see §8)
│   │   ├── inference/          # answer composition, grounding, outcome
│   │   ├── memory/             # MemoryTool (user history, causal)
│   │   ├── recommenders/       # CF models: ItemKNN, popularity, BPR-MF
│   │   ├── tools/              # the 7 agent tools (see §6)
│   │   └── utils/              # misc (UTF-8 stdout)
│   ├── scripts/                # entry points (see §10)
│   ├── configs/                # ALL YAML configuration (see §9)
│   ├── resource/               # built data artifacts (corpus sqlite, splits, item_knn)
│   ├── experiments/            # eval run outputs + overlay YAMLs
│   ├── investigations/         # raw probe JSONs/scripts (evidence)
│   ├── docs/                   # BOTTLENECK.md, this guide, investigation reports
│   └── tests/                  # pytest suite (~1700 tests)
├── cloned_repos/               # comparison papers (RecAI, ToolRec, BiLLP, ...)
└── thesis_work/                # thesis docx diff artifacts
```

Runtime env: `.venv` (eval; torch+sentence-transformers for dense),
`.venv-semantic` (embedding builds). Secrets in `src/.env` (gitignored):
`LLM_BASE_URL`, `LLM_API_KEY` (api.xah.io → gpt-5.5), `JEV_BASE_URL`,
`JEV_API_KEY` (OpenRouter → judge).

---

## 2. Data pipeline (`package/data/` + `scripts/data_pipeline/run_pipeline.py`)

Four sequential stages, each writing a **manifest** with config+code
hashes; `verify_tag_manifest` re-checks the whole chain before evals.

| stage | module | what it does |
|---|---|---|
| 1 clean | `data/clean/` | raw Amazon review JSONL.gz → cleaned interactions parquet per domain. `clean_interactions` drops unverified purchases when `only_verified_purchase: true` (current: ON — dropped 641k VG reviews). `iter_reviews_dataframes`/`load_reviews_dataframe` stream the gz. |
| 2 merge_filter | `data/domain/`, `data/pipeline/merge_filter_domains.py` | `merge_domains` unions domains with namespaced item IDs (`namespaced_item_id`, `tag_domain`); k-core filter (`data/filter/k_core_filter.py`). Output: merged interactions + item metadata. |
| 3 map_split | `data/mapping/`, `data/split/`, `data/pipeline/map_split.py` | `build_id_mappings`/`apply_id_mapping`/`load_mappings`/`save_mappings` (user/item id ↔ index); `temporal_split` + `compute_temporal_cutoffs` produce train/validation/test by timestamp (`temporal_train_core` protocol); streaming variant `_streaming_temporal_stage3.py` handles 64M rows; `prepare_train_core.py` builds the train_core subset used by ItemKNN/scorers. |
| 4 artifacts | `data/pipeline/build_artifacts.py`, `build_evaluation_cohort.py`, `build_meta_files.py` | builds corpus SQLite + FTS5, `item_availability.parquet`, ItemKNN model, eval cohort/requests inputs. |

Supporting modules:
- `data/leakage/` — causal guards: `check_split_temporal_order`,
  `check_no_duplicate_across_splits`, `check_fit_core_subset`,
  `check_profile_snapshot`. Every eval path runs these.
- `data/manifest/` — provenance: `write_manifest`, `verify_manifest`,
  `verify_tag_manifest`, `check_upstream_manifests`, `load_audit_profile`
  (frozen historical config snapshot under `configs/historical/<tag>/`;
  auto-derives `configs/profiles/<tag>.profile.yaml` + `.overlay.yaml`).
- `data/eda/` — stats: `compute_interaction_stats(_streaming)`,
  `compute_metadata_stats`, `diagnose_splits`, `segment_users`.
- `data/loader/` — `iter_jsonl_gz`, `load_item_metadata`,
  `optimize_interaction_dtypes`, `estimate_memory_usage_mb`.
- `data/pipeline/` also has `clean_domain.py`, `build_first_seen_timestamps.py`
  (`first_seen_ts` = causal visibility proxy per item).

**Re-run:** `python scripts/data_pipeline/run_pipeline.py --stages all`
(add `--force` to overwrite; `--skip-item-knn` for partial). Stage 4 alone:
`--stages 4`.

---

## 3. Configuration system (`package/config/`)

- `load_config(name)` → merged dict for `configs/<name>.yaml`;
  signature-cached (`_overlay_signature`, `_overlay_doc`).
- **Overlay chain**: env `CONFIG_OVERLAY_PATH` = `os.pathsep`-separated
  absolute paths, **profile overlay FIRST, experiment overlay LAST**
  (later wins). Relative paths are resolved against `src_root` — but a
  *relative* overlay path recurses infinitely through `get_data_paths`
  (known footgun: always pass absolute paths).
- `configs/profiles/multi_domain.profile.yaml` + `.overlay.yaml` = bundle
  contract (auto-applied for tag `multi_domain`; required by
  `load_audit_profile` during manifest verification).
- `_schemas.py` — every config section is a validated dataclass
  (`AgentConfig`, `AgentEvalConfig`, `SplitConfig`, `DenseRetrievalConfig`,
  `RerankStageConfig`, `SoftFilterConfig`, `LLMConfig`+`LLMPricing`, …).
- `get_data_paths()` → `DataPaths` (all `resource/` locations);
  `resolve_bundle_paths`, `resolve_dataset_tag`, `get_domains`.
- `python -m package.config <name>` inspects effective config.

Key configs: `configs/agent/{agent,llm,inference,prompts,scoring,reply_texts,reference_plans,demo}.yaml`,
`configs/eval/{baselines,campaign,candidate_recall,judge,...}.yaml`,
`configs/data/{split,cleaning,...}.yaml`, `configs/historical/multi_domain/`
(frozen snapshot the manifests verify against).

---

## 4. Corpus (`package/corpus/`)

`ItemCorpus` = the catalog: SQLite `items` table + FTS5 `items_fts` +
`item_categories` + availability overlay.

- `item_corpus.py` — `ItemCorpus`: `from_dataframe/from_parquet`,
  `select`, `count`, `domains`, `categories`, `category_exists`, SQL
  helpers with read-only authorizer (`_helper.read_only_authorizer`).
- `build_corpus.py` — parquet → sqlite builder (`build_corpus`,
  `_Coverage`).
- `_sql.py` — schema DDL + populate SQL. **FTS5 columns =
  `title, store, brand, main_category, categories`** — `features`
  deliberately EXCLUDED (probe: bm25 recall@200 .639→.529 with it);
  `items` table keeps `brand`/`release_date`/`features` for the reranker
  and SoftFilterTool.
- `_fingerprint.py` `compute_corpus_fingerprint` — schema version tag
  (currently v3) recorded in manifests.
- `apply_metadata_policy.py` — causal visibility: item visible at `as_of`
  iff `first_seen_ts <= as_of` **or** parsed `Date First Available`
  (`item_availability.parquet`, built by `build_item_availability.py`)
  predates it. Materialized-items implementation (fast).
- `load_corpus.py` / `save_corpus.py` — 4.5GB sqlite load/save.
- `_helper.py` — `normalize_categories`, `extract_details_field`,
  `normalize_features`, `prepare_item_columns`, `numeric_column`.

---

## 5. Agent layer (`package/agents/`)

### 5.1 Session & execution
- `session.py` — `Session`: per-conversation state — `add_turn`,
  `set_candidates`, `update_constraints`, `add_exclusions`,
  `add_feedback`, `get_valid_ids` (invented-ID guard), `reset`.
- `planner/plan_executor.py` — `PlanExecutor.plan()` (LLM → structured
  plan JSON) and `.run()` (execute steps via tools, reflect loop,
  time-budget guard). `reflect_rounds` config controls retries.
- `planner/_helper.py` — plan parsing/validation: `_extract_plan`,
  `_invented_ids`, `_unknown_args`, `_is_bad_reference`,
  `check_time_budget_error`, `_blocks_reflect`/`_reflect_problem`,
  `_union_candidates` (multi-source pool merge), quality deltas
  `_compute_recommendation_quality`/`_compute_execution_quality`.
- `distill.py` — **Spec distillation** (ON by default): LLM extracts a
  structured `Spec` (category labels, exclusions, simple slots) from the
  request; `_flag_unverified_categories` marks categories the LLM
  couldn't ground; injected as `distilled_spec_block` in planner prompt.
  This fixed cold_text (0.15→1.00 task_success).
- `type1/` — `Type1Agent.recommend`, `recommend_from_intent`,
  `recent_seed_items`: single-shot baseline agent (demo path).
- `results/extract_recommendations.py` — pulls final item list from
  plan results for scoring/grounding.

### 5.2 LLM rerank stage (`agents/rerank/`) — **implemented, evaluated, OFF**
- `_stage_config.py` — `RerankStageConfig` from `agent.rerank_stage`
  (enabled/kinds/candidate_cap/model/features_chars/max_tokens).
- `llm_reranker.py` — `LLMReranker.build_messages/rerank`: prompt =
  request kind+text, last-10 history titles, seed item, candidates as
  `id | prior_score | title/store/brand/category/price/rating/features≤200ch`;
  returns JSON scores (`_parse_scores`, `_extract_json_object`).
- `item_text_loader.py` — `ItemTextLoader.get_many` batch-reads item
  text fields from corpus for the prompt.
- `apply_llm_rerank.py` — `apply_llm_rerank`: reorders a candidate pool
  in place; `_find_source` maps back to origin.
- `rerank_error.py` — `RerankError`.
- **Verdict (2026-11-28): NEGATIVE** — loses to itemknn/popularity on
  sampled pools (exp_001) and is noise-level on real descriptive
  trajectories (rerank_descriptive/exp_1). Flag stays OFF.

### 5.3 Toolkit (`agents/toolkit/`)
- `build_tools.py` — wires dependencies → `AgentTools` (see §6);
  `soft_filter` flag read from `agent.soft_filter` config
  (`enabled`, `relax_on_empty`).
- `agent_tools.py` — `AgentTools.for_planner()` / `.for_planner_memory()`:
  the tool set exposed to the planner prompt.
- `build_tool_prompt.py` — renders tool schemas/descriptions into the
  planner system prompt.
- `validate_tool_names.py` — rejects unknown tool names in plans.

---

## 6. Tools (`package/tools/`)

Base: `tools/base/tool.py` `Tool.execute` ABC; `ToolResult` dataclass;
`ToolCallLogger`; arg validators (`validate_int/float/dict/list_like`);
`candidate_ids`/`candidate_results`/`check_top_k` helpers.

| tool | file | function |
|---|---|---|
| **LookupTool** `query` | `sql/lookup_tool.py` | read-only SQL over corpus (authorizer blocks writes); planner's escape hatch |
| **FilterTool** `sql` | `sql/filter_tool.py` + `compile_filters.py` | structured filters → SQL (`categories_any/all`, price, rating, `exclude_categories_any/all`, `exclude_item_ids`); `relax_on_empty` drops lowest-priority constraint on 0 rows; category filters use uncorrelated `NOT IN` (the timeout fix) |
| **SoftFilterTool** `soft` | `retrieval/soft_filter_tool.py` | flag-gated; soft constraints never return empty — ItemKNN seed expansion + `_text_overlap` on features; pairs with `relax_on_empty` |
| **SearchTool** `search` | `retrieval/search_tool.py` | BM25 FTS5 (+ optional dense leg via RRF `rrf_k`, `dense_search`, `fallback_to_bm25`); optional VI→EN translation (`vietnamese_query_translator.py`: `VietnameseQueryTranslator`, `AdaptiveViTranslator`) |
| **SimilarTool** `item_cf` | `ranking/similar_tool.py` | ItemKNN item→item similarity |
| **RankTool** `reco` | `ranking/rank_tool.py` | scores candidates via `CandidateScorer` (popularity×w + ItemKNN CF + optional learned) |
| **MemoryTool** `memory` | `memory/memory_tool.py` | causal user history (fit-split only, `as_of_timestamp` gate): purchases, ratings, seen items |

Retrieval helpers: `indexed_bm25_rows`, `fuse_candidates` (RRF),
`build_history_query`/`HistoryQueryRetriever` (history→query text),
`catalog_title_lookup`, `eligible_catalog_ids`,
`domain_category_popularity` (category priors + `affinity_features`),
`candidate_trace` (`trace_candidates`/`record_generation`/
`attach_candidate_trace` — per-candidate provenance for diagnostics),
`tokenize_search_query`.

Scorers (`tools/scoring/`): `CandidateScorer` (production:
popularity + ItemKNN, `is_known_user`/`seen_items`/`has_personal_signal`),
`BaselineScorer`, `EvidenceScorer`, `HybridScorer`, `LearnedScorer`,
`MultiSignalReranker` (`for_request`/`extract_features`/`score`/
`save_estimator`/`load_estimator` — the LTR attempt that failed A/B).

`tools/_limits.py` `ToolLimits` — per-tool timeouts/budgets.

---

## 7. Recommenders (`package/recommenders/`)

- `shared/recommender.py` — `Recommender` base: `fit`, `score_batch`,
  `recommend`, `history_sizes`; sparse top-k (`sparse_topk`,
  `_topk_row_exact`).
- `shared/build_interaction_matrix.py`, `build_model.py`,
  `load_item_knn.py`/`save_item_knn.py` (artifact + `item_knn_data_hash`
  cache validation), `fit_provenance.py`/`provenance.py` (fit-split
  evidence), `_model_metadata.py` (`file_hash`, `mapping_hash`).
- `runtime/` — production-facing wrappers: `ItemKNNRecommender`,
  `PopularityRecommender`, `BaselineItemKNNRecommender`,
  `BaselinePopularityRecommender`.
- `offline/` — eval/baseline variants: `ItemKNNMatrixRecommender`,
  `PopularityMatrixRecommender`, `HybridItemKNNRecommender`,
  `BPRMFRecommender`, `FallbackRecommender`, `RandomRecommender`.
  F10 baseline numbers (50k val users): popularity r@10 **0.0077** >
  itemknn 0.0055 > bpr-mf 0.0054.

---

## 8. Embeddings & dense retrieval (`package/embeddings/`)

- `encoder.py` `Encoder`, `text_encoder.py` `TextEncoder` —
  sentence-transformers wrapper (`all-MiniLM-L6-v2`, 384-dim).
- `format_catalog_text.py` — doc format `title_store_main_category_categories_sorted_v2`
  (v2 preserved so the 8.7GB artifacts stay valid).
- `vector_store.py` — `VectorStore` (chunked-norm top-k search) +
  `_SortedItemIndex`; `load_vector_artifact.py`.
- `sparse_bm25_index.py` — `SparseBM25Index` standalone BM25.
- `build_dense_retrieval.py`, `build_runtime_retrieval.py` — artifact
  builders (encoder-lock verified).
- Benchmarks: `ann_benchmark.py` (FAISS exact-vs-ANN recall/latency),
  `history_query_benchmark.py` (history→query retrieval eval).
- `read_catalog_text_chunk.py` — streaming catalog text for builds.
- **Status:** dense leg implemented + opt-in (`configs/eval/
  dense_retrieval.yaml`); candidate_recall exp_002 showed dense/hybrid
  did NOT beat BM25 → BM25 is the active runtime leg
  (`[runtime retrieval] active=bm25`).

---

## 9. Inference layer (`package/inference/`)

Post-agent answer pipeline — runs *after* item selection:

- `outcome/` — `classify_outcome`, `outcome_from_plan_results`,
  `outcome_from_type1` → `AgentOutcome` (answer status:
  ok / ask_user / tool_error / no_result / fallback).
- `compose/` — `compose_answer` dispatcher → `compose_template`
  (deterministic, default `inference.mode: template`) or `compose_llm`;
  `item_view`, `cut_title`.
- `grounding/` — `check_grounding` + `parse_llm_reply`: verifies every
  claim/number in the answer against the selected items
  (`ids_in_text`, `_check_numbers`, `_mentions`); `answer_grounded`
  metric = 1.000 across all runs.
- `_limits.py` `InferenceLimits`, `cut.py`, `empty_usage.py`,
  `_dataclass.py` (`AgentOutcome`, `Answer`).

---

## 10. Evaluation harness (`package/evaluation/` + `scripts/evaluation/`)

The largest subsystem (~40 scripts). Organized by layer:

### 10.1 Request construction
- `requests/build_requests.py` — builds the eval request set per kind:
  `personalized`, `similar`, `cold_text`, `exclusion`, `descriptive`
  (LLM-written VI queries, oracle-derived), `ambiguous`, `unanswerable`.
- `filter_requests_by_scope.py`, `reference_groups.py`, `_helper.py`
  (`items_satisfying`, `_deepest_category`, `_price_of`).

### 10.2 Trajectory scoring (layers 1–5 + spec)
- `trajectory/score_trajectory.py` orchestrates; `trajectory/summarize.py`.
- `layer1_outcome/score_layer1_outcome.py` — task_success, answer_status,
  **retrieval funnel** (`_extract_retrieval_funnel`,
  `_target_pool_detail`, `_any_path_pool_verdict`), target-in-pool
  diagnostics, stage diagnostics.
- `layer2_interaction/` — tool-call/interaction metrics.
- `layer3_grounding/` — answer-vs-items grounding checks.
- `layer4_process/` — `check_tool_selection`, process quality.
- `layer5_deployment/` — cost/latency (`_token_cost_usd` via `LLMPricing`).
- `spec/` — **Spec v1 metrics** (distill_spec arm): `_schema.py`
  (`Spec`, `CategorySlot`, `Exclusions`, taxonomy validation),
  `_gold.py` (`spec_from_request` gold converter),
  `_metrics.py` (`category_spec_metrics`, `exclusion_spec_metrics`,
  `paired_bootstrap_diff`), `_extract_metrics.py` (slot-F1 scoring).
  `spec_*` metrics registered in `reporting/_adapter._DYNAMIC_PREFIXES`.

### 10.3 Protocol metrics (`protocols/`) — literature-comparable pools
- `context.py` — `ProtocolContext`: visible universe
  (`first_seen_ts <= as_of` ∩ availability), popularity vector, user
  histories, `members_for_category` (any-row `item_categories` match),
  `select_pool` modes: `full_catalog`, `category_coarse`,
  `category_fine_min100` (oracle — target's own category, diagnostic
  only), **`category_history_coarse`** (user's history main category),
  **`category_query_implied`** (request/trajectory-implied cats ∪
  history cat — non-oracle, DEFAULT in `agent_eval.protocol_metrics`).
- `evaluate.py` — `evaluate_sampled_pools(_rankers)`,
  `evaluate_full_catalog`, `evaluate_category_constrained`,
  `evaluate_all_protocols`; `_implied_cats` derives pool cats from
  request.category / seed_item / trajectory FilterTool+SearchTool args
  (never `exclude_*`, never targets).
- `metrics.py` — `metrics_from_positions` (HR/Recall/NDCG@k),
  `aggregate_seed_rows`.

### 10.3b Pool-eval pass (`pool_eval.py`) — papers-style pooled protocol
- `package/evaluation/pool_eval.py` + `AgentEvalPoolEvalConfig`
  (`agent_eval.pool_eval` in `_schemas.py`): optional post-scoring pass
  inside `run_agent_eval` (same `run_optional_*` pattern as JEV).
  Per request: pool = targets + (N−1) negatives sampled from the causal
  visible universe (`ProtocolContext`), negatives exclude targets AND
  user's seen items, pool order shuffled (DRDT-style).
- Dimensions: `pool_sizes` (10/20/50), `negative_policies`
  (`domain_matched` = same-domain negatives ≈ papers' single-domain
  catalogs; `global_random` = robustness), `rankers` (`scorer` =
  eval HybridScorer via `scorer.score`; `agent` = LLM ranks pool
  metadata, JSON-parsed).
- Metrics: HR/NDCG/Recall@1/3/5 + MRR, overall + per-kind.
- Artifacts: `pool_eval.jsonl` + `metrics.json["pool_eval"].summary`.
- **Agent-invariant**: pools depend only on requests+seed+scorer/LLM —
  identical across campaign cells; enable on ONE cell only.
- Literature-comparison notes: `domain_matched` replicates MemRec/
  ItemRAG-style same-domain random negatives; filter to single-target
  requests for strict 1-positive protocol parity; conditioning is a
  superset of theirs (user history + request text vs history only).

### 10.4 Campaign & runs
- `campaign/` — `CampaignConfig`/`ExperimentConfig`/`ExperimentRun`
  (`_schema.py`), `CampaignRunner.run_campaign` (spawns per-experiment
  subprocesses, auto-sets overlay env), `CheckpointManager`,
  `next_experiment_dir`, `RankingRunStore`.
- Entry: `scripts/evaluation/run_agent_eval.py` (`--domain`,
  `--eval-on validation|test`, `--resume`), `run_campaign.py`,
  `rerun_campaign.py`, `run_agent_eval_resilient.py`.
- `run_agent_eval` flow: verify manifests → load corpus+availability+
  ItemKNN (train_core cache via `item_knn_reuse_cache`) → build requests
  (kinds filter, descriptive queries file) → run planner per request →
  score trajectories → `reporting/` outputs (metrics.json, report.md,
  scored.jsonl, charts/).

### 10.5 Baseline & recommender eval
- `recommender/` — offline eval of CF models: `core/evaluate_recommender`,
  `evaluate_ranking`, `evaluation_protocol`; `metrics/ranking/`
  (precision/recall/hit_rate/mrr/ndcg/map @k), `metrics/retrieval/`
  (`candidate_retrieval_metrics`, `item_familiarity_metrics`);
  `analysis/` bottleneck diagnostics (`build_core_model`,
  `retrieval_loss_breakdown`, `diagnose_hit_losses`,
  `policy_chain_compare`, `outside_core_content_retriever`, …);
  `experiment/` (`RankingRunStore`, `save_experiment` with provenance).
- `scripts/evaluation/ranking_eval.py`, `candidate_recall.py`,
  `cf_topn_recall.py`, `pool_ranking_eval.py`, `protocol_eval.py`,
  `rerank_pool_eval.py` (the LLM-rerank pool eval),
  `analyze_ranking_bottlenecks.py`, `diagnose_hit_losses.py`, etc.

### 10.6 Component benchmarks (`component/`)
- `benchmarks/` — per-component suites: `planner_benchmark`,
  `grounding_benchmark`, `executor_benchmark`, `integration_benchmark`,
  `memory_correctness_evaluator`, `memory_utility`, `leakage_probe`,
  `analyze`/`analyze_metric`/`collect`/`build_cases`/`render`.
- `_evaluator.py` `ComponentEvaluator`, `_loader.py`, `_regression.py`
  (benchmark-vs-benchmark compare), `_run_all.py` orchestrator,
  `run_benchmark_cli.py` (provenance-hashed runs),
  `link_component_to_e2e.py` (component↔trajectory correlation).

### 10.7 Other eval pieces
- `multi_turn/` — `MultiTurnEvaluator`, `_agent_runner.RealAgentRunner`,
  conversation schema/reporting (currently `multi_turn.enabled: false`).
- `judge/` — LLM-as-judge via OpenRouter (`JevClient`,
  `build_judgment_provider`, `evaluate_trajectories_with_jev`,
  `jev_credentials_configured`); `api/jev_provider.py` `JevProvider`.
- `product_reply/` — claim-level faithfulness/communication scoring
  (rule-based + Jev variants).
- `diagnostics/` — `error_taxonomy`, `pool_stage_diagnostics`,
  `reflection_diagnostics`.
- `ablation/` — contrast runner: `run_ablation_contrasts`,
  `pairwise_report`, `compare_two_groups`, disagreement finder.
- `reporting/` — `build_report_results`, markdown/CSV/failure reports,
  SVG charts (`_visualizations`: funnel, heatmap, latency).
- `provenance/build_run_provenance.py` — git sha + config + data hashes
  per run.
- `statistics/`, `requests/`, `_schema.py` (reference plans cache).

---

## 11. API layer (`package/api/`)

- `llm_provider.py` `LLMProvider` ABC (`complete`, `health_check`);
  `openai_compatible_provider.py` `OpenAICompatibleProvider`
  (`complete_with_response_format` for json_schema).
- `build_llm_provider.py` — constructs provider from `configs/agent/llm.yaml`
  (model `gpt-5.5`, base_url api.xah.io, temperature 0, `LLMPricing` for cost).
- `judgment_provider.py` `JudgmentProvider` ABC + `jev_provider.py`
  `JevProvider` (`evaluate`, `evaluate_noul/choice/score`) +
  `build_judgment_provider.py` — TypeSafe judge via OpenRouter.
- `_dataclass.py` `LLMMessage`/`LLMResponse`, `_error.py`.

---

## 12. Demo (`package/demo/`)

VI-facing demo: `backend/live_backend.py` `LiveBackend`
(`initialize`, `get_sample_users`, `get_profiles`, `respond`);
`adapter/` (`adapt_from_plan_executor`, `adapt_from_inference`,
`adapt_from_plan_executor_error`) bridges agent→demo DTOs;
`view/` formatters (`format_items`, `format_memory`, `format_trace`,
`status_badge`); `samples/` (`sample_requests`, `sample_users`,
`identity_injection_vi/en`); `_profile_builder`, `_memory_snapshot`,
`_consumed_by`, `_limits.DemoLimits`.

---

## 13. Scripts map (`scripts/`)

| dir | role |
|---|---|
| `data_pipeline/` | `run_pipeline.py` (stages 1–4), `build_item_embeddings.py`, `build_full_item_embeddings.py`, `build_sparse_bm25_index.py`, `build_ann_index.py`, `build_item_availability.py`, `build_item_images.py`, `pilot_item_embeddings.py`, `convert_full_to_semantic_artifacts.py`, `audit_bundle.py`, `verify_tag.py` |
| `evaluation/` | ~50 scripts — see §10; main entry `run_agent_eval.py`, `run_campaign.py`; diagnostics/probes are one-off evidence scripts |
| `llm_agent/` | `smoke_real_llm.py` |
| `experiments/` | `compare_experiments.py`, `pairwise_ablation.py` |
| `demo/`, `eda_diagnostic/`, `tools/` | demo runner, EDA reports, misc tool scripts |

---

## 14. Data artifacts (`resource/`)

- `resource/corpus/multi_domain/corpus_multi_domain.sqlite` (~4.5GB) —
  items + FTS5 + categories, schema v3.
- `resource/corpus/multi_domain/item_availability.parquet` — 1.85M
  parsed availability dates.
- `resource/splits/multi_domain/` — stage_1..4 manifests + split parquets.
- `experiments/agent_eval/campaigns/campaign_005/item_knn/` — ItemKNN
  train_core artifacts (re-validated by `item_knn_data_hash`).
- `experiments/embedding_builds/` — dense vector artifacts (format A/B).

---

## 15. Experiments convention (`experiments/`)

- `agent_eval/<arc>/exp_N/run_M/` — metrics.json, report.md/csv,
  scored.jsonl, requests.jsonl, config.yaml, charts/, README.md,
  failures.md, diagnostics.json (trajectories.jsonl gitignored).
- `agent_eval/*_overlay.yaml` — per-arm config fragments; run via
  `CONFIG_OVERLAY_PATH="<profile overlay>;<arm overlay>"` (absolute
  paths, profile first).
- `campaigns/campaign_NNN/` — campaign runner outputs.
- `candidate_recall/`, `rerank_eval/`, `embedding_builds/`, etc.

---

## 16. Tests

`tests/` mirrors `package/` (~1700 tests, pytest). Conventions: tool unit
tests with fake corpus/recommenders; eval tests on tiny fixtures;
manifest/leakage guards tested explicitly. Run: `python -m pytest` from
`src/` with `.venv`.

---

## 17. Reading order for thesis work

1. `docs/BOTTLENECK.md` — the results chapter evidence (verdict, ledger,
   funnel, all arms).
2. This file (§0–§6) — system architecture.
3. `docs/investigations/EVALUATION_REPORT.md` — consolidated eval
   methodology + numbers.
4. `docs/investigations/RETRIEVAL_RANKING_BOTTLENECK.md` — deep dive on
   the retrieve/rank bottleneck.
5. `docs/repo_reading.md` — historical snapshot (pre-v3; use only for
   archaeology).
