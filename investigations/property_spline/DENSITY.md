# Full-HEOS density inversion (#33)

The existing low-pressure helper initializes density from p/(RT), then solves

```
p_HEOS(rho,T) − p_requested = 0
rho_next = rho − residual / (∂p_HEOS/∂rho)_T
```

The ideal estimate is only a Newton starting point. Enthalpy, entropy, heat
capacity, density and the pressure derivative remain full HEOS quantities.
The residual tolerance is unchanged: 1e-11 of requested pressure, at most six
iterations, with explicit failure if the solve does not converge.

The previously arbitrary 100 Pa numerical switch is extended only for N₂/O₂/Ar
gas compositions at 200–2000 K and up to 2 MPa. That interval is above these
species' critical temperatures. Other fluids and states retain the normal PT
flash. Exact-zero constituents still use an exact reduced-species backend,
without artificial trace fractions.

The random-state benchmark and boundary/composition tests compare against
independent HEOS PT flashes. This is a change of numerical coordinate, not an
ideal-gas caloric approximation, surrogate fit, or fallback after a failed flash.
The saved benchmark reports errors in pressure, h, s, cp and density separately.
Full-cycle comparisons and conservation are reported with the
[pressure-coupled plate investigation](../slit_cycle/README.md).

## Reproduce

```
.venv/bin/python -m investigations.property_spline.run
.venv/bin/python -m investigations.property_spline.density
.venv/bin/python -m pytest -q tests/test_property_spline.py tests/test_low_density.py
```

Timing depends on host load; equality and property-error checks are the
regression requirements. See `benchmark.json` and `density_benchmark.json`.

The unchanged power-only cycle completed in 124.38 s versus 161.06 s before, with payoff change −0.00000593 days, capture 99.973921%, and no failed constraints. Species/energy residuals are 3.73e−11 kg and 1.30e−8 MJ. The pressure-coupled attempt still exceeded its 300 s budget after progressing into a stiff low-inventory tail near +223 s; it remains unresolved. Faster property evaluation is not a solution to that remaining integration problem.
