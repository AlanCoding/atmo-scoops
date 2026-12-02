import math
import numpy as np
import pytest
from investigations.fin_recovery.run import modal,cooling_time,variable_cp,K,RHO,CP


def test_strip_matches_exact_insulated_tip_cold_root_solution():
    reach=.2;t=1200.;theta,_,mass,_=modal(reach,kind='strip',ideal_root=True,nodes=240)
    n=np.arange(100);odd=2*n+1;Fo=K/(RHO*CP)*t/reach**2
    exact_tip=sum(4/np.pi*(-1.)**n/odd*np.exp(-odd**2*np.pi**2*Fo/4))
    exact_mean=sum(8/np.pi**2/odd**2*np.exp(-odd**2*np.pi**2*Fo/4))
    assert theta(t)[-1]==pytest.approx(exact_tip,abs=2e-5)
    assert np.dot(theta(t),mass)/sum(mass)==pytest.approx(exact_mean,abs=2e-5)


def test_disk_spreading_and_root_resistance_are_not_free():
    strip=cooling_time(.2,kind='strip',ideal_root=True)[0]
    disk=cooling_time(.2,kind='disk',ideal_root=True)[0]
    finite=cooling_time(.2,kind='disk')[0]
    assert strip<disk<finite
    # Ideal diffusion cancels thickness; finite film resistance need not.
    assert cooling_time(.2,kind='disk',ideal_root=True,thickness=.002)[0]==pytest.approx(disk,rel=1e-8)


def test_variable_heat_capacity_energy_balance_and_resolution():
    a=variable_cp(.2,4500,kind='disk',nodes=60)
    b=variable_cp(.2,4500,kind='disk',nodes=120)
    assert abs(a['balance_J'])<1e-6*a['removed_J']
    assert abs(a['tip_K']-b['tip_K'])<.01
    assert 290<a['mean_K']<a['tip_K']<550
