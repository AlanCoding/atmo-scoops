"""Freeze capacity-limited processing results without promoting a new payoff."""
import argparse,hashlib,json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path('results/transient/cryogenic_drawdown')
HERE=Path('investigations/cryogenic_process')


def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,default=HERE/'drawdown_results.json');a=p.parse_args()
    if a.output.exists():raise FileExistsError('Preserve completed evidence')
    names=['baseline','one_bar','five_bar','one_bar_refined'];rows=[];sources={}
    digest=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
    for name in names:
        root=ROOT/name;r=json.loads((root/'summary.json').read_text());request=json.loads((root/'input.json').read_text())
        if 'error' in r:raise ValueError(f'Unresolved run: {name}')
        if digest(root/'processing.npz')!=r['curves_sha256']:raise ValueError('Altered curves')
        for f in ('summary.json','input.json','processing.npz'):
            sources[str(root/f)]=digest(root/f)
        if not r['feasible']:raise ValueError('Report expects equation-feasible comparisons; inspect failure explicitly')
        start=r['stations'][0]['receiver_kg'];stop=r['stations'][-1]['receiver_kg']
        rows.append(dict(case=name,dry_kg=r['dry_kg'],product_kg=r['net_liquid_kg'],
            receiver_start_kg=start,receiver_at_processing_stop_kg=stop,
            product_fraction_of_processing_inventory=r['net_liquid_kg']/start,
            residual_fraction_of_processing_inventory=stop/start,
            processing_stop_Pa=r['stations'][-1]['pressure_Pa'],
            receiver_release=r['receiver_release'],plant_MJ=r['plant_MJ'],
            refrigerator_MJ=r['refrigerator_MJ'],product_booster_MJ=r['product_booster_MJ'],
            diagnostic_days=r['equation_only_diagnostic_days'],
            max_processing_MW=r['max_processing_MW'],peak_warm_K=r['max_warm_K'],
            closure=r['closure'],audits=r['audits'],seconds=r['seconds'],
            atmospheric_admission_fraction=r['capture_fraction'],stations=r['stations']))
        if name!='baseline':
            base=json.loads((ROOT/'baseline'/'summary.json').read_text())
            for key in ('hardware_masses_kg','hardware_packages_m3'):
                if r[key]!=base[key]:raise ValueError('Hardware changed in purported unchanged-hardware comparison')
    base,one,five,fine=rows
    deltas={k:fine[k]-one[k] for k in ('product_kg','plant_MJ','processing_stop_Pa','diagnostic_days')}
    if abs(deltas['product_kg'])>.01 or abs(deltas['plant_MJ'])>.1:
        raise ValueError('Tighter replay did not substantiate comparison')
    files=[HERE/f for f in ('drawdown_run.py','drawdown_report.py','duty_map.py','duty_1bar.npz','duty_1bar.json','duty_5bar.npz','duty_5bar.json')]
    sources.update({str(f):digest(f) for f in files})
    result=dict(scope='One forward cycle with installed hardware fixed. Finite product electricity replaces the reduced duty. Pure-product separation, hardware UA/package and zero-boiloff remain conditional.',
        qualified=False,new_payoff_days=None,primary_model_changed=False,
        cases=rows,tighter_replay_deltas=deltas,source_files=sources,
        primary_model_sha256=request['primary_model_sha256'],
        primary_source_archive=request['primary_source_archive'],
        model_equation_feasible_all=True,
        distinction='Atmospheric admission is unchanged; incomplete product recovery is an explicit vent loss, not a periodic-inventory failure. Equations passing does not qualify the replacement plant hardware.')
    a.output.write_text(json.dumps(result,indent=2)+'\n')
    fig,axes=plt.subplots(3,1,figsize=(10,9),sharex=True,constrained_layout=True)
    labels=['Saved reduced plant','Finite train: 1 bar','Finite train: 5 bar'];colors=['#626b73','#b45d2e','#187e8e']
    for row,label,color in zip(rows[:3],labels,colors):
        z=np.load(ROOT/row['case']/'processing.npz');t=z['time_s']/60
        mask=(t>=10)&(t<=72)
        axes[0].semilogy(t[mask],z['receiver_Pa'][mask],label=label,color=color,lw=1.7)
        axes[1].plot(t[mask],z['liquid_kg_s'][mask],color=color,lw=1.7)
        axes[2].plot(t[mask],z['cumulative_product_kg'][mask],color=color,lw=1.7)
    axes[0].set_ylabel('Main receiver pressure, Pa');axes[0].set_ylim(.01,6000);axes[0].legend(fontsize=9)
    axes[1].set_ylabel('Liquid production, kg/s')
    axes[2].set_ylabel('Accumulated product, kg');axes[2].set_xlabel('Time after perigee, min')
    for ax in axes:
        ax.axvspan(70,72,color='#c7cbd0',alpha=.4);ax.grid(alpha=.2);ax.set_xlim(10,72)
    axes[0].text(69.8,300,'Processing stops\nventing begins',ha='right',fontsize=9)
    axes[2].text(11,3300,f"Unprocessed at 70 min: {base['receiver_at_processing_stop_kg']:.2f} / {one['receiver_at_processing_stop_kg']:.2f} / {five['receiver_at_processing_stop_kg']:.2f} kg",fontsize=9)
    fig.suptitle('Finite refrigeration changes the drawdown, with the same installed power\n15.64 MW product-processing limit; existing coast compressor and warm loop retained',fontsize=12)
    fig.savefig(a.output.with_suffix('.png'),dpi=180);plt.close(fig)
    print(json.dumps({k:v for k,v in result.items() if k!='source_files'},indent=2))

if __name__=='__main__':main()
