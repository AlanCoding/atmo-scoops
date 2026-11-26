"""Freeze exact source and named water-store comparisons; render their histories."""
import hashlib,json,zipfile
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from investigations.coupled_sizing.evaluate import model_hash
from investigations.model_evidence.archive import environment

ROOT=Path('results/transient/water_store');HERE=Path('investigations/thermal_recovery')
NAMES=('nominal','tighter','smaller','smaller_probe','smaller_restored','smaller_refined')


def main():
    dst=HERE/'water_evidence.json'
    if dst.exists():raise FileExistsError('Preserve reviewed evidence registry')
    digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    source=model_hash();checks={};rows={}
    common=[HERE/n for n in ('water_cycle.py','water_restore.py','water_screen.py','water_screen.json')]+[Path('investigations/propulsion_calibration/coupled_basis.json'),ROOT/'restoration.json']
    for name in NAMES:
        folder=ROOT/name;r=json.loads((folder/'summary.json').read_text());inp=json.loads((folder/'input.json').read_text())
        if 'error' in r or inp['model_sha256']!=source:raise ValueError('Missing/changed primary equation evidence')
        rows[name]=r
        paths=common+[folder/n for n in ('input.json','summary.json','curves.npz','warm.npz')]
        checks[str(folder)]=dict(original_validation={k:r[k] for k in ('feasible','qualified','operating_payoff_days')},artifact_files={str(p):digest(p) for p in paths})
    archive=HERE/'water_primary_source.zip'
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in sorted(Path('atmo_scoops').rglob('*.py')):
            info=zipfile.ZipInfo(str(p),date_time=(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,p.read_bytes())
    manifest=dict(canonical_equation_sha256=source,environment=environment(),source_files={str(archive):digest(archive)},checkpoints=checks,
        meaning='Exact optional warm-inventory equations; qualified false. Default generic model and published source preserved.')
    dst.write_text(json.dumps(manifest,indent=2)+'\n')
    report=dict(cases={n:{k:r[k] for k in ('feasible','operating_payoff_days','diagnostic_payoff_days','dry_kg','net_liquid_kg','capture_fraction','peak_warm_K','peak_warm_Pa','seconds','closure','audits')} for n,r in rows.items()},
        refined_difference_days=rows['tighter']['operating_payoff_days']-rows['nominal']['operating_payoff_days'],
        smaller_refined_difference_days=rows['smaller_refined']['operating_payoff_days']-rows['smaller_restored']['operating_payoff_days'])
    (HERE/'water_results.json').write_text(json.dumps(report,indent=2)+'\n')
    fig,axes=plt.subplots(2,1,figsize=(10,7),sharex=True,constrained_layout=True)
    old=np.load('results/transient/compressor_resized/full_restored/curves.npz')
    axes[0].plot(old['time_s']/60,old['warm_K'],color='#777777',ls='--',label='Generic store: 556 t')
    for n,label,col in [('tighter','Water 278 t + containment','#167b9b'),('smaller_refined','Water 223 t + containment','#ad5720')]:
        a=np.load(ROOT/n/'warm.npz');axes[0].plot(a['time_s']/60,a['temperature_K'],label=label,color=col)
        axes[1].plot(a['time_s']/60,a['pressure_Pa']/1e6,label=label,color=col)
    axes[0].axhline(450,color='#b72d40',lw=1,ls=':',label='Thermal limit')
    axes[1].axhline(3,color='#b72d40',lw=1,ls=':',label='Pressure rating')
    for ax in axes:
        ax.grid(alpha=.2);ax.axvline(0,color='#888888',lw=.8);ax.legend(loc='upper right',fontsize=9)
    axes[0].set_ylabel('Warm-store temperature, K');axes[1].set_ylabel('Water / isolated N₂ pressure, MPa')
    axes[1].set_xlabel('Minutes from perigee');axes[1].set_ylim(.8,3.2)
    fig.suptitle('Real-fluid warm storage: finite inventory and expansion\nDevelopment comparisons; radiator transport hardware remains conditional',fontsize=12)
    fig.savefig(HERE/'water_cycle.png',dpi=180);plt.close(fig)
    print(json.dumps({k:v for k,v in report.items() if k!='cases'},indent=2))

if __name__=='__main__':main()
