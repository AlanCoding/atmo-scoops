# Pressure, inventory and installed hardware

This investigation develops issue [#22](https://github.com/AlanCoding/atmo-scoops/issues/22)
from the independently replayed, internally sized valve-reserve case. It does not
replace published v1.0.1 or qualify a v1.0.2 flight design.

## Independent and derived quantities

A family fixes receiver pressure, diameter, L/D, apogee, material allocation,
plate dimensions, Isp, burn duration and compressor bank topology. Within it,
four continuous coordinates are exposed:

1. Collected-column batch ratio. A bracketed atmospheric-column calculation
   derives perigee; altitude is not a second redundant freedom.
2. Total rack mass ratio. The five mass fractions remain fixed.
3. Initial reserve mass, expressed in 1,000 kg units.
4. Initial reserve temperature, expressed in 100 K units.

The last two are periodic-state coordinates, not free propellant or cooling.
Three equalities require receiver fill pressure and periodic reserve mass and
energy. Every original finite-tolerance cycle constraint also remains active,
including species closure, collection, thrust delivery and thermal recovery.
One input produces one forward orbit; the model never shoots repeated cycles.

## Installed hardware rule

For the first family, incident density and mass throughput rise together.
Nominal suction volume therefore stays fixed, as do pressure ratios and specific
head. The four banks retain their separate suction/head capacities and integer
module/row allocation. Motors, solar, battery energy, warm storage/radiators,
processing throughput/power, exchangers and liquid storage scale with batch.
This is an explicit grouped sizing rule, not a claim of optimized compressors
or individually optimal equipment. The cycle recomputes real-property work,
temperatures, leakage, actual flow and saturation from the installed hardware.

Higher pressure raises vessel mass. The 30 m bore is an **internal** dimension;
barrel metal occupies the existing 0.85 m radial allowance, and head metal
occupies the head-shape allowance already excluded from usable gas volume.
`compiler.shell_ledger` accounts for those occupied volumes and rejects negative
clearance. Debiting that same metal again from the internal bore would count it
twice. Attachments, buckling and local load paths remain outside this thin-wall
screen. Equipment still reduces the main receiver through the existing explicit
package ledger, and thicker/more extensive racks displace gas.

Reserve length is derived at family creation from the saved pressure/temperature
boundary, a finite feed model and a nominal 5% pre-catch flow margin. Its initial
state is subsequently solved against the actual cycle. This reduced partition
is not silently readjusted inside a cycle. The full finite-valve trajectory must
verify replenishment, supply and periodic isolation.

## Bounded numerical method

Four independent perturbations measure a scaled local response matrix. The
three closure coordinates are batch, reserve mass and reserve temperature;
rack mass is the remaining trade. An affine constrained proposal is only an
initial guess. SLSQP then receives **actual full-cycle objective and constraint
values**, with the measured matrix supplied as its approximate Jacobian.
Prediction errors and solver termination are saved. A tighter independent replay
is required before calling the result accepted.

The local continuation box is deliberately narrow. A boundary hit is reported,
not disguised as a physical limit. The evaluator includes compilation in its
300-second budget and caps each integration at 250,000 RHS calls. Numerical
failures stop the solve; they do not receive invented penalty payoffs. Cached
cycles require identical inputs and a matching physical-source hash.

Physical payoff is dry mass / new useful liquid production rate in the operating
orbit. It excludes circular-apogee export. No synthetic thermal preference is
added here; reacting-inlet edge-flux qualification remains a separate gate.

## Reproduction

Use the local venv and repository root. Saved `family.json`, `base.json` and the
four named derivative summaries define the numerical experiment. Recreate any
cycle with `evaluate.py --family ... --x '[b,k,dm,dT]' --output ... --name ...`.
Run `local.py --folder ... --max-evaluations 8` for the bounded nonlinear search.
The exact selected input and tighter replay are retained separately from ignored
per-evaluation caches. The fixed source is named in `compiler.SOURCE`.
