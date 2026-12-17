"""Generate deterministic vehicle-energy, near-threshold, ensemble and SG2 diagnostics."""
from __future__ import annotations

import argparse
import csv
import json
import pathlib
import sys
from statistics import median

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from simulate import (  # noqa: E402
    InfeasiblePackError,
    critical_density_Whkg,
    energy_kwh,
    make_route,
    required_pack_kwh,
)
from sierpinski_graph import spectral_diagnostics  # noqa: E402

RESULTS = ROOT / "results"


def write_csv(path: pathlib.Path, fieldnames: list[str], rows: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--seeds-per-scenario", type=int, default=20)
    args = parser.parse_args()
    if args.seeds_per_scenario < 3:
        parser.error("--seeds-per-scenario must be at least 3")

    # Fixed reference runs preserve transparent, reproducible run identifiers.
    reference_specs = [
        ("Run-1", 1101, "baseline", False),
        ("Run-2", 2202, "adverse", False),
        ("Run-3", 3303, "baseline", True),
    ]
    reference_rows = []
    for run, seed, scenario, controller in reference_specs:
        route = make_route(seed, scenario)
        pack = required_pack_kwh(route, 1500.0, invariant_controller=controller)
        route_energy = energy_kwh(pack, route, 1500.0, controller)
        reference_rows.append({
            "run": run,
            "seed": seed,
            "scenario": scenario,
            "invariant_controller_hypothesis": str(controller).lower(),
            "pack_level_Wh_per_kg": 1500.0,
            "required_pack_kWh": f"{pack:.9f}",
            "route_energy_kWh": f"{route_energy:.9f}",
            "pack_mass_kg": f"{pack * 1000.0 / 1500.0:.9f}",
            "closure_residual_kWh": f"{route_energy - 0.81 * pack:.12g}",
        })
    write_csv(
        RESULTS / "THREE_RUNS.csv",
        list(reference_rows[0].keys()),
        reference_rows,
    )

    # Fixed-seed density sweep: infeasibility is explicit, never replaced by a cap.
    density_rows = []
    route = make_route(1101, "baseline")
    for density in [125, 150, 200, 250, 300, 350, 400, 406, 407, 410, 450, 500, 750, 1000, 1500]:
        row = {"seed": 1101, "scenario": "baseline", "pack_level_Wh_per_kg": density}
        try:
            pack = required_pack_kwh(route, float(density))
            row.update({
                "status": "finite_solution",
                "required_pack_kWh": f"{pack:.9f}",
                "pack_mass_kg": f"{pack * 1000.0 / density:.9f}",
                "route_energy_kWh": f"{energy_kwh(pack, route, float(density)):.9f}",
            })
        except InfeasiblePackError:
            row.update({
                "status": "no_finite_solution",
                "required_pack_kWh": "",
                "pack_mass_kg": "",
                "route_energy_kWh": "",
            })
        density_rows.append(row)
    write_csv(
        RESULTS / "ENERGY_DENSITY_SWEEP.csv",
        list(density_rows[0].keys()),
        density_rows,
    )

    # Resolve how capacity diverges just above each route-specific feasibility
    # threshold. Multipliers are intentionally separated from 1 closely enough
    # to keep the finite roots inside the declared numerical search bound.
    near_threshold_rows = []
    near_threshold_multipliers = [1.001, 1.01, 1.05, 1.10, 1.50, 2.00, 3.00]
    for scenario, seed in [
        ("baseline", 1101),
        ("adverse", 2202),
        ("optimized", 3303),
    ]:
        sampled_route = make_route(seed, scenario)
        threshold = critical_density_Whkg(sampled_route)
        for multiplier in near_threshold_multipliers:
            density = threshold * multiplier
            pack = required_pack_kwh(sampled_route, density)
            route_energy = energy_kwh(pack, sampled_route, density)
            near_threshold_rows.append({
                "scenario": scenario,
                "seed": seed,
                "critical_density_Wh_per_kg": f"{threshold:.9f}",
                "threshold_multiplier": f"{multiplier:.3f}",
                "pack_density_Wh_per_kg": f"{density:.9f}",
                "required_pack_kWh": f"{pack:.9f}",
                "pack_mass_kg": f"{pack * 1000.0 / density:.9f}",
                "route_energy_kWh": f"{route_energy:.9f}",
                "closure_residual_kWh": f"{route_energy - 0.81 * pack:.12g}",
            })
    write_csv(
        RESULTS / "NEAR_THRESHOLD_SWEEP.csv",
        list(near_threshold_rows[0].keys()),
        near_threshold_rows,
    )

    # Scenario uncertainty is summarized over deterministic, independent route seeds.
    ensemble_rows = []
    summaries = []
    for scenario, seed_base in [
        ("baseline", 1100),
        ("adverse", 2200),
        ("optimized", 3300),
    ]:
        densities = []
        packs = []
        for i in range(args.seeds_per_scenario):
            seed = seed_base + i + 1
            sampled_route = make_route(seed, scenario)
            density_crit = critical_density_Whkg(sampled_route)
            pack = required_pack_kwh(sampled_route, 1500.0)
            densities.append(density_crit)
            packs.append(pack)
            ensemble_rows.append({
                "scenario": scenario,
                "seed": seed,
                "critical_pack_density_Wh_per_kg": f"{density_crit:.9f}",
                "required_pack_at_1500_Wh_per_kg_kWh": f"{pack:.9f}",
                "pack_mass_at_1500_Wh_per_kg_kg": f"{pack * 1000.0 / 1500.0:.9f}",
            })
        # Summary rows are written in a separate file to preserve per-seed data.
        summary = {
            "scenario": scenario,
            "n_seeds": len(densities),
            "critical_density_median_Wh_per_kg": f"{median(densities):.9f}",
            "critical_density_min_Wh_per_kg": f"{min(densities):.9f}",
            "critical_density_max_Wh_per_kg": f"{max(densities):.9f}",
            "pack_median_at_1500_Wh_per_kg_kWh": f"{median(packs):.9f}",
            "pack_p10_at_1500_Wh_per_kg_kWh": f"{np.quantile(packs, 0.10):.9f}",
            "pack_p90_at_1500_Wh_per_kg_kWh": f"{np.quantile(packs, 0.90):.9f}",
        }
        summaries.append(summary)

    write_csv(
        RESULTS / "ROUTE_ENSEMBLE.csv",
        list(ensemble_rows[0].keys()),
        ensemble_rows,
    )
    write_csv(
        RESULTS / "ROUTE_ENSEMBLE_SUMMARY.csv",
        list(summaries[0].keys()),
        summaries,
    )

    graph_rows = [spectral_diagnostics(level) for level in range(6)]
    write_csv(
        RESULTS / "SIERPINSKI_GRAPH_SWEEP.csv",
        list(graph_rows[0].keys()),
        graph_rows,
    )

    manifest = {
        "project": "RFT-Invariant-Battery",
        "version": "1.0.0",
        "generated_utc_date": "2026-12-18",
        "model": {
            "route_distance_km": 10000,
            "segment_distance_km": 1,
            "reserve_fraction": 0.10,
            "degradation_fraction": 0.10,
            "pack_density_reference_Wh_per_kg": 1500,
            "drive_efficiency": 0.92,
            "regen_efficiency": 0.70,
            "controller_hypothesis_distribution_surcharge": 0.06,
            "controller_hypothesis_reduction": 0.25,
        },
        "reference_runs": len(reference_rows),
        "route_ensemble_seeds_per_scenario": args.seeds_per_scenario,
        "route_ensemble_scenarios": ["baseline", "adverse", "optimized"],
        "sierpinski_graph_levels": [0, 1, 2, 3, 4, 5],
        "near_threshold_multipliers": near_threshold_multipliers,
        "solver_bracket_max_kWh": 1000000000.0,
        "status": "exploratory computational research",
        "non_claims": [
            "no experimentally validated battery chemistry",
            "no experimentally validated invariant controller",
            "no safety certification",
            "no proof of a commercially viable 10000-km vehicle",
            "no patentability or novelty conclusion",
            "Sierpinski graph diagnostics are not battery material coefficients",
        ],
    }
    (RESULTS / "MANIFEST.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )

    print(f"wrote {len(reference_rows)} fixed runs")
    print(f"wrote {len(density_rows)} density points")
    print(f"wrote {len(near_threshold_rows)} near-threshold rows")
    print(f"wrote {len(ensemble_rows)} route ensemble rows")
    print(f"wrote {len(graph_rows)} Sierpinski graph levels")


if __name__ == "__main__":
    main()
