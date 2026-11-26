"""Small-strain support compatibility and ideal elastic plate buckling."""
import math
import numpy as np


def restrained_sheet(E,thickness,width,length,thermal_strain,*,spring_N_m=0.,frame_strain=0.):
    """One axial spring in series with a sheet; negative stress is compression.

    Width is the sheet section width, not inter-plate clearance. The spring is
    total effective end restraint, including both mounts if present. Its motion
    and sheet extension are measured relative to the freely expanding frame.
    """
    if min(E,thickness,width,length)<=0 or spring_N_m<0:raise ValueError('Invalid support geometry/stiffness')
    mismatch=thermal_strain-frame_strain;area=thickness*width;k=E*area/length
    chi=1. if math.isinf(spring_N_m) else spring_N_m/(spring_N_m+k)
    sigma=-chi*E*mismatch;force=sigma*area
    extension=length*(mismatch+sigma/E)
    return dict(restraint_fraction=chi,stress_Pa=sigma,force_N=force,relative_extension_m=extension,
                sheet_stiffness_N_m=k)


def plate_buckling(E,nu,thickness,transverse_width,loaded_length):
    """Simply-supported isotropic plate, uniform uniaxial compression.

    Minimize the exact integer longitudinal half-wave coefficient. This is an
    elastic bifurcation screen, not an ultimate strength or imperfection limit.
    """
    if min(E,thickness,transverse_width,loaded_length)<=0 or not -1<nu<.5:raise ValueError('Invalid plate')
    aspect=loaded_length/transverse_width
    modes={max(1,math.floor(aspect)),max(1,math.ceil(aspect))}
    k,m=min(((n/aspect+aspect/n)**2,n) for n in modes)
    stress=k*math.pi**2*E/(12*(1-nu**2))*(thickness/transverse_width)**2
    return dict(stress_Pa=stress,k=k,longitudinal_half_waves=m,aspect=aspect)


def time_above(t,T,threshold):
    """Exact threshold duration for the declared piecewise-linear history."""
    t,T=np.asarray(t,float),np.asarray(T,float)
    if t.shape!=T.shape or t.ndim!=1 or len(t)<2 or np.any(np.diff(t)<0):raise ValueError('Ordered thermal history required')
    a,b=T[:-1]-threshold,T[1:]-threshold;fraction=np.zeros_like(a)
    fraction[(a>0)&(b>0)]=1
    up=(a<=0)&(b>0);down=(a>0)&(b<=0)
    fraction[up]=b[up]/(b[up]-a[up]);fraction[down]=a[down]/(a[down]-b[down])
    return float(np.diff(t)@fraction)
