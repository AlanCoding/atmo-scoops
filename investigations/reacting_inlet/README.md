# Reacting-inlet equilibrium and mixing bounds

The subsequent [finite-rate quench study](KINETICS.md) adds reaction-time and
chemical-energy histories for explicit closed-batch boundaries. It distinguishes
instantaneous temperature reduction from the continuing heat removal needed
to prevent recombination from reheating the parcel. It remains outside the
capture and primary-cycle model.

The [finite-rate LN₂ mixing comparison](MIXING_KINETICS.md) now distinguishes
ideal mixing before dissociation from injection into already dissociated gas.
Equal total enthalpy and similar eventual temperatures can hide very different
atomic-oxygen histories; initial cooling also does not preserve its density
after recombination reheating.

At the pressure-family reference speed, fully stagnating one kilogram of new air
adds about **31 MJ**. A frozen-molecular temperature is a poor description of the
uncooled state. An independent element- and enthalpy-conserving equilibrium
calculation gives approximately **5,670 K**, with over **99.8% of oxygen nuclei in
atomic O/O⁺ forms**, at the saved perigee front-chamber pressure.

This is a complete-stagnation equilibrium **comparison boundary**. It neither
locates a shock nor predicts reaction time, actual wall flux, pressure recovery
or the surface temperature. The incoming flow need not reach equilibrium before
it meets a cooled sheet. Conversely, a low saved bulk temperature does not prove
that the leading edge never meets dissociated gas.

## What nitrogen mixing can and cannot establish

The calculation adds liquid-N₂ enthalpy on the same thermochemical reference as
the atmospheric gas. Coolant already aboard receives no atmospheric arrival
kinetic energy. For coolant/new-air mass ratio r,

```
h_mixed = (h_air + U²/2 + r h_LN2)/(1+r)
```

After ideal complete mixing, chemical equilibrium is solved at the comparison
pressure, preserving nitrogen, oxygen and argon inventories.

| LN₂ kg per kg new air | Equilibrium temperature, K | Oxygen nuclei in atomic O/O⁺ |
|---:|---:|---:|
| 0 | 5,669 | 99.83% |
| 2 | 4,619 | 99.42% |
| 10 | 2,263 | 19.21% |
| 15 | 1,624 | 0.132% |
| 30 | 837 | Negligible in this equilibrium calculation |

For this energy input, ideal mixing requires roughly **25.2 kg/kg for 1,000 K**,
**11.8 kg/kg for 2,000 K**, or **6.46 kg/kg for 3,000 K**. These are mass ratios
derived from enthalpy, not a guessed nitrogen-to-oxygen molecular count. They
support the originally envisaged large circulating inventory, while retaining
its tank-volume, compression and reliquefaction costs. Recycled coolant is never
new product. Solid cooling removes energy without adding that gas inventory.

The table assumes mixing has already happened. **Injection downstream of a shock
does not retroactively prevent dissociation upstream.** Demonstrating prevention
requires a mixing/reaction/advection calculation for the injector and leading
edge. It also requires cooling and restoring the injected nitrogen each orbit.
The primary model's optional mixing capability remains intact; these equilibrium
numbers do not prove that a particular injector, film or low-incidence plate
arrangement works or is economically inferior in all circumstances.

## Recombination energy is part of the incoming energy

For the unmixed equilibrium gas, the chemical-enthalpy difference between frozen
and recombined composition at 1,000 K is about **23.4 MJ per kg of incoming air**.
This energy is already contained in the original stagnation enthalpy. Adding it
again to the 31 MJ/kg would double-count energy. Its *location and release rate*
matter greatly: gas-phase recombination, catalytic surface recombination and
gas leaving in a metastable state give different hardware loads.

The present primary cycle accounts for arrival kinetic energy but uses frozen
molecular chamber properties. It therefore cannot resolve this allocation.
The equilibrium calculation deliberately has no chemical kinetics: the NASA
species data provide thermodynamics, not a reaction mechanism. Pressure-sensitivity
cases at one tenth and ten times the reference are saved to expose that dependence.

## Materials evidence and the guard's proper role

[Cantera's airNASA9 thermodynamic data](https://github.com/Cantera/cantera/blob/main/data/airNASA9.yaml)
derive from NASA Glenn species coefficients and include neutral and ionized air
species. Argon is added from the installed NASA gas data. The
[equilibrium API](https://cantera.org/dev/userguide/python-tutorial.html) supplies
the HP/TP constrained calculations. Software version and source inputs are
available from the local environment and the numerical register; the code is
independent of the cycle's property interpolation.

[NASA's SiC oxidation study](https://ntrs.nasa.gov/api/citations/20120016706/downloads/20120016706.pdf)
distinguishes protective silica formation from volatile-oxide active attack,
with temperature, oxygen pressure and impurities affecting the transition.
This makes a melting-temperature-only reusable limit inappropriate.
[Yang et al.'s plasma-wind-tunnel measurements](https://link.springer.com/article/10.1007/s40145-021-0540-8)
examine C-fibre/SiC at 800–1,600 °C and 1–5 kPa and relate oxidation behaviour to
atomic-oxygen partial pressure. Those material, pressure and exposure conditions
are not a lifetime qualification for thin monolithic SiC plates at this scoop's
conditions. They are useful test-design evidence, not an imported erosion rate.

The [axial-temperature guard](../front_rack_tip/AXIAL_MODEL.md) can reject a
specified local heat-load scenario. It cannot make its assumed deposition factor
into measured gas–surface physics. A boundary map must eventually specify energy
accommodation, catalysis, oxidation/recession, pressure recovery and uncertainty
over the actual surface state, incidence, pressure and species distribution.
Until then, #9 remains open and deeper-altitude numerical solutions are conditional.

## Reproduction

```sh
PYTHONPATH=. .venv/bin/python investigations/reacting_inlet/run.py
.venv/bin/python -m pytest -q tests/test_reacting_inlet.py
```

[Exact states, elemental/enthalpy residuals and mixing roots](../../results/transient/reacting_inlet/equilibrium.json).
Tests enforce element and energy conservation and independently check the target-
temperature root. No cycle, published payoff or hardware qualification is changed.
