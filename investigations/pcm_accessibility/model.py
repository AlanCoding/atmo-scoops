"""Radial finite-volume PCM enthalpy, no natural-convection enhancement.

The boundary is a prescribed core-surface temperature. Containment, gas-side
transfer and radiation are separate resistances, not implicit free capabilities.
"""
import math
import numpy as np
from scipy.integrate import solve_ivp
from scipy.sparse import diags,bmat,csc_matrix


def temperature(h,melt,latent,cp_s,cp_l):
    h=np.asarray(h)
    return melt+np.minimum(h,0)/cp_s+np.maximum(h-latent,0)/cp_l


def stefan_time(radius,density,latent,conductivity,delta_temperature):
    return density*latent*radius**2/(4*conductivity*delta_temperature)


def stefan_elapsed_fraction(frozen_fraction):
    f=np.asarray(frozen_fraction,float)
    if np.any((f<0)|(f>1)):raise ValueError('Fraction must lie in [0,1]')
    remaining=1-f
    return f+np.where(remaining>0,remaining*np.log(np.maximum(remaining,1e-300)),0.)


def radial(*,radius,density,latent,conductivity,cp_s,cp_l,melt,initial_h,
           boundary_temperature,duration,cells=32,contact_resistance=0.,stop_frozen=False,
           rtol=1e-7,max_step=None):
    if min(radius,density,conductivity,cp_s,cp_l,duration)>0 and latent>=0 and cells>=4 and contact_resistance>=0:
        pass
    else:raise ValueError('Invalid radial PCM problem')
    # Equal-volume cells of a unit-length cylinder. Insulated centerline.
    centers=radius*np.sqrt((np.arange(cells)+.5)/cells)
    mass=density*math.pi*radius**2/cells
    conductances=2*math.pi*conductivity/np.log(centers[1:]/centers[:-1])
    wall_G=1/(math.log(radius/centers[-1])/(2*math.pi*conductivity)+contact_resistance/(2*math.pi*radius))
    diagonal=-np.r_[conductances,0.]-np.r_[0.,conductances]
    diagonal[-1]-=wall_G
    K=diags([conductances,diagonal,conductances],[-1,0,1],format='csc')
    def rhs(t,y):
        T=temperature(y[:cells],melt,latent,cp_s,cp_l)
        heat=K@T;heat[-1]+=wall_G*boundary_temperature(t)
        inward=wall_G*(boundary_temperature(t)-T[-1])
        return np.r_[heat/mass,inward]
    def jac(t,y):
        h=y[:cells];slope=np.where(h<0,1/cp_s,np.where(h>latent,1/cp_l,0.))
        # At zero latent heat the single point h=0 has an ordinary sensible
        # derivative; a vanishing plateau must not create a spurious zero row.
        if latent==0:slope=np.where(h<=0,1/cp_s,1/cp_l)
        physical=K@diags(slope,format='csc')/mass
        last=np.zeros(cells);last[-1]=-wall_G*slope[-1]
        return bmat([[physical,csc_matrix((cells,1))],[csc_matrix(last[None,:]),csc_matrix((1,1))]],format='csc')
    def frozen(t,y):return y[0]
    frozen.terminal=True;frozen.direction=-1
    initial=np.broadcast_to(np.asarray(initial_h,float),(cells,)).copy()
    y0=np.r_[initial,0.]
    sol=solve_ivp(rhs,(0,duration),y0,method='Radau',jac=jac,rtol=rtol,atol=1e-5,
                  max_step=max_step or duration/300,events=frozen if stop_frozen else None,dense_output=True)
    if not sol.success:raise RuntimeError(sol.message)
    t=np.linspace(0,sol.t[-1],301);y=sol.sol(t);T=temperature(y[:cells],melt,latent,cp_s,cp_l)
    liquid=np.clip(y[:cells]/latent,0,1) if latent else (T>melt).astype(float)
    error=mass*(y[:cells]-initial[:,None]).sum(axis=0)-y[-1]
    return dict(time_s=t.tolist(),mean_liquid_fraction=liquid.mean(axis=0).tolist(),
                center_K=T[0].tolist(),surface_cell_K=T[-1].tolist(),mean_K=T.mean(axis=0).tolist(),
                core_heat_J=y[-1].tolist(),core_mass_kg=mass*cells,
                final_enthalpy_J_kg=y[:cells,-1].tolist(),energy_error_J=float(abs(error).max()),
                freeze_time_s=float(sol.t_events[0][0]) if stop_frozen and len(sol.t_events[0]) else None,
                nfev=sol.nfev,cells=cells,radius_m=radius)
