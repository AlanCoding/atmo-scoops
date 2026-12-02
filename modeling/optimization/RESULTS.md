# Optimization entry points

The current coupled v1.0.2 search is documented in the
[ammonia-fin calculation](../../investigations/ammonia_fins/README.md) and
[main version document](../../docs/V1_0_2.md). The primary driver
`python -m investigations.ammonia_fins.optimize` includes **apogee as the eighth
coordinate**, at fixed 9 m diameter and 540 m length, with one forward orbit per
evaluation. The constrained search converged at **1,314.3 km apogee**; its
independent tighter replay passes at **415.400 operating-orbit days**. This is
a local result within the inherited capacity-sizing family, with battery
recovery limiting lower apogee. Full runtime, failed trials and eclipse-resolution
qualifications are retained in the calculation page. The final continuation
took 15.48 minutes; the complete campaign took approximately 138.4 minutes.
The equations and commands below describe the separate legacy scalar optimizer.

## Legacy scalar optimization

The optimizer calls the same continuous open-inlet `system.simulate` as the CLI.
Its objective is operating-orbit dry mass divided by net daily new liquid;
circular-apogee delivery remains excluded.

`atmo_scoops.optimization.search.BOUNDS` defines 17 coordinates, or 15 at fixed
orbit: physical depths and diameters, perigee/apogee, dry gas/rack temperature,
metal cold temperature and approach, sheet thickness, intermediate pressure,
warm-radiator temperature, Isp and thrust duration, installed suction multiplier
and commanded cutoff. The nominal pressure-sizing factor is fixed to avoid
optimizing two redundant capacity controls. Mixing ratio/path are held at the
configuration values; the dedicated incremental study compares ratios with
identical control freedom.

The layout family retains front bore >= mouth and a 520 m overall-length bound.
Oxygen reserve can be imposed separately. Hardware, atmosphere and capability
assumptions remain fixed. Finite-thrust, cooler conductance and physical pump/inlet
maps are unresolved, so a feasible numerical point is not a qualified spacecraft.

```sh
.venv/bin/python -m atmo_scoops.optimization.search --mode fixed_orbit --iterations 100 --seeds 11 29
.venv/bin/python -m atmo_scoops.optimization.search --mode free_orbit --iterations 100 --seeds 11 29
```

No new full-geometry optimum is claimed for this revised model. The earlier
geometry-search inputs and results remain in the frozen source/data snapshot
under [investigations](../../investigations/README.md); `configs/candidate_geometry.json`
is a geometry comparison input, not an optimum of the current equations.
Current controlled design studies are indexed in [investigations](../../investigations/README.md).
