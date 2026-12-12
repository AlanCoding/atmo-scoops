# Model scope and evidence limits

The accepted [v1.0.3 architecture](V1_0_3.md) adds five-day shared compressed-gas
storage and a constant-radius receiver with aft side tanks. Its inventory and
static packing calculations do not establish a new integrated payoff. The
[v1.0.2 numerical reference](V1_0_2.md) retains its budgets and validation.
Deployable front SiC, fixed ammonia fins and one shared radiator continue.
The limitations below remain engineering qualifications, not capabilities
implied by convergence.

## Historical development comparisons

The frozen [v1.0.1 reference](publication/V1_0_1.md) is a repeat-cycle numerical
study with a 306.4-day operating-orbit payoff. Its limitations are part of that
result, not extra capabilities credited to the design.

The [resized compressor candidate](../investigations/compressor_map/RESIZED_CYCLE.md)
has a conditional 355.8784-day operating-orbit payoff after full-cycle inventory
restoration and tighter replay. This is a subsystem-generated feasible candidate,
not a global optimum or a calibrated low-Re machine. The more aggressive trial
remains rejected for physical receiver/feed constraints.

The [discrete package register](../investigations/packaged_geometry/README.md)
provides collision-tested stowed envelopes, an intact coast-module layout and
mass/inertia for the corrected development craft. A radial solar fan has only
about 4.2% unobstructed projected area, so it is rejected; support, sun-facing
deployment, hatch engineering and cycle life remain open in #12.

The [cooling-options comparison](../investigations/cooling_options/README.md)
retains mixing, PCM and once-through liquid alternatives with explicit model
boundaries. Same-hardware LN2 injection conserves mass/energy but fails collection
and periodicity; the [radial PCM study](../investigations/pcm_accessibility/README.md)
shows partial melting missed by the legacy lumped core. Neither is a new accepted
payoff or a universal rejection of the alternative.

Development tasks are tracked in the [GitHub issue queue](https://github.com/AlanCoding/atmo-scoops/issues).
The [bounded adaptive-Jacobian investigation](../investigations/slit_tail/README.md)
separates an inactive-column overflow from the pressure-coupled rack's physical
capture deficit. The nominal pressure run now completes, but its tighter replay
initially exceeded the resource cap. The [HEOS-table replay](../investigations/slit_tail/TABLE_REPLAY.md)
now completes the tighter integration with sampled property-error checks. It
retains the physical capture deficit; a 30% larger first bank still does not
close. A repeatable numerical trajectory is not an accepted spacecraft.
The [slip/passages comparison](../investigations/slit_tail/SLIP.md) finds only a
small first-order slip correction during the main late-pass deficit. Paid
physical passage enlargement is a stronger lever, but developing-flow loss,
offset thermal equivalence and the rarefied tail still need a common model.
The optional [finite side-wall comparison](../investigations/aerothermal_envelope/WALL_CYCLE.md)
now carries wall heat storage, external radiation and realized shear explicitly.
Its restored isolated-wall case passes tighter replay at 365.025 days on the
corrected hardware. It does not qualify the reacting exterior or replace the
published design.
The working-optimizer acceptance (#1) and bounded initialization/search/replay workflow (#21) are complete. [Pressure-sizing integration](../investigations/coupled_sizing/RESULTS.md) now has a constrained full-cycle checkpoint (#22); the [coordinate investigation](../investigations/pressure_coordinates/README.md) distinguishes a pressure acceptance target from actual hardware sizing. An optional [flat-plate shear screen](../modeling/aerodynamics/FLAT_PLATE_SHEAR.md) now provides a physical alternative to the constant coefficient, with explicit applicability limits; it does not replace the published result.
The former improvement register is preserved there as supporting context; some
of its statements predate the implemented coupled model.

The [capacity-scaled length investigation](../investigations/length_survey/README.md)
adds an optional installed equipment allowance. Small package changes consume
explicit annular headroom instead of automatically narrowing the receiver.
Perigee is rematched to the full incident batch for each outer length case;
complete-collection and cycle-closure checks remain unchanged. This methodology
work retains the existing diameter and deployable coolers, ahead of the physical
v1.0.2 changes.

The [9 m constrained length study](../investigations/starship_length/README.md)
adds an independent convective first-row SiC temperature screen. It uses the
actual physical row's thermal inertia and admitted stagnation enthalpy, with no
prescribed deposition fraction. The earlier length survey passed the primary
cycle checks only; its representative 317 m case reaches about 2094 K under
this additional screen and fails the provisional 1000 K limit. Neither that
survey nor the new development study replaces the frozen publication reference.

The [row-thickness comparison](../investigations/row_thickness/RESULTS.md)
separates that uniform-row screen from a component design choice. Serial finite-
convection calculations redistribute SiC thickness at fixed total mass, pitch
and wetted area, accounting for channel narrowing and cooldown. A conditional
bulk-temperature-only constrained search passes tighter replay at 734.969 days
for the 9 m × 135 m craft. The 1000 K bulk SiC limit remains; complete collection
limits rack reduction before that bulk temperature does. Thickness grading is
an offline component check, not yet an integrated primary geometry. The local
row screen is not a reacting leading-edge or axial-tip qualification, and the
absolute hot-channel pressure loss still needs a coupled pressure-flow treatment.

The [wider 9 m length search](../investigations/extended_length/RESULTS.md)
retains those bulk material limits and reaches the new L/D 60 boundary at
approximately 445.48 operating-orbit days, with perigee near 82.98 km. The
implemented laminar skin law does not produce an interior optimum in this
range: raising density with usable length reduces the skin impulse per kilogram
toward a nearly constant value. This is a conditional model finding, not an
unlimited-length or exterior-flow qualification. Separate per-bank temperature
constraints preserve the existing limits while avoiding the derivative switch
in a minimum over dissimilar materials; an inward 0.1 K numerical buffer keeps
the final refinement clear of material-cap roundoff. The first aluminum bank
is the active thermal limit. Stage mass proportions and grouped capacity rules
remain fixed; this is not a new published design or a fully free subsystem search.

## What is implemented

The current reference integrates five gas/rack inventories, four dive compressors,
receiver-dependent coast processing, gaseous propulsion feed through a valve-only
reserve, and electrical and thermal recovery. It uses SiC followed by aluminum
fins with finite radial conduction and ammonia recovery, physical packing and
deployment time. Only the front SiC bank deploys. The shared radiator retains
thermally isolated plant and fin zones, with one physical field and schedule.
Real-species compressor work, rotor energy and installed capacities participate in
the budget. Optional mixing remains supported; zero injection is a reference
choice, not a finding that mixing can never help.

## Limits of the numerical inference

| Area | What the result does and does not establish |
|---|---|
| Inlet and chemistry | Reduced admission/leakage and pressure support; no resolved shock position, reacting inlet, catalytic heat flux or reusable leading-edge qualification. |
| Racks | Finite sensible heat storage and a provisional effective-spacing heat-transfer model. Friction is charged as compressor electricity; a pressure-loss diagnostic does not prove achievable flow. |
| Compressors | Real-property work and conditional geometry/mass estimates; no qualified low-pressure off-design maps, surge/stall envelope or manufactured bank. |
| Propulsion | Finite-burn penalty with capability assumptions; efficiency, Isp, mass, plume clearance and low-pressure gas feed are not a tested integrated thruster. |
| Structure and packaging | Gas displacement and installed/folded envelopes are counted. Buckling, attachments, collision-free deployment and stability are not established by a mass/volume tally. |
| Power and thermal recovery | Scheduled solar/battery/radiator/buffer accounting closes within tolerances. Full hardware qualification, shading and illumination/attitude fidelity are not implied. |
| Cryogenics | Finite processing throughput and power produce receiver drawdown and liquid inventory. A fully engineered separation/recuperation train is not represented. |
| Atmosphere and orbit | Deterministic forcing and impulse accounting support a conditional reference, not robust flight guidance across density variability. Current exterior shear uses the compressible flat-plate comparison; transition, roughness and reacting-flow corrections remain uncertain. |
| Payoff | Net useful liquid is counted in the operating orbit. Export, circular-apogee delivery and return are unimplemented. |
| Optimization | A scoped local constrained solution with tighter replay; no global-optimality claim. Closure is necessary but not physical validation. |

Completed comparisons and their applicable model versions are indexed in
[investigations](../investigations/README.md). Component equations and annotated
references belong in the [modeling library](../modeling/README.md). The
[version comparison](VERSION_ROADMAP.md) distinguishes the accepted craft from
v1.1 and v2.0 concepts without assigning them numerical benefits.

The [one-pass design worksheet](../investigations/design_worksheet/README.md) now exposes scalar roles, additive hardware budgets, conditional perigee and saved-cycle scheduled accounting (#2 complete). The [publication provenance guard](../investigations/publication_v1_0_1/PROVENANCE.md) protects the frozen v1.0.1 assets independently of new numerical development (#28 complete).

The [first-rack axial conduction investigation](../investigations/front_rack_tip/AXIAL_MODEL.md) supplies conservative heat-localization sensitivities (#25). It does not identify the reacting-inlet heat flux or qualify reusable edge life.

The [thermal score interface](../investigations/front_rack_tip/THERMAL_POLICY.md) separates synthetic preference days from physical payoff and supplies a hard edge-temperature gate (#26). Its material cap is provisional; it is not a reusable-flight qualification.

The [pressure/throughput duty screen](../investigations/pressure_coordinates/DUTY_SIZING.md) separates installed suction, head and motor requirements and exposes inward wall displacement. The [full-cycle integration](../investigations/coupled_sizing/RESULTS.md) now supplies prescribed-pressure continuation, installed capacities, structural occupancy and a constrained tighter replay (#22).

The [valve-only reserve sizing calculation](../investigations/reserve_sizing/README.md) derives a 106.38 m exploratory partition and verifies a full cycle with tighter replay (#4). Its remaining 2.18% feed margin is conditional, not an atmosphere/engineering robustness qualification.

The [length continuation](../investigations/length_sizing/RESULTS.md) releases exploratory L/D while deriving the reserve and charging structure, shear and packing (#23). It supplies a 10–10.4 sensitivity, not a qualified length optimum.

The [scheduled apogee study](../investigations/apogee_sizing/RESULTS.md) couples orbit period to coast ratings and finite deployment (#24). Its local 1,900 km checkpoint passes the tighter replay; no global apogee optimum or circular delivery is claimed.

The [component-map comparison](../investigations/map_validation/README.md) supplies explicit subsystem boundaries, held-out errors and matched constrained searches (#3). Fresh local sensitivities converge and replay; transporting the old matrix hits its budget. Maps propose candidates and never certify closure.

The [channel benchmarks](../investigations/channel_hydraulics/README.md) expose a front-bank suction-capacity penalty and show that restarting four smooth laminar rows does not establish the current thermal-equivalent-gap credit. The [propulsion audit](../investigations/propulsion_calibration/README.md) separates measured air-thruster performance from the 60% development assumption. The [thermal recovery audit](../investigations/thermal_recovery/README.md) identifies the warm-buffer/ammonia phase mismatch while checking the available rack cooldown time. These findings are component research, not replacement closed-cycle results.

The [expanded thermal-guard search](../investigations/front_rack_tip/EXPANDED_SEARCH.md)
now couples the edge policy to the grouped constrained optimizer (#27). Its
278.86-day physical result passes independent cycle and spatial replays under a
declared imposed-flux scenario. The reacting boundary and reusable material
limit remain unqualified; no v1.0.2 release is implied.

The [blade-count audit and correction](../investigations/compressor_calibration/README.md)
found that the older compressor mass expression omitted the computed number of
blades. Corrected row/disk/inertia accounting and explicit earlier startup produce
a separately archived **364.97-day** restored operating-orbit point, with tighter
replay. This material correction is not folded invisibly into the frozen 306.4-day
publication or the earlier 278.56-day exploratory result. Low-Re maps and detailed
blade structure remain capability questions rather than established hardware.

The [row-contour screen](../investigations/compressor_map/CONTOUR.md) retains the
whole pass's flow envelope while allowing hub radius to grow within each bank.
It identifies 1,177 t of conditional compressor mass reduction with original
accessories and motors retained. The new contours have not yet been replayed
with changed rotor inertia/storage geometry, and do not qualify low-Re maps.

The [fixed-hardware environmental study](../investigations/robustness/README.md)
separates design sizing from one-cycle disturbances (#19). All ten trials finish
and conserve; a +2% density change already exceeds the reference's missed-capture
target with unchanged commands. Reserve species and battery drift require an
explicit carried-state feedback policy, tracked in #31, rather than enforcing
one identical endpoint on every weather realization.

The [five-pass carried-state study](../investigations/multi_pass/README.md)
implements actual physical handoff and fixed-hardware burn commands (#31).
Adjusted burns restore the reduced impulse balance under ±2% density, but do not
recover complete collection. Two successive low-sunlight passes settle to a
shifted battery handoff state and recover when nominal sunlight returns; the
first deficit must not be extrapolated as indefinite energy loss.

The [v1.1 fixed-store calculation](../investigations/fixed_stores/README.md)
resolves the distinction between millisecond sheet-thickness diffusion and
thousand-second lateral conduction to coolant channels. It charges pipes, finite
water, headers, pumping, radiators and an expansion-vessel lower bound. Coupled
gas/valve response, actual packaging and physical control still gate #15.
Eight externally propagated prescribed-load cycles now carry every solid cell
and both coolant inventories; they approach recurrence without thermal resets.
The final 8.6140 GJ gas load plus 0.23168 GJ pump work matches 8.84568 GJ
radiation, with 80 J net stored-energy drift. A doubled spatial grid and tighter
tolerance change peak solid temperature by 0.0148 K. This resolves component
thermal recurrence, not coupled gas response or a v1.1 spacecraft payoff.

The [counted coolant-route comparison](../investigations/fixed_stores/ROUTING.md)
corrects the earlier homogenized plumbing: actual sheet rows are only 24–56 mm
deep, so 2 m paths require explicit serpentine connections. Two-millimetre tubes
and their manifolds add about 67 t dry hardware plus 5 t water in the slow-flow
case. Eight carried component cycles recover to about 306/294/294/293 K;
faster flow improves this at higher hardware and inventory mass. No gas-response
or extraction-hardware saving is inferred from this component milestone.

The [coupled fixed-store experiment](../investigations/fixed_stores/COUPLED.md)
now replaces prescribed gas heat with the live five-volume cycle. Both tested
solid grids and a tighter integration finish within existing runtime limits.
Capture remains about 99.9806%; all thermal energy ports balance. The first pass
adds 94 t after inventory, margin and vessel changes, but leaves coolant and
reserve states unclosed. Its 358.79-day one-pass diagnostic is not a periodic
payoff or a v1.1 release. The [carried-state test](../investigations/fixed_stores/CARRIED.md)
rejects the slow loop's second pass at 501.3 K, while faster paid circulation
recovers thermally over five passes. A [two-coordinate external reserve
correction](../investigations/fixed_stores/CLOSURE.md) then closes the faster
cycle at a resolution-checked conditional 358.26 days. The receiver matching
target is re-based to the colder achieved pressure at the same orbit and capture
requirement. Gas-side manifold loss and mechanical qualification remain open.
The published reference is unchanged.

The [fixed-cooler manifold study](../investigations/fixed_stores/MANIFOLD_GAS.md)
now charges a geometry-counted gas-drag power surcharge. Its 1×/3× cases remain
closed at about 358.26 days; the additional 0.23–0.69 MJ/orbit is negligible
beside 8,171 MJ of compression. This does not validate the rarefied low-Re tail
or the full hydraulic operating point. Perimeter trunks also require separate
radial tracks: a local ring-clearance screen fits, but pressure penetrations,
axial-end conflicts and other equipment collisions remain unresolved.

The [structural screen](../investigations/structural_screen/README.md) converts
the hull allowance into an explicit uncut-shell comparison: radius/thickness
10,699 lies outside NASA's empirical buckling-knockdown data range. Its ideal
first bending period is 7.28 s; no real hatch/frame stiffness is established.
[Rotor angular momentum](../investigations/attitude_flux/ROTORS.md) adds a concrete
opposite-handed module pairing/control requirement. These #13 calculations
constrain the next mechanical design without granting structural or stability
credit to the primary payoff.

The [finite-rate quench study](../investigations/reacting_inlet/KINETICS.md)
adds a chemical-energy boundary to #9: its neutral dissociated parcel removes
4.364 MJ/kg in an ideal instantaneous 1,000 K quench, then requires another
23.323 MJ/kg of reaction-heat removal over 600 s. Without continued cooling it
reheats to 5,401 K. At fixed mass/volume/temperature, recombination also reduces
pressure through particle count. Holding 413.455 Pa instead allows contraction:
the 1,000 K oxygen half-time falls from 10.2 s to 0.139 s. Neither imposed bath
is a solved inlet history; the molecular reduced model needs a reviewed chemistry closure
before taking any heat-storage or capture credit from them.

The [apogee pickup/departure screen](../investigations/apogee_departure/README.md)
exposes a separate delivery constraint (#11): current power-specific masses
limit how quickly a matched carrier can raise its perigee before the next pass.
More installed power does not remove a mass-proportional acceleration ceiling.
High-thrust departure, mechanical exchange or repeated atmospheric capability
must be accounted for before claiming a circular-delivery payoff.

The [finite cryogenic product-train reconstruction](../investigations/cryogenic_process/PRODUCT_TRAIN.md)
separates condensation, warmer precooling and refrigerant recuperation (#7).
Its five-level example requires 57.19 GJ refrigeration versus 33.11 GJ in the
saved approximation, with 27.84 MW peak versus 15.64 MW installed. Increasing
recuperator effectiveness can lower that work substantially, but increases
required conductance. No imposed-history result is a new closed-cycle payoff;
separator performance, exchanger geometry and cold inventory still need closure.

The [two-sided tether calculation](../investigations/tether_hardware/README.md)
adds bare-cable self-mass and a real upper counterweight to #18. A 5:4 circular
capture example needs 20,906 tonnes of support with equal 347 km spans; longer
upper spans trade end ballast for more cable. Its separate actuator ledger
distinguishes mechanical work from orbital energy/angular-momentum transfer.
These static/point-payload calculations are not a combined dynamic sortie,
and their masses cannot be added to the earlier recoil solution without re-solving it.

The [coupled propulsion capability sensitivity](../investigations/propulsion_calibration/COUPLED.md)
resizes power/thermal equipment for 40% rather than 60% assumed total efficiency.
Explicit reserve/perigee correction gives a tolerance-feasible **460.73-day**
case, versus **355.88 days**, with tighter replay and 99.98% capture. This closes
a numerical sensitivity under the current approximations; #10's matched
air-thruster efficiency, lifetime and plume-safe hardware remain unvalidated.

The [pressure-coupled plate trial](../investigations/slit_cycle/README.md) now
supports an implicit suction/flow/head/motor intersection. The unchanged
power-only checkpoint reproduces; nominal/tighter table-backed pressure replays
now complete and identify a physical 89.8% capture deficit on that hardware.
[Property evaluation improvements](../investigations/property_spline/README.md)
reduce numerical overhead while preserving HEOS; spatial heat transfer and
low-inventory integration still gate #5.

The [capacity-limited cryogenic cycle](../investigations/cryogenic_process/DRAWDOWN.md)
uses the finite plant work to solve receiver drawdown with unchanged hardware.
It distinguishes atmospheric admission, liquid recovery and final venting:
1/5-bar examples leave 25.17/2.96 kg unprocessed, although periodic checks pass.
Cold-box mass, packaging, separation and storage remain separate qualification
gates; no replacement optimized payoff is claimed.

The [cryogenic pressure trade](../investigations/cryogenic_process/PROCESS_PRESSURE.md)
compares identical final liquid states, charging product compression, subcooling
and finite exchangers. Higher condensation pressure helps the example but still
exceeds installed refrigeration power on the saved coast. Pure-product
separation, cold-box hardware and multi-pass storage remain open in #7;
the capacity-limited drawdown comparison above is now implemented.

The [finite recuperator cores](../investigations/cryogenic_process/RECUPERATOR.md)
now charge passage geometry, metal and circulating inventory against finite
effectiveness. The 400 K, 1 kg/s air screen needs 90.0 t core metal at 5 bar/98%,
or 355.5 t at 99.5%. This is not a replacement whole-plant mass: product
exchangers, machinery, containment, dense-Neon transport and coast off-design
qualification remain separate.

The [five-cycle product-storage balance](../investigations/cryogenic_process/STORAGE.md)
requires 23.52 m³ versus the retained 20.35 m³ for its specified heel/ullage
policy. It includes displaced-vapor condensation and restores both phases
after export. Cold holding power is already present in the primary model;
this finite calculation must replace, rather than duplicate, that allowance.
Tank/transfer hardware and coupling to retained-product trajectory mass are
not established by the equilibrium inventory calculation.

The [one-through thermal-wave screen](../investigations/thermal_wave/README.md)
separates gas enthalpy transport from local SiC heat storage. It finds a large
front/bulk temperature separation under that flow hypothesis, but the hot
entrance lies outside the qualified transport regime. It therefore identifies
a spatial mixing/heat-placement requirement for #5/#9, rather than establishing
a reusable perigee limit or changing the published payoff.

The [finite water thermal store](../investigations/thermal_recovery/WATER_STORE.md)
replaces the generic warm inventory optionally with HEOS water/nitrogen states,
a rigid-volume expansion solve, pressure-shell/support mass and real module
packages (#14). Two capacities replay feasibly at **352.927 / 350.699 days**
versus the 355.878-day source, including tighter checks and retained failed
closure evidence. Radiator gradients, pumping/heat-exchanger hardware and
cyclic diaphragm/material qualification remain separate open requirements.

The [finite radiator transport screen](../investigations/thermal_recovery/RADIATOR.md)
now resolves water-film/bond resistance, transverse fin temperature, axial
coolant cooling and pipe/header pumping. Its reference rejects 68.95 MW rather
than the isothermal-area estimate of 99.03 MW; 0.228 MW pumping is secondary.
Matching that peak requires 49.4% more physical area. Explicit panel/fluid masses
fit some former allowance choices, but deployment and a carried-energy loop
replay remain necessary before using this as a new cycle or payoff result.

The [ionization-consistent propulsion worksheet](../investigations/propulsion_calibration/ION_BUDGET.md)
links Isp to chemical/kinetic exhaust energy and retained heat before sizing the
power system. It distinguishes fixed-orbit coupled capability comparisons from
a separate analytic Isp optimum; neither is a measured air-thruster map. The
existing scalar interface and published reference remain unchanged.

The [transient warm-loop component](../investigations/thermal_recovery/TRANSIENT_RADIATOR.md)
now solves finite-volume water mass, real-fluid energy, nitrogen expansion and
spatial radiator temperatures. Five carried prescribed-load passes approach a
repeatable state; the 3 MPa case fails the head-inclusive pressure screen while
3.5 MPa hardware passes. The subsequent
[coupled warm-loop experiment](../investigations/thermal_recovery/WARM_COUPLED.md)
now includes pump electricity, evolving heat-sink temperature, all carried
thermal states, radiator mass and receiver-volume displacement. Its externally
restored development case satisfies the current cycle constraints at a
conditional **349.481-day** diagnostic. This is compared with the separate
350.699-day water-store case, not with the published reference. Pump/support
capabilities, distributed heat pickup and repeated-life hardware remain
unqualified; failed bounded numerical attempts are retained with the result.

The [rack-support calculation](../investigations/rack_supports/README.md) now
quantifies thermal movement and ideal elastic mounting limits. It finds 69 mm
front-sheet and 150 mm hottest-aluminum-sheet full-bore expansion, and roughly
988/859 hours above 160 °C for the two hottest Al racks over the conditional
payoff. Cooling back to the initial temperature does not restore alloy temper.
Compliant/segmented attachments, aged-material strength and local thermal-shock
stress remain requirements for #12–14; no unsupported lifetime or support-mass
credit is applied.

The [finite-rate mixing comparison](../investigations/reacting_inlet/MIXING_KINETICS.md)
shows that a low initial mixed temperature can coexist with retained atomic
oxygen and subsequent reheating. Ideal upstream molecular preparation and
post-dissociation injection have different transient chemistry at equal
enthalpy. Injector mixing/evaporation, actual residence and gas–surface reactions
remain unresolved; no new capture, lifetime or payoff credit is applied.

The [turbulent exterior comparison](../investigations/turbulent_skin/RESULTS.md)
now reports perigee Re_L from 0.151 to 3.497 million for the 9 m length family.
An optional reference-enthalpy turbulent/local-laminar envelope increases
540 m skin impulse from 7.83% to 8.45% of incident-air impulse. Its constrained
search still reaches L/D 60, at approximately 448.47 days operating-orbit payoff.
A separate uncorrected turbulent propellant-budget diagnostic turns upward
but is not a feasible optimized design. Transition, reacting transport,
axisymmetric boundary-layer growth and exterior wall heating remain unqualified;
the agreement of two compressibility transforms is not flight validation.

The [cycle-performance audit](../investigations/cycle_performance/README.md)
removes report-only work from solver RHS calls and hoists the constant vacuum
reference state. A paired forward replay improves from 87.14 to 79.25 seconds
with identical accepted histories, closure/margins/audits and payoff. Numerical
Jacobian construction remains the largest measured improvement opportunity;
no tolerance change or derivative-model rewrite is included.

The [9 m package continuation](../investigations/packing_9m/README.md) separates
intact coast-compressor modules into a length-charged forward bay and fits the
remaining packages in discrete annular cells. It checks a solar/radiator endpoint
layout and charges the radiator's folded transfer distance before exposure.
Manufactured bulk packages, carrier kinematics, support/drive mass, full rack
layout and plume clearance remain unqualified. Its constrained result still uses
deployable coolers and does not finalize v1.0.2.

The [fin recovery investigation](../investigations/fin_recovery/README.md) solves
both straight and radial aluminum conduction with finite tube-root and fluid-film
resistances. Circular fins have a root bottleneck absent from a straight-strip
estimate. The optional [integrated ammonia-fin component](../modeling/metal_coolers/AMMONIA_FINS.md)
now adds radial solid states, real liquid properties, continuous protective
circulation, finite radiator exposure, pressure compensation and coolant/metal
recurrence gates. Its [coupled investigation](../investigations/ammonia_fins/README.md)
separates downstream mass allocation from front SiC, and radiator area from
metal inventory. Gas-side stagger equivalence, bonded-joint performance,
compensator/line/radiator capabilities and repeated-life hardware remain
engineering assumptions; integration is not component qualification.

The [v1.0.2 main document](V1_0_2.md) now owns the 9 m × 540 m numerical
reference, budgets, three-area layout and publication assets. A single
[ammonia-fin evidence page](../investigations/ammonia_fins/README.md) consolidates
thermal integration, shared-radiator replay and wider-search diagnosis. Fresh
finite-difference Jacobians and immutable line-search derivatives replace the
older stale/secant matrix for the release search; exact convergence and replay
status live with that calculation. Physical gates are retained.

The shared assembly partitions plant and fin-recovery zones without mixing all
fluid temperatures. The fin branches use explicit ammonia; the plant branch
remains aggregate. No area or inventory is counted twice. Thermal coupling,
qualified routing/supports and lifetime remain further engineering work.

The [persisted response-matrix comparison](../investigations/jacobian_reuse/README.md)
adds opt-in exact-point Jacobian reuse to the constrained release search.
A matched compact restart takes 274.64 rather than 508.13 seconds, with eight
rather than sixteen new integrations and an identical converged endpoint;
independent tighter replay passes. Retaining the complete existing evaluation
cache takes only 17.84 seconds, so the matrix benefit applies when probe records
are unavailable. Nearby-point transport and selective reuse after model changes
remain unvalidated under [#41](https://github.com/AlanCoding/atmo-scoops/issues/41).

The [v1.0.3 storage and compressor investigation](../investigations/storage_v1_0_3/README.md)
adds a fully coupled high-pressure reserve option with a finite real-gas state,
coast refill, paid spherical vessel and recovered main-receiver volume. Matched
constrained searches resize the valve and boosted-reserve designs using the same
compressor equations and discrete row/module branch. Generic compressor-sizing
savings must be distinguished from savings caused by storage conversion. A
terminal-inventory correction prevents initial reserve depletion from counting
as new product. Independent tighter cycle and physical packing checks accompany
the compact results. Product-only and shared gas storage retain their earlier
conditional scope; this work does not freeze a new v1.0.3 release.

The matched local endpoints give 381.04 / 381.50 days (valve / high-pressure
reserve) after tighter replay. The admission gate passes in both, but it is not
a total-retention gate: admission is 99.9793% / 99.9706%, while retention after
later leakage and venting is 99.9547% / 99.8601%. Both quantities are now reported,
and all losses reduce the product yield in the payoff denominator. A stricter retained-
mass requirement would be a different constraint from the current admission
requirement. Independent stage restaging, shorter hulls and denser collection
passes remain outside this fixed-mission local comparison.
