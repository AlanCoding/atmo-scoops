# Condensation pressure with the same liquid product

Higher product-processing pressure helps this finite neon-cycle example,
**after paying for extra compression and liquid subcooling**. At a 400 K feed
and warm sink, processing electricity falls from **13.17 MJ/kg at 1 bar** to
**11.44 at 3 bar** and **10.82 at 5 bar**. These are component calculations,
not new spacecraft payoffs or an optimized liquefier.

The subsequent [capacity-limited cycle comparison](DRAWDOWN.md) solves the changed
receiver drawdown at the existing power rating, instead of imposing the old flow.

This pressure belongs to the **coast product plant**. It does not change the
large aft receiver's rating or add a compressor to the valve-fed propulsion
reserve. The incoming air-to-1-bar coast train and the unresolved separation
boundary remain as in the [previous reconstruction](PRODUCT_TRAIN.md).

## An equal endpoint is essential

Condensing at higher pressure produces warmer saturated liquid. Simply opening
a valve to the same 1-bar storage pressure would vaporize part of it. For a
pure species, the equilibrium flash fraction is

`x = (h_liquid_at_high_pressure - h_liquid_at_1bar) / h_latent_at_1bar`.

| Product | Condensation at 3 bar, K | Liquid temperature before pressure reduction, K | Final 1-bar liquid, K | Flash if subcooling is omitted |
|---|---:|---:|---:|---:|
| Nitrogen | 87.907 | 77.175 | 77.243 | **11.16%** |
| Oxygen | 102.024 | 89.999 | 90.062 | **9.70%** |
| Argon | 99.049 | 87.099 | 87.178 | **8.37%** |

The comparison therefore cools each high-pressure liquid to the **enthalpy**
of its 1-bar saturated-liquid endpoint before an isenthalpic valve. Matching
only temperature would be slightly different. In this idealized no-heat-leak
endpoint, the valve produces no vapor and every kilogram remains liquid.
Real storage needs an operating margin, insulation and boiloff control; no
unmodeled vapor recycle is credited here.

Without that subcooling, weighted product loss would be **10.79% at 3 bar** and
**17.17% at 5 bar**. Those streams cannot be compared with full liquid recovery
by quoting only their cheaper condensation work.

```mermaid
flowchart LR
  A[Existing 1-bar separated gas boundary] --> B[Coast product booster]
  B --> C[Warm aftercooler]
  C --> D[200 K and 130 K precooling]
  D --> E[Higher-pressure condensation]
  E --> F[Liquid subcooler]
  F --> G[Isenthalpic valve to 1 bar]
  G --> H[Same final liquid tanks]
```

## What is modeled and paid

The product booster uses real pure-fluid isentropic enthalpy rise, 75%
compressor efficiency and 95% motor efficiency. All motor loss and aftercooling
enter the warm-rejection balance. At 3 bar its adiabatic discharge is about
593 K for N₂, 583 K for O₂ and 694 K for Ar; it is then cooled to the stated
warm boundary. A future hardware choice may instead share compression upstream
of separation or use intercooling. That hardware credit is not assumed here.

Each product condenses on its own temperature level. A separate finite neon
circuit supplies each added subcooler; the example has **eight circuits rather
than five**. A more integrated cold box may combine duties, but would need a
new pressure, mixing and heat-exchanger calculation. Every circuit retains the
previous 1.05 MPa high side, four explicit 1% pressure losses, 78% expander
efficiency and no expander shaft recovery.

The heat exchangers follow real enthalpy paths, including each phase boundary.
`UA = integral[dQ / (T_product - T_neon)]` is integrated separately over those
intervals; the recuperator also has a finite approach and conductance. All cold
fluid stays at least 1 K above the **pressure-dependent pure-product melting
line**, providing a conservative passive-wall freezing screen. It does not
establish contaminated-air or mixture frost behavior.

| 400 K feed/sink; 98% recuperator | 1 bar | 3 bar | 5 bar |
|---|---:|---:|---:|
| Refrigeration, MJ/kg feed | 13.173 | 11.237 | 10.493 |
| Extra product booster, MJ/kg | 0 | 0.208 | 0.328 |
| Combined, MJ/kg | **13.173** | **11.444** | **10.821** |
| Product-side UA, kW/K per kg/s | 65.11 | 67.90 | 69.14 |
| Neon recuperator UA, MW/K per kg/s | 8.469 | 8.015 | 7.845 |

The common 0.250 MJ/kg separation allowance is excluded from this table and
retained separately in the output. It is still an allowance, not a separator
purity/recovery model. Feed fractions remain 75.5% N₂, 23.2% O₂ and 1.3% Ar by
mass. No unseparated liquid-air product is silently substituted.

The new 1-bar result differs slightly from the earlier 13.166 MJ/kg because
argon melting at 1 bar is 7.6 mK above its triple temperature. Applying the
actual-pressure melting margin changes its already narrow cold-fluid span.

![Pressure and recuperator trade](pressure_results.png)

At 99.5% recuperator effectiveness, the corresponding 1/3/5-bar electricity
is **7.422 / 6.832 / 6.657 MJ/kg**, but recuperator conductance rises to
**33.31 / 31.65 / 31.05 MW/K per kg/s**. Lower electricity is not automatically
lower system mass. This study computes duties and UA, not a manufactured
eight-circuit cold box, pressure containment, insulation or deployment package.
The 5-bar endpoint is a tested range limit, not a demonstrated optimum.

## What the saved coast would require

The saved reference's gas withdrawal, receiver pressure and warm temperatures
are imposed. Its feed reaches the warm-aftercooler temperature throughout
active processing, permitting the pressure calculation to be interpolated on
that actual history. Original coast-compressor, rack and separation loads are
retained. The extra booster acts only on the product flow during coast.

| Imposed saved coast | 1 bar | 3 bar | 5 bar |
|---|---:|---:|---:|
| Complete plant electricity, GJ | 61.158 | 53.753 | 51.069 |
| Of which extra product booster, GJ | 0 | 0.816 | 1.288 |
| Peak refrigerator power, MW | 27.861 | 23.901 | 22.380 |
| Peak extra booster power, MW | 0 | 0.396 | 0.625 |
| Extra warm rejection versus saved model, GJ | 24.117 | 16.713 | 14.029 |

The saved reduced plant spent **37.040 GJ** and had a **15.636 MW** refrigerator
rating. Even the 5-bar example exceeds that rating for approximately **1,988 s**.
Pressure integration reduces the discrepancy; it does not make the existing
plant adequate. Enforcing its power limits would change drawdown, thermal
recovery and residual inventory. There is no new payoff until that coupled
cycle and the additional hardware have been sized and checked.

At fixed inlet/final states the whole-process first law is
`Q_warm = h_feed - h_final + W_electric`.
The independent circuit heat-rejection sum agrees within **0.00493 J/kg**
over the saved 400 K pressure/effectiveness grid, below 5e−10 relative. This
includes finite HEOS H/P and S/P round-trip error; rejection is not constructed
by setting it equal to Q+W. The reversible endpoint work stays unchanged when
process pressure changes, another check against a free pressure benefit.

Doubling exchanger samples from 201 to 401 changes product UA by at most
**0.00159%**, and recuperator UA by less than 0.000069%. Refining the coast
warm-temperature interpolation from 5 K to 2.5 K changes local processing
electricity by at most **0.00716%**. Exact states, margins, hashes and load
curves are in [pressure_results.json](pressure_results.json).

## Sources and reproduction

The installed calculation uses **CoolProp 8.0.0 HEOS** pure-fluid equations and
melting correlations. The maintainers' component references identify the
underlying [nitrogen](https://coolprop.org/fluid_properties/fluids/Nitrogen.html),
[oxygen](https://coolprop.org/fluid_properties/fluids/Oxygen.html) and
[argon](https://coolprop.org/fluid_properties/fluids/Argon.html) formulations.
This avoids a pseudo-pure air flash or an assumed constant latent heat.

[Lee et al. (2020)](https://www.mdpi.com/1996-1073/13/19/5089) remains the
laboratory context for the neon circuit family, as qualified in the
[component benchmark](README.md#benchmark-and-model-boundary). Its measurements
do not validate our much larger pressure sweep or eight-circuit hardware.

```
MPLCONFIGDIR=/tmp/atmo-mpl .venv/bin/python -m investigations.cryogenic_process.pressure_report --output /tmp/pressure-new.json
.venv/bin/python -m pytest -q tests/test_product_pressure.py tests/test_product_train.py
```
