import numpy as np
import pytest
from investigations.pressure_coordinates.duty_sizing import stage_duties,wall_displacement

def reference():
    return np.array([0.,10.,20.]),np.ones((3,4)),np.tile([100.,200.,400.,800.,1600.],(3,1)),np.full((3,5),400.)

def test_matching_density_and_throughput_keeps_suction_volume():
    times,flow,p,T=reference()
    base,_=stage_duties(times,flow,p,T,1,1)
    larger,factors=stage_duties(times,flow,p,T,2,2)
    assert factors==[2.]*5
    for old,new in zip(base,larger):
        assert new['suction_factor']==1
        assert new['required_suction_m3_s']==old['required_suction_m3_s']
        assert new['head_factor']==pytest.approx(1,rel=.001)
        assert new['compression_MJ']==pytest.approx(2*old['compression_MJ'],rel=.001)

def test_pressure_only_raises_specific_work_without_free_new_mass():
    times,flow,p,T=reference()
    rows,_=stage_duties(times,flow,p,T,1,1.5)
    assert all(r['head_factor']>1 and r['motor_factor']>1 for r in rows)
    assert rows[0]['suction_factor']==1
    assert rows[-1]['suction_factor']<1

def test_wall_displacement_counts_shell_not_structural_margin():
    a=wall_displacement(15,125,1.5,10000)
    b=wall_displacement(15,125,1.5,20000)
    assert b['inward_volume_m3']==pytest.approx(2*a['inward_volume_m3'])
    assert a['inward_volume_m3']>0
    with pytest.raises(ValueError):wall_displacement(15,125,1.5,1e8)
