"""Build a warm-item Toys validation contract from the audited temporal bundle."""

import hashlib
import json
import sqlite3
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import pyarrow.compute as pc
import pyarrow.parquet as pq

CONFIG = json.loads(Path(__file__).with_name('config.json').read_text())


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def file_digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def toy_batches(path, columns):
    for batch in pq.ParquetFile(path).iter_batches(columns=['domain', *columns]):
        selected = batch.filter(pc.equal(batch.column('domain'), CONFIG['domain']))
        yield [selected.column(name).to_numpy(zero_copy_only=False) for name in columns]


def build(resource, *, requests_count=None, skip=0):
    count = CONFIG['pilot_size'] if requests_count is None else requests_count
    if count < 1 or skip < 0:
        raise ValueError('Request count must be positive and skip nonnegative')
    tag = CONFIG['bundle']
    splits = resource / 'splits' / tag
    source = json.loads((splits / 'stage_3.manifest.json').read_text())
    train_end, valid_end = CONFIG['train_end_ms'], CONFIG['validation_end_ms']
    if (source['flags']['cutoff_1'], source['flags']['cutoff_2']) != (train_end, valid_end):
        raise ValueError('Bundle cutoffs differ from config')
    mapping = {}
    paths = [splits / f'{name}.parquet' for name in ('train', 'validation')]
    paths += [resource / 'mapped' / tag / f'{name}2id.json' for name in ('item', 'user')]
    for path in paths:
        entry = next(row for row in source['outputs'] if row['path'] == 'resource/' + path.relative_to(resource).as_posix())
        actual = file_digest(path)
        if entry['sha256'] != actual:
            raise ValueError(f'Bundle artifact hash differs: {path}')
        mapping[path.name] = actual

    # Deterministic user thinning bounds in-memory evaluation state only.
    targets = {}
    for users, items, times in toy_batches(paths[1], ['user_idx', 'item_idx', 'timestamp']):
        if np.any((times <= train_end) | (times > valid_end)):
            raise ValueError('Validation row outside temporal split')
        selected = (((users.astype(np.uint64) + np.uint64(CONFIG['seed'])) * np.uint64(11400714819323198485)) >> np.uint64(59)) == 0
        for user, item, stamp in zip(users[selected].tolist(), items[selected].tolist(), times[selected].tolist()):
            targets[user] = min(targets.get(user, (stamp, item)), (stamp, item))

    target_users = np.asarray(sorted(targets), dtype=np.int64)
    histories = defaultdict(list)
    asins = {}
    train_counts = Counter()
    user_parts = []
    for users, items, times, original in toy_batches(paths[0], ['user_idx', 'item_idx', 'timestamp', 'original_item_id']):
        if np.any(times > train_end):
            raise ValueError('Train row exceeds cutoff')
        user_parts.append(users.copy())
        unique, rows, counts = np.unique(items, return_index=True, return_counts=True)
        asins.update(zip(unique.tolist(), original[rows].tolist()))
        train_counts.update(dict(zip(unique.tolist(), counts.tolist())))
        selected = np.isin(users, target_users, kind='sort')
        for user, item, stamp in zip(users[selected].tolist(), items[selected].tolist(), times[selected].tolist()):
            histories[user].append((stamp, item))
    _, lengths = np.unique(np.concatenate(user_parts), return_counts=True)
    ordered_pairs = int(np.dot(lengths, lengths - 1))
    catalog_path = resource / 'corpus' / tag / f'corpus_{tag}.sqlite'
    with sqlite3.connect(catalog_path.resolve().as_uri() + '?mode=ro', uri=True) as connection:
        titles = dict(connection.execute('SELECT original_item_id, title FROM items WHERE domain = ? AND length(trim(title)) > 0', (CONFIG['domain'],)))
    catalog = {item: [asin, titles[asin], train_counts[item]] for item, asin in asins.items() if asin in titles}
    eligible = sorted(catalog)
    cases = []
    for user, (stamp, target) in targets.items():
        history = sorted(histories[user])
        seen = {item for _, item in history}
        if not history or target in seen or target not in catalog or not seen <= catalog.keys():
            continue
        request_id = f'toys-validation-{user}-{stamp}-{target}'
        cases.append((digest([CONFIG['seed'], request_id]), user, stamp, target, history, request_id))
    cases.sort()
    if len(cases) < skip + count:
        raise ValueError(f'Only {len(cases)} eligible cases from {len(targets)} users and {len(catalog)} titled items')
    requests = []
    for _, user, stamp, target, history, request_id in cases[skip:skip + count]:
        past = {item for _, item in history}
        pools = {}
        for size in CONFIG['pool_sizes']:
            rng = np.random.default_rng(int(digest([CONFIG['seed'], request_id, size])[:16], 16))
            if len(catalog.keys() - past) < size:
                raise ValueError(f'Insufficient eligible items for {request_id}')
            members = {target}
            while len(members) < size:
                item = eligible[int(rng.integers(len(eligible)))]
                if item not in past:
                    members.add(item)
            pools[f'pool{size}_uniform'] = rng.permutation(sorted(members)).tolist()
        requests.append(dict(request_id=request_id, user_idx=user, target=target, target_ms=stamp,
                             history=history, history_size=len(history),
                             segment='sparse' if len(history) <= 4 else '5_plus', pools=pools))
    manifest = dict(config=CONFIG, artifact_sha256=mapping, bundle_producer_sha=source['git_commit'],
                    catalog_sha256=digest(catalog), catalog_policy='Toys train-observed with a nonempty title',
                    metadata_policy='Snapshot title only, plus train-derived interaction count for popularity',
                    history_policy='Toys train interactions, earliest validation event per deterministically thinned user; drop repeats',
                    negative_policy='Uniform distinct train-observed titled Toys IDs excluding history and target',
                    segment_policy='Toys train event count, sparse <= 4', requests=requests,
                    resources=dict(train_rows=sum(train_counts.values()), train_users=len(lengths),
                                   train_items=len(asins), catalog_items=len(catalog),
                                   dense_cosine_two_float32_bytes=8 * len(catalog)**2,
                                   train_ordered_pair_upper_bound=ordered_pairs))
    if skip or count != CONFIG['pilot_size']:
        manifest['cohort_selection'] = dict(skip=skip, count=count)
    return manifest, catalog



