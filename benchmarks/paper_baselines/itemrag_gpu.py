"""Checkpointed CUDA encoder and exact ItemRAG search for remote or local GPU runs."""

import argparse
import importlib.metadata
import json
import os
import platform
import shutil
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import psutil
import torch
from filelock import FileLock
from scipy.sparse import load_npz

from .contract import CONFIG, digest, file_digest
from .itemrag_semantic import exact_topk
from .itemrag_train import load_contract, peak_rss_bytes, replay_catalog
from .upstream import verify_checkout

MODEL_SHA256 = {
    "config.json": "0baea7d5b990bc86a442321df2723a265f2e6362bff3c9c07b9bd69d1d676d98",
    "modules.json": "8f4b264b80206c830bebbdcae377e137925650a433b689343a63bdc9b3145460",
    "model.safetensors": "fe6e4200b833d5332b7c61859d7f4ff204211b1583d732353efe1b7594176cf2",
    "1_Pooling/config.json": "13e69897522ee8255104483ed9f219465d1be3936654a54a318758738052789e",
    "sentence_bert_config.json": "eb9b44b13c0f52a3b3685c3b1cbdea1ba8b04bea123b98f61610048940776eb1",
    "special_tokens_map.json": "5d5b662e421ea9fac075174bb0688ee0d9431699900b90662acd44b2a350503a",
    "tokenizer_config.json": "9f0bb2a01bb9555bee3a8e3711cfa85bd34370d00a7c67e9745cebc7901e1085",
    "tokenizer.json": "cb374d6bc042c22455946f4e09a89d29882a199fdaf8fb25be00dc8b8857a448",
    "vocab.txt": "07eced375cec144d27c900241f3e339478dec958f92fddbc551f295c992038a3"
}


def atomic_write(path, writer):
    temporary = path.with_suffix(path.suffix + '.tmp')
    with temporary.open('wb') as stream:
        writer(stream)
        stream.flush()
        os.fsync(stream.fileno())
    temporary.replace(path)


def write_json(path, value):
    atomic_write(path, lambda stream: stream.write(json.dumps(value, indent=2).encode()))


def check_vectors(vectors, count):
    if (vectors.shape != (count, 1024) or vectors.dtype != np.float32
            or not np.isfinite(vectors).all()
            or not np.allclose(np.linalg.norm(vectors, axis=1), 1, atol=1e-4, rtol=0)):
        raise ValueError('Embedding integrity check failed')


def embedding_chunk(folder, state, index, ids, encode):
    path = folder / f'batch-{index:06d}.npz'
    key = path.name
    if key in state['batches']:
        if file_digest(path) != state['batches'][key]:
            raise ValueError(f'Checkpoint digest mismatch for {path}')
        with np.load(path) as data:
            if not np.array_equal(ids, data['ids']):
                raise ValueError(f'Checkpoint IDs differ for {path}')
            vectors = data['vectors']
    else:
        vectors = encode()
        check_vectors(vectors, len(ids))
        atomic_write(path, lambda stream: np.savez(stream, ids=ids, vectors=vectors))
        state['batches'][key] = file_digest(path)
        write_json(folder / 'progress.json', state)
    check_vectors(vectors, len(ids))
    return vectors


def nvidia():
    try:
        command = ['nvidia-smi', '--query-gpu=index,name,driver_version,memory.total,memory.free,utilization.gpu',
                   '--format=csv,noheader,nounits']
        return subprocess.check_output(command, text=True, timeout=8).strip().splitlines()
    except (OSError, subprocess.SubprocessError):
        return []


def preflight(args, manifest):
    verify_checkout(args.checkout, 'itemrag')
    model_hashes = {name: file_digest(args.model / name) for name in MODEL_SHA256}
    if model_hashes != MODEL_SHA256:
        mismatches = [name for name in MODEL_SHA256 if model_hashes[name] != MODEL_SHA256[name]]
        raise ValueError(f'Model files differ from the pinned GTE snapshot: {mismatches}')
    train_report = json.loads((args.train / 'train_report.json').read_text())
    expected = manifest['artifact_sha256']
    if (train_report['train_sha256'] != expected['train.parquet']
            or train_report['mapping_sha256'] != expected['item2id.json']
            or train_report['catalog_sha256'] != manifest['catalog_sha256']
            or train_report['cutoff_ms'] != CONFIG['train_end_ms']
            or train_report['upstream'] != CONFIG['upstream']['itemrag']):
        raise ValueError('Train artifacts do not match the pilot manifest')
    for name in ('train_events.npz', 'co_purchase.npz'):
        if file_digest(args.train / name) != train_report['sha256'][name]:
            raise ValueError(f'Train artifact hash differs for {name}')
    requested = True
    info = dict(platform=platform.platform(), python=sys.version, executable=sys.executable,
                cuda_build=torch.version.cuda, cuda_available=torch.cuda.is_available(), nvidia_smi=nvidia(),
                packages={p: importlib.metadata.version(p) for p in ('torch', 'numpy', 'transformers',
                          'sentence-transformers', 'scipy', 'tiktoken')},
                model_revision=CONFIG['embedding_revision'], model_files=model_hashes,
                upstream=CONFIG['upstream']['itemrag'], train_hashes=train_report['sha256'],
                driver_source='nvidia-smi', free_disk_bytes=shutil.disk_usage(args.output).free,
                free_ram_bytes=psutil.virtual_memory().available)
    if info['cuda_available']:
        free, total = torch.cuda.mem_get_info()
        info.update(gpu_name=torch.cuda.get_device_name(), gpu_capability=torch.cuda.get_device_capability(),
                    gpu_free_bytes=free, gpu_total_bytes=total)
    print(json.dumps(info), flush=True)
    if requested and not info['cuda_available']:
        raise ValueError('CUDA unavailable in this Python environment. Select a CUDA-enabled PyTorch venv.')
    # FP32 catalog vectors plus model encoding headroom, with configurable batch size.
    required_vram = (4 if args.stage in ('Fixture', 'Scale', 'Scale5k', 'Scale10k') else 5) * 1024**3
    if requested and info['gpu_free_bytes'] < required_vram:
        raise ValueError(f'Free VRAM below {required_vram / 1024**3:g} GiB for {args.stage}')
    if args.stage == 'FullCatalog' and info['free_ram_bytes'] < 5 * 1024**3:
        raise ValueError('FullCatalog requires at least 5 GiB of available system RAM')
    if args.stage in ('Preflight', 'FullCatalog') and info['free_disk_bytes'] < 4 * 1024**3:
        raise ValueError('At least 4 GiB of free output volume space is required')
    if args.stage in ('Fixture', 'Scale', 'Scale5k', 'Scale10k') and info['free_disk_bytes'] < 256 * 1024**2:
        raise ValueError('At least 256 MiB of free output volume space is required')
    return info


def run(args):
    start = time.perf_counter()
    manifest, catalog = load_contract(args.contract)
    machine = preflight(args, manifest)
    if args.stage == 'Preflight':
        return machine
    pilot = sorted({item for case in manifest['requests'] for item in
                    [*case['pools']['pool10_uniform'], *(i for _, i in case['history'][-10:])]})
    eligible = sorted(catalog)
    rng = np.random.default_rng(CONFIG['seed'])
    full = args.stage == 'FullCatalog'
    if full:
        ids = np.array(eligible)
        counts = [len(ids)]
    elif args.stage == 'Fixture':
        ids = np.sort(rng.choice(eligible, 256, replace=False))
        counts = [256]
    else:
        ids = np.array([*pilot, *rng.choice(sorted(set(eligible) - set(pilot)), 10000 - len(pilot), replace=False)])
        counts = {'Scale': [5000, 10000], 'Scale5k': [5000], 'Scale10k': [10000]}[args.stage]
        ids = ids[:max(counts)]
    config = dict(stage=args.stage, model_revision=CONFIG['embedding_revision'], catalog=manifest['catalog_sha256'],
                  manifest=digest(manifest), id_order=digest(ids.tolist()), batch_size=args.batch_size,
                  chunk_rows=1024, block_rows=args.block_rows, dtype='float32', seed=CONFIG['seed'],
                  implementation_sha256={name: file_digest(Path(__file__).with_name(name)) for name in
                                         ('itemrag_gpu.py', 'itemrag_semantic.py', 'itemrag_train.py')},
                  runtime={key: machine[key] for key in ('packages', 'cuda_build', 'gpu_name', 'gpu_capability',
                                                         'model_files', 'upstream', 'train_hashes')})
    state_path = args.output / 'progress.json'
    final_path = args.output / 'semantic_report.json'
    state = {'config': config, 'batches': {}}
    if state_path.exists():
        state = json.loads(state_path.read_text())
        # JSON normalizes tuples from Torch capability and runtime metadata to lists.
        if digest(state['config']) != digest(config):
            raise ValueError('Checkpoint configuration changed. Use a new output directory.')
    if final_path.exists():
        existing = json.loads(final_path.read_text())
        if existing['config_sha256'] != digest(config):
            raise ValueError('Completed run configuration differs')
        for name, expected in {**state['batches'], **existing['files']}.items():
            if file_digest(args.output / name) != expected:
                raise ValueError(f'Completed run hash differs for {name}')
        return existing
    torch.set_float32_matmul_precision('highest')
    torch.use_deterministic_algorithms(True)
    torch.cuda.reset_peak_memory_stats()
    from sentence_transformers import SentenceTransformer

    model = None
    vectors = np.empty((len(ids), 1024), dtype=np.float32)
    utilization = []
    reused = len(state['batches'])
    for offset in range(0, len(ids), config['chunk_rows']):
        index = offset // config['chunk_rows']
        chunk_ids = ids[offset:offset + config['chunk_rows']]

        def encode():
            nonlocal model
            if model is None:
                model = SentenceTransformer(str(args.model), local_files_only=True, trust_remote_code=True, device='cuda')
            return model.encode([catalog[i][1] for i in chunk_ids], batch_size=args.batch_size,
                                normalize_embeddings=True, show_progress_bar=False)

        vectors[offset:offset + len(chunk_ids)] = embedding_chunk(args.output, state, index, chunk_ids, encode)
        if index % 10 == 0 or offset + len(chunk_ids) == len(ids):
            utilization.append(nvidia())
            print(f'embeddings={offset + len(chunk_ids)}/{len(ids)}', flush=True)
    del model
    encode_seconds = time.perf_counter() - start
    torch.cuda.empty_cache()
    gpu_vectors = torch.from_numpy(vectors).to('cuda')
    files = {}
    timings = {}
    for count in counts:
        search_started = time.perf_counter()
        universe = ids[:count]
        pilot_set = set(pilot) if count > 256 else set(universe.tolist())
        rows = np.array([i for i, item in enumerate(universe) if item in pilot_set])
        if len(rows) != len(pilot_set):
            raise ValueError('Pilot query not in embedding universe')
        sampled = None
        if full:
            train_graph = load_npz(args.train / 'co_purchase.npz')
            with np.load(args.train / 'train_events.npz') as data:
                if not np.array_equal(ids, data['item_ids']):
                    raise ValueError('Train graph row order differs from catalog')
            all_neighbors = exact_topk(gpu_vectors, np.arange(count), block_rows=args.block_rows)
            sampled = replay_catalog(train_graph, all_neighbors, rows.tolist(), CONFIG['seed'])
            neighbor_rows = all_neighbors[rows]
        else:
            neighbor_rows = exact_topk(gpu_vectors[:count], rows, block_rows=args.block_rows)
        repeat = exact_topk(gpu_vectors[:count], rows, block_rows=args.block_rows)
        if not np.array_equal(neighbor_rows, repeat):
            # Different query groupings can affect ties. Verify the exact same full-order blocks instead.
            if not full:
                raise ValueError('Top-k failed determinism check')
            for block_start in sorted(set((rows // args.block_rows * args.block_rows).tolist())):
                block = np.arange(block_start, min(block_start + args.block_rows, count))
                if not np.array_equal(all_neighbors[block], exact_topk(gpu_vectors, block, block_rows=args.block_rows)):
                    raise ValueError('Full-order top-k failed determinism check')
        if np.any(neighbor_rows == rows[:, None]) or any(len(set(row)) != 5 for row in neighbor_rows):
            raise ValueError('Invalid semantic top-k')
        artifact = args.output / f'semantic_{count}.npz'
        atomic_write(artifact, lambda stream: np.savez(stream, item_ids=universe, query_ids=ids[rows], neighbors=ids[neighbor_rows]))
        files[artifact.name] = file_digest(artifact)
        if sampled is not None:
            replay_path = args.output / 'step2_replay.json'
            write_json(replay_path, {'semantic_sha256': files[artifact.name], 'seed': CONFIG['seed'],
                'catalog_sha256': manifest['catalog_sha256'], 'graph_sha256': machine['train_hashes']['co_purchase.npz'],
                'catalog_queries_replayed': count, 'neighbors': {int(ids[row]): ids[neighbors].tolist()
                                                              for row, neighbors in sampled.items()}})
            files[replay_path.name] = file_digest(replay_path)
        timings[str(count)] = dict(seconds=time.perf_counter() - search_started, query_count=len(rows),
                                   score_block_bytes=args.block_rows * count * 4)
    if args.stage == 'Fixture':
        artifact = args.output / 'embeddings_256.npz'
        atomic_write(artifact, lambda stream: np.savez(stream, item_ids=ids, vectors=vectors))
        files[artifact.name] = file_digest(artifact)
    report = dict(machine=machine, config=config, config_sha256=digest(config), files=files,
                  semantic_sha256={str(n): files[f'semantic_{n}.npz'] for n in counts},
                  catalog_sha256=manifest['catalog_sha256'], embedding_revision=CONFIG['embedding_revision'],
                  encoder=CONFIG['embedding_model'], embedding_rows=len(ids), dimension=1024, dtype='float32',
                  reused_chunks=reused, encoding_wall_seconds=encode_seconds,
                  encoding_rows_per_second=len(ids) / encode_seconds if not reused else None,
                  elapsed_seconds=time.perf_counter() - start, peak_system_ram_bytes=peak_rss_bytes(),
                  peak_vram_allocated_bytes=torch.cuda.max_memory_allocated(),
                  peak_vram_reserved_bytes=torch.cuda.max_memory_reserved(), gpu_utilization_snapshots=utilization,
                  search=timings)
    write_json(final_path, report)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=['Preflight', 'Fixture', 'Scale', 'Scale5k', 'Scale10k', 'FullCatalog'])
    parser.add_argument('--confirm-full-catalog', action='store_true')
    parser.add_argument('--contract', type=Path, required=True)
    parser.add_argument('--train', type=Path, required=True)
    parser.add_argument('--model', type=Path, required=True)
    parser.add_argument('--checkout', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--batch-size', type=int, default=32)
    parser.add_argument('--block-rows', type=int, default=64)
    args = parser.parse_args()
    if args.stage == 'FullCatalog' and not args.confirm_full_catalog:
        parser.error('FullCatalog requires --confirm-full-catalog')
    os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG', ':4096:8')
    if args.batch_size < 1 or not 1 <= args.block_rows <= 128:
        parser.error('batch size must be positive and block rows must be in [1, 128]')
    args.output.mkdir(parents=True, exist_ok=True)
    with FileLock(str(args.output / 'run.lock'), timeout=0):
        print(json.dumps(run(args)), flush=True)


if __name__ == '__main__':
    main()
