import hashlib
import json
from pathlib import Path
import numpy as np
import pytest
from investigations.reacting_inlet.kinetics import hot_state
from investigations.reacting_inlet.mixing import prepare, react


def test_mixing_counts_recycled_inventory_without_destroying_atomic_oxygen():
    hot=hot_state()
    for ratio in (0.,2.,10.,15.):
        p=prepare(hot,ratio)
        assert p['initial']['Y'][4]*(1+ratio)==pytest.approx(hot['Y'][4],rel=1e-12)
        assert p['new_product_kg_if_lossless']==1
        assert p['element_error']<1e-14
        assert abs(p['mixing_enthalpy_error_J_per_new_kg'])<.01
    assert prepare(hot,0.)['initial']['T_K']==pytest.approx(hot['T_K'],rel=1e-10)


def test_same_energy_different_chemistry_has_same_equilibrium_and_recovery_heat():
    hot=hot_state();recovery=[]
    for ratio in (2.,10.,15.,30.):
        post=prepare(hot,ratio)
        pre=prepare(hot,ratio,history='before_dissociation')
        assert post['equilibrium']['T_K']==pytest.approx(pre['equilibrium']['T_K'],abs=1e-6)
        assert abs(pre['equilibrium']['enthalpy_error_J_per_new_kg'])<.01
        recovery.append(post['gas_enthalpy_drop_to_recover_all_liquids_J_per_new_kg'])
        assert pre['new_product_kg_if_lossless']==1
    # Recycled LN2 starts and ends at the same enthalpy; thermal duty is not
    # multiplied by total gas mass without accounting for that initial coolant.
    assert max(recovery)-min(recovery)<1e-6
    assert recovery[0]>31e6


def test_low_frozen_temperature_is_a_model_domain_failure_not_a_negative_temperature():
    hot=hot_state();p=prepare(hot,30.)
    assert p['initial'] is None and p['equilibrium']['T_K']>800
    assert p['target_h_J_kg']<p['frozen_200K_enthalpy_J_kg']
    with pytest.raises(ValueError):react(p)
    for r in (-1.,float('nan'),float('inf')):
        with pytest.raises(ValueError):prepare(hot,r)


def test_saved_reaction_conservation_and_tighter_replay():
    report=json.loads(Path('investigations/reacting_inlet/mixing_evidence/results.json').read_text())
    rows={r['label']:r for r in report['cases']}
    assert not report['qualified'] and not report['primary_model_changed']
    for name,sha in report['source_sha256'].items():
        assert hashlib.sha256(Path(name).read_bytes()).hexdigest()==sha
    for row in rows.values():
        if 'reaction' not in row:continue
        r=row['reaction'];p=row['preparation'];z=np.load(r['curve'])
        assert hashlib.sha256(Path(r['curve']).read_bytes()).hexdigest()==r['curve_sha256']
        assert r['max_enthalpy_error_J_per_new_kg']<1.
        assert r['max_element_error']<1e-9 and r['max_mass_fraction_sum_error']<1e-9
        assert r['min_mass_fraction']>=-1e-11
        assert r['finite_reaction_heat_removed_MJ_kg']==0
        assert abs(r['instantaneous_quench_MJ_kg'])<1e-10
        assert np.allclose(z['pressure_Pa'],p['pressure_Pa'],rtol=1e-12)
        assert np.min(z['temperature_K'])>=200 and np.max(z['temperature_K'])<=20000
    a,b=[rows['after_dissociation_r15_p1_tol'+t]['reaction'] for t in ('1e-09','1e-11')]
    assert a['oxygen_half_time_s']==pytest.approx(b['oxygen_half_time_s'],rel=1e-6)
    assert a['final_T_K']==pytest.approx(b['final_T_K'],abs=2e-6)
    assert a['final_atomic_O_fraction']>100*rows['before_dissociation_r15_p1_tol1e-09']['reaction']['final_atomic_O_fraction']
