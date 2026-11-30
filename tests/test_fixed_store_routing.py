from dataclasses import replace
import math
import numpy as np
import pytest
from investigations.fixed_stores.model import Channel,Water,simulate
from investigations.fixed_stores.routing import Routing,calculate,thermal_geometry


@pytest.fixture(scope='module')
def water():return Water(5e6)


def sample():
    area=math.pi*.5**2;depth=.2;pitch=.02;thickness=.001
    return dict(frontal_m2=area,row_count=4,rack_depth_m=depth,pitch_m=pitch,
        installed_rack_depth_m=.215,wetted_m2=2*area*depth/pitch,
        thickness_m=thickness,mass_kg=2700*area*depth*thickness/pitch)


def test_route_has_odd_two_face_paths_and_explicit_contained_volume(water):
    r=calculate(sample(),water)
    assert sum(r['circuits_per_row'])==r['circuit_count']
    assert sum(r['leg_count_histogram'].values())==r['circuit_count']
    assert all(int(n)%2==1 for n in r['leg_count_histogram'])
    assert r['max_path_m']<=r['assumptions']['desired_path_m']
    assert r['total_tube_length_m']==pytest.approx(r['active_tube_length_m']+r['return_length_m'])
    assert r['active_tube_length_m']==pytest.approx(r['axial_leg_m']*sum(int(n)*k for n,k in r['leg_count_histogram'].items()))
    assert r['external_pipe_and_manifold_m3']==pytest.approx(r['contained_liquid_m3']+(r['tube_metal_kg']+r['manifold_metal_kg'])/8000)
    assert r['installed_rack_and_service_depth_m']>sample()['rack_depth_m']
    assert r['circuit_endpoint_count']==2*r['circuit_count']


def test_short_rows_do_not_fit_old_large_tube_adjacent_plate_bend(water):
    with pytest.raises(ValueError,match='bend-radius'):
        calculate(sample(),water,replace(Routing(),outer_m=.01,wall_m=.0005))
    with pytest.raises(ValueError,match='stress'):
        calculate(sample(),water,replace(Routing(),wall_m=1e-6))


def test_counted_geometry_excludes_return_bends_from_thermal_contact(water):
    g=sample();r=calculate(g,water)
    c=replace(Channel(),outer_m=.002,wall_m=.0002)
    s=thermal_geometry(g,10.,c,water,r)
    assert s['contact_area_m2']==r['active_tube_length_m']*.002
    assert s['contact_area_m2']<r['total_tube_length_m']*.002
    assert s['coolant_kg']==pytest.approx(r['coolant_kg']+s['rad_liquid_kg'])
    for h in r['hydraulics']:
        assert h['total_screen_drop_Pa']==pytest.approx(sum(h[k] for k in ('channel_drop_Pa','grid_drop_Pa','trunk_drop_Pa','minor_drop_Pa')))
        assert h['pump_W']==pytest.approx(r['flow_kg_s']*h['total_screen_drop_Pa']/water.value('D',h['temperature_K'])/.7)


def test_routed_thermal_run_conserves_energy_and_carries_finite_inventory(water):
    g=sample();r=calculate(g,water);c=replace(Channel(),outer_m=.002,wall_m=.0002)
    shape=thermal_geometry(g,10.,c,water,r)
    args=dict(times=np.array([0.,20.,20.001,100.]),gas_W=np.array([1000.,1000.,0.,0.]),
        mass=g['mass_kg'],thickness=g['thickness_m'],area=g['wetted_m2'],initial_K=300.,
        rad_area=10.,water=water,channel=c,routed_geometry=shape,nodes=12,coast_start_s=25.)
    a=simulate(**args);b=simulate(**args,initial_state_MJ=a['final_state_MJ'])
    assert a['energy_residual_MJ']<1e-8 and b['energy_residual_MJ']<1e-8
    assert b['initial_state_MJ']==a['final_state_MJ']
    assert a['pump_MJ']>0 and a['solid_to_coolant_MJ']>0
    with pytest.raises(ValueError,match='disagree'):
        simulate(**{**args,'channel':replace(c,outer_m=.003)})


def test_curated_routed_cycles_close_energy_without_claiming_gas_payoff():
    import hashlib,json
    from pathlib import Path
    from investigations.fixed_stores.run import SOURCE
    r=json.loads(Path('investigations/fixed_stores/routed_results.json').read_text())
    assert r['operating_payoff_days'] is None and not r['physical_cycle_changed']
    assert r['max_refinement_peak_K']<.002 and r['max_refinement_final_K']<.005
    for c in r['cases'].values():
        from investigations.model_evidence.fixtures import verify_replacement
        verify_replacement(SOURCE,c['source_sha256'])
        assert c['phase_property_passed']
        assert c['total_stored_drift_MJ']==pytest.approx(1000*(c['gas_GJ']+c['pump_GJ']-c['radiation_GJ']),abs=1e-6)
        for row in c['rows']:
            assert row['geometry']['routing']['assumptions']['pressure_rating_Pa']>=row['accumulator']['max_pressure_Pa']
            assert row['geometry']['routing']['max_single_face_grid_frontal_fraction']<.03
    slow=r['cases']['n60_tight'];fast=r['cases']['speed1']
    assert fast['water_kg']>slow['water_kg'] and fast['total_added_dry_kg']>slow['total_added_dry_kg']
    assert all(a['final_solid_mean_K']>b['final_solid_mean_K'] for a,b in zip(slow['rows'],fast['rows']))
