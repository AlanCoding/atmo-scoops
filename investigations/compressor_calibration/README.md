# Compressor blade count: a material correction to mass and startup

The earlier compiler calculated **26 blades per row** but charged the volume of
one blade as the entire rotating row. This affected blade mass, disk loading and
rotor kinetic energy. The active compiler now counts all blades. This is a
substantial correction within the existing structural model; it is not a
measured mass estimate for a developed scoop compressor.

## Geometric accounting and source reconciliation

For blade span h, chord c, mean equivalent thickness Kc and blade count N:

```
V_blade = h c (Kc)
N = ceil(solidity × pi D / c)
M_rotating_row = N rho_material K h c²
I_row = M_rotating_row r_mean² + (1/2) M_disk r_hub²
E_rotor = (1/2) I_row omega² × rows × parallel_modules
```

Stators receive a separate equal blade allowance. The rotating blade load also
sets a disk-thickness requirement. Motors are added once after the structural
accessory factor; stators and cases contribute no rotor kinetic energy.

[NASA CR-168049, printed p.14, equation 5](https://ntrs.nasa.gov/api/citations/19830008072/downloads/19830008072.pdf)
uses ambiguous total-volume wording. The later
[NASA/CR-2010-216794/VOL2, printed pp.135–136](https://ntrs.nasa.gov/api/citations/20100042398/downloads/20100042398.pdf)
explicitly defines a per-blade thickness/chord volume factor and separately
counts blades from solidity. Both scanned pages were inspected. Independent
geometric volume resolves the ambiguity; choosing the more favorable wording
would leave the row's material volume independent of blade count.

The retained K=0.12 implies an equivalent average thickness around 7.5 mm at a
62.5 mm chord. It includes root/attachment volume in this empirical approach.
The old row-total interpretation instead implied about 0.288 mm per blade.
Neither value is a qualified aerodynamic skin gauge. A custom thin blade may
justify a different K after stress, attachments, vibration and manufacturing are
specified. The corrected estimate is not a universal minimum mass.

## Same installed flow, head, motor power and module geometry

The source is the tighter replay of the pressure-1.025 checkpoint. No bank was
resized to obtain these comparisons.

| Dive bank | Earlier mass, t | Corrected mass, t | Minimum spin time at installed motor power, s |
|---|---:|---:|---:|
| 1 | 656.6 | 3,066.9 | 970.5 |
| 2 | 192.8 | 895.7 | 862.4 |
| 3 | 46.6 | 193.7 | 229.6 |
| 4 | 27.3 | 79.1 | 49.4 |

Dive-bank total increases **923.3 → 4,235.4 t** and rotor energy
**2.716 → 41.756 GJ**. Coast-bank total increases **48.38 → 143.65 t** and
rotor energy **0.0791 → 1.203 GJ**. These minimum spin times are E/(eta P),
before gas work, idle losses or the controller's approach to full speed.

The compiled craft dry mass increases **13,725.1 → 17,983.7 t**. Receiver gas
volume decreases **86,068.9 → 85,524.5 m³**, including the changed machinery
allowance. The physical code still uses an empirical constant-annulus bank;
this correction does not settle low-Re efficiency, surge/stall, variable pitch,
shaft design, or module packing.

## Forward-cycle consequence

With unchanged controls, the tighter cycle exhausted its 250,000-RHS evaluation
budget near t=+0.784 s. This is an unresolved numerical trial, not evidence that
the architecture cannot work. The controller also had a clear physical mismatch:
it commanded spin-up only 500 s before perigee despite the first bank's 970 s
minimum energy time.

`design.pump_lead_s` now exposes that previously hard-coded 500 s. The explicit
comparison starts 1,150 s before perigee with **zero initial rotor energy**. It
retains all motor, power, battery and thermal limits. Moving the start beyond the
cycle boundary moves the end earlier by the same amount, preserving one orbital
period and debiting coast recovery time.

That first cycle completes in about 163 s with species residual below 6e-11 kg and
energy residual below 8e-9 MJ. It captures 99.974% of incident gas and has positive
feed, material, warm-store and battery margins. Its reserve ends approximately
10.03 kg above its initial mass, so it **does not yet qualify as periodic**. The
366-day arithmetic is a diagnostic, not an accepted payoff.

Two finite-difference cycles measure the reserve's mass/energy closure response.
One external correction adds **20.865 kg** initial gas and changes its temperature
by **−0.0625 K**. The normalized two-state Jacobian condition number is 3.81;
the correction stays within a predeclared 30 kg / 2 K trust region. Hardware,
altitude, mass allocation and compressor ratings remain fixed. This is a small
periodic-state restoration, not a new design optimization or hidden cycle loop.

The restored point passes the original physical/closure gates. An independent
replay at rtol=1e-9 and maximum step 2.5 s gives:

| Quantity | Corrected, restored result |
|---|---:|
| Dry mass | 17,983.706 t |
| Net liquid per orbit | 3,628.105 kg |
| Operating-orbit payoff | **364.97094 days** |
| Capture fraction | **99.9739%** |
| Minimum feed capacity / commanded flow during burn | **1.05983** |
| Initial reserve mass / temperature | 3,056.115 kg / 353.846 K |
| Tighter-replay payoff change | 0.0000582 day |

The original source was 278.55808 days: this correction and necessary startup
rescheduling add approximately **86.41 days** at the retained hardware choices.
The finer replay uses 229,871 RHS evaluations and about 248 s, within the explicit
250,000-call / 300 s budget. No unresolved trial is labeled a physical rejection.
The frozen publication is not relabeled as this exploratory corrected point.

## Reproduction and evidence boundaries

```
.venv/bin/python -m investigations.compressor_calibration.blade_audit
.venv/bin/python -m investigations.compressor_calibration.run_blade_update --output results/transient/blade_count/unchanged_replay
.venv/bin/python -m investigations.compressor_calibration.run_blade_update --pump-lead 1150 --output results/transient/blade_count/early_start_replay
.venv/bin/python -m investigations.compressor_calibration.checkpoint
```

[Independent row reconstruction](blade_audit.json) and
[exact cycle inputs and summaries](../../results/transient/blade_count/) retain
source and physical-code hashes. Failed evaluations are retained, not converted
to favorable objective values. Every accepted result must pass ordinary cycle
constraints; no tolerance is weakened for the new mass.

Historical v1.0.1 and later exploratory checkpoints retain their original source
archive. The archived-command helper executes that verified physical package
when testing historical identity. Current-model validation continues to reject
old cycles with different hardware or equations. This distinction is necessary
because correcting an equation must not silently alter published evidence.
This corrected point has its own [immutable manifest](checkpoint_manifest.json)
and physical-source archive, separate from the earlier archive. Trial histories
are ignored; named restored and tighter histories are retained for review.
