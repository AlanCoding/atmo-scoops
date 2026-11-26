import hashlib
import json
from pathlib import Path

import numpy as np
import pytest

from investigations.cryogenic_process.storage import saturated,tanks,history,repeat_history


def test_boiling_inventory_matches_measured_vapor_volume_correction():
    # Shu/Fast/Hart FN-423 p.3 report a 1.0058 evaporation/vent correction.
    # Their nitrogen experiment was near atmospheric pressure; the independent
    # HEOS saturation-density ratio recovers that small finite-ullage effect.
    n=saturated('Nitrogen',101325.)
    assert 1/(1-n['density_ratio'])==pytest.approx(1.0058,rel=2e-4)
    t=np.array([0.,100.,200.]);B=np.array([0.,5.,10.])
    rows=tanks(10.,batches=1)
    vent=history(t,B,rows,mode='passive_vent',heat_flux_W_m2=0,support_heat_W=0)
    assert vent['vent_kg']>0  # displacement alone, with no parasitic heat
    assert vent['export_kg']+vent['vent_kg']==pytest.approx(10.,abs=1e-12)


def test_no_vent_fill_pays_for_condensation_and_restores_the_preload():
    t=np.linspace(0,1000,21);B=np.maximum(t-200,0)*.1
    rows=tanks(80.,batches=1)
    r=history(t,B,rows,heat_flux_W_m2=0,support_heat_W=0)
    assert r['export_kg']==pytest.approx(80.)
    assert r['vent_kg']==0 and r['refrigerator_J']>0
    assert r['cold_heat_J']==pytest.approx(r['export_makeup_heat_J'])
    # Some initial vapor condenses during filling, so temporary liquid growth
    # exceeds production. It is not counted as exported new product.
    growth=sum(s['liquid_before_export_kg']-s['initial_liquid_kg'] for s in r['tanks'])
    assert growth>r['export_kg']
    assert r['max_mass_residual_kg']<1e-12
    assert r['max_energy_residual_J']<1e-6
    assert abs(r['closed_mass_residual_kg'])<1e-12
    assert abs(r['closed_energy_residual_J'])<1e-6


def test_heat_rejection_inventory_and_modular_geometry():
    t,B=repeat_history([-100.,0.,200.],[0.,5.,10.],5)
    assert t[-1]==1500 and B[-1]==50 and np.all(np.diff(t)>0)
    rows=tanks(10.,batches=5,module_diameter_m=.3)
    for s in rows:
        assert s['module_inner_diameter_m']<=.3*(1+1e-12)
        assert s['volume_m3']==pytest.approx(s['modules']*np.pi*s['module_inner_diameter_m']**3/6)
    for mode in ('passive_vent','heat_only','zero_vent'):
        r=history(t,B,rows,mode=mode,heat_flux_W_m2=5.,support_heat_W=1.)
        assert r['input_kg']==pytest.approx(r['export_kg']+r['vent_kg'])
        assert r['warm_rejection_J']==pytest.approx(r['cold_heat_J']+r['refrigerator_J'])
        assert r['max_energy_residual_J']<1e-6
        assert abs(r['closed_energy_residual_J'])<1e-6
    with pytest.raises(ValueError):
        history(t,B,rows,mode='passive_vent',support_heat_W=1e6)
    with pytest.raises(ValueError):
        history(t,B*2,rows)
    with pytest.raises(ValueError):
        repeat_history([0,1,2],[0,2,1],2)


def test_heat_only_cooling_still_loses_displaced_vapor():
    t=np.array([0.,1000.]);B=np.array([0.,100.]);rows=tanks(100.,batches=1)
    a=history(t,B,rows,mode='heat_only',support_heat_W=0,heat_flux_W_m2=.5)
    b=history(t,B,rows,mode='heat_only',support_heat_W=0,heat_flux_W_m2=5)
    assert a['export_kg']==pytest.approx(b['export_kg']) and a['vent_kg']>0
    assert b['refrigerator_J']==pytest.approx(10*a['refrigerator_J'])
    with pytest.raises(ValueError):
        history(t,B,rows,refrigerator_COP=(float('nan'),.1,.1))


def test_saved_storage_evidence_conserves_each_species_and_energy():
    r=json.loads(Path('investigations/cryogenic_process/storage_results.json').read_text())
    assert not r['qualified'] and not r['primary_model_changed'] and r['new_payoff_days'] is None
    assert r['total_tank_internal_m3']>r['reference_tank_internal_m3']
    for path,sha in {**r['sources'],**r['code_sha256']}.items():
        assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==sha
    assert hashlib.sha256(Path(r['curves']).read_bytes()).hexdigest()==r['curves_sha256']
    z=np.load(r['curves'])
    for case in r['cases']:
        assert case['max_mass_residual_kg']<1e-8
        assert case['max_energy_residual_J']<1e-3
        assert abs(case['closed_energy_residual_J'])<1e-3
        for s in case['tanks']:
            assert s['input_kg']==pytest.approx(s['export_kg']+s['vent_kg'],abs=1e-9)
        label=f"{case['mode']}_{case['heat_flux_W_m2']:g}"
        assert z[label+'_cumulative_vent_kg'][-1].sum()==pytest.approx(case['vent_kg'])
        assert z[label+'_cumulative_refrigeration_J'][-1].sum()==pytest.approx(case['refrigerator_J'])
