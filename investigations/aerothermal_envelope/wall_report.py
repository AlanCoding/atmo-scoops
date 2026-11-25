"""Archive the finite-wall comparison and plot its own thermal/drag history."""
import json
import zipfile
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from investigations.coupled_sizing.evaluate import model_hash
from investigations.model_evidence.archive import ROOT,digest,environment

HERE=Path('investigations/aerothermal_envelope')
FOLDER=Path('results/transient/exterior_wall')


def main():
    manifest=ROOT/HERE/'wall_evidence.json';archive=ROOT/HERE/'wall_primary_source.zip'
    if manifest.exists() or archive.exists():raise FileExistsError('Historical evidence is immutable')
    cases={}
    for p in (ROOT/FOLDER).rglob('summary.json'):
        r=json.loads(p.read_text());assert r['model_sha256']==model_hash()
        assert 'error' not in r and r['hardware_equal']
        assert r['audits']['species_kg']<1e-6 and r['audits']['energy_MJ']<1e-3
        assert r['audits']['forward_integrations']==1
        cases[str(p.parent.relative_to(ROOT/FOLDER))]=r
    base=cases['baseline_1e-08'];a=cases['restored/wall_1e-08'];b=cases['restored/wall_2e-09']
    assert base['feasible'] and a['feasible'] and b['feasible']
    assert not cases['wall_1e-08']['feasible']
    delta=b['operating_payoff_days']-a['operating_payoff_days'];assert abs(delta)<1e-4
    result=dict(cases=cases,tighter_minus_nominal_days=delta,
                restored_minus_default_days=b['operating_payoff_days']-base['operating_payoff_days'],
                qualified=False,scope='Periodic passive isolated-wall hypothesis on unchanged installed hardware, adjusted burn and explicit -0.45kg reserve preload. Not a material, insulation or aerothermal qualification.')
    (ROOT/HERE/'wall_results.json').write_text(json.dumps(result,indent=2)+'\n')
    curve=np.load(ROOT/FOLDER/'restored/wall_2e-09/wall_curves.npz');t=curve['time_s']/60
    fig,axs=plt.subplots(2,2,figsize=(11,7),layout='constrained')
    axs[0,0].plot(t,curve['wall_K'],color='#167f91');axs[0,0].set(ylabel='Wall temperature (K)',title='Full orbit',xlabel='Minutes from perigee')
    axs[0,1].plot(t,curve['wall_K'],color='#167f91');axs[0,1].set(xlim=(-5,10),ylabel='Wall temperature (K)',title='Atmospheric pass',xlabel='Minutes from perigee')
    axs[1,0].plot(t,curve['wall_heat_MW'],color='#cb7136');axs[1,0].set(xlim=(-5,10),ylabel='Aerodynamic heat (MW)',xlabel='Minutes from perigee')
    axs[1,1].plot(t,curve['skin_force_N']/1000,color='#6955a4');axs[1,1].set(xlim=(-5,10),ylabel='Side shear (kN)',xlabel='Minutes from perigee')
    for ax in axs.flat:ax.grid(alpha=.2)
    fig.suptitle('Finite side-wall comparison · isolated inner-face limit\nConditional frozen-air laminar boundary; no leading-edge or material qualification',fontsize=12)
    fig.savefig(ROOT/HERE/'wall_cycle.png',dpi=150);plt.close(fig)
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in sorted((ROOT/'atmo_scoops').rglob('*.py')):z.write(p,p.relative_to(ROOT))
    files={str(p.relative_to(ROOT)):digest(p) for p in (ROOT/FOLDER).rglob('*') if p.is_file() and p.name in ('input.json','summary.json','curves.npz','wall_curves.npz')}
    for name in ('wall_results.json','wall_cycle.png'):files[str(HERE/name)]=digest(ROOT/HERE/name)
    validation=dict(status='periodic-isolated-wall-comparison',qualified=False,nominal_and_tighter_feasible=True,delta_days=delta,
                    exported_physical_coordinates=41,primary_integrations_per_input=1)
    data=dict(canonical_equation_sha256=model_hash(),environment=environment(),source_files={str(HERE/'wall_primary_source.zip'):digest(archive)},
              checkpoints={str(FOLDER):dict(original_validation=validation,artifact_files=files)})
    manifest.write_text(json.dumps(data,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k!='cases'},indent=2))


if __name__=='__main__':main()
