# Thermodynamic evaluation cost without replacing real-gas properties

Two separate optimizations address repeated compressor operating-point solves.
They do not change the hardware, thermodynamic backend, convergence tolerances,
or physical acceptance criteria.

## Entropy derivative spline (#32)

`RectBivariateSpline.ev(..., dx=1)` constructs derivative coefficients on every
call. `partial_derivative(1, 0)` constructs the same derivative spline once.
The active table-backed isentropic inversion now reuses it. Its derivative is
bit-for-bit identical at 1,000 random domain points, and 100 compression-work
comparisons follow the identical Newton path. The scalar derivative benchmark
improves from about 99 ms to 3 ms per thousand evaluations on this machine.
This is a local operation timing, not a 33× full-cycle speedup.

**The restored checkpoint uses direct HEOS, not the optional table-backed mode.**
Its unchanged-hardware replay is therefore identical and its runtime stays near
161 seconds. A table optimization cannot repair the direct-HEOS bottleneck.
The pressure-coupled trial timed out at 300 seconds in both implementations;
those trials are unresolved numerical runs, not evidence of physical failure.

The implementation is supported directly by SciPy's installed
`RectBivariateSpline.partial_derivative` implementation and documented API:
[it returns a spline representing the derivative](https://docs.scipy.org/doc/scipy/reference/generated/scipy.interpolate.RectBivariateSpline.partial_derivative.html).


## Reproduce

```
.venv/bin/python -m investigations.property_spline.run
.venv/bin/python -m pytest -q tests/test_property_spline.py
```

See `benchmark.json`. The separate [direct-HEOS inversion](DENSITY.md) addresses the active checkpoint’s property path.
