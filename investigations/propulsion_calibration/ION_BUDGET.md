# Link exhaust chemistry, Isp, electricity and retained heat

The propulsion capability can no longer be varied coherently by changing an
independent efficiency alone. A completely ionized plume carries chemical
energy as well as directed kinetic energy. This investigation makes that
partition explicit, passes the resulting coefficients into one forward cycle,
and sizes the supporting power and thermal equipment. It is a conditional
capability study, not a measured air-thruster map or a new published design.

The comparison starts from the **355.88-day development reference** with corrected
compressor mass. It does not modify the frozen **306.4-day v1.0.1 publication**,
and does not combine the separate fixed-cooler, real-fluid warm-store or detailed
cryogenic investigations. All payoffs here concern product in the operating
orbit; circular-apogee export remains additional work.

## Energy accounting

Take effective exhaust speed `u = g0 Isp`. Two declared limiting pathways are
examined: all N₂/O₂ leave as singly ionized molecules, or all are dissociated
and leave as singly ionized atoms. Ar remains singly ionized in both. Every
species has the same directed speed in this simplified accounting. Chemical
energy leaves with the exhaust; no recovery is credited.

For one kilogram of propellant,

```
k = u²/2                         directed kinetic energy, J/kg
e = chemical energy             ionization, plus dissociation when atomic
E = (k + e)/eta_other            electrical input, J/kg
L = E - k - e                   other losses, J/kg
Q = f_retained * L              retained spacecraft heat, J/kg
eta_thrust = k/E
```

The remainder `e + (1-f_retained)L` leaves with the plume as non-directed energy.
The existing cycle already distinguishes propulsion electricity, directed
impulse, onboard heat and escaping energy. Its equivalent retained-loss
coefficient is therefore `Q/(E-k)`. This conversion avoids charging the same
escaping ionization energy to the warm radiator as well.

The reference mixture by mass is 75.5% N₂, 23.2% O₂ and 1.3% Ar. Chemical inputs
are **49.455 MJ/kg for molecular ions** and **124.228 MJ/kg for atomic ions**.
Evaluated molecular ionization energies are 15.581 eV for
[N₂](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7727379&Mask=20) and 12.0697 eV for
[O₂](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7782447&Mask=20).
The [N](https://physics.nist.gov/PhysRefData/Handbook/Tables/nitrogentable1.htm),
[O](https://physics.nist.gov/PhysRefData/Handbook/Tables/oxygentable1.htm) and
[Ar](https://physics.nist.gov/PhysRefData/Handbook/Tables/argontable1.htm) atomic
values are from NIST. Dissociation uses the repository's NASA species enthalpy
differences at 298.15 K. These data establish minimum chemical costs, not plasma
utilization, charge-state distribution, wall loss, divergence or lifetime.

The explicit example assumes **eta_other = 0.8** and **f_retained = 0.2**.
Those are R&D assumptions. They are not the 12.8–16.9% measured nitrogen **anode**
efficiencies discussed in the [evidence review](README.md). At 1,811.985 s,
the example gives total thrust efficiencies **60.92% molecular / 44.77% atomic**.
Retained heat is 4% of electrical input in both cases. The old 60%/20%-retention
model retained 8%. Neither 4% nor 8% is a measured calorimetric result for this
craft. A partly ionized, mixed-speed, recombining or multiply charged exhaust
needs a different budget; the atomic value is not a universal efficiency ceiling.

## What the coupled comparison changes

The worksheet resizes the propulsion shares of battery, solar and bus mass,
installed heads at the existing kg/kW assumption, and warm storage/radiators
for the new retained heat plus battery losses. It compiles their new folded
volumes before running the cycle. Collection racks, compressors, cryogenic
capacity, diameter, length, burn schedule, Isp and orbit remain fixed.

Every input is integrated once. Initial reserve mass and temperature are then
corrected externally using measured +2 kg and +1 K probes. No gas is created to
repair closure, no repeated cycles run silently, and no tolerance is relaxed.
The existing valve-only reserve and feed-capacity limits remain active.

For this experiment, **perigee stays at 84.99924 km and apogee at 2,000 km**.
The receiver fill target is a matching datum, not its pressure rating. Its new
target is taken from the first resized case's peak, then held during reserve
correction and refinement. This explicitly allows the changed thermal state to
change pressure. The pressure ratings and ≥99.9% capture requirement remain
unchanged. It is not a claim to restore the earlier prescribed receiver pressure
at the same temperature or to optimize altitude.

## Fixed-Isp cycle results

| Quantity | Previous scalar capability | Molecular-ion pathway | Atomic-ion pathway |
|---|---:|---:|---:|
| Total thrust efficiency | 60.00% | 60.92% | 44.77% |
| Thrust electricity, GJ/pass | 916.42 | 902.62 | 1,228.14 |
| Retained thrust heat, GJ/pass | 73.31 | 36.10 | 49.13 |
| Installed thrust electrical power, MW | 741.96 | 730.78 | 994.33 |
| Dry mass, tonnes | 17,538.1 | 17,219.3 | 20,748.9 |
| New useful liquid, kg/pass | 3,628.60 | 3,628.61 | 3,628.51 |
| Conditional operating-orbit payoff, days | 355.878 | 349.409 | 421.043 |
| Warm-store peak, K | 430.87 | 426.60 | 426.18 |

The column headings describe assumptions, not alternative thrusters already
available to build. Both pathway cases pass the numerical cycle constraints
after the external inventory correction. All consume the same **3,482.77 kg**
of propellant for the same commanded impulse. The small product differences
come from residual closure and altered valve/thermal histories, not a different
propellant demand. Capture exceeds **99.98%** in all three cases.

The atomic case adds **3,210.88 tonnes**: solar +1,022.62 t, batteries +774.86 t,
thrusters +504.75 t, bus +252.38 t, warm hardware +21.05 t and contingency
+642.18 t, partly offset by −6.95 t of vessel shell. Collection machinery is
unchanged. Shell mass decreases because the larger folded power system reduces
receiver volume at fixed pressure rating; it is not extra storage capacity.

Despite its greater electrical demand, the atomic case retains **less thrust
heat** than the old scalar model. Added battery losses offset that saving, so
warm hardware grows slightly. Changing total efficiency and holding the same
fraction of *all* non-thrust power onboard would give a different answer. Both
chemical-energy accounting and heat-retention assumptions therefore matter.

The molecular correction is −1.387 kg / +0.09346 K of initial reserve; the
atomic correction is +18.492 kg / −1.06169 K, relative to each resized worksheet.
Their scaled Jacobian condition numbers are 7.75 and 8.96. The atomic final
reserve drift is about 0.0145 kg and 0.0060 MJ; its tighter replay changes payoff
by **0.0000663 day**. No numerical instability, missed thrust or artificial gas
refill is used to obtain that result. The molecular tighter replay changes
payoff by 0.0000489 day. Minimum sampled feed capacity during the burn is
1.0145 times demand in the molecular case and 1.2615 times demand in the atomic
case; the narrow molecular margin is a model result, not qualified feed hardware.
Global species/energy residuals remain below 6e-11 kg / 2e-8 MJ. Nominal runs
take about 108–111 seconds; tighter runs take 144–145 seconds.

## An Isp trade that can be solved on paper

For fixed required impulse `J`,

```
m_prop = J/u
E_electric/J = (u/2 + e/u)/eta_other
u_at_minimum_electricity = sqrt(2e)
```

Thus electricity per impulse has a minimum at **1,014 s molecular / 1,607 s
atomic**. With fixed efficiency and no chemical cost, this minimum is absent:
reducing Isp would keep reducing electricity while consuming more propellant.

A fixed-duty mass worksheet can go one step further. Let recoverable batch mass
before propulsion consumption be `A`; let dry mass be `M + K E_electric`, where
`M` includes fixed collection hardware and `K` sizes attributed power/thermal
hardware. Define `b = K J / eta_other`, in consistent joule units. Then

```
payoff / orbit_period = [M*u + b*(u²/2 + e)] / [A*u - J]
u_opt = [J + sqrt(J² + 2*A*(M*J/b + A*e))] / A
```

The positive-product domain is `u > J/A`, or **Isp > 887.4 s** here. The unique
stationary minimum lies above the electricity minimum because consuming less
propellant leaves more saleable product. With the declared 0.8/0.2 capability,
the paper optima are **2,734 s / 310.1 days molecular** and
**3,116 s / 342.7 days atomic**. These are analytic worksheet results, **not
accepted cycle payoffs or constrained-optimizer results**.

![Conditional Isp sensitivity](ion_isp.svg)

This worksheet holds collection hardware, its load, the burn schedule and
recoverable batch fixed. In particular, it does **not** enlarge the liquefaction
plant for the additional product, resize liquid/reserve storage, verify lower
propellant feed, recompile changed packages or resolve temperature and electrical
closure at the new Isp. It provides a direction for a future staged sizing
calculation, not free production. The dotted line is the coupled comparison's
1,812 s Isp. The graph's payoff axis is restricted to show the minima; the
low-Isp tail diverges as net product tends to zero.

## Reproduction

`ion_budget.point` converts the declared pathway/Isp into energy-consistent
scalar capabilities. Changing Isp requires recomputing that worksheet; keeping
its derived efficiency fixed would defeat the physical relation being studied.
The primary model retains its general scalar interface so existing experiments
and the published reference do not change implicitly.

```
.venv/bin/python -m investigations.propulsion_calibration.ion_run --path atomic --output results/transient/ion_propulsion/atomic
.venv/bin/python -m investigations.propulsion_calibration.ion_run --path molecular --output results/transient/ion_propulsion/molecular
MPLCONFIGDIR=/tmp/atmo-mpl .venv/bin/python -m investigations.propulsion_calibration.ion_report
.venv/bin/python -m pytest -q tests/test_ion_propulsion_budget.py
```

Each cycle has a 300-second / 250,000-RHS cap. Named output folders refuse
overwrite. The external correction script reads the base and +2 kg / +1 K
probes, records its Jacobian and emits the exact corrected command; tighter
replay uses `--rtol 2e-9`. Full histories are regenerable and ignored. Compact
profiles, exact inputs, failed residuals and source hashes remain evidence.

Issue #10 remains open for gas-matched measured operating maps, air-compatible
feed/head hardware, plume clearance and repeat life. The paper capability does
not justify closing those physical questions.

The [frozen evidence registry](ion_evidence.json) links the exact runtime archive,
[cycle comparisons](ion_results.json), compact curves and [paper worksheet](ion_paper.json).
After archiving the completed runs, the command wrapper was hardened to return
a nonzero status on integration failure and restore its alarm handler, and the
capability worksheet now rejects nonfinite compositions. The enhanced sizing helper was also moved into `ion_sizing.py`, preserving the
older efficiency study’s hash-checked helper. Its default outputs are tested
identical to that helper. These validation/organization changes do not alter
the accepted numerical inputs or equations; the archived source remains the
authority for reproducing the recorded runs exactly.
