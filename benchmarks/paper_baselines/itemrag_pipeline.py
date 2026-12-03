"""Launch one ItemRAG stage from a Linux notebook or a local terminal."""

import argparse
import json
import os
import platform
import subprocess
import sys
import time
import uuid
from pathlib import Path

TOKENIZER_SHA256 = '446a9538cb6c348e3516120d7c08b09f57c36495e2acfffe59a5bf8b0cfb1a2d'
TOKENIZER_CACHE_KEY = 'fb374d419588a4632f3f557e76b4b70aebbca790'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=['Preflight', 'Fixture', 'Scale', 'Scale5k', 'Scale10k', 'FullCatalog', 'Validate'])
    for name in ('contract', 'model', 'checkout', 'run-root'):
        parser.add_argument('--' + name, type=Path, required=True)
    parser.add_argument('--batch-size', type=int, default=32)
    parser.add_argument('--block-rows', type=int, default=64)
    parser.add_argument('--confirm-full-catalog', action='store_true')
    parser.add_argument('--summaries', type=Path)
    args = parser.parse_args()
    if args.stage == 'FullCatalog' and not args.confirm_full_catalog:
        parser.error('FullCatalog requires --confirm-full-catalog')
    stage_dir = args.run_root / args.stage
    stage_dir.mkdir(parents=True, exist_ok=True)
    attempt = uuid.uuid4().hex
    log_path = stage_dir / f'{attempt}.log'
    train = args.contract / 'itemrag-fit'
    env = dict(os.environ, HF_HUB_OFFLINE='1', TRANSFORMERS_OFFLINE='1', PYTHONUNBUFFERED='1',
               PYTHONIOENCODING='utf-8', CUBLAS_WORKSPACE_CONFIG=':4096:8')
    from .contract import file_digest

    start = time.perf_counter()
    status = 'failed'
    with log_path.open('x', encoding='utf-8') as log:
        def record(text):
            print(text, flush=True)
            print(text, file=log, flush=True)

        def run(module, *arguments):
            command = [sys.executable, '-m', 'benchmarks.paper_baselines.' + module, *map(str, arguments)]
            record(json.dumps(command))
            with subprocess.Popen(command, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                  text=True, encoding='utf-8', errors='replace') as process:
                for line in process.stdout:
                    record(line.rstrip('\n'))
                if process.wait():
                    raise subprocess.CalledProcessError(process.returncode, command)

        try:
            record(json.dumps(dict(stage=args.stage, platform=platform.platform(), python=sys.version,
                                   executable=sys.executable, attempt=attempt)))
            if args.stage == 'Validate':
                tokenizer = env.get('TIKTOKEN_CACHE_DIR')
                if (not tokenizer or not (Path(tokenizer) / TOKENIZER_CACHE_KEY).is_file()
                        or file_digest(Path(tokenizer) / TOKENIZER_CACHE_KEY) != TOKENIZER_SHA256):
                    raise ValueError('Set TIKTOKEN_CACHE_DIR to the local o200k_base cache')
                full = args.run_root / 'FullCatalog'
                report = json.loads((full / 'semantic_report.json').read_text(encoding='utf-8'))
                count = report['embedding_rows']
                additional = ['--summaries', args.summaries] if args.summaries else []
                run('itemrag_offline', args.contract, train, args.checkout, '--semantic', full / f'semantic_{count}.npz',
                    '--step2-replay', full / 'step2_replay.json', '--output', stage_dir / f'{attempt}.json', *additional)
            else:
                confirm = ['--confirm-full-catalog'] if args.confirm_full_catalog else []
                run('itemrag_gpu', args.stage, '--contract', args.contract, '--train', train, '--model', args.model,
                    '--checkout', args.checkout, '--output', stage_dir, '--batch-size', args.batch_size,
                    '--block-rows', args.block_rows, *confirm)
                if args.stage == 'Fixture':
                    run('itemrag_parity', args.checkout, stage_dir / 'embeddings_256.npz', '--device', 'cuda',
                        '--output', stage_dir / f'parity-{attempt}.json')
            status = 'completed'
        except Exception as error:
            record(str(error))
            print(f'Log: {log_path}', file=sys.stderr)
            raise SystemExit(1) from error
        finally:
            outputs = {}
            for name in (f'{attempt}.json', f'parity-{attempt}.json', 'semantic_report.json'):
                path = stage_dir / name
                if path.is_file():
                    outputs[name] = file_digest(path)
            (stage_dir / f'{attempt}.run.json').write_text(json.dumps(dict(stage=args.stage, status=status,
                elapsed_seconds=time.perf_counter() - start, log=log_path.name, log_sha256=file_digest(log_path),
                output_sha256=outputs),
                indent=2), encoding='utf-8')


if __name__ == '__main__':
    main()
