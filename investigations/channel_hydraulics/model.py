"""Offline low-Mach, isothermal compressible plate-channel benchmark.

No active-cycle changes. Static pressures, ideal dilute gas, constant viscosity,
parallel plates and fully developed no-slip friction. Optional row-entry K is a
separate empirical screen. No transition/molecular regime extrapolation claim.
"""
import math

def coefficients(area_open_m2,gap_m,length_m,mu_Pa_s,R_J_kg_K,T_K,entry_K=0.):
    if min(area_open_m2,gap_m,length_m,mu_Pa_s,R_J_kg_K,T_K)<=0 or entry_K<0:
        raise ValueError('Positive channel and state; nonnegative entrance coefficient required')
    rt=R_J_kg_K*T_K
    return (24*mu_Pa_s*length_m*rt/(area_open_m2*gap_m**2),entry_K*rt/area_open_m2**2)

def flow_between(p_up,p_down,c1,c2=0.):
    """Signed kg/s from integrated p² law; zero pressure difference is regular."""
    if min(p_up,p_down)<0 or c1<=0 or c2<0:raise ValueError('Invalid channel boundary')
    delta=(p_up-p_down)*(p_up+p_down)
    z=abs(delta)
    flow=2*z/(c1+math.sqrt(c1*c1+4*c2*z))
    return math.copysign(flow,delta)

def suction_for_displacement(p_up,Q_m3_s,R_J_kg_K,T_K,c1,c2=0.):
    """Exact positive intersection with mdot=Q*p_s/(R*T).

    This is a constant-displacement machine, not the actual head/power/surge map.
    The stable root avoids subtraction of nearly equal values near vacuum.
    """
    if p_up<0 or Q_m3_s<0 or min(R_J_kg_K,T_K,c1)<=0 or c2<0:
        raise ValueError('Invalid inlet/displacement')
    rt=R_J_kg_K*T_K
    a=1+c2*(Q_m3_s/rt)**2;b=c1*Q_m3_s/rt
    p=0. if p_up==0 else 2*p_up*p_up/(math.sqrt(b*b+4*a*p_up*p_up)+b)
    return dict(suction_Pa=p,mass_kg_s=Q_m3_s*p/rt)

def suction_for_flow(p_up,mdot,c1,c2=0.):
    if min(p_up,mdot)<0 or c1<=0 or c2<0:raise ValueError('Invalid forward flow')
    squared=p_up*p_up-c1*mdot-c2*mdot*mdot
    # None means no solution in THIS asymptotic law, not a universal gas-flow cap.
    return math.sqrt(squared) if squared>0 else (p_up if mdot==0 else None)

def applicability(p_down,mdot,area_open,gap,length,rows,mu,R,T,gamma=1.4):
    if p_down<=0:return dict(valid_screen=False,reason='zero suction pressure')
    rho=p_down/(R*T);u=mdot/(rho*area_open);re=mdot/area_open*2*gap/mu
    kn=mu/p_down*math.sqrt(math.pi*R*T/2)/gap
    mach=u/math.sqrt(gamma*R*T)
    entry_length=.05*re*2*gap
    developed_ratio=length/rows/max(entry_length,1e-30)
    return dict(Re=re,Kn=kn,Mach=mach,developed_length_ratio=developed_ratio,
                valid_screen=bool(kn<.01 and mach<.3 and re<1000),
                developed_core=bool(developed_ratio>1.))
