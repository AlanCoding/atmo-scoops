"""Freeze the optional gas-obstacle penalty, refinement and local ring screen."""
import json,zipfile
from pathlib import Path
from investigations.coupled_sizing.evaluate import model_hash
from investigations.model_evidence.archive import digest,environment

HERE=Path('investigations/fixed_stores');ROOT=Path('results/transient/fixed_stores/manifold')


def freeze():
    manifest=HERE/'manifold_evidence.json';archive=HERE/'manifold_source.zip'
    if manifest.exists() or archive.exists():raise FileExistsError('Preserve manifold evidence')
    names=('m0','m1','m3','m3_tight');reports={}
    rows={n:json.loads((ROOT/n/'summary.json').read_text()) for n in names}
    requests={n:json.loads((ROOT/n/'input.json').read_text()) for n in names}
    for n in names:
        req=requests[n];r=rows[n]
        if req['primary_sha256']!=model_hash():raise ValueError('Primary equations changed')
        for name in ('coupled_model.py','coupled_hardware.py','model.py','routing.py','accumulator.py','manifold_gas.py','manifold_replay.py'):
            p=HERE/name
            if req['component_sha256'][str(p.resolve())]!=digest(p):raise ValueError('Runtime changed: '+name)
        if 'error' in r:raise ValueError('Retain unresolved case before freezing accepted comparison: '+n)
        if not r['equation_constraints_passed']:raise ValueError('Cycle does not close: '+n)
        for key in ('initial_state','initial_cooling_state_MJ'):
            if req[key]!=requests['m0'][key]:raise ValueError('Changed initial state')
        if r['dry_kg']!=rows['m0']['dry_kg']:raise ValueError('Changed hardware')
        reports[n]=dict(equation_constraints_passed=True,diagnostic_payoff_days=r['diagnostic_payoff_days'],
            added_obstacle_electric_MJ=sum(r['added_obstacle_electric_MJ']),qualified=False,operating_payoff_days=None)
    before=json.loads(Path('results/transient/fixed_stores/closure/cache_replay/summary.json').read_text())
    shared=set(before)-{'seconds'}
    if any(before[k]!=rows['m0'][k] for k in shared):raise ValueError('Default-disabled behavior changed')
    difference=rows['m3_tight']['diagnostic_payoff_days']-rows['m3']['diagnostic_payoff_days']
    if abs(difference)>.001:raise ValueError('Three-times penalty not resolution-stable')
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in sorted(Path('atmo_scoops').rglob('*.py'))+sorted(HERE.glob('*.py')):
            info=zipfile.ZipInfo(str(p),date_time=(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
            z.writestr(info,p.read_bytes())
    files=[ROOT/n/f for n in names for f in ('input.json','summary.json')]
    files+=[HERE/f for f in ('manifold_gas_input.json','manifold_gas_input.npz','manifold_gas_results.json',
                            'trunk_packing_input.json','trunk_packing_results.json','trunk_packing.png','trunk_packing.svg')]
    report=dict(default_disabled_exact=True,states_and_hardware_fixed=True,cases=reports,
        three_times_refinement_difference_days=difference,qualified=False,operating_payoff_days=None)
    manifest.write_text(json.dumps(dict(canonical_equation_sha256=model_hash(),environment=environment(),
        source_files={str(archive):digest(archive)},checkpoints={str(ROOT):dict(original_validation=report,
        artifact_files={str(p):digest(p) for p in files})}),indent=2)+'\n')
    print(json.dumps(report,indent=2))


if __name__=='__main__':freeze()
