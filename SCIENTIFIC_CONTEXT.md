# Scientific Context and Transfer Boundaries

This repository is part of the RFT-SIRM research line, but it does not merge the distinct mathematical operators or physical models used in the related projects.

## 1. Sierpiński graph geometry: what is reused

The SG2 graph construction follows the recursive three-copy convention used in the `RFT-SIRM/RFT-QPU-Sierpinski` graph module. The finite graph counts agree with the Sierpiński-gasket definitions used in `Evgeny-Theorem`:

\[
|V_m|=(3^{m+1}+3)/2,\quad |E_m|=3^{m+1},\quad |F_m|=3^m.
\]

At level 1 this gives 6 vertices, 9 edges and 3 elementary faces; at level 5 it gives 366 vertices, 729 edges and 243 faces. The battery repository independently constructs the unweighted combinatorial Laplacian \(L=D-A\) on that finite graph and reports its graph spectral gap.

The present graph calculation is strictly topological / graph-theoretic. No electrical, thermal or mechanical edge weights have been measured or fitted.

## 2. Evgeny's Theorem: SU(2) fourth-moment identity

`Evgeny-Theorem` studies non-commuting SU(2) edge transports on Sierpiński-gasket graphs and compares them with a commuting control configuration. Its principal Lean 4 theorem is

\[
\Delta_m(H^4,\theta)
=\operatorname{Tr}(H_C^4)-\operatorname{Tr}(H_{C'}^4)
=-16(3^{m-1}+1)\sin^2(\theta/2).
\]

The normalized limit is \(-16\sin^2(\theta/2)/9\), equal to \(-8/9\) at \(\theta=\pi/2\). The theorem is a spectral trace identity for the specified SU(2) graph operators. It is not a battery energy balance, a constitutive law or a coefficient for capacity, efficiency, resistance or heat transfer.

The battery package therefore does not insert \(-8/9\), the trace defect, or any higher-moment value into the vehicle-energy equations.

## 3. Phi-Genesis: a different signed/signless Laplacian problem

`Phi-Genesis` studies the least eigenvalue of a recursively defined Sierpiński signless Laplacian \(Q_N=D_N+A_N\), together with a signed local-face matrix that is gauge-conjugate to it. Lean 4 proves convergence of the least-eigenvalue sequence and an exact rational interval of width \(2\cdot10^{-36}\) for the limit, as well as a uniform lower bound and a quadratic root-shift result for the selected Schur roots.

The battery graph diagnostic uses \(L=D-A\), the ordinary **combinatorial** Laplacian. It is not the \(D+A\) signless operator in Phi-Genesis. The limiting eigenvalue in Phi-Genesis is not transferred to the energy model or interpreted as a battery parameter.

## 4. RFT-QPU-Sierpinski: ideal quantum graph and hardware models

`RFT-QPU-Sierpinski` contains two peer geometry alternatives: SG2 and SG3. It studies SU(2) edge transports, graph Hamiltonians, ideal spectra, projected controls and exploratory hardware mappings. The QPU repository explicitly distinguishes numerical model output from fabricated or measured hardware.

This battery project reuses the SG2 recursive graph geometry only. It does not reuse the QPU Hamiltonian's spectral gaps, \(g_{\mathrm{eff}}\), exchange coefficients, Floquet screens, thermal estimates or transmon parameters. Those quantities describe different degrees of freedom and assumptions.

## 5. What a future physical graph model would require

A physically meaningful battery network would need independently defined nodes and edges tied to actual hardware:

- nodes: cells or modules with measured SOC, SOH, temperature and internal resistance;
- edges: measured electrical / thermal coupling, wiring, contact and converter properties;
- constraints: manufacturer current, voltage, temperature and isolation limits;
- state transitions: calibrated charge/discharge and fault/recovery dynamics;
- validation: cell tests, pack tests, thermal tests and independent replication.

Only after these quantities are specified could a weighted graph operator be constructed and compared with the abstract SG2 graph. Graph geometry alone cannot establish a physical benefit.
