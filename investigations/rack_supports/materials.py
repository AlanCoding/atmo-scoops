"""Referenced elastic/expansion screens, not life-qualified material allowables."""
import numpy as np
from scipy.integrate import quad

PSI_PA=6894.757293168
# NASA contract NAS8-24365, MIT report 74-12, table 1, printed p.14.
# Use the original imperial entries: its parenthesized SI expansion conversion
# is incorrect. One microstrain/degF equals 1.8 microstrain/K, not 5/9.
AL_F=np.arange(0.,801.,100.)
AL_K=(AL_F-32.)*5/9+273.15
AL_E_PSI=np.array([10.18,9.94,9.60,9.15,8.58,7.83,6.93,5.85,4.60])*1e6
AL_ALPHA_F=np.array([12.19,13.03,13.67,14.26,14.78,15.31,15.85,16.43,17.06])*1e-6
AL_YIELD_PSI=np.array([40.50,39.80,38.38,36.,31.70,22.,9.60,5.,2.60])*1e3
# NIST SRD30 Z00501, sintered alpha-SiC. Lattice-volume change gives an
# isotropic polycrystal expansion estimate without reinterpreting the separate
# 'cumulative expansion' table as an instantaneous coefficient.
SIC_K=np.array([20.,500.,1000.])+273.15
SIC_A=np.array([3.0815,3.0874,3.0950])
SIC_C=np.array([15.117,15.144,15.179])
SIC_E_GPA=np.array([415.,404.,392.])


def table(T,knots,values):
    T=np.asarray(T,float)
    if not np.isfinite(T).all() or np.any(T<knots[0]) or np.any(T>knots[-1]):
        raise ValueError('Material state outside tabulated temperature range')
    return np.interp(T,knots,values)


def properties(name,T):
    if name=='sic':
        return dict(E_Pa=float(table(T,SIC_K,SIC_E_GPA))*1e9,nu=.16,
                    tensile_comparator_Pa=250e6,yield_comparator_Pa=None)
    if name=='aluminum':
        return dict(E_Pa=float(table(T,AL_K,AL_E_PSI))*PSI_PA,nu=.33,
                    tensile_comparator_Pa=None,yield_comparator_Pa=float(table(T,AL_K,AL_YIELD_PSI))*PSI_PA)
    raise ValueError('Choose sintered SiC or the 6061-T6 elastic comparison')


def strain(name,T,T0):
    if name=='sic':
        v=lambda x:table(x,SIC_K,SIC_A)**2*table(x,SIC_K,SIC_C)
        return float((v(T)/v(T0))**(1/3)-1)
    if name=='aluminum':
        table(T,AL_K,AL_ALPHA_F);table(T0,AL_K,AL_ALPHA_F)
        lo,hi=sorted((T,T0));points=AL_K[(AL_K>lo)&(AL_K<hi)]
        integral=quad(lambda x:float(table(x,AL_K,AL_ALPHA_F))*1.8,lo,hi,points=points,epsabs=1e-12)[0]
        return integral if T>=T0 else -integral
    raise ValueError('Unknown material')
