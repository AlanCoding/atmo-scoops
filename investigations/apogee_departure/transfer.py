"""Finite-thrust orbit-shape transfers with explicit offload and ledger ports.

This feedback law targets a/e-vector/plane, NOT target true anomaly. A separate
epoch/phase calculation is required before claiming rendezvous. Payload/support
fractions and propulsion capabilities are inputs, not a qualified carrier.
"""
from dataclasses import dataclass, asdict
import math
import time
import numpy as np
from scipy.integrate import solve_ivp
from atmo_scoops.atmosphere import make_profile
from atmo_scoops.orbit import Orbit, MU, R_EARTH
from .protected import Carrier


class TransferLimit(TimeoutError):
    def __init__(self,t,y,target,calls):
        super().__init__('Bounded transfer propagation cap')
        self.diagnostic=dict(last_rhs_time_s=float(t),last_rhs_mass=float(y[6]),
            last_rhs_target_errors_m=target_error(y[:3],y[3:6],target).tolist(),rhs=calls)


@dataclass(frozen=True)
class TransferCarrier(Carrier):
    power_mass_fraction: float = .5
    payload_mass_fraction: float = .35
    max_hours: float = 120.
    target_radius_km: float = 2000.
    orbit_tolerance_m: float = 1000.
    solar_beta_deg: float = 90.
    semimajor_weight: float = 1.
    eccentricity_weight: float = 1.
    plane_weight: float = 1.
    gradient_floor_s_m: float = 1e-7
    wall_seconds: float = 120.
    maximum_rhs: int = 250000


def elements(r, v):
    radius=np.linalg.norm(r);energy=float(v@v/2-MU/radius)
    if energy>=0:raise ValueError('Bound transfer orbits required')
    H=np.cross(r,v);h=np.linalg.norm(H)
    evec=((v@v-MU/radius)*r-(r@v)*v)/MU
    return dict(a=-MU/(2*energy),evec=evec,normal=H/h,energy=energy,H=H)


def target_from_state(r,v):
    e=elements(r,v)
    return {k:e[k] for k in ('a','evec','normal')}


def production_state(c):
    o=Orbit(85.,2000.);ra=o.a*(1+o.e);i=math.radians(c.inclination_deg)
    return np.array([-ra,0.,0.]),np.array([0.,-o.h/ra*math.cos(i),-o.h/ra*math.sin(i)])


def objective_gradient(r,v,target,c):
    """Exact velocity derivative of a dimensionless orbit-vector objective."""
    z=elements(r,v);a=z['a'];da=(a-target['a'])/target['a']
    de=z['evec']-target['evec'];dn=z['normal']-target['normal']
    Je=(2*np.outer(r,v)-np.outer(v,r)-(r@v)*np.eye(3))/MU
    projected=dn-z['normal']*(z['normal']@dn)
    grad=(2*c.semimajor_weight*da/target['a']*(2*a*a/MU)*v
          +2*c.eccentricity_weight*Je.T@de
          +2*c.plane_weight*np.cross(projected,r)/np.linalg.norm(z['H']))
    Q=c.semimajor_weight*da*da+c.eccentricity_weight*(de@de)+c.plane_weight*(dn@dn)
    return float(Q),grad


def target_error(r,v,target):
    z=elements(r,v)
    return np.array([abs(z['a']-target['a']),target['a']*np.linalg.norm(z['evec']-target['evec']),
                     target['a']*np.linalg.norm(z['normal']-target['normal'])])


def offload(state,payload):
    """No velocity impulse: removed mass carries its own orbital E and H."""
    z=np.asarray(state,float).copy()
    if payload<=0 or payload>=z[6]:raise ValueError('Positive payload smaller than vehicle mass required')
    e=elements(z[:3],z[3:6]);z[6]-=payload
    return z,dict(mass=payload,orbital_energy_J=payload*e['energy'],angular_momentum=payload*e['H'])


def fly(c,target,*,initial=None,start_s=0.,already_delivered=0.,thrust_enabled=True,duration_s=None,drag=True):
    """One propagation; no hidden shooting, closure or repeated cycles."""
    if min(c.payload_mass_fraction,c.propellant_mass_fraction,c.power_mass_fraction)<=0:
        raise ValueError('Positive carrier allocations required')
    if c.payload_mass_fraction+c.propellant_mass_fraction+c.power_mass_fraction>=1:
        raise ValueError('Leave a positive allowance for non-power dry hardware')
    if min(c.orbit_tolerance_m,c.wall_seconds,c.maximum_rhs,c.gradient_floor_s_m)<=0:raise ValueError('Positive solver/control limits required')
    if not 0<=already_delivered<=c.payload_mass_fraction:raise ValueError('Invalid delivered inventory')
    if initial is None:
        r0,v0=production_state(c);base=np.r_[r0,v0,1.]
    else:
        base=np.asarray(initial,float)[:7].copy();r0=base[:3];v0=base[3:6]
    # r3,v3,m; specific work/torque; total vehicle orbital-energy/AM ports;
    # electricity, incident kinetic column, thrust-on duration. All normalized
    # to the same original starting kilogram, including the return leg.
    y0=np.r_[base,np.zeros(11)]
    alpha=c.power_kg_W;power=c.power_mass_fraction/alpha
    ve=c.isp_s*9.80665;force=2*c.efficiency*power/ve
    dry=1-c.propellant_mass_fraction-already_delivered
    if base[6]<=dry:raise ValueError('No remaining propellant at leg start')
    rref,vref=production_state(c);normal=elements(rref,vref)['normal']
    beta=math.radians(c.solar_beta_deg)
    sun=math.sin(beta)*normal+math.cos(beta)*np.array([1.,0.,0.])
    profile=make_profile('reference');alts=profile.alt_km;lrho=np.log(np.maximum(profile.density,1e-100))
    omega=np.array([0.,0.,7.2921159e-5]);calls=0;clock=time.monotonic()
    def rates(t,y):
        nonlocal calls
        calls+=1
        if calls>c.maximum_rhs or time.monotonic()-clock>c.wall_seconds:raise TransferLimit(t,y,target,calls)
        r=y[:3];v=y[3:6];m=y[6];rad=np.linalg.norm(r);alt=(rad-R_EARTH)/1000
        shade=(r@sun<0 and np.linalg.norm(np.cross(r,sun))<R_EARTH)
        _,grad=objective_gradient(r,v,target,c);norm=np.linalg.norm(grad)
        on=thrust_enabled and alt>c.power_gate_km and not shade and m>dry and norm>1e-20
        throttle=min(1.,norm/c.gradient_floor_s_m) if on else 0.
        thrust=-force/m*grad/max(norm,c.gradient_floor_s_m) if on else np.zeros(3)
        rel=v-np.cross(omega,r);speed=np.linalg.norm(rel)
        rho=math.exp(float(np.interp(alt,alts,lrho))) if alts[0]<=alt<=alts[-1] else 0.
        aero=-rho*speed*rel/(2*c.ballistic_kg_m2*m) if drag else np.zeros(3)
        acc=thrust+aero;dm=-force/ve*throttle;z=elements(r,v)
        work=float(v@acc);torque=np.cross(r,acc)
        return np.r_[v,-MU*r/rad**3+acc,dm,work,torque,
            m*work+dm*z['energy'],m*torque+dm*z['H'],power*throttle,
            .5*rho*speed**3,throttle]
    def reached(t,y):return max(target_error(y[:3],y[3:6],target))-c.orbit_tolerance_m
    reached.direction=-1;reached.terminal=True
    def impact(t,y):return (np.linalg.norm(y[:3])-R_EARTH)/1000-80.
    impact.direction=-1;impact.terminal=True
    def fuel(t,y):return y[6]-dry
    fuel.direction=-1;fuel.terminal=True
    def perigee(t,y):return y[:3]@y[3:6]
    perigee.direction=1;perigee.terminal=False
    end=start_s+(c.max_hours*3600 if duration_s is None else duration_s)
    events=[impact,fuel,perigee]+([reached] if thrust_enabled else [])
    sol=solve_ivp(rates,(start_s,end),y0,method='DOP853',rtol=2e-10,atol=1e-8,max_step=c.step_s,events=events)
    if not sol.success:raise RuntimeError(f'{sol.message}; time={sol.t[-1]:.9g}, mass={sol.y[6,-1]:.9g}, errors={target_error(sol.y[:3,-1],sol.y[3:6,-1],target)}')
    final=sol.y[:,-1];a=elements(r0,v0);b=elements(final[:3],final[3:6])
    success=thrust_enabled and bool(len(sol.t_events[3]))
    return dict(inputs=asdict(c),target={k:np.asarray(v).tolist() for k,v in target.items()},
        status='target_orbit_shape' if success else 'below_80km' if len(sol.t_events[0]) else 'fuel' if len(sol.t_events[1]) else 'time_limit',
        start_s=start_s,elapsed_s=float(sol.t[-1]-start_s),terminal_state=final[:7].tolist(),
        mass_consumed=float(base[6]-final[6]),target_errors_m=target_error(final[:3],final[3:6],target).tolist(),
        work_residual_J_kg=float(b['energy']-a['energy']-final[7]),
        torque_residual_m2_s=float(np.linalg.norm(b['H']-a['H']-final[8:11])),
        total_orbital_energy_residual_J=float(final[6]*b['energy']-base[6]*a['energy']-final[11]),
        total_angular_momentum_residual=float(np.linalg.norm(final[6]*b['H']-base[6]*a['H']-final[12:15])),
        electricity_J=float(final[15]),incident_kinetic_column_J_m2=float(final[16]),thrust_on_s=float(final[17]),
        perigees=[dict(time_s=float(t),altitude_km=float((np.linalg.norm(y[:3])-R_EARTH)/1000)) for t,y in zip(sol.t_events[2],sol.y_events[2]) if t>start_s+1],
        rhs=calls,wall_seconds=time.monotonic()-clock,time_s=sol.t,states=sol.y[:7].T,
        qualified=False,rendezvous_complete=False,delivered_payoff_days=None)
