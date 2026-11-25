import numpy as np
import pytest
from dataclasses import replace
from investigations.fixed_stores.model import Channel,Water,geometry,pipe,simulate

@pytest.fixture(scope='module')
def water():return Water(5e6)

def test_coolant_geometry_counts_fluid_and_tube_displacement(water):
    c=Channel();g=geometry(100,.001,100,10,c,water)
    assert g['tube_gas_displacement_m3']>g['pipe_liquid_kg']/water.value('D',290)
    assert g['coolant_kg']==pytest.approx(g['pipe_liquid_kg']+g['rad_liquid_kg']+g['header_liquid_kg'])
    a=geometry(100,.001,100,10,replace(c,pitch_m=1),water)
    assert a['pipe_length_m']==g['pipe_length_m']/2
    with pytest.raises(ValueError):geometry(100,.001,100,10,replace(c,wall_m=1e-5),water)

def test_pipe_small_re_recovers_poiseuille():
    x=pipe(.001,1000,.001,.6,4200,.01,1)
    assert x['Re']<2300 and x['Nu']==3.66
    assert x['drop']==pytest.approx(32*.001*x['u']/.01**2)

def test_no_heat_at_control_floor_is_stationary(water):
    r=simulate(np.array([0.,60.]),np.zeros(2),mass=100,thickness=.001,area=20,
        initial_K=290,rad_area=10,nodes=8,coast_start_s=10,water=water)
    assert r['energy_residual_MJ']<1e-8
    # The pump is an explicit heat source even with no external gas heating.
    assert r['pump_MJ']>0 and r['gas_heat_MJ']==0
    assert r['radiated_MJ']>=0 and r['property_domain_passed']

def test_spatial_heat_balance_and_grid_refinement(water):
    args=dict(times=np.array([0.,20.,20.0001,90.]),gas_W=np.array([1000.,1000.,0.,0.]),
        mass=100,thickness=.001,area=20,initial_K=300,rad_area=10,coast_start_s=25,water=water)
    a=simulate(**args,nodes=12);b=simulate(**args,nodes=24)
    assert a['energy_residual_MJ']<1e-7 and b['energy_residual_MJ']<1e-7
    assert abs(a['final_solid_mean_K']-b['final_solid_mean_K'])<.05
    assert b['final_solid_max_K']>b['final_solid_min_K']
    assert b['boiling_margin_K']>0 and b['freezing_margin_K']>0

def test_analytical_slab_conduction_limits():
    from investigations.fixed_stores.model import ideal_isothermal_channel_limit as slab
    a=slab(490,290,1.,4500,5.6e-5);b=slab(490,290,.5,4500,5.6e-5)
    assert a['center_K']>310 and b['center_K']<290.1
    assert 290<a['mean_K']<a['center_K']<490
    assert slab(490,290,1.,0,5.6e-5)['center_K']==490

def test_accumulator_contains_expansion_with_declared_pressure_band(water):
    from dataclasses import asdict
    from investigations.fixed_stores.accumulator import screen
    c=Channel();g=geometry(100,.001,100,10,c,water)
    row=dict(geometry=g,inputs=dict(channel=asdict(c)))
    r=screen(row,dict(local_K=[290,450],radiator_K=[290,330]))
    calculated=c.pressure_Pa*(r['initial_gas_m3']/(r['initial_gas_m3']-r['extra_water_volume_m3']))**1.4
    assert calculated==pytest.approx(r['max_pressure_Pa'])
    assert r['spherical_lower_bound_vessel_kg']>0 and r['compression_work_J']>0
    z=screen(row,dict(local_K=[290,290],radiator_K=[290,290]))
    assert z['spherical_lower_bound_vessel_kg']==0 and z['extra_water_volume_m3']==0

def test_carried_cells_and_both_fluid_inventories_are_not_reset(water):
    args=dict(times=np.array([0.,20.,20.0001,90.]),gas_W=np.array([1000.,1000.,0.,0.]),
        mass=100,thickness=.001,area=20,initial_K=300,rad_area=10,nodes=8,
        coast_start_s=25,water=water)
    first=simulate(**args)
    second=simulate(**args,initial_state_MJ=first['final_state_MJ'])
    assert second['initial_state_MJ']==first['final_state_MJ']
    assert second['forward_integrations']==1
    assert second['energy_residual_MJ']<1e-7
    assert second['gas_heat_MJ']==pytest.approx(first['gas_heat_MJ'],rel=1e-5)
    assert second['history'][0]['local_K']==pytest.approx(first['final_local_K'])
    assert second['history'][0]['radiator_K']==pytest.approx(first['final_radiator_K'])
    with pytest.raises(ValueError):simulate(**args,initial_state_MJ=[0.]*9)
    with pytest.raises(ValueError):simulate(**args,initial_state_MJ=[0.]*10)
