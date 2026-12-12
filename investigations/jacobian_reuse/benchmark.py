"""Bounded restart comparison; identical evaluation-cache contents for both arms.

Retain exact center/trial/half-step records from the saved converged campaign,
but remove all full-step Jacobian probes. Import only the FIRST anchor's J.
Baseline regenerates derivative probes; reuse skips only that known anchor.
Every other requested Jacobian is freshly differentiated. No nearby transport.
"""
import argparse,json,shutil,time
from pathlib import Path
import numpy as np
from investigations.ammonia_fins.release import Forward,main as optimize
from investigations.jacobian_reuse.cache import digest,output_names

ROOT=Path(__file__).resolve().parents[2]
LOCAL=ROOT/'.local-artifacts/jacobian_reuse'
ARCHIVE=LOCAL/'archive'
SEED=Path(__file__).with_name('seed.json')


def bootstrap():
    """Regenerate the source campaign from the compact tracked seed, once.

    This setup cost is deliberately excluded from restart savings; it creates
    both the matrices and exact evaluations a previous completed run supplies.
    """
    if ARCHIVE.exists():raise ValueError('Preserve an existing archive; choose a clean experiment root')
    (ARCHIVE/'cycles').mkdir(parents=True)
    shutil.copy2(SEED,ARCHIVE/'cycles/initial.json')
    optimize(['--base',str(SEED),'--label','archive','--scratch-dir',str(ARCHIVE),
              '--output-dir',str(ARCHIVE),'--workers','8','--budget','32',
              '--max-stages','1','--maxiter','4','--apogee-window-km','1000'])


def prepare():
    LOCAL.mkdir(parents=True,exist_ok=True)
    archived=json.loads((ARCHIVE/'jacobians.json').read_text())
    records={tuple(r['x']):r for p in (ARCHIVE/'cycles').glob('*.json')
             if not (r:=json.loads(p.read_text())).get('error')}
    base=records[tuple(archived[0]['x'])]
    if not base['feasible']:raise ValueError('Need a feasible actual-cycle start')
    (LOCAL/'base.json').write_text(json.dumps(base,indent=2)+'\n')
    imp=LOCAL/'import';imp.mkdir(exist_ok=True);(imp/'cycles').mkdir(exist_ok=True)
    for i,r in enumerate(records.values()):(imp/'cycles'/f'archived_{i:03}.json').write_text(json.dumps(r))
    f=Forward(base,0,1,imp,jacobian_cache=LOCAL/'seed_jacobians')
    try:
        J=f.jac(np.array(base['x'][1:]))
        np.testing.assert_array_equal(J,archived[0]['jacobian'])
        assert f.sequence==0
        value=f.values(base);second=records[tuple(archived[1]['x'])]
        delta=np.array(second['x'][1:])-np.array(base['x'][1:])
        error=f.values(second)-(value+J@delta)
        nearby=dict(objective_error_days=float(error[0]),equality_errors=error[1:4].tolist(),
                    maximum_inequality_error=float(max(abs(error[4:]))),
                    largest_error_output=output_names(base)[4+int(np.argmax(abs(error[4:])))],
                    actual_min_inequality=float(min(f.values(second)[4:])))
    finally:f.close()
    probes=set()
    for row in archived:
        for i,step in enumerate(row['steps']):
            x=list(row['x']);x[i+1]+=step;probes.add(tuple(x))
    kept={x:r for x,r in records.items() if x not in probes}
    removed=set(records)&probes
    for mode in ['fresh','reuse']:
        folder=LOCAL/mode
        if folder.exists():raise ValueError('Benchmark directory exists; preserve prior evidence or use a new experiment')
        (folder/'cycles').mkdir(parents=True)
        for i,r in enumerate(kept.values()):(folder/'cycles'/f'common_{i:03}.json').write_text(json.dumps(r))
    shutil.copytree(LOCAL/'seed_jacobians',LOCAL/'reused_jacobians')
    summary=dict(start_x=base['x'],start_days=base['diagnostic_payoff_days'],
        model_sha256=base['model_sha256'],imported_J_exactly_matches_archived=True,
        imported_anchors=1,common_cached_points=len(kept),removed_full_step_probes=len(removed),
        common_cache_sha256=digest(sorted((list(x),digest(r)) for x,r in kept.items())),
        setup='Restart with accepted/trial/half-step records retained; full-step derivative probes pruned in BOTH arms. Only the first exact anchor matrix is imported.',
        nearby_transport_screen=nearby)
    (LOCAL/'setup.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2))


def run(mode):
    folder=LOCAL/mode
    if mode=='warm' and not folder.exists():
        shutil.copytree(ARCHIVE/'cycles',folder/'cycles')
    if (folder/(mode+'_termination.json')).exists():raise ValueError('Preserve completed run; do not overwrite timing')
    args=['--base',str(LOCAL/'base.json'),'--label',mode,'--scratch-dir',str(folder),
          '--output-dir',str(folder),'--workers','8','--budget','32','--max-stages','1',
          '--maxiter','4','--apogee-window-km','1000']
    if mode=='reuse':args+=['--jacobian-cache',str(LOCAL/'reused_jacobians')]
    start=time.monotonic()
    try:optimize(args)
    finally:
        (folder/'invocation.json').write_text(json.dumps(dict(argv=args,wall_seconds=time.monotonic()-start),indent=2)+'\n')


def validate():
    """One independent tighter cycle when both optimized input vectors match."""
    from investigations.ammonia_fins import run as runner
    from atmo_scoops.transient.ammonia_fins import FinLoop
    fresh=json.loads((LOCAL/'fresh/fresh_selected.json').read_text())
    reused=json.loads((LOCAL/'reuse/reuse_selected.json').read_text())
    from investigations.jacobian_reuse.cache import request
    if request(fresh)!=request(reused):raise ValueError('Different endpoints need two independent validations')
    runner.EVIDENCE=LOCAL/'validation';runner.EVIDENCE.mkdir(parents=True,exist_ok=True)
    tight=runner.evaluate(reused['x'],'tight10',spec=FinLoop(**reused['loop']),
        allocation=reused['allocation'],nodes=10,tight=True,
        integrator=reused['inputs']['design']['integrator'],save_history=False)
    if tight.get('error') or not tight['feasible']:raise ValueError('Tighter replay failed physical gates')
    f=Forward(json.loads((LOCAL/'base.json').read_text()),0,1,LOCAL/'validation')
    try:v=f.values(tight)
    finally:f.close()
    if max(abs(v[1:4]))>=.002 or min(v[4:])<-.002:raise ValueError('Tighter replay failed search closure tolerance')
    print(json.dumps(dict(tight_days=tight['diagnostic_payoff_days'],
        eq=v[1:4].tolist(),minimum_inequality=float(min(v[4:])),
        capture_fraction=tight['capture_fraction']),indent=2))


if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('action',choices=['bootstrap','prepare','fresh','reuse','warm','validate']);a=p.parse_args()
    if a.action=='bootstrap':bootstrap()
    elif a.action=='prepare':prepare()
    elif a.action=='validate':validate()
    else:run(a.action)
