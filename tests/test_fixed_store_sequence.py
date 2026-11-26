import json
from pathlib import Path
import numpy as np
from investigations.model_evidence.archive import historical_check


def test_carried_sequence_preserves_states_and_stops_at_declared_failure():
    folder='results/transient/fixed_stores/coupled_sequence/slow_n8'
    check=historical_check(folder,manifest_path='investigations/fixed_stores/carried_slow_evidence.json')
    assert check['completed_passes']==2 and check['requested_passes']==5
    assert check['exact_handoffs'] and check['hardware_unchanged']
    assert not check['qualified'] and check['operating_payoff_days'] is None
    r=json.loads((Path(folder)/'summary.json').read_text())
    a,b=r['passes']
    np.testing.assert_array_equal(a['physical_state']['terminal_after_offload'],b['physical_state']['initial'])
    np.testing.assert_array_equal(a['cooling_terminal_state_MJ'],b['cooling_initial_state_MJ'])
    assert a['hardware_signature']==b['hardware_signature']
    assert set(r['stop']['failed'])=={'receiver_fill_Pa','cooling_local_K'}
    assert a['margins']['cooling_local_K']>0>b['margins']['cooling_local_K']
    for p in r['passes']:
        assert p['audits']['forward_integrations']==1
        assert p['audits']['rhs_evaluations']<250000 and p['seconds']<300
        assert p['audits']['energy_MJ']<1e-6 and p['audits']['species_kg']<1e-8
        assert p['margins']['full_capture']>0 and p['margins']['gas_buffer_inventory_kg']>0
        assert p['margins']['cooling_boiling_K']>0
        assert p['qualified'] is False and p['operating_payoff_days'] is None
