"""Package and verify the allowlisted ItemRAG inputs for a remote run."""

import argparse
import hashlib
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

INPUTS = ('manifest.json', 'catalog.json.gz', 'itemrag-fit/train_report.json',
          'itemrag-fit/train_events.npz', 'itemrag-fit/co_purchase.npz')
CODE = ('config.json', 'contract.py', 'evaluator.py', 'upstream.py', 'itemrag.py', 'itemrag_train.py',
        'itemrag_semantic.py', 'itemrag_gpu.py', 'itemrag_parity.py', 'itemrag_offline.py',
        'itemrag_pipeline.py', 'itemrag_transfer.py', 'itemrag-kaggle-requirements.txt')


def sha256(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def pack(contract, output):
    files = {f'contract/{name}': contract / name for name in INPUTS}
    files.update({f'benchmarks/paper_baselines/{name}': Path(__file__).with_name(name) for name in CODE})
    hashes = {name: sha256(path) for name, path in files.items()}
    with ZipFile(output, mode='x', compression=ZIP_DEFLATED, compresslevel=1) as archive:
        for name, path in files.items():
            archive.write(path, name)
        archive.writestr('transfer_sha256.json', json.dumps(hashes, indent=2))
    return hashes


def verify(root):
    hashes = json.loads((root / 'transfer_sha256.json').read_text(encoding='utf-8'))
    if set(hashes) != {f'contract/{name}' for name in INPUTS} | {f'benchmarks/paper_baselines/{name}' for name in CODE}:
        raise ValueError('Unexpected transfer manifest contents')
    for name, digest in hashes.items():
        if sha256(root / name) != digest:
            raise ValueError(f'Transfer hash mismatch: {name}')
    return hashes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='action', required=True)
    export = commands.add_parser('pack')
    export.add_argument('contract', type=Path)
    export.add_argument('output', type=Path)
    check = commands.add_parser('verify')
    check.add_argument('root', type=Path)
    args = parser.parse_args()
    if args.action == 'pack':
        pack(args.contract, args.output)
        print(json.dumps({'archive': str(args.output), 'sha256': sha256(args.output)}))
    else:
        print(json.dumps({'verified_files': len(verify(args.root))}))


if __name__ == '__main__':
    main()
