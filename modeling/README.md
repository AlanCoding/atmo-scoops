# Modeling and analysis

Research dossiers develop evidence-backed replacement models before code updates. The [design](../docs/DESIGN.md) gives the brief physical architecture; [investigations](../investigations/README.md) holds comparative decision evidence; [modeling/primary](primary/MODEL.md) describes the currently implemented numerical package. These are distinct roles.

## Numerical model and studies

- [Turbulent exterior shear](aerodynamics/TURBULENT_SHEAR.md): Reynolds numbers, reference-enthalpy comparison, local-to-mean integration and limits of a length optimum.
- [External flat-plate shear](aerodynamics/FLAT_PLATE_SHEAR.md): finite-length boundary-layer derivation, reference enthalpy, applicability checks and an optional impulse model.

- [implemented staged worksheet](../investigations/design_worksheet/README.md): worksheet accounting, derived altitude and configuration export; linked investigations cover implemented subsystem sizing and correction maps.

- [Staged refinement and release gates](../investigations/staged_refinement/README.md): active gas bypass at fixed geometry, followed by separately validated pressure, pitch and radius stages.

- [Accepted valve-only reserve](propellant_feed/VALVE_RESERVE.md). The [boosted-reserve dossier](propellant_feed/GAS_RESERVE.md) describes a rejected historical architecture.
- Experimental [low-Re inline rack bank](metal_coolers/LOW_RE_BANK.md): paired array resistance/heat transfer, per-stage radius and common pitch, and constrained search.
- [Parallel-plate cooler model](metal_coolers/PLATES.md): explicit clear gap, plate thickness, Poiseuille friction, finite thermal inventory and nonlinear constrained optimization.
- [Power-only rack-loss model](metal_coolers/POWER_ONLY.md): explicit electrical/thermal surcharge, conservative finite-motor derating, and separate pitch/radius experiments without hydraulic pressure feedback.
- [Transverse rack planes](metal_coolers/TRANSVERSE_PLANES.md): drawable geometry, independent spacing, hydraulic coupling and validity limits.


- [Mass allowance boundaries](primary/MASS_ALLOWANCES.md) and [GitHub issue queue](https://github.com/AlanCoding/atmo-scoops/issues).

- [Coupled forward-cycle implementation](primary/TRANSIENT_IMPLEMENTATION.md): installed hardware, state-resolved compression/cooling, finite power and plant, closure checks; [initial results](../investigations/transient/RESULTS.md).

- [Scalar coupled-search scope](primary/SCALAR_SEARCH_SCOPE.md): fixed diameter/L/D, recommended temporary locks, and individual optimizer inputs with reference seeds.

- [Primary model](primary/MODEL.md) and [input parameters](primary/PARAMETERS.md).
- [Periodic optimization specification](primary/TRANSIENT_OPTIMIZATION_SPEC.md): independent design/control/initial-state coordinates, net-liquid payoff, closure equations and path constraints.
- [Altitude sensitivity](../investigations/altitude_sensitivity/ANALYSIS.md): 50–150 km before finite racks and packaging constraints.
- [Optimization](optimization/RESULTS.md).
- [Detailed fluid studies](fluid/README.md), outside the optimizer.
- [Flight stability study](stability/FLIGHT_STUDY.md) and [stability research](stability/README.md).

## Finite racks and close-pass packing

The [thickness-grading calculation](../investigations/row_thickness/README.md)
separates the uniform-first-row assumption from total-bank thermal capacity.
It conserves material and surface area while checking local temperature,
channel loss and coast recovery; graded rows remain outside the primary solver.

The [independent first-row diagnostic](metal_coolers/FIRST_ROW.md) integrates
the physical front SiC row's finite heat capacity and convective heat transfer.
It replaces the prescribed-deposition thermal screen for the
[9 m constrained length study](../investigations/starship_length/README.md),
without changing the blended primary-cycle energy ledger.

The primary model now implements [finite rack heat transfer](metal_coolers/FINITE_RACK_MODEL.md)
with [optional PCM cores](metal_coolers/PCM_MODEL.md),
and [volume/deployment accounting](deployment/IMPLEMENTED_VOLUME.md). The
[updated constrained cases](../investigations/altitude_sensitivity/FINITE_RACK_LIMITS.md)
replace the old fixed-bay interpretation.

Research background: the [allocation specification](deployment/CLOSE_PASS_VOLUME.md) and
[reference-based packing screen](deployment/PACKING_SCREEN.md). Solar, radiator,
battery and compressor dossiers now separate material volume, package envelope
and installed clearance. The earlier fixed-length limit case is not a packed
vehicle reference.

## Subsystem research

**Priority:** compressor hardware mass and real-gas isentropic efficiency, then finite gas-to-metal heat transfer and their coupled chamber schedules. No new model coefficients or payoff claims are approved merely by filing a reference.

| Subsystem | Research entry point | Status |
|---|---|---|
| Compressor train | [Dossier](compressor/README.md), [requirements](compressor/RESEARCH_REQUIREMENTS.md), [hardware evidence](compressor/COMPARABLE_SYSTEMS.md) | Real-fluid state solution and conditional geometry mass implemented; low-Re maps unvalidated |
| Metal coolers | [Heat-transfer dossier](metal_coolers/README.md) | Finite convection/capacity and geometric volume implemented; correlation validation pending |
| Gas composition and real-fluid properties | [Dossier](gas_properties/README.md) | Research stub |
| Inlet, shock, diffuser and leakage | [Dossier](inlet/README.md) | Research stub |
| Pressure chambers, hull and stability structure | [Dossier](structure/README.md) | Research stub |
| Rack deployment, hatches and mechanisms | [Dossier](deployment/README.md) | Package-volume and motion-time screen implemented; installed-layout/lifetime validation pending |
| Coast refrigeration and liquefaction | [Dossier](liquefaction/README.md) | Research stub |
| Separation, cleanup and product accounting | [Dossier](separation/README.md) | Research stub |
| Cryogenic product storage and transfer | [Dossier](liquid_storage/README.md) | Research stub |
| Warm heat exchangers, fluid loops and radiators | [Dossier](warm_loop/README.md) | Package-volume and motion-time screen implemented; installed-layout/lifetime validation pending |
| Solar generation and repeatable deployment | [Dossier](solar/README.md) | Package-volume and motion-time screen implemented; installed-layout/lifetime validation pending |
| Batteries, motors and power distribution | [Dossier](electrical/README.md) | Package-volume and motion-time screen implemented; installed-layout/lifetime validation pending |
| Oxygen propulsion and orbital restoration | [Dossier](propulsion/README.md) | Research stub |
| Leading edge, hull heating and reusable materials | [Dossier](aerothermal/README.md) | Research stub |
| Nitrogen mixing and film cooling | [Dossier](mixing/README.md) | Research stub |
| Stability, attitude and flexible-body dynamics | [Dossier](stability/README.md) | Research stub |
| Orbit, atmosphere, export and lifetime | [Dossier](mission/README.md) | Research stub |

Each dossier follows the [review workflow](WORKFLOW.md): source evidence → state/geometry model → validation and uncertainty → explicit numerical handoff. Stubs are real files so every subsystem has a research home. The compressor dossier now includes the first implemented replacement and paired cycle results; other dossiers retain their stated research status.

- [Once-through liquid cooling](liquid_cooling/README.md): standalone sizing plus the [integrated ammonia option](liquid_cooling/INTEGRATED_MODEL.md) and its gas/compressor/regeneration coupling.

- [Transient chamber laboratory](chambers/README.md): separate mass/energy states, independently allocated rack and empty volumes, and coast withdrawal; outside the primary optimizer.
- [Per-rack material properties](chambers/MATERIALS.md): sourced caloric data, surface assumptions and thermal-reset screening in the isolated transient model.

- [v1.0 independent variables, fixed choices and constraints](optimization/V1_VARIABLES.md): exact scope of the 33-coordinate plate search, including receiver-state dependence and closure tolerances.

- [Longer staggered plate cooler plan](metal_coolers/STAGGERED_PLATES_PLAN.md): wider pitch, serial offset rows, offline pressure/heat-transfer maps and staged integration.
