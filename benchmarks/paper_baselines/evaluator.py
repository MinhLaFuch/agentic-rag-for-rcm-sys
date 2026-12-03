"""Validate and score fixed candidate pools with the project ranking metrics."""

import numpy as np

def validate(manifest, catalog, protocol):
    config = manifest['config']
    sizes = {f'pool{size}_uniform': size for size in config['pool_sizes']}
    expected = sizes[protocol]
    requests = manifest['requests']
    if not requests or len({r['request_id'] for r in requests}) != len(requests):
        raise ValueError('Empty contract or repeated request IDs')
    for case in requests:
        pool = case['pools'][protocol]
        seen = {item for _, item in case['history']}
        if (len(pool) != expected or len(set(pool)) != expected or case['target'] not in pool
                or set(pool) & seen or not set(pool) <= catalog.keys()):
            raise ValueError(f"Invalid pool for {case['request_id']}")
        if (not config['train_end_ms'] < case['target_ms'] <= config['validation_end_ms']
                or not case['history'] or case['history'] != sorted(case['history'])
                or any(t > config['train_end_ms'] for t, _ in case['history'])):
            raise ValueError(f"Invalid temporal history for {case['request_id']}")


def evaluate(manifest, catalog, protocol, predictions):
    from package.evaluation.recommender.metrics.ranking.ranking_metrics_at_k import ranking_metrics_at_k

    validate(manifest, catalog, protocol)
    requests = manifest['requests']
    size = len(requests[0]['pools'][protocol])
    by_id = {row['request_id']: row for row in predictions}
    if len(by_id) != len(predictions) or by_id.keys() - {r['request_id'] for r in requests}:
        raise ValueError('Duplicate or unexpected prediction request IDs')
    hits = np.zeros((len(requests), size), dtype=bool)
    errors = {}
    for i, case in enumerate(requests):
        request_id = case['request_id']
        pool = case['pools'][protocol]
        row = by_id.get(request_id)
        if row is None:
            errors[request_id] = 'missing_prediction'
            continue
        if row['pool'] != pool:
            raise ValueError(f'Pool mismatch for {request_id}')
        ranking = row.get('ranking', [])
        if len(ranking) != size or set(ranking) != set(pool):
            errors[request_id] = 'missing_target' if case['target'] not in ranking else 'invalid_permutation'
            continue
        hits[i, ranking.index(case['target'])] = True
    metrics = {}
    for k in sorted({1, 5, 10, 20, size}):
        if k > size:
            continue
        values = ranking_metrics_at_k(hits, np.ones(len(requests)), k)
        if k in (1, 5) and k < size:
            metrics[f'HR@{k}'] = float(values[f'hit_rate@{k}'].mean())
        if k in (5, 10, 20):
            metrics[f'NDCG@{k}'] = float(values[f'ndcg@{k}'].mean())
        if k == size:
            metrics['MRR'] = float(values[f'mrr@{k}'].mean())
    return dict(denominator=len(requests), errors=errors, metrics=metrics)
