# Reproducibility Runbook

## Environment

- Python 3.10+
- NumPy (declared in `requirements.txt`)
- pytest for the test suite

## Run tests

```bash
python -m pip install -r requirements.txt
python -m pip install pytest
pytest -q
```

Expected local test count: 23 passing tests (verified for v1.0.0).

## Regenerate results

```bash
python src/run_sweeps.py
```

This command deterministically rewrites:

- `results/THREE_RUNS.csv`
- `results/ENERGY_DENSITY_SWEEP.csv`
- `results/NEAR_THRESHOLD_SWEEP.csv`
- `results/ROUTE_ENSEMBLE.csv`
- `results/ROUTE_ENSEMBLE_SUMMARY.csv`
- `results/SIERPINSKI_GRAPH_SWEEP.csv`
- `results/MANIFEST.json`

The default ensemble uses 20 seeds per scenario. Changing `--seeds-per-scenario` intentionally changes the ensemble output:

```bash
python src/run_sweeps.py --seeds-per-scenario 30
```

## Verify checked-in outputs

After regenerating with default parameters:

```bash
git diff --exit-code -- results/
```

A zero exit status indicates the generated outputs match the checked-in result files byte-for-byte.

## Reference code paths

- Vehicle energy and closure: `src/simulate.py`
- Sierpiński graph and Laplacian: `src/sierpinski_graph.py`
- Reproducible output generator: `src/run_sweeps.py`
