# A protected carrier can raise perigee over several returns

The [first-return study](README.md) did not rule out electric delivery. It showed
that an **unprotected** carrier cannot be assumed to jump from the scoop's
85 km perigee to a 250 km keep-out orbit immediately, using the inherited
power-specific masses. This follow-up explicitly allows a carrier to stow its
arrays and tolerate further atmospheric encounters while it raises perigee.

Under the same favorable propulsion assumptions, the tested trajectories reach
250 km osculating perigee in **3.86–6.75 hours**, after two to four actual returns.
This removes an instantaneous-departure assumption. It does not yet establish
a protected vehicle, circular delivery, return trip or delivered payoff.

## Finite thrust and carried propellant

The calculation starts at apogee, matched to an 85 × 2,000 km scoop orbit. It
integrates three-dimensional position/velocity, declining propellant mass,
thrust work/torque and aerodynamic work/torque. The plane inclination is
99.3513°; the atmosphere rotates with Earth. Density uses the model's reference
atmosphere, with no weather or J2 perturbation in this short screen.

Thrust follows the instantaneous gradient that raises osculating perigee. It
is withheld below 400 km, allowing the carrier to stow before 200 km and unfold
on ascent. Recorded transit times across that band are at least **329 s**,
longer than the declared 100 s motion allowance. This is a timing screen, not
deployment mechanics or lifetime qualification. Generation while deployed is
assumed continuously sunlit, with no battery; eclipse and Sun pointing are not
yet included.

Isp is 1,811.98 s, efficiency 60%, and power hardware is 9.667 kg/kW including
thrusters, bus and solar arrays. Those are inherited capabilities, not new
measurements. Initial mass is normalized so no arbitrary tug size is needed:

```text
initial thrust acceleration = power_mass_fraction × 2 eta / (v_exhaust alpha)
mass rate = −thrust / v_exhaust
```

Initial power-hardware fractions of 50% and 80% are compared. Five percent
is allocated to propellant; the remaining **45% or 15%** must accommodate all
payload, tanks, structure, protection, mechanisms and other equipment. Those
packages have not been sized. Power fraction is not payload fraction, and the
acceleration ceiling is not assigned to a massless carrier.

Drag uses `beta = initial_mass / (Cd × area)`. The sweep of 100 / 1,000 /
10,000 kg/m² is a geometry/drag sensitivity, not a fitted coefficient or selected
hull. Mass decreases during thrust, while Cd×area remains fixed in the assumed
stowed envelope.

## Results at beta = 1,000 kg/m²

| Quantity | 50% power hardware | 80% power hardware |
|---|---:|---:|
| Initial acceleration | 0.003493 m/s² | 0.005589 m/s² |
| Time to 250 km osculating perigee | 6.734 h | 3.861 h |
| Actual return perigees | 106.87, 151.42, 196.96, 243.53 km | 120.05, 192.34 km |
| Propellant used / initial mass | 0.3757% | 0.3532% |
| Peak atmospheric dynamic pressure | 6.44 Pa | 0.708 Pa |
| Peak incident kinetic-energy flux | 54.17 kW/m² | 5.95 kW/m² |
| Integrated incident kinetic-energy column | 9.71 MJ/m² | 1.45 MJ/m² |

The flux/column values describe incoming kinetic energy per projected area.
They are **not computed wall heat flux or wall temperature**. Accommodation,
chemistry, geometry, radiation and thermal storage still determine protection.
The encounter cannot be declared harmless merely because drag is small here.

Across the two-decade beta range, the 80% case takes 3.8608–3.8621 h and the
50% case 6.7323–6.7510 h. The shorter transfer's final apogee is about **2,055 km**,
so it is visibly not a 2,000 km circle. Continuing to circularize, offloading,
phasing and returning to another pickup remain separate mission operations.

![Several protected returns before clearing the atmosphere](protected.png)

## Interpretation and verification

A possible delivery architecture is a protected, foldable low-thrust carrier.
Protection and deployment must fit the remaining non-power mass. The timing
and atmospheric loads above give concrete requirements for that design. A
high-thrust departure or mechanical exchange remains a different alternative.

Independent work/torque residuals are below 4e−7 J/kg and 3.1e−4 m²/s in the
sweep. Reducing maximum step from 30 to 10 s changes the selected transfer time
by **1.4e−5 s** and its first-return altitude by 7.4e−8 km. These verify the
implemented trajectory equations, not the assumed hardware or protection.

Reproduce with
`MPLCONFIGDIR=/tmp/atmo-mpl .venv/bin/python -m investigations.apogee_departure.protected_run`.
Inputs, return events, deployment timing and conservation checks are in
`protected_results.json`; compact curves are in `protected_curves.npz`.
**Delivered payoff remains unreported.** The production orbit and published
v1.0.1 result are unchanged.
