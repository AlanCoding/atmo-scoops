import numpy as np
import pytest
from investigations.apogee_departure.transfer import *

def test_orbit_objective_gradient_matches_cartesian_finite_difference():
    c=TransferCarrier();r,v=production_state(c)
    target=dict(a=R_EARTH+2e6,evec=np.zeros(3),normal=elements(r,v)['normal'])
    v=v+np.array([100.,20.,-10.]);q,g=objective_gradient(r,v,target,c)
    fd=np.array([(objective_gradient(r,v+u*.001,target,c)[0]-objective_gradient(r,v-u*.001,target,c)[0])/.002 for u in np.eye(3)])
    assert g==pytest.approx(fd,rel=2e-7,abs=1e-12)
    assert g@(-g)<0 and q>0

def test_payload_offload_transfers_mass_energy_and_momentum_without_an_impulse():
    c=TransferCarrier();r,v=production_state(c);s=np.r_[r,v,1.]
    after,port=offload(s,.35);a=elements(r,v);b=elements(after[:3],after[3:6])
    assert np.array_equal(after[:6],s[:6])
    assert after[6]*b['energy']+port['orbital_energy_J']==pytest.approx(a['energy'])
    assert after[6]*b['H']+port['angular_momentum']==pytest.approx(a['H'])

def test_delivery_orbit_shape_is_not_reported_as_rendezvous_or_payoff():
    import json
    from pathlib import Path
    x=json.loads(Path('investigations/apogee_departure/transfer_results.json').read_text())
    assert not x['rendezvous_complete'] and x['delivered_payoff_days'] is None
    assert x['cases']['outbound']['status']=='target_orbit_shape'
    assert x['cases']['return_fuel05']['status']=='fuel'
    assert abs(x['refinement']['elapsed_difference_s'])<1.
    for z in x['cases'].values():
        if z['status']=='resource_cap':continue
        assert abs(z['total_orbital_energy_residual_J'])<.001
        assert z['total_angular_momentum_residual']<1.
