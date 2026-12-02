# Independent first-row convective thermal diagnostic

This diagnostic assumes equal thickness and equal mass per row. The later
[thickness-grading investigation](../../investigations/row_thickness/README.md)
tests that assumption separately. A failing uniform first row does not establish
that a mass-redistributed bank fails. Its bulk-only comparison retains the SiC
material limit and checks the proposed grading offline; it does not silently
change this archived uniform-row calculation.

The primary cycle has one blended metal temperature per chamber. That is not a
first-row temperature prediction. This diagnostic allocates the actual front
SiC bank's mass, wetted area and axial depth equally among its physical offset
rows, then independently integrates the first row's thermal inertia. It neither
changes the primary cycle nor adds a second heat load to its energy ledger.

## Gas boundary and heat exchange

The incoming admitted stream has stagnation enthalpy
`h0 = h_atmosphere + v_relative²/2`. Its temperature, frozen-composition heat
capacity and gas constant are found by an element/enthalpy-conserving Cantera
chemical-equilibrium calculation at the primary cycle's front-chamber pressure.
This reuses the existing NASA species thermodynamics. A 31 MJ/kg stagnation
increment cannot be inverted using the primary frozen-molecular table without
exceeding its temperature domain. The equilibrium boundary avoids that silent
clamp; it is a complete-stagnation model, not a shock location or reaction-rate
prediction. There is no adjustable deposited-energy fraction.

This study uses the primary reference's fixed N2/O2/Ar mass fractions
(0.755/0.232/0.013) and zero injected coolant. Different inlet composition or
LN2 injection requires a matching boundary enthalpy/species treatment; the
primary simulator's mixing support is not removed by this scoped diagnostic.

The row uses the existing plate-channel convection and accommodation resistance
in series. Its actual physical gap is used: one row cannot independently claim
the smaller equivalent thermal gap attributed to all successive offset rows.
The same continuum conductivity approximation, Pr=0.71, accommodation coefficient
and through-thickness conductivity used by the main cooler model are retained.

At each time, with current metal temperature Ts, calculate:

```
M_row = M_bank / N_rows
A_row = A_bank / N_rows
UA = h_convective × A_row
C_secant = mdot × [h0 − h_equilibrium(Ts)] / (T0 − Ts)
effectiveness = 1 − exp(−UA / C_secant)
Q = effectiveness × mdot × [h0 − h_equilibrium(Ts)]
M_row cp_SiC(Ts) dTs/dt = Q
```

At the intended sub-1000 K metal temperatures, the wall-temperature gas enthalpy
is approximated with the existing recombined molecular mixture. This includes
available recombination energy in the secant enthalpy capacity without counting
it a second time. It is an equilibrium heat-exchanger approximation, not a model
of catalytic versus gas-phase recombination or atomic-species transport. At
higher rejected temperatures this molecular wall-state approximation becomes
less reliable; those runs are thermal screens, not qualified predictions.

The finite-flow effectiveness prevents heat removal exceeding the available
stream enthalpy. Zero incoming flow gives zero incoming convective heat. The
transient uses the existing extended SiC heat-capacity intervals instead of
clamping heat capacity at the policy limit. Gas temperature and pressure evolve
through the pass; metal temperature is integrated, not inferred from peak power.

This is the **first physical row's lumped temperature**, not the maximum within
the first millimetre of a plate. It assumes through-thickness uniformity and does
not resolve axial solid gradients, directed pre-shock particle impacts, supports,
oxidation or catalytic surface heating. Later cooling is irrelevant to the peak
admission-driven temperature calculated here. No coast cooling credit is used
to reduce that peak.

The present observer starts 300 s before perigee and stops at the compressor
cutoff. The [selected orbit's window check](../../investigations/starship_length/window_check.json)
bounds all earlier admitted-stream energy assigned to this row at less than
0.1 K additional rise. This window must be extended for any different orbit
where that omission is appreciable; it is not a universal encounter duration.

## Acceptance and objective

Use the existing provisional 1000 K hard cap and separate preference penalty
starting at 900 K. Report physical mass-payoff days separately from penalty/score
days. The optimizer must enforce both the row limit and all original cycle
constraints. The limit is a study policy, not a melting-point or life guarantee.
The earlier prescribed-deposition guard remains archived for reproducing its
investigations; it is not the new diagnostic's heat-transfer boundary.

Implementation: `atmo_scoops/transient/front_row.py`. The new 9 m length study
uses this diagnostic after each forward cycle, before accepting or ranking it.

## Reference basis

- [Cantera thermodynamic properties](https://cantera.org/stable/python/thermo.html#cantera.ThermoPhase.equilibrate): `HP` equilibrium conserves enthalpy and pressure while solving composition. This establishes the boundary-state calculation, not reaction times or a heat-transfer coefficient.
- [NIST SiC solid heat capacity](https://webbook.nist.gov/cgi/cbook.cgi?ID=C409212&Table=on&Type=JANAFS): temperature-dependent Shomate heat capacity supplies the row's thermal inertia, including above-limit diagnostic states.
- [Existing plate model](PLATES.md): channel convection, accommodation resistance and finite-flow effectiveness supply the heat-transfer calculation. These are reduced correlations, not a reacting inlet validation.
