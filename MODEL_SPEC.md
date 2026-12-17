# Model Specification

## 1. Scope

The reference model estimates whether a nominal pack capacity can close a 10,000-km synthetic vehicle-energy balance when pack mass itself increases route energy demand. It is a one-dimensional longitudinal model sampled in 1-km segments. It is not a cell model, a validated drive-cycle model or a vehicle-performance prediction.

## 2. Route construction

For every 1-km segment, the generator samples:

- vehicle speed from one of three speed classes;
- signed headwind (positive means headwind);
- ambient temperature;
- rain indicator;
- signed road grade.

The sampled grade sequence is mean-centred, so the synthetic route has zero net elevation change. This does not make it a measured or geographically realistic route. Air density is calculated from the ideal-gas relation at fixed sea-level pressure. Rain increases the rolling-resistance coefficient by the declared model factor.

The route generator is deterministic for a fixed random seed.

## 3. Force and energy equations

Let:

- \(m_v\) be vehicle mass before the battery pack;
- \(E_p\) be nominal battery-pack energy in kWh;
- \(\rho_p\) be pack-level specific energy in Wh/kg;
- \(g\) be gravitational acceleration;
- \(C_{rr,i}\) be the effective rolling-resistance coefficient;
- \(s_i\) be signed road grade;
- \(C_dA\) be drag area;
- \(\rho_{air,i}\) be air density;
- \(v_i+w_i\) be signed air-relative speed, with positive \(w_i\) denoting headwind.

Pack mass and total vehicle mass are

\[
m_p = \frac{1000 E_p}{\rho_p},
\qquad m_i = m_v + m_p.
\]

For segment \(i\), the longitudinal force is

\[
F_i = m_i g(C_{rr,i}+s_i)
+ \frac12 \rho_{air,i} C_dA (v_i+w_i)|v_i+w_i|.
\]

The signed aerodynamic term permits a sufficiently strong tailwind to assist motion. Since each segment is 1 km, wheel-energy magnitudes in kWh are \(F_i/3600\). Define positive wheel energy and downhill-braking energy as

\[
W_i^+ = \frac{\max(F_i,0)}{3600},
\qquad
B_i^- = \frac{\max(-F_i,0)}{3600}.
\]

The auxiliary energy for one segment is power in kW divided by speed in km/h. The model uses a baseline 1.2 kW plus declared temperature- and speed-dependent terms.

With drive efficiency \(\eta_d=0.92\), regenerative-credit efficiency \(\eta_r=0.70\), and a distribution-loss surcharge \(\alpha=0.06\), the segment battery demand is

\[
e_i = \max\left(
\frac{W_i^+}{\eta_d}
+ E_{aux,i}
+ \alpha W_i^+
- \eta_r B_i^-,
0\right).
\]

The modeled route energy is

\[
E_{route}(E_p)=\sum_i e_i.
\]

**Regeneration convention:** surplus regenerative energy is clipped at zero within each 1-km segment; it is not carried as stored SOC into later segments. This avoids treating a segment's excess braking energy as an unlimited credit, but it is not a dynamic battery simulation.

## 4. Pack-mass closure

The usable fraction of nominal capacity is

\[
f_u=(1-r)(1-d),
\]

where \(r=0.10\) is operational reserve and \(d=0.10\) is the degradation allowance. The closure equation is

\[
E_{route}(E_p)=f_u E_p.
\]

`required_pack_kwh()` first tests the analytical asymptotic condition and then solves the closure equation by bisection. It distinguishes two different failure states:

- `InfeasiblePackError`: the asymptotic energy-demand slope is at least \(f_u\), so no finite pack solution exists under this model.
- `PackSearchLimitError`: the asymptotic condition admits a finite solution, but the root is above the configured numerical search bound (default: \(10^9\) kWh). This is a solver bound, not a physical infeasibility result.

The solver also checks the sampled closure gap for monotonicity on the bracket before accepting the bisection result. It never silently returns the configured search ceiling as a solution.

## 5. Exact asymptotic feasibility condition

Write

\[
a_i=g(C_{rr,i}+s_i).
\]

For a sufficiently large pack, a segment with \(a_i>0\) has positive wheel force and contributes linearly with pack mass. A segment with \(a_i<0\) eventually has net segment demand clipped to zero under the stated segment convention. Therefore the model's exact asymptotic slope is

\[
\frac{dE_{route}}{dE_p}
=
\frac{1000}{3600\rho_p}
\left(\frac1{\eta_d}+\alpha\right)
\sum_i\max(a_i,0).
\]

A finite closure requires this slope to be strictly less than \(f_u\). The corresponding route-specific threshold is

\[
\rho_{crit}
=
\frac{1000}{3600 f_u}
\left(\frac1{\eta_d}+\alpha\right)
\sum_i\max(a_i,0).
\]

At or below this threshold, no finite pack-capacity root exists under this model. The result depends on the synthetic route, reserve/degradation settings, efficiencies, rolling-resistance convention and the per-segment regeneration clipping. It is not a material constant.

The analytical slope is cross-checked in tests against finite differences at large pack capacities. Feasibility is separately checked by attempting the root solve below and above the threshold.

## 6. Controller sensitivity — not a physical claim

The optional `invariant_controller` toggle changes only the assumed surcharge from 6% to 4.5% of positive wheel energy (a 25% reduction of that surcharge). No physical controller, measured loss channel or hardware data currently supports this value. Its only role is to expose the effect of this declared software hypothesis on the energy-closure calculation.

## 7. Sierpiński graph diagnostics

`src/sierpinski_graph.py` builds the finite two-dimensional SG2 gasket using the same recursive three-copy convention and deterministic vertex ordering as the SG2 graph implementation in `RFT-QPU-Sierpinski`.

For refinement level \(m\),

\[
|V_m|=\frac{3^{m+1}+3}{2},\qquad
|E_m|=3^{m+1},\qquad
|F_m|=3^m\quad(m\ge1).
\]

The module computes the **unweighted combinatorial Laplacian** \(L=D-A\), its degree sequence and eigenvalues. The reported \(\lambda_2\) is the first nonzero eigenvalue of this graph Laplacian.

This operator is not the signless Laplacian \(D+A\) in Phi-Genesis, and not the SU(2)-transport Hamiltonian in Evgeny's Theorem or RFT-QPU-Sierpinski. Its eigenvalues are graph-connectivity diagnostics only. They are not thermal conductances, electrical conductances, battery capacity coefficients or BMS control parameters.

## 8. Known omissions

The current implementation does not include:

- measured geographic routes, drive cycles, acceleration transients or altitude profiles;
- cell electrochemistry, OCV/SOC curves, current/voltage limits or power constraints;
- dynamic SOC and charge acceptance;
- calibrated pack thermal dynamics, coolant flow or module-to-module temperature gradients;
- resistance growth and empirical degradation laws;
- module imbalance, contact resistance, wiring losses or converter dynamics;
- safety interlocks, fault injection, isolation and recovery implementation;
- measured vehicle/pack parameters or experimental validation.

The numerical outputs must remain labelled as exploratory model results until these omissions are addressed with appropriate data and testing.
