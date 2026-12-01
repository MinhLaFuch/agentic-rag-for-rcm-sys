# Dự án Công nghệ Thông tin - Học kỳ 1 (2026 - 2027)

# Nhóm
mê ngủ nướng

# Danh sách thành viên
Đặng Hồ Thiên Phúc - 52300145
Trần Phạm Anh Quân - 52300150

# Đề tài
Nghiên cứu và Ứng dụng Mô hình Agentic RAG trong Hệ thống Cá nhân hóa mua sắm trên nền tảng Thương mại Điện tử Việt Nam.

Research-grade project: Traditional RecSys + Sequential Recommendation + Retrieval + LLM-powered Agentic Recommendation trên multi-domain Amazon Reviews 2023 (Video_Games, Toys_and_Games, Electronics).

# Tóm tắt trong folder `src`

Tài liệu trung tâm: **`src/docs/REPO_GUIDE.md`** — hướng dẫn kiến trúc, cách chạy, evaluation framework. Đọc kèm `src/docs/repo_reading.md`.

Tài liệu hỗ trợ trong `src/docs/`:

- `investigations/` — các báo cáo điều tra theo phase (distill, retrieval benchmark, spec benchmark, vi_retrieval, amazon_source_compare...)
- `literature/` — khảo sát code các repo paper (`repo_survey/`), index paper (`papers_context.md`), review framework (`framework_review/`)
- `investigations/POOL_EVAL_RESULTS.md` — kết quả pool-protocol eval (campaign_009) + phân tích agent-vs-scorer ranker
- `investigations/POOL_PROTOCOL_LITERATURE.md` — audit giao thức eval so với các paper (MemRec, RecAI, ItemRAG, AgentCFpp)
- `BOTTLENECK.md`, `RETRIEVAL_RANKING_BOTTLENECK.md`, `final_bottleneck_report.md` — phân tích bottleneck

## Trạng thái hiện tại

- **Phase 0–3 — Research, môi trường, dataset, data pipeline:** hoàn thành. Domain: `Video_Games` + `Toys_and_Games` + `Electronics` (multi-domain bundle). Temporal split + leakage check bắt buộc.
- **Recommendation foundation:** ItemCorpus (SQLite FTS5/BM25), CandidateScorer (popularity + ItemKNN), RankTool/FilterTool/SearchTool/SimilarTool/LookupTool/MemoryTool — hoàn thành.
- **Agent layer:** PlanExecutor (LLM planner + reflection), distill_spec, Type1Agent, Inference layer — hoàn thành.
- **Evaluation:** trajectory scoring + component benchmarks + campaign runner + multi-turn + JEV judge + pool_eval (pool-protocol metrics cho literature comparison) — hoàn thành.
- **Campaign_009 (2026-11-30) — ablation hoàn chỉnh:** 8-cell factorial `exp_<agents><reflect><distill>` trên validation split (348 requests/cell), 12 paired contrasts có bootstrap CI + McNemar. Kết quả chính:
  - `distill_spec`: +0.56–0.87 task_success trên descriptive (p<0.001) — component quan trọng nhất
  - `reflect`: +0.24–0.31 trên descriptive, chỉ khi distill bật (interaction effect)
  - `planner_memory`: không cải thiện; −0.43–0.78 trên exclusion (p<0.001)
  - `pool_eval` (exp_111, shipped config): domain-matched pool-10 scorer HR@5=0.799/MRR=0.639 — comparable với literature
  - Artifacts: `src/experiments/agent_eval/campaigns/campaign_009/` (ablation/, exp_*/run_1/)
- **Reference material:** 13 repo clone + 67 paper PDF nằm NGOÀI repo tại `../cloned_repos/` (không commit).

## Cài đặt

```bash
pip install -r requirements.txt
```

## Chạy test

```bash
python -m pytest -q
```

## Chạy script kiểm tra thủ công

Scripts trong `scripts/` cần `PYTHONPATH=.` (pytest tự set qua `pyproject.toml`, nhưng chạy trực tiếp thì không):

```bash
PYTHONPATH=. python scripts/check_llm_provider.py
```

## Rebuild `src/resource/` (gitignored, ~17GB)

`resource/` không nằm trong git — rebuild từ raw Amazon Reviews 2023:

```bash
cd src
DOMAIN=Video_Games PYTHONPATH=. python scripts/data_pipeline/run_pipeline.py --stages all --domain Video_Games
# lặp cho Toys_and_Games, Electronics; merged bundle = không truyền --domain
```

4 stages: clean → k-core filter → ID mapping → temporal split + leakage check → corpus/ItemKNN artifacts. Thiếu `--force` sẽ không ghi đè output đã có.

Benchmark `.jsonl` datasets (component benchmarks, multi-turn `conversations.jsonl`) **đã commit** trong `package/evaluation/` — không cần regenerate khi clone. `memory_correctness_dataset.jsonl` có drift-check: `python -m scripts.evaluation.build_memory_correctness_dataset --check` (regenerate bằng cách bỏ `--check`); các dataset planner/executor/grounding/integration là curated fixtures, sửa tay.

Dense retrieval artifacts (optional): env riêng có torch + sentence-transformers → `python scripts/evaluation/build_semantic_embeddings.py pin/build` → điền `configs/eval/dense_retrieval.yaml`.

## Cấu trúc thư mục

```
agentic-rag-for-rcm-sys/
  src/
    package/       # corpus, recommenders, tools, agents, evaluation, inference, config...
    scripts/       # data_pipeline/, evaluation/, demo/, ...
    tests/         # unit + integration tests
    configs/       # data.yaml, agent/, eval/, path/... (single source of truth)
    docs/          # REPO_GUIDE + investigations/ + literature/ + audit reports
    experiments/   # kết quả từng experiment (trajectories, scored.jsonl, metrics)
    resource/      # data đã xử lý: raw/, mapped/, splits/, corpus artifacts (gitignored, ~17GB)
    benchmarks/    # benchmark configs/fixtures
  thesis_work/     # workspace của report/thesis writing (docx, apply scripts)
  ../cloned_repos/ # third-party reference: 13 repo clones + papers/ (NGOÀI repo, không commit)
```

## Nguyên tắc bắt buộc

1. LLM không thay thế ranking/retrieval model chuyên biệt — chỉ dùng cho planning, reranking (Top-K giới hạn), explanation.
2. Không random split cho interaction data — chỉ temporal split (`train < validation < test`).
3. Domain (`DOMAIN` env var) không được hard-code trong business logic.
4. Mọi tool call của agent phải log được (timestamp, agent, action, tool, input hash, output, latency).
5. Không báo "hoàn thành" một phase nếu chưa có code chạy được + test pass + doc cập nhật.

---

## Prompts Reference

> **Source of truth**: `_prompt.py` files in each module. This section is a curated view for quick lookup.

### 1. Planner Agent (`package/agents/planner/_prompt.py`)
**Purpose**: Plans tool calls for product recommendation  
**Key components**:
- `SYSTEM_PROMPT` — Full system prompt with tool descriptions, rules, examples
- **Tools exposed**: ItemCFTool, SemanticSearchTool, RecoModelTool, QueryTool, SQLTool, MemoryTool
- **Reference syntax**: `$1.candidates`, `$S.shown_items.1`, `$1.love_categories`
- **Output format**: JSON `{steps: [...], ask_user: ...}`

### 2. Answer Composer (`package/inference/compose/_prompt.py`)
**Purpose**: Composes final user-facing response from ranked products  
**Key components**:
- `SYSTEM_PROMPT` — Rules for formatting product list (Vietnamese default)
- `RETRY_NOTICE` — Sent when LLM output fails validation
- **Shared texts** (defined in this file):
  - `NO_RESULT_TEXT` — "Chưa tìm thấy sản phẩm phù hợp..."
  - `TOOL_ERROR_TEXT` — "Xin lỗi, hệ thống chưa xử lý được..."
  - `OK_HEADER` — "Dưới đây là các sản phẩm gợi ý cho bạn:"
  - `PARTIAL_HEADER` — "Các sản phẩm tìm được (kết quả có thể chưa đầy đủ):"
  - `ID_ONLY_NOTE` — "Chưa có thông tin chi tiết, chỉ có mã sản phẩm."

### 3. Agent Request Templates (`package/agents/_schema.py`)
**Purpose**: Evaluation request templates (VI/EN)  
**Types**: `similar`, `personalized`, `constrained`, `cold_text`, `ambiguous`

---

### Maintenance Rule
> When you modify a `_prompt.py`, **update this section** in the same PR.  
> Tài liệu trung tâm là `src/docs/REPO_GUIDE.md` — keep it in sync.
