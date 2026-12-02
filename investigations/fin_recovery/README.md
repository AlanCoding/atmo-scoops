# Coast-cooled fins: conduction sets a useful size, not a complete optimum

The proposed division of labor works physically: thin gas-contact metal absorbs
heat in the pass, and heat travels sideways into coolant tubes over the coast.
The relevant material property is **thermal diffusivity**,
`alpha = k/(rho cp)`, not conductivity alone. With the current aluminum proxy,
`k = 150 W/(m K)`, `rho = 2700 kg/m³`, and representative `cp = 960 J/(kg K)`,
`alpha = 5.79e-5 m²/s`. The actual heat-capacity function rises from about 899
J/(kg K) at 300 K to 1,014 J/(kg K) at 550 K.

The diffusion distance `sqrt(alpha t)` is about **6 cm in 60 s** and **51 cm
in 4,510 s**. These are characteristic penetration distances, not full recovery
spans. A 1 mm sheet equalizes through its thickness in roughly 0.02 s by this
same estimate, while lateral conduction over a fin can take most of a coast.
This is precisely the useful separation between pulse absorption and recovery.

This is an offline component investigation, using the current 9 m development
candidate's four downstream masses and temperatures. It changes **no spacecraft
payoff** and does not claim that new fins inherit the existing plate correlation.
The front SiC rack remains a deployable radiator.

![Two fin geometries](geometry.svg)

## The geometric distinction

A longitudinal fin is a strip running along a tube. Heat travels approximately
straight across its width to the tube. Gas can run parallel to both fins and tube.
A four-fin star is an example, not a final exchanger: a sparse star does not retain
the dense parallel passages of the existing plates.

A circular fin is a disk around a tube, repeated at an axial pitch. Gas flows
parallel to disk faces, **across the tube axis**, not into a solid disk. Heat flows
radially toward a small central ring. Its conduction area shrinks as it approaches
the root. This spreading resistance makes a material-only `sqrt(alpha t)` estimate
optimistic unless the root radius is included. The tube adds a gas obstruction;
new gas-side loss and heat-transfer calculations are still required.

For a straight strip with an insulated tip and a root held cold, the slowest
thermal mode is

`tau = 4 ell² / (pi² alpha)`.

Cooling the *hottest tip* from 550 K to 300 K with a 290 K root takes approximately
`1.42 ell²/alpha`. Fin thickness cancels from this ideal diffusion time: making a
strip thicker increases lateral conductance and heat capacity in the same ratio.
It does not cancel from the gas absorption, tube film loading, contact geometry
or inventory optimization.

For disks the solver uses the axisymmetric equation

`rho cp(T) dT/dt = (1/r) d/dr [k r dT/dr]`,

with an insulated outer edge and a finite-resistance inner boundary. For each
radial cell the conduction resistance is `ln(r2/r1)/(2 pi k thickness)`.
Separate series resistances represent the fin/tube joint, tube wall and fluid
film. That explicitly counts the narrow root instead of treating the entire fin
as isothermal.

## Calculated sizes

The current orbit lasts **106.0 minutes**. Starting recovery at the existing
plant-start time, +650 s, and requiring recovery by the saved cycle endpoint,
+5,160.4 s, leaves **75.2 minutes**. We do not use the extra time up to the next
dive to evade the specified starting-state closure.

The comparison below starts all metal uniformly at 550 K and asks when its hottest
point reaches 300 K. The tube has 10 mm outside diameter and 8 mm inside diameter;
the fin is 1 mm thick. Circular fins have a 16 mm axial pitch. The finite-root
screen assumes `h_joint = 10,000 W/(m² K)` and `h_fluid = 1,000 W/(m² K)`;
these are sensitivity assumptions, **not measured component capabilities**.

| Reach from tube surface | Straight fin, finite root | Circular fin, ideal cold root | Circular fin, finite root |
|---|---:|---:|---:|
| 10 cm | 7.5 min | 12.5 min | 40.0 min |
| 15 cm | 14.2 min | 31.6 min | 91.6 min |
| 20 cm | 23.0 min | 60.6 min | 165.8 min |
| 25 cm | 33.8 min | 100.4 min | 263.2 min |
| 40 cm | 78.4 min | 288.6 min | 699.5 min |

**Start a circular-fin design around 12 cm reach, roughly 25 cm disk diameter.**
This has recovery headroom in this particular screen. With a nearly ideal bonded
joint and a 3,000 W/(m² K) fluid film, a 20 cm reach takes about **76 minutes**.
Thus 10–20 cm is a useful initial range; neither 12 cm nor 20 cm is an economic
optimum. Smaller fins require more tubes and joints; those tubes also obstruct the gas
path. The tube-only mass is not the whole cost of reducing span. A broad tube
collar or several tubes penetrating a plate can reduce the
root bottleneck. A longitudinal-fin design admits much larger spans, but its
packing and gas passages must be developed separately.

![Cooldown comparison](cooldown.svg)

Using each stage's actual sheet thickness/pitch and peak temperature gives
maximum circular-fin reaches of approximately **13.6, 14.2, 14.7 and 18.2 cm**
for racks 2–5 under the finite-root assumptions. The receiver can tolerate larger
fins because its heat pulse is cooler. A common 12 cm reach returns all four
calculated tips below their current starting temperatures in this prescribed
cooldown. This is a recovery screen for the prescribed initial heat inventory, not a recurrent coupled solution. The fin faces are insulated during recovery: continued heat input from remaining hot gas and coolant warming are not included. Both must enter the coupled calculation.

The four retained Al inventories total about **6.48 tonnes**. Their summed
peak-to-start sensible storage is about **1.05 GJ**, or 232 kW averaged over this
window. These maxima are not simultaneous and do not replace the integrated
cycle heat ledger. A finite radiator/pump/coolant circuit must provide that heat
path; a held 290 K coolant boundary does not provide it for free.

At 12 cm reach, the estimated fin count and straight tube length are in
[results.json](results.json). These tube-only inventories omit return bends,
headers, pressure containment, joints and supports, and are **not a cooling-system
mass estimate**. The circular disk envelopes also require at least 25 cm flow
depth per uncut disk. Several current banks are shorter than that; their volume
and flow layout must be changed explicitly rather than inserting disks into the
old drawing and leaving all gas coefficients untouched.

## Ammonia protection is a separate requirement

The coolant need not carry the full dive pulse to the radiator. It must either
remain in a permitted local phase/state, or have an intentional drainage/vapor
accommodation scheme. A single-phase liquid calculation cannot simply run through
boiling. At 2, 5 and 8 MPa the calculated ammonia saturation temperatures are
**322.5, 362.0 and 386.1 K**, all below its approximately 405 K critical point.

Our uniform-hot-fin startup is a conduction screen, not proof that an ammonia
channel survives that startup as liquid. The local tube/film temperature must be
tracked during protection flow and refill. A cold root left by protective dive
circulation makes the initial metal profile nonuniform and can help. A drained
channel avoids trapped-fluid pressure but introduces refill/boiling dynamics.
Neither needs to remove the entire fin's heat within the atmospheric minute.

A practical component solve should therefore carry radial/strip metal enthalpy,
finite channel and reservoir inventory, real ammonia phase properties, wall
conduction, film and pump losses, radiator deployment and temperature-dependent
radiation. Close all those inventories over one cycle in the outer solve. Fix a
reasonable fin topology first; then optimize tube spacing, total metal, coolant
flow and radiator area as a subsystem. This preserves the existing allocation
approach without adding every spatial temperature to the design-variable vector.

## Reproduction and checks

```
OPENBLAS_NUM_THREADS=1 .venv/bin/python -m investigations.fin_recovery.run
MPLCONFIGDIR=/tmp/atmo-mpl OPENBLAS_NUM_THREADS=1 .venv/bin/python -m investigations.fin_recovery.report
.venv/bin/python -m pytest -q tests/test_fin_recovery.py
```

The constant-property strip is checked against the exact eigenfunction solution.
The variable-heat-capacity disk uses conservative finite volumes; doubling 120
radial cells to 240 changes the example tip by much less than 0.01 K. The root
heat ledger closes to floating-point accuracy. These verify equations and grid
resolution, not joint conductance, material lifetime or gas-side performance.

Sources:

- [NIST aluminum Shomate coefficients](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7429905&Table=on&Type=JANAFS)
  establish the temperature-dependent solid heat capacity used here. This is
  elemental-Al caloric data, not a selected structural alloy qualification.
- [NIST 6061-T6 data](https://www.nist.gov/mml/acmd/aluminum-6061-t6-uns-aa96061)
  provide a near-room-temperature conductivity comparison. Their published fit
  ends at 300 K: it does **not** validate a constant 150 W/(m K) through 550 K.
  That inherited conductivity remains a stated proxy requiring alloy-specific
  high-temperature data; conduction-limited allowable reach scales roughly with
  its square root.
- [Lubarda and Lubarda, transient conduction derivation](https://maeresearch.ucsd.edu/~vlubarda/research/pdfpapers/IntJMEST23.pdf)
  establishes the slab eigenvalue problem and finite convective boundary form.
  Our disk network is derived from cylindrical Fourier conduction instead.
- [CoolProp ammonia formulation and references](https://coolprop.org/fluid_properties/fluids/Ammonia.html)
  identify the real-fluid equation used for the saturation calculations. The
  fin-to-fluid heat-transfer coefficients in this screen are not supplied by that
  equation of state.
- [Earlier fixed-store work](../fixed_stores/README.md) already demonstrated finite
  lateral conduction and circuit recovery with water. This investigation resolves
  the fin shape/root question at the new 9 m reference; it does not relabel that
  water circuit as ammonia.
