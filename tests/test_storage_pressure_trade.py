"""Inventory and packing checks for the isolated pressure trade."""
import pytest
from investigations.storage_v1_0_3.pressure_trade import Trade


@pytest.fixture(scope='module')
def trade():return Trade()


def test_pressure_changes_volume_not_delivered_inventory(trade):
    for p in [10,40,75,150]:
        c=trade.case(p)
        rho=trade.air.state(p*1e5,340.)['rho_kg_m3']
        useful=rho*c['internal_m3']-c['heel_tonnes']*1000
        assert useful==pytest.approx(trade.working_kg)
        assert c['rated_bar']==pytest.approx(1.1*c['warm_pressure_bar'])


def test_more_rails_fit_without_claiming_free_shell_mass(trade):
    a=trade.case(40,15);b=trade.case(40,30)
    assert a['internal_m3']==b['internal_m3']
    assert b['bank_length_m']<a['bank_length_m']
    assert b['shell_tonnes']>a['shell_tonnes'] # extra endcaps
    assert not a['static_layout_fits'] and b['static_layout_fits']
    assert b['neighbor_clearance_m']>=.05
    assert b['equipment_utilization']<.8


def test_original_rounding_reproduces_215_tonnes(trade):
    p=trade.ref['shared_bank']['final_nominal_bar']
    c=trade.case(p,rounded_rating=True)
    assert c['shell_tonnes']*1000==pytest.approx(trade.ref['shared_bank']['shell_only_kg'])
    assert c['shell_tonnes']>trade.case(p)['shell_tonnes']


def test_very_high_pressure_does_not_automatically_fit(trade):
    assert not trade.case(300,30)['static_layout_fits']
