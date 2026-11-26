# Heat-store recovery also requires compliant supports

The finite thermal calculation does not establish that a rack can be rigidly
attached to a colder frame. On the [coupled warm-loop development history](../thermal_recovery/WARM_COUPLED.md),
the front SiC sheet grows **2.29 mm per metre**, and the hottest aluminum sheet
**5.01 mm per metre**. A full-bore sheet would grow approximately **69 and
150 mm**, respectively. Segmented sheets and mounts that accommodate that motion
are a physical design requirement, not a heat-capacity correction.

This offline calculation keeps all saved gas/cooling states and spacecraft
hardware unchanged. It adds no mass credit, no new payoff and no fabricated
fatigue lifetime. The source is the 349.481-day conditional development case;
the published v1.0.1 is unchanged.

![Thermal growth and elastic support demand](supports.png)

## What the mechanical screen means

For an axially restrained elastic sheet with section area `A`, loaded length
`a`, modulus `E` and effective end-spring stiffness `K`, compatibility gives

```text
chi = K / (K + E A/a)
sigma = -chi E (epsilon_thermal - epsilon_frame)
```

Negative stress denotes compression. `K=0` gives stress-free expansion;
`K→infinity` gives the cold-frame elastic demand. A frame expanding with the
sheet removes this uniform mismatch. These are limiting cases, not predictions
of the actual rack stress after buckling, plasticity or slip.

For a deliberately favorable construction, both axial edges of every interrupted
row support the sheet continuously. Compression runs across the bore. The
transverse supported width `b` is therefore the **actual row flow depth**, not
the inter-sheet gap, the complete chamber length or an invented one-metre panel.
The loaded length is the full-bore chord. The simply supported elastic plate has

```text
sigma_cr = k pi² E / [12(1-nu²)] (thickness/b)²
k = min over positive integer m of (m b/a + a/(m b))²
```

The aspect ratios here give `k` close to four. Real continuous edge supports
would need mass and fluid/deployment clearance. Absent those supports, these
values are not available. Biaxial restraint, local heating, imperfections,
attachment stress and post-buckling contact between plates are not resolved.
The fourth row has thickness/width ≈0.057, near the thin-plate approximation's
useful boundary; its very high elastic buckling estimate is not a strength claim.

| Rack | Peak, K | Thickness, mm | Supported row width, m | Free growth, mm/m | Cold-frame elastic demand, MPa | Ideal buckling scale, MPa |
|---|---:|---:|---:|---:|---:|---:|
| 1, SiC | 866.11 | 1.432 | 0.895 | 2.294 | 921.7 | 3.47 |
| 2, Al | 499.14 | 0.989 | 0.0561 | 5.013 | 286.5 | 65.61 |
| 3, Al | 449.98 | 1.047 | 0.0287 | 3.709 | 226.6 | 299.42 |
| 4, Al | 406.31 | 1.379 | 0.0240 | 2.584 | 165.3 | 779.19 |
| 5, Al | 346.70 | 1.345 | 0.0545 | 1.049 | 70.3 | 150.87 |

Under this construction, keeping below the ideal buckling screen requires
`chi < 0.00377` at the front and `<0.229` at rack 2. That is a demand for
**nearly free front-sheet expansion**, not evidence that the SiC reaches its
tensile strength: uniform restraint during heating produces compression.
The NIST tensile data must not be applied to this compression as a fracture
criterion. Cooling gradients can produce tensile regions, but need a spatial
stress solution and flaw statistics.

## Temperature returns; temper does not automatically return

The model's name `aluminum` specifies thermal properties, not a purchased alloy
or a guaranteed T6 temper. The 6061-T6 comparison here demonstrates why that
distinction matters. Over the **4,746.4** cycles corresponding to the saved
conditional payoff, the integrated exposure is:

| Aluminum rack | Hours above 160 °C | Hours above 200 °C |
|---|---:|---:|
| 2 | 988.25 | 874.96 |
| 3 | 858.66 | 0 |
| 4 | 0 | 0 |
| 5 | 0 | 0 |

These are exposure integrals through the full hot/coast profile, not peak
temperature multiplied by orbit duration. They are not a damage law or an
equivalent isothermal aging treatment. They do establish that treating every
orbit as fresh room-temperature T6 material is unjustified. Heat storage can
remain useful after softening; supports must use the appropriate aged material
state. This does not by itself require discarding aluminum or increasing its
thermal inventory.

## Sources and applicability

- [NIST SRD30 Z00501, sintered alpha-SiC](https://srdata.nist.gov/CeramicDataPortal/Scd/Z00501):
  temperature-dependent modulus and crystal-axis dimensions. The calculation
  takes isotropic polycrystal expansion from `(a²c)^(1/3)` at 20, 500 and
  1,000 °C, with bounded interpolation. It does not integrate the separate
  cumulative-expansion table as if it were instantaneous alpha. The tabulated
  250 MPa tensile comparator is not a compressive or cyclic allowable, and the
  source cautions that environment and exposure affect strength.
- [MIT/NASA contract NAS8-24365, report 74-12, table 1, printed p. 14](https://ntrs.nasa.gov/api/citations/19760006409/downloads/19760006409.pdf#page=19):
  6061-T6 modulus, expansion and short-duration yield comparison. **The table's
  parenthesized SI expansion conversion is wrong.** For example, 12.19
  microstrain/°F converts to 21.942 microstrain/K, not its printed 6.772.
  The code retains the original imperial entries and explicitly converts them.
  It does not use that report's heat-capacity or conductivity columns, nor treat
  its yield values as aged-material allowables. Aluminum Poisson ratio 0.33 is
  an explicit elastic screening assumption.
- [NACA TN 3781, elastic plate buckling](https://ntrs.nasa.gov/api/citations/19930084505/downloads/19930084505.pdf):
  the coefficient depends on boundary conditions, aspect ratio and load type.
  This supplies the simply supported comparison, not a qualification of rack
  supports or ceramic sheet fabrication.
- [NACA TM 1419, pp. 2–3](https://ntrs.nasa.gov/api/citations/20040035594/downloads/20040035594.pdf#page=3):
  20-hour interrupted exposures at 300/400 °F, totaling 100/200 hours, gave
  comparable tensile-property changes to continuous heating. At 400 °F the
  tested 6061-T6 lost roughly 20–25% of its room-temperature tensile/yield
  strength. Those experiments support cumulative exposure accounting; they
  do not measure our minute-scale cycles, sheet geometry or oxygen environment.
- [ORNL/TM-99-208, §§4.1–4.2](https://info.ornl.gov/sites/publications/Files/Pub57003.pdf#page=20):
  explains precipitation overaging, time-dependent softening and why cooling
  does not restore the original temper. It is a material-selection bound,
  not an orbital-rack fatigue curve or permission to impose a universal 160 °C
  temperature cutoff.

## Design disposition and reproducibility

Keep thermal capacity, support strength and deployment mechanics separate.
A practical candidate needs sliding/flexural clips or segmented strips,
temperature-compatible frames, adequate gas gaps after deflection, and a
defined aged alloy/coating state. Segmentation reduces each required joint
travel but adds attachments; a rigid seam merely transfers the same problem.
The existing mechanism allowance has not been validated or resized by this
screen. Fixed coolant channels also need compliant joints and cannot silently
clamp the metal they cool.

This narrows the remaining work in thermal issue #14 and provides explicit
loads/movements for packaging #12 and structure #13. It does not establish
thermal-shock, oxygen-corrosion or repeated-life qualification for issue #9.
The finite thermal recovery result remains conditional on those requirements.

```sh
.venv/bin/python -m investigations.rack_supports.run
MPLCONFIGDIR=/tmp/atmo-mpl .venv/bin/python -m investigations.rack_supports.report
.venv/bin/python -m pytest -q tests/test_rack_supports.py
```

`input.json` and `input.npz` preserve the actual thermal history and geometry,
with its source hash. `results.json` records all equations' inputs, elastic
comparators, mode coefficients, required motion and exposure integrals. Tests
cover temperature-unit conversion, support compatibility, exact plate modes,
thickness/span scaling and threshold crossings at event boundaries.
