"""Finite-horizon outcomes; do not promote carried inventory into steady payoff."""
import json,hashlib,zipfile
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from investigations.coupled_sizing.evaluate import model_hash
from investigations.model_evidence.archive import ROOT,digest,environment

HERE=Path('investigations/multi_pass');FOLDER=Path('results/transient/multi_pass')

def report():
    result={};fig,axs=plt.subplots(2,2,figsize=(11,7),layout='constrained')
    for name,col in (('density','#b45309'),('sunlight','#2563eb')):
        r=json.loads((ROOT/FOLDER/name/'report.json').read_text());assert r['passes_completed']==5
        rows=r['rows'];first=np.array(rows[0]['physical_state']['initial']);states=np.array([first]+[s['physical_state']['terminal_after_offload'] for s in rows]);x=np.arange(6)
        for i,row in enumerate(rows):
            assert row['audits']['forward_integrations']==1
            assert row['same_hardware_as_source'] and row['model_sha256']==model_hash()
            if i:assert row['physical_state']['initial']==rows[i-1]['physical_state']['terminal_after_offload']
            assert max(abs(np.array(row['cumulative_species_residual_kg'])))<1e-4
            assert abs(row['cumulative_energy_residual_MJ'])<.01
        assert rows[0]['nominal_reproduction']==dict(payoff_delta_days=0.,product_delta_kg=0.,rhs_delta=0)
        initial_reserve=sum(first[35:38]);reserve=states[:,35:38].sum(axis=1)-initial_reserve
        result[name]=dict(passes=5,per_pass_capture=[s['capture_fraction'] for s in rows],
            reserve_change_kg=reserve.tolist(),battery_change_GJ=((states[:,25]-first[25])/1000).tolist(),
            warm_change_GJ=((states[:,26]-first[26])/1000).tolist(),
            minimum_feed_ratio=[s['minimum_feed_ratio'] for s in rows],burn_s=[s['controls']['burn_s'] for s in rows],
            max_species_residual_kg=max(max(abs(np.array(s['cumulative_species_residual_kg']))) for s in rows),
            max_energy_residual_MJ=max(abs(s['cumulative_energy_residual_MJ']) for s in rows),
            cumulative_impulse_error_Ns=rows[-1]['cumulative_impulse_error_Ns'],
            all_modeled_physical_limits_satisfied=all(not s['failed_physical_limits'] for s in rows),
            complete_collection_every_pass=all(s['margins']['full_capture']>=0 for s in rows),
            offloaded_species_kg=r['offloaded_species_kg'],offloaded_total_kg=sum(r['offloaded_species_kg']),
            final_reserve_species_drift_kg=(states[-1,35:38]-first[35:38]).tolist(),
            nominal_reproduction=rows[0]['nominal_reproduction'],operating_payoff_days=None)
        axs[0,0].plot(x,reserve,'o-',color=col,label=name)
        axs[0,1].plot(x,(states[:,25]-first[25])/1000,'o-',color=col,label=name)
        axs[1,0].plot(np.arange(1,6),100*np.array(result[name]['per_pass_capture']),'o-',color=col)
        axs[1,1].plot(np.arange(1,6),result[name]['minimum_feed_ratio'],'o-',color=col)
    axs[0,0].set(title='Reserve drift, actual state carried',ylabel='Change from original inventory (kg)')
    axs[0,1].set(title='Battery deficit and recovery',ylabel='Change from original energy (GJ)')
    axs[1,0].set(title='Collection remains a separate constraint',ylabel='Incident air captured (%)');axs[1,0].axhline(99.9,color='gray',ls=':',label='99.9% target')
    axs[1,1].set(title='Feed capacity during each burn',ylabel='Minimum capacity / requested flow');axs[1,1].axhline(1,color='gray',ls=':')
    for ax in axs.flat:ax.set_xlabel('Completed pass');ax.set_xticks(range(6));ax.grid(alpha=.2)
    axs[0,0].legend();axs[1,0].legend(fontsize=8)
    fig.suptitle('Five forward passes: fixed hardware, no state resets',fontsize=14);fig.savefig(ROOT/HERE/'response.png',dpi=150);plt.close(fig)
    result['scope']='Reduced fixed-orbit finite-horizon test. Density-known burn-duration feedback only; no unpaid perigee maneuver, probabilistic guarantee or repeated-cycle payoff.'
    (ROOT/HERE/'results.json').write_text(json.dumps(result,indent=2)+'\n');return result

def freeze():
    manifest=ROOT/HERE/'evidence.json';archive=ROOT/HERE/'primary_source.zip'
    if manifest.exists() or archive.exists():raise FileExistsError('Immutable evidence already exists')
    r=report()
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in sorted((ROOT/'atmo_scoops').rglob('*.py')):
            i=zipfile.ZipInfo(p.relative_to(ROOT).as_posix(),date_time=(1980,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,p.read_bytes())
    files={str(p.relative_to(ROOT)):digest(p) for p in (ROOT/FOLDER).rglob('*') if p.is_file() and p.name in ('input.json','summary.json','curves.npz','report.json')}
    files[str(HERE/'results.json')]=digest(ROOT/HERE/'results.json')
    validation=dict(status='completed',forward_passes=10,physical_state_carried=True,hardware_resized=False,qualified=False,
        maximum_species_residual_kg=max(r[n]['max_species_residual_kg'] for n in ('density','sunlight')),
        maximum_energy_residual_MJ=max(r[n]['max_energy_residual_MJ'] for n in ('density','sunlight')))
    data=dict(canonical_equation_sha256=model_hash(),environment=environment(),source_files={str(HERE/'primary_source.zip'):digest(archive)},
        checkpoints={str(FOLDER):dict(original_validation=validation,artifact_files=files)})
    manifest.write_text(json.dumps(data,indent=2)+'\n');return validation

if __name__=='__main__':
    import sys
    print(json.dumps(freeze() if '--freeze' in sys.argv else report(),indent=2))
