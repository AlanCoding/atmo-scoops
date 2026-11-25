import numpy as np
import pytest
from atmo_scoops.transient.carry import physical_state,inventory,apply_controls
from atmo_scoops.transient.hardware import compile_hardware
from atmo_scoops.transient.inputs import read_config,defaults

def test_handoff_conserves_all_inventories_and_rejects_ledgers():
    a=np.arange(40,dtype=float);h=np.array([-2e5,-3e5,-1e5])
    before=inventory(a,h);offload=np.array([1,2,3]);b=a.copy();b[27:30]-=offload
    after=inventory(b,h)
    np.testing.assert_allclose(np.array(before['species_kg'])-after['species_kg'],offload)
    assert before['energy_MJ']-after['energy_MJ']==pytest.approx(offload@h/1e6)
    np.testing.assert_array_equal(physical_state(a),a)
    with pytest.raises(ValueError):physical_state(np.zeros(41))
    a[0]=-1
    with pytest.raises(ValueError):physical_state(a)

def test_runtime_burn_changes_arc_without_resizing_hardware():
    cfg=defaults();cfg['design']['plant_start_s']=800.
    d,c=read_config(cfg);hw=compile_hardware(d,c);mass=hw['dry_kg'];power=hw['thrust_W']
    op,r=apply_controls(d,hw,{'burn_s':d.burn_s*1.1})
    assert op.burn_s==1.1*d.burn_s and r['arc']['impulse_multiplier']>hw['arc']['impulse_multiplier']
    assert hw['dry_kg']==mass and r['installed_thrust_W']==power and not r['hardware_resized']
    with pytest.raises(ValueError):apply_controls(d,hw,{'isp_s':1000})
    with pytest.raises(ValueError):apply_controls(d,hw,{'burn_s':-1})
    with pytest.raises(ValueError):apply_controls(d,hw,{'burn_s':1e6})

def test_five_pass_evidence_retains_actual_states_and_failure():
    import json
    from pathlib import Path
    from investigations.model_evidence.archive import historical_check
    r=historical_check('results/transient/multi_pass',manifest_path='investigations/multi_pass/evidence.json')
    assert r['physical_state_carried'] and r['forward_passes']==10
    assert not r['hardware_resized'] and r['maximum_energy_residual_MJ']<.01
    summary=json.loads(Path('investigations/multi_pass/results.json').read_text())
    assert not summary['density']['complete_collection_every_pass']
    assert summary['sunlight']['complete_collection_every_pass']
    assert abs(summary['sunlight']['battery_change_GJ'][-1])<.001
