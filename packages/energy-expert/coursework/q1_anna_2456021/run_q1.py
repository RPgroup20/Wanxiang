"""Reproduce Q1 using this fork's unchanged Route-B example."""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.metadata
import json
import math
import os
from pathlib import Path
import random
import runpy
import sys

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
MODELS = ('SeasonalNaive', 'AutoRidge')


def verify_source():
    manifest = json.loads((HERE / 'upstream_source_manifest.json').read_text(encoding='utf-8'))
    for relative, expected in manifest.items():
        actual = hashlib.sha256((PROJECT / relative).read_bytes()).hexdigest()
        if actual != expected:
            raise ValueError(f'Upstream input changed: {relative}')
    return len(manifest)


def verify_saved():
    with (HERE / 'test_comparison_scores.csv').open(encoding='utf-8-sig', newline='') as f:
        scores = {r['model']: r for r in csv.DictReader(f)}
    with (HERE / 'test_comparison_forecasts.csv').open(encoding='utf-8-sig', newline='') as f:
        forecasts = list(csv.DictReader(f))
    for model in MODELS:
        rows = [r for r in forecasts if r['model'] == model]
        errors = [float(r['y']) - float(r['y_pred']) for r in rows]
        assert len(rows) == 3072 and len({r['origin'] for r in rows}) == 32
        assert len({(r['unique_id'], r['origin'], r['ds']) for r in rows}) == len(rows)
        assert all(math.isfinite(e) and r['ds'] > r['origin'] for e, r in zip(errors, rows))
        mae = sum(abs(e) for e in errors) / len(errors)
        rmse = math.sqrt(sum(e * e for e in errors) / len(errors))
        assert math.isclose(mae, float(scores[model]['mae']), rel_tol=1e-12)
        assert math.isclose(rmse, float(scores[model]['rmse']), rel_tol=1e-12)
        print(f'{model}: 32 windows / 3072 points, MAE={mae:.12f}, RMSE={rmse:.12f}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify-saved', action='store_true', help='Verify saved evidence with the standard library only')
    parser.add_argument('--output', type=Path, default=HERE / 'rerun_results')
    args = parser.parse_args()
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, 'reconfigure'):
            stream.reconfigure(encoding='utf-8', errors='replace')
    print(f'Unchanged upstream files checked: {verify_source()}')
    if args.verify_saved:
        verify_saved()
        return
    for key in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMBA_NUM_THREADS'):
        os.environ[key] = '1'
    os.environ.setdefault('MPLBACKEND', 'Agg')
    os.environ.setdefault('MPLCONFIGDIR', str(HERE / '.runtime_cache' / 'matplotlib'))
    import numpy as np
    random.seed(42)
    np.random.seed(42)
    sys.path[:0] = [str(PROJECT), str(PROJECT / 'examples')]
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    environment = {
        'python': sys.version,
        'packages': {d.metadata['Name']: d.version for d in importlib.metadata.distributions() if d.metadata['Name']},
        'python_and_numpy_seed': 42, 'plot_seed': 42, 'upstream_optuna_seed': 0,
        'upstream_commit': '065315cc5542dcdc6963332a47c5f21e691dbae8',
    }
    (output / 'rerun_environment.json').write_text(json.dumps(environment, ensure_ascii=False, indent=2), encoding='utf-8')
    entry = PROJECT / 'examples' / 'pvod_models_pipeline.py'
    old_argv = sys.argv
    try:
        sys.argv = [str(entry), str(PROJECT / 'dataset' / 'PVOD' / 'station00.csv'),
                    '--models', *MODELS, '--h', '96', '--step', '96', '--context', '672',
                    '--season-length', '96', '--num-samples', '3', '--top-k', '2',
                    '--plot', '--plot-windows', '1', '--plot-seed', '42', '--output', str(output)]
        runpy.run_path(str(entry), run_name='__main__')
    finally:
        sys.argv = old_argv


if __name__ == '__main__':
    main()
