import numpy as np
import pytest
from scipy.integrate import solve_ivp
from atmo_scoops.transient.wall import LaminarWall, SIGMA
from atmo_scoops.transient.coordinates import Coordinates
from atmo_scoops.transient.carry import physical_state, inventory
from atmo_scoops.transient.thermo import Y
from investigations.aerothermal_envelope.model import surface


def make(**kw):
    p=dict(diameter=30.,length=300.,mass=120000.,cp=900.,emissivity=.8,conductance_per_area=0.)
    p.update(kw)
    return LaminarWall(**p)


def test_instantaneous_wall_boundary_matches_independent_integrated_screen():
    w=make();q=w.boundary(1e-4,8000.,250.,600.)
    r=surface([0.,1.],[1e-4]*2,[8000.]*2,[250.]*2,30.,300.,wall=600.)
    assert q['force_N']==pytest.approx(r['impulse_Ns'],rel=1e-12)
    assert q['heat_W']==pytest.approx(r['wall_heat_J'],rel=1e-12)


def test_wall_radiation_matches_closed_form_and_conduction_cancels():
    w=make(conductance_per_area=2.)
    r=w.rates(400.,350.,1e6,80.)
    assert r['wall_W']+r['buffer_W']+r['emission_W']==pytest.approx(1e6+r['absorbed_W'])
    assert w.rates(300.,350.,0.,0.)['buffer_W']<0
    w=make();a=w.area*w.emissivity*SIGMA/w.capacity
    sol=solve_ivp(lambda t,y:[w.rates(y[0],0,0,0)['wall_W']/w.capacity],(0,300),[400.],rtol=1e-10,atol=1e-10)
    assert sol.y[0,-1]==pytest.approx((400**-3+3*a*300)**(-1/3),rel=1e-9)


def test_wall_state_is_physical_and_survives_species_reduction_and_carry():
    full=np.zeros(41+26)
    for i in (0,3,6,9,12,27,35):full[i:i+3]=Y
    full[40]=123.;full[41:]=np.arange(26.)
    c=Coordinates('fixed_air',full,Y,0.,physical_size=41)
    assert c.physical_size==27
    np.testing.assert_allclose(c.expand(c.pack(full)),full,atol=1e-14)
    a=physical_state(full[:41],41)
    assert a[40]==123
    h=np.zeros(3)
    assert inventory(a,h)['energy_MJ']-inventory(a[:40],h)['energy_MJ']==123
    with pytest.raises(ValueError):physical_state(full[:41])


def test_wall_evidence_preserves_unclosed_trial_and_periodic_replay():
    import json
    from pathlib import Path
    from investigations.model_evidence.archive import historical_check
    r=historical_check('results/transient/exterior_wall',
        manifest_path='investigations/aerothermal_envelope/wall_evidence.json')
    assert r['nominal_and_tighter_feasible'] and not r['qualified']
    cases=json.loads(Path('investigations/aerothermal_envelope/wall_results.json').read_text())['cases']
    assert not cases['wall_1e-08']['feasible']
    c=cases['restored/wall_2e-09']
    assert c['coordinates']['exported_physical_coordinates']==41
    assert abs(c['closure']['wall_K'])<1e-4
    assert c['wall_ledgers']['wall_heat_MJ']>0
    assert c['wall_ledgers']['wall_to_buffer_MJ']==0
