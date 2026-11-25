# Orbit, atmosphere rotation and illumination audit

This offline audit replays the installed thrust schedule against Newtonian
translation with the saved changing onboard mass. It leaves the published design
unchanged. It is a diagnostic, not a newly closed production orbit.

The current forcing subtracts Earth's rotational speed from the tangential
orbital speed as if the orbit were equatorial and prograde. The intended
sun-synchronous orbit is retrograde and nearly polar. At the pressure-family
checkpoint's 85.00 × 2,000 km orbit, the relative perigee speeds are **7.873 and
8.434 km/s**, respectively. That changes incident mass, momentum, and heating;
solar benefits cannot be applied while retaining the former atmospheric loads.

The independent scheduled-force replay gives −23.85 m perigee and +31.95 m
apogee changes in the equatorial case. Applying the same installed thrust to the
sun-synchronous geometry instead gives −27.53 m and **−2,745.61 m**, plus
−0.001794° inclination change. These are one-way diagnostics using saved density
and internal inventory histories. They do not include the resulting density
feedback or prove that either trajectory repeats. Work and angular momentum are
integrated independently alongside the Cartesian equations; their residuals are
reported in `results.json` with a finer-step replay.

The J2 sun-synchronous inclination is **99.3513°**. With 06:00 ascending-node
local solar time, a season/apsis sweep gives **4,296–5,343 seconds** of equivalent
fully deployed sunlight per orbit, compared with **2,993 seconds** in the current
planar shadow model. This is an illumination opportunity, not a validated solar
mass reduction. Apsidal precession, eclipse season, hardware orientation,
shading and scheduled recharge still matter. The calculation uses cylindrical
Earth shadow and omits penumbra and optical attitude constraints.

## Evidence and reproducibility

NASA GSFC's [GDC Orbit Primer, slides 4, 7 and 8](https://science.nasa.gov/wp-content/uploads/2023/05/GDC_OrbitPrimer.pdf)
provides the J2 nodal/apsidal rates and the 98.2° benchmark for a 700 km
sun-synchronous circle. The tests reproduce that benchmark. Shadow geometry is
computed directly from the Sun-vector projection: eclipse requires a position
behind Earth and perpendicular distance smaller than Earth's radius.

```sh
PYTHONPATH=. .venv/bin/python investigations/orbit_audit/run.py
.venv/bin/python -m pytest -q tests/test_orbit_audit.py
```

`lighting.py` and `restoration.py` are separate from the production cycle.
`results.json` names the exact saved source. The atmospheric density history,
loads and internal state must be coupled to the three-dimensional orbit before
new payoff claims. Circular-apogee export/return remains a separate part of
issue #11; this audit assigns no delivered payoff or free pickup-orbit credit.
