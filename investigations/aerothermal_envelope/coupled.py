"""Finite passive wall: explicit component closure, then one full-cycle replay."""
import argparse
import hashlib
import json
import signal
import time
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from atmo_scoops.transient.cycle import simulate
from atmo_scoops.transient.hardware import compile_hardware
from atmo_scoops.transient.inputs import read_config
from atmo_scoops.transient.io import read_result,write_trajectory
from atmo_scoops.transient.wall import LaminarWall
from atmo_scoops.reboost import arc_restore
from investigations.robustness.run import SOURCE,compact
from investigations.coupled_sizing.evaluate import model_hash


def component(cfg,hw):
    d,c=read_config(cfg)
    w=LaminarWall(hw['outside_m'],hw['length_m'],hw['masses_kg']['hull']*c.wall_active_mass_fraction,
                  c.wall_cp_J_kg_K,c.wall_emissivity,0.)
    f=hw['forcing'];calls=[0]
    def forward(T0):
        calls[0]+=1
        def rhs(t,y):
            rho,U,T=[float(np.interp(t,f['time'],f[k])) for k in ('density','speed','temperature')]
            b=w.boundary(rho,U,T,y[0]);q=w.rates(y[0],0,b['heat_W'],c.environment_W_m2)
            return [q['wall_W']/w.capacity,b['force_N'],b['heat_W']/1e6]
        r=solve_ivp(rhs,(hw['start_s'],hw['end_s']),[T0,0,0],method='DOP853',rtol=1e-10,atol=1e-10,max_step=5.)
        if not r.success:raise RuntimeError(r.message)
        return r
    initial=brentq(lambda x:forward(x).y[0,-1]-x,200.1,450.,xtol=1e-7)
    r=forward(initial);J=r.y[1,-1]
    F=2*c.eta_thruster*hw['thrust_W']/(d.isp_s*9.80665)
    burn=brentq(lambda b:F*b-(hw['geometric_impulse_Ns']+J)*arc_restore(hw['orbit'],0,b/2,samples=1001)['impulse_multiplier'],.95*d.burn_s,min(1.05*d.burn_s,2*d.plant_start_s))
    return dict(initial_K=initial,final_K=float(r.y[0,-1]),peak_K=float(r.y[0].max()),
                skin_impulse_Ns=float(J),wall_heat_MJ=float(r.y[2,-1]),burn_s=burn,
                component_forward_calls=calls[0],scope='Explicit outer scalar root for a passive independent wall; no repeated primary-cycle closure. Original installed thrust, adjusted finite duration.')


def main():
    p=argparse.ArgumentParser();p.add_argument('case',choices=('baseline','wall'));p.add_argument('--rtol',type=float,default=1e-8);p.add_argument('--preload-delta-kg',type=float,default=0.);p.add_argument('--output-root',type=Path,default=Path('results/transient/exterior_wall'));a=p.parse_args()
    out=a.output_root/f'{a.case}_{a.rtol:g}'
    if (out/'summary.json').exists():raise FileExistsError('Preserve completed evidence')
    out.mkdir(parents=True,exist_ok=True);source=read_result(SOURCE);cfg=source['inputs']
    cfg['design'].update(state_coordinates='fixed_air',rtol=a.rtol)
    cfg['design']['gas_reserve_kg']+=a.preload_delta_kg
    hw=compile_hardware(*read_config(cfg));controls=None;worksheet=None
    if a.case=='wall':
        cfg['capabilities']['wall_thermal_model']='lumped'
        worksheet=component(cfg,hw);cfg['design']['wall_initial_K']=worksheet['initial_K'];controls=dict(burn_s=worksheet['burn_s'])
    request=dict(config=cfg,controls=controls,component=worksheet,preload_delta_kg=a.preload_delta_kg,model_sha256=model_hash(),source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest())
    (out/'input.json').write_text(json.dumps(request,indent=2)+'\n');start=time.monotonic();result=dict(model_sha256=request['model_sha256'],component=worksheet)
    def limit(*_):raise TimeoutError('300-second forward integration cap')
    signal.signal(signal.SIGALRM,limit);signal.alarm(300)
    try:
        r=simulate(cfg,samples=501,controls=controls);compact(r,out);write_trajectory(out/'cycle.json',r)
        result.update({k:r[k] for k in ('feasible','operating_payoff_days','diagnostic_payoff_days','net_liquid_kg','closure','margins','audits','environment','coordinates')})
        result.update(hardware_equal=r['hardware']['masses_kg']==source['hardware']['masses_kg'] and r['hardware']['packages_m3']==source['hardware']['packages_m3'],
                      failed={k:v for k,v in r['margins'].items() if v < -1e-6})
        if a.case=='wall':
            result['wall_ledgers']={k:r['ledger'][k][-1] for k in ('skin_Ns','wall_heat_MJ','wall_emission_MJ','wall_to_buffer_MJ')}
            np.savez_compressed(out/'wall_curves.npz',time_s=r['time_s'],wall_K=r['history']['wall_K'],wall_heat_MW=r['history']['wall_heat_MW'],skin_force_N=r['history']['skin_force_N'])
    except Exception as exc:result['error']=repr(exc)
    finally:signal.alarm(0)
    result['seconds']=time.monotonic()-start;(out/'summary.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
    if 'error' in result:raise SystemExit(1)


if __name__=='__main__':main()
