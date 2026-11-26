"""Freeze the external two-coordinate closure correction and its refined replay."""
import json
import zipfile
from pathlib import Path
import numpy as np
from investigations.coupled_sizing.evaluate import model_hash
from investigations.model_evidence.archive import digest,environment
from .closure_correction import residual

HERE=Path('investigations/fixed_stores')
ROOT=Path('results/transient/fixed_stores/closure')


def freeze():
    manifest=HERE/'closure_evidence.json';archive=HERE/'closure_source.zip'
    if manifest.exists() or archive.exists():raise FileExistsError('Preserve closure evidence')
    names=('base','mass','temperature','restored','restored_tight')
    requests=[json.loads((ROOT/n/'input.json').read_text()) for n in names]
    rows=[json.loads((ROOT/n/'summary.json').read_text()) for n in names]
    correction=json.loads((ROOT/'correction.json').read_text())
    for request,row in zip(requests,rows):
        if request['primary_sha256']!=model_hash():raise ValueError('Primary source changed')
        for name in ('coupled_model.py','coupled_hardware.py','model.py','routing.py','accumulator.py','closure_probe.py'):
            p=HERE/name
            sha=request['component_sha256'].get(str(p),request['component_sha256'].get(str(p.resolve())))
            if sha!=digest(p):raise ValueError('Runtime changed: '+name)
        if 'error' in row:raise ValueError('Unresolved closure probe')
        if row['dry_kg']!=rows[0]['dry_kg']:raise ValueError('Changed hardware')
        np.testing.assert_array_equal(request['initial_cooling_state_MJ'],requests[0]['initial_cooling_state_MJ'])
        untouched=np.r_[0:35,39:40]
        np.testing.assert_array_equal(np.array(request['initial_state'])[untouched],np.array(requests[0]['initial_state'])[untouched])
    a,b=rows[-2:]
    if not all(r['equation_constraints_passed'] for r in (a,b)):raise ValueError('Restoration did not close')
    if abs(a['net_liquid_kg']-b['net_liquid_kg'])>.002:raise ValueError('Product not resolution stable')
    if abs(a['diagnostic_payoff_days']-b['diagnostic_payoff_days'])>.001:raise ValueError('Payoff not resolution stable')
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in sorted(Path('atmo_scoops').rglob('*.py'))+sorted(HERE.glob('*.py')):
            info=zipfile.ZipInfo(str(p),date_time=(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
            z.writestr(info,p.read_bytes())
    files=[ROOT/'correction.json']+[ROOT/n/f for n in names for f in ('input.json','summary.json')]
    report=dict(hardware_unchanged=True,unperturbed_states_unchanged=True,forward_probes=3,
        external_corrections=1,refined_replays=1,equation_constraints_passed=True,
        scaled_condition=correction['scaled_condition'],reserve_residual=residual(a).tolist(),
        diagnostic_payoff_days=a['diagnostic_payoff_days'],refined_payoff_days=b['diagnostic_payoff_days'],
        qualified=False,operating_payoff_days=None)
    manifest.write_text(json.dumps(dict(canonical_equation_sha256=model_hash(),environment=environment(),
        source_files={str(archive):digest(archive)},checkpoints={str(ROOT):dict(original_validation=report,
        artifact_files={str(p):digest(p) for p in files})}),indent=2)+'\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':freeze()
