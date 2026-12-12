"""v1.0.3 five-day shared-storage sizing; no flight-cycle re-optimization.

Uses the saved coupled candidate's batch inventories, not its liquid-product
payoff. HEOS molecular N2/O2/Ar sets density and pressure. Geometric decisions
and temperature bounds below are explicit illustration/design inputs.
"""
import json
import math
import hashlib
from pathlib import Path

from .storage import Air

HERE = Path(__file__).resolve().parent


def capsule_volume(diameter, overall_length):
    """Cylinder with hemispherical ends; overall length includes both ends."""
    if overall_length < diameter or diameter <= 0:
        raise ValueError('Invalid capsule')
    return math.pi * diameter**2 / 4 * (overall_length - diameter / 3)


def calculate():
    source = json.loads((HERE / 'coupled_comparison.json').read_text())
    ref = source['candidate']
    d = source['candidate_request']['inputs']['design']
    # Same saved orbit; the period is recorded by the earlier budget calculation.
    period = json.loads((HERE / 'reduced_payoff.json').read_text())['period_days'] * 86400
    passes = math.ceil(5 * 86400 / period)
    air = Air()
    volume = 15 * capsule_volume(.6, 95.)
    low_T, nominal_T, high_T = 300., 340., 360.
    # An operating heel, not product. Protect one full burn at handoff, even
    # though collection/refill during some of that burn may improve this later.
    heel = volume * air.state(2e5, low_T)['rho_kg_m3']
    burn = ref['propellant_kg']
    batch = ref['product_kg']
    inventory = heel + burn
    ledger = []
    for k in range(passes):
        inventory -= burn
        minimum = inventory
        inventory += burn + batch
        ledger.append(dict(pass_number=k+1, after_burn_kg=minimum, after_fill_kg=inventory))
    exported = passes * batch
    peak = air.density_state(inventory/volume, high_T)[0]
    rating = math.ceil(1.1 * peak / 1e6) * 1e6
    # Thick-cylinder Lamé hoop-stress screen, hemispheres conservatively use
    # the same gauge. 150 MPa is an assumed allowable, NOT fatigue qualification.
    ri = .3
    proof_pressure, allowable = 1.5 * rating, 150e6
    ro = ri * math.sqrt((allowable + proof_pressure)/(allowable - proof_pressure))
    cylinder_length = 95. - .6
    shell = 15 * (math.pi*(ro**2-ri**2)*cylinder_length +
                  4*math.pi/3*(ro**3-ri**3)) * 2700
    # Constant-radius central receiver, two 1.5-m-deep ellipsoidal heads.
    core = math.pi * 3.4**2 * (480. - 2*1.5/3)
    flanks = 12 * capsule_volume(.65, 115.)
    # Saved receiver solid/pipe displacement, derived from the same hardware.
    # Do not count the porous rack's whole envelope as solid displacement.
    displaced = 1.0689004754063856 + .3858960723990427
    receiver = core + flanks - displaced
    receiver_pressure = air.density_state(ref['receiver_mass_at_peak_kg']/receiver,
                                          ref['receiver_temperature_at_peak_K'])[0]
    # Finite annular box slots, not just free annulus volume. The HP tank zone
    # is excluded completely; the aft flank zone leaves three sectors free.
    cell_volume = 4.9*.65*1.35
    slots = 52*15 + 23*3  # x=160..420 all sectors; 420..535 three sectors
    packages = dict(solar=1806.5257072416373, battery=209.62205358085976,
                    electrical_bus=418.7054739773634, thermal_buffer=184.58682373342015,
                    shared_radiator=123.06709503768, coolant_service=22.73523984997,
                    auxiliary=20., added_compression_and_plumbing_allowance=100.)
    # Rate is an interval-average sizing screen, NOT a peak-flow certificate.
    coast_seconds = d['plant_stop_s']-d['plant_start_s']
    flow = (burn+batch)/coast_seconds
    stages = math.ceil(math.log(rating/1e5)/math.log(3))
    train = air.train(1e5, nominal_T, rating, stages, nominal_T, .75)
    work = sum(z['shaft_J_kg'] for z in train)
    return dict(scope='Inventory/EOS and static layout screen; not a new integrated optimum',
        source='coupled_comparison.json:candidate',
        source_sha256=hashlib.sha256((HERE/'coupled_comparison.json').read_bytes()).hexdigest(),
        period_s=period,
        requested_delivery_days=5., delivery_passes=passes, actual_delivery_days=passes*period/86400,
        product_per_pass_kg=batch, propellant_per_pass_kg=burn,
        product_export_kg=exported, gross_processed_per_pass_kg=burn+batch,
        temperature_band_K=[low_T,high_T], nominal_temperature_K=nominal_T,
        shared_bank=dict(count=15, inner_diameter_m=.6, axial_range_m=[65.,160.],
            internal_m3=volume, heel_kg=heel, handoff_remaining_kg=heel+burn,
            maximum_inventory_kg=inventory, minimum_pressure_bar=2.,
            post_handoff_nominal_bar=air.density_state((heel+burn)/volume,nominal_T)[0]/1e5,
            final_nominal_bar=air.density_state(inventory/volume,nominal_T)[0]/1e5,
            maximum_warm_bar=peak/1e5, rated_bar=rating/1e5,
            outer_diameter_m=2*ro, wall_m=ro-ri, shell_only_kg=shell,
            shell_plus_50pct_support_kg=1.5*shell, assumed_allowable_MPa=150., proof_factor=1.5,
            mass_balance_error_kg=inventory-exported-(heel+burn)),
        receiver=dict(core_inner_diameter_m=6.8,core_axial_range_m=[55.,535.],
            head_depth_m=1.5,core_internal_m3=core,flank_count=12,flank_inner_diameter_m=.65,
            flank_axial_range_m=[420.,535.],flank_internal_m3=flanks,
            solid_displacement_m3=displaced,net_gas_m3=receiver,
            inventory_screen_pressure_kPa=receiver_pressure/1000,
            reference_inventory_kg=ref['receiver_mass_at_peak_kg'],
            reference_temperature_K=ref['receiver_temperature_at_peak_K'],
            inherited_rating_kPa=d['rated_pressure_Pa'][-1]/1000),
        stage_reference_peak_kPa=[p/1000 for p in ref['stage_peak_Pa'][:4]],
        packing=dict(cell_m=[4.9,.65,1.35],slots=slots,cell_capacity_m3=slots*cell_volume,
            packages_m3=packages,utilization=sum(packages.values())/(slots*cell_volume),
            main_shell_envelope_radius_m=3.42,bore_radius_m=d['bore_m']/2,
            hp_radial_envelope_m=2*ro+.10,
            box_outer_radius_m=math.hypot(3.42+.04+.65,1.35/2),
            qualification='Envelope/volume screen; not a resolved service/deployment layout'),
        coast_booster=dict(inlet_bar=1.,outlet_rating_bar=rating/1e5,intercool_K=nominal_T,
            stages=stages,mean_active_flow_kg_s=flow,active_seconds=coast_seconds,
            shaft_kJ_kg=work/1000,mean_electric_MW=flow*work/.95/1e6,
            note='Only 1 bar to storage; receiver-to-1-bar work remains additional'),
        ledger=ledger)


if __name__ == '__main__':
    result = calculate()
    (HERE/'shared_layout.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='ledger'},indent=2))
