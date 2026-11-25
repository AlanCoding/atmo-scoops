"""Low-Mach compressible plate resistance, coupled to the pump operating point.

Fully developed isothermal no-slip continuum slit plus an explicit row-entry K.
Pressure squared follows from continuity and viscous momentum; it is not an
incompressible pressure subtraction. Applicability diagnostics remain mandatory.
"""
import math


def coefficients(T,R,g,multiplier,mu):
    gap=g['gap_m'];area=g['frontal_m2']*g['porosity'];length=g['rack_depth_m']
    rows=g.get('row_count',1)
    restarts=rows-1 if g.get('thermal_model')=='offset_equivalent' else (rows-1)*4*g.get('offset_fraction',.5)**2
    return (multiplier*24*mu*length*R*T/(area*gap**2),
            multiplier*restarts*g.get('restart_loss_K',.674)*R*T/area**2)


def flow_at_suction(p,ps,c1,c2):
    """Stable positive inverse of the same pressure-squared relation."""
    delta=max(0.,(p-ps)*(p+ps))
    return 2*delta/(c1+math.sqrt(c1*c1+4*c2*delta))


def suction(mdot,p,T,R,g,multiplier,mu):
    if min(p,mdot,multiplier)<0 or min(T,R,mu)<=0:raise ValueError('Invalid slit boundary')
    if mdot<=0 or multiplier==0:return p,dict(drop_Pa=0.,Re=0.,Kn=0.,pore_Mach=0.)
    gap=g['gap_m'];area=g['frontal_m2']*g['porosity'];length=g['rack_depth_m']
    rows=g.get('row_count',1)
    C1,C2=coefficients(T,R,g,multiplier,mu)
    # Outside the feasible prescribed-flow domain, return the zero-pressure
    # bracket endpoint. pump_flow finds the positive self-consistent intersection.
    ps=math.sqrt(max(0.,p*p-(C1*mdot+C2*mdot*mdot)))
    re=mdot/area*2*gap/mu
    kn=mu/max(ps,1e-30)*math.sqrt(math.pi*R*T/2)/gap
    mach=mdot*R*T/(max(ps,1e-30)*area*math.sqrt(1.4*R*T))
    return ps,dict(drop_Pa=p-ps,Re=re,Kn=kn,pore_Mach=mach,
        developed_length_ratio=length/max(rows*.05*re*2*gap,1e-30),
        continuum_low_Mach=bool(kn<.01 and mach<.3 and re<1000))


def pump(p,T,pout,R,y,g,S,head,motor,eta_motor,eta_comp,thermo,cutoff,multiplier,mu):
    """Same channel/pump intersection, solved in bounded suction pressure.

    Avoid the square-root edge in a prescribed-flow residual. Coefficients and
    geometry diagnostics are computed once rather than at every property call.
    No relaxation of the physical relation or thermodynamic property model.
    """
    from scipy.optimize import brentq
    from functools import lru_cache
    c1,c2=coefficients(T,R,g,multiplier,mu)
    @lru_cache(maxsize=64)
    def at(x):
        ps=p*x
        if ps<=cutoff:return 0.,0.
        w=thermo.compression(T,ps,pout,y,eta_comp)
        f=S*max(ps-.03,0)/(R*T)*max(0.,1-(w/max(head,1.))**2)*min(1.,max(0.,(ps-cutoff)/cutoff))
        return min(f,motor/max(w/eta_motor,1e-30)),w
    if p<=cutoff or at(1.)[0]<=0:
        return 0.,max(0.,p),0.,dict(drop_Pa=0.,Re=0.,Kn=0.,pore_Mach=0.)
    x=brentq(lambda x:at(x)[0]-flow_at_suction(p,p*x,c1,c2),cutoff/p,1.,xtol=1e-12,rtol=1e-10)
    flow,w=at(x);ps,info=suction(flow,p,T,R,g,multiplier,mu)
    return flow,ps,w,info
