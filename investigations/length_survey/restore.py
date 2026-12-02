"""One visible two-coordinate correction using the saved nearby reserve response.

Reuse is an initialization device, not evidence of convergence. Each proposed
correction requires a new full cycle and the unchanged feasibility checks.
"""
import argparse
import hashlib
import json
from pathlib import Path
import numpy as np
from .survey import evaluate, HERE

MAPPING=Path('results/transient/compressor_resized/restoration.json')


def propose(family,row):
    mapping=json.loads(MAPPING.read_text())
    J=np.array(mapping['jacobian'],float)
    # Temperature sensitivity of reserve energy scales with reserve inventory.
    # The local mass derivative is intensive. Actual response is checked below
    # by a new cycle; no claim that this transported derivative is exact.
    J[:,1]*=family['batch_scale']
    residual=np.array([sum(row['closure']['gas_reserve_species_kg']),row['closure']['gas_reserve_MJ']])
    delta=np.linalg.solve(J,-residual)
    if abs(delta[0])>100 or abs(delta[1])>10:raise ValueError('Transported correction exceeds 100 kg / 10 K per-step trust region')
    x=np.array(row['x'],dtype=float);x[1:]+=delta
    return dict(x=x.tolist(),delta=delta.tolist(),residual=residual.tolist(),jacobian=J.tolist(),
                map_source=str(MAPPING),map_sha256=hashlib.sha256(MAPPING.read_bytes()).hexdigest(),
                method='One bounded outer correction; retain pressure, tank volumes and complete-collection requirements')


def main():
    p=argparse.ArgumentParser();p.add_argument('--ld',required=True,type=float);p.add_argument('--from-name',default='battery');p.add_argument('--name',default='restored');a=p.parse_args()
    folder=HERE/f'ld{a.ld:g}';fam=json.loads((folder/'family.json').read_text());row=json.loads((folder/(a.from_name+'.json')).read_text())
    step=propose(fam,row)
    cp=folder/(a.name+'_correction.json')
    if cp.exists() and json.loads(cp.read_text())!=step:raise ValueError('Existing correction differs')
    cp.write_text(json.dumps(step,indent=2)+'\n')
    print(json.dumps(step),flush=True)
    evaluate(fam,step['x'],folder/(a.name+'.json'))

if __name__=='__main__':main()
