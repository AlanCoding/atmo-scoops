"""Run exactly one cycle from archived physical code in an isolated process."""
import argparse,json,os,subprocess,sys,tempfile,zipfile
from pathlib import Path
from investigations.model_evidence.archive import ROOT,HERE,MANIFEST,historical_check,environment

PROGRAM='''
import json,sys
sys.path.insert(0,sys.argv[1])
from atmo_scoops.transient.io import read_result,write_trajectory
from atmo_scoops.transient.cycle import simulate
assert sys.argv[1] in __import__('atmo_scoops').__file__
config=read_result(sys.argv[2])['inputs']
result=simulate(config,samples=501)
write_trajectory(sys.argv[3],result)
print(json.dumps(dict(feasible=result['feasible'],days=result['diagnostic_payoff_days'],audits=result['audits'])))
'''

def main():
    p=argparse.ArgumentParser();p.add_argument('folder');p.add_argument('--output',type=Path,required=True)
    p.add_argument('--allow-environment-drift',action='store_true');p.add_argument('--import-check-only',action='store_true');a=p.parse_args()
    historical_check(a.folder);manifest=json.loads(MANIFEST.read_text())
    drift=environment()!=manifest['environment']
    if drift and not a.allow_environment_drift:raise RuntimeError('Dependency versions changed; explicit drift acknowledgement required')
    folder=ROOT/a.folder
    from .fixtures import entry,read_regression
    source=folder/('selected_replay.json.gz' if (folder/'selected_replay.json.gz').exists() or entry(folder/'selected_replay.json.gz') else 'replay.json.gz')
    if a.output.exists() or a.output.with_suffix(a.output.suffix+'.gz').exists():raise FileExistsError('Refusing to overwrite evidence')
    with tempfile.TemporaryDirectory(prefix='atmo-historical-') as temp:
        with zipfile.ZipFile(HERE/'primary_source.zip') as z:
            for name in z.namelist():
                if not name.startswith('atmo_scoops/') or '..' in Path(name).parts:raise ValueError('Invalid source archive member')
            z.extractall(temp)
        source_input=Path(temp)/'replay_input.json'
        source_input.write_text(json.dumps({'inputs':read_regression(source)['inputs']}))
        code=PROGRAM
        if a.import_check_only:code="import sys;sys.path.insert(0,sys.argv[1]);import atmo_scoops;assert sys.argv[1] in atmo_scoops.__file__;print(atmo_scoops.__file__)"
        completed=subprocess.run([sys.executable,'-c',code,temp,str(source_input),str(a.output.resolve())],cwd=temp,env={**os.environ,'PYTHONPATH':temp},timeout=360,check=True)
    if not a.import_check_only:
        a.output.with_suffix('.provenance.json').write_text(json.dumps(dict(source=str(source),archive_sha256=manifest['source_files']['investigations/model_evidence/primary_source.zip'],environment=environment(),environment_drift=drift,forward_integrations=1),indent=2)+'\n')
if __name__=='__main__':main()
