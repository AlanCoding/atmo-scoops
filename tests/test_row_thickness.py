import json
from pathlib import Path
from copy import deepcopy
import numpy as np
import pytest
from atmo_scoops.transient.plates import geometry,diagnostics
from investigations.row_thickness.calculate import Experiment
from investigations.row_thickness.search import values


def test_fixed_pitch_redistribution_preserves_metal_and_area():
    ex=Experiment.__new__(Experiment)
    ex.bank=geometry(50.,4.,.0015,.0285,3210.)
    ex.bank['row_count']=4
    old=ex.rows([.0015]*4,1.)
    new=ex.rows([.0048,.0008,.0002,.0002],1.)
    for key in ('mass_kg','solid_m3','wetted_m2','envelope_m3'):
        assert sum(r[key] for r in new)==pytest.approx(sum(r[key] for r in old))
    for a,b in zip(old,new):
        pa=diagnostics(1.,100.,500.,.001,a)['drop_Pa']
        pb=diagnostics(1.,100.,500.,.001,b)['drop_Pa']
        assert pb/pa==pytest.approx((a['gap_m']/b['gap_m'])**3)


def test_row_allocation_is_time_resolved_and_has_no_duplicate_heat():
    r=json.loads(Path('investigations/row_thickness/results.json').read_text())
    a=r['balanced_hot_rows'];b=r['time_refinement']
    assert a['bank_mass_kg']==pytest.approx(r['reduced_uniform']['bank_mass_kg'])
    assert max(a['peak_K'])<1000
    assert max(abs(np.array(a['peak_K'])-b['peak_K']))<.05
    assert sum(a['absorbed_MJ'])==pytest.approx(a['total_absorbed_MJ'])
    assert a['total_absorbed_MJ']<=r['current_uniform']['total_absorbed_MJ']*1.001


def test_bulk_search_keeps_material_and_capture_constraints():
    r=json.loads(Path('investigations/starship_length/selected.json').read_text())
    baseline=values(r)
    no_front=deepcopy(r);no_front['front_row']['thermal_feasible']=False
    no_front['feasible']=False;no_front['cycle_feasible']=True
    assert np.array_equal(values(no_front),baseline)
    bad=deepcopy(r);bad['margins']['material_K']=-100.;bad['margins']['full_capture']=-.1
    assert min(values(bad)[4:])<0


def test_selected_candidate_grading_retains_inventory_and_meets_cap():
    r=json.loads(Path('investigations/row_thickness/candidate.json').read_text())
    original=r['uniform'];graded=r['graded_950']
    assert max(graded['peak_K'])<950.1
    assert graded['bank_mass_kg']==pytest.approx(original['bank_mass_kg'])
    assert sum(graded['thickness_mm'])==pytest.approx(sum(original['thickness_mm']))
    assert graded['first_row_cooldown_s']<3600
    assert graded['viscous_bank_ratio']<1.001
