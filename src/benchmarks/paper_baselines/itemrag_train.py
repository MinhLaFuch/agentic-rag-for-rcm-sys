"""Train-only ItemRAG interaction and co-purchase artifacts."""

import gzip
import json
import time
from pathlib import Path

import numpy as np
import psutil
from scipy import sparse

from .contract import CONFIG, digest, file_digest, toy_batches


def peak_rss_bytes():
    memory = psutil.Process().memory_info()
    if hasattr(memory, 'peak_wset'):
        return memory.peak_wset
    import resource
    import sys

    usage = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return usage if sys.platform == 'darwin' else usage * 1024


def load_contract(folder):
    manifest = json.loads((folder / 'manifest.json').read_text(encoding='utf-8'))
    with gzip.open(folder / 'catalog.json.gz', 'rt', encoding='utf-8') as stream:
        catalog = {int(key): row for key, row in json.load(stream).items()}
    if manifest['config'] != CONFIG or digest(catalog) != manifest['catalog_sha256']:
        raise ValueError('Contract config or catalog hash mismatch')
    return manifest, catalog


def pair_counts(item_positions, offsets, item_count):
    """Count ordered permutations of distinct event positions within each user."""
    interactions = sparse.csr_matrix(
        (np.ones(len(item_positions), dtype=np.int64), item_positions, offsets),
        shape=(len(offsets) - 1, item_count),
    )
    interactions.sum_duplicates()
    popularity = np.asarray(interactions.sum(axis=0)).ravel()
    graph = (interactions.T.tocsr() @ interactions).tocsr()
    graph.setdiag(graph.diagonal() - popularity)
    graph.eliminate_zeros()
    graph.sort_indices()
    return popularity, graph


def build_train(resource, contract, output):
    start = time.perf_counter()
    manifest, catalog = load_contract(contract)
    train = resource / 'splits' / CONFIG['bundle'] / 'train.parquet'
    train_hash = file_digest(train)
    if train_hash != manifest['artifact_sha256']['train.parquet']:
        raise ValueError('Train artifact hash differs from the contract')
    item_ids = np.array(sorted(catalog), dtype=np.int64)
    columns = [[], [], []]
    excluded = 0
    for users, items, times, asins in toy_batches(train, ['user_idx', 'item_idx', 'timestamp', 'original_item_id']):
        if np.any(times > CONFIG['train_end_ms']):
            raise ValueError('Train row exceeds cutoff')
        positions = np.searchsorted(item_ids, items)
        valid = item_ids[np.minimum(positions, len(item_ids) - 1)] == items
        if any(catalog[item][0] != asin for item, asin in zip(items[valid].tolist(), asins[valid].tolist())):
            raise ValueError('Stable item ID and ASIN disagree')
        excluded += int((~valid).sum())
        for parts, values in zip(columns, (users[valid], times[valid], positions[valid])):
            parts.append(values)
    users, times, positions = [np.concatenate(parts) for parts in columns]
    del columns
    order = np.lexsort((positions, times, users))
    users, times, positions = users[order], times[order], positions[order]
    del order
    same_user = users[1:] == users[:-1]
    exact_duplicates = int(np.count_nonzero(same_user & (times[1:] == times[:-1]) & (positions[1:] == positions[:-1])))
    offsets = np.r_[0, np.flatnonzero(~same_user) + 1, len(users)]
    lengths = np.diff(offsets)
    popularity, graph = pair_counts(positions, offsets, len(item_ids))
    expected_pairs = int(np.dot(lengths, lengths - 1))
    if graph.sum() != expected_pairs or not np.array_equal(popularity, [catalog[i][2] for i in item_ids]):
        raise ValueError('Co-purchase or popularity conservation check failed')
    output.mkdir(parents=True, exist_ok=True)
    events = output / 'train_events.npz'
    pairs = output / 'co_purchase.npz'
    np.savez(events, user_ids=users[offsets[:-1]], offsets=offsets, timestamps=times,
             item_ids=item_ids, item_positions=positions.astype(np.int32), popularity=popularity)
    sparse.save_npz(pairs, graph)
    report = dict(upstream=CONFIG['upstream']['itemrag'], train_sha256=train_hash,
                  mapping_sha256=manifest['artifact_sha256']['item2id.json'], catalog_sha256=manifest['catalog_sha256'],
                  cutoff_ms=CONFIG['train_end_ms'], max_timestamp_ms=int(times.max()),
                  train_users=len(lengths), items=len(item_ids), original_toys_rows=len(times) + excluded,
                  valid_rows=len(times), excluded_missing_catalog_rows=excluded,
                  exact_duplicate_event_keys=exact_duplicates, repeated_same_item_ordered_pairs=int(graph.diagonal().sum()),
                  ordered_pairs=expected_pairs, graph_nnz=graph.nnz,
                  sha256={path.name: file_digest(path) for path in (events, pairs)},
                  elapsed_seconds=time.perf_counter() - start,
                  peak_working_set_bytes=peak_rss_bytes())
    (output / 'train_report.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    return report


def retrieve(graph, position, similar_positions, rng, limit=50):
    """Preserve upstream direct-first candidate ordering and weighted sampling."""
    direct = graph[position]
    counts = {int(i): int(n) for i, n in zip(direct.indices, direct.data) if i != position}
    if similar_positions:
        indirect = sparse.csr_matrix(graph[similar_positions].sum(axis=0))
        indirect.sort_indices()
        for i, n in zip(indirect.indices, indirect.data):
            if i != position:
                counts[int(i)] = counts.get(int(i), 0) + int(n)
    if len(counts) <= limit:
        return list(counts)
    weights = np.array(list(counts.values()), dtype=np.float64)
    return rng.choice(list(counts), size=limit, p=weights / weights.sum(), replace=False).tolist()


def main():
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('resource', type=Path)
    parser.add_argument('contract', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    print(json.dumps(build_train(args.resource, args.contract, args.output)))


def replay_catalog(graph, semantic_rows, wanted_rows, seed):
    """Consume Step 2's RNG in sorted fit-pickle row order, retaining requested rows only."""
    wanted = set(wanted_rows)
    rng = np.random.RandomState(seed)
    retained = {}
    processed = 0
    for position, neighbors in enumerate(semantic_rows):
        result = retrieve(graph, position, list(neighbors), rng)
        if position in wanted:
            retained[position] = result
        processed += 1
    if processed != graph.shape[0] or retained.keys() != wanted:
        raise ValueError('Step 2 replay requires one semantic row per catalog item')
    return retained


if __name__ == '__main__':
    main()
