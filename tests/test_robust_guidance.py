import pytest
from investigations.robustness.guidance import density_compensating_perigee

def test_column_guidance_restores_integrated_mass_not_arbitrary_pressure():
    nominal=density_compensating_perigee(85.,2000.,1.)
    higher=density_compensating_perigee(85.,2000.,1.02)
    assert nominal['perigee_km']==pytest.approx(85.,abs=1e-7)
    assert higher['offset_m']>0
    assert abs(higher['relative_column_error'])<1e-8
