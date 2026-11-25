"""Declare measured versus transported sensitivities; never fabricate probes."""
import json
from pathlib import Path
import numpy as np
from atmo_scoops.transient.io import read_result
from investigations.coupled_sizing.evaluate import summarize,model_hash
from investigations.coupled_sizing.local import vector

def main():
    root=Path('results/transient/apogee_sizing');p=root/'optimization'
    base=json.loads((p/'base.json').read_text());batch=json.loads((p/'derivative_batch.json').read_text())
    r=read_result(root/'1900/seed/cycle.json.gz');cfg=r['inputs'];summary=json.loads((root/'1900/seed/summary.json').read_text())
    apo=summarize(r,cfg,{},[-1,1,0,0],'1900_seed',summary['seconds']);(p/'derivative_apogee.json').write_text(json.dumps(apo,indent=2)+'\n')
    old=json.loads(Path('results/transient/coupled_sizing/pressure1025/response.json').read_text());Jold=np.array(old['jacobian'])
    J=np.column_stack([(vector(apo)-vector(base))/-1.,(vector(batch)-vector(base))/.0025,Jold[:,2],Jold[:,3]])
    out=dict(x0=base['x'],f0=vector(base).tolist(),jacobian=J.tolist(),model_sha256=model_hash(),closure_condition_number=float(np.linalg.cond(J[1:4][:,[1,2,3]])),
      domain=dict(apogee_km=[1900,2000],batch_ratio=[.99,1.01],reserve_delta_kg=[-50,50],reserve_delta_K=[-2,2],fixed_topology=True),
      column_sources=['Measured 1900 versus 2000 km with scheduled hardware','Measured +0.25% batch with racks/extensive hardware',
       'Transported initial-mass column from pressure1025; approximate','Transported initial-temperature column from pressure1025; approximate'],
      acceptance='Approximate derivatives only; full transient values and tighter replay decide acceptance; no extrapolation beyond declared family')
    (p/'response.json').write_text(json.dumps(out,indent=2)+'\n');print(out['closure_condition_number'])
if __name__=='__main__':main()
