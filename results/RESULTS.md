# Three-run result summary

Target: 10,000 km on one charge.

Common assumptions:
- 10% operational reserve.
- 10% degradation allowance.
- 1,500 Wh/kg **pack-level** energy density for this research sweep.
- 92% traction-path efficiency.
- 70% recovery credit on negative-grade energy.
- 1.2 kW baseline auxiliary load plus temperature/speed dependent auxiliaries.
- Vehicle and route parameters are explicitly defined in `src/simulate.py`.

| Run | Scenario | Controller | Required pack | Route energy | Pack mass |
|---|---|---|---:|---:|---:|
| 1 | baseline | off | 2.761 MWh | 2.236 MWh | 1.841 t |
| 2 | adverse | off | 3.205 MWh | 2.596 MWh | 2.137 t |
| 3 | baseline | invariant hypothesis | 2.716 MWh | 2.200 MWh | 1.811 t |

Run 3 is **not** evidence that the invariant architecture works physically. It is a bounded software-model hypothesis: a modeled 6% avoidable distribution/conversion-loss component is reduced by 25%. The purpose is to measure whether such a control mechanism would matter if independently demonstrated.

The three runs are not three independent proofs of a battery technology. They are reproducible model scenarios designed to expose sensitivity to route severity and to test the controller hypothesis without treating any Sierpiński spectral invariant as an energy coefficient.
