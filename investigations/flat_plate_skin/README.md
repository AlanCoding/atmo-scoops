# Dynamic exterior shear comparison

The [engineering screen](RESULTS.md) establishes the equations and conditional
scale. The optional skin model is integrated at hardware compilation so the
same orbital forcing determines exterior impulse before the forward cycle.

## Same-variables constrained run

The base configuration is the preceding rack-mass reference with only
`skin_model="flat_plate_laminar"` and `skin_wall_K=600` added. The warm start
comes from the preceding successful widened-bounds search. Bounds, component
capabilities, fixed rack fractions and numerical tolerances are otherwise held.
The retained constant Cf field is ignored in this mode, preventing double counting.

```sh
PYTHONPATH=. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python investigations/reduced_optimization/run.py --config results/transient/reduced_optimization/dynamic_skin/base_config.json --output results/transient/reduced_optimization/dynamic_skin --pressure --bounds-file investigations/reduced_optimization/widened_bounds.json --start-x '[0.879366445556455,-0.49999999999656486,0.34598316661126605,0.0982872310015417,1.1263218113647855]' --rtol 1e-8 --rack-step .0005
# Only after successful solver termination:
PYTHONPATH=. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python investigations/reduced_optimization/replay.py results/transient/reduced_optimization/dynamic_skin
PYTHONPATH=. .venv/bin/python investigations/flat_plate_skin/optimization_report.py
```

Use a new output folder if changing the manifest or model. Results are accepted
only after an independent tighter replay passes the original physical constraints.

## Closure-restored restart

The direct start completed 33 configurations, including physically feasible
late trials, but backtracked repeatedly just outside the extra internal reserve
closure guard. It was deliberately stopped, not classified as converged or as
an integration failure. Its termination record preserves that distinction.

One measured-Jacobian correction from evaluation 25 holds rack mass and perigee
fixed while targeting zero reserve mass/energy residual and a 22 Pa fill residual
inside the unchanged 25 Pa guarded band. A 20 Pa interior target would exceed the
unchanged pressure-search ceiling for this local linear correction. This is
initialization only, followed by a fresh forward-cycle check. All five coordinates
are free again in the restarted SLSQP run.

```sh
PYTHONPATH=. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python investigations/reduced_optimization/restore_seed.py --source results/transient/reduced_optimization/dynamic_skin --output results/transient/reduced_optimization/dynamic_skin_closed --evaluation 25 --fill-residual-Pa 22
PYTHONPATH=. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python investigations/reduced_optimization/run.py --config results/transient/reduced_optimization/dynamic_skin/base_config.json --output results/transient/reduced_optimization/dynamic_skin_closed --pressure --bounds-file investigations/reduced_optimization/widened_bounds.json --start-x '[0.8791788608267767,-0.49999999891679653,0.4384675817182611,0.09931493063524771,1.1425528016824453]' --rtol 1e-8 --rack-step .0005
# Only after successful termination:
PYTHONPATH=. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 .venv/bin/python investigations/reduced_optimization/replay.py results/transient/reduced_optimization/dynamic_skin_closed
PYTHONPATH=. .venv/bin/python investigations/flat_plate_skin/optimization_report.py --folder dynamic_skin_closed
```
