"""Optimistic dry-hardware acceleration screens, not a complete delivery tug.

Starts at the diver's apogee with matched velocity. Gravity is integrated, as
are independent specific-work and angular-momentum ledgers. Instantaneous
perigee-gradient steering is a local policy, not a certified global optimum.
"""
import math
import numpy as np
from scipy.integrate import solve_ivp
from atmo_scoops.orbit import MU,R_EARTH
from investigations.orbit_audit.lighting import state

def shape(r,v):
    norm=np.linalg.norm(r);E=float(v@v/2-MU/norm);h=float(r[0]*v[1]-r[1]*v[0]);a=-MU/(2*E)
    e=math.sqrt(max(0.,1+2*E*h*h/MU**2))
    return dict(energy=E,h=h,perigee=a*(1-e),apogee=a*(1+e),eccentricity=e)

def gradient(r,v):
    s=shape(r,v);e=s['eccentricity']
    if e<1e-8:raise ValueError('Perigee gradient is singular at a circle')
    return (-s['perigee']**2*v+s['h']*np.array([-r[1],r[0]]))/(e*MU)

def integrate(orbit,acceleration,burn_s=None,*,steering='perigee',step=20.):
    if acceleration<0:raise ValueError('Nonnegative acceleration required')
    r,v=state(orbit,np.array(orbit.period/2));initial=np.r_[r[:2],v[:2],0.,0.];base=shape(r[:2],v[:2])
    duration=orbit.period if burn_s is None else burn_s
    def rhs(t,y):
        r=y[:2];v=y[2:4];u=gradient(r,v) if steering=='perigee' else v
        u=u/max(np.linalg.norm(u),1e-30);a=acceleration*u if t<duration else np.zeros(2)
        return np.r_[v,-MU*r/np.linalg.norm(r)**3+a,v@a,r[0]*a[1]-r[1]*a[0]]
    def perigee(t,y):return y[:2]@y[2:4]
    perigee.direction=1;perigee.terminal=True
    current=initial;ts=[];ys=[];done=False
    for left,right in zip([0.,min(duration,orbit.period)],[min(duration,orbit.period),orbit.period]):
        if right<=left:continue
        sol=solve_ivp(lambda t,y:rhs(min(t,np.nextafter(right,left)),y),(left,right),current,
            events=perigee,method='DOP853',rtol=2e-11,atol=1e-7,max_step=step)
        if not sol.success:raise RuntimeError(sol.message)
        ts.extend(sol.t);ys.extend(sol.y.T);current=sol.y[:,-1]
        if sol.status==1:done=True;break
    if not done:raise ValueError('No first perigee within one original period')
    last=shape(current[:2],current[2:4]);history=np.asarray(ys)
    return dict(acceleration_m_s2=acceleration,burn_s=burn_s,steering=steering,
        first_perigee_altitude_km=(np.linalg.norm(current[:2])-R_EARTH)/1000,
        time_to_perigee_s=float(ts[-1]),final_apogee_km=(last['apogee']-R_EARTH)/1000,
        specific_work_J_kg=float(current[4]),specific_torque_m2_s=float(current[5]),
        work_residual_J_kg=last['energy']-base['energy']-current[4],
        torque_residual_m2_s=last['h']-base['h']-current[5],
        time_s=ts,altitude_km=((np.linalg.norm(history[:,:2],axis=1)-R_EARTH)/1000).tolist())

def linear_perigee_gain(orbit,acceleration,burn_s):
    t=np.linspace(0,min(burn_s,orbit.period/2),2001)
    r,v=state(orbit,t+orbit.period/2)
    weights=np.array([np.linalg.norm(gradient(a[:2],b[:2])) for a,b in zip(r,v)])
    return float(acceleration*np.trapezoid(weights,t))

def power_acceleration(isp,eta,kg_per_W):
    if min(isp,eta,kg_per_W)<=0 or eta>1:raise ValueError('Invalid power capability')
    return 2*eta/(isp*9.80665*kg_per_W)

def ideal_apogee_delta_v(orbit,target_perigee_km):
    ra=orbit.a*(1+orbit.e);rp=R_EARTH+target_perigee_km*1000
    return math.sqrt(2*MU*rp/(ra*(ra+rp)))-orbit.h/ra
