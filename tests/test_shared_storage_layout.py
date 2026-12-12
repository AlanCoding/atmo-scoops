"""Five-day inventory and physical-envelope regression, independent of optimizer."""
import pytest
from investigations.storage_v1_0_3.shared_layout import calculate, capsule_volume


@pytest.fixture(scope='module')
def layout():
    return calculate()


def test_delivery_is_days_not_passes_and_does_not_double_count_propellant(layout):
    r=layout;b=r['shared_bank']
    assert r['delivery_passes']==73
    assert r['actual_delivery_days']>=5
    assert r['actual_delivery_days']-r['period_s']/86400<5
    assert r['product_export_kg']==pytest.approx(73*r['product_per_pass_kg'])
    assert b['maximum_inventory_kg']-r['product_export_kg']==pytest.approx(b['handoff_remaining_kg'])
    assert r['ledger'][0]['after_burn_kg']==pytest.approx(b['heel_kg'])
    assert b['mass_balance_error_kg']==pytest.approx(0,abs=1e-8)


def test_pressure_rating_and_separate_low_pressure_manifold(layout):
    b=layout['shared_bank']
    assert b['rated_bar']>=1.1*b['maximum_warm_bar']
    assert b['maximum_warm_bar']>b['final_nominal_bar']>b['post_handoff_nominal_bar']>2
    assert layout['receiver']['inventory_screen_pressure_kPa']<layout['receiver']['inherited_rating_kPa']
    ri=.3;ro=b['outer_diameter_m']/2
    stress=1.5*b['rated_bar']*1e5*(ro**2+ri**2)/(ro**2-ri**2)
    assert stress==pytest.approx(150e6)


def test_capsules_and_package_envelopes_have_room(layout):
    assert capsule_volume(2,2)==pytest.approx(4/3*3.141592653589793)
    p=layout['packing']
    assert p['utilization']<.8
    assert p['box_outer_radius_m']<p['bore_radius_m']
    assert p['main_shell_envelope_radius_m']+p['hp_radial_envelope_m']<p['bore_radius_m']
