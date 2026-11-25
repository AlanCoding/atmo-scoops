import pytest
from investigations.compressor_map.screen import family

def inlet(rho=.001):return dict(rho_kg_m3=rho,mu_Pa_s=3e-5,sound_m_s=500.,R_J_kg_K=287.,T_K=600.)

def test_smaller_modules_save_material_but_worsen_viscous_scale():
    a,b=family(1000.,8e5,1e6,inlet(),(.25,1.))
    assert a['bank']['total_kg']<b['bank']['total_kg']
    assert a['bank']['modules']>b['bank']['modules']
    assert a['skin']['Re_rotor_chord']<b['skin']['Re_rotor_chord']
    assert a['skin']['attached_skin_efficiency_ratio']<b['skin']['attached_skin_efficiency_ratio']
    assert not a['skin']['qualified_map']

def test_density_changes_skin_loss_without_changing_hardware():
    a=family(1000.,8e5,1e6,inlet(),(.5,))[0]
    b=family(1000.,8e5,1e6,inlet(.004),(.5,))[0]
    assert a['bank']['total_kg']==b['bank']['total_kg']
    assert b['skin']['Re_rotor_chord']==pytest.approx(4*a['skin']['Re_rotor_chord'])
    assert b['skin']['rotor_skin_J_kg_row']==pytest.approx(.5*a['skin']['rotor_skin_J_kg_row'])
