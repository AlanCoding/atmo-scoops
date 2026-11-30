"""Immutable historical evidence; deliberately separate from live cache gates."""
import argparse,hashlib,json,platform,zipfile
from importlib.metadata import version
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).resolve().parent
MANIFEST=HERE/'manifest.json'

def digest(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def environment():
    import cantera as ct
    import pymsis
    data={}
    for name in ('airNASA9.yaml','nasa_gas.yaml'):
        path=next(Path(p)/name for p in ct.get_data_directories() if (Path(p)/name).exists())
        data[name]=digest(path)
    for path in Path(pymsis.__file__).parent.glob('*.par'):data['pymsis/'+path.name]=digest(path)
    return dict(python=platform.python_version(),**{n:version(n) for n in ('numpy','scipy','cantera','CoolProp','pymsis')},data_sha256=data)

def historical_check(folder,*,root=ROOT,manifest_path=MANIFEST):
    """Verify original evidence, never grant current-equation acceptance."""
    manifest=json.loads(Path(manifest_path).read_text());entry=manifest['checkpoints'][str(folder)]
    replacements=[]
    for name,sha in {**manifest['source_files'],**entry['artifact_files']}.items():
        path=Path(root)/name
        if not path.exists() and Path(root).resolve()==ROOT:
            from .fixtures import verify_replacement
            verify_replacement(path,sha);replacements.append(name)
        elif digest(path)!=sha:raise ValueError(f'Historical evidence changed: {name}')
    return dict(entry['original_validation'],validation_kind='historical compact fixture integrity' if replacements else 'historical artifact integrity',compact_replacements=replacements,
        current_equation_replay=False,source_equation_sha256=manifest['canonical_equation_sha256'])

def freeze():
    from investigations.coupled_sizing.checkpoint import check
    from investigations.reduced_optimization.check_checkpoint import check as reduced_check
    from investigations.reserve_sizing.checkpoint import check as reserve_check
    from investigations.length_sizing.provenance import equation_hash
    from atmo_scoops.transient.io import read_result
    if MANIFEST.exists():raise FileExistsError('Historical manifest is immutable; create another named archive for later physics')
    checks={
        'results/transient/coupled_sizing/pressure1025':check('results/transient/coupled_sizing/pressure1025'),
        'results/transient/apogee_sizing/optimization':check('results/transient/apogee_sizing/optimization'),
        'results/transient/map_validation/pressure1025':check('results/transient/map_validation/pressure1025'),
        'results/transient/reduced_optimization/dynamic_skin_closed':reduced_check('results/transient/reduced_optimization/dynamic_skin_closed'),
        'results/transient/reserve_sizing':reserve_check(),
    }
    length='results/transient/length_sizing/10.4';r=read_result(ROOT/length/'replay.json.gz')
    assert r['feasible'] and r['audits']['forward_integrations']==1
    checks[length]=dict(status='passed',payoff_days=r['operating_payoff_days'],numerical_solver_success=False,
        kind='derived length continuation and independent replay; not an optimized length')
    archive=HERE/'primary_source.zip'
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in sorted((ROOT/'atmo_scoops').rglob('*.py')):
            info=zipfile.ZipInfo(p.relative_to(ROOT).as_posix(),date_time=(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
            z.writestr(info,p.read_bytes())
    result=dict(canonical_equation_sha256=equation_hash(),environment=environment(),
        source_files={archive.relative_to(ROOT).as_posix():digest(archive)},checkpoints={},
        meaning='Verified historical evidence. Live caches and current-equation acceptance keep their original strict fingerprints.')
    for folder,report in checks.items():
        files={}
        for path in (ROOT/folder).rglob('*'):
            rel=path.relative_to(ROOT/folder).as_posix()
            # Named evidence only; no per-evaluation caches or regenerated trials.
            keep=rel in ('termination.json','manifest.json','family.json','selected_config.json','selected_summary.json','replay.json.gz','replay_summary.json','selected_replay.json.gz','restored1/config.json','restored1/summary.json')
            if path.is_file() and keep:files[path.relative_to(ROOT).as_posix()]=digest(path)
        result['checkpoints'][folder]=dict(original_validation=report,artifact_files=files)
    MANIFEST.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({f:historical_check(f) for f in checks},indent=2))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--freeze',action='store_true');p.add_argument('--check');a=p.parse_args()
    if a.freeze:freeze()
    elif a.check:print(json.dumps(historical_check(a.check),indent=2))
    else:p.error('Choose --freeze or --check')
