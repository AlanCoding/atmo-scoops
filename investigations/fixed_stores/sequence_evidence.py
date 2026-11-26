"""Freeze an explicitly carried, bounded thermal sequence, including failures."""
import argparse
import hashlib
import json
import zipfile
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from investigations.coupled_sizing.evaluate import model_hash
from investigations.model_evidence.archive import environment

HERE=Path('investigations/fixed_stores')


def freeze(folder, name):
    manifest=HERE/f'{name}_evidence.json'; archive=HERE/f'{name}_source.zip'
    if manifest.exists() or archive.exists():raise FileExistsError('Preserve sequence evidence')
    sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    request=json.loads((folder/'input.json').read_text())
    report=json.loads((folder/'summary.json').read_text())
    if request['primary_sha256']!=model_hash():raise ValueError('Primary source changed')
    runtime=('coupled_sequence.py','coupled_model.py','coupled_hardware.py','model.py','routing.py','accumulator.py')
    for n in runtime:
        p=HERE/n
        recorded=request['component_sha256'].get(str(p),request['component_sha256'].get(str(p.resolve())))
        if recorded!=sha(p):raise ValueError('Runtime source changed: '+str(p))
    done=[r for r in report['passes'] if 'error' not in r]
    for before,after in zip(done,done[1:]):
        np.testing.assert_array_equal(before['physical_state']['terminal_after_offload'],after['physical_state']['initial'])
        np.testing.assert_array_equal(before['cooling_terminal_state_MJ'],after['cooling_initial_state_MJ'])
        if before['hardware_signature']!=after['hardware_signature']:raise ValueError('Hardware changed')
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in sorted(Path('atmo_scoops').rglob('*.py'))+sorted(HERE.glob('*.py')):
            info=zipfile.ZipInfo(str(p),date_time=(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
            z.writestr(info,p.read_bytes())
    paths=[folder/'input.json',folder/'summary.json']+sorted(folder.glob('pass_*/summary.json'))+sorted(folder.glob('pass_*/profiles.npz'))
    validation=dict(completed_passes=len(done),requested_passes=report['requested_passes'],stop=report['stop'],
        exact_handoffs=True,hardware_unchanged=True,qualified=False,operating_payoff_days=None)
    registry=dict(canonical_equation_sha256=model_hash(),environment=environment(),source_files={str(archive):sha(archive)},
        checkpoints={str(folder):dict(original_validation=validation,artifact_files={str(p):sha(p) for p in paths})})
    manifest.write_text(json.dumps(registry,indent=2)+'\n')
    fig,axes=plt.subplots(2,2,figsize=(11,7),layout='constrained')
    for row in done:
        number=row['pass_number'];z=np.load(folder/f'pass_{number}'/'profiles.npz');t=z['time_s']/60
        for ax,key,column in [(axes[0,0],'cooling_local_K',0),(axes[0,1],'rack_K',1),
                              (axes[1,0],'pressure_Pa',4)]:
            ax.plot(t,z[key][:,column],label=f'Pass {number}')
        axes[1,1].plot(t,z['buffer_kg'],label=f'Pass {number}')
    axes[0,0].axhline(500,color='firebrick',ls=':',label='Declared local sizing limit')
    axes[0,0].set(ylabel='Rack 2 local coolant (K)',title='Hot-pass temperature is carried forward')
    axes[0,1].set(ylabel='Rack 2 mean solid (K)',title='Finite recovery, no reset')
    axes[1,0].set(ylabel='Main receiver pressure (Pa)',title='A changed cold state changes filling')
    axes[1,1].set(ylabel='Thruster reserve gas (kg)',title='Reserve mass also carries between passes')
    for ax in axes.flat:ax.set_xlabel('Minutes from perigee');ax.grid(alpha=.2);ax.legend(fontsize=8)
    fig.suptitle('Carried fixed-store cycles — development evidence, no accepted payoff')
    fig.savefig(HERE/f'{name}.png',dpi=150);plt.close(fig)
    print(json.dumps(validation,indent=2))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('folder',type=Path);p.add_argument('name');a=p.parse_args()
    freeze(a.folder,a.name)
