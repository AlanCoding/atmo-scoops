# Design investigations

- [v2 paired release and retrieval](v2_reel_capture/README.md): late-return and distant-lasso orbital screens, pusher separation sensitivity, and the earlier 260 km /15-minute catch/load comparison. Current direction uses module exchange; a controlled service-to-service cycle remains unsolved.
- [Circular-station fishing](circular_fishing/README.md): direct launch, four collectors, 4:5 and 3:4 phase closure, L/D = 1, ideal capture payout and Kevlar mass. Consolidated narrative in the [v2 publication draft](../docs/publication/V2_TETHER_CONCEPTS.md).

- [v1.0.2 ammonia-fin calculation and validation](ammonia_fins/README.md): fresh-Jacobian constrained search, finite coast recovery, one shared radiator and discrete packing at the selected 9 m × 540 m dimensions. [Main design/publication document](../docs/V1_0_2.md).

- [Cycle performance](cycle_performance/README.md): measured RHS/Jacobian costs and an exact-trajectory reporting cleanup.

- [Persisted response Jacobians](jacobian_reuse/README.md): exact-point restart caching, matched constrained-search comparison, and the distinction from reusing derivatives after a design change.

- [Turbulent skin-friction comparison](turbulent_skin/RESULTS.md): 9 m Reynolds numbers, corrected constrained length search and a separate uncorrected stress diagnostic.

- [Wider 9 m length search](extended_length/RESULTS.md): constrained continuation to L/D 60 with bulk material limits; distinguishes density-matched skin drag from a finite length optimum.

- [First-bank thickness grading](row_thickness/README.md): serial-row heat capacity, fixed-pitch resistance, coast recovery and a conditional bulk-temperature-only constrained comparison.

- [9 m constrained length study](starship_length/README.md): length and total rack inventory varied with fixed stage allocation; independent first-row convection/inertia screen and full-cycle constraints.

- [Resized compressor cycle](compressor_map/RESIZED_CYCLE.md): a head/displacement proposal closes at 355.88 days with tighter replay; aggressive early-cutoff resizing fails receiver/feed constraints, not numerical integration.

- [Inlet angular momentum and attitude error](attitude_flux/README.md): exact capture conservation, saved-admission moment coefficient and corrective-torque scale; no assumed aerodynamic or controlled-flight stability.

- [Discrete packaging and deployment analysis](packaged_geometry/README.md): collision checks, mass/inertia and the rejected radial solar fan. New scene construction uses the [v1.0.3 Blender handoff](../docs/V1_0_3.md#blender-handoff).

- [Retained cooling options](cooling_options/README.md): current-cycle LN2 mass/energy accounting, stage-temperature matching, and separate PCM/once-through/v1.1 model boundaries.
- [Radial PCM accessibility](pcm_accessibility/README.md): conserved moving-front conduction, sensible and Stefan limits, finite pulse access and recovery; no new spacecraft payoff.

- [Flat-plate exterior shear and altitude scaling](flat_plate_skin/RESULTS.md): referenced optional model and compiler comparison. The [constrained cycle comparison](flat_plate_skin/OPTIMIZATION.md) retains fixed rack fractions and documents closure restoration and tighter replay.

- [Incremental total-rack-mass and receiver-pressure optimization](reduced_optimization/RESULTS.md): fixed stage allocation, constrained closure and independent replay gates.
- [Widened rack-mass and reserve bounds](reduced_optimization/WIDENED_BOUNDS.md): search boundaries, capture limits and numerical resolution checks with stage mass fractions held fixed.

- [Pressure continuation with grouped hardware and reserve/fill restoration](pressure_continuation/RESULTS.md): exploratory v1.0.2 study, not a replacement reference.

- [Reduced total-rack-mass coordinate: baseline replay and ±1% probes](reduced_coordinates/RESULTS.md). Conservative methodology experiment; published v1.0.1 remains unchanged.

- [Corrected staggered plates and explicit stage geometry](staggered_stage_a/README.md): constrained convergence, five-rack thermal/hydraulic review and numerical scale drawing.

- [Current staged refinement](staged_refinement/README.md): bypass-only optimization first; numerical gates before pressure losses, pitch and radius.

These documents record decision evidence separately from the single current
[design description](../docs/DESIGN.md). Each preserves numerical scope,
assumptions and reproduction inputs; a conclusion is not a chronological log.

- [Gaseous propellant feed](propellant_feed/PLAN.md): evidence, avoided-duty/storage screen, and closed-cycle implementation plan.
- [Rack pitch with pressure loss](rack_pitch/PLAN.md): stage-specific geometry and thermal/hydraulic optimization plan.
- [External skin friction](skin_friction/ANALYSIS.md): implemented impulse penalty and coupled payoff sensitivity.
- [Coupled-cycle reference and initial search](transient/README.md): complete gas, energy, thermal and propellant histories with periodic acceptance.
- [Mouth closure](mouth_closure/ANALYSIS.md): omit it. The freely sized cases gain
  no useful recovery benefit, so its mass worsens payoff. The conditional
  exception and limits remain documented with the complete frozen experiment.
- [Incremental nitrogen mixing](incremental_mixing/ANALYSIS.md): thermal and
  compressor trade, coolant restoration and conditional payoff comparison. Mixing
  remains supported pending improved compressor physics.

- [Rear storage depth](rear_storage_depth/INVESTIGATION.md): block power fractions,
  reduced storage pressure, vessel mass, coast work and conditional payoff;
  includes fixed-hull space reallocation and a 10:1 layout diagnostic.

General component calculations and annotated references live in
[modeling](../modeling/README.md).

- [Altitude and apogee](altitude_sensitivity/ANALYSIS.md): fixed-geometry sweep; [pressure, mass drivers and apogee sensitivity](altitude_sensitivity/MECHANISM.md).

- [Finite racks and constrained geometry](altitude_sensitivity/FINITE_RACK_LIMITS.md): actual convection, wire-thickness trade, folded packages, deployment time, L/D and pressure limits, and a 95 m rear-tank alternative.

- [Phase-change rack cores](pcm_racks/ANALYSIS.md): finite-rate shell/core model, radius/mass/suction sensitivity and matched latent-heat ablation.

- [Fixed-tube liquid cooling](liquid_cooling/ANALYSIS.md): coolant inventory, coast heat pump versus passive radiation, and cold-end temperature sensitivity at prescribed reference duties.

- [Integrated ammonia payoff](liquid_cooling/INTEGRATED.md): coupled inlet/compressor states, finite coolant inventories, regeneration and packing; fixed-orbit comparison with solid metal.

- [Reboost Isp and direct-solar arcs](reboost/README.md): atmospheric propellant, electrical mass, orbital restoration and processing duty trade.

- [Ammonia tube radius and pitch](liquid_cooling/TUBE_GEOMETRY.md): fixed-area geometry sweep, pressure-drop assumptions, wall-thickness control and boiling limits.

- [Transient gas volumes and wire racks](chamber_transient/README.md): independent chamber inventories, compressor connections, coast cooling and liquefaction feed withdrawal.

- [Transient allocation optimization](chamber_transient/OPTIMIZATION.md): atmospheric timing, independent rack/empty-depth search, explicit proxy mass and refined P/T histories.
- [Rack materials and allocation](chamber_transient/MATERIALS.md): FeCrAl/SiC fronts with aluminum downstream, finite heat transfer, volume and reset-time constraints.

- [Centered burn duration](reboost/BURN_DURATION.md): finite-arc impulse penalty versus thruster/bus power, energy and product mass; isolated screening optimum.

- [Gas reserve and rack-spacing integration](feed_pitch/RESULTS.md): separate gaseous propulsion reserve, finite booster/heat rejection and stage-specific hydraulic losses.

- [Rod radius/pitch constrained search](rack_radius/RESULTS.md): per-stage geometry, pressure loss, finite heat transfer and full-cycle constraints.

- [Parallel-plate coolers and constrained optimization](plates/README.md): replaces rod-bank resistance with channel wall friction in the power-only approximation; records the actual COBYLA termination and closure checks.

- [Plate thickness and clearance sensitivity](plate_scale/README.md): bounded constrained 2×/4× searches, independent replays, and the mass/space cost of recovering conductance.
- [Collector-only mass yield](collector_metrics/README.md): frozen-reference one-pass battery and solar-assisted subsystem metrics; not a new optimized spacecraft.

- [v1.0 mass allocation and stability calculation](v1_layout/README.md): CM arithmetic, placement sensitivity and a dawn–dusk sun-synchronous target.

- [First-rack leading-edge conduction screen](front_rack_tip/README.md): current geometry, local diffusion scales, and proposed temperature-score separation; no new flight-temperature prediction.

- [Pressure-coordinate semantics and bounded column inversion](pressure_coordinates/README.md): distinguishes a pressure acceptance target from hardware sizing; no new feasible-design claim.

- [One-pass design worksheet](design_worksheet/README.md): typed inputs, additive mass/volume accounting, scheduled cycle audit and conditional-perigee export.

- [First-rack edge versus bulk temperature](front_rack_tip/AXIAL_MODEL.md): conservative axial heat redistribution, boundary uncertainty and numerical verification.

- [Internally sized valve-only reserve](reserve_sizing/README.md): finite feed/refill sizing, physical rejection of a smaller trial and a fully closed tighter replay.

- [Pressure-sized hardware and closed constrained continuation](coupled_sizing/RESULTS.md): prescribed pressure, batch-derived perigee, fixed rack fractions, structural occupancy and a tighter replay.

- [Length continuation and derived reserve partition](length_sizing/RESULTS.md): fixed diameter/pressure, actual packing, side shear and tighter replay; no finite-length optimum established.

- [Apogee and scheduled coast equipment](apogee_sizing/RESULTS.md): converged bounded search, signed closure bands, independent replay, production per pass and per day.

- [Orbit, rotation and seasonal illumination audit](orbit_audit/README.md): independent changing-mass trajectory checks; separates sun-synchronous assumptions from the existing forcing.
- [Finite-mother tether orbit families](tether_orbits/README.md): 3:2–10:9 release/capture roots, recoil, reaction torque and off-nominal misses; no free momentum reservoir.

- [Component response maps and matched searches](map_validation/README.md): fresh derivatives succeed; reused derivatives exhaust a bounded search; all forward cycles complete.

- [Plate-channel pressure and heat-transfer benchmarks](channel_hydraulics/README.md): positive suction/flow intersection and an independent Graetz comparison; current thermal-spacing credit remains unvalidated.
- [Propulsion capability and chemical-energy audit](propulsion_calibration/README.md): measured gas-specific boundaries, efficiency sensitivity and tail footprint.
- [Coast thermal recovery and warm-fluid phase audit](thermal_recovery/README.md): independent cooling integral, environmental limits and the ammonia critical-temperature mismatch.

- [Reacting-inlet equilibrium and mixing bounds](reacting_inlet/README.md): element/enthalpy conservation, chemical-energy allocation and limits of upstream-quench claims.

- [Historical model evidence](model_evidence/README.md): immutable source/artifact archives, isolated replay and separate live-equation gates.

- [Expanded searches with the conditional edge guard](front_rack_tip/EXPANDED_SEARCH.md): constrained thermal preference, physical payoff kept separate, tighter cycle replay and spatial refinement; no reusable-flight qualification.

- [Cryogenic circuit and process boundaries](cryogenic_process/README.md): real neon states, finite recuperation, pressure losses, laboratory comparison and product enthalpy/exergy; not an integrated replacement plant.

- [Exterior shear and heating scenarios](aerothermal_envelope/README.md): integrated transition comparisons, separate wall heat and reboost demands, roughness/accommodation diagnostics, and why the turbulent extrapolation is not an improvement credit.

- [Compressor blade-count correction](compressor_calibration/README.md): full row material and rotor inertia, explicit startup timing, and a restored 364.97-day cycle with finer replay; historical publication equations remain archived.

- [Compressor module scale and low-Re losses](compressor_map/README.md): corrected mass versus blade-chord Reynolds number, saved stage inlet states, and a conditional attached-blade dissipation screen; no invented surge/efficiency map.

- [Fixed-hardware robustness](robustness/README.md): ten conserved atmosphere, sunlight, composition, radiative, numerical and held-out-design tests; physical drift separated from solver failure and nominal closure, with explicit recovery-policy calculations.

- [Five-pass actual-state propagation and fixed-hardware controls](multi_pass/README.md): conserved handoff, density-driven burn commands and sunlight recovery without inventory resets.

- [Fixed downstream solid stores and coast coolant channels](fixed_stores/README.md): spatial conduction, finite water inventories, radiator and hydraulic burdens; a component milestone for v1.1, not a coupled payoff claim.
- [Counted coolant routes through the short sheet rows](fixed_stores/ROUTING.md): serpentine tubes, manifolds, containment and their effect on repeated thermal recovery.
- [First coupled fixed-store cycle](fixed_stores/COUPLED.md): live gas/valve response, paid pumps, package debits and conserved extra thermal states; the first pass is not yet periodic.
- [Carried fixed-store passes](fixed_stores/CARRIED.md): exact thermal/reserve handoff exposes the second-pass recovery and receiver-target mismatch without a numerical failure.
- [Fixed-store cycle closure](fixed_stores/CLOSURE.md): faster circulation and one external reserve-state correction give a refined conditional 358.26-day result at unchanged orbit and capture requirement.
- [Fixed-cooler manifold resistance and routing](fixed_stores/MANIFOLD_GAS.md): counted gas obstruction, paid 1×/3× cycle comparisons, and a two-track perimeter-ring clearance screen with unresolved package interfaces.

- [First-return clearance after apogee product pickup](apogee_departure/README.md): finite-thrust departure and power-specific-mass acceleration limits; no instantaneous circularization or delivered-payoff credit.
- [Protected carrier over multiple returns](apogee_departure/PROTECTED.md): finite fuel, corotating-atmosphere drag and stow timing allow a different first-clearance path; protection and the full delivery/return mission remain unsized.

- [Compressor angular momentum](attitude_flux/ROTORS.md): motor reaction, counter-rotating module pairs and gyroscopic attitude requirements.
- [Package-derived structural screen](structural_screen/README.md): explicit ideal shell, inertially relieved axial load and flexible-body timescale; no extrapolated buckling qualification.
- [Finite-rate neutral-air quench](reacting_inlet/KINETICS.md): reaction heat, density-dependent recombination and reheating without a continuing sink; isolated from inlet/capture predictions.
- [Finite cryogenic product train](cryogenic_process/PRODUCT_TRAIN.md): sensible/latent temperature levels, freezing margins, saved-coast load reconstruction and recuperator conductance/work trade.
- [Physical recuperator cores](cryogenic_process/RECUPERATOR.md): straight-fin geometry, finite transverse/axial conduction, real-Neon momentum and energy, core mass and pressure loss; higher effectiveness carries an explicit metal cost.
- [Finite multi-pass liquid storage](cryogenic_process/STORAGE.md): tank/ullage volume, vapor displacement, boiloff, refrigeration and phase-inventory restoration through export, driven by five saved production cycles.
- [Two-sided tether support and actuator work](tether_hardware/README.md): self-mass, finite counterweight and the distinction between mechanical and orbital work; no closed v2.0 sortie yet.
- [Coupled propulsion efficiency sensitivity](propulsion_calibration/COUPLED.md): explicit power/thermal resizing and reserve/perigee correction, with a 460.73-day 40% case; no measured air-thruster map claimed.

- [Finite water thermal inventory](thermal_recovery/WATER_STORE.md): real expansion/pressure, charged containment and coupled cycle sensitivity.

- [Ionization, Isp and retained propulsion heat](propulsion_calibration/ION_BUDGET.md): energy-consistent molecular/atomic capability comparisons and a separately labeled analytic Isp worksheet.

- [Transient warm radiator and expansion inventory](thermal_recovery/TRANSIENT_RADIATOR.md): finite water/fin temperatures, paid pumping, stronger pressure hardware and five explicit carried component cycles.
- [Warm-loop coupling to the primary cycle](thermal_recovery/WARM_COUPLED.md): finite water and radiator-metal states, live heat-sink temperature, paid pumping and folded-volume replacement.
- [Rack expansion, support compliance and accumulated heating](rack_supports/README.md): real row dimensions, bounded material properties, plate buckling and the distinction between thermal recurrence and mechanical lifetime.
- [Finite-rate LN₂ mixing](reacting_inlet/MIXING_KINETICS.md): energy-consistent molecular versus dissociated preparations, recombination reheating, volume and recycled-inventory accounting.

- [Finite-thrust circularization and return attempt](apogee_departure/TRANSFER.md): repeatable outbound integration, exhausted return fuel and a retained bounded failure; no delivered payoff.

- [Capacity-scaled length and equipment headroom](length_survey/README.md): existing physical architecture, variable length and matched perigee, complete-cycle validation before payoff reporting.

- [High-pressure product/propellant storage and compressor sizing](storage_v1_0_3/README.md): five-pass product/shared storage studies plus a coupled, constrained comparison of compact high-pressure and valve-only reserves, with matched compressor sizing and independent cycle/packing checks.
