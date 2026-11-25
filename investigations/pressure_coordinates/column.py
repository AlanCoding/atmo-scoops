"""Bracketed atmospheric-column inversion, without any transient integration.

This solves incident supply only. It does not certify pump capacity or survival.
"""
from copy import deepcopy
import json
import math
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
from atmo_scoops.transient.hardware import compile_hardware
from atmo_scoops.transient.inputs import read_config
from investigations.pressure_coordinates.screen import SOURCE

def incident_batch(config):
    forcing=compile_hardware(*read_config(config))['forcing']
    return float(np.trapezoid(forcing['supply'],forcing['time']))

def perigee_for_batch(config, batch_kg, bracket=(75.,110.)):
    if not math.isfinite(batch_kg) or batch_kg<=0:raise ValueError('Batch must be finite and positive')
    lo,hi=bracket
    if not 75<=lo<hi<=110:raise ValueError('Bracket exceeds current model scope (75–110 km)')
    candidate=deepcopy(config);samples=[]
    def residual(altitude):
        candidate['design']['perigee_km']=float(altitude)
        mass=incident_batch(candidate)
        samples.append(dict(perigee_km=float(altitude),incident_kg=mass))
        return mass-batch_kg
    grid=np.linspace(lo,hi,7);values=[residual(h) for h in grid]
    if not np.all(np.diff([row['incident_kg'] for row in samples])<0):raise ValueError('Incident column is not monotone on the checked bracket')
    if values[0]<0 or values[-1]>0:raise ValueError('Requested batch lies outside bracket; no automatic extrapolation')
    altitude=brentq(residual,lo,hi,xtol=1e-8,maxiter=40)
    candidate['design']['perigee_km']=float(altitude)
    return candidate,dict(target_incident_kg=batch_kg,perigee_km=altitude,
        residual_kg=residual(altitude),column_evaluations=len(samples),forward_integrations=0,
        bracket_km=list(bracket),evaluations=samples,
        qualification='Incident supply only; collection, heat, packing, propulsion and closure require separate checks')

if __name__=='__main__':
    config=json.loads(SOURCE.read_text());mass=incident_batch(config);rows=[]
    for ratio in (1.,1.1,2.):
        _,result=perigee_for_batch(config,mass*ratio)
        result['batch_ratio']=ratio;rows.append(result)
    Path(__file__).with_name('column.json').write_text(json.dumps(rows,indent=2)+'\n')
    print(json.dumps([{k:r[k] for k in ('batch_ratio','target_incident_kg','perigee_km','residual_kg','column_evaluations')} for r in rows],indent=2))
