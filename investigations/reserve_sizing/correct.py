"""One explicit state correction using a recorded, scaled closure Jacobian.

No cycle runs here. The new config is a new outer candidate, independently
verified by trial.py; failure to close is retained, never overwritten.
"""
import argparse,json
from pathlib import Path
import numpy as np

def main():
    p=argparse.ArgumentParser();p.add_argument('--source',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    root=Path('results/transient/reserve_sizing')
    summary=lambda folder:json.loads((folder/'summary.json').read_text())
    residual=lambda s:np.array([sum(s['closure']['gas_reserve_species_kg'])/100.,s['closure']['gas_reserve_MJ']/10.])
    base=summary(root/'depth100');f=residual(base)
    probes=[summary(root/'depth100_mass'),summary(root/'depth100_temperature')]
    steps=np.array([-.1,.1]);J=np.column_stack([(residual(s)-f)/step for s,step in zip(probes,steps)])
    P=np.array([(s['closure']['receiver_fill_Pa']-base['closure']['receiver_fill_Pa'])/step for s,step in zip(probes,steps)])
    condition=float(np.linalg.cond(J))
    if not np.isfinite(condition) or condition>100:raise ValueError('Measured closure Jacobian unsuitable')
    source=summary(a.source);cfg=json.loads((a.source/'config.json').read_text());d=cfg['design'];delta=np.linalg.solve(J,-residual(source))
    if abs(delta[0])>.3 or abs(delta[1])>.2:raise ValueError('Correction exceeds explicit 300 kg / 20 K trust region')
    d['gas_reserve_kg']+=1000*float(delta[0]);d['gas_initial_K']+=100*float(delta[1])
    # Working pressure is derived for this reserve study, not an external target.
    # Predict it BEFORE the validation cycle; all pressure-rating limits remain.
    d['receiver_fill_Pa']+=source['closure']['receiver_fill_Pa']+float(P@delta)
    meta=dict(method='One external measured-Jacobian correction; no internal cycle shooting',
        derivative_source='depth100 and its two finite-difference probes; approximate reuse at changed depth',
        source=str(a.source),scaled_residual=residual(source).tolist(),scaled_jacobian=J.tolist(),condition=condition,
        mass_change_kg=1000*float(delta[0]),temperature_change_K=100*float(delta[1]),
        predicted_working_pressure_Pa=d['receiver_fill_Pa'])
    a.output.mkdir(parents=True,exist_ok=True)
    (a.output/'config.json').write_text(json.dumps(cfg,indent=2)+'\n');(a.output/'correction.json').write_text(json.dumps(meta,indent=2)+'\n')
    print(json.dumps(meta,indent=2))
if __name__=='__main__':main()
