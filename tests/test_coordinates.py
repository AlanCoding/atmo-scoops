import numpy as np
import pytest
from atmo_scoops.transient.coordinates import Coordinates,GROUPS
from atmo_scoops.transient.thermo import Y


def state():
    y=np.arange(66,dtype=float)
    for i in GROUPS:y[i:i+3]=(i+1)*Y
    return y


def test_linear_air_basis_preserves_states_energies_ledgers_and_fluxes():
    y=state();c=Coordinates('fixed_air',y,Y,0)
    np.testing.assert_allclose(c.expand(c.pack(y)),y,atol=1e-14,rtol=1e-14)
    np.testing.assert_allclose(c.C@c.E,np.eye(52),atol=1e-15)
    assert c.physical_size==26
    np.testing.assert_allclose(c.expand(c.derivative(y)),y,atol=1e-14,rtol=1e-14)
    # Dense-output matrices use the same mapping, including all ledgers.
    np.testing.assert_allclose(c.expand(c.pack(np.column_stack([y,2*y]))),np.column_stack([y,2*y]))


def test_composition_change_or_mixing_is_rejected_not_hidden():
    y=state()
    with pytest.raises(ValueError,match='zero mixing'):Coordinates('fixed_air',y,Y,.01)
    with pytest.raises(ValueError,match='nominal inlet'):Coordinates('fixed_air',y,[.75,.237,.013],0)
    y[0]+=.001
    with pytest.raises(ValueError,match='Initial inventories'):Coordinates('fixed_air',y,Y,0)
    c=Coordinates('fixed_air',state(),Y,0)
    with pytest.raises(ValueError,match='physical source'):c.derivative(y)


def test_full_mode_does_not_change_or_restrict_species():
    y=np.arange(66,dtype=float);c=Coordinates('full',y,[1,0,0],5)
    assert c.pack(y) is y and c.expand(y) is y and c.derivative(y) is y
    assert c.physical_size==40


def test_fixed_composition_checkpoint_keeps_pressure_failure_explicit():
    from investigations.model_evidence.archive import historical_check
    r=historical_check('results/transient/fixed_composition',manifest_path='investigations/fixed_composition/evidence.json')
    assert r['nominal_and_tighter_feasible']
    assert r['integrated_physical_coordinates']==26
    assert 'pressure-unresolved' in r['status']
