import numpy as np
import pytest
from investigations.propulsion_calibration.coupled import prepare
from atmo_scoops.transient.inputs import read_config
from atmo_scoops.transient.hardware import compile_hardware


def test_no_efficiency_change_preserves_installed_hardware():
    source,cfg,w=prepare(.6);hw=compile_hardware(*read_config(cfg))
    for k,v in source['hardware']['masses_kg'].items():assert hw['masses_kg'][k]==pytest.approx(v,rel=1e-12)
    assert w['receiver_volume_ratio']==pytest.approx(1.,abs=1e-12)
    assert cfg['design']['gas_reserve_kg']==pytest.approx(source['inputs']['design']['gas_reserve_kg'])


def test_fixed_isp_efficiency_change_does_not_invent_propellant_or_compressor_changes():
    source,cfg,w=prepare(.4);hw=compile_hardware(*read_config(cfg));d=cfg['design'];old=source['inputs']['design']
    for k in ('isp_s','burn_s','perigee_km','apogee_km','rack_depth_m','suction_m3_s','head_J_kg','motor_MW','coast_suction_m3_s','propellant_storage'):
        assert d[k]==old[k]
    assert hw['propellant_reference_kg']==pytest.approx(source['hardware']['propellant_reference_kg'],rel=1e-12)
    assert hw['thrust_W']==pytest.approx(source['hardware']['thrust_W']*1.5)
    assert hw['masses_kg']['dive_compressors']==source['hardware']['masses_kg']['dive_compressors']
    assert w['receiver_volume_ratio']>1
    assert hw['dry_kg']>source['dry_kg']
    assert hw['gas_system']['fill_bank']['total_kg']==0


def test_coupled_efficiency_evidence_preserves_failures_and_tighter_acceptance():
    import json
    from pathlib import Path
    from investigations.model_evidence.archive import historical_check
    root=Path('results/transient/propulsion_coupled')
    names=('eta04','eta04_thermal','eta04_mass_probe','eta04_temperature_probe','eta04_perigee_probe','eta04_restored','eta04_tighter')
    for name in names:
        v=historical_check(str(root/name),manifest_path='investigations/propulsion_calibration/coupled_evidence.json')
        assert v['forward_integrations']==1 and not v['qualified']
    rows=[__import__('json').loads((root/n/'summary.json').read_text()) for n in names]
    assert not rows[0]['feasible'] and rows[0]['margins']['warm_K']<0
    assert rows[0]['propellant_kg']==pytest.approx(rows[0]['source_propellant_kg'],rel=1e-12)
    a,b=rows[-2:]
    assert a['feasible'] and b['feasible'] and b['capture_fraction']>.999
    assert abs(a['operating_payoff_days']-b['operating_payoff_days'])<.001
    assert b['audits']['species_kg']<1e-7 and b['audits']['energy_MJ']<1e-5
    assert b['peak_warm_K']<450 and abs(b['closure']['receiver_fill_Pa'])<1


def test_three_state_correction_uses_measured_derivatives_and_bounded_coordinates():
    import json
    from pathlib import Path
    from investigations.propulsion_calibration.restore import residual
    root=Path('results/transient/propulsion_coupled')
    names=('eta04_thermal','eta04_mass_probe','eta04_temperature_probe','eta04_perigee_probe')
    r=[json.loads((root/n/'summary.json').read_text()) for n in names]
    J=np.column_stack([(residual(q)-residual(r[0]))/s for q,s in zip(r[1:],(2.,1.,-.05))])
    c=json.loads((root/'restoration.json').read_text());delta=np.linalg.solve(J,-residual(r[0]))
    assert J==pytest.approx(np.array(c['jacobian']))
    assert delta==pytest.approx([c[k] for k in ('reserve_delta_kg','temperature_delta_K','perigee_delta_km')])
    assert c['scaled_condition']<10
    assert max(abs(delta)/[200,10,.25])<1
