"""Five-batch storage using the saved capacity-limited product history."""
import argparse
import hashlib
import json
from pathlib import Path

import CoolProp.CoolProp as CP
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from .storage import tanks, repeat_history, history
from .pressure_train import evaluate

HERE=Path('investigations/cryogenic_process')
SOURCE=Path('results/transient/cryogenic_drawdown/five_bar')


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--output',type=Path,default=HERE/'storage_results.json');a=ap.parse_args()
    if a.output.exists():raise FileExistsError('Preserve completed evidence; choose a new output')
    z=np.load(SOURCE/'processing.npz');cfg=json.loads((SOURCE/'input.json').read_text())['config']
    t,B=repeat_history(z['time_s'],z['cumulative_product_kg'],5)
    rows=tanks(float(z['cumulative_product_kg'][-1]))
    process=evaluate(1e5,400.,samples=31)
    COP=[next(s for s in p['stages'] if s['level']=='condense')['circuit']['COP'] for p in process['products']]
    cases=[];curves=dict(time_s=t,cumulative_new_liquid_kg=B)
    for flux in (.5,5.,10.):
        for mode in ('passive_vent','heat_only','zero_vent'):
            r=history(t,B,rows,mode=mode,heat_flux_W_m2=flux,refrigerator_COP=COP)
            label=f'{mode}_{flux:g}'
            for key in ('liquid_kg','vapor_kg','cumulative_vent_kg','cumulative_refrigeration_J'):
                curves[label+'_'+key]=np.array([s[key] for s in r['tanks']]).T
                for s in r['tanks']:del s[key]
            cases.append(r)
    V=sum(s['volume_m3'] for s in rows)
    oldV=cfg['design']['liquid_tank_m3']
    # Diagnostic comparison to the already-paid generic cold holding load.
    # It must be replaced, not added again when a finite tank model is coupled.
    c=cfg['capabilities']
    hold=c['tank_heat_W']*np.maximum((z['warm_K']+20)/70-1,0)/c['carnot_fraction']
    old_energy=5*float(np.trapezoid(hold,z['time_s']))
    path=a.output.with_suffix('.npz');np.savez_compressed(path,**curves)
    digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    r=dict(scope='Five repeats of saved new-liquid feed; pure saturated tanks at 1 bar. Pressure-regulated fill and export restore both initial phases. No collector rerun or transfer hardware claim.',
        qualified=False,primary_model_changed=False,new_payoff_days=None,
        batches=5,orbit_period_s=float(z['time_s'][-1]-z['time_s'][0]),elapsed_s=float(t[-1]),
        batch_kg=float(z['cumulative_product_kg'][-1]),tanks=rows,cases=cases,
        total_tank_internal_m3=V,total_inner_area_m2=sum(s['inner_area_m2'] for s in rows),
        total_modules=sum(s['modules'] for s in rows),reference_tank_internal_m3=oldV,
        extra_internal_m3=V-oldV,volume_ratio=V/oldV,
        existing_generic_hold_heat_W=c['tank_heat_W'],existing_generic_hold_electric_J=old_energy,
        cold_branch_COP_at_400K=COP,properties_version=CP.get_global_param_string('version'),
        curves=str(path),curves_sha256=digest(path),
        sources={str(p):digest(p) for p in (SOURCE/'processing.npz',SOURCE/'input.json')},
        code_sha256={str(p):digest(p) for p in (HERE/'storage.py',HERE/'storage_report.py',HERE/'pressure_train.py',HERE/'product_train.py',HERE/'brayton.py')})
    a.output.write_text(json.dumps(r,indent=2)+'\n')
    fig,axes=plt.subplots(2,1,figsize=(9,7),constrained_layout=True)
    initial=sum(s['initial_liquid_kg'] for s in rows)
    for mode,color in [('passive_vent','#bb7138'),('heat_only','#277f9a'),('zero_vent','#458c65')]:
        curve=curves[f'{mode}_5_liquid_kg'].sum(axis=1)-initial
        axes[0].plot(t/3600,curve/1000,label=mode.replace('_',' '),color=color)
        vents=curves[f'{mode}_5_cumulative_vent_kg'].sum(axis=1)
        axes[1].plot(t/3600,vents,label=mode.replace('_',' '),color=color)
    axes[0].set_ylabel('Liquid increase in tanks, tonnes')
    axes[0].set_title('Incoming product accumulates over five identical production cycles',loc='left',fontsize=10)
    axes[1].set_ylabel('Cumulative vented vapor, kg')
    axes[1].set_xlabel('Elapsed storage time, hours')
    axes[1].set_title('Ambient heat removal alone does not prevent filling from displacing vapor',loc='left',fontsize=10)
    axes[1].legend(fontsize=9)
    for ax in axes:ax.grid(alpha=.2)
    fig.suptitle('Finite two-phase product storage\n5 W/m² blanket leakage + 100 W supports; 1-bar pure-product boundary',fontsize=12)
    fig.savefig(a.output.with_suffix('.png'),dpi=180);plt.close(fig)
    print(json.dumps({k:v for k,v in r.items() if k not in ('sources','code_sha256','tanks','cases')},indent=2))
    for c in cases:print(c['mode'],c['heat_flux_W_m2'],'export',c['export_kg'],'vent',c['vent_kg'],'electric_MJ',c['refrigerator_J']/1e6)


if __name__=='__main__':main()
