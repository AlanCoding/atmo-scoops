"""Saved warm-load forcing and one bounded spatial radiator integration."""
import argparse,json,signal,time
from pathlib import Path
from dataclasses import asdict,replace
import numpy as np
from scipy.integrate import solve_ivp,cumulative_trapezoid
from scipy.interpolate import PchipInterpolator
from atmo_scoops.transient.io import read_result
from atmo_scoops.transient.inputs import read_config
from atmo_scoops.transient.warm_store import model as warm_store
from investigations.model_evidence.archive import digest
from .transient_radiator import Network,Inventory
from .radiator import Panel,SIGMA

HERE=Path('investigations/thermal_recovery')
SOURCE=Path('results/transient/water_store/smaller_refined/cycle.json.gz')


def forcing():
    path=HERE/'transient_radiator_forcing.npz';meta=HERE/'transient_radiator_forcing.json'
    if path.exists():return dict(np.load(path)),json.loads(meta.read_text())
    r=read_result(SOURCE);d,c=read_config(r['inputs']);w=warm_store(d,c)
    t=np.asarray(r['time_s']);T=np.asarray(r['history']['warm_K']);hw=r['hardware']
    period=hw['end_s']-hw['start_s'];phase=np.where(t>period/2,t-period,t)
    exposure=np.clip((np.abs(phase)-hw['safe_s'])/hw['radiator_motion_s'],0,1)
    radiation=exposure*2*d.warm_radiator_m2*np.maximum(0,c.radiator_emissivity*c.radiator_view*SIGMA*T**4-c.environment_W_m2)*np.clip((T-d.warm_initial_K)/.5,0,1)
    U=np.asarray([w.energy(float(x)) for x in T]);C=U-U[0]+cumulative_trapezoid(radiation,t,initial=0)
    # Exact integral heat forcing is retained through a cumulative interpolation.
    # This is a prescribed-load component test, not a new coupled gas cycle.
    tx=np.unique(np.r_[np.linspace(t[0],t[-1],2001),np.linspace(-150,150,301)])
    f=dict(time_s=tx,cumulative_load_J=PchipInterpolator(t,C)(tx),source_warm_K=PchipInterpolator(t,T)(tx))
    m=dict(source=str(SOURCE),source_sha256=digest(SOURCE),period_s=period,safe_s=hw['safe_s'],
        radiator_motion_s=hw['radiator_motion_s'],source_radiator_area_m2=d.warm_radiator_m2,
        source_store_water_kg=d.warm_store_kg,source_initial_K=d.warm_initial_K,
        load_integral_J=float(C[-1]),scope='Imposed total warm load reconstructed from conserved store energy plus its original rejected heat. Gas, battery and cryogenic histories are not re-solved.')
    np.savez_compressed(path,**f);meta.write_text(json.dumps(m,indent=2)+'\n');return f,m


def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True)
    p.add_argument('--axial',type=int,default=8);p.add_argument('--transverse',type=int,default=6)
    p.add_argument('--rtol',type=float,default=2e-7);p.add_argument('--area-multiplier',type=float,default=1.)
    p.add_argument('--control',choices=('none','shutter'),default='none')
    p.add_argument('--rated-MPa',type=float,default=3.)
    p.add_argument('--initial-state',type=Path);a=p.parse_args()
    if a.output.exists():raise FileExistsError('Preserve component run')
    f,meta=forcing();panel=replace(Panel(),area_m2=meta['source_radiator_area_m2']*a.area_multiplier,rated_Pa=a.rated_MPa*1e6)
    inv=Inventory(store_water_kg=meta['source_store_water_kg'],rated_Pa=a.rated_MPa*1e6)
    n=Network(panel,inv,axial=a.axial,transverse=a.transverse)
    load=PchipInterpolator(f['time_s'],f['cumulative_load_J']).derivative()
    start,end=f['time_s'][0],f['time_s'][-1];motion=max(meta['radiator_motion_s'],np.sqrt(n.rad.area)/10.)
    request=dict(panel=asdict(panel),inventory=asdict(inv),axial=a.axial,transverse=a.transverse,rtol=a.rtol,
        control=a.control,source_sha256={str(p):digest(p) for p in (HERE/'transient_radiator.py',HERE/'transient_radiator_run.py',HERE/'radiator.py',HERE/'transient_radiator_forcing.npz',HERE/'transient_radiator_forcing.json')},
        scope='One imposed-load component cycle. Pump power counted but not supplied by a resized spacecraft. Shutter control is a declared unsized mechanism.')
    # Additional states: thermal-shutter opening plus integral load, pump, space.
    y0=np.r_[n.initial,1.,0.,0.,0.]
    if a.initial_state is not None:
        carried=json.loads(a.initial_state.read_text());state=np.asarray(carried['state'],float)
        previous_input=json.loads((a.initial_state.parent/'input.json').read_text())
        if previous_input['axial']!=a.axial or previous_input['transverse']!=a.transverse:raise ValueError('Carried mesh mismatch')
        if state.shape!=(n.size+1,):raise ValueError('Carried state geometry mismatch')
        if carried['panel']!=asdict(panel) or carried['inventory']!=asdict(inv):raise ValueError('Carried hardware mismatch')
        y0[:n.size+1]=state
        request['initial_state_sha256']=digest(a.initial_state)
    request['initial_state']=y0[:n.size+1].tolist()
    a.output.mkdir(parents=True);(a.output/'input.json').write_text(json.dumps(request,indent=2)+'\n')
    calls=0;worst_port=0.
    def rhs(t,y):
        nonlocal calls,worst_port
        calls+=1
        if calls>250000:raise RuntimeError('250,000-RHS component cap')
        phase=t if t<=meta['period_s']/2 else t-meta['period_s']
        deployed=np.clip((abs(phase)-meta['safe_s'])/motion,0,1)
        shade=np.clip(y[n.size],0,1) if a.control=='shutter' else 1.
        derivative,diag=n.rates(y[:n.size],float(load(t)),float(deployed*shade))
        target=np.clip((min(y[:n.nf])-315.)/5.,0,1)
        shutter=(target-y[n.size])/10. if a.control=='shutter' else 0.
        worst_port=max(worst_port,abs(diag['energy_port_residual_W']))
        return np.r_[derivative,shutter,load(t)/1e6,diag['pump_W']/1e6,diag['radiated_W']/1e6]
    def cold(t,y):return min(y[:n.nf])-300.
    cold.terminal=True;cold.direction=-1
    def cap(*_):raise TimeoutError('180-second component cap')
    previous=signal.signal(signal.SIGALRM,cap);signal.alarm(180);tic=time.monotonic()
    try:
        sol=solve_ivp(rhs,(start,end),y0,method='BDF',rtol=a.rtol,atol=1e-8,max_step=10.,dense_output=True,events=cold)
        if not sol.success:raise RuntimeError(sol.message)
        tt=np.linspace(start,sol.t[-1],1001);ys=sol.sol(tt).T
        masses=np.array([sum(n.fluid(y)['mass']) for y in ys]);energy=np.array([n.energy(y) for y in ys])
        residual=(energy-energy[0])/1e6-ys[:,-3]-ys[:,-2]+ys[:,-1]
        transports=[n.transport(y)[1] for y in ys]
        pressure=ys[:,n.Pidx]*1e6;drop=np.array([r['drop_Pa'] for r in transports])
        summary=dict(completed_cycle=bool(sol.t[-1]==end),ended_s=float(sol.t[-1]),
            dry_hardware_qualified=False,operating_payoff_days=None,forward_integrations=1,rhs_evaluations=calls,
            peak_store_K=float(max(ys[:,0])),min_water_K=float(np.min(ys[:,:n.nf])),
            max_water_K=float(np.max(ys[:,:n.nf])),peak_pressure_Pa=float(max(pressure)),
            conservative_rated_margin_Pa=float(min(inv.rated_Pa-pressure-drop)),
            initial_water_kg=float(masses[0]),final_water_mass_error_kg=float(masses[-1]-masses[0]),
            max_water_mass_error_kg=float(max(abs(masses-masses[0]))),max_energy_residual_MJ=float(max(abs(residual))),
            maximum_instant_port_residual_W=worst_port,final_load_MJ=float(ys[-1,-3]),pump_MJ=float(ys[-1,-2]),radiated_MJ=float(ys[-1,-1]),
            final_fluid_K=ys[-1,:n.nf].tolist(),final_pressure_MPa=float(ys[-1,n.Pidx]),
            final_solid_K=ys[-1,n.solid].reshape(n.nx,n.ny+1).tolist(),
            final_shutter_fraction=float(ys[-1,n.size]),
            final_energy_drift_MJ=float((energy[-1]-energy[0])/1e6),
            max_fluid_endpoint_change_K=float(max(abs(ys[-1,:n.nf]-ys[0,:n.nf]))),
            max_solid_endpoint_change_K=float(max(abs(ys[-1,n.solid]-ys[0,n.solid]))),
            endpoint_pressure_change_Pa=float((ys[-1,n.Pidx]-ys[0,n.Pidx])*1e6),
            seconds=time.monotonic()-tic)
        (a.output/'final_state.json').write_text(json.dumps(dict(state=ys[-1,:n.size+1].tolist(),panel=asdict(panel),inventory=asdict(inv)),indent=2)+'\n')
        np.savez_compressed(a.output/'profiles.npz',time_s=tt,states=ys,energy_residual_MJ=residual,water_mass_kg=masses)
    except Exception as exc:summary=dict(error=repr(exc),dry_hardware_qualified=False,operating_payoff_days=None,rhs_evaluations=calls,seconds=time.monotonic()-tic)
    finally:signal.alarm(0);signal.signal(signal.SIGALRM,previous)
    (a.output/'summary.json').write_text(json.dumps(summary,indent=2)+'\n');print(json.dumps(summary,indent=2),flush=True)
    if 'error' in summary:raise SystemExit(1)

if __name__=='__main__':main()
