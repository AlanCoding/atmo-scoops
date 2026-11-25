# Finite radial access to latent heat

This independent component model tests the legacy PCM rack's lumped internal
conductance. It does not replace current sensible plates or calculate a new
spacecraft payoff. Gas-side exchange, shell resistance, contacts and radiator
capacity must be coupled before making that comparison.

## Model and checks

A unit-length cylinder is divided into equal-volume annuli. Each cell stores
specific enthalpy, including a finite latent plateau at the material melting
temperature. Adjacent cells exchange heat through cylindrical conduction;
the center is insulated and the outer core temperature is prescribed. Summed
cell energy equals integrated surface heat. Density is fixed for this thermal
problem; expansion and containment are separate constraints. Conductivity is
the smaller tabulated solid/liquid value and no convective enhancement is used.

For quasi-steady inward cylindrical freezing, with negligible sensible heat,

`t_freeze = rho L R² / (4 k ΔT)`

`t/t_freeze = f + (1−f) ln(1−f)`

where `f` is the frozen volume fraction. At half the total freeze time about
81.3% is frozen, rather than the 50% implied by a constant latent-power model.
The legacy conductance `4πk length` recovers total time, but not this trajectory.

For a 5 mm nitrate-eutectic core, 5 K wall depression and very small Stefan number
4.63e-5, the analytic freeze time is **723.403 seconds**. Numerical timing errors
at 16/32/64 cells are −2.148% / −1.076% / −0.538%. A 128-cell run exceeded its
60-second budget and is recorded as unresolved, not as a physical rejection.
The zero-latent sensible limit agrees with the independent cylindrical
Fourier/Bessel solution to 0.1 K at 32 cells. Energy closure is tested separately.

## Ideal 60-second hot-surface experiment

Start the complete core at 300 K, prescribe its surface at 520 K for 60 seconds,
then at 300 K for 1,800 seconds. The 520 K boundary is deliberately warmer than
the current 490 K downstream peak: this is a redesigned-stage possibility.

| Core | Radius, mm | Absorbed kJ/kg core | Peak mean melt fraction | Legacy lumped kJ/kg core |
|---|---:|---:|---:|---:|
| Nitrate eutectic | 1.5 | 409.50 | 100% | 409.50 |
| Nitrate eutectic | 4.5 | 322.38 | 48.86% | 239.83 |
| Nitrate eutectic | 9.5 | 187.55 | 13.81% | 91.42 |
| Tin | 4.5 | 111.12 | 100% | 111.12 |
| Sodium nitrate | 4.5 | 291.84 | 0% | 261.06 |

The 4.5 mm eutectic result uses 64 cells; 32 cells differ by 0.040% in heat and
0.068 percentage points in melted fraction. Other rows use 32 cells. Every
case refreezes and returns its center to within 0.001 K of 300 K under the
**ideal imposed cold surface**. This is a conduction result, not proof an
installed radiator can maintain that surface or complete the same recovery.

Larger cores sacrifice accessible heat per kilogram on this short pulse.
Tin accesses its latent heat quickly but has modest total specific capacity.
Sodium nitrate never reaches its 579 K transition here. Casing, ullage,
conductive inserts and pipe/radiator hardware further change assembly-level
mass effectiveness; none is hidden inside these core-only numbers.

![Radial PCM pulse and recovery](radial_pulse.png)

## Reproduce

```
.venv/bin/python -m investigations.pcm_accessibility.benchmark --cells 64
.venv/bin/python -m investigations.pcm_accessibility.pulse nitrate_eutectic --radius-mm 4.5 --cells 64
.venv/bin/python -m investigations.pcm_accessibility.report
```

Use a clean output directory to repeat completed numerical cases. Each command
has a 60-second cap and records failures. Constants and their primary sources
are in the [PCM model dossier](../../modeling/metal_coolers/PCM_MODEL.md).
The [options investigation](../cooling_options/README.md) distinguishes material
placement, hardware qualification and current-cycle nitrogen mixing.
