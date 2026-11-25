# Fixed-hardware response to atmosphere, sunlight and numerical perturbations

Small atmospheric changes can violate the reference's collection and inventory
closure targets even while the modeled pressure, feed and thermal limits remain
satisfied. This is a control/state-management problem. It must not be disguised
by recompiling a larger thruster whenever the weather changes.

The study uses the corrected blade-count, approximately **365-day** restored
point, with its 1,150 s compressor startup lead. It leaves the published v1.0.1
unchanged. The scenarios are deterministic sensitivity tests, not a probability
distribution or demonstrated flight-weather envelope.

## Hardware and forcing are now separate

`simulate(config, environment=...)` first compiles the nominal installed craft.
Only afterward does it modify inlet density/support, incoming N₂/O₂/Ar mass
fractions, available sunlight, or absorbed environmental flux. The installed
motors, thruster rating, solar area, battery and vessel geometry remain fixed.
The original burn command remains fixed too.

The environmental impulse target changes with actual density: incident-mouth
impulse scales with rho, and the selected laminar skin law scales with sqrt(rho).
That target enters the orbit-restoration residual. Comparing the same nominal
burn only with its old nominal target would incorrectly report perfect orbital
closure in changed weather. The calculation retains the existing reduced orbit
and exterior assumptions; it is not a three-dimensional disturbed trajectory.

The scenario is stored separately from design/capability inputs and included in
the worker's exact cache identity. Existing design-optimizer caches do not gain
an environmental API implicitly. Their callers still use the nominal default.
The fresh nominal replay reproduces the preceding restored cycle exactly in
payoff, mass, product and RHS count.

## What the first-cycle responses establish

| Scenario, fixed commands | Captured fraction | Reserve mass drift | Other significant drift |
|---|---:|---:|---|
| Nominal | 99.9739% | approximately 0 kg | Within the reference closure tolerances |
| Density −2% | 99.9746% | −60.90 kg | 1.225 MN s excess thrust impulse |
| Density +2% | 99.8401% | +56.84 kg | 1.225 MN s thrust deficit; collection target missed |
| Available sunlight −10% | 99.9739% | approximately 0 kg | Battery ends 6.280 GJ lower; warm buffer ends 0.377 GJ higher |
| N₂ mass fraction 0.755→0.750, replaced by O₂ | 99.9740% | −0.197 kg total | N₂ −11.56 kg and O₂ +11.36 kg in reserve |
| Absorbed environmental flux +20% | 99.9739% | approximately 0 kg | Passes the present repeat-cycle tolerances |
| Held-out density +5% | 99.4345% | +135.19 kg | 3.063 MN s thrust deficit; collection target missed |

Total reserve mass alone would hide the composition case's species drift.
Likewise, a one-pass product number can conceal depletion of preloaded inventory
or battery energy. The reporter therefore withholds steady payoff for unclosed
cases and keeps species, energy and impulse residuals visible.

All rows above finish their one forward integration and conserve mass/energy;
none is a solver timeout masquerading as physical infeasibility. The density
cases distinguish three things: physical path limits, the intended complete-
collection target, and the reference's chosen receiver-fill target. Missing a
fill target is not the same event as exceeding a vessel pressure rating.

The source's 0.1% allowed missed collection is a narrow design target. A +2%
density perturbation already exceeds it. This supplies evidence for altitude/
throughput feedback; it does not establish a reusable-material perigee limit.
The pressure and temperature bounds themselves retain their current engineering
assumptions and the limitations documented in the component dossiers.

## Recovery policies have distinct roles

A scalar atmospheric-column calculation finds that a +2% density multiplier can
be offset by raising perigee about **114 m** at fixed apogee; −2% requires about
**117 m lower**. These match integrated mass column, not one instantaneous pressure.
They are cheap outer guidance proposals. A changed orbit also changes velocity,
heating, deployment and propulsion geometry, so these offsets are not falsely
presented as already validated coupled recovery maneuvers.

Alternatively, retain the encounter and change the centered burn. With installed
thrust power fixed, the finite-burn impulse equation gives **+28.44 s**, about
**80.19 kg** extra propellant and **21.10 GJ** extra electricity for +2% density.
The longer arc pays its steering penalty; this is not simply a 2% extension.
Reserve feed and battery state still need a controlled-cycle replay. This policy
alone does not recover gas that the inlet/compressors failed to capture.

A sunlight deficit instead calls for energy-aware processing and scheduling:
carry unfinished work/inventory only if volume and the next pass permit it,
change the later orbit, or reduce the next collection target. It cannot be fixed
by setting the starting battery energy back to its nominal value. Species drift
similarly requires carrying the actual reserve composition into the next pass,
not replenishing it invisibly with nominal-composition gas.

For stochastic or changing conditions, requiring *every* realization to return
to exactly the same gas species, battery energy and temperatures is the wrong
mathematical problem. Nominal periodic closure remains a useful design check.
Operational robustness instead needs bounded carried states and an admissible
feedback policy over successive passes. A new initial condition chosen after
seeing the answer is not such a policy.

## Numerical and held-out checks

Halving the low-inventory caloric regularization from 1 g to 0.5 g changes payoff
by about **−0.0000046 day**, while retaining feasibility and conservation. This
checks one regularization scale; it is not a proof for arbitrarily vanishing
inventory. The preceding independent tighter time/tolerance replay changed
payoff by 0.0000582 day. Environmental responses are much larger than these
observed numerical changes. Exact stage peak differences and all conservation
residuals are retained in the generated report.

A second hardware point increases installed solar area 2%, with its actual
folded-volume and dry-mass charges. Before evaluating it, the reserve preload
is adjusted once by the frozen equalization-volume ratio. It is tested at
nominal and +2% density without fitting its transient response. That held-out
pair checks that the environment interface keeps each design's own hardware
fixed; it is not presented as a new optimized design.

## Reproduction

Each case is a separate forward cycle with a 250,000-RHS / 300 s budget. Inputs,
model hash, environmental scenario, failures and runtime are saved. Completed
outputs are not overwritten; supply a new output root for a replay.

```sh
.venv/bin/python -m investigations.robustness.run nominal --output-root /tmp/atmo-robust-replay
.venv/bin/python -m investigations.robustness.report
.venv/bin/python -m pytest -q tests/test_environment.py tests/test_robust_guidance.py
```

The report requires every predeclared case, including the held-out cases, rather
than silently omitting inconvenient outcomes. Full diagnostic histories are
regenerable and ignored; exact inputs, summaries and compact sampled curves are
retained. This study does not claim atmospheric statistics, a qualified inlet,
a validated air-thruster map, or an implemented multi-pass recovery controller.

The held-out solar design was deliberately **not repaired after evaluation**:
its nominal row misses reserve closure by 0.341 kg and the fill-pressure band by
0.552 Pa, so it is not promoted as a feasible design. Its +2% density response
still has 99.8401% capture and the same 1.225 MN s thrust deficit. This separates
checking a disturbance interface from tuning another favorable nominal point.

All **ten** declared trials completed in approximately 159–173 s each, below the
300 s / 250,000-RHS caps. Maximum conservation residuals were 1.02e-10 kg by
species and 1.59e-8 MJ in energy. The half-regularization comparison changes
stage pressure maxima by less than 0.0001 Pa and rack temperature maxima by less
than 0.000005 K. These are numerical checks of this model, not physical accuracy
claims.

[Response figure](response.png), [complete numerical report](results.json), and
[immutable source/evidence manifest](evidence.json) preserve the outcome. The
explicit multi-pass state and feedback implementation is tracked separately in
[#31](https://github.com/AlanCoding/atmo-scoops/issues/31). It must carry actual
inventories rather than manufacture a new initial state after each disturbance.

A separate unchanged-state solver check restarts BDF history every **60 s**,
including at perigee. It still integrates only one orbit and carries every state
and ledger through each restart. It remains feasible, changing payoff by
**0.00000185 day** and product by −0.0000184 kg. The check finishes in 170 s and
165,427 RHS evaluations; [its evidence](restart_evidence.json) is separate from
the original ten-scenario manifest.

The [navigation-height projection](navigation.json) changes perigee by ±100 m at
fixed apogee using full Kepler encounter kinematics. Incident mass changes by
+1.746% / −1.716%, and arrival kinetic energy by +1.749% / −1.718%; perigee speed
changes only about ±0.100 m/s. Thus the coupled ±2% density cases span this
particular height-error effect closely. They do not replace a full navigation-
error trajectory or pay for the maneuver that removes that error. Those orbit
and feedback details remain in #11/#31.
