"""Sizing conservation and local-coordinator contracts, without costly ODEs."""
from copy import deepcopy
import json
from pathlib import Path
import numpy as np
import pytest
from atmo_scoops.transient.hardware import compile_hardware
from atmo_scoops.transient.inputs import read_config
from investigations.coupled_sizing.compiler import shell_ledger,grouped
from investigations.coupled_sizing.local import response

CONFIG=Path('results/transient/reserve_sizing/restored1/config.json')

def test_shell_material_consumes_non_gas_clearance_once():
    cfg=json.loads(CONFIG.read_text());hw=compile_hardware(*read_config(cfg))
    a=shell_ledger(cfg,hw)
    assert a['remaining_radial_m3']+a['barrel_occupied_m3']==pytest.approx(a['radial_clearance_m3'])
    assert all(r['head_margin_m3']>0 and r['radial_margin_m']>0 for r in a['rows'])
    gas=hw['geometry'][-1]['gas_m3'];cfg['design']['rated_pressure_Pa']=[2*p for p in cfg['design']['rated_pressure_Pa']]
    larger=compile_hardware(*read_config(cfg));b=shell_ledger(cfg,larger)
    assert larger['masses_kg']['pressure_vessels']>hw['masses_kg']['pressure_vessels']
    assert b['barrel_occupied_m3']>a['barrel_occupied_m3']
    assert larger['geometry'][-1]['gas_m3']==gas  # internal bore; shells fill existing radial space

def test_density_scaled_family_preserves_rack_fractions_and_nominal_suction(monkeypatch):
    from investigations.coupled_sizing import compiler
    cfg=json.loads(CONFIG.read_text());original=deepcopy(cfg)
    source=dict(inputs=cfg,history={'pressure_Pa':[[0,0,0,0,4993.]]})
    monkeypatch.setattr(compiler,'incident_batch',lambda _:7000.)
    monkeypatch.setattr(compiler,'perigee_for_batch',lambda c,m:(c,{'target_kg':m}))
    new,column=grouped(source,1.1,1.2,1.1)
    a=compile_hardware(*read_config(cfg));b=compile_hardware(*read_config(new))
    ma=np.array([g['mass_kg'] for g in a['geometry']]);mb=np.array([g['mass_kg'] for g in b['geometry']])
    assert mb==pytest.approx(ma*1.2)
    assert new['design']['suction_m3_s']==cfg['design']['suction_m3_s']
    assert new['design']['motor_MW']==pytest.approx(np.array(cfg['design']['motor_MW'])*1.1)
    assert column['target_kg']==pytest.approx(7700)
    assert b['dry_kg']>a['dry_kg']
    assert cfg==original

def test_response_map_rejects_correlated_probe_and_recovers_independent_jacobian():
    # Four explicit freedoms; three closure residuals, no redundant pressure/perigee pair.
    J=np.array([[2,3,4,5],[2,0,1,0],[0,1,2,0],[1,0,0,2],[1,1,1,1]],float)
    def row(x):
        y=J@x
        return dict(x=list(x),days=y[0],eq=list(y[1:4]),ineq=list(y[4:]),inequality_names=['test'],model_sha256='test')
    base=row(np.zeros(4));probes=[row(np.eye(4)[i]*.001) for i in range(4)]
    m=response(base,probes);assert np.array(m['jacobian'])==pytest.approx(J)
    probes[0]=row([.001,.001,0,0])
    with pytest.raises(ValueError):response(base,probes)


def test_signed_receiver_bands_cross_zero_without_reversing_derivative():
    from investigations.coupled_sizing.local import signed_fill,signed_fill_map
    row=dict(inequality_names=['receiver_fill_Pa'],ineq=[1.],closure={'receiver_fill_Pa':-12.5})
    assert signed_fill(row)==pytest.approx([1.5,.5])
    row['closure']['receiver_fill_Pa']=12.5
    assert signed_fill(row)==pytest.approx([.5,1.5])
    J=np.arange(20,dtype=float).reshape(5,4)
    corrected=signed_fill_map(row,J)
    assert corrected[4]==pytest.approx(-4*J[1])
    assert corrected[5]==pytest.approx(4*J[1])
