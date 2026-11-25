"""Five explicit forward passes; no closure shooting or hardware redesign."""
import argparse,hashlib,json,signal,time
from pathlib import Path
import numpy as np
from atmo_scoops.transient.cycle import simulate
from atmo_scoops.transient.carry import inventory
from atmo_scoops.transient.thermo import properties
from atmo_scoops.transient.io import read_result,write_trajectory
from investigations.robustness.run import compact,SOURCE
from investigations.robustness.guidance import fixed_power_burn
from investigations.coupled_sizing.evaluate import model_hash

SEQUENCES={
 'nominal':[{}]*5,
 'density':[{}, {'density_scale':1.02},{'density_scale':.98},{'density_scale':1.02},{'density_scale':.98}],
 'sunlight':[{}, {'solar_scale':.9},{'solar_scale':.9},{},{}],
}

def fingerprint(r):
    hw=r['hardware']
    return hashlib.sha256(json.dumps([hw['masses_kg'],hw['packages_m3']],sort_keys=True).encode()).hexdigest()

def main():
    p=argparse.ArgumentParser();p.add_argument('sequence',choices=SEQUENCES)
    p.add_argument('--output-root',type=Path,default=Path('results/transient/multi_pass'));p.add_argument('--pass-index',type=int)
    a=p.parse_args();root=a.output_root/a.sequence;root.mkdir(parents=True,exist_ok=True)
    source=read_result(SOURCE);cfg=source['inputs'];state=None;th=properties()
    totals={k:np.zeros(3) for k in ('in','lost','prop','offload')};energy_total=0.;impulse_total=0.;rows=[]
    def limit(*_):raise TimeoutError('300-second pass budget; numerical state unresolved')
    signal.signal(signal.SIGALRM,limit)
    for i,env in enumerate(SEQUENCES[a.sequence]):
        out=root/f'pass_{i+1}';out.mkdir(exist_ok=True)
        controls={} if env.get('density_scale',1)==1 else {'burn_s':fixed_power_burn(source,env['density_scale'])['burn_s']}
        req=dict(config=cfg,initial_state=state,environment=env,controls=controls,model_sha256=model_hash(),
            source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),policy='Perfectly known density, fixed-power finite-arc burn; no perigee maneuver, no weather forecast or free state reset')
        key=hashlib.sha256(json.dumps(req,sort_keys=True).encode()).hexdigest();req['key']=key
        if (out/'summary.json').exists():
            summary=json.loads((out/'summary.json').read_text())
            if summary['key']!=key:raise ValueError('Completed evidence belongs to different exact request; choose a new output root')
            if 'error' in summary:raise RuntimeError('Retain failed evidence; no silent retry')
        else:
            if a.pass_index is not None and a.pass_index!=i+1:break
            (out/'input.json').write_text(json.dumps(req,indent=2)+'\n');start=time.monotonic();summary=dict(key=key,model_sha256=model_hash())
            signal.alarm(300)
            try:
                r=simulate(cfg,samples=501,environment=env,initial_state=state,controls=controls)
                compact(r,out);write_trajectory(out/'cycle.json',r)
                h=r['history'];t=np.asarray(r['time_s']);burn=abs(t)<r['controls']['burn_s']/2
                rate=2*cfg['capabilities']['eta_thruster']*r['hardware']['thrust_W']/(cfg['design']['isp_s']*9.80665)**2
                led={k:v[-1] for k,v in r['ledger'].items()}
                inc=sum(led['in_'+s] for s in ('N2','O2','Ar'))
                summary.update({k:r[k] for k in ('physical_state','environment','controls','audits','closure','margins','net_liquid_kg','offload_species_kg','offload_enthalpy_MJ','feasible','diagnostic_payoff_days')})
                summary.update(hardware_signature=fingerprint(r),same_hardware_as_source=fingerprint(r)==fingerprint(source),
                    ledgers=led,capture_fraction=1-r['closure']['missed_capture_kg']/(inc+r['closure']['missed_capture_kg']),
                    minimum_feed_ratio=float(np.min(np.asarray(h['feed_capacity_kg_s'])[burn])/rate),
                    min_SOC=float(min(h['SOC'])),max_warm_K=float(max(h['warm_K'])),
                    failed_physical_limits={k:v for k,v in r['margins'].items() if v< -1e-6 and k not in ('periodic','reserve_kg','full_capture','receiver_fill_Pa')},
                    impulse_error_Ns=led['thrust_Ns']-r['environment']['required_impulse_Ns'],
                    final_rack_K=h['rack_K'][-1],final_warm_K=h['warm_K'][-1])
                if i==0:
                    summary['nominal_reproduction']=dict(payoff_delta_days=r['diagnostic_payoff_days']-source['diagnostic_payoff_days'],
                        product_delta_kg=r['net_liquid_kg']-source['net_liquid_kg'],rhs_delta=r['audits']['rhs_evaluations']-source['audits']['rhs_evaluations'])
            except Exception as exc:summary['error']=repr(exc)
            finally:signal.alarm(0)
            summary['seconds']=time.monotonic()-start;(out/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
            print(json.dumps(dict(sequence=a.sequence,pass_number=i+1,**{k:summary.get(k) for k in ('seconds','error','capture_fraction','minimum_feed_ratio','impulse_error_Ns','failed_physical_limits')})),flush=True)
            if 'error' in summary:raise SystemExit(1)
        if i==0:initial=inventory(summary['physical_state']['initial'],th.liquid_h)
        if state is not None and summary['physical_state']['initial']!=state:raise ValueError('Physical state silently reset')
        state=summary['physical_state']['terminal_after_offload']
        for name in ('in','lost','prop'):totals[name]+=np.array([summary['ledgers'][name+'_'+s] for s in ('N2','O2','Ar')])
        totals['offload']+=summary['offload_species_kg']
        l=summary['ledgers'];energy_total+=l['boundary_MJ']+l['solar_MJ']-l['radiated_MJ']-l['exhaust_MJ']-summary['offload_enthalpy_MJ']
        impulse_total+=summary['impulse_error_Ns'];final=inventory(state,th.liquid_h)
        summary['cumulative_species_residual_kg']=(np.array(final['species_kg'])-initial['species_kg']-totals['in']+totals['lost']+totals['prop']+totals['offload']).tolist()
        summary['cumulative_energy_residual_MJ']=final['energy_MJ']-initial['energy_MJ']-energy_total
        summary['cumulative_impulse_error_Ns']=impulse_total
        rows.append(summary)
        if a.pass_index==i+1:break
    report=dict(sequence=a.sequence,passes_completed=len(rows),required_passes=5,model_sha256=model_hash(),
        hardware_fixed=all(r['same_hardware_as_source'] for r in rows),
        offloaded_species_kg=totals['offload'].tolist(),physical_terminal=state,rows=rows,
        operating_payoff_days=None,delivered_payoff_days=None,
        scope='Finite-horizon state/control test on fixed nominal Kepler geometry; unclosed inventory and orbit errors prevent steady payoff claims')
    (root/'report.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':main()
