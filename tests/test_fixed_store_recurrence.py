import hashlib
import json
from pathlib import Path
import pytest


def test_recurrent_evidence_preserves_handoff_and_all_energy_recipients():
    report=json.loads(Path('investigations/fixed_stores/repeated_results.json').read_text())
    for name,sha in report['input_hashes'].items():
        assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==sha
        data=json.loads(Path(name).read_text())
        assert data['operating_payoff_days'] is None
        assert len(data['cycles'])==8
        for before,after in zip(data['cycles'][:-1],data['cycles'][1:]):
            for a,b in zip(before,after):
                assert a['final_state_MJ']==b['initial_state_MJ']
                assert b['forward_integrations']==1
        for cycle in data['cycles']:
            for r in cycle:
                stored=sum(r['final_state_MJ'])-sum(r['initial_state_MJ'])
                assert stored==pytest.approx(r['gas_heat_MJ']+r['pump_MJ']-r['radiated_MJ'],abs=1e-7)
    assert report['phase_property_screens']
    assert report['max_refinement_peak_K']<.02
    assert abs(report['total_cycle_energy_drift_MJ'])<.001
    assert max(r['max_cell_drift_MJ'] for r in report['rows'])<.0001
