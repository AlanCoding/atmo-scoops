import numpy as np
import pytest
from atmo_scoops.orbit import Orbit,MU,R_EARTH
from investigations.orbit_audit.lighting import inclination,orientation,state,illuminated,seasonal

def test_sso_nasa_700km_benchmark_and_rotation():
    # The Orbit class requires a nonzero ellipse; 1 mm altitude difference.
    o=Orbit(700,700.000001)
    assert np.degrees(inclination(o))==pytest.approx(98.188,abs=.01)
    rot=orientation(inclination(o),.4,.7)
    assert rot.T@rot==pytest.approx(np.eye(3),abs=1e-14)
    t=np.linspace(0,o.period,61);r,v=state(o,t,rot)
    assert np.sum(v*v,axis=1)/2-MU/np.linalg.norm(r,axis=1)==pytest.approx(np.full(61,-MU/(2*o.a)),rel=1e-12)
    assert np.linalg.norm(np.cross(r,v),axis=1)==pytest.approx(np.full(61,o.h),rel=1e-12)

def test_shadow_sign_and_dawn_dusk_resolution():
    assert illuminated([[2*R_EARTH,0,0],[-2*R_EARTH,0,0],[-2*R_EARTH,2*R_EARTH,0]],[1,0,0]).tolist()==[True,False,True]
    o=Orbit(85,2000)
    a=seasonal(o,samples=4001,days=8,arguments=4,area_m2=2e6)
    b=seasonal(o,samples=8001,days=8,arguments=4,area_m2=2e6)
    assert a['maximum_eclipse_s']==pytest.approx(b['maximum_eclipse_s'],abs=2)
    assert a['minimum_deployed_sun_s']==pytest.approx(b['minimum_deployed_sun_s'],abs=2)
