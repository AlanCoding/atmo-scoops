import pytest
from investigations.propulsion_calibration.ion_budget import point
from investigations.propulsion_calibration.budget import G0
from investigations.propulsion_calibration.ion_sizing import prepare


def test_ion_budget_separates_escaping_chemical_energy_from_retained_losses():
    for atomic in (False,True):
        for isp in (1000.,1811.9845098969965,4000.):
            for other in (.3,.8,1.):
                r=point(isp,other,atomic=atomic)
                assert r['electric_J_kg']==pytest.approx(sum(r[k] for k in ('kinetic_J_kg','chemical_J_kg','retained_J_kg','other_escaping_J_kg')))
                assert r['eta_thruster']<=r['complete_ionization_efficiency_ceiling']
                assert r['retained_J_kg']==pytest.approx(r['electric_J_kg']*(1-r['eta_thruster'])*r['retained_thruster_loss'],abs=1e-7)
                assert r['electrical_J_per_Ns']==pytest.approx(isp*G0/(2*r['eta_thruster']))
                if other==1:assert abs(r['retained_J_kg'])<1e-7
    assert point(1812,1,atomic=True)['eta_thruster']<.6
    assert point(1812,.8,atomic=False)['eta_thruster']>.6


def test_heat_assumption_changes_worksheet_thermal_mass_but_not_impulse():
    r=point(1811.9845098969965,.8,atomic=True)
    _,old,a=prepare(r['eta_thruster'])
    _,new,b=prepare(r['eta_thruster'],retained_loss_fraction=r['retained_thruster_loss'])
    assert new['design']['isp_s']==old['design']['isp_s'] and new['design']['burn_s']==old['design']['burn_s']
    assert new['design']['solar_area_m2']==old['design']['solar_area_m2']
    assert new['design']['warm_store_kg']<old['design']['warm_store_kg']
    assert b['thermal_mass_multiplier']<a['thermal_mass_multiplier']
    with pytest.raises(ValueError):point(1812,1.1)


def test_paper_optimum_has_stationary_payoff_and_does_not_ignore_propellant():
    import json
    from investigations.propulsion_calibration.coupled import SOURCE
    from investigations.propulsion_calibration.ion_worksheet import optimum,evaluate
    source=json.loads(SOURCE.read_text())
    for atomic in (False,True):
        r=optimum(source,atomic=atomic);isp=r['isp_s'];f=r['paper_payoff_days']
        assert isp>r['energy_minimum_isp_s'] and isp>r['positive_product_threshold_isp_s']
        left=evaluate(source,isp-.1,atomic=atomic)['paper_payoff_days']
        right=evaluate(source,isp+.1,atomic=atomic)['paper_payoff_days']
        assert left>f and right>f
        assert abs(right-left)<1e-6
        assert evaluate(source,r['positive_product_threshold_isp_s']*.9,atomic=atomic)['paper_payoff_days'] is None
        assert not r['qualified'] and r['operating_payoff_days'] is None


def test_invalid_composition_and_run_failure_are_explicit(tmp_path,monkeypatch):
    import json,signal,sys
    from investigations.propulsion_calibration import ion_run
    with pytest.raises(ValueError):point(1812,mass_fractions=(float('nan'),.2,.8))
    with pytest.raises(ValueError):point(1812,mass_fractions=(.8,.2))
    previous=signal.getsignal(signal.SIGALRM)
    def fail(*args,**kwargs):raise RuntimeError('deliberate integration failure')
    monkeypatch.setattr(ion_run,'simulate',fail)
    monkeypatch.setattr(sys,'argv',['ion_run','--path','atomic','--output',str(tmp_path)])
    with pytest.raises(SystemExit) as err:ion_run.main()
    assert err.value.code==1
    report=json.loads((tmp_path/'summary.json').read_text())
    assert 'deliberate integration failure' in report['error']
    assert not report['qualified'] and report['operating_payoff_days'] is None
    assert signal.getsignal(signal.SIGALRM)==previous


def test_new_sizing_keeps_original_efficiency_study_unchanged():
    from investigations.propulsion_calibration.coupled import prepare as original
    for eta in (.4,.6):
        assert prepare(eta)==original(eta)
