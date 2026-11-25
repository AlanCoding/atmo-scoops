"""Conditional flat-wall shear and heating, with explicit transition location.

Frozen-air reference enthalpy; no reacting/curved/rarefied-flow validation.
Transition is supplied as a fraction of length, never optimized for cheap drag.
"""
import math
import numpy as np
from atmo_scoops.transient.drag import air_viscosity
from atmo_scoops.transient.thermo import properties,Y

def surface(time,rho,speed,ambient,diameter,length,wall=600.,transition=1.,
            roughness_m=0.,Pr=.72):
    t,rho,U,T=np.broadcast_arrays(*map(lambda v:np.asarray(v,float),(time,rho,speed,ambient)))
    if t.ndim!=1 or len(t)<2 or np.any(np.diff(t)<=0):raise ValueError('Increasing time required')
    if not 0<=transition<=1 or min(diameter,length,wall,Pr)<=0 or roughness_m<0:raise ValueError('Invalid geometry or transition')
    if not all(np.all(np.isfinite(v)) for v in (t,rho,U,T)) or min(rho.min(),U.min(),T.min())<=0:raise ValueError('Positive finite flow required')
    th=properties();h=Y@th.h;R=float(Y@th.R)
    if min(T.min(),wall)<th.T[0] or max(T.max(),wall)>th.T[-1]:raise ValueError('Caloric range exceeded')
    he=np.interp(T,th.T,h);hw=np.interp(wall,th.T,h)
    q=.5*rho*U**2;area=math.pi*diameter*length
    branches=[]
    # Integrate local Cf analytically. Turbulent running length remains x
    # measured from the lip; no artificial reset of the turbulent leading edge.
    for turbulent,fraction in ((False,transition**.5),(True,1-transition**.8)):
        recovery=Pr**(1/3 if turbulent else .5)
        haw=he+recovery*U**2/2;href=.28*he+.5*hw+.22*haw
        if href.max()>h[-1]:raise ValueError('Reference enthalpy outside table')
        Tr=np.interp(href,h,th.T);mur=air_viscosity(Tr);rhor=rho*T/Tr
        Re=rhor*U*length/mur
        Cf=(.074/Re**.2 if turbulent else 1.328/np.sqrt(Re))*rhor/rho*fraction
        # Colburn/Stanton reference-property screen. Heat is not F*U.
        St=Cf/(2*Pr**(2/3))
        heat=St*rho*U*(haw-hw)*area
        force=Cf*q*area
        branches.append(dict(force=force,heat=heat,Re=Re,reference_K=Tr,
                             local_end_cf=(.0592/Re**.2 if turbulent else .664/np.sqrt(Re))*rhor/rho))
    force=sum(b['force'] for b in branches);heat=sum(b['heat'] for b in branches)
    integral=lambda a:float(np.trapezoid(a,t))
    J=integral(force);peak=int(np.argmax(q));mu=air_viscosity(T)
    mfp=mu/rho*np.sqrt(np.pi/(2*R*T))
    tail=branches[1 if transition<1 else 0]
    tau=tail['local_end_cf']*q
    # k+ is a diagnostic at the trailing edge in reference properties, not
    # a roughness correction or transition model.
    Tr=tail['reference_K'];rhor=rho*T/Tr;mur=air_viscosity(Tr)
    kplus=roughness_m*np.sqrt(tau/rhor)*rhor/mur
    return dict(time_s=t.tolist(),force_N=force.tolist(),wall_heat_W=heat.tolist(),
      impulse_Ns=J,mechanical_work_J=integral(force*U),wall_heat_J=integral(heat),
      peak_wall_W=float(heat.max()),wetted_m2=area,transition_fraction=transition,
      wall_K=wall,roughness_m=roughness_m,peak_kplus=float(kplus[peak]),
      peak_reference_Re=float(tail['Re'][peak]),peak_reference_K=float(Tr[peak]),
      impulse_fraction_KnD_gt001=integral(force*(mfp/diameter>.01))/J if J else 0.,
      turbulent_impulse_fraction_Re_below_5e5=integral(branches[1]['force']*(branches[1]['Re']<5e5))/J if J else 0.,
      qualified=False)

def grazing_free_molecular(rho,speed,temperature,diameter,length,accommodation=1.):
    """Independent collisionless grazing plane limit, not added to continuum."""
    if not 0<=accommodation<=1:raise ValueError('Invalid accommodation')
    R=float(Y@properties().R)
    return accommodation*np.asarray(rho)*np.asarray(speed)*np.sqrt(R*np.asarray(temperature)/(2*np.pi))*math.pi*diameter*length
