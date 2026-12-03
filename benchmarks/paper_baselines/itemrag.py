"""Adapt ItemRAG's data and evaluator boundaries while calling pinned upstream code."""

import importlib.util
import pickle
import subprocess
import sys

from .contract import CONFIG, digest
from .upstream import verify_checkout


def write_fit_pickle(work, histories, titles):
    # The original step 2 removes one final item. Append a copy of the last
    # training item so the original slice consumes only that copy.
    fit = {user: [*items, items[-1]] for user, items in sorted(histories.items()) if items}
    if any(item not in titles for items in fit.values() for item in items):
        raise ValueError('Fit interaction has no catalog title')
    path = work / 'dataset' / 'toys_games_full.pickle'
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('wb') as stream:
        pickle.dump((fit, dict(sorted(titles.items()))), stream)
    return path


def official_step2(checkout, work, neighbors_limit=50):
    verify_checkout(checkout, 'itemrag')
    script = (checkout / 'step2_do_retrieval.py').resolve()
    bootstrap = 'import numpy as np, runpy, sys; np.random.seed(int(sys.argv.pop(1))); runpy.run_path(sys.argv.pop(1), run_name="__main__")'
    subprocess.run([sys.executable, '-c', bootstrap, str(CONFIG['seed']), str(script), '--data', 'toys_games',
                    '--K', str(neighbors_limit)], cwd=work, check=True)
    # Consume only the output of the subprocess we just ran in this work directory.
    return pickle.loads((work / 'dataset' / 'toys_games_final_retrieval_set.pickle').read_bytes())


def load_module(checkout, name):
    verify_checkout(checkout, 'itemrag')
    spec = importlib.util.spec_from_file_location(name, checkout / f'{name}.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def ranking_prompt(upstream, history, pool, titles, summaries):
    generator = upstream.zeroshot_ranking_data_generator({}, titles)
    return generator.get_detached_prompt(history[-10:], None, pool, titles, summaries)


def map_ranking(response, pool):
    positions = [int(value.strip()) for value in response.strip().strip('<>').split(',')]
    if sorted(positions) != list(range(1, len(pool) + 1)):
        raise ValueError('ItemRAG did not return a full candidate permutation')
    return [pool[index - 1] for index in positions]


def summary_job(upstream, item, neighbors, titles, catalog_hash, train_hash):
    prompt = upstream.SummaryPrompt(item, neighbors, titles)
    provenance = dict(item=item, upstream=CONFIG['upstream']['itemrag'], train_hash=train_hash,
                      catalog_hash=catalog_hash, neighbors_hash=digest([int(neighbor) for neighbor in neighbors]), prompt_hash=digest(prompt),
                      embedding_revision=CONFIG['embedding_revision'], seed=CONFIG['seed'], model='gpt-4.1-nano')
    return dict(prompt=prompt, provenance=provenance, cache_key=digest(provenance))


def official_step1(checkout, work, *, device, memory_budget_bytes, catalog_size):
    """Run the original dense script with the model download pinned at construction."""
    verify_checkout(checkout, 'itemrag')
    if 8 * catalog_size**2 > memory_budget_bytes:
        raise ValueError('Official dense cosine matrices exceed the configured memory budget')
    script = (checkout / 'step1_get_similar_title_items.py').resolve()
    bootstrap = '''
import runpy
import sys
import sentence_transformers
revision, expected_model, script = sys.argv[1:4]
del sys.argv[1:4]
original = sentence_transformers.SentenceTransformer
def pinned(model, **kwargs):
    if model != expected_model:
        raise ValueError(f'Unexpected encoder: {model}')
    return original(model, revision=revision, **kwargs)
sentence_transformers.SentenceTransformer = pinned
runpy.run_path(script, run_name='__main__')
'''
    subprocess.run([sys.executable, '-c', bootstrap, CONFIG['embedding_revision'], CONFIG['embedding_model'],
                    str(script), '--data', 'toys_games', '--device', device], cwd=work, check=True)



def export_temporal_fit(work, resource, manifest, catalog):
    """Export all eligible training histories independently of the evaluated cohort."""
    from collections import defaultdict
    from .contract import file_digest, toy_batches

    config = manifest['config']
    train = resource / 'splits' / config['bundle'] / 'train.parquet'
    if file_digest(train) != manifest['artifact_sha256']['train.parquet']:
        raise ValueError('Train artifact hash differs from the contract')
    histories = defaultdict(list)
    excluded = 0
    for users, items, timestamps in toy_batches(train, ['user_idx', 'item_idx', 'timestamp']):
        for user, item, stamp in zip(users.tolist(), items.tolist(), timestamps.tolist()):
            if stamp > config['train_end_ms']:
                raise ValueError('Train row exceeds cutoff')
            if item in catalog:
                histories[user].append((stamp, item))
            else:
                excluded += 1
    for user, events in histories.items():
        events.sort()
        histories[user] = [item for _, item in events]
    path = write_fit_pickle(work, histories, {item: row[1] for item, row in catalog.items()})
    return dict(path=str(path), users=len(histories), excluded_missing_catalog_rows=excluded)
