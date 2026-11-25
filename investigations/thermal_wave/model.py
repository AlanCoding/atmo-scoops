"""Conservative plug-flow gas and finite axial solid thermal wave.

Quasi-steady gas, prescribed mass flow/pressure, no resolved chemistry kinetics.
A piecewise-linear equilibrium h(T) includes reaction energy in the gas balance;
frozen cp is used only in the declared transport approximation.
"""
import math
import numpy as np
from investigations.front_rack_tip.axial import enthalpy,temperature
from atmo_scoops.transient.porous import viscosity


def outlet(hin,wall,ua_per_flow,grid,hh):
    """Exact piecewise-caloric constant-h, constant-wall plug-flow segment.

    Integrates dh/dA=-h_conv*(T-Twall)/mdot across every crossed caloric
    interval. Gas cannot overshoot the wall, even at very high NTU.
    """
    T=float(np.interp(hin,hh,grid));remaining=ua_per_flow
    if remaining<=0 or abs(T-wall)<1e-10:return hin
    direction=-1 if T>wall else 1
    while remaining>0:
        i=int(np.searchsorted(grid,T,side='left' if direction<0 else 'right'))-1
        i=max(0,min(len(grid)-2,i));cp=(hh[i+1]-hh[i])/(grid[i+1]-grid[i])
        edge=grid[i] if direction<0 else grid[i+1]
        stop=max(wall,edge) if direction<0 else min(wall,edge)
        if abs(stop-wall)<1e-10:
            T=wall+(T-wall)*math.exp(-remaining/cp);break
        required=cp*math.log(abs((T-wall)/(stop-wall)))
        if remaining<required:
            T=wall+(T-wall)*math.exp(-remaining/cp);break
        remaining-=required;T=stop
        if T<=grid[0] or T>=grid[-1]:break
    return float(np.interp(T,grid,hh))


def gas_heat(wall,mdot,hin,p,g,table,thermal='physical',factor=1.):
    grid,hh,cp_frozen,R=table;h=hin;heat=np.zeros(len(wall));Tin=[];speed=[];kn=[]
    gap=g['gap_m'] if thermal=='physical' else g['pitch_m']/g['row_count']-g['thickness_m']
    area=g['wetted_m2']/len(wall);open_area=g['frontal_m2']*g['porosity']
    if mdot<=1e-12:return heat,hin,dict(max_Mach=0.,max_Kn=0.,gas_residence_s=0.)
    for i,Tw in enumerate(wall):
        Tg=float(np.interp(h,hh,grid));film=(Tg+Tw)/2
        cp=float(np.interp(film,grid,cp_frozen));r=float(np.interp(film,grid,R));mu=viscosity(film)
        hc=7.54*mu*cp/.71/(2*gap);gamma=cp/(cp-r)
        hm=.8/(2-.8)*(gamma+1)/(gamma-1)*math.sqrt(r/(8*math.pi*film))*p
        coefficient=factor/(1/hc+1/max(hm,1e-30))
        nxt=outlet(h,Tw,coefficient*area/mdot,grid,hh)
        heat[i]=mdot*(h-nxt);h=nxt
        rg=float(np.interp(Tg,grid,R));velocity=mdot*rg*Tg/(p*open_area)
        speed.append(velocity);kn.append(viscosity(Tg)/p*math.sqrt(math.pi*rg*Tg/2)/g['gap_m'])
        Tin.append(velocity/math.sqrt(1.4*rg*Tg))
    return heat,h,dict(max_Mach=max(Tin),max_Kn=max(kn),gas_residence_s=float(g['rack_depth_m']/len(wall)*sum(1/max(u,1e-30) for u in speed)))


def march(times,mdot,hin,pressure,g,tables,initial_K,*,nodes=64,dt=.1,k=40.,thermal='physical',factor=1.,cap=1000.):
    """Explicit midpoint solid integration; stop at a declared study limit.

    Longitudinal conduction uses full solid cross section, including across row
    breaks: an optimistic continuous-conduction screen for separate offset rows.
    All external heat equals gas enthalpy loss. Conduction sums to zero.
    """
    mass=g['mass_kg']/nodes;dx=g['rack_depth_m']/nodes
    G=k*g['solid_m3']/g['rack_depth_m']/dx
    H=np.full(nodes,float(enthalpy(initial_K)));time=float(times[0]);records=[];total_Q=0.;worst=0.;max_kn=0.;max_res=0.
    def rhs(t,H):
        T=temperature(H);p=float(np.interp(t,times,pressure));m=float(np.interp(t,times,mdot));h=float(np.interp(t,times,hin))
        table=tables(p);q,out,screen=gas_heat(T,m,h,p,g,table,thermal,factor)
        flux=G*np.diff(T);conducted=np.r_[flux,0.]-np.r_[0.,flux]
        return (q+conducted)/mass,float(q.sum()),out,screen
    while time<times[-1]:
        step=min(dt,times[-1]-time);d1,*_=rhs(time,H)
        d2,Q,out,screen=rhs(time+step/2,H+step*d1/2)
        H+=step*d2;total_Q+=step*Q;time+=step;T=temperature(H)
        worst=max(worst,screen['max_Mach']);max_kn=max(max_kn,screen['max_Kn']);max_res=max(max_res,screen['gas_residence_s'])
        if not records or len(records)==0 or time-records[-1][0]>=.5 or max(T)>=cap:
            records.append([time,float(T[0]),float(max(T)),float(T.mean()),float(out),Q])
        if max(T)>=cap:break
    residual=float(mass*(H.sum()-nodes*enthalpy(initial_K))-total_Q)
    return dict(time_s=time,limit_reached=bool(max(T)>=cap),front_K=float(T[0]),maximum_K=float(max(T)),mean_K=float(T.mean()),
        energy_J=total_Q,energy_residual_J=residual,final_solid_K=T.tolist(),records=records,
        max_Mach=worst,max_Kn=max_kn,max_gas_residence_s=max_res,nodes=nodes,dt=dt,thermal=thermal,factor=factor)
