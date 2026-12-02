# Preliminary 9 m constrained length result

The SLSQP search and independent tighter replay both pass. This is a
local, grouped-variable development result with deployable SiC/Al coolers,
not a v1.0.2 release or a new publication reference.

| Quantity | Result |
|---|---:|
| Outside diameter / length | 9.0 m / 135.00 m |
| L/D | 15.000000 |
| Perigee / apogee | 92.9405 / 2000 km |
| Physical operating-orbit payoff | **741.168 days** |
| Starting feasible payoff | 751.360 days |
| Synthetic temperature penalty | 1.3566 days |
| Optimization score | 742.525 days |
| Dry mass | 720.500 t |
| Incident atmospheric batch | 151.536 kg/pass |
| Admitted fraction | 99.93282% |
| Net new liquid | 71.635 kg/pass |
| First physical SiC row peak | 953.804 K |
| Provisional row cap | 1000 K |
| Total rack inventory | 32.820 t |
| Main-receiver gas volume | 1483.960 m³ |
| Equipment allowance utilization | 79.57% |

Physical payoff excludes product export/circularization. Synthetic penalty
days are a design preference, not energy or production losses.

## Search coordinates and limits

| Coordinate | Selected | Lower | Upper |
|---|---:|---:|---:|
| L/D | 15 | 14 | 15 |
| batch ratio | 0.9660195 | 0.8962033 | 1.036203 |
| total rack factor | 3.387822 | 3.2 | 4.2 |
| reserve initial mass factor | 1.166218 | 1.017429 | 1.317429 |
| reserve initial K | 317.2722 | 298 | 330 |

Bound hits: L/D.
A length-bound result does not establish a finite best length. The initial
length bound is scope, not a material or structural limit. The thermal
screen can favor more SiC instead of necessarily imposing a minimum altitude.
See the [sizing and fixed-capacity assumptions](README.md).

## Physical cooler dimensions

| Rack | Material | Mass, t | Full flow depth, m | Physical clearance, mm | Plate thickness, mm |
|---|---|---:|---:|---:|---:|
| 1 | sic | 27.6132 | 3.2042 | 28.956 | 1.432 |
| 2 | aluminum | 1.9286 | 0.2009 | 14.865 | 0.989 |
| 3 | aluminum | 0.9353 | 0.1030 | 16.688 | 1.047 |
| 4 | aluminum | 0.8537 | 0.0860 | 19.996 | 1.379 |
| 5 | aluminum | 1.4888 | 0.2476 | 19.079 | 1.345 |

The first physical row has 6.903 t of SiC, 0.801 m axial depth
and 3004.0 m² wetted area. It starts at 300.031 K.
Its integrated absorbed heat is 4.6052 GJ; peak calculated h is 12.393 W/(m² K).
The diagnostic uses its actual channel gap, not the narrower equivalent
thermal gap attributed to all offset rows together. This is a row-average
temperature under a complete-stagnation equilibrium boundary, not a tip
hotspot, shock/reaction-rate or reusable-life validation.

## Convergence and replay

Final solver: `Optimization terminated successfully`; iterations: 1; new full cycles: 1; elapsed: 1.35 minutes.
This excludes the seed, measured derivative probes and bounded outer closure restoration.
Six earlier full-cycle search trials established the thermal response; their
runtime is recorded in `coarse_opt*.json`. They initialized this final search.
There were also the unshifted roundoff trial and three stale-derivative
trials, followed by five smaller derivative probes near the solution.
The final one-iteration exit is not a claim of one-cycle optimization from scratch.
Measured local derivatives guide SLSQP; objective and constraint values
are evaluated on actual full cycles. Local derivative accuracy limits any
optimality claim; this is a successful constrained search, not a global certificate.

Tighter replay: 95.9 s, payoff change +0.000379 days, first-row change +0.00001 K.
Selected receiver-fill residual: +0.000529 Pa.
Selected reserve mass residuals: [7.162524127579672e-05, 2.2009345659768087e-05, 1.233282300061589e-06] kg; energy +6.16793e-06 MJ.
Species conservation error 4.19e-13 kg; energy error 3.49e-10 MJ.
Both passes retain the original physical and periodic acceptance tests.
The numerical empty-liquid constraint correction is documented in the
[method](README.md); it uses an existing tolerance, not relaxed physics.

Compact exact inputs and results: [selected](selected.json), [tight replay](tight.json),
[solver exit](termination.json), [bounds](optimizer_policy.json), [local derivatives](response.json).
