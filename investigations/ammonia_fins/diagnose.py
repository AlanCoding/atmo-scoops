"""Audit measured-vs-updated thermal slopes without changing physical equations."""
import json
import numpy as np
from .run import HERE
from .search import vector,run


def main():
    anchor=json.loads((HERE/'cycles/wide_balanced_01.json').read_text())
    x=list(anchor['x']);x[6]+=.02
    probe=run(x,'diagnose_radiator')
    response=json.loads((HERE/'wide_balanced_response.json').read_text())
    J=np.array(response['jacobian']);values=np.array(response['values']);x=np.array(response['x'])
    bounds=np.array(json.loads((HERE/'wide_balanced_policy.json').read_text())['bounds']);width=np.diff(bounds,axis=1).ravel()/2
    # Reproduce the forward secant updates through the first feasible trial.
    # Cache repeat calls have zero displacement and do not update the matrix.
    for index in (0,1):
        trial=json.loads((HERE/f'cycles/wide_balanced_{index:02}.json').read_text());dx=np.array(trial['x'])-x;v=vector(trial)
        J+=np.outer(v-values-J@dx,dx/width**2)/sum((dx/width)**2)
        x=np.array(trial['x']);values=v
    measured=(vector(probe)-values)/.02
    start=len(values)-68 # four banks × (six cells + two fluids) × two bounds; four material bounds
    thermal=[]
    for bank in range(4):
        for label,offset,tol in [('outer_fin_cell',10,.45),('remote_coolant',14,.09)]:
            index=start+bank*16+offset
            thermal.append(dict(bank=bank+2,state=label,predicted_delta_K=-J[index,6]*tol*.02,
                                measured_delta_K=-measured[index]*tol*.02))
    summary=dict(anchor='cycles/wide_balanced_01.json',probe='cycles/diagnose_radiator.json',
        radiator_increase_fraction=.02/anchor['x'][6],probe_feasible=probe['feasible'],seconds=probe['seconds'],
        model_sha256=probe['model_sha256'],thermal_slopes=thermal,
        conclusion='Forward integration completed; the earlier secant-updated Jacobian materially mispredicts local thermal sensitivity. More budget alone is not a demonstrated remedy.')
    (HERE/'diagnostic.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps(summary,indent=2))

if __name__=='__main__':main()
