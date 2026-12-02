# Length, atmospheric batch and equipment headroom

This investigation changes the sizing method before changing the spacecraft's
physical cooling architecture. Outside diameter remains **31.7 m**, apogee
**2,000 km**, and all five coolers remain the existing SiC/aluminum deployable
plates. It is not the 9 m / fixed-ammonia v1.0.2 design or a replacement for the
published v1.0.1 reference.

See the [accepted numerical comparison](RESULTS.md) and its capture/packing ledgers.

Acceptance here covered the primary blended-bank cycle only. The subsequent
[physical first-row convection screen](../../modeling/metal_coolers/FIRST_ROW.md)
predicts about 2094 K for the 317 m case and rejects it against the provisional
1000 K limit. These archived results do not establish first-row survival.

## Scaling contract

For each length, an algebraic worksheet solves a common capacity scale `s`:
main receiver gas volume equals `s` times the source gas volume. Rack inventory
and reserve gas volume scale with `s`, retaining the stage mass fractions,
materials and plate dimensions. Processing rates, thermal inventory and most
power capacities follow the same scale. Perigee is found by integrating and
inverting the atmospheric column to supply `s` times the reference incident
batch. This accounts for the changing encounter shape, not just peak density.

First-stage volumetric suction remains reference-sized: at fixed mouth area,
denser air increases mass flow without the same increase in suction volume.
The shortest endpoint subsequently needs an explicit 12% increase in first-bank
suction, with its added motor, spin-energy and recovery costs counted.
Later stages and coast suction provisionally scale with throughput at the
reference head ratings. Motors scale with batch plus a startup correction where
rotor inertia does not scale that way. Integer module counts are compiled anew.
Gas states and actual achievable flow still come from the transient simulator;
none of these rules forces successful admission.

Skin friction is calculated for each new length and atmosphere. The resulting
reboost-energy difference enters batteries, heat storage and solar sizing.
Arrays pay the current **2 sqrt(A) / 10 m/s** travel rule, with no collection
through the first square-side travel. Their gross generation is matched to the
saved source's energy allowance. No new sun-synchronous eclipse exemption is used.

## Explicit equipment allowance

`design.aft_equipment_allowance_m3` is an installed annular allocation ahead of
the propulsion reserve, including packing clearance. Zero retains the historical
compiler behavior. A nonzero value fixes the receiver radius independently of
small changes in actual installed packages. It is subtracted once from the
available receiver envelope. The compiler reports required, allocated and spare
volume and rejects packages that exceed the allocation.

The worksheet targets **80% equipment-annulus utilization**, after the existing
70% installation packing factor. Those are distinct: 70% pays local packing
clearance, while 80% leaves room for later equipment changes. This implementation
does not leave 20% of the entire hull empty or count the gas tank as spare.
Nor does it certify detailed folded-panel cross-sections, routes or deployment
clearance; those remain the separate physical packaging qualification.

The allocation scales with the worksheet batch and is then held fixed during
small outer closure corrections. A solar/radiator adjustment therefore uses
spare space without silently narrowing either gas tank. Nominal 80% is a sizing
target, not a cycle equality; actual utilization is reported after correction.

## Validation and reproducibility

The source is the existing corrected-compressor compact regression fixture,
whose exact inputs and full-history energy integral are retained. It is an
initialization reference, not a new validation run. Each new trial has its own
inputs, current equation fingerprint, elapsed time and original cycle constraints.
A capacity match alone is not an accepted payoff. Full collection, reserve feed,
thermal/electrical recovery, pressure limits and inventory closure remain required.
The separate receiver pressure target remains 5,117.95 Pa with its original
50 Pa acceptance tolerance.

`survey.py prepare --ld L` does only the algebraic sizing. `evaluate` performs
one forward cycle, with a 300-second budget. Explicit outer corrections can
adjust incident batch and reserve starting mass/temperature. They keep the
allocated geometry and chosen rack inventory fixed, record every evaluated input,
and do not add hidden iterations to `simulate(config)`. No global optimum is
claimed by this length survey.

Full trajectories go only to ignored `.local-artifacts/length_survey/`. Tracked
files retain input families and scalar acceptance evidence. Reproduce from the
repository root with the local environment:

```sh
.venv/bin/python -m investigations.length_survey.survey prepare --ld 10
.venv/bin/python -m investigations.length_survey.survey evaluate --ld 10 --name seed
```

The full survey uses L/D 9, 10, 11 and 12. After initial sizing, apply the explicit
battery correction (which consumes spare equipment volume), run the cycle and
restore reserve closure:

```sh
.venv/bin/python -m investigations.length_survey.survey budget --ld 10 --battery-factor 1.05
.venv/bin/python -m investigations.length_survey.survey evaluate --ld 10 --name battery
.venv/bin/python -m investigations.length_survey.restore --ld 10 --from-name battery --name restored
.venv/bin/python -m investigations.length_survey.survey evaluate --ld 10 --name tight --tight --x '[1.0, -1.5956194320358268, 0.035917274870401875]'
.venv/bin/python -m investigations.length_survey.report
```

The shortest case uses the additional, explicitly costed bank correction before
reserve restoration:

```sh
.venv/bin/python -m investigations.length_survey.resize_first_bank --factor 1.12 --name capacity12
.venv/bin/python -m investigations.length_survey.restore --ld 9 --from-name capacity12 --name restored
```

Use the corresponding `restored_correction.json` coordinates for another length.
`family_initial.json` preserves the initial worksheet proposal; `family.json`
contains the explicit battery correction. For an exact initial-seed reproduction,
call `evaluate` with the initial family, or run the seed before `budget` in a fresh
output folder. No selected inputs are silently changed by the report.

 Completed evidence is never silently
overwritten by a different input or equation version.

For a fresh verification of a saved case without rebuilding the sizing sequence,
use `evaluate` with its saved correction coordinates and a new `--name` such as
`independent_replay`. This uses the selected `family.json` directly and does not
reuse the existing result under another name. Use `--tight` for the independent
resolution check. The rejected 5% first-bank trial also retains its exact inputs
in `ld9/capacity.json`; `family_before_firstbank.json` is its unmodified parent.
