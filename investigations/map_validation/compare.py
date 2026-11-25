"""Prepare equal-freedom response-Jacobian comparison at a common measured seed."""
import json,shutil
from pathlib import Path
import numpy as np
from investigations.coupled_sizing.local import vector

def main():
 root=Path('results/transient/map_validation');fresh=root/'pressure1025';reused=root/'reused';reused.mkdir(exist_ok=True)
 base=json.loads((fresh/'base.json').read_text());old=json.loads(Path('results/transient/coupled_sizing/pressure1025/response.json').read_text())
 for name in ['base.json','family.json']:shutil.copyfile(fresh/name,reused/name)
 mapping=dict(old,x0=base['x'],f0=vector(base).tolist(),column_sources=['Transported from original pressure seed, value anchor refreshed at common seed']*4)
 (reused/'response.json').write_text(json.dumps(mapping,indent=2)+'\n')
 # Identical physical inputs may reuse evidence; report hits separately from
 # actual new integrations. No cached rows from different physics are accepted.
 for src in [Path('results/transient/coupled_sizing/pressure1025'),fresh]:
  for pattern in ['eval_*.json','trajectory_*.json.gz']:
   for p in src.glob(pattern):
    target=reused/p.name
    if not target.exists():shutil.copyfile(p,target)
 print('Prepared identical bounds and starting state; new matrix costs four additional full-cycle probes.')
if __name__=='__main__':main()
