from dataclasses import replace
import numpy as np
import pytest
from scipy.integrate import solve_ivp
from atmo_scoops.transient.warm_store import WaterAccumulator,AccumulatorSpec,GenericStore,model
from atmo_scoops.transient.inputs import read_config
from atmo_scoops.transient.hardware import compile_hardware


@pytest.fixture(scope='module')
def store():return WaterAccumulator(1000.)


def test_accumulator_real_volume_energy_and_inversion(store):
    a=store.exact(340.);b=store.exact(450.)
    assert a['pressure_Pa']==pytest.approx(1e6,rel=1e-10)
    assert b['pressure_Pa']>a['pressure_Pa']>b['saturation_Pa']
    assert b['water_m3']>a['water_m3'] and b['gas_m3']<a['gas_m3']
    assert abs(b['volume_residual_m3'])<1e-9
    for T in np.linspace(278.1,499.9,51):
        exact=store.exact(T)
        assert store.temperature(exact['energy_J'])==pytest.approx(T,abs=2e-6)
        assert store.pressure(T)==pytest.approx(exact['pressure_Pa'],rel=2e-7)
    with pytest.raises(ValueError):store.energy(270.)
    with pytest.raises(ValueError):store.temperature(store.energy_grid[-1]*1.01)


def test_lame_shell_stress_scaling_and_module_package(store):
    a,b=store.inner_radius,store.outer_radius;s=store.spec
    inner_vm=1.5*s.rated_Pa*b**3/(b**3-a**3)
    assert inner_vm==pytest.approx(s.shell_allowable_Pa,rel=1e-12)
    larger=WaterAccumulator(2000.,replace(s,modules=128,table_points=3))
    for key in ('mass_kg','internal_m3','package_m3','shell_kg'):
        assert larger.hardware()[key]==pytest.approx(2*store.hardware()[key])
    assert larger.outer_radius==pytest.approx(b)
    assert store.package_volume>s.modules*4*np.pi*b**3/3
    assert store.hardware()['mass_kg']>store.mass+store.shell_mass+store.gas_mass


def test_energy_state_conserves_heat_not_constant_pressure_enthalpy(store):
    U0=store.energy(340.);power=1e5
    sol=solve_ivp(lambda t,y:[power],(0,1000),[U0],rtol=1e-10,atol=1e-4)
    assert sol.y[0,-1]-U0==pytest.approx(1e8,rel=1e-12)
    end=store.exact(store.temperature(sol.y[0,-1]))
    assert end['energy_J']-U0==pytest.approx(1e8,rel=1e-8)
    # Storing extra water changes both energy and structure, never atmospheric product.
    assert end['pressure_Pa']<store.spec.rated_Pa


def test_generic_default_preserves_original_mass_volume_and_state():
    import json
    from pathlib import Path
    source=json.loads(Path('investigations/propulsion_calibration/coupled_basis.json').read_text())
    d,c=read_config(source['inputs']);h=compile_hardware(d,c);w=model(d,c)
    assert isinstance(w,GenericStore)
    assert h['dry_kg']==pytest.approx(source['dry_kg'],rel=1e-12)
    assert h['packages_m3']['warm_store']==d.warm_store_kg/800
    assert w.temperature(w.energy(340.))==340.
    d=replace(d,warm_store_kg=d.warm_store_kg/2);c=replace(c,warm_store_model='water_accumulator')
    hw=compile_hardware(d,c)
    assert hw['masses_kg']['warm_store']==hw['warm_store']['mass_kg']
    assert hw['packages_m3']['warm_store']==hw['warm_store']['package_m3']
    assert hw['geometry'][-1]['gas_m3']<h['geometry'][-1]['gas_m3']
    assert hw['warm_store']['nitrogen_kg']>0


def test_invalid_fluid_states_and_shell_ratings_rejected():
    with pytest.raises(ValueError):WaterAccumulator(1000.,AccumulatorSpec(initial_Pa=1000.))
    with pytest.raises(ValueError):WaterAccumulator(1000.,AccumulatorSpec(rated_Pa=1e8))
    with pytest.raises(ValueError):read_config({'capabilities':{'warm_store_model':'free cooling'}})
    with pytest.raises(ValueError):read_config({'capabilities':{'warm_store_model':'water_accumulator'},'design':{'warm_initial_K':270.}})


def test_worksheet_uses_real_stored_energy_without_breaking_archived_generic():
    from investigations.design_worksheet.worksheet import warm_capacity_MWh
    from dataclasses import replace
    d,c=read_config({});c=replace(c,warm_store_model='water_accumulator');w=model(d,c)
    assert warm_capacity_MWh(d,c)==pytest.approx((w.energy(d.warm_max_K)-w.energy(d.warm_initial_K))/3.6e9)
    assert warm_capacity_MWh(d,c)!=pytest.approx(d.warm_store_kg*2000*(d.warm_max_K-d.warm_initial_K)/3.6e9)


def test_coupled_water_evidence_preserves_unclosed_case_and_refinement():
    import json
    from pathlib import Path
    from investigations.model_evidence.archive import historical_check
    root=Path('results/transient/water_store');names=('nominal','tighter','smaller','smaller_probe','smaller_restored','smaller_refined')
    for name in names:
        report=historical_check(str(root/name),manifest_path='investigations/thermal_recovery/water_evidence.json')
        assert not report['qualified']
    rows=[json.loads((root/n/'summary.json').read_text()) for n in names]
    assert not rows[2]['feasible'] and rows[2]['failed']['periodic']<0
    for r in (rows[0],rows[1],rows[4],rows[5]):
        assert r['feasible'] and r['capture_fraction']>.999
        assert r['audits']['forward_integrations']==1 and r['audits']['energy_MJ']<1e-6
        assert r['peak_warm_Pa']<3e6 and r['peak_warm_K']<450
    assert abs(rows[0]['operating_payoff_days']-rows[1]['operating_payoff_days'])<.001
    assert abs(rows[4]['operating_payoff_days']-rows[5]['operating_payoff_days'])<.001
    q=json.loads((root/'restoration.json').read_text())
    assert q['reserve_delta_kg']==pytest.approx(-q['residual_kg']/q['derivative_kg_per_kg'])
    assert max(abs(x) for x in rows[-1]['closure']['gas_reserve_species_kg'])<.001
