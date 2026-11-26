"""Curated routing/thermal evidence; raw component trajectories stay local."""
import hashlib
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from .accumulator import screen

ROOT=Path('results/transient/fixed_stores/routed/rated')
HERE=Path(__file__).parent


def main():
    cases={}
    for name in ('n30','n60_tight','speed1'):
        p=ROOT/name/'summary.json';r=json.loads(p.read_text());rows=[]
        for g,last in zip(r['geometry'],r['cycles'][-1]):
            i=last['rack'];curves=[np.load(ROOT/name/f'cycle_{c}_rack_{i}.npz') for c in (1,8)]
            acc=screen({**last,'geometry':g},{k:np.concatenate([z[k] for z in curves]) for k in ('local_K','radiator_K')})
            row={**last,'geometry':g,'accumulator':acc}
            row['stored_drift_MJ']=sum(last['final_state_MJ'])-sum(last['initial_state_MJ'])
            rows.append(row)
        cases[name]=dict(source_sha256=r['source_sha256'],component_sha256=r['component_sha256'],
            raw_summary_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),
            cycles=[dict(cycle=j+1,max_state_drift_MJ=max(x['state_drift_max_MJ'] for x in c),
                max_energy_audit_MJ=max(x['energy_residual_MJ'] for x in c),
                solid_final_mean_K=[x['final_solid_mean_K'] for x in c]) for j,c in enumerate(r['cycles'])],
            rows=rows,total_added_dry_kg=sum(x['added_dry_kg']+x['accumulator']['spherical_lower_bound_vessel_kg'] for x in rows),
            water_kg=sum(x['added_working_kg'] for x in rows),
            accumulator_gas_kg=sum(x['accumulator']['gas_inventory_kg'] for x in rows),
            pump_GJ=sum(x['pump_MJ'] for x in rows)/1000,
            gas_GJ=sum(x['gas_heat_MJ'] for x in rows)/1000,
            radiation_GJ=sum(x['radiated_MJ'] for x in rows)/1000,
            total_stored_drift_MJ=sum(x['stored_drift_MJ'] for x in rows),
            phase_property_passed=all(x['property_domain_passed'] and x['freezing_margin_K']>0 and x['minimum_pressure_boiling_margin_K']>0 for c in r['cycles'] for x in c))
    a=cases['n30']['rows'];b=cases['n60_tight']['rows']
    result=dict(cases=cases,
        max_refinement_peak_K=max(abs(x['peak_solid_K']-y['peak_solid_K']) for x,y in zip(a,b)),
        max_refinement_final_K=max(abs(x['final_solid_mean_K']-y['final_solid_mean_K']) for x,y in zip(a,b)),
        physical_cycle_changed=False,operating_payoff_days=None,
        limitations='Prescribed heat, two mixed fluid inventories, finite transverse solid. Contact/transport/support/bend and minor-loss coefficients are screens. No gas loss, detailed collisions, joints, fatigue or spacecraft closure qualification.')
    (HERE/'routed_results.json').write_text(json.dumps(result,indent=2)+'\n')
    fig,axes=plt.subplots(1,2,figsize=(11,4.4),layout='constrained')
    colors=plt.cm.tab10.colors
    for i in range(2,6):
        for name,style in (('n60_tight','-'),('speed1','--')):
            z=np.load(ROOT/name/f'cycle_8_rack_{i}.npz')
            axes[0].plot(z['time_s']/60,z['solid_max_K'],style,color=colors[i-2],label=f'Rack {i}' if name=='n60_tight' else None)
    axes[0].set(title='Eighth externally propagated heat pulse',xlabel='Minutes from perigee',ylabel='Hottest solid cell (K)')
    axes[0].legend(fontsize=8)
    labels=['Rack 2','Rack 3','Rack 4','Rack 5'];x=np.arange(4)
    for name,offset,label in [('n60_tight',-.18,'0.3 m/s'),('speed1',.18,'1.0 m/s')]:
        rows=cases[name]['rows']
        axes[1].bar(x+offset,[r['final_solid_mean_K'] for r in rows],width=.36,label=label)
    axes[1].set(xticks=x,xticklabels=labels,ylim=(285,310),ylabel='End-of-cycle mean solid (K)',title='Coolant speed improves recovery')
    axes[1].legend()
    for ax in axes:ax.grid(axis='y',alpha=.2)
    fig.suptitle('Counted 2 mm coolant paths: solid lines = 0.3 m/s, dashed = 1 m/s\nPrescribed heat; no new spacecraft payoff')
    fig.savefig(HERE/'routed_recovery.png',dpi=150);plt.close(fig)
    print(json.dumps({k:v for k,v in result.items() if k!='cases'},indent=2))
    for name,c in cases.items():
        print(name,json.dumps({k:v for k,v in c.items() if k not in ('rows','cycles','component_sha256')}))


if __name__=='__main__':main()
