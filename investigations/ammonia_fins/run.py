"""One forward candidate with fixed downstream ammonia fins; bounded runtime."""
import argparse,json,time,signal,hashlib
from pathlib import Path
from dataclasses import asdict,replace
import numpy as np
from atmo_scoops.transient.inputs import read_config
from atmo_scoops.transient.hardware import compile_hardware
from atmo_scoops.transient.cycle import simulate
from atmo_scoops.transient.io import write_trajectory
from atmo_scoops.transient.ammonia_fins import AmmoniaFins,FinLoop
from investigations.packing_9m.run import build as previous_build
from investigations.starship_length.run import BASE
from investigations.pressure_coordinates.column import incident_batch,perigee_for_batch
from atmo_scoops.orbit import Orbit
from investigations.length_sizing.provenance import equation_hash
HERE=Path(__file__).resolve().parent
EVIDENCE=HERE/'cycles'
SOURCE=Path('investigations/packing_9m/deployment_selected.json')


def build(x,spec=FinLoop(),nodes=6,allocation=(1.,1.,1.,1.)):
    ld,q,front,down,reserve,T=map(float,x[:6])
    if len(x)>=7:spec=replace(spec,radiator_m2_per_metal_kg=spec.radiator_m2_per_metal_kg*float(x[6])/down)
    cfg,_=previous_build([ld,q,front,reserve,T]);d=cfg['design']
    if len(x)>=9 and float(x[8])!=d['apogee_km']:
        # Apogee is independent; perigee is the means of collecting the chosen
        # batch. Keep inherited installed-capacity laws instead of silently
        # resizing hardware from a simulated outcome. All cycle gates still apply.
        old=Orbit(d['perigee_km'],d['apogee_km']);batch=incident_batch(cfg)
        d['apogee_km']=float(x[8]);cfg,_=perigee_for_batch(cfg,batch);d=cfg['design']
        new=Orbit(d['perigee_km'],d['apogee_km'])
        coast_ratio=(new.period-2*new.time_at_altitude(200.))/(old.period-2*old.time_at_altitude(200.))
        d['plant_stop_s']=d['plant_start_s']+(d['plant_stop_s']-d['plant_start_s'])*coast_ratio
        orbital_hardware=compile_hardware(*read_config(cfg))
        d['bus_MW']=d['battery_MW']=orbital_hardware['thrust_W']/1e6+sum(d['motor_MW'])+d['coast_motor_MW']+d['plant_electric_MW']+1
    d['rack_depth_m'][1:]=[v*q*down*a for v,a in zip(BASE['design']['rack_depth_m'][1:],allocation)]
    d['rack_initial_K'][1:]=[spec.initial_K]*4
    d['radiator_clearance_m']=spec.radiator_clearance_m if spec.shared_radiator else 500.
    # Fin spatial states add stiffness; the existing adaptive Jacobian remains
    # available. No repeated thermal cycles or hidden closure loop.
    d.update(max_rhs_evaluations=400000)
    cooling=AmmoniaFins(spec,nodes)
    h=cooling.prepare(*read_config(cfg),compile_hardware(*read_config(cfg)))
    d['rack_initial_K'][1:]=[z[0] for z in cooling.idle_states]
    if len(x)>=8:d['rack_initial_K'][4]+=float(x[7])
    return cfg,h,cooling


def initial_cooling_state(cfg,h,cooling,x):
    initial=None
    if len(x)>=8:
        from atmo_scoops.chambers.materials import material
        E=np.array([material(m).energy(T)*g['mass_kg']/1e6 for m,T,g in zip(cfg['design']['materials'],cfg['design']['rack_initial_K'],h['geometry'])])
        initial=cooling.initial_state(E)
        offset=float(x[7]);Tl,Tr=cooling.idle_states[3]
        initial[-2]=np.interp(Tl+offset,cooling.fluid_T,cooling.local_curves[3])/1e6
        initial[-1]=np.interp(Tr+offset,cooling.fluid_T,cooling.remote_curves[3])/1e6
    return initial


def evaluate(x,name,*,spec=FinLoop(),nodes=6,allocation=(1.,1.,1.,1.),tight=False,integrator=None,save_history=True):
    EVIDENCE.mkdir(exist_ok=True);path=EVIDENCE/(name+'.json');local=Path('.local-artifacts/ammonia_fins');local.mkdir(exist_ok=True)
    cfg,h,cooling=build(x,spec,nodes,allocation)
    if integrator is not None:cfg['design']['integrator']=integrator
    if tight:cfg['design'].update(rtol=1e-9,max_step_s=2.5)
    request=dict(x=list(x),inputs=cfg,loop=json.loads(json.dumps(asdict(spec))),nodes=nodes,allocation=list(allocation),model_sha256=equation_hash())
    if path.exists():
        old=json.loads(path.read_text())
        if any(old[k]!=v for k,v in request.items()):raise ValueError('Stale candidate')
        if not save_history or (local/(name+'.json.gz')).exists():return old
    def timeout(*_):raise TimeoutError('400 s one-cycle budget')
    signal.signal(signal.SIGALRM,timeout);signal.alarm(400);start=time.monotonic()
    try:
        initial=initial_cooling_state(cfg,h,cooling,x)
        r=simulate(cfg,samples=801 if tight else 301,cooling=cooling,initial_cooling_state=initial)
        if equation_hash()!=request['model_sha256']:raise RuntimeError('Equations changed during integration')
        out={k:r[k] for k in ('feasible','dry_kg','net_liquid_kg','operating_payoff_days','diagnostic_payoff_days','closure','margins','audits')}
        out.update(request,runner_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),seconds=time.monotonic()-start,capture_fraction=1-r['closure']['missed_capture_kg']/incident_batch(cfg),
            peak_rack_K=np.max(r['history']['rack_K'],axis=0).tolist(),spatial_peak_K=np.max(r['history']['cooling_solid_peak_K'],axis=0).tolist(),
            local_peak_K=np.max(r['history']['cooling_local_K'],axis=0).tolist(),remote_peak_K=np.max(r['history']['cooling_remote_K'],axis=0).tolist(),
            wall_peak_K=np.max(r['history']['cooling_tube_wall_K'],axis=0).tolist(),cooling_assessment=r['cooling']['assessment'],
            hardware=dict(receiver_m3=h['geometry'][-1]['gas_m3'],equipment_utilization=h['stage_packing']['aft_utilization'],masses_kg=h['masses_kg'],racks=h['geometry'],cooling=h['fixed_ammonia']))
        if save_history:write_trajectory(local/(name+'.json'),r)
    except Exception as exc:out=dict(**request,error=repr(exc),feasible=False,seconds=time.monotonic()-start)
    finally:signal.alarm(0)
    path.write_text(json.dumps(out,indent=2,allow_nan=False)+'\n')
    print(json.dumps({k:out[k] for k in ('feasible','seconds','error','diagnostic_payoff_days','capture_fraction','spatial_peak_K','local_peak_K','remote_peak_K','wall_peak_K') if k in out}|dict(failed={k:v for k,v in out.get('margins',{}).items() if v< -1e-6},drift=out.get('cooling_assessment',{}).get('drift'))),flush=True)
    return out

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--x');p.add_argument('--name',required=True);p.add_argument('--nodes',type=int,default=6);p.add_argument('--loop');p.add_argument('--allocation');p.add_argument('--tight',action='store_true');p.add_argument('--integrator',choices=['BDF','BDF_adaptive','LSODA']);a=p.parse_args()
    old=json.loads(SOURCE.read_text())['x'];x=json.loads(a.x) if a.x else old[:3]+[3.]+old[3:]
    evaluate(x,a.name,nodes=a.nodes,tight=a.tight,spec=FinLoop(**json.loads(a.loop)) if a.loop else FinLoop(),allocation=json.loads(a.allocation) if a.allocation else (1.,)*4,integrator=a.integrator)
