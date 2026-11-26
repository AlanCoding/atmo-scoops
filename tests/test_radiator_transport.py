from dataclasses import replace
import math
import numpy as np
import pytest
from investigations.thermal_recovery.radiator import Panel,Radiator,fin,correlations,header_friction


def test_fin_matches_independent_linear_analytic_solution():
    w=.045;t=.0003;k=150.;h=5.;base=.011;G=80.;Tf=440.;Ts=250.
    m=math.sqrt(2*h/(k*t))
    H=2*k*t*m*math.tanh(m*w)+2*base*h
    root=(G*Tf+H*Ts)/(G+H);Q=G*(Tf-root)
    errors=[]
    for n in (16,32,64):
        r=fin(Tf,G,width=w,thickness=t,conductivity=k,root_width=base,
              emissivity_view=.68,absorbed=h*Ts,linear_h=h,nodes=n)
        errors.append(abs(r['q_W_m']-Q))
        assert abs(r['energy_error_W_m'])<1e-7
    assert errors[2]<errors[1]/3.9<errors[0]/15
    assert errors[-1]/Q<2e-5


def test_fin_nonlinear_energy_and_isothermal_limit():
    p=Panel();r=fin(440.,1e7,width=.045,thickness=.0003,conductivity=1e8,
        root_width=.011,emissivity_view=.68,absorbed=80.)
    ideal=2*(2*.045+.011)*(.68*5.670374419e-8*440**4-80)
    assert r['q_W_m']==pytest.approx(ideal,rel=2e-5)
    assert np.ptp(r['profile_K'])<.001
    # A cold fin absorbs radiation; the component does not discard that boundary.
    r=fin(220.,50.,width=.04,thickness=.001,conductivity=150.,
          root_width=.01,emissivity_view=.68,absorbed=200.)
    assert r['q_W_m']<0 and r['tip_K']>r['root_K']>220.


def test_pipe_domains_and_darcy_factor_convention():
    f,Nu,_=correlations(1000.,1.)
    assert f==.064 and Nu==3.66
    f,Nu,_=correlations(40000.,1.)
    assert .02<f<.025 and 100<Nu<125
    with pytest.raises(ValueError):correlations(3000.,1.)
    with pytest.raises(ValueError):correlations(6e6,1.)
    f=header_friction(1e7)
    assert 1/math.sqrt(f)==pytest.approx(-2*math.log10(2.51/(1e7*math.sqrt(f))),rel=1e-10)


def test_finite_radiator_conservation_refinement_and_hardware():
    a=Radiator(nodes=32).evaluate(441.0494);b=Radiator(nodes=64).evaluate(441.0494,rtol=2e-10)
    assert a['outlet_K']<a['inlet_K'] and .65<a['heat_fraction']<.75
    assert abs(a['radiated_W']-b['radiated_W'])/b['radiated_W']<1e-4
    assert a['net_store_cooling_W']==a['radiated_W']-a['pump_W']
    assert abs(a['kinetic_W'])<a['radiated_W']*1e-6
    assert a['max_fin_balance_W_m']<1e-6 and a['pressure_fraction']<.1
    h=a['hardware'];assert sum(h['masses_kg'].values())==h['total_kg']
    assert h['emitting_faces_m2']==2*h['physical_area_m2']
    assert h['panel_stack_m3']>h['solid_volume_m3']
    assert h['masses_kg']['coolant']>60000 and h['masses_kg']['pump']>0
    assert all(np.array(a['axial']['tip_K'])<np.array(a['axial']['root_K']))
    assert all(np.array(a['axial']['root_K'])<np.array(a['axial']['temperature_K']))


def test_spacing_thickness_and_contact_trade_is_not_free():
    baseline=Radiator().evaluate(440.)
    thick=Radiator(replace(Panel(),fin_m=.001)).evaluate(440.)
    wide=Radiator(replace(Panel(),pitch_m=.2)).evaluate(440.)
    poor=Radiator(replace(Panel(),contact_W_m2_K=1000.)).evaluate(440.)
    assert thick['radiated_W']>baseline['radiated_W']>wide['radiated_W']
    assert thick['hardware']['total_kg']>baseline['hardware']['total_kg']>wide['hardware']['total_kg']
    assert poor['radiated_W']<baseline['radiated_W']
    with pytest.raises(ValueError):Radiator(replace(Panel(),wall_m=.00001))
    with pytest.raises(ValueError):Radiator(replace(Panel(),pitch_m=.005))
    with pytest.raises(ValueError):Radiator().evaluate(500.)
