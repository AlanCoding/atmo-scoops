import numpy as np
import pytest
import CoolProp.CoolProp as CP
from investigations.cryogenic_process.pressure_train import evaluate,product_phase,product_booster,Y
from investigations.cryogenic_process.product_sensitivity import evaluate as old_evaluate


def test_one_bar_retains_the_existing_process_boundary():
    a=evaluate(samples=51);b=old_evaluate()
    assert a['booster_J_kg']==0
    assert a['flash_fraction_without_subcooling']==0
    assert a['independent_circuit_count']==5
    # Same endpoint/levels; the argon cold face now uses the actual melting
    # pressure rather than its triple temperature (7.6 mK difference at 1 bar).
    assert b['electric_J_kg_air']<a['refrigerator_J_kg']<1.01*b['electric_J_kg_air']
    assert a['heat_removed_J_kg']==pytest.approx(b['cold_heat_J_kg_air'],rel=1e-12)
    ar=a['products'][2]
    assert ar['phase']['melting_K']-ar['phase']['triple_K']==pytest.approx(.00760633,abs=1e-7)


@pytest.mark.parametrize('p',[2e5,3e5,5e5])
def test_higher_pressure_keeps_all_product_and_pays_for_its_endpoint(p):
    r=evaluate(p,samples=51)
    assert r['independent_circuit_count']==8 and r['booster_J_kg']>0
    assert 0<r['flash_fraction_without_subcooling']<.2
    assert abs(r['energy_residual_J_kg'])<1e-9*r['warm_rejection_J_kg']
    assert r['processing_J_kg_excluding_separator']>r['reversible_J_kg']
    for product in r['products']:
        f=product['fluid'];ph=product['phase'];stages=product['stages'];b=product['booster']
        assert stages[-1]['level']=='liquid_subcool'
        hfinal=CP.PropsSI('H','P',1e5,'Q',0,f)
        assert stages[-1]['product_out_h_J_kg']==pytest.approx(hfinal,abs=1e-8)
        assert product['subcooled_K']<ph['T_K']
        assert product['throttle_entropy_J_kg_K']>=-1e-8
        assert b['electric_J_kg']>=b['reversible_isothermal_J_kg']
        for upstream,downstream in zip(stages,stages[1:]):
            assert upstream['product_out_h_J_kg']==pytest.approx(downstream['product_in_h_J_kg'],abs=1e-8)
        for s in stages:
            assert s['min_pinch_K']>=2-1e-6 and s['min_freezing_margin_K']>=1-1e-6
            # HEOS H/P and S/P round trips have finite precision. Check the
            # actual loop rejection, not a constructed Q+W identity.
            assert abs(s['energy_residual_J_kg'])<1e-9*s['warm_rejection_J_kg']
        # Overall first law from fixed feed to fixed delivered liquid.
        assert product['warm_rejection_J_kg']==pytest.approx(b['inlet_h_J_kg']-hfinal+product['electric_J_kg'],rel=1e-9)


def test_pressure_trade_does_not_move_the_reversible_endpoint():
    a=evaluate(1e5,samples=31);b=evaluate(5e5,samples=31)
    assert a['reversible_J_kg']==pytest.approx(b['reversible_J_kg'],rel=1e-13)
    assert b['refrigerator_J_kg']<a['refrigerator_J_kg']
    assert b['product_UA_W_K_per_air_kg_s']>a['product_UA_W_K_per_air_kg_s']


def test_product_pressure_ua_refinement_and_invalid_boundaries():
    a=evaluate(3e5,samples=201);b=evaluate(3e5,samples=401)
    for key in ('product_UA_W_K_per_air_kg_s','recuperator_UA_W_K_per_air_kg_s'):
        assert a[key]==pytest.approx(b[key],rel=1e-4)
    assert a['refrigerator_J_kg']==pytest.approx(b['refrigerator_J_kg'],rel=1e-12)
    with pytest.raises(ValueError):evaluate(9e5)
    with pytest.raises(ValueError):product_phase('Water',3e5)
    with pytest.raises(ValueError):product_booster('Nitrogen',3e5,400.,eta=0.)


def test_saved_pressure_reconstruction_is_not_a_new_cycle_or_free_flash_credit():
    import hashlib,json
    from pathlib import Path
    r=json.loads(Path('investigations/cryogenic_process/pressure_results.json').read_text())
    assert not r['qualified'] and not r['primary_model_changed']
    for path,sha in r['source_files'].items():
        assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==sha
    assert hashlib.sha256(Path(r['curves']).read_bytes()).hexdigest()==r['curves_sha256']
    for v in r['UA_refinement']:
        assert abs(v['product_UA_relative'])<1e-4 and abs(v['recuperator_UA_relative'])<1e-4
    curves=np.load(r['curves']);t=curves['time_s']
    for case in r['saved_coast']:
        p=int(case['pressure_Pa']);power=curves[f'plant_{p}_MW']
        assert np.trapezoid(power,t)==pytest.approx(case['required_plant_MJ'],rel=1e-12)
        assert case['new_peak_refrigerator_MW']>r['source_refrigerator_rating_MW']
        assert case['interpolation_refinement_relative']<1e-4
        assert case['extra_warm_rejection_MJ']>0
    assert r['saved_coast'][2]['required_plant_MJ']<r['saved_coast'][0]['required_plant_MJ']
    assert r['maximum_energy_residual_J_kg']<.01
