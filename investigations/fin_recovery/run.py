"""Offline fin cooldown: finite root resistance, spatial conduction, no payoff credit."""
import hashlib,json,math
from pathlib import Path
import numpy as np
from scipy.linalg import eigh_tridiagonal
from scipy.optimize import brentq
from scipy.integrate import solve_ivp
from atmo_scoops.chambers.materials import material
from atmo_scoops.transient.inputs import read_config
from atmo_scoops.transient.hardware import compile_hardware

HERE=Path(__file__).resolve().parent
SOURCE=Path('investigations/turbulent_skin/comparison_selected.json')
K=150.;RHO=2700.;CP=960.


def network(reach,*,kind='disk',nodes=120,thickness=.001,tube_ro=.005,tube_ri=.004,
            pitch=.016,fluid_h=1000.,contact_h=10000.,ideal_root=False):
    """Each disk has one tube-pitch of film; a strip has four fins per tube metre.

    Cell centers use equal radial steps. Series root resistances conserve energy.
    Surfaces/tips are insulated during recovery: only conduction to the tube is
    credited. A held coolant temperature is a boundary, not a free radiator.
    """
    if kind=='disk':
        edges=np.linspace(tube_ro,tube_ro+reach,nodes+1)
        centers=(edges[:-1]+edges[1:])/2
        volume=math.pi*np.diff(edges**2)*thickness
        links=2*math.pi*K*thickness/np.log(centers[1:]/centers[:-1])
        root_conduction=np.log(centers[0]/tube_ro)/(2*math.pi*K*thickness)
        root_area=2*math.pi*tube_ro*thickness
        film_area=2*math.pi*tube_ri*pitch
        wall_R=math.log(tube_ro/tube_ri)/(2*math.pi*K*pitch)
    elif kind=='strip':
        edges=np.linspace(0,reach,nodes+1);centers=(edges[:-1]+edges[1:])/2
        volume=np.diff(edges)*thickness # one metre tube length, one of four fins
        links=np.full(nodes-1,K*thickness/(reach/nodes))
        root_conduction=centers[0]/(K*thickness)
        root_area=thickness;film_area=2*math.pi*tube_ri/4
        wall_R=4*math.log(tube_ro/tube_ri)/(2*math.pi*K)
    else:raise ValueError(kind)
    root=1/(root_conduction+(0 if ideal_root else 1/(contact_h*root_area)+1/(fluid_h*film_area)+wall_R))
    mass=RHO*volume
    return mass,links,root,centers


def modal(reach,**kwargs):
    mass,links,root,centers=network(reach,**kwargs);C=mass*CP
    diagonal=np.r_[root, np.zeros(len(mass)-1)]
    diagonal[:-1]+=links;diagonal[1:]+=links
    rates,U=eigh_tridiagonal(diagonal/C,-links/np.sqrt(C[:-1]*C[1:]))
    coefficients=U.T@np.sqrt(C)
    def theta(time):return U@(coefficients*np.exp(-rates*time))/np.sqrt(C)
    return theta,1/rates[0],mass,centers


def cooling_time(reach,hot=550.,target=300.,coolant=290.,**kwargs):
    theta,tau,_,_=modal(reach,**kwargs)
    wanted=(target-coolant)/(hot-coolant)
    return brentq(lambda t:theta(t)[-1]-wanted,0,1e7),tau


def variable_cp(reach,time,hot=550.,coolant=290.,**kwargs):
    m,g,root,_=network(reach,**kwargs);mat=material('aluminum')
    def rhs(t,H):
        T=np.interp(H,mat.h,mat.T);Q=np.zeros(len(m));flux=g*(T[:-1]-T[1:])
        Q[:-1]-=flux;Q[1:]+=flux;Q[0]-=root*(T[0]-coolant)
        return np.r_[Q/m,root*(T[0]-coolant)]
    initial=np.full(len(m),mat.energy(hot))
    def full_rhs(t,y):return rhs(t,y[:-1])
    sol=solve_ivp(full_rhs,(0,time),np.r_[initial,0.],method='BDF',rtol=1e-8,atol=1e-6)
    if not sol.success:raise RuntimeError(sol.message)
    T=np.interp(sol.y[:-1,-1],mat.h,mat.T)
    residual=np.dot(m,sol.y[:-1,-1]-initial)+sol.y[-1,-1]
    return dict(tip_K=float(T[-1]),mean_K=float(np.dot(m,T)/sum(m)),balance_J=float(residual),
                removed_J=float(sol.y[-1,-1]))


def main():
    r=json.loads(SOURCE.read_text());cfg=r['inputs'];d=cfg['design'];h=compile_hardware(*read_config(cfg))
    # A deliberate recovery window ending at 300 km inbound is unnecessary;
    # use modeled 200 km deployment boundary and warm-radiator motion time.
    start=d['plant_start_s'];end=min(h['end_s'],h['orbit'].period-h['safe_s']-h['radiator_motion_s'])
    duration=end-start
    cases=[]
    for kind in ('strip','disk'):
        for reach in (.1,.15,.2,.25,.3,.4,.5):
            ideal,_=cooling_time(reach,kind=kind,ideal_root=True)
            actual,tau=cooling_time(reach,kind=kind)
            theta,_,m,_=modal(reach,kind=kind)
            cases.append(dict(kind=kind,reach_m=reach,ideal_minutes=ideal/60,finite_root_minutes=actual/60,
                              tau_s=tau,tip_at_window_end_K=290+260*float(theta(duration)[-1]),
                              mean_at_window_end_K=290+260*float(np.dot(theta(duration),m)/sum(m))))
    stages=[];mat=material('aluminum')
    for i in range(1,5):
        pitch=d['plate_gap_m'][i]+d['plate_thickness_m'][i]
        args=dict(kind='disk',thickness=d['plate_thickness_m'][i],pitch=pitch)
        span=brentq(lambda a:cooling_time(a,hot=r['peak_rack_K'][i],target=d['rack_initial_K'][i],**args)[0]-duration,.01,.8)
        hot=r['peak_rack_K'][i];mass=h['geometry'][i]['mass_kg'];reach=.12
        one=network(reach,**args)[0].sum();count=mass/one
        tube_m=count*pitch;ri=.004;ro=.005
        stages.append(dict(rack=i+1,mass_kg=mass,hot_K=hot,target_K=d['rack_initial_K'][i],
              maximum_reach_m=span,selected_reach_m=reach,fin_count=count,tube_length_m=tube_m,
              tube_metal_kg=tube_m*math.pi*(ro**2-ri**2)*RHO,
              tube_liquid_m3=tube_m*math.pi*ri**2,
              envelope_m3=count*math.pi*(ro+reach)**2*pitch,
              stored_energy_MJ=mass*(mat.energy(hot)-mat.energy(d['rack_initial_K'][i]))/1e6,
              variable_cp=variable_cp(reach,duration,hot=hot,**args)))
    sensitivity=[dict(reach_m=a,fluid_h_W_m2_K=hf,contact_h_W_m2_K=hc,minutes=cooling_time(a,kind='disk',fluid_h=hf,contact_h=hc)[0]/60) for a in (.12,.15,.2) for hf,hc in ((1000,10000),(3000,10000),(1000,1e8),(3000,1e8))]
    from CoolProp.CoolProp import PropsSI
    ammonia=[dict(pressure_Pa=P,saturation_K=PropsSI('T','P',P,'Q',0,'Ammonia')) for P in (2e6,5e6,8e6)]
    convergence=[dict(nodes=n,**variable_cp(.2,duration,kind='disk',nodes=n)) for n in (60,120,240)]
    output=dict(source=str(SOURCE),source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        scope='Offline cooldown only; no change to cycle, mass or payoff',
        assumptions=dict(k_W_m_K=K,rho_kg_m3=RHO,constant_cp_J_kg_K=CP,coolant_K=290,fluid_h_W_m2_K=1000,
             contact_h_W_m2_K=10000,tube_outer_radius_m=.005,tube_inner_radius_m=.004,
             fin_thickness_m=.001,axial_fin_pitch_m=.016,hot_K=550,target_K=300),
        orbit_period_s=h['orbit'].period,recovery_start_s=start,recovery_end_s=end,recovery_seconds=duration,
        cases=cases,stages=stages,root_sensitivity=sensitivity,ammonia_saturation=ammonia,convergence=convergence)
    (HERE/'results.json').write_text(json.dumps(output,indent=2)+'\n')
    print(json.dumps(output,indent=2))

if __name__=='__main__':main()
