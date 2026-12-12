"""Finite tether launch with a thrust-controlled circular mothership.

A small mechanical push starts an upper/lower transfer ellipse. After half that
orbit a massless line pulls at constant collector acceleration. Both payout and
reeling are allowed. Cable deployment/engagement and subsequent resonance are
not solved. Integrated force work audits the collector's orbital energy.
"""
import numpy as np
from scipy.integrate import solve_ivp
from .model import MU, R_EARTH, elements

G0 = 9.80665


def launch(radius, offset_m, perigee_m, collector_g, *, max_step=5.):
    a = radius + offset_m / 2
    stage = np.pi * np.sqrt(a**3 / MU)
    omega = np.sqrt(MU / radius**3)
    state = np.array([-(radius+offset_m), 0., 0.,
                      -np.sqrt(MU*(2/(radius+offset_m)-1/a))])
    push = np.sqrt(MU*(2/radius-1/a))-np.sqrt(MU/radius)
    acceleration = collector_g*G0

    def mother(t):
        angle = omega*(stage+t)
        return np.array([radius*np.cos(angle), radius*np.sin(angle),
                         -omega*radius*np.sin(angle), omega*radius*np.cos(angle)])

    def rhs(t, y):
        delta = y[:2]-mother(t)[:2]
        pull = -acceleration*delta/np.linalg.norm(delta)
        return np.r_[y[2:4], -MU*y[:2]/np.linalg.norm(y[:2])**3+pull,
                     pull@y[2:4], y[0]*pull[1]-y[1]*pull[0]]

    def target(t,y):
        return elements(y[:4])['rp']-perigee_m
    def close(t,y):
        return np.linalg.norm(y[:2]-mother(t)[:2])-5000.
    def far(t,y):
        return 600000.-np.linalg.norm(y[:2]-mother(t)[:2])
    for event in (target,close,far):
        event.terminal=True
        event.direction=-1
    sol = solve_ivp(rhs,[0,12000],np.r_[state,0.,0.],method='DOP853',
                    rtol=1e-10,atol=1e-7,max_step=max_step,
                    events=(target,close,far),dense_output=True)
    if not sol.success:
        raise RuntimeError(sol.message)
    times=np.linspace(0,sol.t[-1],2001)
    y=sol.sol(times);ms=np.array([mother(t) for t in times]).T
    delta=y[:2]-ms[:2];length=np.linalg.norm(delta,axis=0)
    rate=np.sum(delta*(y[2:4]-ms[2:4]),axis=0)/length
    energy=np.sum(y[2:4]**2,axis=0)/2-MU/np.linalg.norm(y[:2],axis=0)
    angular=y[0]*y[3]-y[1]*y[2]
    end=elements(y[:4,-1])
    return dict(offset_km=offset_m/1000,collector_g=collector_g,
                stage_min=stage/60,staging_push_m_s=push,
                initial_line_km=length[0]/1000, pull_min=sol.t[-1]/60,
                total_min=(stage+sol.t[-1])/60,
                target_reached=bool(len(sol.t_events[0])),
                stop=('target' if len(sol.t_events[0]) else '5 km proximity' if len(sol.t_events[1])
                      else '600 km line limit' if len(sol.t_events[2]) else 'time limit'),
                min_line_km=min(length)/1000,max_line_km=max(length)/1000,
                min_reel_rate_m_s=min(rate),max_reel_rate_m_s=max(rate),
                release_altitude_km=(np.linalg.norm(y[:2,-1])-R_EARTH)/1000,
                release_apogee_km=(end['ra']-R_EARTH)/1000,
                release_perigee_km=(end['rp']-R_EARTH)/1000,
                energy_work_error_J_kg=float(max(abs(energy-energy[0]-y[4]))),
                angular_impulse_error_m2_s=float(max(abs(angular-angular[0]-y[5]))),
                release_state=y[:4,-1].tolist())
