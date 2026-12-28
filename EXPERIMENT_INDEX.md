# EXPERIMENT INDEX — Truy vết số liệu báo cáo ĐA159 ↔ artifact

Mục đích: map từng bảng/kết luận trong báo cáo (Ch.5 + Phụ lục A/B) tới file kết quả
thật. Quy ước đường dẫn:

- `experiments/...` = có trong repo này (đã copy từ archive, phần được `.gitignore` cho phép).
- `ARCHIVE:...` = chỉ còn trong `../repo_archive/agentic-rag-for-rcm-sys/` (bản archive ngoài repo;
  phần lớn là file `.jsonl`/log nặng bị gitignore — đọc trực tiếp từ archive, không version).
- `MẤT` = không còn artifact thô ở bất kỳ đâu; chỉ còn con số trong docs/báo cáo.

Legend trạng thái: ✅ verify trực tiếp từ file · 🟡 có artifact tổng hợp, thiếu log thô · 🔴 chỉ còn số liệu trong docs.

---

## A. Dữ liệu & bộ đánh giá (Ch.5 §5.1, Phụ lục A)

| Nội dung báo cáo | Artifact | TT |
|---|---|---|
| Corpus 3 miền, 2.520.553 items, 17,76tr users, split theo thời gian | `resource/` (raw/cleaned/filtered/mapped/splits — gitignored, có sẵn local); manifests: `resource/*/stage_*.manifest.json` | ✅ |
| 348 yêu cầu / 7 nhóm (Bảng 5.1) | dataset eval: `scripts/evaluation/run_agent_eval.py` + request suite trong `experiments/agent_eval/campaigns/campaign_009/exp_111/run_1/requests.jsonl` (ARCHIVE-only, jsonl) | 🟡 |
| Thống kê nguồn Amazon Reviews 2023, user overlap 20,25%/38,6%, median history = 1 | `docs/investigations/DOMAIN_SELECTION.md`, `docs/investigations/EVALUATION_REPORT.md`, `docs/investigations/user_history_density/` | ✅ |

## B. Pool evaluation cùng miền & đối chiếu papers (Ch.5 §5.2–5.3, Bảng 5.2–5.3)

| Bảng / số liệu | Artifact | TT |
|---|---|---|
| Bảng 5.2 — pool_eval domain_matched/global_random × pool10/20/50, ranker scorer(CF) vs agent, per-domain + tổng hợp (n=309) | `experiments/agent_eval/campaigns/campaign_009/exp_111/run_1/metrics.json` → key `pool_eval.summary` (đã verify: agent HR@5=0.767, scorer HR@5=0.799 khớp bảng) | ✅ |
| Log từng request pool_eval | `ARCHIVE:experiments/agent_eval/campaigns/campaign_009/exp_111/run_1/pool_eval.jsonl` (jsonl, không version) | 🟡 |
| Bảng 5.3 Phần A — tái lập ghép cặp n=50 Toys_and_Games: RankTool/Popularity/InteRecAgent/ItemRAG | `experiments/paper_baselines/toys_pilot/` — `paired_ranktool_pilot.json`, `comparison_with_interecagent.json`, `pilot.json`, `itemrag_*_report.json`; scripts `benchmarks/run_baselines.py`, `benchmarks/tune_baselines.py`; setup docs `benchmarks/paper_baselines/INTEREAGENT_SETUP.md`, `ITEMRAG_GPU_SETUP.md` | ✅ |
| Bảng 5.3 — toys_main n=500 (HR@1=0.468, HR@5=0.798, MRR=0.621) | **MẤT** — `experiments/paper_baselines/toys_main/` bị gitignore và không có trong archive | 🔴 |
| Bảng 5.3 Phần B + Bảng 5.7 — số liệu công bố ItemRAG/MemRec/AgentCF++/SASRec | `docs/investigations/POOL_EVAL_RESULTS.md`, `docs/investigations/POOL_PROTOCOL_LITERATURE.md` (trích số liệu papers + protocol disclaimer) | ✅ |
| popularity/itemknn protocol_eval (HR@5 ≈ 0.88–0.96 pool10) | `experiments/protocol_eval/exp_001`, `exp_003`, `exp_004` (metrics.json mỗi ô) | ✅ |
| candidate recall per-source (warm union_all 0.033 / pop 0.020 / semantic 0.010 / item_cf 0.007) | `experiments/candidate_recall/exp_001–005/metrics.json` | ✅ |

## C. Thực nghiệm nhân tố 2×2×2 (Ch.5 §5.3 RQ2, Bảng 5.4–5.6)

| Bảng / số liệu | Artifact | TT |
|---|---|---|
| Bảng 5.4 — task_success 8 ô × 7 nhóm (đã verify từng ô khớp 100%) | `experiments/agent_eval/campaigns/campaign_009/exp_{000,001,010,011,100,101,110,111}/run_1/metrics.json` → `summary.<agent>.<kind>.all.task_success`; `campaign_result.json`; ablation: `experiments/agent_eval/campaigns/campaign_009/ablation/*/comparison.{json,csv,md}` | ✅ |
| Config overlay chứng minh bit (planner_memory/reflect_rounds/distill_spec) | `experiments/agent_eval/campaigns/campaign_009/exp_*/run_1/config_overlay.yaml` | ✅ |
| Bảng 5.5 — chỉ số theo nhóm exp_111 (task_success, hit_rate@10, target_in_pool, target_reachable, tool_error, cost, p50) | `experiments/agent_eval/campaigns/campaign_009/exp_111/run_1/metrics.json` → `summary.planner_memory.<kind>.all.*` (vd descriptive: task_success=0.857, hit@10=0.092, target_reachable=0.153, cost=$0.038, p50=22.2s — khớp bảng) | ✅ |
| Bảng 5.6 — stage-loss (retrieve/pool/rank/survived) | `experiments/agent_eval/campaigns/campaign_009/exp_111/run_1/diagnostics.json` → `pool_stage.<agent>.<kind>.stage_lost_counts` (descriptive: retrieve=137, pool=25, survived=18 — khớp) | ✅ |
| Rescue rate reflect 62,3% (descriptive 001→011, 101→111) | `experiments/agent_eval/campaigns/campaign_009/exp_111/run_1/diagnostics.json` → `reflection.*.rescue_rate` (=0.623) + `campaign_009/ablation/reflect_effect_*/` | ✅ |
| Phân tích 51 ca lỗi descriptive corpus v3 (SPEC 18 / PLAN 27 / RETRIEVE 6) + spec_category_repair 107→2 | `docs/investigations/descriptive_autopsy/`, `docs/investigations/spec_benchmark/`; `experiments/agent_eval/descriptive_kind*/`, `experiments/agent_eval/spec_repair/` (⚠️ spec_repair chỉ còn overlay yaml, metrics.jsonl bị ignore) | 🟡 |
| Sự cố index-id (item_idx → Domain::ASIN) | `docs/investigations/` + `docs/BOTTLENECK.md` | ✅ |

## D. Grounding & đa lượt (Ch.5 §5.4–5.5)

| Số liệu | Artifact | TT |
|---|---|---|
| answer_grounded = 1.000 (273/273 ok), invented_ids = 0.0057 (2/348), answer_status_ok = 0.7845 | `experiments/agent_eval/campaigns/campaign_009/exp_111/run_1/metrics.json` → `summary.planner_memory.<kind>.all.{answer_grounded,answer_status_ok,invented_ids}`; cơ chế chấm: `package/inference/grounding/check_grounding.py` (rule-based) | ✅ |
| Trajectory từng request (audit từng câu trả lời) | `ARCHIVE:experiments/agent_eval/campaigns/campaign_009/exp_111/run_1/{trajectories,scored,jev_eval}.jsonl` | 🟡 |
| JEV faithfulness per-cell | `ARCHIVE:experiments/agent_eval/campaigns/campaign_009/exp_*/run_1/jev_eval.jsonl` (jsonl, không version) | 🟡 |
| Multi-turn 13 phiên/24 lượt, 8 cấu hình | `experiments/agent_eval/campaigns/campaign_009/multi_turn/exp_*_run1/multi_turn.json` (8 file); dataset `package/evaluation/multi_turn/conversations.jsonl`; code `package/evaluation/multi_turn/` | ✅ (chỉ aggregate — per-turn không persist) |
| Multi-turn các campaign khác (001/002/005) | `experiments/agent_eval/campaigns/campaign_00{1,2,5}/multi_turn/` | ✅ |

## E. Truy vấn tiếng Việt (Ch.5 §5.4 grounding para + Track B)

| Số liệu | Artifact | TT |
|---|---|---|
| NDCG@10 VI: 0.059–0.098 → 0.801; Hit@10=0.925; P@10=0.798; p95 151–166ms | Script `scripts/evaluation/benchmark_vi_cold_queries.py` (40 scenarios hardcode, rule-based relevance); số liệu ghi trong `docs/final_bottleneck_report.md` (dòng Track B) và `docs/investigations/BOTTLENECK_OPEN_QUESTIONS.md` | 🔴 raw `report.json` mất (`experiments/cold_query_track_b/` gitignored, không có trong archive) |
| Để chạy lại Track B | cần `--embeddings-path`, `--bm25-index-path`, `--ann-index-path` → artifact ~9GB chỉ có trong `ARCHIVE:experiments/embedding_builds/` (+ BM25/ANN index artifacts); corpus sqlite có sẵn trong `resource/` | 🟡 tái lập được nếu restore archive |
| VI→EN translate runtime (dict/llm modes) | `experiments/agent_eval/vi_translate_llm/exp_1/`, `experiments/agent_eval/vi_runtime_ab_20261123_152933/` (overlays), `docs/investigations/vi_retrieval/REPORT.md`, `docs/investigations/retrieval_benchmark/REPORT.md` | ✅ |

## F. Phụ lục B — can thiệp âm tính (Bảng B.1–B.2)

| Can thiệp | Artifact | TT |
|---|---|---|
| LLM rerank pointwise/listwise/profile/itemmem (Bảng B.2: ItemKNN top10 32.6%/60.4% vs LLM ~24–29%/45–51%, Spearman −0.45) | `experiments/rerank_eval/exp_001`, `experiments/agent_eval/rerank_descriptive/`; docs `docs/investigations/rerank_diagnose*/` (4 biến thể); `docs/final_bottleneck_report.md` | 🟡 |
| user_history_context (chèn tiêu đề lịch sử vào prompt) | `experiments/agent_eval/user_history/` (50 files: exp_* + overlays) | ✅ |
| listwise_itemmem | `docs/investigations/rerank_diagnose_itemmem/` | 🟡 |
| always_category filter | `experiments/agent_eval/filter_ab*/` + overlays `filter_ab_{baseline,always_category,inferred_cats,inferred_cats_gated}_overlay.yaml` | ✅ |
| inferred_cats (kNN embedding → category) | cùng filter_ab overlays + `experiments/investigations/` probes | ✅ |
| soft_filter + relax_on_empty | `experiments/agent_eval/soft_filter/exp_1–2/` + `tests/tools/retrieval/test_soft_filter_tool.py` | ✅ |
| Ghép description/review vào index (BM25 R@200 0.639→0.529, Δsim −0.03…−0.06) | `experiments/investigations/semantic_enrichment_probe*.json`, `docs/investigations/retrieval_benchmark/REPORT.md` | ✅ |
| LearnedScorer | `experiments/agent_eval/learned_scorer/` + `learned_scorer_overlay.yaml` | ✅ |
| HybridScorer w=4.0 | `experiments/agent_eval/hybrid_scorer/` + `hybrid_scorer_overlay.yaml` | ✅ |
| Union pools | `experiments/agent_eval/union_ab/` | ✅ |
| Dev-series 24 can thiệp (price_visible, availability, temp_sweep, v3_baseline, combined, prompt_fix, distill_spec, reflect_rounds, descriptive_kind…) | `experiments/agent_eval/{price_visible,availability,temp_sweep,v3_baseline,combined,prompt_fix,distill_spec,descriptive_kind}/` + `*_overlay.yaml` trong `experiments/agent_eval/` | ✅ (riêng `spec_repair/`, `reflect_rounds/` chỉ còn overlay — metrics bị ignore) |
| LTR reranker v2 (NDCG@10 0.00613, +119% vs baseline) | `docs/final_bottleneck_report.md` dòng v2 LTR; reranker artifacts bị gitignore (`experiments/**/rerankers/`) — kiểm tra `ARCHIVE:experiments/` nếu cần | 🔴/🟡 |

## G. Component benchmarks & hạ tầng

| Nội dung | Artifact | TT |
|---|---|---|
| Planner/executor/grounding/integration/memory fixture benchmarks | `experiments/agent_eval/component_benchmarks/` + `package/evaluation/component/benchmarks/` (datasets jsonl trong package) | ✅ |
| Test logs toàn repo | `experiments/test_logs/` (repo) + `ARCHIVE:experiments/test_logs/` (nhiều hơn) | ✅ |

---

## Gaps cần lưu ý khi bảo vệ

1. **toys_main n=500** (Bảng 5.3 văn bản): không còn artifact — chỉ có số trong báo cáo.
2. **Track B report.json**: mất; script còn, số liệu chỉ trong `final_bottleneck_report.md`; tái lập cần ~9GB embedding artifacts từ archive.
3. **Per-turn multi_turn breakdown**: không tồn tại (chỉ aggregate 13-phiên mean-of-means).
4. **pool_eval.jsonl / trajectories.jsonl / jev_eval.jsonl / scored.jsonl**: log thô per-request chỉ trong archive (gitignored) — đủ để audit từng request nếu cần.
5. **spec_repair/, reflect_rounds/ dirs**: chỉ còn overlay yaml; metrics nằm trong file bị ignore.
