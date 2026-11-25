"""Freeze the complete scenario set, without calling failed closure feasible."""
import json,zipfile,hashlib
from pathlib import Path
from investigations.model_evidence.archive import ROOT,digest,environment
from investigations.coupled_sizing.evaluate import model_hash
from .run import CASES

FOLDER=Path('results/transient/robustness');HERE=Path('investigations/robustness')
def check():
    report=json.loads((ROOT/HERE/'results.json').read_text())
    assert set(report['cases'])==set(CASES)
    keys={};max_energy=0.;max_mass=0.
    for name in CASES:
        folder=ROOT/FOLDER/name
        req=json.loads((folder/'input.json').read_text());s=json.loads((folder/'summary.json').read_text())
        key=req.pop('key')
        assert hashlib.sha256(json.dumps(req,sort_keys=True).encode()).hexdigest()==key
        assert key==s['key'] and req['model_sha256']==s['model_sha256']==model_hash()
        assert 'error' not in s,(name,s.get('error'))
        assert s['audits']['forward_integrations']==1
        assert s['audits']['species_kg']<1e-4 and s['audits']['energy_MJ']<.01
        assert s['audits']['min_gas_kg']>-.0001
        max_energy=max(max_energy,s['audits']['energy_MJ']);max_mass=max(max_mass,s['audits']['species_kg'])
        keys[name]=report['cases'][name]['hardware_signature']
    normal=keys['nominal']
    assert all(k==normal for n,k in keys.items() if not n.startswith('design_holdout'))
    assert keys['design_holdout']==keys['design_holdout_dense']!=normal
    assert report['cases']['nominal']['repeat_cycle_feasible']
    assert not report['cases']['density_high']['repeat_cycle_feasible']
    assert report['cases']['density_high']['impulse_error_Ns']<0
    assert report['cases']['density_low']['impulse_error_Ns']>0
    numerical=report['numerical_regularization_comparison']
    assert abs(numerical['payoff_change_days'])<.001
    return dict(status='study_completed',cases=len(CASES),unresolved_numerical_trials=0,
        maximum_energy_residual_MJ=max_energy,maximum_species_residual_kg=max_mass,
        qualified=False,meaning='Conserved one-cycle sensitivity study; closure failures retained, not promoted to repeated-flight acceptance')

def freeze():
    manifest=ROOT/HERE/'evidence.json';archive=ROOT/HERE/'primary_source.zip'
    if manifest.exists() or archive.exists():raise FileExistsError('Evidence is immutable')
    validation=check()
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in sorted((ROOT/'atmo_scoops').rglob('*.py')):
            i=zipfile.ZipInfo(p.relative_to(ROOT).as_posix(),date_time=(1980,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,p.read_bytes())
    files={str(p.relative_to(ROOT)):digest(p) for p in (ROOT/FOLDER).rglob('*') if p.is_file() and p.name in ('input.json','summary.json','curves.npz')}
    p=ROOT/HERE/'results.json';files[str(p.relative_to(ROOT))]=digest(p)
    data=dict(canonical_equation_sha256=model_hash(),environment=environment(),source_files={str(archive.relative_to(ROOT)):digest(archive)},
        checkpoints={str(FOLDER):dict(original_validation=validation,artifact_files=files)})
    manifest.write_text(json.dumps(data,indent=2)+'\n');return validation

def freeze_restart():
    prior=json.loads((ROOT/HERE/'evidence.json').read_text())
    folder=FOLDER/'numerical_restart';s=json.loads((ROOT/folder/'summary.json').read_text())
    assert s['model_sha256']==prior['canonical_equation_sha256']==model_hash()
    assert s['numerical_check_passed'] and s['feasible']
    destination=ROOT/HERE/'restart_evidence.json'
    if destination.exists():raise FileExistsError('Evidence is immutable')
    data={k:prior[k] for k in ('canonical_equation_sha256','environment','source_files')}
    paths=[folder/n for n in ('input.json','summary.json','curves.npz')]+[HERE/'navigation.json']
    validation=dict(status='passed',numerical_check_passed=True,payoff_change_days=s['payoff_change_days'],qualified=False)
    data['checkpoints']={str(folder):dict(original_validation=validation,artifact_files={str(p):digest(ROOT/p) for p in paths})}
    destination.write_text(json.dumps(data,indent=2)+'\n');return validation

if __name__=='__main__':
    import sys
    print(json.dumps(freeze_restart() if '--freeze-restart' in sys.argv else freeze() if '--freeze' in sys.argv else check(),indent=2))
