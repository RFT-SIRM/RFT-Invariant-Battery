# Independent Expert Review Package

This package is intended to make the model falsifiable and easy to review. Reviewers are asked to assess the implemented equations and evidence boundaries, not to infer a working battery from a graph analogy.

## Vehicle-energy and closure model

1. Are the force signs and unit conversions dimensionally correct for the declared 1-km segments?
2. Is the signed aerodynamic-drag convention appropriate for the stated wind convention?
3. Are the rolling-resistance, grade and route-sampling assumptions reasonable for a declared synthetic route?
4. Does the per-segment regeneration clipping introduce a bias, and what dynamic SOC / power-acceptance model should replace it?
5. Is the asymptotic pack-mass derivative correctly derived from the exact segment equation?
6. Are the strict finite-solution condition and bisection bracket valid for all supported scenario inputs?
7. Which public, measured drive cycles and vehicle datasets should be used for calibration?

## Battery engineering

8. What cell and pack parameters are required for a credible SOC/SOH, voltage, current, thermal and degradation model?
9. How should pack-level energy density, reserve, degradation and usable capacity be represented for a specific chemistry and duty cycle?
10. Which measured constraints are required for regenerative charging, current limits, thermal derating, module isolation and fault recovery?
11. What test programme is required before any controller benefit or safety claim could be made?

## Sierpiński graph and mathematical transfer

12. Does the finite SG2 graph construction and its unweighted combinatorial Laplacian match the intended graph convention?
13. What physical evidence would be required before replacing unweighted graph edges with thermal or electrical conductances?
14. Are the operator distinctions in `SCIENTIFIC_CONTEXT.md` sufficient to prevent transfer of SU(2), signless-Laplacian or QPU parameters into the battery equations?

## Intellectual property boundary

15. Which candidate technical details, if any, merit a separate prior-art search?
16. No conclusion about novelty, inventive step, ownership or patentability is made by this repository. Any such analysis requires qualified professional review.
