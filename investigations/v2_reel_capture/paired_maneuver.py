"""Finite push/drift/tension preparation and one real free-flight return.

Isolated orbital screen. Equal point masses, massless cable, prescribed drag;
no mother thrust in the arc. Retrieval and next-cycle restoration are not solved.
"""
import hashlib
import json
import copy
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import root, minimize_scalar
from .model import MU, R_EARTH, OMEGA, Orbit, gravity, kepler_state, cross2, ReleaseStudy, reference_drag

HERE=Path(__file__).resolve().parent
MASS=1e6
APOGEE_KM=10000.
STROKE_M=2000.
INITIAL_DISTANCE_M=1000.
DRIFT_S=3000.
RELATIVE_PULL_ACCEL=.2

class Arc:
    """Planar prograde elliptic Kepler arc, with epoch at its initial state."""
    def __init__(self,state):
        r,v=np.asarray(state[:2]),np.asarray(state[2:]);rr=np.linalg.norm(r)
        self.a=1/(2/rr-v@v/MU)
        ev=((v@v-MU/rr)*r-(r@v)*v)/MU
        self.e=np.linalg.norm(ev)
        if not 1e-10<self.e<1 or cross2(r,v)<=0:raise ValueError('Requires prograde ellipse')
        self.u=ev/self.e;self.w=np.array([-self.u[1],self.u[0]])
        self.n=np.sqrt(MU/self.a**3)
        E=np.arctan2(r@self.w/(self.a*np.sqrt(1-self.e**2)),r@self.u/self.a+self.e)
        self.M=E-self.e*np.sin(E)
    def at(self,time):
        mean=self.M+self.n*np.asarray(time);E=mean.copy()
        for _ in range(12):E-=(E-self.e*np.sin(E)-mean)/(1-self.e*np.cos(E))
        r=self.a*((np.cos(E)-self.e)[...,None]*self.u+np.sqrt(1-self.e**2)*np.sin(E)[...,None]*self.w)
        v=self.a*self.n/(1-self.e*np.cos(E))[...,None]*(-np.sin(E)[...,None]*self.u+np.sqrt(1-self.e**2)*np.cos(E)[...,None]*self.w)
        return np.concatenate((r,v),axis=-1)
    def next_perigee(self):return (-self.M)%(2*np.pi)/self.n
    def next_apogee(self):return (np.pi-self.M)%(2*np.pi)/self.n
    def perigee_km(self):return (self.a*(1-self.e)-R_EARTH)/1000


def prepare(x,*,tight=False):
    hp,angle,push_speed,pull_s=x
    if min(hp,push_speed,pull_s)<=0:raise ValueError('Positive preparation parameters required')
    orbit=Orbit(hp,APOGEE_KM);start=-orbit.period/2+600.
    cm=kepler_state(orbit,start);er=cm[:2]/np.linalg.norm(cm[:2]);et=np.array([-er[1],er[0]])
    u=np.cos(angle)*er+np.sin(angle)*et
    omega=cross2(cm[:2],cm[2:])/(cm[:2]@cm[:2])
    dv=omega*INITIAL_DISTANCE_M*np.array([-u[1],u[0]])
    y=np.r_[cm[:2]+INITIAL_DISTANCE_M*u/2,cm[2:]+dv/2,
            cm[:2]-INITIAL_DISTANCE_M*u/2,cm[2:]-dv/2,0.]
    push_s=2*STROKE_M/push_speed
    commands=[('push',push_s,push_speed/push_s),('drift',DRIFT_S,0.),('pull',pull_s,-RELATIVE_PULL_ACCEL)]
    pieces=[];clock=start
    for name,duration,accel in commands:
        def rhs(t,y):
            d=y[:2]-y[4:6];length=np.linalg.norm(d);unit=d/length
            relative_rate=(y[2:4]-y[6:8])@unit
            return np.r_[y[2:4],gravity(y[:2])+accel*unit/2,
                         y[6:8],gravity(y[4:6])-accel*unit/2,
                         MASS/2*accel*relative_rate]
        def collision(t,y):return np.linalg.norm(y[:2]-y[4:6])-500.
        collision.terminal=True;collision.direction=-1
        sol=solve_ivp(rhs,[clock,clock+duration],y,method='DOP853',
                      rtol=2e-12 if tight else 2e-10,atol=1e-7 if tight else 1e-5,
                      max_step=2 if tight else 20,dense_output=True,events=collision)
        if not sol.success or len(sol.t_events[0]):raise ValueError('Invalid/colliding preparation')
        pieces.append((name,accel,sol));y=sol.y[:,-1];clock+=duration
    return pieces,y,clock,orbit


def flight(y,force_t,force,*,tight=False):
    c,m=Arc(y[:4]),Arc(y[4:8]);peri=c.next_perigee()
    if callable(force_t):force_t,force=force_t(c)
    t0,t1=peri-1200,peri+1200
    if t0<0:raise ValueError('Release falls inside prescribed drag window')
    def rhs(t,state):
        r,v=state[:2],state[2:];rel=v-OMEGA*np.array([-r[1],r[0]])
        drag=np.interp(t-peri,force_t,force,left=0.,right=0.)/MASS
        return np.r_[v,gravity(r)-drag*rel/np.linalg.norm(rel)]
    def radial(t,y):return y[:2]@y[2:]
    radial.direction=1
    sol=solve_ivp(rhs,[t0,t1],c.at(t0),method='DOP853',rtol=2e-12 if tight else 2e-10,
                  atol=1e-7,max_step=1 if tight else 10,dense_output=True,events=radial)
    if not sol.success or len(sol.t_events[0])!=1:raise ValueError('Drag pass failed')
    post=Arc(sol.y[:,-1]);encounter=t1+post.next_apogee()
    def collector(t):
        if t<t0:return c.at(t)
        if t<=t1:return sol.sol(t)
        return post.at(t-t1)
    return dict(c=c,m=m,post=post,encounter=encounter,collector=collector,
                drag_impulse_Ns=float(np.trapezoid(force,force_t)),
                drag_solution=sol,perigee=float(sol.t_events[0][0]))


def residual(x,force_t,force):
    _,y,_,_=prepare(x);f=flight(y,force_t,force)
    c=f['collector'](f['encounter']);m=f['m'].at(f['encounter'])
    delta_v=m[2:]-c[2:];normal=np.array([-delta_v[1],delta_v[0]])/np.linalg.norm(delta_v)
    actual_perigee=(np.linalg.norm(f['collector'](f['perigee'])[:2])-R_EARTH)/1000
    return np.r_[actual_perigee-83.906041628,f['m'].perigee_km()-220.,
                 (m[:2]-c[:2]-1000*normal)/1000]


def state_metrics(y):
    dr=y[:2]-y[4:6];dv=y[2:4]-y[6:8];L=np.linalg.norm(dr)
    return dict(separation_km=float(L/1000),length_rate_m_s=float(dr@dv/L),
                relative_speed_m_s=float(np.linalg.norm(dv)))


def summarize(x,force_t,force,*,tight=False):
    pieces,y,release,orbit=prepare(x,tight=tight);f=flight(y,force_t,force,tight=tight)
    peri=release+f['perigee'];enc=release+f['encounter'];events=[]
    energy_errors=[];momenta=[]
    first=pieces[0][2].y[:,0]
    def energy(z):
        return MASS*(np.sum(z[2:4]**2)/2-MU/np.linalg.norm(z[:2])+
                     np.sum(z[6:8]**2)/2-MU/np.linalg.norm(z[4:6]))
    e0=energy(first)
    for name,accel,sol in pieces:
        times=np.linspace(sol.t[0],sol.t[-1],501);states=sol.sol(times)
        L=np.linalg.norm(states[:2]-states[4:6],axis=0)
        rates=np.sum((states[:2]-states[4:6])*(states[2:4]-states[6:8]),axis=0)/L
        powers=MASS/2*accel*rates
        for z in states.T:
            energy_errors.append(energy(z)-e0-z[8])
            momenta.append(MASS*(cross2(z[:2],z[2:4])+cross2(z[4:6],z[6:8])))
        events.append(dict(name=name,start_min=(sol.t[0]-peri)/60,end_min=(sol.t[-1]-peri)/60,
                           duration_s=sol.t[-1]-sol.t[0],start=state_metrics(states[:,0]),
                           end=state_metrics(states[:,-1]),maximum_separation_km=float(max(L)/1000),
                           stroke_m=float(L[-1]-L[0]),force_per_craft_N=float(abs(MASS/2*accel)),
                           acceleration_each_g=abs(accel)/2/9.80665,
                           net_mechanical_work_GJ=float((states[8,-1]-states[8,0])/1e9),
                           peak_motoring_MW=float(max(0.,max(powers))/1e6),
                           peak_regeneration_MW=float(max(0.,-min(powers))/1e6),
                           initial_state=states[:,0].tolist(),final_state=states[:,-1].tolist()))
    c=f['collector'](f['encounter']);m=f['m'].at(f['encounter'])
    distance=lambda t:np.linalg.norm(f['m'].at(t)[:2]-f['collector'](t)[:2])
    closest=minimize_scalar(distance,bounds=(f['encounter']-30,f['encounter']+30),method='bounded',options={'xatol':1e-7})
    grid=np.linspace(0,f['encounter']-30,2501)
    min_clear=min(distance(t) for t in grid)
    return dict(inputs=dict(x=list(map(float,x)),apogee_km=APOGEE_KM,drift_s=DRIFT_S,
                            pusher_nominal_stroke_m=STROKE_M,initial_center_distance_m=INITIAL_DISTANCE_M,
                            mass_each_kg=MASS,relative_pull_acceleration_m_s2=RELATIVE_PULL_ACCEL),
                service_complete_min=(pieces[0][2].t[0]-peri)/60,
                initial_cm_apogee_min=(-orbit.period/2-peri)/60,events=events,
                release_min=(release-peri)/60,
                release_state=y.tolist(),
                prescribed_drag_impulse_Ns=f['drag_impulse_Ns'],
                collector_actual_perigee_km=float((np.linalg.norm(f['collector'](f['perigee'])[:2])-R_EARTH)/1000),
                mother_perigee_km=f['m'].perigee_km(),
                collector_post_drag_apogee_km=float((f['post'].a*(1+f['post'].e)-R_EARTH)/1000),
                encounter_min=(enc-peri)/60,
                encounter_altitude_km=float((np.linalg.norm(c[:2])-R_EARTH)/1000),
                encounter_separation_m=float(np.linalg.norm(m[:2]-c[:2])),
                encounter_speed_m_s=float(np.linalg.norm(m[2:]-c[2:])),
                collector_encounter_state=c.tolist(),mother_encounter_state=m.tolist(),
                checks=dict(connected_energy_work_error_J=float(max(abs(np.array(energy_errors)))),
                            connected_angular_momentum_relative_error=float(np.ptp(momenta)/abs(momenta[0])),
                            closest_epoch_offset_s=float(closest.x-f['encounter']),
                            closest_separation_m=float(closest.fun),
                            sampled_clearance_before_last_30s_m=float(min_clear)))


def forcing(source):
    def ft(arc):
        config=copy.deepcopy(source.reference['inputs'])
        config['design']['perigee_km']=arc.perigee_km()
        config['design']['apogee_km']=(arc.a*(1+arc.e)-R_EARTH)/1000
        orbit=Orbit(config['design']['perigee_km'],config['design']['apogee_km'])
        return reference_drag(config,half_window_s=orbit.time_at_altitude(900.))
    return ft


def calculate(seed=None,output_name='paired_maneuver_results.json'):
    source=ReleaseStudy();ft=forcing(source)
    force=None
    seed=np.array(seed if seed is not None else [151.845,5.10237,99.921,609.991])
    fit=root(lambda x:residual(x,ft,force),seed,tol=1e-8)
    error=np.linalg.norm(residual(fit.x,ft,force))
    if not fit.success or error>1e-5:raise RuntimeError(f'Failed target {fit.message} {error}')
    selected=summarize(fit.x,ft,force);tight=summarize(fit.x,ft,force,tight=True)
    from .loads import payout
    capture=payout(selected['collector_encounter_state'],selected['mother_encounter_state'],MASS,.01)
    result=dict(scope='One finite preparation and encounter; no retrieval or repeating-cycle closure',
                source=source.provenance(),prescribed_drag_impulse_Ns=selected['prescribed_drag_impulse_Ns'],
                solve=dict(success=bool(fit.success),evaluations=int(fit.nfev),scaled_residual_norm=float(error)),
                selected=selected,tight=tight,capture_payout=capture,
                script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                assumptions=['Equal constant 1000 t point masses; massless line and ideal axial actuators',
                             'No mother thrust during the calculated arc; later restoration still required',
                             'Ten-minute pre-departure service allowance; not a thermal/service simulation',
                             'Capture/skin drag pulse recomputed on each released osculating orbit with inherited hull/atmosphere assumptions; no feedback from trajectory perturbation inside the pass',
                             'Initial 1 km center spacing is an unresolved service/pusher interface geometry',
                             'The 2 km effective pusher stroke is not a qualified telescopic pole design',
                             'Return is a 1 km close pass, not the separate zero-speed distant lasso example'])
    (HERE/output_name).write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(selected,indent=2))
    return result

if __name__=='__main__':calculate()
