"""Run a current investigation against explicitly verified archived physics."""
import argparse,json,os,subprocess,sys,tempfile,zipfile
from pathlib import Path
from .archive import HERE,MANIFEST,ROOT,digest,environment

PROGRAM='''
import runpy,sys
sys.path.insert(0,sys.argv[1]);sys.path.insert(1,sys.argv[2])
import atmo_scoops
assert sys.argv[1] in atmo_scoops.__file__
module=sys.argv[3]
if sys.argv[4]=='fixtures':
 from investigations.model_evidence.fixtures import read_regression
 import atmo_scoops.transient.io as io
 io.read_result=read_regression
sys.argv=[module,*sys.argv[5:]]
runpy.run_module(module,run_name='__main__')
'''

def run(module,args=(),*,capture=False,timeout=360,manifest_path=MANIFEST,regression_fixtures=False):
    manifest=json.loads(Path(manifest_path).read_text())
    if environment()!=manifest['environment']:raise RuntimeError('Archived dependency fingerprint changed')
    sources=manifest['source_files']
    if len(sources)!=1:raise ValueError('Require one explicit physical-source archive')
    name,sha=next(iter(sources.items()));archive=ROOT/name
    if digest(archive)!=sha:raise ValueError('Archive changed')
    with tempfile.TemporaryDirectory(prefix='atmo-command-') as temp:
        with zipfile.ZipFile(archive) as z:
            if any(not n.startswith('atmo_scoops/') or '..' in Path(n).parts for n in z.namelist()):raise ValueError('Invalid archive member')
            z.extractall(temp)
        return subprocess.run([sys.executable,'-c',PROGRAM,temp,str(ROOT),module,'fixtures' if regression_fixtures else 'full',*map(str,args)],
            cwd=ROOT,env={**os.environ,'OPENBLAS_NUM_THREADS':'1','OMP_NUM_THREADS':'1'},
            timeout=timeout,check=True,capture_output=capture,text=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('module');p.add_argument('args',nargs=argparse.REMAINDER)
    p.add_argument('--timeout',type=int,default=360);p.add_argument('--manifest',type=Path,default=MANIFEST);a=p.parse_args()
    run(a.module,a.args,timeout=a.timeout,manifest_path=a.manifest)
