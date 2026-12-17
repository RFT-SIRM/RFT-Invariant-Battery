# RFT-Invariant-Battery — v1.0.0

## Initial public research release

This is the first public version of the repository. It packages a reproducible vehicle-energy closure model, a seeded scenario ensemble, and separate finite Sierpiński SG2 graph diagnostics. The release also establishes explicit evidence boundaries and a separate patent-oriented technical disclosure.

### Calculations and model scope

- Three fixed 10,000-km synthetic reference runs at a declared pack-level stress-test input of 1,500 Wh/kg.
- Analytical route-specific finite-pack closure threshold and explicit infeasibility handling.
- Separate solver-limit status when a mathematically finite root is beyond the configured numerical bracket.
- Density sweep and near-threshold capacity sweep for baseline, adverse and optimized sensitivity routes.
- 20 deterministic route seeds per scenario (60 route realizations total), plus a 21-row near-threshold capacity sweep.
- Canonical SG2 graph counts and unweighted combinatorial-Laplacian diagnostics through refinement level 5.
- Automated regeneration of all committed result tables and manifest.

### Reference calculation

For the fixed baseline route (seed 1101), the model-specific critical pack-level density is **406.585907 Wh/kg**. The separate 20-seed baseline ensemble median is **406.329607 Wh/kg**. At the explicit **1,500 Wh/kg** stress-test input, nominal pack capacity is **2,865.891 kWh**, modeled route energy is **2,321.372 kWh**, and pack mass is **1,910.594 kg**.

The 1,500 Wh/kg value is a research stress-test assumption, not a production-pack specification. The model is synthetic and uncalibrated; it does not demonstrate a commercially feasible 10,000-km vehicle, new battery chemistry, or physical controller benefit.

### Patent-related disclosure

`PATENT_SPEC.md` is included as a separate patent-oriented technical disclosure draft for professional review. It is not a patent application or a statement that a patent has been filed or granted. No novelty, inventive-step or patentability conclusion is made.

### Reproducibility

```bash
python -m pip install -r requirements.txt
python -m pip install pytest
pytest -q
python src/run_sweeps.py
git diff --exit-code -- results/
```

The release test suite contains **23 tests**. CI regenerates the results and checks that committed output files remain unchanged.
