import pytest
from investigations.reacting_inlet.equilibrium import state,ratio_for_temperature

def test_stagnation_and_mixing_conserve_elements_and_enthalpy():
    a=state(7873.2,420);b=state(7873.2,420,mix_kg_per_kg=15)
    for row in (a,b):
        assert abs(row['enthalpy_error_J_kg'])<.1
        assert row['element_error']<1e-9
    assert a['oxygen_in_atomic_forms_fraction']>.99
    assert b['equilibrium_hot_K']<a['equilibrium_hot_K']
    assert b['oxygen_in_atomic_forms_fraction']<.01

def test_target_mixing_ratio_is_an_energy_solution_not_molecule_guess():
    q=ratio_for_temperature(7873.2,420,1000)
    assert 20<q<30
    r=state(7873.2,420,mix_kg_per_kg=q)
    assert r['equilibrium_hot_K']==pytest.approx(1000,abs=1e-4)
    with pytest.raises(ValueError):state(7873.2,420,mix_kg_per_kg=-1)
