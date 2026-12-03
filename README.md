# Agentic RAG cho Hệ Gợi ý Thương mại Điện tử

Hệ gợi ý sản phẩm dựa trên LLM-agent trên corpus đa miền **Amazon Reviews 2023** — kết hợp collaborative filtering, dense/lexical retrieval, và planner agent sử dụng tools với spec distillation, reflection và user-memory tùy chọn.

**Đồ án CNTT 2 — HK2 2025-2026**

| | |
|---|---|
| Nhóm | mê ngủ nướng |
| Thành viên | Đặng Hồ Thiên Phúc — 52300145 · Trần Phạm Anh Quân — 52300150 |

---

## Tính năng

- **Planner agent dùng tools** — LLM lập kế hoạch gọi các tool retrieval/ranking (SQL filter, semantic search, ItemKNN, memory) thay vì pipeline cố định
- **`distill_spec`** — chuyển yêu cầu ngôn ngữ tự nhiên thành spec có cấu trúc (categories, price, exclusions) trước khi retrieval
- **Reflect rounds** — tự sửa kế hoạch khi retrieval cho kết quả kém
- **`planner_memory`** — tùy chọn điều kiện hóa theo profile người dùng
- **Multi-turn session** — hội thoại nhiều lượt với session state (constraints, exclusions, shown items)
- **Đánh giá đầy đủ** — HR@K, NDCG@K, MRR, paired bootstrap, ablation campaigns

## Kiến trúc

```
request → planner (LLM) → plan steps → tools → candidates → scorer → answer composer (LLM, grounded)
                ↑ reflect_rounds (tùy chọn)         ↑ memory tool (tùy chọn)
```

## Cấu trúc repository

```
├── package/       # code chính: corpus, recommenders, tools, agents, evaluation, inference, demo
├── configs/       # toàn bộ cấu hình YAML (data, agent, eval) — single source of truth
├── scripts/       # data_pipeline/, evaluation/, demo/
├── tests/         # unit + integration tests
├── benchmarks/    # benchmark configs và paper-baseline reproductions
├── pyproject.toml # định nghĩa package + dependencies
└── README.md
```

## Yêu cầu

- Python 3.12
- Dependencies xem mục Cài đặt

## Cài đặt

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows
# source .venv/bin/activate       # Linux/macOS

pip install -e .                  # core dependencies
pip install -e ".[dev]"           # + pytest (chạy tests)
pip install -e ".[demo]"          # + gradio (demo UI)
pip install -e ".[ann]"           # + faiss-cpu (dense retrieval)
# embeddings cần thêm: torch, sentence-transformers, scikit-learn
```

### Cấu hình LLM

Tạo file `.env` ở thư mục gốc (không commit file này):

```
LLM_BASE_URL=https://your-openai-compatible-endpoint/v1
LLM_API_KEY=your-key
JEV_BASE_URL=                       # tùy chọn — chỉ cần cho LLM-as-judge eval
JEV_API_KEY=
```

## Dữ liệu

Code đọc dữ liệu đã xử lý từ thư mục `resource/` (cần được tạo ra khi sử dụng data — không nằm trong repository, ~23GB).

Dataset gốc là **Amazon Reviews 2023** (public — https://amazon-reviews-2023.github.io/), gồm 3 miền: Electronics, Toys_and_Games, Video_Games.

**Bỏ data raw vào `resource/raw/`** với đúng tên file (tải từ link reviews + metadata của từng miền trên trang dataset):

```
resource/raw/
  Electronics.jsonl.gz          # reviews
  meta_Electronics.jsonl.gz     # item metadata
  Toys_and_Games.jsonl.gz
  meta_Toys_and_Games.jsonl.gz
  Video_Games.jsonl.gz
  meta_Video_Games.jsonl.gz
```

Sau đó chạy pipeline để build `cleaned → filtered → mapped → splits → item_knn → corpus`:

```bash
PYTHONPATH=. python scripts/data_pipeline/run_pipeline.py --stages all --domain Video_Games
# lặp lại cho Toys_and_Games, Electronics; bỏ --domain để build merged bundle
```

Layout đầy đủ xem `configs/path/data_paths.yaml`.

## Cách chạy

### Tests

```bash
PYTHONPATH=. python -m pytest tests -q
```

### Demo UI (Gradio)

```bash
PYTHONPATH=. python scripts/demo/run_demo.py --domain Video_Games
# mở http://127.0.0.1:7860
```

### Evaluation

```bash
# chạy 1 eval cell trên validation split
PYTHONPATH=. python scripts/evaluation/run_agent_eval.py --eval-on validation --resume
```

Cấu hình eval nằm trong `configs/eval/` — overlay YAML cho từng experiment.

## Ghi chú

- Inference mode `template` chạy được **không cần LLM** (test pipeline offline); mode `llm` cần endpoint trong `.env`
- ANN/dense retrieval cần thêm `faiss-cpu` + `sentence-transformers` (phần optional)
- Mọi config resolve qua `configs/` — không hard-code domain hay đường dẫn trong business logic
- Temporal split only (`train < validation < test`) — không random split cho interaction data
