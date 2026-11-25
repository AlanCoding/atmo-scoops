import numpy as np
import pytest
from scipy.optimize import brentq
from investigations.structural_screen.model import shell,modes,axial_capture_load,distributed_components


def test_uniform_free_beam_against_exact_characteristic_roots():
    L=100.;EI=2e10;mu=1000.
    roots=[brentq(lambda b:np.cos(b)-1/np.cosh(b),a,b) for a,b in ((4,5),(7,8),(10,11))]
    exact=np.array(roots)**2*np.sqrt(EI/mu)/(2*np.pi*L**2)
    r=modes(L,EI,16,uniform_kg_m=mu)
    assert r['frequencies_Hz'][:3]==pytest.approx(exact,rel=2e-6)
    assert r['mass'][0,0]==pytest.approx(mu*L)
    assert np.all(r['stiffness'][:2]==0)


def test_shell_thickness_scaling_and_knockdown_domain():
    a=shell(15.,4);b=shell(15.,8)
    assert b['ideal_local_axial_force_N']==pytest.approx(4*a['ideal_local_axial_force_N'])
    assert b['EI_Nm2']==pytest.approx(2*a['EI_Nm2'])
    assert not a['empirical_knockdown_valid']
    assert shell(1.,4)['empirical_knockdown_valid']


def test_axial_cut_balances_recover_mouth_and_tail_forces():
    x=[0.,1.,2.,3.];positions=[.5,1.5,2.5];masses=[1.,2.,3.]
    N=axial_capture_load(x,positions,masses,12.,3.)
    assert N[0]==-12 and N[-1]==-3
    assert N[2]==pytest.approx((12-3)*3/6-12)


def test_rigid_tail_retains_exact_rigid_translation_and_rotation_mass_terms():
    x=np.linspace(0,12,20);m=np.ones(20);J=np.ones(20)*.1;L=10.
    r=modes(L,1e6,8,positions=x,masses=m,rotary_inertias=J,rigid_tail_m=2.)
    assert r['mass'][0,1]==pytest.approx(sum(m*(2*x/L-1)))
    assert r['mass'][1,1]==pytest.approx(sum(m*(2*x/L-1)**2+J*(2/L)**2))


def test_axial_distribution_preserves_package_mass_and_inertia():
    import json
    from pathlib import Path
    layout=json.loads(Path('investigations/packaged_geometry/layout.json').read_text())
    objects=layout['mass']['components']
    x,m,J=distributed_components(objects,layout['boxes'])
    total=sum(c['mass_kg'] for c in objects)
    first=sum(c['mass_kg']*c['center_m'][0] for c in objects)
    second=sum(c['centroid_inertia_kg_m2'][2][2]+c['mass_kg']*c['center_m'][0]**2 for c in objects)
    assert sum(m)==pytest.approx(total,rel=1e-12)
    assert sum(m*x)==pytest.approx(first,rel=1e-12)
    assert sum(m*x*x+J)==pytest.approx(second,rel=1e-12)
