# Retained cooling alternatives and their actual model boundaries

Issue [#16](https://github.com/AlanCoding/atmo-scoops/issues/16) is a conditional
comparison and accounting study. It does not qualify a manufactured cell,
injector, heat exchanger or reusable reacting inlet. Those requirements remain
in #5/#6/#9/#14/#15. No alternative is removed, and none receives a new optimized
payoff from this investigation.

## Which numerical model implements which option?

| Option | Implemented layer | What is and is not established |
|---|---|---|
| Sensible SiC/Al plates | Current five-volume `transient/` cycle | Finite stored heat, gas exchange, displacement, radiation and periodic closure. Spatial inlet heat placement and effective thermal spacing remain conditional. |
| Recycled LN2 mixing | Current cycle and legacy scalar cycle | Species/enthalpy and liquid withdrawal/recovery. Current comparison below holds hardware fixed; it adds no qualified film, injector or reacting chemistry. |
| Encapsulated PCM | Legacy scalar wire-rack model; independent radial-core investigation | Casing/core energy, expansion volume and coast recovery; no PCM replacement of the current five-volume plate cycle. |
| Once-through ammonia | Legacy scalar model | Finite cold inventory, tube transfer, pumping and coast regeneration. Wall startup and header distribution remain reduced assumptions. |
| Fixed solid stores regenerated through coolant channels | Separate v1.1 component investigation | Solids absorb the pulse; coolant transports it during coast. This is distinct from requiring ammonia to carry the pulse immediately. |

Earlier PCM/ammonia payoff comparisons retain their own geometry, forcing and
hardware assumptions. They cannot be compared directly with the corrected
17,983.7-tonne current development point or the frozen published v1.0.1.

## Same-hardware LN2 comparison

Both inputs start with the same **1,200 kg of liquid inventory**, containing
906 kg N2, and use the corrected compressor-blade source. This liquid inventory
is separate from the valve-connected gaseous propulsion reserve. The zero case
reproduces the source gas dynamics and 364.9709-day operating-orbit result.
Each input is one forward integration, with full species coordinates; there is
no internal closure iteration and no injector hardware benefit.

| Quantity | No injection | 0.1 kg LN2/kg admitted air |
|---|---:|---:|
| Admitted new air, kg | 7,112.76 | 6,898.99 |
| Collection fraction | 99.9739% | 96.9694% |
| Recycled N2 injected, kg | 0 | 689.90 |
| Net liquid increase, kg | 3,628.11 | 3,208.50 |
| Final minus initial gaseous inventory, kg | +0.00095 | +205.50 |
| Dive compressor shaft work, GJ | 7.575 | 8.146 |
| Plant electricity, GJ | 37.040 | 39.584 |
| Front SiC peak, K | 866.12 | 850.31 |
| Downstream rack peaks, K | 490.03 / 446.98 / 405.54 / 346.63 | 499.54 / 456.76 / 414.11 / 350.84 |
| Periodic/collection screens | Pass | Fail |
| Accepted operating-orbit payoff, days | 364.9709 | **None** |

The mixed case adds throughput downstream while failing the receiver-fill and
species-periodicity conditions. Its diagnostic quotient of 412.7 days is **not
a sustainable production result**. Neither 689.90 kg injected nor the 205.50 kg
left in gas storage is counted as new liquid. The independent mass identity is

`net liquid = admitted air − vented/lost gas − propulsion gas − change in gaseous inventory`.

It agrees to better than 1e-6 kg in both runs; global energy residual is below
3e-8 MJ. The minimum remaining liquid N2 is 216.10 kg in the mixed case, so it
does not rely on an exhausted coolant supply. Nitrogen injection receives no
atmospheric-arrival momentum. Lower front temperature can still matter for
chemistry or material life, which this nonreacting comparison cannot decide.

## PCM: temperature placement and finite access

The current downstream peaks are at most **490 K**. Existing candidate melting
points are 495.15 K (nitrate eutectic), 505.10 K (tin), and 579.15 K (sodium
nitrate). None can earn latent-heat credit by simply occupying the current
downstream solid's temperature history. Sodium nitrate also exceeds the study's
550 K aluminum cap. The 866 K front bulk peak exceeds the nitrate screening
ceiling of 623.15 K. Changing the material schedule or regeneration temperature
is a different design; it must be calculated rather than awarded free capacity.

The [radial accessibility study](../pcm_accessibility/README.md) resolves finite
melting/freezing fronts. A 4.5 mm eutectic core held at an ideal 520 K surface for
60 seconds melts about **48.9%**, although the legacy single-core conductance
predicts no melting. Matching total freezing time does not reproduce the early
moving front. This keeps PCM interesting but supplies no current-cycle payoff.

## Containment and liquid-circuit qualifications

| Mechanism | Accounting or evidence | Remaining physical restriction |
|---|---|---|
| Shell/core chemistry | Nitrate property sources identify graphite oxidation and melt wetting/creep. The model charges casing, core, end caps, fins and ullage. | An iron heat-capacity proxy is not a corrosion-qualified alloy or seal. Tin compatibility likewise requires a selected alloy, atmosphere and cycle test. |
| Expansion and pressure | Model checks liquid fill below 100%; complete sealed body displaces gas. | This alone is insufficient: heated ullage gains pressure. At 80% initial fill, ideal trapped gas heated 300→520 K grows about 2.12× in eutectic/tin; 300→600 K sodium nitrate gives 7.64×. These ratios omit vapor generation and structural deformation, and depend on initial fill pressure. |
| Melt-front heat access | Conservative radial enthalpy model; no liquid natural-convection enhancement. | Contact resistance, void migration, nucleation, freezing stress and real microgravity morphology remain uncertain. No guarantee that a prescribed core-wall temperature is achievable. |
| Minimum cell/tube gauge | Legacy PCM casing defaults to 0.5 mm; NH3 tube wall to 0.1 mm. Both count mass. | Manufacturing, cyclic pressure, welds and micrometeoroid protection can require thicker material; the defaults are study inputs, not validated minima. |
| NH3 temperature/phase | Cold supply ≥200 K; finite liquid inventory and wall-boiling screens. | This is near ammonia's 195.5 K freezing point. Startup gradients, local nucleation and blocked passages matter. Ammonia's 405.4 K critical point also prevents assigning it to the current approximately 444 K generic warm buffer as a single-phase liquid. |
| Tube/header distribution | Tube Darcy work and a declared 100 kPa header allowance; finite internal heat-transfer resistance. | No solved branching network or transient fill/prime model. Equivalent parallel paths do not prove uniform distribution. Zero-gravity diaphragm and separator operation require design. |
| Gas-side frost/deposits | No condensate is credited in the precooler. | Very cold walls can collect incoming contaminants or reaction products. Composition, phase change and a regeneration/removal policy must be included before using such temperatures. |
| Coast recovery | Legacy model charges regeneration, electrical loss, pump work and reject heat; finite inventories must recover. | Heat-pump Carnot fraction and hardware mass are conditional. A perfect cold sink or free liquid replacement is not available. |

For the ullage example, `p_hot/p_cold = (T_hot/T_cold)(1−f)/(1−f rho_s/rho_l)`.
It is an ideal sealed-gas screen, not a vapor-pressure or shell-strength solution.
Pressure stress scales as `Δp r / t`; even small cells need an explicit initial
fill state. Nitrate conductivity data and chemistry are from
[Tombrink & Bauer, Tables 3–4](https://elib.dlr.de/186971/1/Tombrink_Bauer_2022_Rev1_Clean_Version.pdf)
and [Bauer et al.](https://elib.dlr.de/59385/1/NaNO3-Paper_Effstock_Bauer_mit_Header.pdf).
These terrestrial heat-storage sources establish properties and identified
compatibility hazards, not a flight-cell design. The full annotated material
provenance remains in the [PCM dossier](../../modeling/metal_coolers/PCM_MODEL.md).

## Reproduction and acceptance

```
.venv/bin/python -m investigations.cooling_options.mixing 0
.venv/bin/python -m investigations.cooling_options.mixing 0.1
.venv/bin/python -m pytest -q tests/test_pcm.py tests/test_ammonia.py tests/test_mixing.py tests/test_pcm_accessibility.py
```

Completed outputs are immutable: rerun in a clean copy or select a new output
location. Exact inputs, compact histories and conservation reports are retained
under `results/transient/cooling_options/`. `evidence.json` identifies the exact
primary source archive used; current live code is not substituted silently.
The no-PCM sensible-cylinder limit is checked against the independent Fourier/
Bessel solution; zero-mixing and optional scalar inventory balances remain
tested. This completes the retention/conditional-comparison acceptance scope
of #16. Experimentally qualified heat transfer, chemistry, compressors and
v1.1 hardware remain the subjects of their respective open issues.
