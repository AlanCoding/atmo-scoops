"""Refresh algebra/electrical comparisons without re-running tank optimizations."""
import json
from .trade import HERE,forcing,budget
from .storage import StorageProblem

def main():
 r,f=forcing()
 for mode in ['product','reserve','shared']:
  for suffix in ['results','tight']:
   path=HERE/f'{mode}_{suffix}.json'
   if not path.exists():continue
   doc=json.loads(path.read_text())
   for row in doc['cases']:
    if not row['result']['valid']:continue
    p=StorageProblem(**f,mode=mode,pressure_bar=row['pressure_bar'],steps_s=20.).prepare()
    row['budget']=budget(r,p,row['result'])
   path.write_text(json.dumps(doc,indent=2)+'\n')
 path=HERE/'storage_selected.json';doc=json.loads(path.read_text())
 for row in doc['cases']:
  p=StorageProblem(**f,mode=row['mode'],pressure_bar=row['pressure_bar'],steps_s=2.5).prepare()
  row['budget']=budget(r,p,row['result'])
  print(row['mode'],row['budget']['conditional_payoff_days'],row['budget']['electrical_replay'],flush=True)
 path.write_text(json.dumps(doc,indent=2)+'\n')
if __name__=='__main__':main()
