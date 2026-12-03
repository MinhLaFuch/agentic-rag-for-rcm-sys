import json
import os
import pickle
from pathlib import Path

import pytest

from benchmarks.paper_baselines.evaluator import evaluate
from benchmarks.paper_baselines.interecagent import export_gallery
from benchmarks.paper_baselines.itemrag import (
    load_module, map_ranking, official_step2, ranking_prompt, summary_job, write_fit_pickle,
)


def test_contract_scoring_and_denominator():
    case = dict(request_id='case', target=3, target_ms=8, history=[[1, 7]],
                pools={'pool5_uniform': [2, 3, 4, 5, 6]})
    manifest = dict(config=dict(train_end_ms=5, validation_end_ms=10, pool_sizes=[5]), requests=[case])
    catalog = dict.fromkeys(range(2, 7))
    prediction = dict(request_id='case', pool=[2, 3, 4, 5, 6], ranking=[2, 3, 4, 5, 6])
    result = evaluate(manifest, catalog, 'pool5_uniform', [prediction])
    assert result['metrics']['MRR'] == 0.5
    assert 'HR@5' not in result['metrics']
    assert evaluate(manifest, catalog, 'pool5_uniform', [])['metrics']['MRR'] == 0.0
    assert evaluate(manifest, catalog, 'pool5_uniform', [dict(prediction, ranking=[2])])['errors'] == {'case': 'missing_target'}
    with pytest.raises(ValueError, match='Pool mismatch'):
        evaluate(manifest, catalog, 'pool5_uniform', [dict(prediction, pool=[3, 2, 4, 5, 6])])
    case['pools']['pool5_uniform'] = [2, 3, 3, 5, 6]
    with pytest.raises(ValueError, match='Invalid pool'):
        evaluate(manifest, catalog, 'pool5_uniform', [])


def test_fit_adapter_and_output_mapping(tmp_path):
    source = write_fit_pickle(tmp_path, {9: [10, 20]}, {10: 'A', 20: 'B', 30: 'Candidate'})
    assert pickle.loads(source.read_bytes())[0] == {9: [10, 20, 20]}
    assert map_ranking('<2, 1, 3>', [30, 20, 10]) == [20, 30, 10]
    with pytest.raises(ValueError):
        map_ranking('<1, 1, 3>', [30, 20, 10])


def test_gallery_crosswalk_has_padding_reserved(tmp_path):
    assert export_gallery({12: ['A', 'title A', 4], 2: ['B', 'title B', 1]}, tmp_path) == {2: 1, 12: 2}
    assert json.loads((tmp_path / 'id_crosswalk.json').read_text()) == {'2': 1, '12': 2}


@pytest.mark.skipif(not os.environ.get('BENCHMARK_ITEMRAG_CHECKOUT'), reason='Requires pinned external checkout')
def test_official_step2_weighted_sampling_and_prompts(tmp_path):
    checkout = Path(os.environ['BENCHMARK_ITEMRAG_CHECKOUT'])
    titles = {i: f'Product {i}' for i in range(1, 8)}
    write_fit_pickle(tmp_path, {1: [1, 2], 2: [1, 2], 3: [1, 3], 4: [4, 5], 5: [1, 6]}, titles)
    neighbors = {item: [4] if item == 1 else [] for item in titles}
    (tmp_path / 'dataset/toys_games_semantic_similars.pickle').write_bytes(pickle.dumps(neighbors))
    full = official_step2(checkout, tmp_path)
    assert set(full[1]) == {2, 3, 5, 6}
    sampled = official_step2(checkout, tmp_path, neighbors_limit=2)
    assert list(sampled[1]) == [2, 5]  # Candidate order [2, 3, 6, 5], probabilities 2:1:1:1.
    assert all(7 not in items for items in sampled.values())
    summary = load_module(checkout, 'step3_generate_summary')
    job = summary_job(summary, 1, sampled[1], titles, 'catalog', 'train')
    assert job['provenance']['prompt_hash']
    assert summary_job(summary, 1, sampled[1], titles, 'catalog', 'different-train')['cache_key'] != job['cache_key']
    from benchmarks.paper_baselines.itemrag_train import pair_counts, retrieve
    import numpy as np
    histories = [[1, 2], [1, 2], [1, 3], [4, 5], [1, 6]]
    _, graph = pair_counts(np.concatenate(histories), np.arange(0, 11, 2), 8)
    assert retrieve(graph, 1, [4], np.random.RandomState(42), limit=2) == list(sampled[1])
    ranking = load_module(checkout, 'evaluation')
    prompt = ranking_prompt(ranking, [1, 2], [3, 7, 6], titles, dict.fromkeys(titles, 'fixture'))
    history_section = prompt.split('*Input 2)*')[0]
    assert 'Product 7' not in history_section
    assert '<Item 2>: <Product 7>' in prompt
    assert map_ranking('<2, 3, 1>', [3, 7, 6]) == [7, 6, 3]



def test_itemrag_wire_padding_does_not_enter_train_statistics(tmp_path):
    import itertools
    import numpy as np
    from benchmarks.paper_baselines.itemrag_train import pair_counts, retrieve

    histories = {1: [0, 1, 1], 2: [2, 1, 3], 3: [0]}
    source = write_fit_pickle(tmp_path, histories, dict.fromkeys(range(5), 'title'))
    wire, _ = pickle.loads(source.read_bytes())
    assert sum(map(len, wire.values())) == sum(map(len, histories.values())) + len(histories)
    prefixes = [seq[:-1] for seq in wire.values()]
    assert prefixes == list(histories.values())
    offsets = np.r_[0, np.cumsum(list(map(len, prefixes)))]
    popularity, graph = pair_counts(np.concatenate(prefixes), offsets, 5)
    assert popularity.tolist() == [2, 3, 1, 1, 0]
    expected = np.zeros((5, 5), dtype=int)
    for history in histories.values():
        for a, b in itertools.permutations(history, 2):
            expected[a, b] += 1
    np.testing.assert_array_equal(graph.toarray(), expected)
    assert graph[1, 1] == 2
    assert retrieve(graph, 0, [1], np.random.RandomState(42)) == [1, 2, 3]
    assert not retrieve(graph, 4, [], np.random.RandomState(42))


def test_exact_blockwise_matches_dense_and_excludes_self():
    import numpy as np
    import torch
    from benchmarks.paper_baselines.itemrag_semantic import exact_topk

    vectors = torch.nn.functional.normalize(torch.randn(119, 21, generator=torch.Generator().manual_seed(42)))
    queries = [5, 20, 3, 47, 1]
    scores = (vectors @ vectors.T).fill_diagonal_(-torch.inf)
    expected = scores[queries].topk(5).indices.numpy()
    np.testing.assert_array_equal(exact_topk(vectors, queries, block_rows=2), expected)
    assert all(query not in row for query, row in zip(queries, expected))


def test_training_export_uses_only_train_and_preserves_provenance(tmp_path):
    import gzip
    import numpy as np
    import pyarrow as pa
    import pyarrow.parquet as pq
    from benchmarks.paper_baselines.contract import CONFIG, digest, file_digest
    from benchmarks.paper_baselines.itemrag_train import build_train

    train = tmp_path / 'splits' / CONFIG['bundle'] / 'train.parquet'
    train.parent.mkdir(parents=True)
    columns = dict(domain=[CONFIG['domain']] * 4 + ['Other'], user_idx=[10, 10, 10, 10, 20],
                   item_idx=[7, 7, 8, 9, 8], timestamp=[1, 2, 3, 4, 5],
                   original_item_id=['A', 'A', 'B', 'No title', 'B'])
    pq.write_table(pa.table(columns), train)
    validation = pa.table(dict(columns, item_idx=[8] * 5))
    pq.write_table(validation, train.with_name('validation.parquet'))
    catalog = {7: ['A', 'Title A', 2], 8: ['B', 'Title B', 1]}
    manifest = dict(config=CONFIG, catalog_sha256=digest(catalog), artifact_sha256={
        'train.parquet': file_digest(train), 'item2id.json': 'fixture-map',
    })
    (tmp_path / 'manifest.json').write_text(json.dumps(manifest), encoding='utf-8')
    with gzip.open(tmp_path / 'catalog.json.gz', 'wt', encoding='utf-8') as stream:
        json.dump(catalog, stream)
    out = tmp_path / 'out'
    report = build_train(tmp_path, tmp_path, out)
    assert report['valid_rows'] == 3
    assert report['excluded_missing_catalog_rows'] == 1
    assert report['ordered_pairs'] == 6
    assert report['repeated_same_item_ordered_pairs'] == 2
    assert report['mapping_sha256'] == 'fixture-map'
    assert report['sha256']['co_purchase.npz'] == file_digest(out / 'co_purchase.npz')
    with np.load(out / 'train_events.npz') as events:
        assert events['item_ids'].tolist() == [7, 8]
        assert events['popularity'].tolist() == [2, 1]
    pq.write_table(validation, train)
    with pytest.raises(ValueError, match='Train artifact hash differs'):
        build_train(tmp_path, tmp_path, out)


@pytest.mark.skipif(not os.environ.get('BENCHMARK_ITEMRAG_CHECKOUT'), reason='Requires pinned external checkout')
def test_step2_replays_unselected_catalog_draws(tmp_path):
    import numpy as np
    from benchmarks.paper_baselines.itemrag_train import pair_counts, replay_catalog, retrieve

    checkout = Path(os.environ['BENCHMARK_ITEMRAG_CHECKOUT'])
    ids = [100 + 13 * i for i in range(70)]
    histories = [list(range(70)), list(range(0, 70, 2)), [0, 0, 5, 20]]
    semantic_rows = [[(i + 1) % 70, (i + 5) % 70] for i in range(70)]
    write_fit_pickle(tmp_path, {i: [ids[row] for row in seq] for i, seq in enumerate(histories)},
                     {item: str(item) for item in reversed(ids)})
    (tmp_path / 'dataset/toys_games_semantic_similars.pickle').write_bytes(pickle.dumps(
        {item: [ids[row] for row in neighbors] for item, neighbors in zip(ids, semantic_rows)}))
    reference = official_step2(checkout, tmp_path)
    _, graph = pair_counts(np.concatenate(histories), np.r_[0, np.cumsum(list(map(len, histories)))], len(ids))
    wanted = [0, 35, 69]
    actual = replay_catalog(graph, semantic_rows, wanted, 42)
    assert list(actual) == wanted
    for row in wanted:
        assert [ids[i] for i in actual[row]] == list(reference[ids[row]])
    subset_rng = np.random.RandomState(42)
    subset = {i: retrieve(graph, i, semantic_rows[i], subset_rng) for i in wanted}
    assert subset[0] == actual[0]
    assert subset[35] != actual[35] and subset[69] != actual[69]


def test_gpu_embedding_checkpoint_reuse_and_corruption(tmp_path):
    import numpy as np
    from benchmarks.paper_baselines.itemrag_gpu import embedding_chunk

    state = dict(batches={}, config={'revision': 'fixture'})
    vectors = np.zeros((2, 1024), dtype=np.float32)
    vectors[:, 0] = 1
    ids = np.array([17, 32])
    np.testing.assert_array_equal(embedding_chunk(tmp_path, state, 0, ids, lambda: vectors), vectors)
    resumed = json.loads((tmp_path / 'progress.json').read_text())
    np.testing.assert_array_equal(embedding_chunk(tmp_path, resumed, 0, ids, lambda: pytest.fail('Re-encoded')), vectors)
    with pytest.raises(ValueError, match='IDs differ'):
        embedding_chunk(tmp_path, resumed, 0, ids[::-1], lambda: pytest.fail('Re-encoded'))
    (tmp_path / 'batch-000000.npz').write_bytes(b'broken')
    with pytest.raises(ValueError, match='digest mismatch'):
        embedding_chunk(tmp_path, resumed, 0, ids, lambda: pytest.fail('Re-encoded'))
