import hashlib,json
from pathlib import Path
import numpy as np
import pytest
import CoolProp.CoolProp as CP
from investigations.cryogenic_process.product_train import cold_branch,circuit_at,exchanger,phase

@pytest.mark.parametrize('fluid',['Nitrogen','Oxygen','Argon'])
def test_phase_safe_refrigerator_and_counterflow_energy(fluid):
    b=cold_branch(fluid,400.,samples=101);e=exchanger(b,130.,samples=401)
    assert b['nodes']['5']['T_K']==pytest.approx(b['cold_inlet_target_K'],abs=1e-6)
    assert 0<b['COP']<b['carnot_COP']
    assert abs(b['energy_residual_J_kg'])<1e-6
    assert e['min_freezing_margin_K']>=1-1e-6
    assert e['min_pinch_K']>2
    assert e['warm_rejection_J_kg_product']==pytest.approx(e['heat_J_kg_product']+e['electric_J_kg_product'])
    assert e['neon_kg_per_kg_product']*(b['nodes']['6']['h_J_kg']-b['nodes']['5']['h_J_kg'])==pytest.approx(e['heat_J_kg_product'])
    finer=exchanger(b,130.,samples=801)
    assert e['UA_W_K_per_kg_s_product']==pytest.approx(finer['UA_W_K_per_kg_s_product'],rel=1e-4)


def test_temperature_level_partition_preserves_all_sensible_and_latent_heat():
    f='Nitrogen';feed=420.;levels=[(feed,200.),(200.,130.)];total=0.
    for start,end in levels:
        b=circuit_at(400.,end-5,end-2);b.update(species=f,phase=phase(f))
        e=exchanger(b,start,gas_exit_K=end)
        total+=e['heat_J_kg_product']
        assert min(e['product_K'])==pytest.approx(end)
    total+=exchanger(cold_branch(f,400.),130.)['heat_J_kg_product']
    direct=CP.PropsSI('H','P',1e5,'T',feed,f)-CP.PropsSI('H','P',1e5,'Q',0,f)
    assert total==pytest.approx(direct,rel=1e-12)


def test_impossible_argon_freezing_margin_is_rejected():
    with pytest.raises(ValueError,match='phase-safe'):cold_branch('Argon',400.,freeze_margin_K=3.)


def test_retained_product_replay_is_a_load_reconstruction_not_a_new_payoff():
    p=Path('investigations/cryogenic_process/product_replay.json')
    r=json.loads(p.read_text());z=np.load(r['curves'])
    assert hashlib.sha256(Path(r['curves']).read_bytes()).hexdigest()==r['curves_sha256']
    assert not r['qualified'] and not r['primary_model_changed']
    assert abs(r['reconstructed_original_plant_MJ']/r['source_plant_ledger_MJ']-1)<1e-5
    assert r['new_refrigerator_MJ']<r['single_cold_refrigerator_MJ']
    assert r['required_new_plant_MJ']-r['reconstructed_original_plant_MJ']==pytest.approx(r['extra_warm_rejection_MJ'])
    assert r['grid_refinement_relative']<1e-4
    assert np.trapezoid(z['flow_kg_s']*z['level_heat_J_kg'].sum(axis=1)/1e6,z['time_s'])==pytest.approx(r['cold_load_MJ'],rel=1e-12)
    for s in r['stations']:
        for e in s['products']:
            assert e['min_freezing_margin_K']>=1-1e-6 and e['UA_refinement_relative']<1e-4
