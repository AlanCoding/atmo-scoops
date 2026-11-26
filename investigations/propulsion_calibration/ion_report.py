"""Compact replay evidence and an explicitly separate analytic Isp worksheet."""
import argparse,json,zipfile
from pathlib import Path
import numpy as np
from atmo_scoops.transient.io import read_result
from investigations.coupled_sizing.evaluate import model_hash
from investigations.model_evidence.archive import digest,environment
from .coupled import SOURCE
from .ion_worksheet import optimum,evaluate

HERE=Path('investigations/propulsion_calibration');ROOT=Path('results/transient/ion_propulsion')


def paper():
    source=json.loads(SOURCE.read_text());values=np.linspace(1000,5000,161)
    r=dict(scope='Fixed-duty analytic sensitivity, not coupled accepted designs',
        source_sha256=digest(SOURCE),other_efficiency=.8,retained_other_fraction=.2,
        optima={n:optimum(source,atomic=n=='atomic') for n in ('molecular','atomic')},
        curves={n:[evaluate(source,float(x),atomic=n=='atomic') for x in values] for n in ('molecular','atomic')})
    (HERE/'ion_paper.json').write_text(json.dumps(r,indent=2)+'\n')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'svg.fonttype':'none','font.size':10})
    fig,ax=plt.subplots(1,3,figsize=(13,4.5),layout='constrained')
    for n,color in [('molecular','#206a9d'),('atomic','#a75820')]:
        rows=r['curves'][n];o=r['optima'][n]
        ax[0].plot(values,[100*p['capability']['eta_thruster'] for p in rows],color=color,label=n.title()+' ions')
        ax[1].plot(values,[p['capability']['electrical_J_per_Ns']/1000 for p in rows],color=color)
        ax[2].plot(values,[p['paper_payoff_days'] for p in rows],color=color)
        ax[2].scatter([o['isp_s']],[o['paper_payoff_days']],color=color,zorder=3)
        ax[2].annotate(f"{o['isp_s']:,.0f} s / {o['paper_payoff_days']:.1f} d",(o['isp_s'],o['paper_payoff_days']),
                       xytext=(8,12 if n=='atomic' else -20),textcoords='offset points',color=color,fontsize=9)
    ax[0].set(ylabel='Total thrust efficiency (%)',title='Conditional capability',ylim=(0,85));ax[0].legend(loc='lower right',fontsize=9)
    ax[1].set(ylabel='Electrical kJ per N·s',title='Power cost of impulse')
    ax[2].set(ylabel='Paper payoff (days)',title='Includes propellant consumption',ylim=(280,650))
    for a in ax:
        a.axvline(source['inputs']['design']['isp_s'],color='.5',ls=':',lw=1)
        a.set(xlabel='Specific impulse (s)',xlim=(1000,5000));a.grid(alpha=.2)
    fig.suptitle('Ionization changes the Isp trade — fixed-duty worksheet, not a new optimum spacecraft',fontsize=12)
    fig.savefig(HERE/'ion_isp.png',dpi=160);fig.savefig(HERE/'ion_isp.svg')
    p=HERE/'ion_isp.svg';p.write_text('\n'.join(s.rstrip() for s in p.read_text().splitlines())+'\n')
    plt.close(fig)
    print(json.dumps(r['optima'],indent=2))


def freeze():
    destination=HERE/'ion_evidence.json';archive=HERE/'ion_source.zip'
    if destination.exists() or archive.exists():raise FileExistsError('Preserve completed evidence')
    summaries={};curves={};inputs={};names=sorted(p.name for p in ROOT.iterdir() if p.is_dir())
    for n in names:
        folder=ROOT/n;req=json.loads((folder/'input.json').read_text());r=json.loads((folder/'summary.json').read_text())
        if 'error' in r:raise ValueError('Unresolved run '+n)
        if req['model_sha256']!=model_hash() or req['source_sha256']!=digest(SOURCE):raise ValueError('Changed primary/basis')
        # Only these four modules execute the capability worksheet/cycle run.
        # Report/plot scripts may be completed after the forward evaluations.
        for name in ('coupled.py','ion_budget.py','ion_run.py','budget.py'):
            p=str(HERE/name)
            if digest(p)!=req['component_sha256'].get(p,req['component_sha256'].get(str(Path(p).resolve()))):raise ValueError('Changed runtime component '+p)
        d=req['config']['design'];result=read_result(folder/'cycle.json.gz');t=np.asarray(result['time_s']);h=result['history']
        burn=np.abs(t)<=d['burn_s']/2
        demand=result['hardware']['propellant_reference_kg']/d['burn_s']
        r['feed_min_demand_ratio']=float(min(np.asarray(h['feed_capacity_kg_s'])[burn])/demand)
        r['receiver_peak_Pa']=float(np.max(np.asarray(h['pressure_Pa'])[:,4]))
        r['reserve_initial_kg']=d['gas_reserve_kg'];r['reserve_initial_K']=d['gas_initial_K']
        r['capture_fraction']=1-r['closure']['missed_capture_kg']/(sum(r['ledger_final']['in_'+s] for s in ('N2','O2','Ar'))+r['closure']['missed_capture_kg'])
        r['propellant_kg']=sum(r['ledger_final']['prop_'+s] for s in ('N2','O2','Ar'))
        r['thrust_electric_GJ']=r['thrust_MW']*d['burn_s']/1000
        c=req['config']['capabilities'];r['retained_thrust_GJ']=r['thrust_electric_GJ']*(1-c['eta_thruster'])*c['retained_thruster_loss']
        summaries[n]=r;inputs[n]=req
        requested=np.r_[np.linspace(t[0],t[-1],1001),np.linspace(-150,150,301),[-d['burn_s']/2,0,d['burn_s']/2]]
        ix=np.unique(np.clip(np.searchsorted(t,requested),0,len(t)-1))
        curves[n+'_time_s']=t[ix]
        for k in ('warm_K','SOC','buffer_kg','buffer_K','buffer_Pa','pressure_Pa','feed_capacity_kg_s','valve_transfer_kg_s','reserve_valve_open'):
            if k in h:curves[n+'_'+k]=np.asarray(h[k])[ix]
    accepted=[n for n in names if n=='fixed' or n.endswith('_restored') or n.endswith('_tight')]
    for n in accepted:
        if not summaries[n]['equation_constraints_passed']:raise ValueError('Unclosed case '+n)
    for n in ('atomic','molecular'):
        nominal=summaries[n+'_restored'];tight=summaries[n+'_tight']
        if abs(nominal['diagnostic_payoff_days']-tight['diagnostic_payoff_days'])>.001:raise ValueError('Refinement mismatch')
    report=dict(cases=summaries,qualified=False,operating_payoff_days=None,
                source_payoff_days=summaries['fixed']['diagnostic_payoff_days'],
                scope='Fixed-orbit resized capability comparisons; changed matching pressure is explicit. Not measured air-thruster performance.')
    (HERE/'ion_results.json').write_text(json.dumps(report,indent=2)+'\n');np.savez_compressed(HERE/'ion_curves.npz',**curves)
    runtime=sorted(Path('atmo_scoops').rglob('*.py'))+sorted(HERE.glob('*.py'))
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in runtime:
            info=zipfile.ZipInfo(str(p),date_time=(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,p.read_bytes())
    files=[ROOT/n/f for n in names for f in ('input.json','summary.json')]+list(ROOT.glob('*_correction.json'))
    files+=[SOURCE,HERE/'ion_results.json',HERE/'ion_curves.npz',HERE/'ion_paper.json',HERE/'ion_isp.svg',HERE/'ion_isp.png']
    manifest=dict(canonical_equation_sha256=model_hash(),environment=environment(),source_files={str(archive):digest(archive)},
        checkpoints={str(ROOT):dict(original_validation=dict(accepted_equation_cases=accepted,qualified=False,operating_payoff_days=None),
        artifact_files={str(p):digest(p) for p in files})})
    destination.write_text(json.dumps(manifest,indent=2)+'\n')


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--freeze',action='store_true');a=p.parse_args()
    if a.freeze:freeze()
    else:paper()
