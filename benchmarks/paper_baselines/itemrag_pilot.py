"""Run ItemRAG ranking on a locked Toys validation cohort from the verified Kaggle export."""

import argparse
import hashlib
import json
import os
import tarfile
import time
from pathlib import Path
from urllib.parse import urlsplit

from filelock import FileLock

from .contract import digest, file_digest
from .evaluator import evaluate, validate
from .itemrag import load_module, map_ranking, ranking_prompt, summary_job
from .itemrag_train import load_contract

PROTOCOL = 'pool10_uniform'
SUMMARY_LIMIT = 256
RANKING_LIMIT = 64


def load_replay(archive, manifest, catalog, query_ids):
    expected = archive.with_name(archive.name + '.sha256').read_text(encoding='utf-8-sig').split()[0]
    if file_digest(archive) != expected.lower():
        raise ValueError('Kaggle archive SHA-256 mismatch')
    with tarfile.open(archive) as bundle:
        root = 'itemrag-runs/FullCatalog/'
        report = json.load(bundle.extractfile(root + 'semantic_report.json'))
        replay_bytes = bundle.extractfile(root + 'step2_replay.json').read()
    replay = json.loads(replay_bytes)
    if (report['config']['manifest'] != digest(manifest)
            or report['catalog_sha256'] != manifest['catalog_sha256']
            or report['embedding_revision'] != manifest['config']['embedding_revision']
            or report['machine']['upstream'] != manifest['config']['upstream']['itemrag']
            or replay['catalog_sha256'] != manifest['catalog_sha256']
            or replay['catalog_queries_replayed'] != len(catalog)
            or replay['seed'] != manifest['config']['seed']
            or report['files']['step2_replay.json'] != hashlib.sha256(replay_bytes).hexdigest()
            or report['semantic_sha256'][str(len(catalog))] != replay['semantic_sha256']
            or report['machine']['train_hashes']['co_purchase.npz'] != replay['graph_sha256']):
        raise ValueError('Step 2 replay provenance mismatch')
    neighbors = {int(key): values for key, values in replay['neighbors'].items()}
    if not query_ids <= neighbors.keys() or any(
        item in values or not 0 <= len(values) <= 50 or len(set(values)) != len(values)
        or not set(values) <= catalog.keys() for item, values in neighbors.items()
    ):
        raise ValueError('Invalid pilot retrieval results')
    return {item: neighbors[item] for item in query_ids}, expected.lower()


def cached_completion(client, folder, model, prompt, limit, provenance, reasoning_effort=None,
                      *, api_format='chat', endpoint_id=None):
    request_options = {'reasoning_effort': reasoning_effort} if reasoning_effort is not None else {}

    def cache_path(output_limit):
        cache_inputs = [model, prompt, output_limit, provenance]
        if request_options:
            cache_inputs.append(request_options)
        if endpoint_id is not None or api_format != 'chat':
            cache_inputs.append([endpoint_id, api_format])
        return folder / f'{digest(cache_inputs)}.json'

    path = cache_path(limit)
    if path.is_file():
        return json.loads(path.read_text(encoding='utf-8'))['text']

    # Reuse valid summaries written before the output budget was increased.
    for old_limit in (128,):
        old_path = cache_path(old_limit)
        if old_path.is_file():
            cached = json.loads(old_path.read_text(encoding='utf-8'))
            if cached.get('text', '').strip():
                return cached['text']

    limits = list(dict.fromkeys([limit, max(limit * 2, 512), max(limit * 4, 1024)]))
    last_status = 'unknown'
    for output_limit in limits:
        if api_format == 'responses':
            options = {'reasoning': {'effort': reasoning_effort}} if reasoning_effort else {}
            response = client.responses.create(
                model=model, input=prompt, max_output_tokens=output_limit, store=False, **options,
            )
            text = response.output_text or ''
            last_status = response.status
        else:
            response = client.chat.completions.create(
                model=model, max_completion_tokens=output_limit,
                messages=[{'role': 'system', 'content': ''}, {'role': 'user', 'content': prompt}],
                **request_options,
            )
            choice = response.choices[0]
            text = choice.message.content or ''
            last_status = choice.finish_reason

        if text.strip():
            saved_path = cache_path(output_limit)
            temp = saved_path.with_suffix('.tmp')
            temp.write_text(json.dumps(dict(text=text, model=response.model,
                                           finish_reason=last_status, output_limit=output_limit,
                                           usage=response.usage.model_dump() if response.usage else None)),
                            encoding='utf-8')
            temp.replace(saved_path)
            return text
        if last_status not in ('incomplete', 'length'):
            break

    raise RuntimeError(f'{model} returned no text after output limits {limits} ({last_status})')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--archive', type=Path, required=True)
    parser.add_argument('--checkout', type=Path, required=True)
    parser.add_argument('--contract', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--base-url', default=os.environ.get('OPENAI_BASE_URL'),
                        help='Provider API base URL, for example https://provider.example/v1')
    parser.add_argument('--api-format', choices=['chat', 'responses'], default='chat')
    parser.add_argument('--summary-model', default='gpt-5.6-luna')
    parser.add_argument('--ranking-model', default='gpt-5.6-luna')
    parser.add_argument('--request-limit', type=int, default=None,
                        help='Evaluate the first N requests in the locked manifest order')
    parser.add_argument('--reasoning-effort', choices=['none'], default=None,
                        help='Set none for models that support disabling reasoning')
    parser.add_argument('--live', action='store_true', help='Send prompts to the OpenAI API')
    args = parser.parse_args()
    base_url = args.base_url.rstrip('/') if args.base_url else None
    if base_url:
        url = urlsplit(base_url)
        if (url.scheme not in ('http', 'https') or not url.hostname or url.username is not None
                or url.query or url.fragment or url.path.endswith(('/responses', '/chat/completions'))):
            parser.error('Use the provider API base URL without credentials, query parameters or an endpoint suffix')
    custom_endpoint = base_url is not None and base_url != 'https://api.openai.com/v1'
    endpoint_id = digest(base_url) if custom_endpoint else None
    summary_effort = args.reasoning_effort
    ranking_effort = args.reasoning_effort
    if not custom_endpoint:
        summary_effort = summary_effort or ('none' if args.summary_model == 'gpt-5.6-luna' else None)
        ranking_effort = ranking_effort or ('none' if args.ranking_model == 'gpt-5.6-luna' else None)
    manifest, catalog = load_contract(args.contract)
    validate(manifest, catalog, PROTOCOL)
    all_cases = manifest['requests']
    cases = all_cases[:args.request_limit] if args.request_limit is not None else all_cases
    if not cases or (args.request_limit is not None and args.request_limit < 1):
        parser.error('--request-limit must be positive')
    eval_manifest = dict(manifest, requests=cases)
    query_ids = {item for case in cases for item in
                 [*case['pools'][PROTOCOL], *(i for _, i in case['history'][-10:])]}
    expected = manifest.get('cohort_selection', {}).get('count', manifest['config']['pilot_size'])
    if len(all_cases) != expected:
        raise ValueError('Manifest request count differs from its cohort selection')
    neighbors, archive_hash = load_replay(args.archive, manifest, catalog, query_ids)
    summary = load_module(args.checkout, 'step3_generate_summary')
    ranking = load_module(args.checkout, 'evaluation')
    titles = {item: row[1] for item, row in catalog.items()}
    jobs = {item: summary_job(summary, item, neighbors[item], titles, manifest['catalog_sha256'],
                              manifest['artifact_sha256']['train.parquet']) for item in sorted(query_ids)}
    print(json.dumps(dict(requests=len(cases), cohort='manifest_prefix', summary_jobs=len(jobs), ranking_jobs=len(cases),
                          archive_sha256=archive_hash, summary_model=args.summary_model,
                          ranking_model=args.ranking_model, api_format=args.api_format,
                          endpoint_id=endpoint_id, live=args.live)), flush=True)
    if not args.live:
        return
    if not os.environ.get('OPENAI_API_KEY'):
        parser.error('Set OPENAI_API_KEY before running --live')
    from openai import OpenAI

    start = time.perf_counter()
    cache = args.output / 'cache'
    cache.mkdir(parents=True, exist_ok=True)
    with FileLock(str(args.output / 'run.lock'), timeout=0), OpenAI(base_url=base_url, max_retries=0, timeout=90) as client:
        summaries = {}
        for index, (item, job) in enumerate(jobs.items(), 1):
            text = cached_completion(client, cache, args.summary_model, job['prompt'], SUMMARY_LIMIT,
                                     job['cache_key'], summary_effort, api_format=args.api_format, endpoint_id=endpoint_id)
            summaries[item] = 'Co-purchased items include: ' + text
            if index % 25 == 0 or index == len(jobs):
                print(f'Summaries {index}/{len(jobs)}', flush=True)
        predictions = []
        invalid = []
        for case in cases:
            pool = case['pools'][PROTOCOL]
            request_id = case['request_id']
            prompt = ranking_prompt(ranking, [item for _, item in case['history']], pool, titles, summaries)
            text = cached_completion(client, cache, args.ranking_model, prompt, RANKING_LIMIT, archive_hash,
                                     ranking_effort, api_format=args.api_format, endpoint_id=endpoint_id)
            try:
                predictions.append(dict(request_id=request_id, pool=pool, ranking=map_ranking(text, pool)))
            except ValueError:
                invalid.append(request_id)
        result = evaluate(eval_manifest, catalog, PROTOCOL, predictions)
        result.update(method='itemrag_exact_blockwise_replay', protocol=PROTOCOL, archive_sha256=archive_hash,
                      manifest_sha256=digest(manifest), cohort='manifest_prefix',
                      cohort_request_ids=[case['request_id'] for case in cases],
                      invalid_response_ids=invalid,
                      summary_model=args.summary_model, ranking_model=args.ranking_model,
                      summary_reasoning_effort=summary_effort, ranking_reasoning_effort=ranking_effort,
                      api_format=args.api_format, endpoint_id=endpoint_id,
                      elapsed_seconds=time.perf_counter() - start)
        (args.output / 'predictions.json').write_text(json.dumps(predictions, indent=2), encoding='utf-8')
        (args.output / 'metrics.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
        print(json.dumps(result), flush=True)


if __name__ == '__main__':
    main()
