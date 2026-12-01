"""Compare blockwise search to the pinned Step 1 on identical cached vectors."""

import argparse
import json
import pickle
import runpy
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

import numpy as np
import torch

from .contract import CONFIG, file_digest
from .itemrag_semantic import exact_topk
from .upstream import verify_checkout


def compare(checkout, artifact, count, device='cpu'):
    import sentence_transformers

    verify_checkout(checkout, 'itemrag')
    if not 5 < count <= 512:
        raise ValueError('Dense upstream parity is limited to a fixture of at most 512 items')
    with np.load(artifact) as data:
        ids = data['item_ids'][:count]
        vectors = torch.from_numpy(data['vectors'][:count]).to(device)
    if len(ids) != count:
        raise ValueError('Fixture has fewer items than requested')

    class CachedEncoder:
        def __init__(self, name, *, trust_remote_code):
            if name != CONFIG['embedding_model'] or not trust_remote_code:
                raise ValueError('Upstream encoder contract changed')

        def to(self, device):
            return self

        def encode(self, titles, **kwargs):
            if list(titles) != ids.astype(str).tolist() or not kwargs['normalize_embeddings']:
                raise ValueError('Fixture item order or upstream normalization contract changed')
            return list(vectors)

    script = (checkout / 'step1_get_similar_title_items.py').resolve()
    # The original script has relative input/output paths. Scope cwd and argv to the fixture.
    import os
    prior = Path.cwd()
    with tempfile.TemporaryDirectory() as tmp:
        try:
            os.chdir(tmp)
            dataset = Path('dataset')
            dataset.mkdir()
            (dataset / 'toys_games_full.pickle').write_bytes(pickle.dumps(({}, dict(zip(ids.tolist(), ids.astype(str))))))
            with patch.object(sentence_transformers, 'SentenceTransformer', CachedEncoder), patch.object(
                    sys, 'argv', [str(script), '--data', 'toys_games', '--device', device]):
                runpy.run_path(str(script), run_name='__main__')
            upstream = pickle.loads((dataset / 'toys_games_semantic_similars.pickle').read_bytes())
        finally:
            os.chdir(prior)
    expected = np.stack([upstream[item] for item in ids])
    actual = ids[exact_topk(vectors, np.arange(count), block_rows=16)]
    # Compare scores for differing IDs, since floating-point reductions and ties can affect membership.
    row_by_id = {int(item): i for i, item in enumerate(ids)}
    actual_rows = np.array([[row_by_id[i] for i in row] for row in actual])
    expected_rows = np.array([[row_by_id[i] for i in row] for row in expected])
    actual_scores = (vectors[:, None, :] * vectors[actual_rows]).sum(dim=-1)
    expected_scores = (vectors[:, None, :] * vectors[expected_rows]).sum(dim=-1)
    return dict(upstream=CONFIG['upstream']['itemrag'], embedding_sha256=file_digest(artifact), count=count,
                ordered_identical_rows=int(np.all(actual == expected, axis=1).sum()),
                mean_overlap_at_5=float(np.mean([len(set(a) & set(b)) / 5 for a, b in zip(actual, expected)])),
                max_absolute_score_delta=float((actual_scores - expected_scores).abs().max()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('checkout', type=Path)
    parser.add_argument('artifact', type=Path)
    parser.add_argument('--count', type=int, default=256)
    parser.add_argument('--device', choices=['cpu','cuda'], default='cpu')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    torch.set_float32_matmul_precision('highest')
    report = compare(args.checkout, args.artifact, args.count, args.device)
    output = args.output or args.artifact.parent / 'parity_report.json'
    with output.open('x' if args.output else 'w', encoding='utf-8') as stream:
        json.dump(report, stream, indent=2)
    if report['max_absolute_score_delta'] > 1e-5:
        raise SystemExit('Dense and blockwise top-k scores diverged')
    print(json.dumps(report))


if __name__ == '__main__':
    main()
