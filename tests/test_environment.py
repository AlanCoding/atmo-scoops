from copy import deepcopy
import numpy as np
import pytest
from atmo_scoops.transient.environment import Environment,apply
from atmo_scoops.transient.hardware import compile_hardware
from atmo_scoops.transient.inputs import read_config,defaults

def test_density_disturbs_forcing_not_installed_hardware():
    cfg=defaults();cfg['capabilities']['skin_model']='flat_plate_laminar'
    d,c=read_config(cfg);hw=compile_hardware(d,c);saved=deepcopy(hw['masses_kg']);supply=hw['forcing']['supply'].copy()
    e,f,r=apply(hw,c,{'density_scale':4.})
    np.testing.assert_array_equal(f['supply'],4*supply)
    np.testing.assert_array_equal(hw['forcing']['supply'],supply)
    assert hw['masses_kg']==saved
    expected=(4*hw['geometric_impulse_Ns']+2*hw['skin_friction']['impulse_Ns'])*hw['arc']['impulse_multiplier']
    assert r['required_impulse_Ns']==pytest.approx(expected)
    assert not r['hardware_resized']

def test_nominal_environment_is_identity():
    d,c=read_config(defaults());hw=compile_hardware(d,c)
    _,f,r=apply(hw,c)
    for k in f:np.testing.assert_array_equal(f[k],hw['forcing'][k])
    assert r['required_impulse_Ns']==hw['required_impulse_Ns']

@pytest.mark.parametrize('kw',[{'density_scale':0},{'solar_scale':-1},{'inlet_mass_fractions':(.9,.2,0.)},{'density_scale':float('nan')}])
def test_invalid_disturbances_rejected(kw):
    with pytest.raises(ValueError):Environment(**kw).validate()


def test_environment_study_retains_failures_and_conservation_evidence():
    from investigations.model_evidence.archive import historical_check
    r=historical_check('results/transient/robustness',
        manifest_path='investigations/robustness/evidence.json')
    assert r['status']=='study_completed' and r['cases']==10
    assert r['unresolved_numerical_trials']==0 and not r['qualified']
    assert r['maximum_species_residual_kg']<1e-4

def test_restart_check_has_separate_immutable_evidence():
    from investigations.model_evidence.archive import historical_check
    r=historical_check('results/transient/robustness/numerical_restart',
        manifest_path='investigations/robustness/restart_evidence.json')
    assert r['numerical_check_passed'] and abs(r['payoff_change_days'])<.001
