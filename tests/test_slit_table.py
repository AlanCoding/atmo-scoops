import hashlib,json
from pathlib import Path
import pytest
from atmo_scoops.transient.thermo import properties,Y


def test_table_work_matches_direct_heos_and_keeps_fallback():
    th=properties();previous=th.table_enabled
    try:
        for T,p1,p2 in [(300.,.1,1.),(874.,330.,840.),(423.,800.,3000.),
                        (340.,1000.,1e5),(618.,66554.,1909186.),(2100.,10.,100.)]:
            th.table_enabled=False;a=th.compression(T,p1,p2,Y,.75)
            th.table_enabled=True;b=th.compression(T,p1,p2,Y,.75)
            assert b==pytest.approx(a,rel=1e-6,abs=1e-5)
        assert th.compression(340.,1000.,900.,Y,.75)==0
    finally:th.table_enabled=previous


def test_sampled_property_error_and_table_identity_recorded():
    r=json.loads(Path('investigations/slit_tail/table_validation.json').read_text())
    assert r['points']>=500
    assert r['maximum_relative_work']<1e-6
    assert r['maximum_relative_log_pressure_slope']<1e-6
    assert r['table_sha256']==hashlib.sha256(Path('results/properties/air_heos.npz').read_bytes()).hexdigest()


def test_completed_pressure_replays_preserve_physical_rejections():
    from investigations.model_evidence.archive import historical_check
    root=Path('results/transient/slit_table')
    for name in ('1e-08','2e-09','front_1.3_1e-08'):
        check=historical_check(str(root/name),manifest_path='investigations/slit_tail/table_evidence.json')
        assert not check['qualified']
        r=json.loads((root/name/'summary.json').read_text())
        assert not r['feasible'] and r['operating_payoff_days'] is None
        assert r['audits']['forward_integrations']==1
        assert r['audits']['energy_MJ']<1e-6 and r['audits']['species_kg']<1e-7
        assert r['seconds']<300 and r['audits']['rhs_evaluations']<250000
        assert r['failed']['full_capture']<0 and r['failed']['periodic']<0
    report=json.loads(Path('investigations/slit_tail/table_results.json').read_text())
    assert abs(report['refinement']['net_liquid_kg'])<.001
    assert abs(report['direct_same_tolerance']['net_liquid_kg'])<.0001
    a=report['cases']['2e-09'];b=report['cases']['front_1.3_1e-08']
    assert a['hardware_unchanged'] and not b['hardware_unchanged']
    assert b['dry_kg']>a['dry_kg'] and b['capture_fraction']>a['capture_fraction']
