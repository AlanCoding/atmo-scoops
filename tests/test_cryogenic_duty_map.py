import numpy as np
import pytest
from investigations.cryogenic_process.duty_map import DutyMap,make_table,exact
from investigations.cryogenic_process.pressure_train import evaluate


@pytest.mark.parametrize('pressure',[1e5,5e5])
def test_direct_map_keeps_equal_liquid_endpoint_and_matches_pressure_study(pressure):
    # Sparse temperatures suffice for an exact grid-node benchmark.
    m=DutyMap(make_table(pressure,warm_step=60,feed_step=50))
    a=m.evaluate(360.,360.);b=evaluate(pressure,360.,samples=31)
    # 360 K isn't on the deliberately sparse 50 K feed grid.
    assert a['total_J_kg']==pytest.approx(b['processing_J_kg_excluding_separator'],rel=2e-4)
    assert a['warm_rejection_J_kg']==pytest.approx(a['heat_removed_J_kg']+a['total_J_kg'])
    e=exact(350.,360.,pressure);v=m.evaluate(350.,360.)
    assert e['total_J_kg']==pytest.approx(v['total_J_kg'],rel=1e-12)
    assert v['booster_aftercooler_J_kg']>=-1e-8
    if pressure==1e5:assert v['booster_J_kg']==0.
    with pytest.raises(ValueError):m.evaluate(199,360)
    with pytest.raises(ValueError):m.evaluate(350,490)
    with pytest.raises(ValueError):m.evaluate(350,360,[.8,.19,.01])


def test_saved_work_tables_and_dynamic_comparison_keep_their_scope_and_accounting():
    import hashlib,json
    from pathlib import Path
    root=Path('investigations/cryogenic_process')
    for pressure in (1,5):
        r=json.loads((root/f'duty_{pressure}bar.json').read_text())
        assert r['max_relative_error']<1e-4
        assert hashlib.sha256((root/f'duty_{pressure}bar.npz').read_bytes()).hexdigest()==r['table_sha256']
        assert hashlib.sha256((root/'duty_map.py').read_bytes()).hexdigest()==r['source_sha256']
    r=json.loads((root/'drawdown_results.json').read_text())
    assert not r['qualified'] and not r['primary_model_changed'] and r['new_payoff_days'] is None
    for path,sha in r['source_files'].items():
        assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==sha
    a,b,c,f=r['cases']
    assert a['dry_kg']==b['dry_kg']==c['dry_kg']==f['dry_kg']
    assert a['product_kg']>c['product_kg']>b['product_kg']
    assert a['plant_MJ']<c['plant_MJ']<b['plant_MJ']
    assert abs(r['tighter_replay_deltas']['product_kg'])<.001
    for case in r['cases']:
        assert case['product_kg']+case['receiver_at_processing_stop_kg']==pytest.approx(case['receiver_start_kg'],abs=1e-7)
        assert case['max_processing_MW']<=15.635514552447905*(1+1e-12)
        assert case['receiver_release']['hatch_allowed']
        assert case['receiver_release']['final_purge_kg']<.001
        assert case['audits']['forward_integrations']==1
        assert case['audits']['energy_MJ']<1e-7
        # Near-zero post-vent inventory does not mean it all became product.
        assert case['receiver_at_processing_stop_kg']>case['receiver_release']['final_purge_kg']
