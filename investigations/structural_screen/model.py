"""Ideal uncut shell and free-beam screens, not a qualified load path."""
import math
import numpy as np
from numpy.polynomial.legendre import Legendre,leggauss
from scipy.linalg import eigh


def distributed_components(register,boxes,nodes=40):
    """Spread each package over its axial length, retaining transverse inertia.

    Reproduces each charged object's rigid translation/rotation moments while
    allowing a long hull or tank to bend instead of concentrating it at one node.
    """
    lookup={b['id']:b for b in boxes};z,w=leggauss(nodes);xx=[];mm=[];jj=[]
    for c in register:
        center=c['center_m'][0];mass=c['mass_kg'];J=c['centroid_inertia_kg_m2'][2][2]
        if 'x_range_m' in c:
            lo,hi=c['x_range_m'];length=hi-lo
        else:
            b=lookup[c['name']];length=b['size_m'][0];lo=center-length/2;hi=center+length/2
        transverse=J-mass*length**2/12
        if transverse < -1e-5:raise ValueError('Axial span exceeds registered centroid inertia')
        xx.extend((z+1)*length/2+lo);mm.extend(w*mass/2);jj.extend(w*max(0.,transverse)/2)
    return np.array(xx),np.array(mm),np.array(jj)


def shell(radius,areal_kg_m2,density=2700.,E=70e9,nu=.33):
    t=areal_kg_m2/density
    # The ideal axial classical result is deliberately not an empirical KDF.
    sigma=E*t/(radius*math.sqrt(3*(1-nu*nu)))
    area=2*math.pi*radius*t;second=math.pi*radius**3*t
    return dict(radius_m=radius,thickness_m=t,radius_thickness=radius/t,
        E_Pa=E,poisson=nu,axial_area_m2=area,second_area_m4=second,EI_Nm2=E*second,
        ideal_local_axial_stress_Pa=sigma,ideal_local_axial_force_N=sigma*area,
        ideal_brazier_moment_Nm=.987*E*radius*t*t/math.sqrt(1-nu*nu),
        empirical_knockdown_valid=radius/t<1500,
        scope='All areal allowance assigned to uniform uncut Al shell; no hatches, stiffeners, thermal stress or imperfections.')


def basis(x,L,order,derivative=0):
    return np.column_stack([Legendre.basis(j).deriv(derivative)(2*np.asarray(x)/L-1)*(2/L)**derivative for j in range(order+1)])


def modes(L,EI,order,*,positions=None,masses=None,rotary_inertias=None,uniform_kg_m=None,rigid_tail_m=0.):
    """Rayleigh–Ritz beam with two unconstrained rigid modes.

    Attached compact components follow local translation and slope. Their local
    centroid inertia is retained rather than silently collapsed to mass alone.
    No shear-flexibility or cross-section ovalization is modeled.
    """
    if min(L,EI)<=0 or order<4:raise ValueError('Invalid beam')
    z,w=leggauss(max(32,order+2));x=(z+1)*L/2;weights=w*L/2
    B2=basis(x,L,order,2);K=EI*B2.T@(weights[:,None]*B2)
    if uniform_kg_m is not None:
        B=basis(x,L,order);M=uniform_kg_m*B.T@(weights[:,None]*B)
    else:
        positions=np.asarray(positions)
        if np.any(positions<0) or np.any(positions>L+rigid_tail_m):raise ValueError('Mass center outside beam and declared rigid arm')
        # Rigid extension: w(x)=w(L)+(x-L)w'(L). Keep the translational/
        # rotational cross term rather than adding only parallel-axis inertia.
        xi=np.minimum(positions,L);B1=basis(xi,L,order,1)
        B=basis(xi,L,order)+np.maximum(positions-L,0)[:,None]*B1
        M=B.T@(np.asarray(masses)[:,None]*B)+B1.T@(np.asarray(rotary_inertias)[:,None]*B1)
    # Translation and rotation are the first two basis functions, with exactly
    # zero curvature. Eigenvectors are mass-normalized by scipy.linalg.eigh.
    values,vectors=eigh(K,M)
    if max(abs(values[:2]))>1e-7*values[2]:raise ValueError('Rigid-mode check failed')
    return dict(frequencies_Hz=np.sqrt(values[2:])/(2*math.pi),coefficients=vectors[:,2:],mass=M,stiffness=K)


def axial_capture_load(x,positions,masses,drag_N,tail_thrust_N):
    """Capture reaction at mouth; opposing thrust at tail; inertial relief.

    Positive x runs mouth to tail. Negative internal N denotes compression.
    Evaluate cuts before the terminal thrust application.
    """
    positions=np.asarray(positions);masses=np.asarray(masses)
    acceleration=(drag_N-tail_thrust_N)/sum(masses)
    enclosed=np.array([sum(masses[positions<=s]) for s in x])
    return acceleration*enclosed-drag_N
