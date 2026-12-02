# First-row thickness and the conditional bulk-only search

A small thickness redistribution satisfies the local row screen on the new
candidate. Retain the whole-bank material limit in the system optimization
and use the separate row calculation as a component check. This does not
establish that an arbitrary bank-average temperature bounds every hotspot.

## Actual selected candidate: how much thicker?

| Quantity | Uniform rows | Graded to 1000 K | Graded to 950 K |
|---|---:|---:|---:|
| First-row thickness, mm | 1.4318 | 1.4746 | 1.6096 |
| First-row clear gap, mm | 28.9558 | 28.9131 | 28.7781 |
| First-row peak, K | 1017.65 | 1000.00 | 950.00 |
| Total SiC mass, t | 24.7866 | 24.7866 | 24.7866 |

At the cap, this is **0.043 mm extra** in the first row; a 50 K margin needs **0.178 mm extra**.
The 950 K allocation is 1.6096 / 1.3726 / 1.3726 / 1.3726 mm.
Its row peaks are 950.0 / 314.8 / 300.2 / 300.0 K.
The extra first-row material is taken equally from the other three rows.
Center pitch, axial lengths, total mass, wetted area and total fluid volume
are unchanged. Uniform temperature is unnecessary: every row passes.

At a common gas state, first-row viscous resistance increases 1.86%; the whole-bank increase is 0.0076%.
The serial hot-gas diagnostic changes ideal friction work from 792.09 to 799.87 MJ.
That is 10.91 MJ additional electrical-work proxy, or 0.044% of the cycle electrical load.
The first row's fully exposed cooldown is 15.01 minutes; through-thickness diffusion scale is 0.062 s.
The absolute hot-gas hydraulic calculation is not a validated pressure-flow
solution. It holds the saved pressure history fixed; significant pressure
loss requires a coupled inlet model. The [method](README.md) states these
limits and the separate, deliberately aggressive smaller-bank example.

## Full-cycle result

| Quantity | Earlier guarded search | Bulk-only comparison |
|---|---:|---:|
| Physical operating-orbit payoff, days | 741.168 | **734.969** |
| Dry mass, t | 720.500 | 716.346 |
| Net new liquid, kg/pass | 71.635 | 71.823 |
| Admitted incident gas | 99.93282% | 99.92111% |
| Perigee, km | 92.94049 | 92.92351 |

Both craft are 9 m in diameter, 135 m long, with 2000 km apogee.
Improvement: 6.20 days (0.84%).
The five blended rack peaks are 519.9 / 365.5 / 341.2 / 328.9 / 313.3 K.
The existing 1000 K SiC and 550 K aluminum material limits remain active.
Only the independent uniform-first-row cap and synthetic temperature
preference are removed. The primary cycle still uses uniform plates;
grading and its incremental hydraulic correction remain offline as requested.
This is therefore a conditional pre-result, not a new published version.
Payoff excludes export/circularization to a high circular delivery orbit.

## Search scope and numerical evidence

| Independent coordinate | Selected | Lower | Upper |
|---|---:|---:|---:|
| L/D | 15 | 14 | 15 |
| batch scale | 0.96865589 | 0.94 | 1.01 |
| total rack factor | 3.0327504 | 2.9 | 3.15 |
| initial reserve mass factor | 1.1615945 | 1.1 | 1.23 |
| initial reserve K | 318.35215 | 310 | 330 |

Only boundary hit: L/D. Length remains scope-limited; no finite best length is established.
Rack proportions remain fixed. Lower total rack inventory is limited by
collection/cooling/pumping performance: the 3.0 multiplier admits only
99.8395%, below the unchanged 99.9% requirement. Bulk SiC temperature alone
would permit less material, but that would not be an accepted scoop.

SLSQP: `Optimization terminated successfully`. Final refinement: 1 iteration(s), 2 new cycles, 168.0 s.
This excludes the exploratory trials and fresh derivative probes described
in the method. Measured local response gradients guide the optimizer;
actual integrated objective/constraints determine acceptance. This is a
successful local constrained comparison, not a global optimality certificate.
Tighter replay: 96.6 s, payoff change +0.000333 days, admission 99.92111%.
Tight receiver-fill residual: +0.00272677 Pa; total reserve-mass residual +8.57373e-05 kg.
Tight species conservation error 7.96e-13 kg; energy error 5.24e-10 MJ.
Each candidate is one forward integration. Complete collection, reserve
feed, receiver fill, thermal/electrical periodicity and conservation checks
retain their existing acceptance tolerances.

Exact compact evidence: [selected](bulk_search/selected.json), [tight](bulk_search/tight.json),
[solver exit](bulk_search/termination.json), [row audit](candidate.json).
Regenerate this report with `.venv/bin/python -m investigations.row_thickness.report`.
