# Discrete packages, extraction corridors and a rejected deployment topology

This is an offline milestone for [#12](https://github.com/AlanCoding/atmo-scoops/issues/12),
using the corrected 17,983.7-tonne development hardware. It does not change the
published v1.0.1 drawing, primary volume budget or payoff. **The charged envelopes
fit a concrete annular arrangement, but direct radial solar deployment fails
the illumination requirement.** Full deployment/support/lifetime acceptance
therefore remains open.

![Stowed package geometry and rejected solar fan](packaging.png)

## Constructed geometry and what it proves

The 317 m hull has a 15 m internal radius. The main receiver occupies
x=48.111–210.370 m with a 13.013 m barrel radius; the valve-connected propulsion
reserve continues to x=317 m. All **19,673.57 m³** of charged aft equipment is
assigned to **1,469 separate rectangular envelopes**, using 1,516 of 1,550 cell
positions around the main receiver. A cell is at most 4.95 m axially by
1.65 m radially by 1.65 m tangentially, with 5 m axial pitch and 50 angular
positions. The cells lie between the actual tank and bore cylinders, and avoid
the rounded heads. These dimensions define a reproducible packing construction;
they are not manufacturer module dimensions.

The **47 coast compressor modules retain their calculated 7.27–8.51 m lengths**
and occupy two axial positions each. Their transverse envelope follows charged
mass/250 kg m⁻³ and exceeds their rotor diameter. They are not chopped into
short cells just because their volume can be divided. Other bulk packages remain
subdividable equipment assumptions; a future selected refrigerator, manifold or
power converter must supply its actual indivisible dimensions.

The receiver rack occupies x=49.611–49.844 m. Package storage starts at 50.044 m,
leaving a complete axial extraction slice and 0.2 m additional separation.
The rack therefore need not move through solar or machinery storage. This is
a geometric route, not a qualified pressure hatch, frame or extraction mechanism.
The front SiC rack exits through the mouth. Interstage racks need side openings
in their own axial regions, with the compressors and pressure boundaries fixed.

The test checks **35,789 potentially overlapping box pairs** using an exact
separating-axis test, rather than bounding-box overlap alone. Every envelope is
outside the receiver and inside the bore. Sum of package volume equals the
source allowance; material/gas/rack volumes are not double-counted. The larger
28,105.10 m³ installed annular allowance still contains its existing packing
clearance. Clear space is not silently reassigned to gas storage.

For radial extraction, each package remains inside its initial angular sector
as it moves outward. The sectors are disjoint, proving that these ideal
translations cannot intersect even if different packages move at different
times. This proof requires openings at the relevant hull patches and excludes
unmodeled hinges, hoses, booms and deflection. It does not prove later unfolding
or reorientation is collision-free.

## Why a simple radial solar fan is rejected

Take each solar package's full allocated active area and unfurl a sheet radially,
keeping its original approximately 5 m axial width. A full cell gives a sheet
about 436 m long. The sheets can avoid each other mechanically, but they form a
dense set of radial spokes. Most sheets sit behind others as seen from the Sun.

For each sun direction perpendicular to the hull axis, the code projects every
sheet onto the plane normal to sunlight and computes the **union** of projected
rectangles. This counts intercepted light once. Even optimistically allowing
either face to collect, the 72 tested directions yield only **4.18–4.27%** of
the 1,964,927 m² physical solar area as unobstructed projected area. Inclining
the Sun toward the hull axis cannot improve this particular x/radial-sheet
topology. Hull and support shadows would further reduce it.

This rejects the straight radial fan, **not solar power or annular stowage**.
The panels must redistribute into a much larger, substantially sun-facing plane
or another arrangement with demonstrated projection and clearance. That needs
additional motion and supports beyond the simple radial extraction. Area-equivalent
square wings in the publication remain illustrative; their shape does not itself
specify how densely stowed modules reach those positions.

The same concern applies to warm radiators: exposed material area is not
automatically area with a useful view to cold space. No radiation-view benefit
is credited to this fan geometry. Rack panels likewise need an explicit deployed
arrangement, especially brittle SiC segments that cannot be treated as a rollable
metal blanket.

## Mass distribution, movements and operating dependencies

The [register](REGISTER.md) lists every equipment family, volume, mass and axial
range. `layout.json` includes all package centers, dimensions, angles, masses,
dependency connections and the complete dry mass allocation. Machinery and
batteries precede most solar storage. The illustrative dry CM is **107.255 m**
from the mouth (33.8% of hull length); transverse offsets are 0.015/0.054 m.
The inertia tensor includes package dimensions and parallel-axis terms.

Pressure-vessel mass allocation is approximate, and tail heads remain an
unqualified external proxy. Proportional contingency follows all components;
it is not a separate volume. The literal X3 face-area comparison requires a tail
footprint larger than the hull, as already identified in the
[propulsion study](../propulsion_calibration/README.md). These placements do not
establish stability, support strength or an air-compatible thruster layout.

| Step | Required physical condition | Spatial connection |
|---|---|---|
| Hot pass | All external systems stowed; compressor flow and reserve feed operating | Axial rack/bank path; batteries/bus connected to front banks; reserve valve to receiver |
| Upstream rack release | Pumps stopped, gas recovered, adjacent volumes isolated, residual pressure relieved | Mouth exit for rack 1; independent side hatch for each later front rack |
| Solar/radiator extraction | Atmospheric clearance, hull openings and routed harness/fluid lines | Annular package sectors; subsequent sun-facing redistribution still required |
| Cryogenic coast processing | Receiver flow, plant power, heat rejection, liquid storage | Forward annular coast plant feeds nearby liquid tanks; no extra reserve compressor |
| Receiver-rack release | Processing/purge completed and reserve isolated | Dedicated full-width slice at x=49.611–49.844 m |
| Retraction | Sufficient thermal recovery; mechanism captured and latched before entry | Reverse each verified path, with cable/fluid/pressure interlocks |

The source releases front racks at +720 s and the receiver rack at +4,320 s.
Those are cycle controls, not evidence that mechanisms can meet the complete
sequence. The solar area rule gives 140.18 s at the assumed 10 m/s deployment
speed. Translating the entire 3,274.9-tonne solar inventory at 10 m/s would store
163.7 MJ of kinetic energy; at 1 m/s² it would exert 3.275 MN. This is an
illustrative whole-inventory translation, **not** a lower bound or the mechanics
of a roll-out array. Actual moving mass, acceleration, braking, tension, reaction
torque and reuse cycles need the chosen mechanism.

The [ROSA flight experiment](https://ntrs.nasa.gov/api/citations/20205003936/downloads/Chamberlain_IAC2019_IAC19C341x49723_ActaRevised.docx.pdf)
used a 5.40 × 1.67 m article, with a deployment lasting 201 seconds and unsuccessful
final retraction/latching. Its average extension speed is about 0.027 m/s, not a
10 m/s demonstrated capability. This does not impose a universal speed limit;
it identifies the scale and repeatability extrapolation. The
[Redwire flysheet](https://rdw.com/wp-content/uploads/2023/06/redwire-roll-out-solar-array-flysheet.pdf)
reports approximate 40 kW/m³ stowage and optional retractable wings, but does not
qualify this geometry or approximately 5,000 deployment cycles over the current
development payoff interval. The primary model's speed remains a development
assumption, not newly validated by this package construction.

## Blender handoff and reproduction

- [layout.json](layout.json): metres, right-handed coordinates, x from mouth to
  tail; boxes include rotation about x, exact mass and charged volume. Tank/stage
  bounds, mass placements, inertia, dependency map and rejected projection tests
  are included. It identifies the source file by SHA-256.
- [annular_packages.obj](annular_packages.obj): closed, outward-wound package
  envelope meshes, one named object per package. Import as metres into Blender
  or another mesh tool. It contains equipment only; gas regions and hull are
  given in JSON, not overlapping opaque meshes. Import itself has not been
  exercised because Blender is not installed in this environment.
- [packaging.svg](packaging.svg): vector figure, with the rejection explicitly
  labeled. Neither it nor the mesh is a publication replacement.

```
.venv/bin/python -m investigations.packaged_geometry.build
.venv/bin/python -m investigations.packaged_geometry.report
.venv/bin/python -m pytest -q tests/test_packaged_geometry.py
```

Tests include overlapping/nonoverlapping rotated boxes, long indivisible modules,
conserved mass/volume, an exact one-sheet projection and overlapping shadows,
positive inertia, and outward mesh orientation through signed enclosed volume.
Issue #12 remains open for actual module designs, pressure hatches, sun-facing
deployment, view factors, structural drives/cables and demonstrated cycle life.
