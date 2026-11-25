import numpy as np
import pytest
from scipy.integrate import solve_ivp
from investigations.channel_hydraulics.model import coefficients,flow_between,suction_for_displacement,suction_for_flow

def test_channel_small_drop_poiseuille_limit():
    A,g,L,mu,R,T=10.,.02,2.,2e-5,287.,400.
    c1,c2=coefficients(A,g,L,mu,R,T)
    p=1000.;dp=.001
    m=flow_between(p,p-dp,c1,c2)
    expected=dp*g*g/(12*mu*L)*A*p/(R*T)
    assert m==pytest.approx(expected,rel=1e-6)
    assert flow_between(p-dp,p,c1,c2)==-m
    assert flow_between(p,p,c1,c2)==0

def test_channel_matches_independent_spatial_pressure_integration():
    A,g,L,mu,R,T=2.,.01,1.5,2e-5,287.,400.
    c1,c2=coefficients(A,g,L,mu,R,T)
    m=flow_between(400,150,c1,c2)
    sol=solve_ivp(lambda x,y:[-12*mu*m*R*T/(A*g*g*y[0])],(0,L),[400.],rtol=1e-11,atol=1e-9,max_step=.01)
    assert sol.y[0,-1]==pytest.approx(150,abs=2e-6)

def test_displacement_intersection_positive_and_continuous_to_vacuum():
    c1,c2=coefficients(3.,.01,2.,2e-5,287.,400.,2.)
    for p in np.geomspace(1e-8,1e4,40):
        r=suction_for_displacement(p,200,287,400,c1,c2)
        assert 0<r['suction_Pa']<p
        assert flow_between(p,r['suction_Pa'],c1,c2)==pytest.approx(r['mass_kg_s'],rel=2e-12)
        # Inverting flow arbitrarily close to its asymptotic capacity subtracts
        # nearly equal p² terms. Check that inverse only where conditioned; the
        # displacement intersection itself must remain positive across all p.
        if r['suction_Pa']/p>1e-3:
            assert suction_for_flow(p,r['mass_kg_s'],c1,c2)==pytest.approx(r['suction_Pa'],rel=1e-8)
    assert suction_for_displacement(0,200,287,400,c1,c2)==dict(suction_Pa=0.,mass_kg_s=0.)

def test_no_negative_pressure_for_excess_requested_flow():
    assert suction_for_flow(1,2,1) is None
    with pytest.raises(ValueError):coefficients(1,0,1,1,1,1)

def test_graetz_fully_developed_limit_and_transverse_refinement():
    from investigations.channel_hydraulics.thermal import mean_nusselt,log_bulk_temperature
    # Analytical constant-wall-temperature parallel-plate Nu approaches 7.541.
    assert mean_nusselt(1000,320)==pytest.approx(7.541,rel=.0002)
    for xi in (.001,.01,.1,1.):
        coarse=mean_nusselt(xi,160,4);fine=mean_nusselt(xi,320,4)
        assert coarse==pytest.approx(fine,rel=.005)
        assert 0<np.exp(log_bulk_temperature(xi))<1
        assert log_bulk_temperature(xi,rows=4)<log_bulk_temperature(xi,rows=1)
