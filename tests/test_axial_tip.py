import numpy as np
import pytest
from investigations.front_rack_tip.axial import cp,enthalpy,temperature,conduction_step,simulate

def test_nist_caloric_inverse_and_upper_interval():
    t=np.array([298.,600.,999.9,1000.1,1600.,2400.])
    np.testing.assert_allclose(temperature(enthalpy(t)),t,atol=1e-7)
    assert cp(1600)>cp(1000)
    numerical=(enthalpy(t+.001)-enthalpy(t-.001))/.002
    np.testing.assert_allclose(numerical,cp(t),rtol=1e-6)

def test_constant_flux_matches_semi_infinite_conduction():
    k=40.;rho=3210.;T0=900.;length=.1;nodes=400;dx=length/nodes;dt=.002;flux=1000.
    T=np.full(nodes,T0);mass=rho*dx
    for _ in range(500):
        # No heat debit for this independent analytical boundary benchmark.
        T=conduction_step(T,mass,k/dx,dt,0.,flux*dt,float('inf'))
    surface=T[0]+flux*dx/(2*k)
    expected=2*flux*np.sqrt(k/(rho*cp(T0)))/(k*np.sqrt(np.pi))
    assert surface-T0==pytest.approx(expected,rel=.005)

def test_localization_conserves_saved_whole_rack_energy():
    times=np.linspace(0,10,11);bulk=np.linspace(400,600,11)
    args=dict(mass_kg=1284.,row_length_m=.1,edge_area_m2=1.,rows=4,nodes=64,dt=.1)
    r=simulate(times,bulk,np.full(11,1e5),**args)
    assert r['maximum_edge_K']>r['maximum_bulk_K']
    assert r['maximum_energy_residual_J']<.001
    assert r['other_rows_K'][-1]<600
    zero=simulate(times,bulk,np.zeros(11),**args)
    np.testing.assert_allclose(zero['edge_K'],zero['bulk_K'],atol=1e-7)
