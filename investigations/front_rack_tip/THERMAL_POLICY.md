# Explicit temperature policy, separate from mass payoff

Issue #26 supplies an offline score/constraint interface and its sensitivity
analysis. It is ready for a caller with a justified peak edge temperature.
The [expanded conditional search](EXPANDED_SEARCH.md) applies it with an explicit
imposed heat-deposition scenario. Flight interpretation still requires the
reacting-inlet boundary in #9; no guessed factor is silently selected as truth.

## Material and limit disposition

Use dense sintered alpha-SiC (SSiC) as the reference material family, rather than
silicon-infiltrated SiSiC or a carbon-fiber composite. This identifies a family,
not a qualified supplier lot or a manufactured 30 m plate. CeramTec distinguishes
SSiC and SiSiC and lists 1800°C for SSiC **under inert gas**. That number cannot be
used as a reusable limit in reacting oxygen-bearing intake gas.
[Manufacturer material description](https://www.ceramtec-industrial.com/en/materials/silicon-carbide).

NASA's oxidation work distinguishes protective silica formation from active
oxidation producing volatile SiO. Temperature, oxygen potential and surface
history affect that transition. A single universal melting temperature does not
address this failure mechanism. The scoop also needs atomic-oxygen/catalytic,
stress and cycling evidence that those studies do not provide.
[NASA, Hysteresis in the Active Oxidation of SiC](https://ntrs.nasa.gov/citations/20120000845).

Retain **1000 K as the provisional study limit**, with preferred-margin onset
900 K. This is a conservative numerical policy choice relative to the industrial
inert-gas figure, **not a demonstrated safe temperature in this inlet**. No service
life, coating benefit or oxidation immunity is credited. Also evaluate 1200 and
1400 K as explicitly unqualified policy scenarios. Broader qualification remains
[#9](https://github.com/AlanCoding/atmo-scoops/issues/9).

The offline solid model uses both [NIST alpha-SiC caloric intervals](https://webbook.nist.gov/cgi/cbook.cgi?ID=C409212&Table=on&Type=JANAFS),
298–1000 and 1000–4000 K. Its continuous enthalpy join avoids confusing the
1000 K coefficient boundary with a physical phase transition. The primary cycle
still has the earlier cp clamp above 1000 K; the saved first-rack bulk peak is
865 K, so this investigation does not change its stored-energy accounting.
Thermal conductivity is independently varied 20–80 W/(m K), rather than treating
a supplier's unspecified-temperature conductivity as high-temperature truth.

## Objective and hard constraint

For `z=max(0,(T_edge−T_on)/(T_lim−T_on))`, use

`J = physical_payoff_days + D0 [z/(1−z)]²`, with `T_edge < T_lim`.

The reference weight D0 is one synthetic day. The penalty is a preference for
thermal margin, not a prediction of maintenance time or lost production.
`penalty.score()` returns physical payoff, penalty, total score, temperature
margin, derivative, feasibility and the complete policy separately. The outer
optimizer must use the temperature margin as a constraint and still require all
ordinary cycle constraints; minimizing the score alone is insufficient.

At 900, 950, 990 and 999 K the reference penalty is respectively 0, 1, 81 and
9801 days. For the axial f=0.1 example, T_edge=984.975 K, the physical 279.044-day
payoff becomes a **311.027-day preference score**, including a 31.983-day penalty.
It remains a 279.044-day gas-production calculation. At f=0.3, 1287.3 K, the
1000 K policy rejects the candidate outright.

A numerical detail prevents infinities during infeasible finite differences:
above z=1−10⁻⁴ the code uses the quadratic Taylor continuation of the barrier.
Value and first derivative are continuous (also second derivative at the join).
This only regularizes the singularity within 0.01 K of the reference cap; the
hard constraint remains. The analytical barrier diverges, while the implemented
extension stays finite at and above the limit. Returned metadata exposes when
that extension was used. It is never permission to buy a temperature violation.

## Sensitivity and verification

The saved [108-case sweep](penalty_sensitivity.json) spans three limits, two onset
margins, three weights and six edge-deposition cases. At f=0.1, changing weight
from 0.1 to 1 to 10 changes the reference penalty from 3.20 to 31.98 to 319.83
days. Raising the limit to 1200 K with a 1100 K onset removes it altogether.
That large policy dependence is the result to expose, not hide in a new payoff.

Tests cover monotonicity, zero/onset continuity, hard rejection, the finite
continuation, independent physical payoff and invalid policies. Reproduce:

```sh
PYTHONPATH=. .venv/bin/python investigations/front_rack_tip/run_penalty.py
.venv/bin/python -m pytest -q tests/test_thermal_penalty.py
```

Neither this sweep nor the [axial solid calculation](AXIAL_MODEL.md) is a new
optimized spacecraft. Expanded constrained searches are separately gated in #27.
