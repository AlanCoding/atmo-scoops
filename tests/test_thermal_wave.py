import math
import numpy as np
import pytest
from investigations.thermal_wave.model import outlet,march


def test_plug_flow_matches_exponential_and_never_crosses_wall():
    T=np.linspace(200,2000,101);h=T*1200
    for hot,wall in ((1800,300),(300,1800)):
        for ntu in (.001,.1,1,10,100):
            ans=outlet(hot*1200,wall,ntu*1200,T,h)/1200
            assert ans==pytest.approx(wall+(hot-wall)*math.exp(-ntu),rel=1e-12)


def test_caloric_breaks_give_grid_independent_segment_composition():
    T=np.array([200.,400,1000,2000]);h=np.array([0.,2e5,2e6,4e6])
    direct=outlet(3e6,350,2000,T,h);staged=3e6
    for i in range(20):staged=outlet(staged,350,100,T,h)
    assert staged==pytest.approx(direct,rel=1e-12)


def test_spatial_solid_gas_energy_balance():
    from atmo_scoops.transient.plates import geometry
    g=geometry(1,1,.001,.02,3210)
    def props(p):
        t=np.linspace(200,2000,100);return t,t*1200,np.full(100,1200.),np.full(100,287.)
    r=march([0,1],[.1,.1],[1e6,1e6],[400,400],g,props,300,nodes=8,dt=.01)
    assert abs(r['energy_residual_J'])<1e-6
    assert r['maximum_K']>r['mean_K']>300
