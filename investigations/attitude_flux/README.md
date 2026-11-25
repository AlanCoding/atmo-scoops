# The mouth transfers angular momentum as well as gas

The packaged craft has its CM 107.255 m behind the mouth. A small incidence error
therefore gives captured air an angular-momentum flux about that CM. This term
must appear in the flight model even if the CM is well forward of the geometric
midpoint. The result is a component milestone for
[#13](https://github.com/AlanCoding/atmo-scoops/issues/13), not a verdict that the
complete craft is unstable or uncontrollable.

## Control volume, sign and independent check

Let body x point from mouth to tail. Positive `theta` rotates that axis
counterclockwise away from the incoming air. The inlet center is at
`r = (−l,0)` relative to CM. In body axes the incoming relative velocity is
`u = (V cos(theta), −V sin(theta))`. Thus the incoming angular-momentum flux is

`mdot (r × u)_z = +mdot l V sin(theta)`.

The positive sign amplifies a positive incidence error when considered alone.
Moving the CM forward reduces `l`, but does not change that sign unless the CM
passes the capture plane. Redirecting air inside the craft does not erase its
incoming angular momentum; it transfers momentum between gas and structure.
External surface moments, outgoing streams, time-varying inertia, gas motion and
controls belong in the full balance.

An independent exact fixture captures a finite particle at the mouth and leaves
it attached there. With reduced mass `mu = M dm/(M+dm)`, its new inertia and
angular momentum about the **new** CM are

`I_new = I + mu l²`,

`H_new = I omega + mu l V sin(theta)`.

The test computes those quantities independently from the shifted positions and
velocities of both bodies. In the differential limit it recovers the flux and
the inertia-growth term. This prevents a sign error or confusion between moments
about the old and new CM. The particle fixture is not the gas-storage geometry.

Choose the control volume consistently when coupling to CFD: a solid-only
wetted-force calculation and a craft-plus-contained-gas momentum balance are
different formulations. **Do not add this flux again if an equivalent resolved
intake force/torque has already been charged.**

## Saved-admission perturbation screen

The source is the corrected compressor-blade cycle, with unchanged saved gas
admission and equatorial atmosphere-relative speed. The
[package register](../packaged_geometry/README.md) supplies dry pitch/yaw inertia
about CM. This calculation isolates the incremental inlet term around an
otherwise tracked nominal heading:

`I theta_ddot = K(t) theta`, where `K(t) = mdot(t) V(t) l`.

There is no invented aerodynamic restoring derivative or damping. The nominal
attitude-tracking torque is not solved here. Initial error is 0.01°, initial
incremental angular rate zero, and the interval is −600 to +600 seconds.

| Quantity | Component-screen result |
|---|---:|
| Held dry pitch/yaw inertia | 1.534 × 10¹¹ kg m² |
| Peak inlet coefficient | 34.84 MN m/rad |
| Peak constant-coefficient growth timescale `sqrt(I/K)` | 66.35 s |
| Inlet moment at 1° incidence, peak admission | 0.608 MN m |
| Final/initial angle in this isolated linear screen | 77.88 |
| 0.01° initial error at +600 s | 0.779° |
| Equivalent tail lateral force to cancel the peak 1° inlet moment | 2.845 kN |
| Equivalent tail thrust-vector deflection at 50.105 kN total thrust | 3.254° |

After admission stops, the uncorrected angular rate persists, explaining the
continued growth after the pressure pulse. The 77.88 factor is **not** a computed
flight stability margin: real aerodynamic moments, controls and flexible dynamics
are excluded. A 1° initial perturbation would leave the small-angle domain, so
the reported example deliberately uses 0.01°.

Canceling the moment with tail gimbal motion also changes the translational
force and must be co-solved with orbital restoration. Alternatively, a pure
differential-thrust couple at the hull radius would need 76.6% of the theoretical
`T R` authority at 1° peak incidence. That assumes suitable independently
throttled heads and ignores the already unsolved tail-footprint/plume problem.
Neither calculation supplies free attitude-control hardware or an accepted
control law.

Even placing every retained fluid kilogram at the furthest axial/radial bound
adds at most 0.228% of this dry inertia in the saved cycle. Held inertia is
therefore an adequate first isolation of the inlet term; it does not justify
omitting fluid angular momentum, slosh or rotor gyroscopic coupling in a complete
model. A halved integration step and tighter tolerance change final angle by
4.84e-8 relative. The constant-flux limit is independently checked against
`theta(t)=theta0 cosh(sqrt(K/I) t)`.

![Inlet flux contribution and incremental attitude error](inlet_flux.png)

## Evidence and remaining flight model

The [rotor-momentum audit](ROTORS.md) separately quantifies compressor spin
reaction and gyroscopic loads: 59.63 MN m s for co-rotating dive machinery,
with opposite-handed module pairing proposed to reduce the net momentum.
Rotor energy stays charged; pairing and fault control still require engineering.

[Eke, NASA/CR-1998-208246, Chapter 2](https://ntrs.nasa.gov/api/citations/19980210404/downloads/19980210404.pdf)
derives translational and rotational equations for systems exchanging mass.
It supports retaining flux, inertia and internal-flow terms; its rocket examples
do not supply this scoop's aerodynamic coefficients. The simple inlet expression
and particle check above are derived explicitly for the present geometry.

[Kent, Roberts and Crisp's ABEP geometry study](https://research.manchester.ac.uk/en/publications/how-atmosphere-breathing-electric-propulsion-impacts-spacecraft-g/)
also identifies forward intake-induced pressure-center shifts as an attitude
design concern. Its institutional abstract establishes that issue, not a
validated derivative for our deeper, much larger scoop. The linked full
manuscript was inaccessible during this review, so no detailed coefficients are
taken from it.

The next coupled flight analysis needs inlet/spillage and exterior force/moment
maps, actual fin/skirt geometry, control allocation and saturation, full finite
steering relative to the body, moving fluid inertia, rotor angular momentum,
structure and deployment loads. Shell pressure membrane mass alone does not
establish buckling strength. [NASA SP-8007 Rev 2](https://ntrs.nasa.gov/api/citations/20205011530/downloads/20205011530%20Rev%202FINALa%201-2023.pdf)
specifically treats imperfection, boundary and load-distribution sensitivity;
its criteria must be applied to a selected shell/stiffener/hatch construction.
No generic shell coefficient or stability credit is introduced here.

```
.venv/bin/python -m investigations.attitude_flux.run
.venv/bin/python -m investigations.attitude_flux.report
.venv/bin/python -m pytest -q tests/test_attitude_flux.py
```

Exact source hashes, angle history, moment/authority arithmetic and tighter check
are in `results.json`; the input pulse is in the fingerprinted `forcing.npz`.
No primary cycle or published asset changes.
