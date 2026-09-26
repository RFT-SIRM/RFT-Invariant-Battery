# RFT-Invariant-Battery

Research program for an invariant-driven battery-system architecture.

The project investigates a state-transition architecture:

`measure → state → invariant gate → allowed transition → execute → verify`

The 10,000-km calculation is a **vehicle/energy-system research model**, not a claim of a commercially achievable 10,000-km battery.

## Relationship to the RFT-SIRM research line

The project is conceptually related to the research pattern used in `Evgeny-Theorem` and `RFT-QPU-Sierpinski`: define a state, define an invariant/evidence condition, constrain transitions, and verify the result.

It does **not** import the Sierpiński spectral value `-8/9` as an energy coefficient, nor does it use the QPU model parameter `g_eff` as a battery parameter.

## Current result

At a deliberately high research sweep of 1,500 Wh/kg pack-level energy density:

- baseline 10,000-km run: 2.761 MWh nominal pack;
- adverse run: 3.205 MWh;
- bounded invariant-controller hypothesis: 2.716 MWh.

The difference between Run 1 and Run 3 is a **model assumption**, not experimental evidence.

## Evidence boundary

Established by this repository:
- deterministic reference model;
- reproducible 10,000-km scenarios;
- explicit assumptions;
- sensitivity to pack mass and energy density;
- auditable CSV outputs.

Not established:
- a physical 10,000-km battery;
- a new cell chemistry;
- a validated BMS controller;
- safety certification;
- patentability;
- experimental benefit of invariant-driven control.

## Suggested repository name

`RFT-Invariant-Battery`

Alternative: `RFT-Energy-Invariant`

The first is preferable if the intent is to keep the project aligned with the existing RFT-SIRM naming family.
