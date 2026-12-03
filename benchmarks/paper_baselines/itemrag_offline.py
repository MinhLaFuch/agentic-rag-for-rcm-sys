"""Validate train-only ItemRAG retrieval and count offline prompt tokens."""

import argparse
import json
import time
from pathlib import Path

import numpy as np
import tiktoken
from scipy import sparse

from .contract import CONFIG, digest, file_digest
from .evaluator import validate
from .itemrag import load_module, ranking_prompt, summary_job
from .itemrag_train import load_contract, peak_rss_bytes, retrieve


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('contract', type=Path)
    parser.add_argument('artifacts', type=Path)
    parser.add_argument('checkout', type=Path)
    parser.add_argument('--semantic', type=Path)
    parser.add_argument('--step2-replay', type=Path)
    parser.add_argument('--summaries', type=Path, help='JSON object of previously generated raw summaries keyed by stable item ID')
    parser.add_argument('--output', type=Path, help='Report file, defaults to the train artifact directory')
    parser.add_argument('--title-fixture', action='store_true', help='Allow character-ngram vectors for an offline diagnostic')
    args = parser.parse_args()
    start = time.perf_counter()
    manifest, catalog = load_contract(args.contract)
    validate(manifest, catalog, 'pool10_uniform')
    report = json.loads((args.artifacts / 'train_report.json').read_text())
    if (report['catalog_sha256'] != manifest['catalog_sha256']
            or report['upstream'] != CONFIG['upstream']['itemrag']
            or report['cutoff_ms'] != CONFIG['train_end_ms']
            or report['train_sha256'] != manifest['artifact_sha256']['train.parquet']
            or report['mapping_sha256'] != manifest['artifact_sha256']['item2id.json']):
        raise ValueError('Train artifacts do not belong to this contract')
    for name, expected in report['sha256'].items():
        if file_digest(args.artifacts / name) != expected:
            raise ValueError(f'Artifact digest mismatch: {name}')
    with np.load(args.artifacts / 'train_events.npz') as events:
        item_ids = events['item_ids']
        user_ids, offsets = events['user_ids'], events['offsets']
        timestamps, item_positions = events['timestamps'], events['item_positions']
        if timestamps.max() > CONFIG['train_end_ms'] or item_ids.tolist() != sorted(catalog):
            raise ValueError('Invalid train cutoff or ID mapping')
        for case in manifest['requests']:
            user = np.searchsorted(user_ids, case['user_idx'])
            if user == len(user_ids) or user_ids[user] != case['user_idx']:
                raise ValueError('Validation user absent from train')
            span = slice(offsets[user], offsets[user + 1])
            history = list(zip(timestamps[span], item_ids[item_positions[span]]))
            if history != [tuple(event) for event in case['history']] or any(i == case['target'] for _, i in history):
                raise ValueError('History mismatch or held-out target in user profile')
    pools = 'pool10_uniform'
    query_ids = sorted({item for case in manifest['requests'] for item in
                        [*case['pools'][pools], *(i for _, i in case['history'][-10:])]})
    query_positions = np.searchsorted(item_ids, query_ids)
    graph = sparse.load_npz(args.artifacts / 'co_purchase.npz')
    if graph.shape != (len(item_ids), len(item_ids)):
        raise ValueError('Graph shape differs from ID mapping')
    semantic = {}
    semantic_hash = None
    semantic_catalog_size = 0
    if args.title_fixture and not args.semantic:
        parser.error('--title-fixture requires --semantic')
    if args.semantic:
        semantic_hash = file_digest(args.semantic)
        provenance = json.loads((args.semantic.parent / 'semantic_report.json').read_text())
        encoder_valid = provenance['embedding_revision'] == CONFIG['embedding_revision']
        if args.title_fixture:
            encoder_valid = provenance['encoder'] == 'character-ngram fixture'
        if (provenance['catalog_sha256'] != manifest['catalog_sha256']
                or not encoder_valid or semantic_hash not in provenance['semantic_sha256'].values()):
            raise ValueError('Semantic artifact provenance mismatch')
        with np.load(args.semantic) as artifact:
            semantic_ids = artifact['item_ids'].tolist()
            semantic_catalog_size = len(semantic_ids)
            query_keys = artifact['query_ids'].tolist() if 'query_ids' in artifact else semantic_ids
            semantic = dict(zip(query_keys, artifact['neighbors'].tolist(), strict=True))
        if not set(query_ids) <= semantic.keys() or len(semantic) != len(query_keys) or len(set(semantic_ids)) != semantic_catalog_size:
            raise ValueError('Semantic artifact omits queries or repeats IDs')
        semantic_universe = set(semantic_ids)
        if not semantic_universe <= catalog.keys():
            raise ValueError('Semantic universe contains ineligible IDs')
        for item, neighbors in semantic.items():
            if item not in semantic_universe or len(set(neighbors)) != 5 or item in neighbors or not set(neighbors) <= semantic_universe:
                raise ValueError('Invalid semantic neighbors')
    replay = None
    if args.step2_replay:
        if not args.semantic or semantic_catalog_size != len(item_ids):
            raise ValueError('Step 2 replay requires full-catalog semantic results')
        replay = json.loads(args.step2_replay.read_text())
        if (provenance['files'].get(args.step2_replay.name) != file_digest(args.step2_replay)
                or replay['semantic_sha256'] != semantic_hash
                or replay['seed'] != CONFIG['seed']
                or replay['catalog_sha256'] != manifest['catalog_sha256']
                or replay['catalog_queries_replayed'] != len(item_ids)
                or replay['graph_sha256'] != report['sha256']['co_purchase.npz']
                or set(replay['neighbors']) != {str(item) for item in query_ids}):
            raise ValueError('Step 2 replay provenance differs from the full-catalog run')
    summaries = dict.fromkeys(query_ids, '')
    if args.summaries:
        supplied = json.loads(args.summaries.read_text(encoding='utf-8-sig'))
        if not {str(item) for item in query_ids} <= supplied.keys() or any(
                not isinstance(supplied[str(item)], str) or not supplied[str(item)].strip() for item in query_ids):
            raise ValueError('A nonempty raw summary is required for each pilot item')
        summaries = {item: 'Co-purchased items include: ' + supplied[str(item)] for item in query_ids}
    summary = load_module(args.checkout, 'step3_generate_summary')
    ranking = load_module(args.checkout, 'evaluation')
    encoding = tiktoken.get_encoding('o200k_base')
    titles = {item: data[1] for item, data in catalog.items()}
    rng = np.random.RandomState(CONFIG['seed'])
    neighbors_by_id = {}
    summary_tokens = []
    for item, pos in zip(query_ids, query_positions):
        seeds = np.searchsorted(item_ids, semantic.get(item, [])).tolist()
        neighbors = replay['neighbors'][str(item)] if replay else item_ids[retrieve(graph, pos, seeds, rng)].tolist()
        if item in neighbors or len(set(neighbors)) != len(neighbors) or len(neighbors) > 50 or not set(neighbors) <= catalog.keys():
            raise ValueError('Invalid co-purchase output')
        neighbors_by_id[item] = neighbors
        job = summary_job(summary, item, neighbors, titles, report['catalog_sha256'], report['train_sha256'])
        summary_tokens.append(len(encoding.encode(job['prompt'], disallowed_special=())))
    # Measure the true ranking template with empty summaries, since LLM outputs do not exist yet.
    ranking_tokens = []
    populated_tokens = []
    empty = dict.fromkeys(query_ids, '')
    history_items = 0
    for case in manifest['requests']:
        history = [item for _, item in case['history'][-10:]]
        history_items += len(history)
        prompt = ranking_prompt(ranking, history, case['pools'][pools], titles, empty)
        ranking_tokens.append(len(encoding.encode(prompt, disallowed_special=())))
        if args.summaries:
            populated = ranking_prompt(ranking, history, case['pools'][pools], titles, summaries)
            populated_tokens.append(len(encoding.encode(populated, disallowed_special=())))
    variant = 'direct_full_train'
    if args.title_fixture:
        variant = 'title_fixture_full_train'
    elif semantic:
        variant = 'semantic_full_train' if semantic_catalog_size == len(item_ids) else 'semantic_subset_full_train'
    result = dict(variant=variant,
                  semantic_sha256=semantic_hash, semantic_catalog_items=semantic_catalog_size,
                  manifest_sha256=digest(manifest), train_artifacts=report['sha256'],
                  co_purchase_catalog_items=len(item_ids), requests=len(ranking_tokens), query_items=len(query_ids),
                  retrieved_sha256=digest(neighbors_by_id), empty_retrievals=sum(not n for n in neighbors_by_id.values()),
                  summary_calls=len(summary_tokens), summary_prompt_tokens=sum(summary_tokens),
                  longest_summary_prompt_tokens=max(summary_tokens), ranking_calls=len(ranking_tokens),
                  ranking_base_prompt_tokens=sum(ranking_tokens), ranking_summary_insertions=history_items + 10 * len(ranking_tokens),
                  elapsed_seconds=time.perf_counter() - start, peak_working_set_bytes=peak_rss_bytes())
    summary_output = len(summary_tokens) * 128
    ranking_output = len(ranking_tokens) * 64
    insertions = result['ranking_summary_insertions']
    ranking_input = sum(populated_tokens) if args.summaries else sum(ranking_tokens) + insertions * 132
    result['step2_catalog_replay'] = replay is not None
    result['budget_estimate'] = dict(summary_model='gpt-4.1-nano', ranking_model='gpt-4.1-mini',
        summary_input_tokens=sum(summary_tokens), summary_output_tokens=summary_output,
        ranking_input_tokens=ranking_input, ranking_output_tokens=ranking_output,
        ranking_includes_actual_summaries=args.summaries is not None,
        summaries_sha256=file_digest(args.summaries) if args.summaries else None,
        cold_cache_no_retries=True, summary_input_usd_per_million=0.10, summary_output_usd_per_million=0.40,
        ranking_input_usd_per_million=0.40, ranking_output_usd_per_million=1.60,
        pricing_reference='https://openai.com/index/gpt-4-1/', pricing_reference_checked='2026-11-30',
        estimated_usd=(sum(summary_tokens)*0.10 + summary_output*0.40 + ranking_input*0.40 + ranking_output*1.60)/1e6)
    output = args.output or args.artifacts / f"{result['variant']}_report.json"
    with output.open('x', encoding='utf-8') if args.output else output.open('w', encoding='utf-8') as stream:
        json.dump(result, stream, indent=2)
    print(json.dumps(result))


if __name__ == '__main__':
    main()
