# exp_001

- timestamp: 2026-11-28T08:00:10.638989+00:00
- seed: 0
- git_commit: 51a786f1e7ebf036ed8bfdc78d6127e750d3e5cc
- runtime_seconds: 6054.15
- dataset: {"tag": "multi_domain", "eval_on": "validation", "corpus_path": "C:\\Users\\ph181\\Documents\\Repositories\\agentic-rag-for-rcm-sys\\src\\resource\\corpus\\multi_domain\\corpus_multi_domain.sqlite"}

LLM rerank stage eval on sampled-pool protocols: one LLM call per (case,pool,spec,seed) scores candidates from corpus item text; HR/Recall/NDCG@k vs same-run itemknn/popularity/same_category. Pool draws identical to protocol_eval sampled pools.
