from dataclasses import replace
import numpy as np
import pytest

from investigations.cryogenic_process.recuperator import (
    Core, Recuperator, rectangular_limits, transport,
)


class ConstantGas:
    """Incompressible constant properties for an independent epsilon–NTU test."""
    def __call__(self, P, T):
        return dict(h=1000*T,cp=1000.,rho=10.,a=1000.,hP=0.,rhoP=0.,rhoT=0.)


def constant_transport(T, mu_factor, k_factor):
    return 2e-5*mu_factor,.04*k_factor


def test_finite_counterflow_recovers_balanced_analytic_ntu():
    c=Core(axial_conduction_factor=0)
    hx=Recuperator(c,gas=ConstantGas(),transport_fn=constant_transport)
    r=hx.solve(2.,hot_K=400.,cold_K=100.,tolerance=1e-7)
    NTU=r['local_UA_W_K']/1000.
    assert r['effectiveness']==pytest.approx(NTU/(1+NTU),rel=1e-8)
    assert abs(r['energy_residual_W'])<1e-9*r['heat_W']
    # Momentum integration independently reduces to the constant-property
    # Darcy formula. The result is not an arbitrary pressure-loss fraction.
    expected=hx.local(1e6,300)['friction']*2
    assert r['pressure_drops_Pa']==pytest.approx([expected,expected],rel=1e-10)


def test_axial_conduction_hurts_recovery_and_parallel_scaling_conserves():
    hx=Recuperator()
    r=hx.solve(5.,tolerance=2e-7)
    ideal=Recuperator(replace(hx.core,axial_conduction_factor=0)).solve(5.,tolerance=2e-7)
    double=Recuperator(flow_kg_s=2.).solve(5.,tolerance=2e-7)
    assert r['effectiveness']<ideal['effectiveness']
    assert r['axial_W_max']>0 and 0<r['fin_efficiency_min']<1
    assert abs(r['energy_residual_W'])<1e-4
    assert r['domain_pass'] and r['loss_budget_pass']
    for k in ('heat_W','core_metal_kg','core_m3','neon_inventory_kg'):
        assert double[k]==pytest.approx(2*r[k],rel=1e-9)
    for k in ('pressure_drops_Pa','hot_K','cold_K','wall_K'):
        assert double[k]==pytest.approx(r[k],rel=1e-9)


def test_real_neon_bvp_refines_and_sizes_finite_metal():
    hx=Recuperator()
    r=hx.size()
    fine=hx.solve(r['length_m'],tolerance=2e-7,samples=401)
    assert r['effectiveness']==pytest.approx(.98,abs=2e-8)
    assert fine['heat_W']==pytest.approx(r['heat_W'],rel=2e-6)
    assert fine['pressure_drops_Pa']==pytest.approx(r['pressure_drops_Pa'],rel=2e-6)
    assert r['core_metal_kg']==pytest.approx(r['metal_m3']*2700,rel=1e-12)
    assert r['core_m3']==pytest.approx(r['metal_m3']+2*r['free_area_m2_each_side']*r['length_m'])
    assert min(r['hot_K'])>70 and min(r['cold_K'])>70
    assert r['min_local_pinch_K']>0


def test_transport_and_geometry_reject_invalid_domains():
    assert transport(400)==pytest.approx((38.70e-6,.06002))
    assert rectangular_limits(0)==pytest.approx((7.541,96.))
    # Polynomial fit agrees with the independent square-duct eigenvalue to
    # approximately 0.1%; its rounded coefficients are not an exact solution.
    assert rectangular_limits(1)[0]==pytest.approx(2.976,rel=.001)
    with pytest.raises(ValueError):transport(65)
    with pytest.raises(ValueError):Core(mass_flux_kg_m2_s=0).validate()
    with pytest.raises(ValueError):rectangular_limits(2)
    with pytest.raises(ValueError):Recuperator().size(1.)


def test_high_reynolds_is_reported_as_outside_laminar_domain():
    r=Recuperator(Core(mass_flux_kg_m2_s=25.)).solve(2.)
    assert max(r['Re_range'])>2000
    assert not r['domain_pass']


def test_saved_core_results_preserve_boundary_and_provenance():
    import hashlib,json
    from pathlib import Path
    rows=[]
    for name in ('one_bar','five_bar','high_effectiveness','sensitivity'):
        r=json.loads(Path(f'investigations/cryogenic_process/recuperator_{name}.json').read_text())
        assert not r['qualified'] and not r['primary_model_changed']
        assert r['new_payoff_days'] is None
        for path,sha in r['source_files'].items():
            assert hashlib.sha256(Path(path).read_bytes()).hexdigest()==sha
        assert max(abs(v) for v in r['refinement'].values())<1e-6
        if name!='sensitivity':
            rows.append(r)
            assert all(s['domain_pass'] and s['loss_budget_pass'] for s in r['cases'])
            for key,value in r['totals_per_air_kg_s'].items():
                assert value==pytest.approx(sum(s['per_air_kg_s'][key] for s in r['cases']))
    assert rows[2]['totals_per_air_kg_s']['core_metal_kg']>3.9*rows[1]['totals_per_air_kg_s']['core_metal_kg']
