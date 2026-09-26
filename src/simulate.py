"""
RFT-Invariant-Battery reference model.

Research model only. It is deliberately transparent and deterministic.
No claim is made that this model predicts a production vehicle.
"""
from __future__ import annotations
import numpy as np

G = 9.81

def make_route(seed: int, scenario: str = "baseline", n_km: int = 10_000):
    rng = np.random.default_rng(seed)
    if scenario == "baseline":
        base_mass, cda, crr, probs = 2200.0, 0.60, 0.010, [0.15, 0.55, 0.30]
    elif scenario == "adverse":
        base_mass, cda, crr, probs = 2300.0, 0.66, 0.011, [0.20, 0.50, 0.30]
    elif scenario == "optimized":
        base_mass, cda, crr, probs = 1600.0, 0.45, 0.007, [0.20, 0.50, 0.30]
    else:
        raise ValueError("unknown scenario")

    types = rng.choice(3, n_km, p=probs)
    speeds = np.where(types == 0,
                      rng.normal(45, 8, n_km),
                      np.where(types == 1,
                               rng.normal(85, 12, n_km),
                               rng.normal(115, 10, n_km)))
    speeds = np.clip(speeds, 20, 140)
    wind = rng.normal(0, 8, n_km)
    temp = rng.normal(15, 12, n_km)
    rain = rng.random(n_km) < (0.18 if scenario == "adverse" else 0.12)
    grade = rng.normal(0, 0.010 if scenario == "adverse" else 0.008, n_km)

    rho = 1.225 * (1 - 0.003 * (temp - 15))
    crr_eff = crr * (1 + 0.12 * rain)
    v = (speeds + wind) / 3.6

    return {
        "base_mass": base_mass,
        "CdA": cda,
        "Crr": crr,
        "speed_kmh": speeds,
        "temp_C": temp,
        "rain": rain,
        "grade": grade,
        "rho": rho,
        "v_ms": v,
        "F_roll_perkg": G * crr_eff,
        "F_grade_perkg": G * grade,
        "F_aero": 0.5 * rho * cda * v * v,
        "aux_kwh_per_km": (1.2 + 0.015*np.abs(temp-20)
                           + 0.003*np.maximum(speeds-80, 0)) / speeds,
        "temp_factor": (
            1
            + 0.0008*np.maximum(10-temp, 0)**1.3
            + 0.0005*np.maximum(temp-30, 0)**1.2
        ),
    }

def energy_kwh(pack_kwh: float, route: dict, e_density_Whkg: float,
               invariant_controller: bool = False) -> float:
    pack_mass = pack_kwh * 1000.0 / e_density_Whkg
    mass = route["base_mass"] + pack_mass

    force = (mass * (route["F_roll_perkg"] + route["F_grade_perkg"])
             + route["F_aero"])
    wheel = np.maximum(force, 0.0) / 3600.0
    regen = np.maximum(-force, 0.0) / 3600.0

    traction = wheel / 0.92
    regen_credit = 0.70 * regen
    aux = route["aux_kwh_per_km"]

    # Explicitly bounded controller hypothesis:
    # reduce only a modeled 6% distribution/conversion loss by 25%.
    avoidable = 0.06 * wheel
    if invariant_controller:
        avoidable *= 0.75

    return float(np.maximum(
        (traction + aux - regen_credit + avoidable) * route["temp_factor"],
        0.0
    ).sum())

def required_pack_kwh(route: dict, e_density_Whkg: float = 1500.0,
                      reserve: float = 0.10, degradation: float = 0.10,
                      invariant_controller: bool = False) -> float:
    usable_factor = (1-reserve) * (1-degradation)
    lo, hi = 100.0, 10000.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if energy_kwh(mid, route, e_density_Whkg,
                      invariant_controller) <= mid * usable_factor:
            hi = mid
        else:
            lo = mid
    return hi

if __name__ == "__main__":
    for label, seed, scenario, controller in [
        ("Run-1 baseline", 1101, "baseline", False),
        ("Run-2 adverse", 2202, "adverse", False),
        ("Run-3 invariant-controller", 3303, "baseline", True),
    ]:
        route = make_route(seed, scenario)
        pack = required_pack_kwh(route, 1500.0,
                                 invariant_controller=controller)
        e = energy_kwh(pack, route, 1500.0, controller)
        print(label, f"pack={pack:.3f} kWh", f"energy={e:.3f} kWh",
              f"mass={pack*1000/1500:.1f} kg")
