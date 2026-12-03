"""Replay upstream ItemRAG ranking on the authors' released Toys summaries."""

import argparse
import hashlib
import json
import os
import pickle
from pathlib import Path
from zipfile import ZipFile

import numpy as np
from filelock import FileLock

from .contract import CONFIG, file_digest
from .itemrag import load_module
from .itemrag_pilot import cached_completion

RELEASE_SHA256 = '515f48d3e8d4e019ca75f9d7b7579ba6bf1a3e0b46142ff438f0e56b7562cebb'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', required=True, type=Path)
    parser.add_argument('--checkout', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--model', default='gpt-4.1-mini')
    parser.add_argument('--base-url', default=os.getenv('OPENAI_BASE_URL'))
    parser.add_argument('--api-format', default='chat', choices=['chat', 'responses'])
    parser.add_argument('--limit', type=int, default=128)
    parser.add_argument('--runs', type=int, default=3)
    parser.add_argument('--live', action='store_true')
    args = parser.parse_args()
    if args.limit < 16 or args.runs < 1:
        parser.error('Use a positive run count and an output limit of at least 16 tokens')
    if file_digest(args.archive) != RELEASE_SHA256:
        raise ValueError('Archive checksum differs from the pinned author release')
    upstream = load_module(args.checkout, 'evaluation')
    with ZipFile(args.archive) as archive:
        histories, titles = pickle.loads(archive.read('toys_games_full.pickle'))
        summaries = pickle.loads(archive.read('toys_games_item2item_itemrag.pickle'))
    if len(histories) != 19026 or len(titles) != 14718 or summaries.keys() != titles.keys():
        raise ValueError('Unexpected author dataset or summary coverage')
    # The pinned evaluator processes the first 1,000 users of the serialized release.
    first_users = dict(list(histories.items())[:1000])
    generator = upstream.zeroshot_ranking_data_generator(histories, titles)
    generator.user_history = first_users  # Keep the released negative-sampling universe.
    prompts = generator.get_test_datasets_copurchase(summaries)
    provenance = dict(archive_sha256=RELEASE_SHA256, upstream=CONFIG['upstream']['itemrag'],
                      users=len(histories), catalog=len(titles), requests=len(prompts),
                      prompt_sha256=hashlib.sha256(json.dumps(prompts).encode()).hexdigest(),
                      model=args.model, api_format=args.api_format, output_limit=args.limit,
                      runs=args.runs, labels='upstream fixed target position 1')
    print(json.dumps(provenance), flush=True)
    if not args.live:
        return
    if not os.getenv('OPENAI_API_KEY'):
        parser.error('Set OPENAI_API_KEY before using --live')
    from openai import OpenAI

    args.output.mkdir(parents=True, exist_ok=True)
    endpoint = hashlib.sha256(args.base_url.encode()).hexdigest() if args.base_url else None
    run_metrics = []
    with FileLock(str(args.output / 'run.lock'), timeout=0), OpenAI(base_url=args.base_url, max_retries=0, timeout=90) as client:
        for run in range(args.runs):
            cache = args.output / f'run-{run + 1}'
            cache.mkdir(exist_ok=True)
            scores = dict.fromkeys(upstream.evaluate_ranking([], 1), 0.0)
            invalid = 0
            for index, prompt in enumerate(prompts):
                response = cached_completion(client, cache, args.model, prompt, args.limit,
                                             [provenance['prompt_sha256'], run, index], api_format=args.api_format,
                                             endpoint_id=endpoint)
                try:
                    ranking = [int(position.strip()) for position in response.strip('<>').split(',')]
                except ValueError:
                    invalid += 1
                    continue
                for key, value in upstream.evaluate_ranking(ranking, 1).items():
                    scores[key] += value
            metrics = {key: val / len(prompts) for key, val in scores.items()}
            run_metrics.append(dict(metrics=metrics, unparseable=invalid))
            print(json.dumps(dict(run=run + 1, metrics=metrics, unparseable=invalid)), flush=True)
        means = {key: float(np.mean([run['metrics'][key] for run in run_metrics])) for key in scores}
        (args.output / 'metrics.json').write_text(json.dumps(dict(provenance=provenance, runs=run_metrics,
                                                                 mean=means), indent=2), encoding='utf-8')


if __name__ == '__main__':
    main()
