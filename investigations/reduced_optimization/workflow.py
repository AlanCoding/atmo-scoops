"""Bounded, explicit restoration -> SLSQP -> tighter replay.

This is process orchestration, never a cycle-within-cycle fixed-point solver.
"""
import hashlib
import argparse
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
from investigations.reduced_optimization.restore_seed import correction
ROOT=Path(__file__).resolve().parents[2]

def bounded_process(command, seconds, log, env=None):
    if seconds<=0:raise TimeoutError('Whole-workflow wall-clock budget exhausted')
    with Path(log).open('w') as stream:
        process=subprocess.Popen(command,cwd=ROOT,stdout=stream,stderr=subprocess.STDOUT,
                                 env=env,start_new_session=True)
        try:
            code=process.wait(timeout=seconds)
        except BaseException:
            # Kill the entire group: finite-difference workers must not survive.
            try:os.killpg(process.pid,signal.SIGKILL)
            except ProcessLookupError:pass
            process.wait()
            raise
        if code:raise RuntimeError(f'Phase failed with exit code {code}; see {log}')

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--source',type=Path,required=True,help='Saved measured Jacobian source')
    p.add_argument('--evaluation',type=int,required=True,help='Explicit 1-based expansion point')
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--fill-residual-Pa',type=float,default=20.)
    p.add_argument('--seconds',type=float,default=900.)
    p.add_argument('--evaluation-seconds',type=int,default=300)
    p.add_argument('--max-evaluations',type=int,default=20)
    p.add_argument('--maxiter',type=int,default=5)
    a=p.parse_args()
    if a.seconds<=0 or a.evaluation_seconds<1 or a.max_evaluations<1 or a.maxiter<1: p.error('Budgets must be positive')
    if a.evaluation<1 or not 0<=a.fill_residual_Pa<25:p.error('Invalid restoration target/index')
    out=a.output.resolve();out.mkdir(parents=True,exist_ok=True)
    if (out/'workflow.json').exists():raise ValueError('Use a fresh output directory')
    source=a.source.resolve();m=json.loads((source/'manifest.json').read_text())
    rows=json.loads((source/'evaluations.json').read_text())
    digest=hashlib.sha256(b''.join(p.relative_to(ROOT).as_posix().encode()+p.read_bytes() for p in sorted((ROOT/'atmo_scoops').rglob('*.py')))).hexdigest()
    if digest!=m['model_sha256']:raise ValueError('Measured Jacobian belongs to a different model; measure fresh probes first')
    # Reject before launching anything if a measured correction cannot be made.
    meta=correction(m,rows,a.evaluation-1,a.fill_residual_Pa)
    (out/'base.json').write_text(json.dumps(m['base'],indent=2)+'\n')
    (out/'bounds.json').write_text(json.dumps(m['bounds'])+'\n')
    status=dict(success=False,source=str(source),seed=meta,phase_records=[],
                budget_seconds=a.seconds,max_evaluations=a.max_evaluations)
    env=dict(os.environ,PYTHONPATH=str(ROOT),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',
             ATMO_EVALUATION_SECONDS=str(a.evaluation_seconds))
    started=time.monotonic()
    scripts=ROOT/'investigations/reduced_optimization'
    phases=[('restore',[sys.executable,str(scripts/'restore_seed.py'),'--source',str(source),
             '--output',str(out),'--evaluation',str(a.evaluation),'--fill-residual-Pa',str(a.fill_residual_Pa)]),
            ('optimize',[sys.executable,str(scripts/'run.py'),'--config',str(out/'base.json'),
             '--output',str(out),'--pressure','--start-x',json.dumps(meta['after_x']),
             '--bounds-file',str(out/'bounds.json'),'--rtol',str(m['base']['design']['rtol']),
             '--rack-step',str(m['steps'][0]),'--maxiter',str(a.maxiter),
             '--max-evaluations',str(a.max_evaluations)]),
            ('replay',[sys.executable,str(scripts/'replay.py'),str(out)])]
    try:
        for name,command in phases:
            record=dict(phase=name,status='running',command=command)
            status['phase_records'].append(record)
            (out/'workflow.json').write_text(json.dumps(status,indent=2)+'\n')
            before=time.monotonic()
            bounded_process(command,a.seconds-(before-started),out/f'{name}.log',env)
            record.update(status='passed',seconds=time.monotonic()-before)
        status['success']=True
    except Exception as exc:
        status.update(error=repr(exc),error_kind=type(exc).__name__)
        status['phase_records'][-1]['status']='failed'
    finally:
        status['seconds']=time.monotonic()-started
        (out/'workflow.json').write_text(json.dumps(status,indent=2)+'\n')
    print(json.dumps(status),flush=True)
    if not status['success']:raise SystemExit(1)

if __name__=='__main__':main()
