import numpy as np
import pytest
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from atmo_scoops.transient.plates import geometry
from atmo_scoops.transient.porous import viscosity,suction_pressure,pump_flow
from atmo_scoops.transient.inputs import defaults,read_config

def test_slit_suction_matches_independent_axial_momentum_integration():
    g=geometry(10,2,.001,.02,2700);p,T,R,m=500.,600.,287.,.2;mu=viscosity(T);A=g['frontal_m2']*g['porosity']
    ps,info=suction_pressure(m,p,T,R,g)
    spatial=solve_ivp(lambda x,y:[-12*mu*m*R*T/(A*g['gap_m']**2*y[0])],(0,g['rack_depth_m']),[p],rtol=1e-11,atol=1e-10)
    assert ps==pytest.approx(spatial.y[0,-1],rel=1e-9)
    assert info['Re']>0 and info['Kn']>0

class IdealCompressor:
    def compression(self,T,p,q,y,eta):return 287*T*np.log(max(q,p)/p)/eta

def test_slit_operating_point_obeys_head_motor_and_channel_simultaneously():
    g=geometry(10,2,.001,.02,2700);y=np.array([1.,0,0]);th=IdealCompressor()
    flow,ps,w,info=pump_flow(500,600,1000,287,y,g,100,1e6,2e6,.95,.75,th,.1,1.)
    desired=100*max(ps-.03,0)/(287*600)*max(0,1-(w/1e6)**2)
    desired=min(desired,2e6/max(w/.95,1e-30))
    assert flow==pytest.approx(desired,rel=1e-9)
    assert ps==pytest.approx(suction_pressure(flow,500,600,287,g)[0])
    assert 0<ps<500 and flow*w/.95<=2e6*(1+1e-9)
    zero=pump_flow(500,600,1000,287,y,g,100,1e6,2e6,.95,.75,th,.1,0.)
    assert zero[0]>flow

def test_low_pressure_tail_intersection_remains_nonnegative():
    g=geometry(10,2,.001,.02,2700);th=IdealCompressor()
    for p in (.05,.1001,.5,5,50):
        flow,ps,w,_=pump_flow(p,600,100,287,[1,0,0],g,100,1e6,2e6,.95,.75,th,.1,1.)
        assert 0<=ps<=p and flow>=0 and np.isfinite(w)
        if flow:assert ps>.1

def test_pressure_mode_is_explicit_and_power_only_still_available():
    cfg=defaults();cfg['design'].update(rack_flow_layout='parallel_plates',rack_loss_mode='pressure');cfg['capabilities']['rack_loss_multiplier']=1.
    assert read_config(cfg)[0].rack_loss_mode=='pressure'
    cfg['design']['rack_loss_mode']='power_only'
    assert read_config(cfg)[0].rack_loss_mode=='power_only'

def test_pressure_coordinate_matches_independent_mass_flow_root():
    rng=np.random.default_rng(51);th=IdealCompressor();g=geometry(10,2,.001,.02,2700)
    for _ in range(60):
        p=10**rng.uniform(-.9,4);T=rng.uniform(300,1000);q=p*10**rng.uniform(-1,1)
        S=10**rng.uniform(0,4);head=10**rng.uniform(5,7);motor=10**rng.uniform(3,7)
        def capacity(m):
            ps,_=suction_pressure(m,p,T,287,g)
            if ps<=.1:return 0.
            w=th.compression(T,ps,q,[1,0,0],.75)
            return min(S*max(ps-.03,0)/(287*T)*max(0,1-(w/head)**2)*min(1,max(0,(ps-.1)/.1)),motor/max(w/.95,1e-30))
        upper=capacity(0);expected=brentq(lambda m:capacity(m)-m,0,upper,xtol=1e-13) if upper else 0.
        actual=pump_flow(p,T,q,287,[1,0,0],g,S,head,motor,.95,.75,th,.1,1.)[0]
        assert actual==pytest.approx(expected,rel=1e-7,abs=1e-11)
