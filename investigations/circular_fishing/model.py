"""Circular-station fishing: direct release, atmospheric impulses and phase closure.

Mother circular motion is a controlled boundary, never a free reactionless mass.
N collector passages accompany N-1 mother turns. Capture occurs at final apogee.
Per-pass drag impulse is inherited from the selected scoop, not a resized plant.
L/D denotes aerodynamic lift/drag, directed inward, not spacecraft slenderness.
"""
import numpy as np
from scipy.optimize import brentq

from atmo_scoops.orbit import MU, R_EARTH


def elements(state):
    r,v=state[:2],state[2:];radius=np.linalg.norm(r)
    energy=v@v/2-MU/radius;a=-MU/(2*energy)
    ev=((v@v-MU/radius)*r-(r@v)*v)/MU;e=np.linalg.norm(ev)
    if energy>=0 or not 0<e<1:
        raise ValueError('Require a bound, noncircular orbit')
    direction=ev/e
    period=2*np.pi*np.sqrt(a**3/MU)
    E=np.arctan2((r@v)/(e*np.sqrt(MU*a)),(1-radius/a)/e)%(2*np.pi)
    mean=(E-e*np.sin(E))%(2*np.pi)
    return dict(a=a,e=e,direction=direction,period=period,mean=mean,
                rp=a*(1-e),ra=a*(1+e),energy=energy)


def apsis_state(o,apogee):
    er=o['direction']*(-1 if apogee else 1)
    radius=o['ra'] if apogee else o['rp']
    speed=np.sqrt(MU*(2/radius-1/o['a']))
    return np.r_[radius*er,speed*np.array([-er[1],er[0]])]


def kick_at_perigee(state,drag_dv,lift_to_drag=0.):
    """Drag reduces speed; inward lift rotates it without extra kinetic work.

    Rotation angle is L/D times drag impulse divided by mean speed. This is an
    impulse-limit approximation to lift normal to velocity through a short pass.
    """
    er=state[:2]/np.linalg.norm(state[:2]);et=np.array([-er[1],er[0]])
    speed=np.linalg.norm(state[2:]);new=speed-drag_dv
    if new<=0:raise ValueError('Drag exceeds orbital speed')
    turn=lift_to_drag*drag_dv/((speed+new)/2)
    return np.r_[state[:2],new*(np.cos(turn)*et-np.sin(turn)*er)]


def sortie(mother_radius,passes,perigee_m,drag_dv,lift_to_drag=0.):
    initial_a=(mother_radius+perigee_m)/2
    va=np.sqrt(MU*(2/mother_radius-1/initial_a))
    state=np.array([mother_radius,0.,0.,va]);time=0.;orientation=0.;rows=[]
    for i in range(passes):
        before=elements(state)
        time+=before['period']/2
        peri_time=time
        peri=apsis_state(before,False)
        after=elements(kick_at_perigee(peri,drag_dv,lift_to_drag))
        if after['rp']<=R_EARTH:raise ValueError('Encounter lowers orbit inside Earth')
        time+=((np.pi-after['mean'])%(2*np.pi))*after['period']/(2*np.pi)
        state=apsis_state(after,True)
        angle=np.arctan2(state[1],state[0])
        orientation+=np.arctan2(np.sin(angle-orientation),np.cos(angle-orientation))
        rows.append(dict(pass_number=i+1,perigee_time_s=peri_time,apogee_km=(after['ra']-R_EARTH)/1000,
                         perigee_km=(after['rp']-R_EARTH)/1000,time_s=time,
                         apo_orientation_rad=orientation,period_s=after['period']))
    omega=np.sqrt(MU/mother_radius**3)
    theta=omega*time
    mother=np.array([mother_radius*np.cos(theta),mother_radius*np.sin(theta),
                     -omega*mother_radius*np.sin(theta),omega*mother_radius*np.cos(theta)])
    return dict(elapsed_s=time,orientation_rad=orientation,collector_state=state.tolist(),
                mother_state=mother.tolist(),passes=rows,
                phase_error_rad=omega*time-orientation-2*np.pi*(passes-1),
                release_delta_v_m_s=va-np.sqrt(MU/mother_radius))


def solve(passes,perigee_m,drag_dv,lift_to_drag=0.):
    fn=lambda radius: sortie(radius,passes,perigee_m,drag_dv,lift_to_drag)['phase_error_rad']
    radius=brentq(fn,R_EARTH+600e3,R_EARTH+10000e3,xtol=1e-6)
    result=sortie(radius,passes,perigee_m,drag_dv,lift_to_drag)
    omega=np.sqrt(MU/radius**3);cs=np.array(result['collector_state']);ms=np.array(result['mother_state'])
    rc=np.linalg.norm(cs[:2]);et=np.array([-cs[1],cs[0]])/rc
    span=np.linalg.norm(ms[:2]-cs[:2])
    result.update(resonance_mother_collector=f'{passes-1}:{passes}',mother_radius_m=radius,
                  mother_altitude_km=(radius-R_EARTH)/1000,mother_period_s=2*np.pi/omega,
                  capture_altitude_km=(rc-R_EARTH)/1000,reach_m=span,
                  body_relative_speed_m_s=float(np.linalg.norm(ms[2:]-cs[2:])),
                  radial_tip_velocity_mismatch_m_s=float(cs[2:]@et-omega*rc),
                  lift_to_drag=lift_to_drag,drag_dv_each_m_s=drag_dv,
                  radial_hold_acceleration_m_s2=MU/rc**2-omega**2*rc)
    return result


def finite_sortie(mother_radius,passes,perigee_m,force_times,acceleration,lift_to_drag=0.,max_step=30.):
    """Independent finite-duration replay of the inherited atmospheric pulse.

    Each pulse is centered at the preceding osculating periapsis prediction.
    Density feedback, capture mass growth and changes to the collection plant
    are intentionally absent. Work and torque are integrated independently.
    """
    from scipy.integrate import solve_ivp
    a=(mother_radius+perigee_m)/2
    state=np.array([mother_radius,0.,0.,np.sqrt(MU*(2/mother_radius-1/a))])
    elapsed=0.;orientation=0.;rows=[]
    for i in range(passes):
        before=elements(state);half=before['period']/2
        h0=np.cross(np.r_[state[:2],0],np.r_[state[2:],0])[2]
        def rhs(t,y):
            r=y[:2];v=y[2:4];radius=np.linalg.norm(r);unit=v/np.linalg.norm(v)
            D=np.interp(t-half,force_times,acceleration,left=0.,right=0.)
            aero=D*(-unit+lift_to_drag*np.array([-unit[1],unit[0]]))
            return np.r_[v,-MU*r/radius**3+aero,aero@v,r[0]*aero[1]-r[1]*aero[0]]
        def next_apogee(t,y):
            return -1. if t<1. else y[:2]@y[2:4]/np.linalg.norm(y[:2])
        next_apogee.direction=-1;next_apogee.terminal=True
        sol=solve_ivp(rhs,[0,1.2*before['period']],np.r_[state,0.,0.],method='DOP853',
                      rtol=2e-11,atol=1e-7,max_step=max_step,events=next_apogee)
        if not sol.success or not len(sol.t_events[0]):raise RuntimeError('Finite replay failed to reach apogee')
        y=sol.y[:,-1];state=y[:4];after=elements(state);elapsed+=sol.t[-1]
        angle=np.arctan2(state[1],state[0]);orientation+=np.arctan2(np.sin(angle-orientation),np.cos(angle-orientation))
        h=state[0]*state[3]-state[1]*state[2]
        rows.append(dict(energy_work_error_J_kg=float(after['energy']-before['energy']-y[4]),
                         angular_impulse_error_m2_s=float(h-h0-y[5]),
                         apogee_km=(after['ra']-R_EARTH)/1000,perigee_km=(after['rp']-R_EARTH)/1000))
    omega=np.sqrt(MU/mother_radius**3);theta=omega*elapsed
    ms=np.array([mother_radius*np.cos(theta),mother_radius*np.sin(theta),
                 -omega*mother_radius*np.sin(theta),omega*mother_radius*np.cos(theta)])
    return dict(elapsed_s=elapsed,orientation_rad=orientation,collector_state=state.tolist(),
                mother_state=ms.tolist(),passes=rows,
                phase_error_rad=omega*elapsed-orientation-2*np.pi*(passes-1))
