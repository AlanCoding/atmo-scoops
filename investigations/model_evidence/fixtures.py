"""Explicit compact historical fixtures; never a live simulation-cache substitute."""
import argparse,copy,gzip,hashlib,json,subprocess,tempfile,zipfile,sys
from pathlib import Path
import numpy as np
from atmo_scoops.transient.io import read_result as full_read_result
ROOT=Path(__file__).resolve().parents[2]
REGISTER=ROOT/'investigations/model_evidence/fixtures/register.json'
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def entries():return json.loads(REGISTER.read_text())['files'] if REGISTER.exists() else {}
def entry(path):
 p=Path(path);p=p if p.is_absolute() else ROOT/p
 try:key=p.relative_to(ROOT).as_posix()
 except ValueError:return None
 if key.endswith('.json'):key+='.gz'
 return entries().get(key)
def read_regression(path):
 e=entry(path)
 if e is None:return full_read_result(path)
 p=ROOT/e['fixture']
 if sha(p)!=e['fixture_sha256']:raise ValueError('Compact fixture changed: '+str(p))
 r=json.loads(gzip.decompress(p.read_bytes()))
 if r['_regression_fixture']['original_sha256']!=e['original_sha256']:raise ValueError('Original provenance mismatch')
 return r
def verify_replacement(path,original_sha):
 e=entry(path)
 if e is None or e['original_sha256']!=original_sha:raise ValueError('Missing or mismatched historical artifact: '+str(path))
 read_regression(path)
 return e

def compact(r,original_sha,tolerance=None):
 """Retain exact metadata, endpoints, extrema and sampled curves.

 No new integration/audit pass is inferred. Original integrated audit extrema
 and every non-history field are retained byte-value-equivalently in JSON.
 """
 out=copy.deepcopy(r);t=np.asarray(r['time_s']);n=len(t);columns=[];paths=[];stats={}
 def walk(v,path=()):
  if isinstance(v,dict):
   for k,w in v.items():walk(w,path+(k,))
  elif isinstance(v,list) and len(v)==n and path!=('time_s',):
   a=np.asarray(v)
   if a.dtype.kind not in 'biuf':raise ValueError('Unknown temporal field '+str(path))
   flat=a.reshape(n,-1).astype(float);columns.append(flat);paths.append(path)
   stats['/'.join(path)]={k:val.tolist() for k,val in dict(min=flat.min(0),max=flat.max(0),first=flat[0],last=flat[-1],integral=np.trapezoid(flat,t,axis=0),positive_variation=np.maximum(np.diff(flat,axis=0),0).sum(0),negative_variation=np.minimum(np.diff(flat,axis=0),0).sum(0)).items()}
 walk(r);A=np.concatenate(columns,axis=1);span=np.ptp(A,axis=0);scale=np.where(span>0,span,1.);A=(A-A[0])/scale
 keep={0,n-1};keep.update(np.argmin(A,axis=0));keep.update(np.argmax(A,axis=0))
 # Preserve both sides of discrete switches and saved event times.
 for j in range(A.shape[1]):
  if len(np.unique(A[:,j]))<=3:
   idx=np.flatnonzero(np.diff(A[:,j]));keep.update(idx);keep.update(idx+1)
 for ev in r.get('events',[])+r.get('reserve_events',[]):
  if isinstance(ev,dict):
   for k,x in ev.items():
    if k.endswith('_s') and isinstance(x,(int,float)):
     q=int(np.searchsorted(t,x));keep.update([max(0,q-1),min(n-1,q)])
 # Uniform time sampling plus dense collection/feed interval; keep extrema
 # and discontinuities exactly, without pretending to retain every waveform.
 keep.update(np.searchsorted(t,np.linspace(t[0],t[-1],601)).clip(0,n-1))
 keep.update(np.searchsorted(t,np.arange(max(t[0],-200),min(t[-1],700),1.)).clip(0,n-1))
 for x in (-r['inputs']['design']['burn_s']/2,r['inputs']['design']['burn_s']/2,r['inputs']['design']['pump_stop_s']):
  q=int(np.searchsorted(t,x));keep.update([max(0,q-1),min(n-1,q)])
 ix=np.array(sorted(keep));maxerr=0.
 for path in paths:
  v=r;dest=out
  for key in path[:-1]:v=v[key];dest=dest[key]
  dest[path[-1]]=[v[path[-1]][int(i)] for i in ix]
 for j in range(A.shape[1]):maxerr=max(maxerr,float(np.max(abs(np.interp(t,t[ix],A[ix,j])-A[:,j]))))
 out['time_s']=t[ix].tolist()
 c=r['inputs']['capabilities'];warm=np.asarray(r['history']['warm_K'])
 hold=c['tank_heat_W']*np.maximum((warm+20)/70-1,0)/c['carnot_fraction']/1e6
 stats['derived/holding_MW']={'integral':[float(np.trapezoid(hold,t))]}
 out['_regression_fixture']=dict(original_sha256=original_sha,original_samples=n,retained_samples=len(ix),
  max_range_normalized_interpolation_error=maxerr,tolerance=tolerance,full_history_statistics=stats,
  scope='Compact historical regression fixture, not a full trajectory, fresh replay or live cache.')
 return out

def reproduce(path,output,timeout=300,allow_environment_drift=False):
 e=entry(path)
 if e is None or not e.get('source_archive'):raise ValueError('No registered frozen source')
 from .archive import environment
 current_environment=environment();drift=current_environment!=e['environment']
 if drift and not allow_environment_drift:raise ValueError('Dependency environment changed; acknowledge drift explicitly')
 archive=ROOT/e['source_archive']
 if sha(archive)!=e['source_archive_sha256']:raise ValueError('Archived source changed')
 output=Path(output).resolve()
 if output.exists():raise FileExistsError(output)
 output.parent.mkdir(parents=True,exist_ok=True)
 with tempfile.TemporaryDirectory(prefix='atmo-fixture-replay-') as temp:
  with zipfile.ZipFile(archive) as z:
   for name in z.namelist():
    if '..' in Path(name).parts or Path(name).is_absolute():raise ValueError('Unsafe archive')
   z.extractall(temp)
  config=Path(temp)/'input.json';config.write_text(json.dumps(read_regression(path)['inputs']))
  code="import json,sys;from atmo_scoops.transient.cycle import simulate;from atmo_scoops.transient.io import write_trajectory;assert sys.argv[1] in __import__('atmo_scoops').__file__;r=simulate(json.load(open(sys.argv[2])),samples=501);write_trajectory(sys.argv[3],r)"
  subprocess.run([sys.executable,'-c',code,temp,str(config),str(output)],cwd=temp,timeout=timeout,check=True)
 if not output.exists():output=output.with_suffix(output.suffix+'.gz')
 output.with_suffix('.provenance.json').write_text(json.dumps(dict(original_sha256=e['original_sha256'],source_archive=e['source_archive'],source_archive_sha256=e['source_archive_sha256'],environment=current_environment,environment_drift=drift,forward_integrations=1),indent=2)+'\n')
 return output
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('path');p.add_argument('--output',required=True);p.add_argument('--allow-environment-drift',action='store_true');a=p.parse_args();print(reproduce(a.path,a.output,allow_environment_drift=a.allow_environment_drift))
