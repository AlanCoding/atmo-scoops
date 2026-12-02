# Exterior turbulence and length

This investigation compares the saved 9 m diameter family with an optional
compressibility-corrected turbulent shear envelope. It retains bulk SiC
1000 K / aluminum 550 K limits, near-complete collection, the valve-only
reserve, full cycle closure, deployment, power and packing constraints.
Apogee stays at 2,000 km; perigee follows the atmospheric batch coordinate.
The published design and default skin model are unchanged.

- [Results and interpretation](RESULTS.md)
- [Equations and primary references](../../modeling/aerodynamics/TURBULENT_SHEAR.md)
- [Saved-geometry Reynolds/impulse comparison](worksheet.json)

Five constrained coordinates are inherited: L/D, atmospheric batch scale,
total rack factor with fixed stage allocation, initial reserve mass factor,
and initial reserve temperature. The bounds remain those in the preceding
wider-length study, including L/D ≤ 60. Only the skin model and the resulting
thrust-rated bus/battery power change. Stored battery energy, solar area and
cooling capacities retain their grouped batch sizing; their actual cycle
adequacy is checked, not presumed. No new capacity or collection credit is free.

Reproduction, from the repository root using the local venv:

```sh
.venv/bin/python -m investigations.turbulent_skin.worksheet
.venv/bin/python -m investigations.turbulent_skin.run --name seed
# Five independent derivative measurements, i = 0, 1, 2, 3, 4:
.venv/bin/python -m investigations.turbulent_skin.optimize probe --base seed --prefix probe --index 0
.venv/bin/python -m investigations.turbulent_skin.optimize optimize --base seed --prefix probe --label comparison --temperature-buffer-K 0.1
.venv/bin/python -m investigations.turbulent_skin.run --source investigations/turbulent_skin/comparison_selected.json --name final_tight --tight
.venv/bin/python -m investigations.turbulent_skin.worksheet
.venv/bin/python -m investigations.turbulent_skin.report
```

`run.py` reuses the prior evaluator with a different hardware builder and
output location. One parameter set still means one forward cycle. `optimize.py`
uses the same local constrained method, fresh measured derivatives and original
physical acceptance checks. Solver success is checked separately from cycle
feasibility. The report requires a feasible tighter replay. Compact inputs,
residuals and solver records are tracked; full trajectories and downloaded
reference PDFs remain in ignored `.local-artifacts/turbulent_skin/`.

The red stress curve in the figure is a separate algebraic experiment, not a
second constrained optimization. It holds installed dry mass fixed and only
debits the additional propellant implied by an uncorrected turbulent law. It
has no power/thermal/storage closure certificate and cannot select a design.
