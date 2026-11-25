# Plate passages: pressure and thermal benchmark

This offline calculation establishes a numerically regular pressure/flow
relation and a separate heat-transfer benchmark. It does not change the frozen
reference or claim a resolved staggered reacting inlet. Issue #5 remains open
for the validated component replacement and its coupled-cycle replay.

## Pressure should not be obtained by subtracting an unlimited Δp

For a dilute ideal gas in a constant-width, low-Mach, isothermal slit,
fully developed no-slip Poiseuille flow gives

```
−dp/dx = 12 μ u/g²
mdot = A_open p u/(R T)
p_up² − p_s² = C₁ mdot
C₁ = 24 μ L R T/(A_open g²)
```

The powers of pressure follow from mass conservation, not a tunable reduction
factor. Adding a reduced entrance/restart screen gives `C₂ mdot²`, where
`C₂ = K_sum R T/A_open²`; finite individual entrance pressure changes would
require a more detailed solution. The report uses the existing K allowance,
not a newly calibrated one.

For an ideal constant-displacement pump with suction volume rate Q,
`mdot=Q p_s/(R T)`. Substitution gives a quadratic with a strictly positive
root. `model.py` evaluates it without subtracting nearly equal roots. Pressure
and flow approach zero continuously, avoiding the negative suction pressures
that arise from applying an incompressible drop after choosing an arbitrary flow.
This is a pump-law benchmark, not the real compressor's head/motor/surge map.

At each bank's own peak flow in the pressure-1.025 source:

| Volume | Existing Δp/p | Flow at same displacement / saved flow | Displacement needed for saved flow | Suction pressure for saved flow, Pa |
|---|---:|---:|---:|---:|
| 1, SiC | 18.09% | 0.8361 | 1.2517× | 331.20 |
| 2 | 0.373% | 0.99628 | 1.00375× | 842.86 |
| 3 | 0.0155% | 0.999845 | 1.000155× | 2,840.34 |
| 4 | 0.00197% | 0.999980 | 1.000020× | 6,654.31 |
| 5, receiver coast outlet | 0.0363% | 0.999638 | 1.000363× | 381.80 |

The front demand is 41.25 kg/s at 414.58 Pa. At the same displacement the screen
gives 34.49 kg/s and 346.62 Pa. Preserving the original flow would require
25.2% more suction displacement and additional pressure ratio. This is why a
small fraction of total spacecraft electricity can still matter to capture.
It is **not** a prediction that the spacecraft necessarily loses 16.4% of its
batch: compressor controls, chamber pressure and thermal states would respond.

Across the frozen history the displacement-screen weighted flow ratios are
0.7234, 0.9906, 0.99964, 0.99996 and 0.99976. The front value includes low-pressure
times outside the screen's no-slip domain and must not be used as a new collection
coefficient. For some frozen front demands there is no positive suction solution
in this asymptotic law. This flags an inconsistent prescribed demand, not a
universal molecular-flow capacity limit.

At peak, the adjusted front passage has Re≈77, Kn≈0.0024 and Mach≈0.064.
The developed-length screen is satisfied there. Downstream banks 2–4 have short
rows relative to estimated hydrodynamic entrance length; their fully developed
core assumption is weaker even though their pressure losses are very small.
The report records these limits instead of claiming all five banks validated.

## Thermal spacing has a separate evidence requirement

An independent finite-volume Graetz calculation solves

```
u(y) ∂θ/∂x = α ∂²θ/∂y²
u/ū = 6(y/g)(1−y/g),  θ(walls)=0,  θ(inlet)=1
ξ = α L/(ū g²)
```

The diffusion operator is diagonalized in its velocity-weighted inner product.
The conserved transported quantity is flux-weighted excess enthalpy. A second
comparison resets each row inlet to the previous row's bulk temperature,
representing **prescribed perfect remixing**, not resolved offset plates.
Neither is a rigorous upper bound for every engineered surface.

| Rack | Smooth aligned mean Nu | Four perfectly remixed rows | Current thermal-equivalence credit expressed using physical gap |
|---|---:|---:|---:|
| SiC | 7.57 | 7.64 | 35.41 |
| Al 2 | 7.71 | 8.23 | 37.68 |
| Al 3 | 7.98 | 9.28 | 37.16 |
| Al 4 | 8.32 | 10.48 | 38.03 |
| Receiver | 7.56 | 7.63 | 38.25 |

The existing effective-gap credit is therefore **not established by merely
restarting a smooth laminar boundary layer four times**. Actual flow deflection,
surface development, conduction and molecular accommodation need their own
comparison. This is a continuum geometry benchmark, before the main model's
molecular heat-transfer resistance.

It would also be incorrect to replace this table's coefficients blindly in the
existing cycle and call the result validated. The primary gas inventories are
well mixed. A spatial exchanger instead has an inlet-to-outlet enthalpy field;
its bulk temperature is not automatically the saved well-mixed chamber
temperature. At the source front peak, the rack absorbs 1.249 GW while the saved
gas/rack temperatures are 874/617 K. Incoming stagnation energy supplies that
heat. A replacement must preserve that energy, distinguish pre-rack inlet and
compressor suction states, and assess the localized leading-edge load. The
[axial material model](../front_rack_tip/AXIAL_MODEL.md) addresses part of that
last problem, conditional on an imposed heat-deposition distribution.

## Evidence, tests and integration contract

- [DOE MFiX plane-Poiseuille verification](https://mfix.netl.doe.gov/doc/vvuq-manual/main/html/fluid/fld-01.html)
  supplies an independent continuum velocity/pressure benchmark.
- [PNNL compressible microchannel study](https://curie.pnnl.gov/sites/default/files/sandiadocs/M4SF-20PN010207-Summary-of-Progress-Modeling-Compressible-Flow-in-Microchannels.pdf)
  discusses compressible-channel treatment and the parallel-plate Darcy
  Poiseuille number 96. It does not validate this spacecraft's geometry.
- [Sharipov's rarefied-gas course](https://fisica.ufpr.br/sharipov/CERN.pdf)
  explains slip/jump and kinetic regimes. We have not invented an all-Knudsen
  interpolation to extend the present continuum formula.
- [Ogiwara et al. (2023)](https://www.jstage.jst.go.jp/article/ejssnt/21/4/21_2023-052/_article)
  measures N₂/Ar long-channel conductance over Kn≈0.03–10⁴, with a conductance
  minimum around Kn 0.5–1. Its much narrower channel is a kinetic benchmark,
  not a direct scoop coefficient.
- [Illinois internal-convection notes](https://etrl.mechanical.illinois.edu/pdf/ME320/Lecture%2025%20-%20Internal%20Flow%20Convection.pdf)
  give the 7.54 developed, constant-wall-temperature plate limit used to check
  the independently discretized thermal problem.

Tests check the small-drop incompressible limit, forward/reverse symmetry,
independent spatial integration of pressure, positivity down to very low
pressure, the analytical developed Nu and transverse mesh refinement.
The inverse prescribed-flow problem is ill-conditioned arbitrarily close to
its asymptotic capacity; the constant-displacement intersection avoids it.

The numerical handoff is an **implicit flow/suction/head intersection**, with
signed mass/enthalpy transfer, finite power and explicit validity flags. It
must not impose a requested flow first and clip negative pressure afterward.
Rarefied tails, thermal development, compressor maps and spatial thermal states
remain necessary before granting this as an active-cycle pressure correction.

```sh
PYTHONPATH=. .venv/bin/python investigations/channel_hydraulics/run.py
.venv/bin/python -m pytest -q tests/test_channel_hydraulics.py
```

[Exact source and generated summary](../../results/transient/channel_hydraulics/screen.json).
The saved source remains unchanged; there is no new payoff claim here.
