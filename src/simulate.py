"""Transparent, deterministic long-range vehicle-energy reference model.

Research model only. Route segments are sampled 1 km intervals; the model is
not a measured drive cycle and is not a cell-level electrochemical model.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np

G = 9.80665
AIR_GAS_CONSTANT = 287.05  # J kg^-1 K^-1


class InfeasiblePackError(ValueError):
    """Raised when the asymptotic closure condition rules out every finite pack."""


class PackSearchLimitError(RuntimeError):
    """A finite solution exists, but it lies beyond the configured search bound."""


@dataclass(frozen=True)
class Scenario:
    base_mass_kg: float
    cda_m2: float
    crr: float
    speed_probabilities: tuple[float, float, float]
    rain_probability: float
    grade_sigma: float


SCENARIOS: dict[str, Scenario] = {
    "baseline": Scenario(2200.0, 0.60, 0.010, (0.15, 0.55, 0.30), 0.12, 0.008),
    "adverse": Scenario(2300.0, 0.66, 0.011, (0.20, 0.50, 0.30), 0.18, 0.010),
    "optimized": Scenario(1600.0, 0.45, 0.007, (0.20, 0.50, 0.30), 0.12, 0.008),
}


def make_route(seed: int, scenario: str = "baseline", n_km: int = 10_000) -> dict[str, Any]:
    """Generate a seeded 1-km-segment route scenario.

    Positive wind is headwind. Grade is a signed fractional slope. The sampled
    grade series is mean-centred so the synthetic route has zero net elevation
    change; it is still not a geographically measured route.
    """
    if scenario not in SCENARIOS:
        raise ValueError(f"unknown scenario: {scenario}")
    if n_km <= 0:
        raise ValueError("n_km must be positive")

    cfg = SCENARIOS[scenario]
    rng = np.random.default_rng(seed)

    kinds = rng.choice(3, n_km, p=cfg.speed_probabilities)
    speed_kmh = np.where(
        kinds == 0,
        rng.normal(45.0, 8.0, n_km),
        np.where(kinds == 1, rng.normal(85.0, 12.0, n_km), rng.normal(115.0, 10.0, n_km)),
    )
    speed_kmh = np.clip(speed_kmh, 20.0, 140.0)

    wind_head_ms = rng.normal(0.0, 8.0, n_km)
    temp_c = rng.normal(15.0, 12.0, n_km)
    rain = rng.random(n_km) < cfg.rain_probability

    grade = rng.normal(0.0, cfg.grade_sigma, n_km)
    grade -= float(np.mean(grade))

    temp_k = temp_c + 273.15
    if np.any(temp_k <= 0):
        raise ValueError("generated nonphysical air temperature")
    rho_air = 101_325.0 / (AIR_GAS_CONSTANT * temp_k)

    crr_eff = cfg.crr * (1.0 + 0.12 * rain)
    v_vehicle_ms = speed_kmh / 3.6
    v_air_relative_ms = v_vehicle_ms + wind_head_ms
    # Signed drag: a strong tailwind can assist motion.
    f_aero_n = 0.5 * rho_air * cfg.cda_m2 * v_air_relative_ms * np.abs(v_air_relative_ms)

    # Auxiliary power is an explicit synthetic load model; kW / km/h = kWh/km.
    aux_kw = (
        1.2
        + 0.015 * np.abs(temp_c - 20.0)
        + 0.003 * np.maximum(speed_kmh - 80.0, 0.0)
    )

    return {
        "scenario": scenario,
        "seed": int(seed),
        "n_km": int(n_km),
        "base_mass_kg": cfg.base_mass_kg,
        "CdA_m2": cfg.cda_m2,
        "Crr": cfg.crr,
        "speed_kmh": speed_kmh,
        "wind_head_ms": wind_head_ms,
        "temp_C": temp_c,
        "rain": rain,
        "grade": grade,
        "rho_air_kg_m3": rho_air,
        "v_air_relative_ms": v_air_relative_ms,
        "F_roll_perkg_N_kg": G * crr_eff,
        "F_grade_perkg_N_kg": G * grade,
        "F_aero_N": f_aero_n,
        "aux_kwh_per_km": aux_kw / speed_kmh,
    }


def energy_kwh(
    pack_kwh: float,
    route: dict[str, Any],
    e_density_Whkg: float,
    invariant_controller: bool = False,
    *,
    drive_efficiency: float = 0.92,
    regen_efficiency: float = 0.70,
    assumed_distribution_loss: float = 0.06,
    controller_reduction: float = 0.25,
) -> float:
    """Return modelled net route energy in kWh.

    The optional controller toggle changes only a declared software sensitivity:
    a 6% surcharge on positive wheel energy is reduced by 25%. This is not a
    measured loss term or an experimentally demonstrated controller benefit.

    Regenerative credit is applied within each 1-km segment and segment energy
    is floored at zero. Surplus regen is therefore not carried to later
    segments; this is conservative but not a dynamic SOC simulation.
    """
    if pack_kwh < 0:
        raise ValueError("pack_kwh must be nonnegative")
    if e_density_Whkg <= 0:
        raise ValueError("e_density_Whkg must be positive")
    if not (0.0 < drive_efficiency <= 1.0):
        raise ValueError("drive_efficiency must be in (0, 1]")
    if not (0.0 <= regen_efficiency <= 1.0):
        raise ValueError("regen_efficiency must be in [0, 1]")
    if not (0.0 <= assumed_distribution_loss < 1.0):
        raise ValueError("assumed_distribution_loss must be in [0, 1)")
    if not (0.0 <= controller_reduction <= 1.0):
        raise ValueError("controller_reduction must be in [0, 1]")

    pack_mass_kg = pack_kwh * 1000.0 / e_density_Whkg
    vehicle_mass_kg = float(route["base_mass_kg"]) + pack_mass_kg

    force_per_kg = route["F_roll_perkg_N_kg"] + route["F_grade_perkg_N_kg"]
    wheel_force_n = vehicle_mass_kg * force_per_kg + route["F_aero_N"]

    # One segment is exactly 1 km: N * 1000 m / 3.6e6 J/kWh = N / 3600 kWh.
    positive_wheel_kwh = np.maximum(wheel_force_n, 0.0) / 3600.0
    downhill_braking_kwh = np.maximum(-wheel_force_n, 0.0) / 3600.0

    traction_kwh = positive_wheel_kwh / drive_efficiency
    recovered_kwh = regen_efficiency * downhill_braking_kwh
    surcharge_fraction = assumed_distribution_loss
    if invariant_controller:
        surcharge_fraction *= 1.0 - controller_reduction
    distribution_surcharge_kwh = surcharge_fraction * positive_wheel_kwh

    segment_net_kwh = (
        traction_kwh
        + route["aux_kwh_per_km"]
        + distribution_surcharge_kwh
        - recovered_kwh
    )
    return float(np.maximum(segment_net_kwh, 0.0).sum())


def usable_fraction(reserve: float = 0.10, degradation: float = 0.10) -> float:
    """Fraction of nominal pack energy available at end-of-life reserve."""
    if not (0.0 <= reserve < 1.0):
        raise ValueError("reserve must be in [0, 1)")
    if not (0.0 <= degradation < 1.0):
        raise ValueError("degradation must be in [0, 1)")
    return (1.0 - reserve) * (1.0 - degradation)


def closure_gap_kwh(
    pack_kwh: float,
    route: dict[str, Any],
    e_density_Whkg: float,
    reserve: float = 0.10,
    degradation: float = 0.10,
    invariant_controller: bool = False,
) -> float:
    """Positive means pack demand exceeds usable capacity."""
    return energy_kwh(pack_kwh, route, e_density_Whkg, invariant_controller) - (
        usable_fraction(reserve, degradation) * pack_kwh
    )


def asymptotic_pack_slope(
    route: dict[str, Any],
    e_density_Whkg: float,
    invariant_controller: bool = False,
) -> float:
    """Exact large-pack derivative under this model's segment clipping rule.

    As pack mass tends to infinity, a segment with positive rolling+grade
    force-per-kg contributes linearly to wheel energy. A negative-force segment
    is eventually clipped to zero net battery demand. The derivative is
    therefore an explicit sum, not a finite-difference estimate.
    """
    if e_density_Whkg <= 0:
        raise ValueError("e_density_Whkg must be positive")
    force_per_kg = route["F_roll_perkg_N_kg"] + route["F_grade_perkg_N_kg"]
    positive_sum = float(np.maximum(force_per_kg, 0.0).sum())
    surcharge = 0.06 * (0.75 if invariant_controller else 1.0)
    return (
        (1000.0 / e_density_Whkg)
        * (positive_sum / 3600.0)
        * (1.0 / 0.92 + surcharge)
    )


def required_pack_kwh(
    route: dict[str, Any],
    e_density_Whkg: float = 1500.0,
    reserve: float = 0.10,
    degradation: float = 0.10,
    invariant_controller: bool = False,
    *,
    tolerance_kwh: float = 1e-7,
    max_pack_kwh: float = 1.0e9,
) -> float:
    """Solve the pack-mass/energy closure equation or raise if infeasible.

    Unlike the original reference model, this routine never silently returns a
    search ceiling when no finite solution exists.
    """
    if e_density_Whkg <= 0:
        raise ValueError("e_density_Whkg must be positive")
    if tolerance_kwh <= 0 or not np.isfinite(tolerance_kwh):
        raise ValueError("tolerance_kwh must be finite and positive")
    if max_pack_kwh <= 0 or not np.isfinite(max_pack_kwh):
        raise ValueError("max_pack_kwh must be finite and positive")
    available_fraction = usable_fraction(reserve, degradation)
    slope = asymptotic_pack_slope(route, e_density_Whkg, invariant_controller)
    if slope >= available_fraction:
        raise InfeasiblePackError(
            "no finite pack solution: asymptotic energy-demand slope "
            f"{slope:.12g} >= usable fraction {available_fraction:.12g}"
        )

    lo = 0.0
    gap_lo = closure_gap_kwh(lo, route, e_density_Whkg, reserve, degradation,
                             invariant_controller)
    if gap_lo <= 0.0:
        return 0.0

    hi = min(100.0, max_pack_kwh)
    gap_hi = closure_gap_kwh(hi, route, e_density_Whkg, reserve, degradation,
                             invariant_controller)
    while gap_hi > 0.0 and hi < max_pack_kwh:
        hi = min(hi * 2.0, max_pack_kwh)
        gap_hi = closure_gap_kwh(hi, route, e_density_Whkg, reserve, degradation,
                                 invariant_controller)
    if gap_hi > 0.0:
        raise PackSearchLimitError(
            "a finite pack solution exists by the asymptotic closure criterion, "
            f"but the solver did not bracket it below {max_pack_kwh:g} kWh; "
            "increase max_pack_kwh to search for this very large root"
        )

    # The closure gap should decrease for a physically meaningful pack-mass
    # feedback root. Detect violations rather than assume bisection is valid.
    probes = np.linspace(lo, hi, 17)
    probe_gaps = [
        closure_gap_kwh(float(x), route, e_density_Whkg, reserve, degradation,
                        invariant_controller)
        for x in probes
    ]
    if any(b > a + 1e-5 for a, b in zip(probe_gaps, probe_gaps[1:])):
        raise ArithmeticError("closure gap is not monotone on the bracket")

    for _ in range(100):
        mid = 0.5 * (lo + hi)
        gap_mid = closure_gap_kwh(mid, route, e_density_Whkg, reserve, degradation,
                                  invariant_controller)
        if gap_mid > 0:
            lo = mid
        else:
            hi = mid
        if hi - lo <= tolerance_kwh:
            break
    return 0.5 * (lo + hi)


def critical_density_Whkg(
    route: dict[str, Any],
    reserve: float = 0.10,
    degradation: float = 0.10,
    invariant_controller: bool = False,
    *,
    low: float = 1.0,
    high: float = 5000.0,
    iterations: int = 70,
) -> float:
    """Return the exact asymptotic pack-level density threshold for finite closure."""
    del low, high, iterations  # retained as compatibility-only keyword arguments
    available_fraction = usable_fraction(reserve, degradation)
    slope_at_unit_density = asymptotic_pack_slope(
        route, 1.0, invariant_controller
    )
    return slope_at_unit_density / available_fraction
