"""Preserve direct/table/refined comparisons, including infeasible sizing trials."""
import hashlib,json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from atmo_scoops.transient.io import read_result
from investigations.coupled_sizing.evaluate import model_hash
from investigations.model_evidence.archive import environment

HERE=Path('investigations/slit_tail');ROOT=Path('results/transient/slit_table')


def main():
    dst=HERE/'table_evidence.json'
    if dst.exists():raise FileExistsError('Historical table evidence is immutable')
    digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    source=model_hash();cases={};checks={}
    common=[HERE/'table_run.py',HERE/'table_validate.py',HERE/'table_validation.json',
            Path('results/properties/air_heos.npz'),Path('results/transient/slit_tail/bounded/fixed_air_pressure_1e-08/input.json')]
    for folder in sorted(ROOT.iterdir()):
        p=folder/'summary.json'
        if not p.exists():raise ValueError(f'Unfinished requested case: {folder}')
        row=json.loads(p.read_text());inp=json.loads((folder/'input.json').read_text())
        if inp['model_sha256']!=source:raise ValueError('Mixed primary versions')
        paths=common+[folder/'input.json',p]
        if 'error' not in row:
            paths.append(folder/'curves.npz')
            if row['audits']['forward_integrations']!=1:raise ValueError('Unexpected cycle iteration')
        validation={k:row[k] for k in ('feasible','qualified','operating_payoff_days') if k in row}
        if 'error' in row:validation['error']=row['error']
        checks[str(folder)]=dict(original_validation=validation,artifact_files={str(p):digest(p) for p in paths})
        cases[folder.name]=row
    oldp=Path('results/transient/slit_tail/bounded/fixed_air_pressure_1e-08/summary.json')
    old=json.loads(oldp.read_text());a=cases['1e-08'];b=cases['2e-09']
    fields=('diagnostic_payoff_days','net_liquid_kg','capture_fraction','shaft_MJ','plant_MJ')
    result=dict(cases=cases,direct_same_tolerance={k:a[k]-old[k] for k in fields},
                refinement={k:b[k]-a[k] for k in fields},source_direct_sha256=digest(oldp),
                scope='Finite-tolerance hydraulic comparison; infeasible arithmetic quotients are not payoffs.')
    (HERE/'table_results.json').write_text(json.dumps(result,indent=2)+'\n')
    fig,axes=plt.subplots(2,1,figsize=(10,7),sharex=True,constrained_layout=True)
    traces={}
    paths=[('power_only',Path('results/transient/blade_count/restored/cycle.json.gz'),'Power-only reference','#777777'),
           ('pressure',ROOT/'2e-09/cycle.json.gz','Physical pressure loss','#c24d37'),
           ('larger',ROOT/'front_1.3_1e-08/cycle.json.gz','30% larger first bank','#197b9b')]
    for name,path,label,color in paths:
        r=read_result(path);t=np.asarray(r['time_s']);h=r['history']
        data=dict(incident_kg_s=np.asarray(h['incident_kg_s']),admitted_kg_s=np.asarray(h['admitted_kg_s']),
                  pressure_Pa=np.asarray(h['pressure_Pa'])[:,0],suction_Pa=np.asarray(h['compressor_suction_Pa'])[:,0],gas_K=np.asarray(h['gas_K'])[:,0])
        peaks=[t[np.argmax(data[k])] for k in ('admitted_kg_s','pressure_Pa','gas_K')]
        grid=np.unique(np.r_[np.linspace(-200,250,901),[v for v in peaks if -200<=v<=250]])
        traces[name]=dict(time_s=grid.tolist(),**{k:np.interp(grid,t,v).tolist() for k,v in data.items()})
        v=traces[name]
        axes[0].plot(np.array(v['time_s'])/60,v['admitted_kg_s'],label=label,color=color)
        axes[1].plot(np.array(v['time_s'])/60,v['pressure_Pa'],label=label,color=color)
        if name=='pressure':
            axes[0].plot(grid/60,v['incident_kg_s'],color='black',ls=':',label='Incident atmosphere')
    for ax in axes:ax.grid(alpha=.2);ax.axvline(0,color='#777777',lw=.8);ax.legend(fontsize=9)
    axes[0].set_ylabel('Admitted gas, kg/s');axes[1].set_ylabel('First chamber pressure, Pa');axes[1].set_xlabel('Minutes from perigee')
    fig.suptitle('Pressure support falls while the front rack remains hot\nPressure-mode cases are not closed-cycle payoffs',fontsize=12)
    fig.savefig(HERE/'table_capture.png',dpi=180);plt.close(fig)
    traces_path=HERE/'table_capture.json';traces_path.write_text(json.dumps(traces,indent=2)+'\n')
    for check in checks.values():check['artifact_files'][str(traces_path)]=digest(traces_path)
    archive=Path('investigations/thermal_recovery/water_primary_source.zip')
    previous=json.loads(Path('investigations/thermal_recovery/water_evidence.json').read_text())
    if previous['canonical_equation_sha256']!=source or previous['source_files'][str(archive)]!=digest(archive):
        raise ValueError('Shared primary archive does not match')
    dst.write_text(json.dumps(dict(canonical_equation_sha256=source,environment=environment(),
        source_files={str(archive):digest(archive)},checkpoints=checks,
        scope='Uses the already frozen exact primary source; table and requests separately hashed. Plot traces sampled every 0.5 s plus retained extrema.'),indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='cases'},indent=2))


if __name__=='__main__':main()
