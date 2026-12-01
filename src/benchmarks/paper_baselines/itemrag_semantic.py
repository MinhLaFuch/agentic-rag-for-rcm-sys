"""Exact row-block cosine top-k for ItemRAG's normalized title embeddings."""

import argparse
import json
import time
from pathlib import Path

import numpy as np
import torch

from .contract import CONFIG, file_digest
from .itemrag_train import load_contract, peak_rss_bytes


def exact_topk(embeddings, query_rows, k=5, block_rows=64):
    if not 0 < k < len(embeddings) or block_rows <= 0:
        raise ValueError('Invalid top-k or block size')
    queries = torch.as_tensor(query_rows, device=embeddings.device, dtype=torch.long)
    result = []
    for batch in queries.split(min(block_rows, len(embeddings) - 1)):
        scores = embeddings[batch] @ embeddings.T
        scores[torch.arange(len(batch), device=embeddings.device), batch] = -torch.inf
        result.append(torch.topk(scores, k, dim=1, sorted=True).indices.cpu())
    return torch.cat(result).numpy()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('contract', type=Path)
    parser.add_argument('model', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--threads', type=int, default=8)
    parser.add_argument('--counts', type=int, nargs='+', default=[5000, 10000])
    parser.add_argument('--full-catalog', action='store_true', help='Encode the full catalog and score the pilot queries')
    parser.add_argument('--encoder-device', default='cpu')
    parser.add_argument('--search-device', default='cpu')
    parser.add_argument('--fixture-encoder', action='store_true', help='Use deterministic title vectors for search validation only')
    args = parser.parse_args()

    torch.set_num_threads(args.threads)
    manifest, catalog = load_contract(args.contract)
    eligible = sorted(catalog)
    args.output.mkdir(parents=True, exist_ok=True)
    queries = {item for case in manifest['requests'] for item in
               [*case['pools']['pool10_uniform'], *(i for _, i in case['history'][-10:])]}
    rng = np.random.default_rng(CONFIG['seed'])
    counts = [len(eligible)] if args.full_catalog else args.counts
    largest = max(counts)
    if largest > len(eligible) or min(counts) <= 5:
        parser.error('Each count must be between 6 and the catalog size')
    if args.full_catalog:
        ids = np.asarray(eligible)
    elif largest < len(queries):
        ids = np.asarray(rng.choice(eligible, largest, replace=False))
    else:
        remainder = rng.choice(sorted(set(eligible) - queries), largest - len(queries), replace=False)
        ids = np.array([*sorted(queries), *remainder.tolist()])
    start = time.perf_counter()
    titles = [catalog[i][1] for i in ids]
    weight_path = args.model / 'model.safetensors'
    weights_sha256 = None
    if args.fixture_encoder:
        from sklearn.feature_extraction.text import HashingVectorizer
        if args.full_catalog:
            parser.error('Full catalog mode requires the pinned encoder')
        encoder = HashingVectorizer(analyzer='char', ngram_range=(2, 4), n_features=1024, dtype=np.float32)
        vectors = torch.from_numpy(encoder.transform(titles).toarray())
    else:
        from sentence_transformers import SentenceTransformer
        if args.model.name != f"itemrag-gte-{CONFIG['embedding_revision']}":
            raise ValueError('Use the local snapshot directory named for the pinned revision')
        weights_sha256 = file_digest(weight_path)
        if weights_sha256 != 'fe6e4200b833d5332b7c61859d7f4ff204211b1583d732353efe1b7594176cf2':
            raise ValueError('Encoder weight checksum differs from the pinned snapshot')
        model = SentenceTransformer(str(args.model), trust_remote_code=True, local_files_only=True,
                                    device=args.encoder_device)
        if args.full_catalog:
            embedding_path = args.output / 'full_vectors.npy'
            memory_map = np.lib.format.open_memmap(embedding_path, mode='w+', dtype=np.float32,
                                                   shape=(largest, model.get_sentence_embedding_dimension()))
            for offset in range(0, largest, 2048):
                batch = titles[offset:offset + 2048]
                memory_map[offset:offset + len(batch)] = model.encode(batch, batch_size=128,
                    normalize_embeddings=True, show_progress_bar=False)
                memory_map.flush()
                print(f'encoded={offset + len(batch)}/{largest}', flush=True)
            np.save(args.output / 'full_item_ids.npy', ids)
            vectors = torch.from_numpy(memory_map)
        else:
            vectors = model.encode(titles, batch_size=128, normalize_embeddings=True,
                                   convert_to_tensor=True, show_progress_bar=True).cpu()
        del model
    encoding_seconds = time.perf_counter() - start
    search_vectors = vectors.to(args.search_device)
    results = {}
    for count in counts:
        start = time.perf_counter()
        rows = np.searchsorted(ids, sorted(queries)) if args.full_catalog else np.arange(count)
        neighbors = ids[exact_topk(search_vectors[:count], rows)]
        results[str(count)] = dict(seconds=time.perf_counter() - start, query_count=len(rows),
                                   score_block_bytes=64 * count * vectors.element_size())
        np.savez(args.output / f'semantic_{count}.npz', item_ids=ids[:count], query_ids=ids[rows], neighbors=neighbors)
    if not args.full_catalog:
        embedding_path = args.output / f'embeddings_{largest}.npz'
        np.savez(embedding_path, item_ids=ids, vectors=vectors.numpy())
    report = dict(catalog_sha256=manifest['catalog_sha256'], encoder='character-ngram fixture' if args.fixture_encoder else CONFIG['embedding_model'],
                  embedding_revision=None if args.fixture_encoder else CONFIG['embedding_revision'],
                  weights_sha256=weights_sha256, full_catalog=args.full_catalog,
                  encoder_device=args.encoder_device, search_device=args.search_device,
                  embedding_sha256=file_digest(embedding_path),
                  semantic_sha256={str(n): file_digest(args.output / f'semantic_{n}.npz') for n in counts},
                  dimension=vectors.shape[1], dtype=str(vectors.dtype), encoding_seconds=encoding_seconds,
                  peak_working_set_bytes=peak_rss_bytes(),
                  cpu_threads=args.threads, retrieval=results)
    (args.output / 'semantic_report.json').write_text(json.dumps(report, indent=2), encoding='utf-8')
    print(json.dumps(report))


if __name__ == '__main__':
    main()
