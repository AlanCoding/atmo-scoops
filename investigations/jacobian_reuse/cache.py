"""Strict, opt-in persisted outer Jacobians. No nearby-point transport.

A cache entry has a content checksum, exact request/input identity, named scaled
outputs, finite-difference probe identities, and an exact value anchor. Rejection
means fresh differentiation, never accepting a surrogate constraint value.
"""
import hashlib,json,platform
from pathlib import Path
import numpy as np

SCHEMA=1
ROOT=Path(__file__).resolve().parents[2]


def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()


def implementation_identity():
    import scipy,CoolProp
    sources={}
    # Conservative invalidation includes the entire investigation compiler chain.
    # A later dependency map may narrow this only with evidence.
    for folder,suffixes in [('atmo_scoops',{'.py','.json','.csv','.npz','.npy'}),('investigations',{'.py'})]:
        for path in sorted((ROOT/folder).rglob('*')):
            if path.is_file() and path.suffix in suffixes:
                sources[path.relative_to(ROOT).as_posix()]=hashlib.sha256(path.read_bytes()).hexdigest()
    return dict(sources_sha256=digest(sources),python=platform.python_version(),
                numpy=np.__version__,scipy=scipy.__version__,CoolProp=CoolProp.__version__,
                CoolProp_revision=CoolProp.__gitrevision__,platform=platform.machine())


def request(record):
    return {key:record[key] for key in ('x','inputs','loop','allocation','nodes','model_sha256')}


def output_names(record):
    from atmo_scoops.transient.plate_optimize import constraint_vector
    names,_=constraint_vector(record)
    result=['balanced_payoff_days','receiver_PV_equality','reserve_mass_per_batch_equality','reserve_energy_per_batch_equality']
    result+=['constraint:'+n for n in names]
    result+=['inactive_opposite_receiver_fill_band']+[f'bulk_material_temperature:{i}' for i in range(5)]
    for bank,row in enumerate(record['cooling_assessment']['drift']):
        for state in [*[f'cell:{i}' for i in range(len(row['solid_cell_K']))],'local_coolant','remote_coolant']:
            result += [f'bank:{bank}:{state}:{side}' for side in ('upper','lower')]
    result += [f'fin_peak:{i}' for i in range(4)]+['front_mechanism_capacity']
    return result


class ExactJacobians:
    def __init__(self,path,context):
        self.path=Path(path);self.context=context;self.events=[]

    def filename(self,req):return self.path/('jac_'+digest(req)+'.json')

    def save(self,req,x,values,steps,J,probe_input_hashes):
        entry=dict(schema=SCHEMA,context=self.context,request=req,x=list(x),values=list(values),
                   steps=list(steps),jacobian=np.asarray(J).tolist(),probe_input_hashes=probe_input_hashes,
                   neighborhood='Exact input point only; no interpolated or transported derivatives')
        entry['sha256']=digest(entry)
        self.path.mkdir(parents=True,exist_ok=True)
        target=self.filename(req);temp=target.with_suffix('.tmp');temp.write_text(json.dumps(entry,indent=2)+'\n');temp.replace(target)

    def load(self,req,x,values,steps,probe_input_hashes):
        path=self.filename(req)
        reason='no exact request'
        if path.exists():
            try:
                entry=json.loads(path.read_text())
                if not isinstance(entry,dict):raise ValueError('entry must be an object')
                seal=entry.pop('sha256')
                if seal!=digest(entry):raise ValueError('content checksum')
                if entry['schema']!=SCHEMA or entry['context']!=self.context:raise ValueError('implementation/output context')
                if entry['request']!=req:raise ValueError('request')
                for name,want in [('x',x),('values',values),('steps',steps)]:
                    if not np.array_equal(entry[name],want):raise ValueError(name+' anchor')
                if entry['probe_input_hashes']!=probe_input_hashes:raise ValueError('probe input geometry')
                J=np.asarray(entry['jacobian'],dtype=float)
                if J.shape!=(len(values),len(x)) or not np.isfinite(J).all():raise ValueError('matrix shape/finite values')
                self.events.append(dict(x=list(x),decision='hit',path=str(path)))
                return J.copy()
            except (ValueError,KeyError,TypeError) as exc:reason=str(exc)
        self.events.append(dict(x=list(x),decision='fresh',reason=reason))
        return None
