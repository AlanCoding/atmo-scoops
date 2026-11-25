import hashlib,json,math
from pathlib import Path
import numpy as np
import pytest
import cantera as ct
from investigations.reacting_inlet.kinetics import mixture,RATES


def test_forward_rate_units_and_atomic_third_body_are_explicit():
    g=mixture();g.TPX=6000.,400.,{'N2':.7,'N':.3}
    c=g.concentrations;mol_cm3=c/1000.  # kmol/m³ -> mol/cm³
    A,b,theta=RATES[0][1:4]
    rate_cgs=A*6000**b*math.exp(-theta/6000)*mol_cm3[0]*(mol_cm3[0]+30/7*mol_cm3[3])
    expected=rate_cgs*1000.  # mol/cm³/s -> kmol/m³/s
    assert g.forward_rates_of_progress[0]==pytest.approx(expected,rel=1e-12)
    assert g.reaction(4).rate.pre_exponential_factor==8.4e9
    assert g.reaction(1).rate.activation_energy/ct.gas_constant==59500.


def test_reversible_mechanism_conserves_elements_and_matches_thermodynamic_equilibrium():
    g=mixture();stoich=g.product_stoich_coeffs-g.reactant_stoich_coeffs
    atoms=np.array([[g.n_atoms(s,e) for s in g.species_names] for e in ('N','O')])
    assert np.all(atoms@stoich==0)
    g.TPY=5000.,400.,{'N2':.755,'O2':.232};g.equilibrate('TP',rtol=1e-12)
    scale=np.maximum(g.forward_rates_of_progress,g.reverse_rates_of_progress)
    assert max(abs(g.net_rates_of_progress)/np.maximum(scale,1e-100))<1e-7


def test_retained_batch_energy_and_tighter_kinetic_replay():
    report=json.loads(Path('investigations/reacting_inlet/kinetics_results.json').read_text())
    rows={r['label']:r for r in report['cases']}
    for r in rows.values():
        assert hashlib.sha256(Path(r['curve']).read_bytes()).hexdigest()==r['curve_sha256']
        assert r['max_energy_residual_J_kg']<.01
        assert r['max_element_error']<1e-10
        assert r['max_mass_fraction_sum_error']<1e-10
        assert r['min_mass_fraction']>=-1e-12
        assert not report['qualified'] and not report['primary_model_changed']
    a,b=[rows['T1000_rho1_isothermal_'+t] for t in ('1e-09','1e-11')]
    assert a['oxygen_half_time_s']==pytest.approx(b['oxygen_half_time_s'],rel=1e-6)
    assert a['finite_reaction_heat_removed_MJ_kg']>23
    hot=rows['T1000_rho1_adiabatic_1e-11']
    assert hot['final_T_K']==pytest.approx(hot['equilibrium']['T_K'],abs=1e-5)
    assert hot['final_T_K']>5000 and hot['finite_reaction_heat_removed_MJ_kg']==0


def test_constant_pressure_bath_accounts_for_contraction_and_enthalpy():
    report=json.loads(Path('investigations/reacting_inlet/kinetics_results.json').read_text())
    rows={r['label']:r for r in report['cases']}
    a,b=[rows['T1000_held_pressure_isothermal_'+t] for t in ('1e-09','1e-11')]
    z=np.load(a['curve'])
    assert np.allclose(z['pressure_Pa'],a['constant_pressure_Pa'],rtol=1e-12)
    assert a['final_specific_volume_m3_kg']<.56*a['initial_specific_volume_m3_kg']
    assert a['oxygen_half_time_s']==pytest.approx(b['oxygen_half_time_s'],rel=1e-6)
    assert a['max_energy_residual_J_kg']<1e-5
    assert a['finite_reaction_heat_removed_MJ_kg']>23
