# RFT-Invariant-Battery

**Release target: v1.0.0 — first public version of the exploratory pack-mass/energy-closure and Sierpiński-graph research package.**

**Author:** Evgeny Zaprudnov · [ORCID 0009-0007-8052-390X](https://orcid.org/0009-0007-8052-390X) · RFT-SIRM

This repository contains two deliberately separated computational tracks:

1. a transparent 10,000-km vehicle-energy model with battery-pack mass feedback and a finite-solution test; and
2. graph-theoretic diagnostics of finite Sierpiński-gasket graphs, using the canonical SG2 recursive construction.

The work is exploratory mathematical and computational research. It is not a battery product, chemistry discovery, validated BMS, safety case, or experimentally demonstrated range-extension technology.

## Principal result: finite-pack closure threshold

For the fixed baseline route with seed 1101 (10,000 one-kilometre segments), the model's asymptotic pack-level energy-density threshold is **406.5859 Wh/kg**. Below this value, pack mass increases energy demand quickly enough that the model has no finite one-charge capacity solution. Above the threshold, a finite mathematical solution exists. Across the separate 20-seed baseline ensemble, the median threshold is **406.3296 Wh/kg** (observed range 404.976–407.484 Wh/kg).

A 2025 IEA report gives pack-level energy-density values up to 255 Wh/kg for nickel-based packs and 205 Wh/kg for LFP packs ([IEA, Figure 4.14, p. 122](https://www.iea.org/reports/what-next-for-the-global-car-industry)). These values are well below the threshold found for the present synthetic 10,000-km baseline. The model therefore returns *no finite pack solution* at 255 Wh/kg for the declared scenarios. This is a result about this uncalibrated model and its assumptions, not a universal claim about real vehicles or routes. See [Scientific context and transfer boundaries](SCIENTIFIC_CONTEXT.md) and [References](REFERENCES.md).

At the deliberately extreme **1,500 Wh/kg** research input, the baseline run gives:

| Quantity | Model result |
|---|---:|
| Route distance | 10,000 km |
| Nominal pack capacity | 2,865.891 kWh |
| Modelled route energy | 2,321.372 kWh |
| Pack mass | 1,910.594 kg |
| Reserve / degradation allowance | 10% / 10% |

The 1,500 Wh/kg input is approximately 5.9 times the IEA's cited 2025 nickel-based pack value. It is used as an explicit stress-test parameter, not as a present-day or near-term production-pack specification.

## What is included

- Seeded route generation with speed classes, signed headwind, temperature, rain and mean-centred grade.
- Rolling resistance, signed aerodynamic drag, road-grade force, auxiliary loads and regenerative-braking credit.
- Pack-mass feedback through nominal capacity and pack-level Wh/kg.
- An explicit asymptotic closure condition, `InfeasiblePackError` for mathematically infeasible densities, and `PackSearchLimitError` when a finite root lies beyond the configured numerical bracket.
- A 20-seed-per-scenario route ensemble for baseline, adverse and low-mass/low-drag sensitivity cases.
- A density sweep that records infeasible points explicitly.
- A near-threshold sweep showing how finite pack capacity grows as density approaches the route-specific closure boundary.
- Sierpiński SG2 vertex/edge/face counts and the unweighted combinatorial-Laplacian spectrum through refinement level 5.
- Regression tests for deterministic sampling, energy closure, infeasibility, asymptotic slope, graph counts and spectral-gap behaviour.

## Reproduce the package

Requirements: Python 3.10+ and NumPy. Tests use pytest.

```bash
python -m pip install -r requirements.txt
python -m pip install pytest
pytest -q
python src/run_sweeps.py
```

`run_sweeps.py` regenerates the checked-in CSV and JSON results, including the near-threshold sensitivity table. The regression suite contains 23 tests. CI runs the same command and verifies that the generated files are unchanged.

## Main files

| Path | Purpose |
|---|---|
| `src/simulate.py` | Vehicle-energy model and finite-pack closure solver |
| `src/sierpinski_graph.py` | Canonical finite SG2 graph and combinatorial Laplacian |
| `src/run_sweeps.py` | Reproducible reference, density, route and graph sweeps |
| `tests/` | Model and graph regression tests |
| `results/THREE_RUNS.csv` | Three fixed reference scenarios |
| `results/ENERGY_DENSITY_SWEEP.csv` | Finite / infeasible density sweep |
| `results/NEAR_THRESHOLD_SWEEP.csv` | Capacity growth immediately above the critical density |
| `results/ROUTE_ENSEMBLE.csv` | Per-seed route ensemble |
| `results/ROUTE_ENSEMBLE_SUMMARY.csv` | Scenario-level ensemble summaries |
| `results/SIERPINSKI_GRAPH_SWEEP.csv` | SG2 graph and Laplacian diagnostics |
| `results/MANIFEST.json` | Model inputs and evidence status |
| `RELEASE_NOTES_v1.0.0.md` | First public release notes |
| `LICENSE.md` | RFT-Invariant-Battery Business 1.0 Proprietary License |
| `MODEL_SPEC.md` | Equations, assumptions and limitations |
| `SCIENTIFIC_CONTEXT.md` | Relation to the Sierpiński, theorem and QPU projects |
| `RESEARCH_STATUS.md` | Evidence ledger and open work |
| `PATENT_SPEC.md` | Separate patent-oriented technical disclosure draft |
| `ZENODO_RELEASE_CHECKLIST.md` | DOI deposit and custom-license checks |

## Evidence boundary

**Established by this repository:** deterministic execution of the declared model; a checked finite-closure criterion; seeded sensitivity outputs; and graph-theoretic diagnostics for the declared finite SG2 graphs.

**Not established:** experimental pack performance, a 10,000-km commercial EV, battery chemistry, cell-level electrochemistry, dynamic SOC/SOH estimation, thermal safety, fault tolerance, a physical invariant-gated controller, patent novelty or patentability.

The controller toggle is only a software sensitivity: a declared 6% distribution-loss surcharge is reduced by 25%. It is not a measured loss term and must not be presented as a demonstrated efficiency gain.

## Relationship to the wider RFT-SIRM research programme

The scientific dependencies and non-transfer boundaries are documented in [SCIENTIFIC_CONTEXT.md](SCIENTIFIC_CONTEXT.md). The Sierpiński geometry is reused as a graph structure only. No spectral constant, trace defect, QPU coupling or quantum-control parameter is inserted into the vehicle-energy equations.

## Citation

The software citation metadata is maintained in [`CITATION.cff`](CITATION.cff). The repository-specific terms are in [`LICENSE.md`](LICENSE.md).


## Patent-related technical disclosure

**Separate disclosure:** [`PATENT_SPEC.md`](PATENT_SPEC.md) records the candidate invariant-gated modular energy-storage architecture for professional patent-counsel review. It is a research draft, not a patent application; this repository does not state that any patent has been filed or granted and makes no conclusion about novelty, inventive step or patentability. Patent rights, if any, are reserved separately from the repository software license.

## Release and archival record

The first public release is **v1.0.0**.

**Zenodo version DOI:** [10.5281/zenodo.25345543](https://doi.org/10.5281/zenodo.25345543).

The Zenodo record title is `RFT-Invariant-Battery: Vehicle-Energy Closure and Sierpiński Graph Diagnostics`; its creator is Evgeny Zaprudnov (ORCID `0009-0007-8052-390X`).

The repository uses the custom **RFT-Invariant-Battery Business 1.0 Proprietary License**. Verify that the published Zenodo record carries this same custom license. Zenodo's default for open records is CC-BY 4.0, so the `Open` access label must not be mistaken for the software license. Published Zenodo metadata can be edited without issuing a new DOI; use **Edit → Add custom** if the record's license is not already the custom Business 1.0 license.

See [`ZENODO_RELEASE_CHECKLIST.md`](ZENODO_RELEASE_CHECKLIST.md) for the exact custom-license title, URL and description.
