from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from run_sweeps import write_csv  # noqa: E402
from simulate import (  # noqa: E402
    InfeasiblePackError,
    PackSearchLimitError,
    closure_gap_kwh,
    critical_density_Whkg,
    energy_kwh,
    make_route,
    required_pack_kwh,
    usable_fraction,
)
from sierpinski_graph import (  # noqa: E402
    build_sg_graph,
    expected_counts,
    spectral_diagnostics,
)



def test_csv_writer_uses_stable_lf_line_endings(tmp_path):
    path = tmp_path / "stable.csv"
    write_csv(path, ["value"], [{"value": "first"}, {"value": "second"}])
    assert path.read_bytes() == b"value\nfirst\nsecond\n"

def test_seeded_route_is_reproducible():
    a = make_route(1234, "baseline")
    b = make_route(1234, "baseline")
    assert np.array_equal(a["speed_kmh"], b["speed_kmh"])
    assert np.array_equal(a["grade"], b["grade"])
    assert abs(float(np.mean(a["grade"]))) < 1e-12


@pytest.mark.parametrize("scenario", ["baseline", "adverse", "optimized"])
def test_route_has_declared_length_and_finite_physical_inputs(scenario):
    route = make_route(77, scenario, n_km=500)
    assert len(route["speed_kmh"]) == 500
    assert np.all(route["speed_kmh"] >= 20.0)
    assert np.all(route["speed_kmh"] <= 140.0)
    assert np.all(route["rho_air_kg_m3"] > 0)
    assert np.all(np.isfinite(route["F_aero_N"]))


def test_pack_closure_residual_is_small():
    route = make_route(1101, "baseline")
    pack = required_pack_kwh(route, 1500.0)
    assert abs(closure_gap_kwh(pack, route, 1500.0)) < 1e-5
    assert math.isclose(
        energy_kwh(pack, route, 1500.0),
        usable_fraction() * pack,
        rel_tol=1e-9,
    )


def test_infeasible_density_raises_instead_of_returning_search_ceiling():
    route = make_route(1101, "baseline")
    with pytest.raises(InfeasiblePackError):
        required_pack_kwh(route, 150.0)


def test_critical_density_separates_infeasible_and_feasible_region():
    route = make_route(1101, "baseline")
    critical = critical_density_Whkg(route)
    assert 100.0 < critical < 1000.0
    with pytest.raises(InfeasiblePackError):
        required_pack_kwh(route, critical * 0.99)
    assert required_pack_kwh(route, critical * 1.5) > 0.0


def test_solver_limit_does_not_mislabel_a_finite_solution_as_infeasible():
    route = make_route(1101, "baseline")
    critical = critical_density_Whkg(route)
    with pytest.raises(PackSearchLimitError, match="finite pack solution exists"):
        required_pack_kwh(route, critical * 1.000001, max_pack_kwh=1.0e9)


def test_capacity_falls_as_density_moves_away_from_critical_threshold():
    route = make_route(1101, "baseline")
    critical = critical_density_Whkg(route)
    packs = [required_pack_kwh(route, critical * factor) for factor in (1.001, 1.01, 1.05)]
    assert packs[0] > packs[1] > packs[2] > 0.0


def test_controller_is_only_a_bounded_model_sensitivity():
    route = make_route(1101, "baseline")
    baseline = energy_kwh(2800.0, route, 1500.0, False)
    hypothesis = energy_kwh(2800.0, route, 1500.0, True)
    assert 0.0 < hypothesis <= baseline
    assert (baseline - hypothesis) / baseline < 0.02


@pytest.mark.parametrize("level", range(6))
def test_sierpinski_graph_counts(level):
    graph = build_sg_graph(level)
    assert (graph.n_vertices, graph.n_edges, graph.n_faces) == expected_counts(level)


def test_level_one_matches_canonical_qpu_graph_convention():
    graph = build_sg_graph(1)
    assert graph.n_vertices == 6
    assert graph.n_edges == 9
    assert graph.n_faces == 3
    assert graph.flux_edges == ((0, 1), (1, 3), (2, 4))


def test_sierpinski_laplacian_has_one_zero_mode_and_positive_gap():
    results = [spectral_diagnostics(level) for level in range(1, 6)]
    assert all(row["lambda_2"] > 0 for row in results)
    assert all(a["lambda_2"] > b["lambda_2"] for a, b in zip(results, results[1:]))
    # Public CSV diagnostics are normalized to 12 significant digits so
    # platform-specific LAPACK round-off cannot make CI output drift.
    assert all(row["lambda_2"] == float(f"{row['lambda_2']:.12g}") for row in results)
    assert all(row["lambda_max"] == float(f"{row['lambda_max']:.12g}") for row in results)


def test_asymptotic_slope_matches_large_pack_finite_difference():
    route = make_route(1101, "baseline")
    density = 1500.0
    x1, x2 = 1.0e7, 2.0e7
    finite_difference = (
        energy_kwh(x2, route, density) - energy_kwh(x1, route, density)
    ) / (x2 - x1)
    from simulate import asymptotic_pack_slope
    assert math.isclose(
        asymptotic_pack_slope(route, density),
        finite_difference,
        rel_tol=1e-8,
        abs_tol=1e-10,
    )


def test_2025_reference_pack_density_is_below_model_closure_threshold():
    # IEA 2025 pack-level comparison reaches up to 255 Wh/kg for nickel-based
    # packs. This is a model feasibility check, not a claim about all chemistries.
    route = make_route(1101, "baseline")
    with pytest.raises(InfeasiblePackError):
        required_pack_kwh(route, 255.0)
