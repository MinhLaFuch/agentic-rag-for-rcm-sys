# _smoke

- timestamp: 2026-11-27T17:04:12.748815+00:00
- seed: 0
- git_commit: 506bffb8ca7e1b51d8843e8dba9d6ec2295aeff9
- runtime_seconds: 130.48
- dataset: {"tag": "multi_domain", "eval_on": "validation", "corpus_path": "C:\\Users\\ph181\\Documents\\Repositories\\agentic-rag-for-rcm-sys\\src\\resource\\corpus\\multi_domain\\corpus_multi_domain.sqlite"}

LLM rerank stage eval on sampled-pool protocols: one LLM call per (case,pool,spec,seed) scores candidates from corpus item text; HR/Recall/NDCG@k vs same-run itemknn/popularity/same_category. Pool draws identical to protocol_eval sampled pools.
