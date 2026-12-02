"""Bounded timing, exact-output comparison and apogee derivative checks.

Full histories/profiles are local. Only compact timing and derivative evidence
belongs in the repository. This is not an optimizer or a second physics model.
"""
import argparse,cProfile,json,pstats,signal,time
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from . import run
from .search import vector
from atmo_scoops.transient.ammonia_fins import FinLoop
from atmo_scoops.transient.cycle import simulate
from atmo_scoops.transient.io import read_result,write_trajectory

ROOT=Path('.local-artifacts/ammonia_fins/performance')


def source():return json.loads((run.HERE/'release_selected.json').read_text())


def probe(apogee):
    s=source();run.EVIDENCE=Path('.local-artifacts/ammonia_fins/orbit/cycles')
    run.EVIDENCE.mkdir(parents=True,exist_ok=True)
    return run.evaluate([*s['x'],apogee],f'apogee_{apogee:g}',spec=FinLoop(**s['loop']),allocation=s['allocation'],save_history=False)


def apogee_probes(workers):
    with ProcessPoolExecutor(max_workers=workers) as pool:rows=list(pool.map(probe,[2000.,2005.,2002.5]))
    if any(r.get('error') for r in rows):raise RuntimeError([r.get('error') for r in rows])
    if not rows[0]['feasible']:raise ValueError('Restored seed is not feasible')
    (run.HERE/'speed_seed.json').write_text(json.dumps(rows[0],indent=2)+'\n')
    v0,v1,v2=map(vector,rows);J=(v1-v0)/5;half=(v2-v0)/2.5;sl=slice(len(v0)-68,len(v0)-4)
    report=dict(model_sha256=run.equation_hash(),thermal_relative_slope_change=float(np.linalg.norm((J-half)[sl])/np.linalg.norm(half[sl])),objective_slope_days_per_km=float(J[0]),half_step_objective_slope_days_per_km=float(half[0]),
        points=[dict(apogee_km=r['x'][8],perigee_km=r['inputs']['design']['perigee_km'],days=r['diagnostic_payoff_days'],feasible=r['feasible'],capture_fraction=r['capture_fraction'],seconds=r['seconds'],reserve_mass_residual_kg=sum(r['closure']['gas_reserve_species_kg']),receiver_fill_residual_Pa=r['closure']['receiver_fill_Pa']) for r in rows])
    (run.HERE/'apogee_probe.json').write_text(json.dumps(report,indent=2)+'\n');return report


def search_report():
    """Count all invocations, including restarts and the budget-limited run."""
    phases=[]
    for prefix in ('orbit_narrow','orbit_budget','orbit'):
        if prefix=='orbit_budget' and (run.HERE/'orbit_interruption.json').exists():
            interrupted=json.loads((run.HERE/'orbit_interruption.json').read_text())
            phases.append(dict(source='orbit_interruption.json',success=False,
                seconds=interrupted['seconds'],visited_points=interrupted['visited_points'],
                new_integrations=interrupted['new_integrations'],
                stop_reason=interrupted['cause'],timing=interrupted['timing']))
        path=run.HERE/(prefix+'_termination.json');r=json.loads(path.read_text())
        phases.append(dict(source=path.name,success=r['success'],seconds=r['seconds'],
            visited_points=r['cycles'],new_integrations=r['new_integrations'],
            major_iterations=len(r['iterations']),local_half_width=r['local_half_width'],
            stop_reason=r.get('error','Converged' if r['success'] else 'Search limits reached')))
    report=dict(success=phases[-1]['success'],seconds=sum(p['seconds'] for p in phases),
        new_integrations=sum(p['new_integrations'] for p in phases),phases=phases,
        note='Combined optimizer timing, including worker completion at the deliberate restart and the separately documented interrupted attempt. Interruption timing includes observation/setup delay and is approximate. Tests and independent tighter replay are additional. Cached cycles are not new integrations.')
    (run.HERE/'orbit_campaign.json').write_text(json.dumps(report,indent=2)+'\n');return report


def illumination_report():
    """Screen the existing sampled shadow against the same exact 2-D geometry."""
    from atmo_scoops.orbit import Orbit,R_EARTH,MU
    from atmo_scoops.reboost import state_at
    path=run.HERE/'orbit_selected.json'
    if not path.exists():path=run.HERE/'orbit_finish_seed.json'
    saved=json.loads(path.read_text());d=saved['inputs']['design'];c=saved['inputs']['capabilities'];rows=[]
    start=-max(1200.,d['burn_s']/2+c['spin_s']+10,d['pump_lead_s']+10)
    for ap in np.linspace(d['apogee_km']-20,d['apogee_km']+20,161):
        o=Orbit(d['perigee_km'],float(ap));t=np.linspace(start,start+o.period,2401)
        r,vr,vt=state_at(o,t);f=np.arctan2(vr*o.h/(MU*o.e),(o.h**2/(MU*r)-1)/o.e)
        shadow=(r*np.cos(f)<0)&(abs(r*np.sin(f))<R_EARTH)
        E=np.pi-np.arcsin(R_EARTH/(o.a*np.sqrt(1-o.e**2)))
        entry=(E-o.e*np.sin(E))*o.period/(2*np.pi)
        assert start<entry<o.period-entry<start+o.period
        exact=o.period-2*entry;sampled=float(np.trapezoid(shadow.astype(float),t))
        rows.append(dict(apogee_km=float(ap),exact_shadow_s=float(exact),sampled_shadow_s=sampled,error_s=float(sampled-exact)))
    worst=max(rows,key=lambda z:abs(z['error_s']));power=d['solar_area_m2']*c['solar_W_m2']/1e6
    report=dict(source=path.name,model_sha256=saved['model_sha256'],fixed_perigee_km=d['perigee_km'],
        apogee_range_km=[rows[0]['apogee_km'],rows[-1]['apogee_km']],step_km=.25,forcing_nodes=2401,
        worst=worst,solar_MW=power,available_sunlight_error_MJ=abs(worst['error_s'])*power,
        scope='Geometry-only diagnostic, not a changed forcing model or new cycle. Perigee held fixed. Available-sunlight energy error is not battery error: charge limits, curtailment and timing intervene. Tight ODE replay retains this same forcing grid.')
    (run.HERE/'orbit_illumination.json').write_text(json.dumps(report,indent=2)+'\n');return report


def benchmark(args):
    s=source();cfg,h,c=run.build(s['x'],FinLoop(**s['loop']),allocation=s['allocation'])
    cfg['design']['integrator']=args.integrator
    initial=run.initial_cooling_state(cfg,h,c,s['x']);prof=cProfile.Profile()
    def timeout(*_):raise TimeoutError('400 s benchmark cap')
    signal.signal(signal.SIGALRM,timeout);signal.alarm(400)
    start=time.monotonic();cpu=time.process_time()
    try:
        if args.profile:prof.enable()
        r=simulate(cfg,samples=301,cooling=c,initial_cooling_state=initial)
    finally:
        prof.disable();signal.alarm(0)
        if args.profile:
            prof.dump_stats(str(ROOT/(args.label+'.prof')))
            with (ROOT/(args.label+'.txt')).open('w') as f:pstats.Stats(prof,stream=f).strip_dirs().sort_stats('cumtime').print_stats(65)
    elapsed=time.monotonic()-start;cpu=time.process_time()-cpu
    write_trajectory(ROOT/(args.label+'.json'),r)
    report=dict(model_sha256=run.equation_hash(),seconds=elapsed,cpu_seconds=cpu,profiled=args.profile,method=args.integrator,
        feasible=r['feasible'],days=r['operating_payoff_days'],points=len(r['time_s']),jacobians=sum(z['calls'] for z in r['jacobian_reports']))
    if args.compare:
        old=read_result(args.compare)
        keys=['time_s','history','physical_state','closure','margins','audits','ledger','net_liquid_kg','dry_kg','cooling']
        report['exact_matches']={k:r[k]==old[k] for k in keys}
    (ROOT/(args.label+'.summary.json')).write_text(json.dumps(report,indent=2)+'\n')
    return report


def main():
    p=argparse.ArgumentParser();p.add_argument('action',choices=['benchmark','apogee','search','lighting']);p.add_argument('--workers',type=int,default=3)
    p.add_argument('--integrator',choices=['BDF','BDF_adaptive','LSODA'],default='BDF_adaptive');p.add_argument('--label',default='cached');p.add_argument('--profile',action='store_true');p.add_argument('--compare')
    a=p.parse_args();ROOT.mkdir(parents=True,exist_ok=True)
    actions={'apogee':lambda:apogee_probes(a.workers),'search':search_report,'lighting':illumination_report,'benchmark':lambda:benchmark(a)}
    print(json.dumps(actions[a.action](),indent=2))

if __name__=='__main__':main()
