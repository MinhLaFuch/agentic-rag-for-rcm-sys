"""Compare the project's RankTool scorer with ItemRAG on the locked validation pilot."""

import argparse
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import sparse

from package.recommenders.shared.load_item_knn import load_item_knn
from package.tools.scoring import BaselineScorer

from .contract import digest
from .evaluator import evaluate
from .itemrag_train import load_contract


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--contract', type=Path, required=True)
    parser.add_argument('--itemrag', type=Path)
    parser.add_argument('--resource', type=Path, default=Path('resource'))
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    start = time.perf_counter()
    manifest, catalog = load_contract(args.contract)
    manifest_hash = digest(manifest)
    cases = manifest['requests']
    tag = manifest['config']['bundle']
    domain = manifest['config']['domain']
    protocol = 'pool10_uniform'
    models = {}
    recorded = None
    if args.itemrag:
        itemrag = json.loads((args.itemrag / 'predictions.json').read_text(encoding='utf-8'))
        recorded = json.loads((args.itemrag / 'metrics.json').read_text(encoding='utf-8'))
        if recorded['manifest_sha256'] != manifest_hash or recorded['protocol'] != protocol:
            raise ValueError('ItemRAG was scored on a different manifest or protocol')
        itemrag_metrics = evaluate(manifest, catalog, protocol, itemrag)
        if itemrag_metrics['metrics'] != recorded['metrics']:
            raise ValueError('ItemRAG predictions disagree with its recorded metrics')
        models['itemrag'] = itemrag

    fit = args.resource / 'mapped' / tag / 'fit_core'
    users = json.loads((fit / 'user2id.json').read_text(encoding='utf-8'))
    items = json.loads((fit / 'item2id.json').read_text(encoding='utf-8'))
    pairs = pd.read_parquet(args.resource / 'splits' / tag / 'train_core.parquet', columns=['user_idx', 'item_idx'])
    cache = args.resource / 'item_knn' / tag / f'item_knn_{tag}_validation.npz'
    metadata = json.loads(cache.with_suffix('.meta.json').read_text(encoding='utf-8'))
    model = load_item_knn(cache, metadata['k'], pairs, user2id=users, item2id=items,
                          eval_on='validation', tag=tag, fit_splits=['train_core'])
    del pairs, users
    compact = {item: items.get(f'{domain}::{row[0]}', -1) for item, row in catalog.items()}
    rows, columns = [], []
    for index, case in enumerate(cases):
        for item in {compact[item] for _, item in case['history']} - {-1}:
            rows.append(index)
            columns.append(item)
    model.user_items = sparse.csr_matrix((np.ones(len(rows)), (rows, columns)), shape=(len(cases), model.num_items))
    scorer = BaselineScorer(model)
    project, popularity = [], []
    fitted_slots, signal_users = 0, 0
    for index, case in enumerate(cases):
        pool = case['pools'][protocol]
        local = np.array([compact[item] for item in pool])
        scores = scorer.score(index, local)
        fitted_slots += int((local >= 0).sum())
        signal_users += scorer.has_personal_signal(index)
        row = dict(request_id=case['request_id'], pool=pool)
        project.append(dict(row, ranking=[pool[i] for i in np.argsort(-scores, kind='stable')]))
        popularity.append(dict(row, ranking=sorted(pool, key=lambda item: -catalog[item][2])))

    models.update(project_ranktool_itemknn=project, train_popularity=popularity)
    metrics = {name: evaluate(manifest, catalog, protocol, predictions) for name, predictions in models.items()}
    targets = {case['request_id']: case['target'] for case in cases}
    top_hits = {}
    for name, predictions in models.items():
        first = {row['request_id']: row['ranking'][0] for row in predictions if row['ranking']}
        top_hits[name] = np.array([first.get(key) == target for key, target in targets.items()], dtype=int)
    samples = np.random.default_rng(42).integers(0, len(cases), size=(10000, len(cases)))
    comparisons = {}
    for other in models.keys() - {'project_ranktool_itemknn'}:
        delta = top_hits['project_ranktool_itemknn'] - top_hits[other]
        comparisons[other] = dict(delta=float(delta.mean()),
                                  paired_bootstrap_95_ci=np.quantile(delta[samples].mean(axis=1), [.025, .975]).tolist(),
                                  project_only=int((delta == 1).sum()), other_only=int((delta == -1).sum()))
    result = dict(manifest_sha256=manifest_hash, protocol=protocol, metrics=metrics,
                  project_hr_at_1_deltas=comparisons, train_provenance=model._provenance,
                  cache_sha256=metadata['artifact_sha256'], itemknn_k=metadata['k'],
                  itemrag_models={key: recorded[key] for key in ('summary_model', 'ranking_model')} if recorded else None,
                  history_policy='manifest Toys train history projected into fitted item index',
                  tie_break='original locked pool order', candidate_slots_in_fit_core=fitted_slots,
                  requests_with_cf_signal=int(signal_users), elapsed_seconds=time.perf_counter() - start)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
