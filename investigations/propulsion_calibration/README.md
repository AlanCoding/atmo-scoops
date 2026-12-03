# Propulsion capability audit

The exploratory 278.56-day checkpoint assumes **60% total thrust efficiency at
1,812 s Isp**. This is a development target. It is not a demonstrated nitrogen–
oxygen operating point. Lower efficiency can change the economic result much
more than the recent small improvements in rack allocation or apogee.

This investigation preserves the published reference and does not promote a new
cycle. It supplies a reproducible accounting sensitivity and identifies the
hardware evidence needed for issue #10.

The later [coupled efficiency sensitivity](COUPLED.md) uses the corrected,
resized compressor baseline. An explicitly resized and closure-corrected 40%
case passes nominal/tighter replay at **460.73 days**, versus **355.88 days** at
60%. Those values are distinct from the older paper-only rows below. They still
do not establish a measured air-propulsion efficiency or qualified hardware.

The [ionization-consistent capability study](ION_BUDGET.md) now separates
escaping chemical energy from retained heat, compares molecular/atomic exhaust
at fixed orbit, and derives an analytic Isp trade. Its assumed conversion
capability is explicitly distinct from the laboratory measurements below.

## Comparable evidence, with boundaries kept intact

| Evidence | What it actually establishes | What must not be transferred |
|---|---|---|
| Nakagawa et al., oxygen Hall experiment (2003), abstract | A matched **1,000 s / 9%** thrust-efficiency point; reported propellant utilization 45% | Neither a mature-technology ceiling nor a mixed-air total-system map |
| Brabston et al., nitrogen P5 (2025), Table 2 and Figs. 5–9 | Nitrogen tests: 5–5.4 mg/s, 231.9–278.6 V, 3.08–4.81 kW; reported ranges 1,251–1,724 s and 12.8–16.9% **anode** efficiency | The range extrema are not one matched point. Cathode consumed **0.44 mg/s xenon**; this is not a self-supplied air-only propulsion system |
| Schwertheim et al., RF gridded air thruster (2024), §§IV–V | Thruster and RF cathode both operate on N₂/O₂; thruster 0.197–0.307 mg/s, cathode 0.0154 mg/s and 120 W; screen 1,600/2,000 V. Reported thrust inferred electrically | Their Eq. (3) power and Eq. (2) mass flow exclude the cathode. Add both before system efficiency/Isp; do not combine separate maxima |
| Hall et al., X3 nested Hall thruster (2021/2022), §II.A and abstract | Xenon: **5.4 ± 0.1 N at 99 kW/400 V**; body about 0.8 m diameter and 230 kg. Total thruster power includes magnets and keeper | Not N₂/O₂ efficiency, flight-qualified mass, PPU mass, or multi-gigawatt array validation |

Primary sources: [oxygen experiment](https://www.jstage.jst.go.jp/article/jjsass/51/598/51_598_606/_article/-char/en),
[nitrogen experiment](https://hpepl.ae.gatech.edu/sites/default/files/Journal_Articles/jpp-brabston-august-2025.pdf),
[air RF experiment](https://electricrocket.org/IEPC_2024/385.pdf),
[X3 experiment](https://ntrs.nasa.gov/api/citations/20210013351/downloads/2020-04-B38080.R2_Final.pdf).
The nitrogen paper also distinguishes excitation/dissociation, utilization and
beam divergence losses. A voltage command alone cannot set efficiency.

The present **2 kg/kW head allowance** is comparable in magnitude to X3's
230/99 = 2.32 kg/kW at that test point. This is an engineering anchor, not a mass
fit for air. The existing bus has its own 1 kg/kW allowance; neither coefficient
identifies a qualified high-voltage PPU, oxygen-compatible cathode or cable set.
There is no basis here for a narrow statistical confidence interval around them.

## Electrical and thermal sensitivity

For fixed required impulse J, effective exhaust speed u and efficiency η,

```
m_prop = J/u
E_electric = J*u/(2η)
P_electric = E_electric/burn_duration
Q_retained = f_retained*(1−η)*E_electric
```

The source has J/u = **3,482.77 kg/pass**, a 1,235.14 s centered burn and
**741.96 MW** installed thrust power. At fixed Isp, reducing efficiency changes
electricity, not propellant demand. It does not justify stealing more reserve gas
without changing Isp or commanded impulse.

| Assumed total η | Thrust electricity, GJ/pass | Thrust power, MW | Retained thrust heat, GJ | Paper dry mass, t | Paper payoff, days |
|---|---:|---:|---:|---:|---:|
| 0.60 | 916.4 | 742 | 73.3 | 13,725 | 278.6 |
| 0.40 | 1,374.6 | 1,113 | 165.0 | 19,266 | 391.0 |
| 0.20 | 2,749.3 | 2,226 | 439.9 | 35,889 | 728.4 |
| 0.15 | 3,665.7 | 2,968 | 623.2 | 46,971 | 953.3 |

**Only the first row reproduces a verified cycle.** Other rows are fixed-duty
paper sensitivities, not optimized or physically closed spacecraft. They retain
the model's assumed 20% retention of non-thrust electrical power. They preserve
collection equipment and resize propulsion heads plus the propulsion shares of
battery, solar, bus and thermal masses. Contingency is reapplied once. They do
not solve extra folded volume, deployment time, structural loads or altered
warm-loop temperatures; these omissions can make the larger rows infeasible.
The 15% case is a sensitivity near laboratory anode-efficiency magnitudes,
not a measured total efficiency for this Isp and mixture.

Battery losses are an additional **87.54 GJ/pass** attributed to propulsion in
the source. Neither exhaust kinetic energy nor atmospheric drag work should be
mistaken for retained onboard heat. Unproductive plasma energy can leave in the
plume or hit hardware; its retention fraction needs calorimetry. The script
accepts that fraction separately rather than equating all inefficiency to heat.

## An independent chemical-energy check

For a completely singly-ionized, collimated, equal-speed beam, with unrecovered
ionization energy leaving the vehicle,

```
η_ideal = (u²/2)/(u²/2 + e_chemical)
```

At the saved Isp and N₂/O₂/Ar mass fractions, molecular ions require at least
**49.46 MJ/kg** chemical energy; complete dissociation followed by atomic
ionization requires approximately **124.23 MJ/kg**. The corresponding ideal
ceilings are **76.15% and 55.96%**. Thus 60% is already incompatible with this
particular fully atomic, unrecovered-energy pathway, before additional losses.
This is not a universal ceiling for partial ionization, mixed ion populations,
or a different propulsion mechanism. It is a useful consistency gate on a
proposed efficiency map.

Ionization data are from NIST: [N₂](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7727379&Mask=20),
[O₂](https://webbook.nist.gov/cgi/cbook.cgi?ID=C7782447&Mask=20),
[N](https://physics.nist.gov/PhysRefData/Handbook/Tables/nitrogentable1.htm),
[O](https://physics.nist.gov/PhysRefData/Handbook/Tables/oxygentable1.htm),
[Ar](https://physics.nist.gov/PhysRefData/Handbook/Tables/argontable1.htm).
Dissociation enthalpies use the repository's NASA-polynomial species properties
at 298.15 K; no formation-enthalpy reference is mixed with HEOS.

## Tail footprint, steering and lifetime

Scaling X3's **demonstrated 99 kW point** by power alone requires **7,495 heads**
at the source thrust power: 3,767 m² of face area, or a **77.4 m equivalent
diameter** at an explicitly assumed 80% packing fraction. The craft diameter is
31.7 m. This rejects a literal single-layer X3 copy packed into the drawn tail;
it does not reject higher-power-density developed hardware. Placing several
layers behind one another is not free because downstream heads obstruct upstream
plumes. A remote head structure adds area, mass, loads and pointing constraints.

A plume screen can use 30–40° half-angles with 45° sensitivity, based on
**xenon** ion-current containment measurements: [NASA-173M results, figure 9-3](https://ntrs.nasa.gov/api/citations/20040084644/downloads/20040084644.pdf)
and [University of Michigan measurements](https://pepl.engin.umich.edu/wp-content/uploads/pdf/ICOPS-00-5P02-B_optimize.pdf).
These are not erosion-safe boundaries for air.
The source steering reaches 45.28° relative to the local tangent. Actual
clearance must use steering relative to the rotating spacecraft body and deployed
surfaces, then include charge-exchange tails; a static aft arrow cannot certify it.
Do not charge intrinsic divergence twice if already included in measured thrust.

The source payoff spans approximately **3,783 starts and 1,298 firing hours**.
Laboratory ignition and a performance map do not establish that repeated-life
requirement. The source's 100 Pa downstream feed boundary and 1 m² equivalent
feed area are likewise assumptions; cited experiments do not validate its
blowdown schedule or manifold distribution to thousands of heads.

Finite-burn and solar/battery tradeoffs retain the independently audited
[orbital restoration screen](../orbit_audit/README.md) and
[direct-solar comparison](../reboost/SOLAR_ARCS.md). Lower hardware duty must
pay the energy/angular-momentum steering penalty; continuous thrust is not a
drop-in replacement for the present orbit.

## Reproduction and disposition

```sh
PYTHONPATH=. .venv/bin/python investigations/propulsion_calibration/run.py
.venv/bin/python -m pytest -q tests/test_propulsion_calibration.py
```

[Exact inputs, mass partitions and results](../../results/transient/propulsion_calibration/screen.json).
The zero-change row exactly reconstructs source mass/payoff; energy penalties,
unchanged propellant, ionization limits and module counting have regression tests.
Issue #10 remains open for an air-compatible matched operating map and coupled
replay. A defensible research result here is the size of the unsupported
performance extrapolation, not an invented calibrated efficiency or lifetime.
