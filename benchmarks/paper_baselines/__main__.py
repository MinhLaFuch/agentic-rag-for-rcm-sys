"""Offline entry point for the Toys validation pilot."""

import argparse
import gzip
import json
import time
from pathlib import Path

from .contract import CONFIG, build, digest
from .evaluator import evaluate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['prepare', 'pilot', 'score', 'export-gallery', 'probe-interecagent', 'export-itemrag-fit'])
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--resource', type=Path, default=Path('resource'))
    parser.add_argument('--predictions', type=Path)
    parser.add_argument('--protocol')
    parser.add_argument('--checkout', type=Path)
    parser.add_argument('--upstream-python', type=Path)
    parser.add_argument('--requests-count', type=int)
    parser.add_argument('--skip', type=int, default=0)
    args = parser.parse_args()
    if args.action != 'prepare' and (args.requests_count is not None or args.skip):
        parser.error('--requests-count and --skip are only for prepare')
    start = time.perf_counter()
    args.output.mkdir(parents=True, exist_ok=True)
    manifest_path = args.output / 'manifest.json'
    catalog_path = args.output / 'catalog.json.gz'
    if args.action == 'probe-interecagent':
        from .interecagent import startup_probe
        if not args.checkout or not args.upstream_python:
            parser.error('probe-interecagent requires --checkout and --upstream-python')
        result = startup_probe(args.checkout, args.upstream_python)
        (args.output / 'interecagent-startup.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
        print(f"upstream_exit_code={result['exit_code']}")
        raise SystemExit(result['exit_code'])
    if args.action == 'prepare':
        manifest, catalog = build(args.resource, requests_count=args.requests_count, skip=args.skip)
        with gzip.open(catalog_path, 'wt', encoding='utf-8') as stream:
            json.dump(catalog, stream)
        manifest_path.write_text(json.dumps(manifest, indent=2), encoding='utf-8')
        print(json.dumps(manifest['resources']))
    else:
        manifest = json.loads(manifest_path.read_text(encoding='utf-8'))
        with gzip.open(catalog_path, 'rt', encoding='utf-8') as stream:
            catalog = {int(key): value for key, value in json.load(stream).items()}
        if digest(catalog) != manifest['catalog_sha256']:
            raise ValueError('Catalog hash mismatch')
        if args.action == 'export-itemrag-fit':
            from .itemrag import export_temporal_fit
            print(json.dumps(export_temporal_fit(args.output / 'itemrag-fit', args.resource, manifest, catalog)))
            return
        if args.action == 'export-gallery':
            from .interecagent import export_gallery
            export_gallery(catalog, args.output / 'interecagent-gallery')
            return
        if args.action == 'score':
            if not args.predictions or not args.protocol:
                parser.error('score requires --protocol and --predictions')
            predictions = json.loads(args.predictions.read_text(encoding='utf-8'))
            print(json.dumps(evaluate(manifest, catalog, args.protocol, predictions)))
            return
        report = {}
        for size in CONFIG['pool_sizes']:
            protocol = f'pool{size}_uniform'
            predictions = []
            for case in manifest['requests']:
                pool = case['pools'][protocol]
                ranking = sorted(pool, key=lambda item: -catalog[item][2])
                predictions.append(dict(request_id=case['request_id'], pool=pool, ranking=ranking))
            report[protocol] = evaluate(manifest, catalog, protocol, predictions)
        result = dict(method='independent_train_popularity', manifest_hash=digest(manifest), protocols=report)
        (args.output / 'pilot.json').write_text(json.dumps(result, indent=2), encoding='utf-8')
        print(json.dumps(result))
    print(f'elapsed_seconds={time.perf_counter() - start:.3f}')


if __name__ == '__main__':
    main()
