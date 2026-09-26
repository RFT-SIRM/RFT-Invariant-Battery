# Model Specification

## State variables

The future full controller state is intended to contain:

`E_i, SOC_i, SOH_i, T_i, R_i, A_i` for each module `i`, plus global pack state `G`.

A transition is admissible only when the declared system invariants and safety constraints remain satisfied.

## Current 10,000-km model

The present reference implementation is intentionally narrower:
- longitudinal vehicle energy;
- rolling resistance;
- aerodynamic drag;
- road grade;
- regenerative braking;
- auxiliary load;
- temperature correction;
- pack-mass feedback;
- reserve and degradation factors.

Pack mass is calculated from:

`m_pack = E_nominal / rho_pack`

where `rho_pack` is pack-level Wh/kg.

## Controller hypothesis

The current controller experiment does not claim a new physical law. It introduces a named, bounded model component:
- 6% of positive wheel-energy is treated as avoidable distribution/conversion loss;
- invariant-driven control reduces that component by 25%.

This parameter must be replaced by measured hardware data before any engineering claim is made.

## Required next layer

The next model should add per-module:
- SOC/SOH;
- internal resistance;
- temperature;
- current limits;
- converter efficiency;
- module isolation;
- fault injection;
- state-transition invariant checking.
