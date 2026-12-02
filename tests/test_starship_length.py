"""The empty-tank roundoff boundary must not dictate a design direction."""
from copy import deepcopy
import json
from pathlib import Path
import numpy as np
from scipy.optimize import minimize
from investigations.starship_length.optimize import values

HERE=Path('investigations/starship_length')


def test_empty_liquid_roundoff_uses_existing_cycle_tolerance():
    row=json.loads((HERE/'restored2.json').read_text())
    i=row['constraint_names'].index('liquid_kg')
    assert values(row)[4+i]>0
    bad=deepcopy(row)
    bad['constraints'][i]=-.001/100.  # A real missing gram must still fail.
    assert values(bad)[4+i]<0


def test_measured_local_problem_has_a_feasible_improvement():
    base=json.loads((HERE/'restored2.json').read_text())
    probes=[json.loads((HERE/f'fresh{i}.json').read_text()) for i in range(5)]
    f=values(base);x0=np.array(base['x'])
    J=np.column_stack([(values(r)-f)/(r['x'][i]-x0[i]) for i,r in enumerate(probes)])
    bounds=np.array([[14,15],[x0[1]-.07,x0[1]+.07],[3.2,4.2],
                     [x0[3]-.15,x0[3]+.15],[298,330]])
    center=bounds.mean(1);width=np.diff(bounds,axis=1).ravel()/2
    residual=lambda z:f+J@(center+width*z-x0)
    sol=minimize(lambda z:residual(z)[0],(x0-center)/width,
                 jac=lambda z:J[0]*width,method='SLSQP',bounds=[(-1,1)]*5,
                 constraints=[dict(type='eq',fun=lambda z:residual(z)[1:4],jac=lambda z:J[1:4]*width),
                              dict(type='ineq',fun=lambda z:residual(z)[4:-1],jac=lambda z:J[4:-1]*width)],
                 options=dict(maxiter=20,ftol=.02))
    assert sol.success
    assert sol.fun<f[0]-5
    assert max(abs(residual(sol.x)[1:4]))<1e-6
    assert min(residual(sol.x)[4:-1])>-1e-6
