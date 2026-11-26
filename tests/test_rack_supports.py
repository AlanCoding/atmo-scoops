import math
import numpy as np
import pytest
from investigations.rack_supports.materials import strain,properties,AL_K,AL_ALPHA_F,PSI_PA
from investigations.rack_supports.model import restrained_sheet,plate_buckling,time_above


def test_referenced_expansion_and_temperature_unit_conversion():
    # SI alpha in the scanned report is misconverted; original Fahrenheit
    # entries give the physically consistent per-K value.
    assert AL_ALPHA_F[0]*1.8==pytest.approx(21.942e-6)
    eps=strain('aluminum',AL_K[1],AL_K[0])
    assert eps==pytest.approx((12.19+13.03)/2*1e-6*100.)
    assert properties('aluminum',AL_K[0])['E_Pa']==pytest.approx(10.18e6*PSI_PA)
    sic=strain('sic',773.15,293.15)
    assert sic==pytest.approx(((3.0874/3.0815)**2*(15.144/15.117))**(1/3)-1)
    for name in ('sic','aluminum'):
        assert strain(name,300.,300.)==pytest.approx(0.)
        with pytest.raises(ValueError,match='range'):properties(name,2000.)


def test_support_compatibility_free_fixed_and_finite_spring():
    args=(70e9,.001,.1,1.,.004)
    free=restrained_sheet(*args)
    assert free['stress_Pa']==0 and free['relative_extension_m']==.004
    fixed=restrained_sheet(*args,spring_N_m=math.inf)
    assert fixed['relative_extension_m']==0 and fixed['stress_Pa']==-280e6
    spring=3e6;r=restrained_sheet(*args,spring_N_m=spring)
    assert r['relative_extension_m']==pytest.approx(-r['force_N']/spring)
    assert r['relative_extension_m']==pytest.approx(args[3]*(args[4]+r['stress_Pa']/args[0]))
    same=restrained_sheet(*args,spring_N_m=spring,frame_strain=args[4])
    assert same['stress_Pa']==0 and same['relative_extension_m']==0


def test_buckling_modes_thickness_and_transverse_support_spacing():
    kw=dict(E=70e9,nu=.33,thickness=.001,transverse_width=.1,loaded_length=1.)
    r=plate_buckling(**kw)
    assert r['k']==4 and r['longitudinal_half_waves']==10
    assert r['stress_Pa']==pytest.approx(4*math.pi**2*70e9/(12*(1-.33**2))*.01**2)
    assert plate_buckling(**dict(kw,thickness=.002))['stress_Pa']==pytest.approx(4*r['stress_Pa'])
    assert plate_buckling(**dict(kw,transverse_width=.05))['stress_Pa']==pytest.approx(4*r['stress_Pa'])
    for aspect in (.2,.8,1.3,5.7,30.2):
        x=plate_buckling(70e9,.33,.001,1.,aspect)
        brute=min((m/aspect+aspect/m)**2 for m in range(1,100))
        assert x['k']==pytest.approx(brute)


def test_exposure_integrates_crossings_and_duplicate_event_times():
    t=[0.,1.,1.,2.,3.];T=[300.,500.,500.,300.,300.]
    assert time_above(t,T,400.)==pytest.approx(1.)
    assert time_above(t,T,200.)==3.
    assert time_above(t,T,600.)==0
    assert time_above([0,1,2],[400,500,400],400)==2.
    with pytest.raises(ValueError):time_above([1,0],[300,500],400)
