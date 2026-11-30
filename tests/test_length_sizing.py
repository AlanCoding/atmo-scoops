from dataclasses import replace
from pathlib import Path
import numpy as np
import pytest
from investigations.model_evidence.fixtures import read_regression as read_result
from atmo_scoops.transient.inputs import read_config
from atmo_scoops.transient.hardware import compile_hardware
from investigations.length_sizing.provenance import canonical_inputs,OLD,NEW,equation_hash
from investigations.length_sizing.worksheet import compile_partition

SOURCE='results/transient/coupled_sizing/pressure1025/replay.json.gz'

def test_only_exact_validator_extension_preserves_old_equation_hash():
    old=Path('investigations/length_sizing/inputs_before.py.txt').read_bytes()
    new=old.replace(OLD.encode(),NEW.encode())
    assert canonical_inputs(new)==old
    changed=new.replace(b'eta_compressor: float=.75',b'eta_compressor: float=.85')
    assert canonical_inputs(changed)==changed
    assert canonical_inputs(changed)!=old
    from investigations.model_evidence.archive import historical_check
    assert historical_check('results/transient/length_sizing/10.4')['source_equation_sha256']=='84af3929e562c7e773cd9d391e208a890e0db83e5e3bf017d83fb84ceeb6c7cf'

def test_extra_length_pays_for_skin_and_structure_with_fixed_diameter():
    r=read_result(SOURCE);d,c=read_config(r['inputs']);h0=compile_hardware(d,c);h1=compile_hardware(replace(d,length_diameter=10.2),c)
    assert h1['outside_m']==h0['outside_m']
    assert h1['skin_friction']['impulse_Ns']>h0['skin_friction']['impulse_Ns']
    assert h1['masses_kg']['hull']>h0['masses_kg']['hull']
    assert h1['masses_kg']['pressure_vessels']>h0['masses_kg']['pressure_vessels']
    assert h1['geometry'][4]['gas_m3']>h0['geometry'][4]['gas_m3']
    assert h1['packages_m3']['solar']==h0['packages_m3']['solar']

def test_partition_uses_new_perigee_thrust_demand_and_leaves_closure_explicit():
    r=read_result(SOURCE);cfg,s=compile_partition(r,10.2);d,c=read_config(cfg);h=compile_hardware(d,c)
    assert s['feed_prediction']['propellant_demand_kg_s']==pytest.approx(h['propellant_reference_kg']/d.burn_s,rel=1e-8)
    assert max(abs(z) for z in s['residual'])<1e-5
    assert cfg['design']['perigee_km']<r['inputs']['design']['perigee_km']
    assert cfg['design']['reserve_depth_m']>r['inputs']['design']['reserve_depth_m']
    assert h['geometry'][4]['gas_m3']/r['hardware']['geometry'][4]['gas_m3']==pytest.approx(s['batch_ratio'],rel=1e-5)
    assert s['column']['forward_integrations']==0
