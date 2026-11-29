# Snapshot repository `agentic-rag-for-rcm-sys` (branch `tools-building`)

> Báo cáo trạng thái mã nguồn tại thời điểm viết — **cập nhật 2026-11-28** (sau commit `506bffb`, gồm cả thay đổi chưa commit trong working tree).
> Số liệu đánh giá chỉ ghi ở mức "đã chạy / kết quả chính", chi tiết metric xem `src/docs/final_bottleneck_report.md`, `src/docs/BOTTLENECK.md`, `thesis_work/THESIS_DIFF.md`.

## 1. Tổng quan

Hệ thống gợi ý sản phẩm thương mại điện tử theo hướng **Agentic RAG phân vai**: LLM chỉ lập kế hoạch, chưng cất đặc tả, và (opt-in) xếp hạng lại; mọi thao tác dữ liệu (truy xuất, lọc, xếp hạng, tra cứu) do công cụ chuyên biệt thực thi; tầng inference chỉ trình bày kết quả đã chọn. Mã nguồn đóng gói trong `src/package/` (package `package`), cấu hình YAML trong `src/configs/`, thực nghiệm trong `src/experiments/`, test trong `src/tests/`, script vận hành trong `src/scripts/`.

```
package/
  agents/        planner (PlanExecutor), type1 (Type1Agent), distill, rerank/ (LLM rerank stage),
                 session, toolkit, results, _schema (request templates)
  api/           LLMProvider, JudgmentProvider (Jev), OpenAI-compatible provider
  config/        load_config, schemas, profiles/overlay resolution
  corpus/        ItemCorpus (SQLite FTS5), metadata policy, fingerprint — schema v3
  data/          pipeline dữ liệu: clean, domain, eda, filter, leakage, loader, manifest, mapping, split
  demo/          backend Gradio + adapter + view + samples (identity injection, item images)
  embeddings/    encoder, vector store (HNSW SQ8), sparse BM25 index, ANN benchmarks
  evaluation/    5 tầng chấm điểm + spec + trajectory + diagnostics + multi_turn + judge + component
                 + campaign + ablation + protocols/ (sampled-pool ranking eval) + reporting
  inference/     compose (template/llm), grounding, outcome classification
  memory/        MemoryTool
  recommenders/  offline (random/popularity/itemknn/bpr_mf/hybrid) + runtime scorers
  tools/         base contract + retrieval (search/fuse/soft_filter/vietnamese translator)
                 + sql (filter/lookup) + ranking (rank/similar) + scoring
```

## 2. Tầng dữ liệu (`package/data/`)

Pipeline 4 giai đoạn, mỗi giai đoạn lưu Parquet trung gian trong `resource/`:

1. **Clean** — chuẩn hóa review thô (dedup, kiểu dữ liệu, loại review không hợp lệ); cờ `only_verified_purchase`.
2. **Domain** — gắn nhãn miền (Video_Games, Toys_and_Games, Electronics), ID namespaced `Domain::ASIN`.
3. **Mapping** — ánh xạ user/item ID; kiểm tra trùng.
4. **Split** — chia train/validation/test **theo thời gian toàn cục** (`compute_temporal_cutoffs`, `temporal_split`), kèm kiểm tra rò rỉ (`data/leakage/`).

Bundle hiện tại: `multi_domain_v2_audit_20261030` / lõi `temporal_train_core` — ~64,07 triệu tương tác gộp → ~48,77M train / 7,79M validation / 7,51M test; catalog ItemCorpus **2.637.776 sản phẩm**; ánh xạ ~23,3 triệu người dùng. Artifact kèm: `item_first_seen` timestamps, `item_availability` (Date First Available), `train_core` cho ItemKNN, `item_images.parquet` (2,64M URL ảnh, coverage 99,98%).

## 3. Kho sản phẩm (`package/corpus/`)

- `ItemCorpus`: SQLite in-memory, chỉ đọc; chỉ mục **FTS5** cho BM25; thuộc tính metadata (giá, rating, category, store, title).
- **Schema v3** (`CORPUS_LOGIC_VERSION = 3`, commit `8d6c2dc`): items + FTS bổ sung cột `brand`, `release_date`, `features`; rebuild corpus đang pending — items/FTS đã có trường text giàu hơn cho truy xuất và rerank.
- `apply_metadata_policy`: che các trường nhạy cảm (vd. giá) khỏi một số loại request.
- `_fingerprint`: fingerprint corpus (schema + logic version) để truy vết cấu hình.

## 4. Mô hình gợi ý (`package/recommenders/`)

**Offline** (`offline/`): `random`, `popularity_matrix`, `item_knn_matrix` (cosine, giữ k láng giềng), `bpr_mf`, `hybrid_item_knn`, `fallback`.

**Runtime** (`runtime/`): `baseline_item_knn`, `baseline_popularity`, `item_knn`, `popularity` — phục vụ RankTool.

**Giao diện chấm điểm** (`tools/scoring/candidate_scorer.py`): `CandidateScorer` contract; hiện thực: `BaselineScorer`, `HybridScorer`, `LearnedScorer`, `EvidenceScorer`, `MultiSignalReranker` (LTR HistGradientBoosting 16 đặc trưng, fit 5-fold trên validation).

## 5. Hệ thống công cụ (`package/tools/`)

Contract chung ở `tools/base/`. Công cụ hiện có:

| Tool | Module | Chức năng |
|---|---|---|
| **SearchTool** | `tools/retrieval/search_tool.py` | Truy xuất đa nguồn BM25+dense+popularity/item_cf/domain_cat_pop, RRF quota-capped (`fuse_candidates`), `exclude_categories_*`, VI bridge |
| **SoftFilterTool** | `tools/retrieval/soft_filter_tool.py` | **Mới**: retrieval mềm hard/soft constraint (InteRecAgent-inspired). Hard = domain/category/exclude/price-rating yêu cầu rõ → SQL facts; soft = seed similarity, vibe/occasion, thuộc tính mô tả → điểm [0,1] per candidate, không bao giờ trả rỗng. `exclude_*` vẫn hard. Flag `agent.soft_filter` (mặc định TẮT) |
| **FilterTool** | `tools/sql/filter_tool.py` | Lọc có cấu trúc → WHERE tham số; `relax_on_empty`: khi 0 dòng kết quả, bỏ 1 constraint ưu tiên thấp nhất rồi thử lại (flag `agent.soft_filter.relax_on_empty`) |
| **SimilarTool** | `tools/ranking/similar_tool.py` | ItemKNN từ seed products |
| **RankTool** | `tools/ranking/rank_tool.py` | Xếp hạng bằng CandidateScorer; báo cold-start/đã xem |
| **LookupTool** | `tools/sql/lookup_tool.py` | Metadata theo ID / SELECT read-only |
| **MemoryTool** | `memory/memory_tool.py` | Hồ sơ sở thích từ lịch sử, `as_of` chống rò rỉ |

**Thành phần retrieval:** `embeddings/` (encoder all-MiniLM-L6-v2 384d, HNSW SQ8, SparseBM25Index, ann_benchmark), `vietnamese_query_translator.py` (deterministic VI→EN, opt-in `vi_bridge_hybrid`; **`vi_translate_mode=llm`** — AdaptiveViTranslator dùng LLM dịch, eval NEUTRAL trên fast-tier: descriptive 0.357 vs 0.403, p≈0.17), `domain_category_popularity.py` (nguồn RRF thứ 5).

## 6. Tầng tác tử (`package/agents/`)

- **`type1/`** — Type1Agent: pipeline cố định `SimilarTool → RankTool → LookupTool`, không LLM.
- **`planner/plan_executor.py`** — PlanExecutor: LLM sinh plan JSON → validate → thực thi → Reflection giới hạn vòng. Mới:
  - **`rerank/` — LLM rerank stage** (flag `agent.rerank_stage`, **default OFF — verdict NEGATIVE 2026-11-28**; kinds `[descriptive, personalized, similar]`, candidate_cap=50): sau khi tools xong, một LLM call chấm từng candidate `{item_id, score, rationale}` theo rubric 0–1 (memrec-style), dùng title+brand+features(≤200ch)+prior_score. Portability chain json_schema strict → json_object → prompt-parse; lỗi thì degrade về thứ tự tool, không bịa điểm. Đây là hiện thực **type-2-single** (LLM làm phán đoán gợi ý cuối, một agent).
  - **`user_history_context`** (flag `agent_eval.user_history_context`, **default OFF — verdict NEGATIVE**): inject N item mua gần nhất (fit-split, causal) dạng `title (category) [item_id]` vào planner system prompt — chỉ cho kind personalized/similar (`_HISTORY_CONTEXT_KINDS`); kèm block `user_history_block` trong prompts.yaml.
  - **`distill.py` — Query Distillation** (flag `agent_eval.distill_spec`, **default ON** từ exp_4 — đạt mọi tiêu chí flip: unanswerable 1.00, cold_text 0.95, không kind nào regression >10pp; sửa cold_text 0.15→1.00): một LLM call → `Spec` có cấu trúc (kind, category, price_max, min_rating, exclusions, seed_item_id, attributes, language), validate theo `evaluation.spec.Spec`, chuẩn hóa category theo corpus, flag `category_unverified` khi label không có trong catalog; chèn vào prompt qua `distilled_spec_block` (prompt block đã cập nhật: leaf unverified → fallback coarse → domain; chỉ clarify khi cả leaf+coarse đều unverified). Là *query understanding / structured query generation*, KHÔNG phải model distillation.
  - **`_schema.py`**: request templates đã rephrase "Tôi là user {ID}" → "Tôi là khách hàng {user_id}" / "I am customer {user_id}" (12 template VI+EN).
- **`session.py`** — Session multi-turn; **`toolkit/`** — build_tools/build_tool_prompt/validate_tool_names (đã hỗ trợ SoftFilterTool); **`results/`** — extract_recommendations.

## 7. Tầng inference (`package/inference/`)

`compose_template` / `compose_llm` (grounded, retry, fallback template); `grounding/check_grounding.py`, `parse_llm_reply.py`; `outcome/classify_outcome` → `ok / ask_user / tool_error / no_result`.

## 8. API providers (`package/api/`)

`llm_provider.py`, `openai_compatible_provider.py` (hỗ trợ response_format portability), `judgment_provider.py` + `jev_provider.py` (Jev judge claim-level, opt-in).

## 9. Hệ thống đánh giá (`package/evaluation/`)

### 9.1 Năm tầng (`layer1`–`layer5`)

Outcome / Interaction / Grounding / Process / Deployment — như snapshot trước.

### 9.2 Đặc tả, quỹ đạo, chẩn đoán

`spec/` (spec_precision/recall/result_coverage vs gold Spec), `trajectory/`, `diagnostics/` (error_taxonomy, pool_stage_diagnostics, reflection_diagnostics), `statistics/_bootstrap.py`.

### 9.3 Request builder (`requests/`)

Kinds: `similar`, `personalized`, `constrained`, `cold_text`, `exclusion`, `ambiguous`, `unanswerable`, `descriptive` (opt-in `descriptive_queries_path`). `ORACLE_KINDS` = constrained/cold_text/exclusion/descriptive. `request_scope: realistic|oracle|all`. Phân khúc cold/sparse/warm. Templates trong `agents/_schema.py`.

### 9.4 Protocol evaluation suite — MỚI (`evaluation/protocols/` + `scripts/evaluation/protocol_eval.py`, `pool_ranking_eval.py`)

Đánh giá ranking theo protocol lấy mẫu từ tài liệu (InteRecAgent/memrec-style), KHÁC framing candidate-recall/agent-eval:

- **Hard protocol**: toàn catalog ~2,0M item visible, loại trừ lịch sử.
- **Soft protocols**: `category_coarse`, `category_fine_min100`, `category_history_coarse` — pool deterministic theo danh mục.
- **Sampled-pool protocols**: `pool{10,20,100}_uniform|popneg|catneg` — so sánh trực tiếp với số liệu papers; cùng pool draws với baselines.
- Baselines: `random`, `popularity` (causal fit-count), `same_category`; rankers: `itemknn`, `agent_planner` (trajectory).
- exp_004 (116 requests / 196 targets / 5 seeds, validation): popularity floor rất cao trên uniform pool (pool10_uniform HR@1=0.685, NDCG@10=0.806); itemknn ≈ popularity (pool20_uniform NDCG@10 0.695 vs 0.685, thua trên popneg); `agent_planner` = 0 ở mọi protocol (trajectory miss_position = len(pool)). **Phát hiện protocol-sensitivity**: sampled-pool protocols đo popularity prior nhiều hơn chất lượng gợi ý; `pool100_popneg` là spec phân biệt (popularity HR@1=0.005).

### 9.5 Chạy & tổng hợp

`campaign/` (runner + checkpoint, metrics/diagnostics/jev_eval per run), `multi_turn/` (13 hội thoại), `judge/` (Jev), `component/` (benchmark thành phần), `ablation/`, `recommender/` (offline ranking/candidate metrics + segment), `provenance/`, `reporting/`, `product_reply/`.

## 10. Cấu hình (`src/configs/`)

- `configs/agent/`: `agent.yaml` (thêm `rerank_stage`, `soft_filter`), `agent_eval.yaml` (`distill_spec`, `availability_dates`, `user_history_context`, `request_scope`, `descriptive_queries_path`, `vi_translate_mode`), `tools.yaml`, `scoring.yaml`, `memory.yaml`, `inference.yaml`, `llm.yaml`, `prompts.yaml` (thêm `soft_filter_block`, `user_history_block`; cập nhật `distilled_spec_block`, union.candidates kể SoftFilterTool), `reference_plans.yaml`, `reply_texts.yaml`, `demo*.yaml`, `ablation.yaml`.
- `configs/eval/`: ~30 file (campaign, retrieval_matrix*, ranking_eval, judge, component_benchmarks, protocol-related…).
- `configs/profiles/`: multi_domain + overlay per campaign.

## 11. Experiments (`src/experiments/`) — cập nhật 2026-11-28

| Nhóm | Trạng thái |
|---|---|
| `campaigns/campaign_001–005` | lưới tác tử; 005 metric-fixed |
| `prompt_fix/` | exp_1–2 (arc prompt cũ) |
| `descriptive_kind/` | **exp_1→exp_5**: prompt v3, descriptive 0.010→0.403; exp_5: cold_text 1.0, unanswerable 1.0, exclusion 0.975, similar 0.95, ambiguous 1.0 |
| `distill_spec/`, `availability/`, `combined/`, `filter_ab/`, `union_ab/`, `learned_scorer/`, `hybrid_scorer/` | can thiệp A/B như trước |
| `user_history/` | exp_1–5: arc hallucinated IDs → invented-id guard → ungated regression → kind-gated → **exp_5 NEGATIVE** (xem dòng dưới) |
| `vi_translate_llm/` | exp_1: NEUTRAL (descriptive 0.357 vs 0.403, p≈0.17); SearchTool không engage trên fast-tier |
| `vi_runtime_ab_20261123_152933` | A/B runtime VI |
| `protocol_eval/exp_001,003,004` | sampled-pool ranking eval (mục 9.4) |
| `rerank_eval/exp_001` + `agent_eval/rerank_descriptive/exp_1` | **LLM rerank NEGATIVE cả 2 protocol**: thua itemknn/popularity trên 1160 sampled pools (pool100_uniform HR@10 0.306 vs 0.409/0.388); trajectory A/B 20W/18L noise, hit@10 3→0, +$0.025/req → flag OFF |
| `user_history/exp_5` vs `v3_baseline/exp_1` | **user_history NEGATIVE**: personalized hit/recall@10 0.013→0.000, zero discordant wins → flag OFF |
| `v3_baseline/exp_1` | **baseline corpus v3** (only_verified_purchase ON, 238 requests): ambiguous/unanswerable/exclusion 1.0, cold_text 0.95, similar 0.85, descriptive 0.407, personalized recall@10 0.0125 — cấu hình ship: distill_spec+availability_dates+prompt v3+exclusion fix ON |
| `candidate_recall/exp_001–005` | exp_005: warm union_all recall@200 — hard 0.042 → category_coarse 0.058 / fine_min100 0.059 / history_coarse 0.046; oracle targets_in_pool 0.59–0.79, history_coarse chỉ 0.17–0.22 |
| `component_benchmarks/`, retrieval_matrix, ranking_eval, embedding/ann/sparse builds, baselines… | như trước |

## 12. Vận hành khác

- `scripts/`: data_pipeline, evaluation (thêm `protocol_eval.py`, `pool_ranking_eval.py`, `rerank_pool_eval.py`, `train_ltr_reranker.py`), experiments, llm_agent, tools, demo, eda_diagnostic.
- `benchmarks/`: run_baselines, tune_baselines.
- `tests/`: mirror package + run_all_tests.
- `docs/`: BOTTLENECK.md, final_bottleneck_report.md, repo_reading.md, retrieval_matrix.md, plan_embed.md, vi_runtime_validation.md, investigations/ (distill_phase2/05_1/infra_audit, spec_benchmark, vi_retrieval, retrieval_benchmark, enrichment probes…).
- `../cloned_repos/` (ngoài src): ~30 repo paper + `DACNTT_2627.xlsx` + `xlsx_match.json` (survey taxonomy Type1/Type2-single/Type2-multi/Type3; hệ thống ≈ Type 2 single candidate) + `papers/` PDF (memrec, ToolRec, InteRecAgent/RecAI, BiLLP, T-PRA, RecLM-gen…).

## 13. Trạng thái & nút thắt hiện tại (2026-11-28)

- **Đã verify**: fused retrieval Gate 3 (offline eval), ANN SQ8, SparseBM25, LTR reranker, VI bridge + vi_translate_llm (neutral), distill_spec (**ON**) + availability_dates (**ON**) + prompt v3 + exclusion fix = cấu hình ship, multi_turn, Jev, spec metrics, protocol_eval suite, catalog v3 (**rebuild xong**: chỉ mục ~2.64M items, stage-1 `only_verified_purchase` loại 641k review VG; FTS5 = title/store/brand/main_category/categories — `features` cố ý loại vì probe recall .639→.529), item images demo, request-template rephrase.
- **Mới triển khai, verdict âm, flag OFF**: `rerank_stage` (LLM rerank — negative cả pool lẫn trajectory eval), `user_history_context` (negative exp_5), `soft_filter` + `relax_on_empty` (bundled với rerank arm, chưa A/B riêng), `vi_translate_mode=llm` (neutral).
- **Kết quả nổi bật mới**: descriptive_kind exp_5 = 0.403 (arc 0.010→0.403); protocol_eval exp_004 — popularity floor cao trên sampled pools (HR@1 0.685 pool10_uniform), `pool100_popneg` mới là spec phân biệt; agent_planner = 0 trên mọi sampled-pool protocol.
- **Kết quả âm đã điều tra**: description/features→dense (âm), features→FTS5 (recall@200 .639→.529, âm), review text (junk tokens), planner không thấy item text (95,8% target miss không có trong tool output), learned scorers/union không vượt baseline.
- **Nút thắt chính**: request-spec gap (Recall@10 campaign ≈ 0), catalog-cold ~17% test users, descriptive 0.403 còn thấp, 72,5% target chết ở retrieve stage (SoftFilterTool là hướng fix đã thiết kế nhưng chưa bật).
