import json
from pathlib import Path
import numpy as np
from investigations.fixed_stores.closure_correction import residual
from investigations.model_evidence.archive import historical_check

ROOT=Path('results/transient/fixed_stores/closure')


def test_measured_reserve_correction_and_independent_refinement_close():
    check=historical_check(str(ROOT),manifest_path='investigations/fixed_stores/closure_evidence.json')
    assert check['equation_constraints_passed'] and check['hardware_unchanged']
    assert not check['qualified'] and check['operating_payoff_days'] is None
    rows=[json.loads((ROOT/n/'summary.json').read_text()) for n in ('base','mass','temperature')]
    c=json.loads((ROOT/'correction.json').read_text())
    f=residual(rows[0]);J=np.column_stack(((residual(rows[1])-f)/2,residual(rows[2])-f))
    np.testing.assert_allclose(J,c['jacobian'],rtol=0,atol=1e-14)
    np.testing.assert_allclose(J@[c['delta_mass_kg'],c['delta_temperature_K']],-f,atol=1e-13)
    assert c['scaled_condition']<10
    results=[]
    for name in ('restored','restored_tight'):
        r=json.loads((ROOT/name/'summary.json').read_text());results.append(r)
        assert r['equation_constraints_passed'] and all(v>=-1e-6 for v in r['margins'].values())
        assert np.max(np.abs(r['closure']['gas_reserve_species_kg']))<.001
        assert abs(r['closure']['gas_reserve_MJ'])<.001
        assert r['cooling_assessment']['closure']<.01
        assert r['audits']['forward_integrations']==1 and r['audits']['rhs_evaluations']<250000
        assert r['audits']['species_kg']<1e-8 and r['audits']['energy_MJ']<1e-6
        assert r['seconds']<300
    assert abs(results[0]['diagnostic_payoff_days']-results[1]['diagnostic_payoff_days'])<.0001


def test_reserve_probe_does_not_reset_the_thermal_state_or_change_the_mission():
    seed=json.loads(Path('results/transient/fixed_stores/coupled_sequence/fast_n8/pass_5/summary.json').read_text())
    base=json.loads((ROOT/'base/input.json').read_text())
    restored=json.loads((ROOT/'restored/input.json').read_text())
    # Reserve enthalpy is re-evaluated from its recovered T even at zero probe;
    # tolerate only floating-point inversion error in that energy coordinate.
    np.testing.assert_array_equal(base['initial_state'][:38],seed['physical_state']['terminal_after_offload'][:38])
    assert abs(base['initial_state'][38]-seed['physical_state']['terminal_after_offload'][38])<1e-12
    np.testing.assert_array_equal(base['initial_state'][39:],seed['physical_state']['terminal_after_offload'][39:])
    for r in (base,restored):
        np.testing.assert_array_equal(r['initial_cooling_state_MJ'],seed['cooling_terminal_state_MJ'])
        assert r['config']['design']['perigee_km']==84.99923787012554
        assert r['config']['design']['apogee_km']==2000
        assert r['config']['design']['receiver_fill_Pa']<5000
        assert r['config']['design']['rated_pressure_Pa'][-1]>7900
    np.testing.assert_array_equal(np.array(restored['initial_state'])[:35],np.array(base['initial_state'])[:35])
    np.testing.assert_array_equal(np.array(restored['initial_state'])[39:],np.array(base['initial_state'])[39:])


def test_exact_hydraulic_memoization_preserves_the_entire_closed_cycle():
    check=historical_check(str(ROOT/'cache_replay'),manifest_path='investigations/fixed_stores/cache_evidence.json')
    assert check['exact_all_summary_states_and_results'] and check['primary_equations_unchanged']
    a=json.loads((ROOT/'restored/summary.json').read_text())
    b=json.loads((ROOT/'cache_replay/summary.json').read_text())
    assert {k:v for k,v in a.items() if k!='seconds'}=={k:v for k,v in b.items() if k!='seconds'}
