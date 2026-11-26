"""Freeze coupled thermal evidence without relabeling failed or transient cases."""
import hashlib,json,zipfile
from pathlib import Path
import numpy as np
from investigations.length_sizing.provenance import canonical_inputs
from investigations.model_evidence.archive import digest,environment
from .warm_coupled_report import HERE,ROOT,NAMES


def contents(path):
    # Early snapshots recorded absolute component paths. Normalize only names;
    # preserve the evaluated bytes and the original archive itself.
    prefix=str(Path.cwd())+'/'
    with zipfile.ZipFile(path) as z:
        return {n.removeprefix(prefix):z.read(n) for n in z.namelist()}


def primary_hash(entries):
    chunks=[]
    for name,data in sorted(entries.items()):
        if not name.startswith('atmo_scoops/') or not name.endswith('.py'):continue
        if name=='atmo_scoops/transient/inputs.py':data=canonical_inputs(data)
        chunks.append(name.encode()+data)
    return hashlib.sha256(b''.join(chunks)).hexdigest()


def freeze():
    manifest=HERE/'warm_coupled_evidence.json'
    if manifest.exists():raise FileExistsError('Preserve evaluated warm-loop evidence')
    archives={name:HERE/('warm_coupled_'+name+'source.zip') for name in ('uncached_','cached_','')}
    sources={str(p):digest(p) for p in archives.values()};rows={};files=[]
    table=json.loads((HERE/'warm_coupled_results.json').read_text())
    for name in NAMES:
        folder=ROOT/name;req=json.loads((folder/'input.json').read_text());summary=json.loads((folder/'summary.json').read_text())
        archive=archives['uncached_' if name=='first' else 'cached_' if name=='cached' else '']
        entries=contents(archive)
        if primary_hash(entries)!=req['model_sha256']:raise ValueError('Wrong evaluated primary equations: '+name)
        mapping={}
        for raw,sha in req['component_sha256'].items():
            path=raw.removeprefix(str(Path.cwd())+'/');selected=path
            if name=='pass3' and path.endswith('/warm_coupled_report.py'):selected='analysis_history/pass3_report.py'
            if selected not in entries or hashlib.sha256(entries[selected]).hexdigest()!=sha:
                raise ValueError('Missing exact recorded component bytes: '+name+' '+raw)
            mapping[path]=selected
        if name in ('pass2','pass3'):
            prev=ROOT/('tight' if name=='pass2' else 'pass2')/'final_state.json';state=json.loads(prev.read_text())
            if req['seed_sha256']!=digest(prev):raise ValueError('Changed carry source')
            if req['initial_state']!=state['base'] or req['initial_warm_state']!=state['warm']:
                raise ValueError('Reset carried physical inventory')
        resolved='error' not in summary
        if resolved and summary['audits']['forward_integrations']!=1:raise ValueError('Hidden cycle iteration')
        rows[name]=dict(resolved=resolved,conditional_cycle_constraints_passed=table['cases'][name].get('conditional_cycle_constraints_passed',False),
            qualified=False,operating_payoff_days=None,source_archive=str(archive),component_archive_paths=mapping)
        files += [p for p in sorted(folder.iterdir()) if p.suffix=='.json']
    base=json.loads((ROOT/'pass3/input.json').read_text())
    restored=json.loads((ROOT/'restored/input.json').read_text())
    if base['initial_warm_state']!=restored['initial_warm_state'] or base['config']!=restored['config']:
        raise ValueError('Reserve correction silently changed thermal state or hardware')
    np.testing.assert_array_equal(np.asarray(base['initial_state'])[:35],np.asarray(restored['initial_state'])[:35])
    correction=json.loads((ROOT/'correction.json').read_text())
    if not rows['restored']['conditional_cycle_constraints_passed']:raise ValueError('No closed coupled case')
    if rows['analytic']['conditional_cycle_constraints_passed']:raise ValueError('Lost failed conservation audit')
    if rows['first']['resolved'] or rows['cached']['resolved'] or rows['final_refined']['resolved']:
        raise ValueError('Do not relabel retained runtime failures')
    files += [ROOT/'correction.json',HERE/'warm_coupled_report.py',HERE/'warm_coupled_evidence.py']
    files += [HERE/('warm_coupled'+s) for s in ('_results.json','_curves.npz','.png','.svg')]
    manifest.write_text(json.dumps(dict(canonical_equation_sha256=restored['model_sha256'],environment=environment(),source_files=sources,
        scope='Historical conditional development evidence. No current-equation, hardware-qualified or delivered-payoff acceptance.',
        checkpoints={str(ROOT):dict(original_validation=dict(cases=rows,exact_thermal_handoffs=True,external_reserve_correction=correction,
            qualified=False,operating_payoff_days=None),artifact_files={str(p):digest(p) for p in files})}),indent=2)+'\n')
    print(json.dumps(rows,indent=2))


if __name__=='__main__':freeze()
