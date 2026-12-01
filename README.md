# Agentic RAG for E-Commerce Recommendation

An LLM-agent-based recommendation system over a multi-domain Amazon Reviews 2023 corpus — combining collaborative filtering, dense/lexical retrieval, and a tool-using planner agent with spec distillation, reflection, and optional user-memory.

**Course project** — Information Technology, Semester 1 (2026–2027)
**Topic**: Research and application of Agentic RAG models in a personalized shopping recommendation system for Vietnamese e-commerce.

| | |
|---|---|
| Team | mê ngủ nướng |
| Members | Đặng Hồ Thiên Phúc — 52300145 · Trần Phạm Anh Quân — 52300150 |

---

## Features

- **Tool-using planner agent** — LLM plans retrieval/ranking tool calls (SQL filters, semantic search, ItemKNN, memory) instead of a fixed pipeline
- **`distill_spec`** — natural-language request → structured item spec (categories, price, exclusions) before retrieval
- **Reflect rounds** — optional self-correction when retrieval yields poor results
- **`planner_memory`** — optional user-profile memory conditioning
- **Hybrid retrieval** — SQLite FTS5/BM25 + dense embeddings + ItemKNN collaborative signal, causally visibility-filtered
- **Multi-domain corpus** — Video_Games + Toys_and_Games + Electronics (~2.6M items), temporal train/validation/test split with leakage checks

## Evaluation

Full campaign infrastructure: trajectory scoring, component benchmarks, campaign runner, multi-turn eval, JEV LLM-judge, and **pool-protocol metrics** for literature comparison (HR/NDCG/MRR/Recall on 10/20/50-item candidate pools).

Latest campaign — **campaign_009**: complete 8-cell factorial ablation (`planner/planner_memory` × `reflect` × `distill_spec`), 348 paired requests per cell, bootstrap CIs + McNemar tests:

| Component | Effect |
|---|---|
| `distill_spec` | **+0.56 to +0.87 task_success** on descriptive requests (p<0.001) — without it, descriptive success = 0 |
| `reflect` | +0.24 to +0.31 on descriptive, **only when distill is on** (interaction) |
| `planner_memory` | No gain; **−0.43 to −0.78 on exclusion** (p<0.001) — memory biases toward history-consistent items |

Pool-protocol (shipped config, domain-matched pool-10): **HR@5 = 0.799, MRR = 0.639** — in the range of published MemRec/ItemRAG-style results.

📄 Full writeup: [`src/docs/investigations/POOL_EVAL_RESULTS.md`](src/docs/investigations/POOL_EVAL_RESULTS.md)

## Quickstart

```bash
pip install -e .          # from repo root; or reuse the existing .venv in src/
# configure LLM keys in src/.env (see .env usage in src/docs/REPO_GUIDE.md)
cd src && python -m pytest -q   # test suite
```

Run an eval cell (example — see `src/docs/REPO_GUIDE.md` for the full guide):

```bash
cd src
PYTHONPATH=. python scripts/evaluation/run_agent_eval.py --eval-on validation --resume
```

Rebuild `src/resource/` (~17GB, gitignored) from raw Amazon Reviews 2023:

```bash
cd src
DOMAIN=Video_Games PYTHONPATH=. python scripts/data_pipeline/run_pipeline.py --stages all --domain Video_Games
# repeat for Toys_and_Games, Electronics; omit --domain for the merged bundle
```

## Repository layout

```
agentic-rag-for-rcm-sys/
├── src/
│   ├── package/       # corpus, recommenders, tools, agents, evaluation, inference
│   ├── scripts/       # data_pipeline/, evaluation/, demo/
│   ├── tests/         # unit + integration tests
│   ├── configs/       # data.yaml, agent/, eval/ — single source of truth
│   ├── docs/          # REPO_GUIDE + investigations/ + literature/
│   ├── experiments/   # per-experiment trajectories, scores, metrics, ablations
│   ├── resource/      # processed data (gitignored)
│   └── benchmarks/    # benchmark configs/fixtures
├── thesis_work/       # report writing workspace (docx, apply scripts)
└── ../cloned_repos/   # third-party reference: 13 paper repos + PDFs (outside git)
```

## Documentation

| Doc | Contents |
|---|---|
| [`src/docs/REPO_GUIDE.md`](src/docs/REPO_GUIDE.md) | Architecture, how to run, eval framework — **start here** |
| [`src/docs/repo_reading.md`](src/docs/repo_reading.md) | Full repository reading |
| [`src/docs/literature/`](src/docs/literature/) | Survey of paper repos, paper index, framework review |
| [`src/docs/investigations/`](src/docs/investigations/) | Phase-by-phase investigation reports |
| [`src/docs/BOTTLENECK.md`](src/docs/BOTTLENECK.md) | Known bottlenecks and limitations |

## Design principles

1. The LLM never replaces specialized ranking/retrieval models — it plans, reranks (bounded Top-K), and explains.
2. No random splits for interaction data — temporal split only (`train < validation < test`), enforced by leakage checks.
3. `DOMAIN` is never hard-coded in business logic.
4. Every agent tool call is logged (timestamp, agent, action, tool, input hash, output, latency).
5. Nothing is "done" without runnable code + passing tests + updated docs.
