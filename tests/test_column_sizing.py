import copy
import json
from pathlib import Path
import pytest
from investigations.pressure_coordinates.column import incident_batch,perigee_for_batch
from investigations.pressure_coordinates.screen import SOURCE

def test_column_inversion_recovers_reference_without_changing_other_inputs():
    config=json.loads(SOURCE.read_text());original=copy.deepcopy(config)
    out,report=perigee_for_batch(config,incident_batch(config))
    assert config==original
    assert out['design']['perigee_km']==pytest.approx(config['design']['perigee_km'],abs=1e-7)
    assert report['forward_integrations']==0 and abs(report['residual_kg'])<1e-3
    out['design']['perigee_km']=config['design']['perigee_km']
    assert out==config

def test_impossible_column_request_reports_bracket_failure():
    config=json.loads(SOURCE.read_text())
    with pytest.raises(ValueError,match='outside bracket'):
        perigee_for_batch(config,1e20)
