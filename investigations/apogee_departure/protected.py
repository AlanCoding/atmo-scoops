"""Multi-orbit first-clearance screen for a stowed, protected product carrier.

This changes the earlier unprotected-250-km-first-return requirement explicitly.
No complete tug, thermal shield or delivered payoff is inferred. Constant full
sunlight above the gate is optimistic; missing packaging/thermal hardware is
part of the unspecified non-power mass allowance, not certified equipment.
"""
from dataclasses import dataclass,asdict
import math
import numpy as np
from scipy.integrate import solve_ivp
from atmo_scoops.atmosphere import make_profile
from atmo_scoops.orbit import Orbit,MU,R_EARTH
from .model import power_acceleration


@dataclass(frozen=True)
class Carrier:
    power_mass_fraction:float=.8
    propellant_mass_fraction:float=.05
    ballistic_kg_m2:float=1000.
    isp_s:float=1811.98
    efficiency:float=.6
    power_kg_W:float=(2.+1.)/1000+1/150.
    inclination_deg:float=99.3513
    power_gate_km:float=400.
    stowed_below_km:float=200.
    deployment_s:float=100.
    target_perigee_km:float=250.
    max_hours:float=72.
    step_s:float=30.


def orbital(r,v):
    norm=np.linalg.norm(r);E=float(v@v/2-MU/norm);H=np.cross(r,v);h=np.linalg.norm(H)
    a=-MU/(2*E);e=math.sqrt(max(0,1+2*E*h*h/MU**2));rp=a*(1-e)
    return E,H,rp,a*(1+e),e


def fly(c,*,drag=True):
    if not 0<c.power_mass_fraction<1-c.propellant_mass_fraction or not 0<c.propellant_mass_fraction<1:
        raise ValueError('Power hardware, fuel and payload/support need positive mass allocations')
    if c.ballistic_kg_m2<=0 or c.power_gate_km<=c.stowed_below_km:raise ValueError('Invalid carrier envelope')
    o=Orbit(85.,2000.);ra=o.a*(1+o.e);i=math.radians(c.inclination_deg)
    # At apogee in an inclined plane. Earth rotates about +z.
    r0=np.array([-ra,0.,0.]);v0=np.array([0.,-o.h/ra*math.cos(i),-o.h/ra*math.sin(i)])
    # Normalize starting mass to 1 kg; beta contains the corresponding Cd*A.
    acc0=c.power_mass_fraction*power_acceleration(c.isp_s,c.efficiency,c.power_kg_W)
    ve=c.isp_s*9.80665;omega=np.array([0.,0.,7.2921159e-5])
    profile=make_profile('reference');alts=profile.alt_km;logrho=np.log(np.maximum(profile.density,1e-100))
    initial=np.r_[r0,v0,1.,0.,np.zeros(3),0.,np.zeros(3),0.,0.]
    # r3,v3,m, thrust specific work, thrust torque3, drag work, drag torque3,
    # incident kinetic-energy column J/m2, thrust-on seconds.
    def rates(t,y):
        r=y[:3];v=y[3:6];mass=y[6];radius=np.linalg.norm(r);alt=(radius-R_EARTH)/1000
        E,H,rp,_,e=orbital(r,v)
        u=(-rp*rp*v+np.cross(H,r))/(e*MU);u/=max(np.linalg.norm(u),1e-30)
        on=alt>c.power_gate_km and mass>1-c.propellant_mass_fraction
        thrust=acc0/mass*u if on else np.zeros(3)
        rel=v-np.cross(omega,r);speed=np.linalg.norm(rel)
        rho=math.exp(float(np.interp(alt,alts,logrho))) if alts[0]<=alt<=alts[-1] else 0.
        aero=-rho*speed*rel/(2*c.ballistic_kg_m2*mass) if drag else np.zeros(3)
        return np.r_[v,-MU*r/radius**3+thrust+aero,-acc0/ve if on else 0.,
            v@thrust,np.cross(r,thrust),v@aero,np.cross(r,aero),.5*rho*speed**3,float(on)]
    def target(t,y):return (orbital(y[:3],y[3:6])[2]-R_EARTH)/1000-c.target_perigee_km
    target.direction=1;target.terminal=True
    def impact(t,y):return (np.linalg.norm(y[:3])-R_EARTH)/1000-80.
    impact.direction=-1;impact.terminal=True
    def fuel(t,y):return y[6]-(1-c.propellant_mass_fraction)
    fuel.direction=-1;fuel.terminal=True
    def perigee(t,y):return y[:3]@y[3:6]
    perigee.direction=1;perigee.terminal=False
    def outer(t,y):return (np.linalg.norm(y[:3])-R_EARTH)/1000-c.power_gate_km
    def inner(t,y):return (np.linalg.norm(y[:3])-R_EARTH)/1000-c.stowed_below_km
    sol=solve_ivp(rates,(0,c.max_hours*3600),initial,method='DOP853',rtol=2e-10,atol=1e-8,
        events=[target,impact,fuel,perigee,outer,inner],max_step=c.step_s)
    if not sol.success:raise RuntimeError(sol.message)
    last=sol.y[:,-1];E0,H0,*_=orbital(r0,v0);Ef,Hf,rpf,raf,_=orbital(last[:3],last[3:6])
    crossings=[]
    for label,ts,ys in zip(('outer','inner'),sol.t_events[4:],sol.y_events[4:]):
        for t,y in zip(ts,ys):crossings.append(dict(kind=label,time_s=float(t),direction=int(np.sign(y[:3]@y[3:6]))))
    crossings.sort(key=lambda x:x['time_s']);transits=[]
    for a,b in zip(crossings,crossings[1:]):
        if a['direction']==b['direction'] and a['kind']!=b['kind']:
            transits.append(b['time_s']-a['time_s'])
    peris=[dict(time_s=float(t),altitude_km=float((np.linalg.norm(y[:3])-R_EARTH)/1000))
           for t,y in zip(sol.t_events[3],sol.y_events[3]) if t>1]
    altitude=(np.linalg.norm(sol.y[:3],axis=0)-R_EARTH)/1000
    density=np.where((altitude>=alts[0])&(altitude<=alts[-1]),np.exp(np.interp(altitude,alts,logrho)),0.)
    relative=sol.y[3:6].T-np.cross(omega,sol.y[:3].T);speed=np.linalg.norm(relative,axis=1)
    return dict(inputs=asdict(c),drag=drag,reached_target=bool(len(sol.t_events[0])),
        termination='target' if len(sol.t_events[0]) else 'below_80km' if len(sol.t_events[1]) else 'fuel' if len(sol.t_events[2]) else 'time_limit',
        elapsed_s=float(sol.t[-1]),initial_acceleration_m_s2=acc0,propellant_fraction_consumed=float(1-last[6]),
        unspecified_payload_structure_thermal_fraction=1-c.power_mass_fraction-c.propellant_mass_fraction,
        perigees=peris,final_perigee_km=float((rpf-R_EARTH)/1000),final_apogee_km=float((raf-R_EARTH)/1000),
        incident_kinetic_column_J_m2=float(last[15]),thrust_on_s=float(last[16]),
        peak_density_kg_m3=float(max(density)),peak_ram_Pa=float(max(.5*density*speed**2)),
        peak_incident_kinetic_flux_W_m2=float(max(.5*density*speed**3)),
        work_residual_J_kg=float(Ef-E0-last[7]-last[11]),
        torque_residual_m2_s=float(np.linalg.norm(Hf-H0-last[8:11]-last[12:15])),
        deployment_transit_times_s=transits,deployment_time_screen_passes=all(t>=c.deployment_s for t in transits),
        time_s=sol.t,altitude_km=altitude,
        mass_fraction=sol.y[6],qualified=False,delivered_payoff_days=None)
