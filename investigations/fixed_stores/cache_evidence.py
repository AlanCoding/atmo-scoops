"""Record an exact-function acceleration replay without relaxing any tolerance."""
import json,zipfile
from pathlib import Path
from investigations.model_evidence.archive import digest,environment
from investigations.coupled_sizing.evaluate import model_hash

HERE=Path('investigations/fixed_stores')
ROOT=Path('results/transient/fixed_stores/closure')


def freeze():
    manifest=HERE/'cache_evidence.json';archive=HERE/'cache_source.zip'
    if manifest.exists() or archive.exists():raise FileExistsError('Preserve exact replay')
    a=json.loads((ROOT/'restored/summary.json').read_text())
    b=json.loads((ROOT/'cache_replay/summary.json').read_text())
    request=json.loads((ROOT/'cache_replay/input.json').read_text())
    keys=set(a)-{'seconds'}
    if keys!=set(b)-{'seconds'} or any(a[k]!=b[k] for k in keys):raise ValueError('Cached replay changed a result')
    if request['primary_sha256']!=model_hash():raise ValueError('Primary equations changed')
    p=HERE/'coupled_model.py'
    if request['component_sha256'][str(p.resolve())]!=digest(p):raise ValueError('Cached runtime changed')
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        info=zipfile.ZipInfo(str(p),date_time=(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
        z.writestr(info,p.read_bytes())
    files=[ROOT/n/f for n in ('restored','cache_replay') for f in ('input.json','summary.json')]
    report=dict(exact_all_summary_states_and_results=True,primary_equations_unchanged=True,
        original_seconds=a['seconds'],cached_seconds=b['seconds'],rhs_evaluations=b['audits']['rhs_evaluations'],
        qualified=False,operating_payoff_days=None,
        reproduction='Extract closure_source.zip, then overlay cache_source.zip; use the recorded identical initial states/config')
    manifest.write_text(json.dumps(dict(canonical_equation_sha256=model_hash(),environment=environment(),
        source_files={str(p):digest(p) for p in (HERE/'closure_source.zip',archive)},
        checkpoints={str(ROOT/'cache_replay'):dict(original_validation=report,
        artifact_files={str(p):digest(p) for p in files})}),indent=2)+'\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':freeze()
