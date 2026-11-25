import pytest
from investigations.cryogenic_process.brayton import cycle

def test_closed_refrigerator_energy_entropy_and_recuperation():
    r=cycle(samples=51);s=r['nodes']
    assert r['cooling_available'] and abs(r['energy_residual_J_kg'])/r['electric_J_kg']<1e-9
    assert 0<r['COP']<r['carnot_COP']
    assert s['2']['s_J_kg_K']>s['1']['s_J_kg_K']
    assert s['5']['s_J_kg_K']>s['4']['s_J_kg_K']
    assert s['3']['h_J_kg']-s['4']['h_J_kg']==pytest.approx(s['1']['h_J_kg']-s['6']['h_J_kg'])

def test_recuperator_loss_reduces_cold_duty_and_recovery_is_not_free():
    a=cycle(samples=51);b=cycle(effectiveness=.95,samples=51);c=cycle(expander_recovery=1,samples=51)
    assert b['cold_J_kg']<a['cold_J_kg']
    assert c['electric_J_kg']==pytest.approx(a['electric_J_kg']-a['expander_shaft_J_kg'])
    assert c['warm_rejection_J_kg']==pytest.approx(a['warm_rejection_J_kg']-a['expander_shaft_J_kg'])
    assert abs(c['energy_residual_J_kg'])/c['electric_J_kg']<1e-9

def test_recuperator_mesh_and_no_useful_cooling_limit():
    a=cycle(samples=101);b=cycle(samples=201)
    assert a['recuperator_UA_per_kg_s']==pytest.approx(b['recuperator_UA_per_kg_s'],rel=.001)
    assert not cycle(effectiveness=.5,samples=51)['cooling_available']

def test_pressure_losses_pay_compressor_work_and_keep_energy_closed():
    a=cycle(samples=51);b=cycle(samples=51,pressure_losses_Pa=(30000,30000,30000,40000))
    assert b['electric_J_kg']>a['electric_J_kg']
    assert b['COP']<a['COP']
    assert abs(b['energy_residual_J_kg'])/b['electric_J_kg']<1e-9
    with pytest.raises(ValueError):cycle(pressure_losses_Pa=(0,0,500000,0))

def test_species_separation_pure_limit_and_positive_exergy():
    from investigations.cryogenic_process.run import species_duty
    mixture=species_duty();pure=species_duty(y=(1,0,0))
    assert pure['ideal_mixture_separation_J_kg']==0
    assert mixture['ideal_mixture_separation_J_kg']>0
    assert mixture['reversible_electric_J_kg']>mixture['cooling_J_kg']
    assert 0.001<mixture['liquid_m3_per_kg']<.002
    with pytest.raises(ValueError):species_duty(y=(1,1,0))
