# Finite-thrust circularization and a bounded return attempt

The tested carrier reaches a near-circular 2,000 km orbit in **66.2825 hours**,
using **4.4859% of its original mass as propellant**. A 5% initial fuel allocation
then runs out 7.2652 hours into the return. This is a completed numerical
investigation with a failed mission candidate, not a completed delivery system.
No delivered-payoff number is assigned.

## Model and accounting

The initial state matches the scoop at apogee in an 85 × 2,000 km orbit,
inclination 99.3513°. Initial wet mass is normalized to one kilogram. The
reference allocates 50% to power/propulsion hardware, 35% to liquid payload,
5% to propellant and 10% to other dry hardware. These fractions are declared
capabilities, not engineered packages. Isp is 1,811.98 s, efficiency 60% and
power-specific mass 9.667 kg/kW, inherited from the protected-carrier comparison.

The propagator carries Cartesian position/velocity, decreasing mass, specific
orbital work/angular momentum, total vehicle orbital energy/angular momentum,
electricity and incident kinetic-energy column. Atmosphere corotation and a
stowed ballistic coefficient of 1,000 kg/m² are retained. Power is available
above 400 km only. The fixed Sun lies normal to the orbital plane: this is a
favorable no-eclipse case, not a seasonal illumination prediction. Thermal
protection, deployment hardware, cryogenic holding and docking remain unsized.

An orbit-vector feedback objective penalizes semimajor axis, eccentricity-vector
and plane-normal error. Its exact Cartesian velocity gradient gives the thrust
direction. Near zero gradient, thrust/power/fuel are reduced together through a
continuous throttle, avoiding division by an effectively zero steering vector.
The initial unregularized full-thrust implementation failed numerically and is
not interpreted as a physical infeasibility. Real throttle capability remains
an assumption.

This is a simple Lyapunov-style orbit-shape controller, **not an implementation
or validation of the published Q-law**, and not an optimized transfer. The
[Petropoulos orbit-transfer work](https://ntrs.nasa.gov/citations/20070024819)
explicitly distinguishes orbit-element transfer from targeting true anomaly.
Our controller has the same important scope restriction: matching the orbit's
shape does not establish rendezvous at the correct epoch and phase.

The stopping tolerance is 1 km in semimajor axis and radius-scaled eccentricity
and plane errors. The outbound endpoint has about 882 m semimajor-axis error
and 1,000 m radius-scaled eccentricity error. This is a near-circle, not a
mathematically exact circle or a docking state. First return perigees are
106.85, 151.33, 196.75 and 243.15 km, so the carrier must still survive several
atmospheric encounters.

At notional offload, payload leaves with the vehicle's current velocity. Its
orbital energy and angular momentum are removed in proportion to its mass;
there is no free impulse. The remaining carrier retains the same installed
power and its remaining propellant. This transaction checks accounting but does
not supply a rendezvous or transfer mechanism.

For changing vehicle mass, integrated orbital ports are

```
d(m E)/dt = m v·a_non_gravitational + E dm/dt
d(m H)/dt = m r×a_non_gravitational + H dm/dt
```

The specific work/torque ledgers are checked independently. These are vehicle
orbital-mechanics balances, not a complete exhaust/plasma energy model.

## Return and numerical limits

After offloading 35% payload, only 0.5141% of original mass remains as fuel in
the 5% case. It is exhausted while the return orbit is still far from the target:
about 702 km semimajor-axis error and 855 km radius-scaled eccentricity error.
That candidate fails before rendezvous is considered. More favorable steering
might spend less fuel; this failure is not a minimum-fuel impossibility proof.

A second attempt reallocates 5% payload to fuel (10% fuel, 30% payload), keeping
initial wet mass and installed power unchanged. Its return reaches the fixed
250,000-RHS resource limit. The result register retains the last RHS diagnostics,
explicitly distinguished from an accepted terminal state. No longer integration
or relaxed physical tolerance is substituted. The return's physical feasibility
under this controller remains unresolved.

Reducing maximum step from 30 to 20 seconds changes outbound transfer time by
about **0.000410 s**, and fuel fraction by less than 7×10⁻¹². Independent energy
and angular-momentum checks and the gradient finite-difference test accompany
this refinement. Numerical reproducibility does not qualify the carrier.

## Disposition

Issue #11 remains open. The next delivery study needs a bounded phase-aware
transfer/return policy, a complete fuel allocation, and actual protected-carrier
power/thermal/storage hardware. A periodic delivery service also needs cadence,
fleet size, depot/scoop rendezvous and replenishment accounting. Neither an
impulsive circularization surcharge nor this failed return supports a new
circular-apogee delivered payoff.

Reproduce with `.venv/bin/python -m investigations.apogee_departure.transfer_run`;
the runner refuses to overwrite `transfer_results.json`. Exact inputs, summaries,
source hashes and bounded failures are retained there. `transfer_curves.npz`
contains deliberately decimated presentation histories; conservation uses the
integrated ledgers, not quadrature of those sparse samples. Focused validation:
`.venv/bin/python -m pytest -q tests/test_delivery_transfer.py`.
