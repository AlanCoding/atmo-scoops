"""Freeze passage trials, including setup rejection and numerical failures."""
import hashlib,json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from atmo_scoops.transient.io import read_result
from investigations.coupled_sizing.evaluate import model_hash
from investigations.model_evidence.archive import environment

HERE=Path('investigations/slit_tail');ROOT=Path('results/transient/slit_passage')


def main():
    manifest=HERE/'passage_evidence.json'
    if manifest.exists():raise FileExistsError('Preserve historical evidence')
    sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    source=model_hash();archive=Path('investigations/thermal_recovery/water_primary_source.zip')
    prior=json.loads(Path('investigations/thermal_recovery/water_evidence.json').read_text())
    if prior['canonical_equation_sha256']!=source or prior['source_files'][str(archive)]!=sha(archive):
        raise ValueError('Shared exact primary archive does not match')
    checks={};cases={};traces={}
    common=[HERE/n for n in ('slip.py','slip_report.py','slip_results.json','passage_run.py','passage_report.py')]
    common += [Path('results/properties/air_heos.npz'),Path('results/transient/slit_table/front_1.3_1e-08/input.json'),
               Path('results/transient/slit_table/front_1.3_1e-08/summary.json')]
    fig,axes=plt.subplots(3,1,figsize=(10,9),sharex=True,constrained_layout=True)
    baseline=read_result('results/transient/slit_table/front_1.3_1e-08/cycle.json.gz')
    grid=np.arange(-240.,300.01,.5)
    for name,r,color in [('original',baseline,'#777777')]:
        t=np.array(r['time_s']);h=r['history']
        traces[name]=dict(time_s=grid.tolist(),**{k:np.interp(grid,t,np.asarray(h[k])[:,0] if k in ('gas_K','pressure_Pa') else h[k]).tolist() for k in ('incident_kg_s','admitted_kg_s','gas_K','pressure_Pa')})
    for path in sorted(ROOT.iterdir()):
        inp=path/'input.json';summ=path/'summary.json'
        if not summ.exists():raise ValueError(f'Unfinished trial: {path}')
        row=json.loads(summ.read_text());cfg=json.loads(inp.read_text());files=common+[inp,summ]
        if cfg['model_sha256']!=source:raise ValueError('Mixed primary equations')
        if 'error' not in row:
            files.append(path/'curves.npz');r=read_result(path/'cycle.json.gz');t=np.array(r['time_s']);h=r['history']
            if r['audits']['forward_integrations']!=1:raise ValueError('Unexpected shooting')
            pump=np.array(h['pump_kg_s'])[:,0];j=int(np.argmax(pump))
            row['front_peak']=dict(time_s=float(t[j]),flow_kg_s=float(pump[j]),
                Re=float(h['rack_Re'][j][0]),Kn=float(h['rack_Kn'][j][0]),Mach=float(h['rack_pore_Mach'][j][0]),
                drop_fraction=float(h['rack_drop_Pa'][j][0]/h['pressure_Pa'][j][0]))
            row['receiver_peak_Pa']=float(np.max(np.asarray(h['pressure_Pa'])[:,4]))
            row['front_gas_peak_K']=float(np.max(np.asarray(h['gas_K'])[:,0]))
            row['front_rack_peak_K']=float(np.max(np.asarray(h['rack_K'])[:,0]))
            row['reserve_change_kg']=float(sum(row['closure']['gas_reserve_species_kg']))
            if path.name in ('factor4','factor8'):
                traces[path.name]=dict(time_s=grid.tolist(),**{k:np.interp(grid,t,np.asarray(h[k])[:,0] if k in ('gas_K','pressure_Pa') else h[k]).tolist() for k in ('incident_kg_s','admitted_kg_s','gas_K','pressure_Pa')})
        validation={k:row[k] for k in ('qualified','feasible','operating_payoff_days','error') if k in row}
        checks[str(path)]=dict(original_validation=validation,artifact_files={str(p):sha(p) for p in files})
        cases[path.name]=row
    for (name,v),color in zip(traces.items(),['#777777','#197c9a','#96723e']):
        label={'original':'Original passages, larger bank','factor4':'4× pitch and depth','factor8':'8× pitch and depth'}[name]
        for ax,key in zip(axes,('admitted_kg_s','pressure_Pa','gas_K')):
            ax.plot(grid/60,v[key],label=label,color=color)
    axes[0].plot(grid/60,traces['original']['incident_kg_s'],'k:',label='Incident atmosphere')
    axes[0].legend(fontsize=9,ncol=2)
    for ax,label in zip(axes,('Admission, kg/s','First chamber pressure, Pa','First chamber gas, K')):
        ax.set_ylabel(label);ax.grid(alpha=.2);ax.axvline(0,color='#777777',lw=.7)
    axes[-1].set_xlabel('Minutes from perigee')
    fig.suptitle('Paid passage length changes the capture history\nFinite-pressure trajectories; closure and applicability remain explicit',fontsize=12)
    fig.savefig(HERE/'passage_capture.png',dpi=170);plt.close(fig)
    traces_path=HERE/'passage_capture.json';traces_path.write_text(json.dumps(traces,indent=2)+'\n')
    report=dict(cases=cases,refinement=None,scope='Geometry continuation, not an optimization or validated staggered cooler.')
    a=cases.get('factor4',{});b=cases.get('factor4_refined',{})
    if a and b and 'error' not in a and 'error' not in b:
        report['refinement']={k:b[k]-a[k] for k in ('capture_fraction','net_liquid_kg','shaft_MJ','plant_MJ','diagnostic_payoff_days')}
    result=HERE/'passage_results.json';result.write_text(json.dumps(report,indent=2)+'\n')
    for v in checks.values():v['artifact_files'].update({str(p):sha(p) for p in (traces_path,result)})
    manifest.write_text(json.dumps(dict(canonical_equation_sha256=source,environment=environment(),
        source_files={str(archive):sha(archive)},checkpoints=checks),indent=2)+'\n')
    print(json.dumps(dict(cases={n:{k:v[k] for k in ('capture_fraction','dry_kg','reserve_change_kg','receiver_peak_Pa','front_gas_peak_K','front_rack_peak_K','front_peak','error','failed') if k in v} for n,v in cases.items()},refinement=report['refinement']),indent=2))


if __name__=='__main__':main()
