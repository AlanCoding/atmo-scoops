import math
import numpy as np
import pytest
from scipy.integrate import quad
from investigations.slit_tail.slip import flow, sigma, slip_pressure, integrated_plane_flow, pump
from atmo_scoops.transient.slit import coefficients, pump as no_slip_pump


def test_slip_integral_matches_local_plane_conductance_and_continuum_limit():
    # Independent local conductance G(delta)=delta/6+sigma integrated in p.
    p,ps,T,R,mu,g,A,L=100.,17.,700.,287.,3.3e-5,.02,30.,3.
    v=math.sqrt(2*R*T)
    local=lambda x:A*g/(L*v)*(g*x/(mu*v)/6+sigma())
    expected=quad(local,ps,p,epsabs=1e-12)[0]
    assert integrated_plane_flow(p,ps,T,R,mu,g,A,L)==pytest.approx(expected,rel=1e-13)
    p,ps=1e10,5e9
    no=A*g*g*(p*p-ps*ps)/(24*mu*L*R*T)
    assert integrated_plane_flow(p,ps,T,R,mu,g,A,L)==pytest.approx(no,rel=1e-8)


def test_slip_root_preserves_entry_losses_and_passivity():
    p,ps,c1,c2,A=450.,330.,120.,.07,4.
    m=flow(p,ps,c1,c2,A)
    assert c1*m+c2*m*m==pytest.approx((p-ps)*(p+ps+A))
    assert flow(p,p,c1,c2,A)==0
    assert flow(p,ps,c1,c2,A)>flow(p,ps,c1,c2,0)
    assert flow(p,ps,c1,2*c2,A)<m
    assert sigma(.8)>sigma(1)
    with pytest.raises(ValueError):sigma(0)
    with pytest.raises(ValueError):flow(1,2,c1,c2,A)


def test_slip_length_and_knudsen_conventions():
    T,R,mu,g,p=300.,287.,1.8e-5,.01,100.
    lam=mu/p*math.sqrt(math.pi*R*T/2)
    b=sigma()*mu/p*math.sqrt(2*R*T)
    assert b/lam==pytest.approx(2*sigma()/math.sqrt(math.pi))
    assert slip_pressure(T,R,g,mu)==pytest.approx(12*b*p/g)


def test_slip_operating_point_and_unsupported_tail_are_explicit():
    class Ideal:
        def compression(self,T,p1,p2,y,eta):
            return max(0.,287*T*math.log(p2/p1)/eta)
    g=dict(gap_m=.03,frontal_m2=700.,porosity=.95,rack_depth_m=3.6,row_count=4,
           thermal_model='offset_equivalent',restart_loss_K=.674)
    args=(450.,900.,900.,287.,np.array([1.]),g,30000.,1e6,40e6,.95,.75,Ideal(),.1,1.,4e-5)
    old=no_slip_pump(*args)
    new=pump(*args)
    assert new['flow_kg_s']>old[0] and new['suction_Pa']>old[1]
    c1,c2=coefficients(900.,287.,g,1.,4e-5)
    assert flow(450.,new['suction_Pa'],c1,c2,slip_pressure(900.,287.,.03,4e-5))==pytest.approx(new['flow_kg_s'],rel=1e-8)
    tail=pump(*(.5,900.,2.,*args[3:]))
    assert tail['Kn']>.1 and not tail['slip_low_Mach']


def test_paid_passage_enlargement_conserves_solid_and_area():
    from investigations.slit_tail.passage_run import request
    cfg,meta=request(4)
    old=meta['old_geometry'][0];new=meta['new_geometry'][0]
    for k in ('mass_kg','solid_m3','wetted_m2','frontal_m2','thermal_gap_m'):
        assert new[k]==pytest.approx(old[k],rel=1e-12)
    assert new['rack_depth_m']==pytest.approx(4*old['rack_depth_m'])
    assert new['row_count']==4*old['row_count']
    assert new['porosity']>old['porosity']
    assert meta['new_geometry'][4]['gas_m3']<meta['old_geometry'][4]['gas_m3']
    assert meta['receiver_volume_ratio']>1
    paid=(new['installed_rack_depth_m']-old['installed_rack_depth_m'])*old['frontal_m2']
    assert meta['old_geometry'][4]['gas_m3']-meta['new_geometry'][4]['gas_m3']==pytest.approx(paid,rel=1e-12)


def test_passage_trials_are_reproducible_but_not_accepted_payoffs():
    import json
    from pathlib import Path
    from investigations.model_evidence.archive import historical_check
    root='results/transient/slit_passage'
    for name in ('factor4','factor4_refined','factor8','factor4_setup_rejected'):
        check=historical_check(f'{root}/{name}',manifest_path='investigations/slit_tail/passage_evidence.json')
        assert not check['qualified'] and not check['feasible']
        assert check['operating_payoff_days'] is None
    r=json.loads(Path('investigations/slit_tail/passage_results.json').read_text())
    assert abs(r['refinement']['net_liquid_kg'])<.001
    assert abs(r['refinement']['capture_fraction'])<1e-7
    for name in ('factor4','factor4_refined','factor8'):
        a=r['cases'][name]
        assert a['audits']['forward_integrations']==1 and a['seconds']<300
        assert a['audits']['species_kg']<1e-7 and a['audits']['energy_MJ']<1e-6
        assert a['failed']['full_capture']<0 and a['failed']['periodic']<0
    assert r['cases']['factor8']['capture_fraction']>r['cases']['factor4']['capture_fraction']
