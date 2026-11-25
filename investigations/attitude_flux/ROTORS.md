# Compressor spin has an attitude budget

The corrected compressor model already charges rotor kinetic energy and dissipates
it into the warm system at shutdown. It does **not** resolve the angular-momentum
reaction on the craft. The packaged reference gives a useful scale for that
missing attitude requirement without running another thermodynamic cycle.

For each bank, `H = I_rotor omega = 2 E_rotor / omega`. All modules are assumed
to have longitudinal parallel shafts for this calculation. Their full-speed
momenta add if their rotation directions agree, or subtract for opposite handed
modules. The values below use the corrected-blade 364.97-day reference, whose
package mass/inertia register is available; they are not a new v1.0.1 release.

| Dive bank | Modules | Full-speed angular momentum, MN m s | Proposed opposite-handed pairs | Unpaired-module momentum, kN m s |
|---|---:|---:|---:|---:|
| 1 | 1,858 | 43.4021 | 929 | 0 |
| 2 | 422 | 12.6531 | 211 | 0 |
| 3 | 117 | 2.6474 | 58 | 22.6275 |
| 4 | 47 | 0.9292 | 23 | 19.7700 |
| Total | 2,444 | **59.6318** | 1,221 | **42.3976** conservative sum |

Pairing means independently driven compressor modules with matching opposite
blade/stator handedness, not reversing the motor of an unchanged compressor.
Equal-speed paired rotors can cancel momentum while retaining all their
compression work, hardware and **41.756 GJ of kinetic energy**. Starting, stopping
and throttle commands must remain synchronized. A one-percent signed momentum
imbalance across the paired machinery raises the conservative residual to
0.6383 MN m s; a failed bank or mismatched startup needs a separate fault response.
Odd module counts still leave a residual. No cancellation of those residuals
between different banks is credited here.

## If the craft simply absorbs the reaction

The current package register has axial inertia **4.0772e9 kg m²**. With zero
initial angular momentum and no external roll torque, an all-co-rotating
full-speed dive train implies body roll of **−0.01463 rad/s**, or **−0.838°/s**.
It cannot be treated as stationary merely because the motor forces are internal.
The conservative paired residual instead corresponds to **−0.000596°/s**.
The coast banks need the same bookkeeping: they carry 1.6799 MN m s with all
shafts co-rotating, or a 0.09226 MN m s residual with within-bank pairs. Their
odd module counts are proportionally more important.

These are full-speed angular-momentum bounds, not integrated roll angles or
actuator histories. The current saved cycle does not export the intermediate
rotor states needed to reconstruct exact motor torque versus time. Summing
nominal power divided by shaft speed would also be unsafe at zero speed.

The rigid-body energy check includes cross terms. If `I_all` includes rotor
inertia, `H_rel` is rotor momentum relative to the craft and `E_rel` its relative
kinetic energy, then an otherwise free craft has

```
Omega_body = -H_rel / I_all
E_inertial = E_rel - H_rel^2 / (2 I_all).
```

It would be wrong to add body rotational energy to the unchanged relative rotor
energy: the rotors' inertial speeds change too. Here the correction is only
0.436 MJ versus 41,756 MJ of dive-rotor energy. No primary energy credit is taken;
the practical concern is attitude and supports, not a meaningful payoff change.
Tests independently sum inertial-frame energy and momentum of body plus rotors.

## Pointing and gyroscopic torque

The implemented rotating-air equatorial orbit requires up to **0.0011347 rad/s**
rotation of the atmosphere-relative velocity heading during the dive pump window.
An all-co-rotating longitudinal train would therefore introduce a full-speed
gyroscopic moment up to **67.66 kN m** when that heading changes transversely.
Using the same tail lever arm and thrust as the inlet audit, this is equivalent
to **0.362° of tail thrust-vector deflection**. It is not automatically additive
to the inlet moment: their vectors, timing and actuators must be resolved.
With ideal synchronized pairs, the conservative odd-module bound is 48.1 N m.

The pointing rate is calculated from `cross(v_air, d(v_air)/dt)/|v_air|²`;
finite-differencing the independently reconstructed heading verifies it. This
is the existing equatorial forcing, not a validated sun-synchronous flight
trajectory. Shaft axes, bearings, local motor-reaction paths and gyroscopic
couples also load the structure even when total momentum cancels.

The result gives #6/#13 a concrete layout/control requirement: record each
module's handedness and shaft axis, pair its speed command, carry residual
angular momentum into the attitude model, and explicitly handle a missed pair.
No reaction wheels, gimbals, extra frames or redundancy are supplied for free.
The primary thermodynamic model and published design are unchanged.

```
.venv/bin/python -m investigations.attitude_flux.rotors
.venv/bin/python -m pytest -q tests/test_rotor_momentum.py
```

[Numerical register](rotor_results.json) retains source/package hashes and the
bank-by-bank calculation. This extends the [inlet-flux audit](README.md);
it does not replace the remaining force/moment maps, structure or controlled
six-degree-of-freedom flight model.
