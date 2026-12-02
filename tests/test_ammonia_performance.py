import json
from pathlib import Path
import numpy as np
import pytest
from investigations.ammonia_fins.run import build
from atmo_scoops.transient.ammonia_fins import FinLoop
from atmo_scoops.transient.thermo import properties,Y
from investigations.pressure_coordinates.column import incident_batch


@pytest.fixture(scope='module')
def source():
    return json.loads(Path('investigations/ammonia_fins/release_selected.json').read_text())


def test_apogee_coordinate_preserves_origin_and_rematches_incident_batch(source):
    args=dict(spec=FinLoop(**source['loop']),allocation=source['allocation'])
    cfg,h,_=build(source['x'],**args)
    same,hs,_=build([*source['x'],2000.],**args)
    assert same==cfg and hs['dry_kg']==h['dry_kg']
    other,ho,_=build([*source['x'],2005.],**args)
    assert other['design']['apogee_km']==2005.
    assert other['design']['perigee_km']!=cfg['design']['perigee_km']
    assert ho['orbit'].period>h['orbit'].period
    assert incident_batch(other)==pytest.approx(incident_batch(cfg),abs=1e-6)
    assert other['design']['plant_stop_s']>cfg['design']['plant_stop_s']
    assert other['design']['solar_area_m2']==cfg['design']['solar_area_m2']
    assert ho['thrust_W']!=h['thrust_W']


def test_exact_thermal_cache_retains_perturbations_and_resets(source):
    cfg,h,c=build(source['x'],FinLoop(**source['loop']),allocation=source['allocation'])
    E=np.array([c.al.energy(320)*g['mass_kg']/1e6 for g in h['geometry']]);state=c.initial_state(E)
    x=state.reshape(4,c.nodes+1)[0].copy()
    for delta in (0.,1e-10,1e-6,.001):
        pert=x.copy();pert[0]+=delta
        cached=c.decode(0,E[1],pert)
        cells=np.r_[pert[:-2],E[1]-sum(pert[:-2])]
        expected=np.interp(cells*1e6/(c.M[0]*c.weights),c.al.h,c.al.T)
        assert np.array_equal(cached[0],expected)
    assert len(c._decode_cache)==4
    assert len(c._emission_cache)<=256


def test_property_cache_is_exact_and_does_not_expose_mutable_arrays():
    p=properties();T=347.8123456789;m=42*Y;U=42*float(Y@p.at(T)[0]-float(Y@p.R)*T)
    for delta in (0.,1e-7,.001,1.):
        expected=float(np.interp((U+delta)/sum(m),p.mixture(tuple(np.round(m/sum(m),12)))[0],p.T))
        assert p.temperature(U+delta,m)==expected
        assert p.temperature(U+delta,m)==expected
    h=p.at(T)[0];saved=h.copy();h[0]=1e99
    assert np.array_equal(p.at(T)[0],saved)
    for enabled in (True,False):
        old=p.table_enabled;p.table_enabled=enabled
        try:
            for pressure in (500.,500.0001):
                direct=p._compression(T,pressure,5000.,Y,.75)
                assert p.compression(T,pressure,5000.,Y,.75)==direct
        finally:p.table_enabled=old
