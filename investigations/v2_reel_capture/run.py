"""Reproduce compact v2 release results; no primary optimization or full histories."""
import hashlib
import json
from pathlib import Path
import time

import numpy as np
from scipy.optimize import minimize_scalar, root

from .model import ReleaseStudy, propagate_mother

HERE = Path(__file__).resolve().parent


def zero_reel_case(study, length, when, guess):
    def residual(x):
        angle, spin_ratio = x
        y0 = study.initial(length, angle, spin_ratio*study.omega)
        m = propagate_mother(y0,study.release_s,when).y[:,-1]
        c = study.collector.sol(when)
        dv = m[2:]-c[2:]
        normal = np.array([-dv[1],dv[0]])/np.linalg.norm(dv)
        return (m[:2]-c[:2]-1000*normal)/1000
    fit = root(residual,guess,tol=1e-10)
    if not fit.success or np.linalg.norm(fit.fun)>.00001:
        raise RuntimeError('Zero-reel comparison targeting failed')
    result = study.summarize(study.initial(length,fit.x[0],fit.x[1]*study.omega),length,fit.x[0],when)
    result['target_miss_m']=1000.
    return result


def main():
    start=time.monotonic()
    study=ReleaseStudy()
    tight_collector=study.collector_path(tight=True)
    cases=[]
    for name,length,when,angle in [
        ('counter_10min',450000.,600.,15.),
        ('counter_15min',300000.,900.,15.),
        ('compact_prograde_10min',320000.,600.,50.),
        ('compact_prograde_15min',260000.,900.,40.),
    ]:
        r=study.verify(study.shoot(length,angle,when),tight_collector)
        r['name']=name
        if r['checks']['tight_mother_min_altitude_km']<200:
            raise ValueError(f'{name}: mother altitude gate failed')
        if r['reel_in_m_s']<=0 or abs(r['checks']['closest_distance_m']-1000)>.1:
            raise ValueError(f'{name}: reel/closest-pass check failed')
        cases.append(r)
        print(name,r['reel_in_m_s'],r['capture_speed_m_s'],flush=True)

    screens=[]
    for when in [600.,900.]:
        rows=[study.shoot(216000.,float(a),when) for a in np.arange(-65.,66.,5.)]
        i=int(np.argmax([r['mother_min_altitude_km'] for r in rows]))
        bounds=(rows[max(0,i-1)]['angle_deg'],rows[min(len(rows)-1,i+1)]['angle_deg'])
        fit=minimize_scalar(lambda a:-study.shoot(216000.,a,when)['mother_min_altitude_km'],bounds=bounds,method='bounded',options={'xatol':1e-5})
        best=study.verify(study.shoot(216000.,fit.x,when),tight_collector)
        screens.append(dict(length_m=216000.,encounter_s=when,angle_search_deg=[-65,65],
            coarse_step_deg=5.,refinement_success=bool(fit.success),best=best,
            scope='Largest minimum altitude found on sampled short-transfer branch, not a global Lambert-branch proof'))

    baseline=zero_reel_case(study,216000.,2400.,[-22.,-.69])
    study.verify(baseline,tight_collector)
    prior=[zero_reel_case(study,216000.,t,[-35.,-.55]) for t in [1500.,1800.,2100.]]
    spin=baseline['spin_rad_s']*1.25
    sol=propagate_mother(study.initial(216000.,baseline['angle_deg'],spin),study.release_s,study.orbit.period/2)
    dist=lambda t:float(np.linalg.norm(sol.sol(t)[:2]-study.collector.sol(t)[:2]))
    ts=np.linspace(0,study.orbit.period/2,401);i=int(np.argmin([dist(t) for t in ts]))
    fit=minimize_scalar(dist,bounds=(ts[max(0,i-1)],ts[min(400,i+1)]),method='bounded')
    faster=dict(spin_factor=1.25,spin_deg_min=float(np.rad2deg(spin)*60),closest_s=float(fit.x),miss_m=float(fit.fun))
    out=dict(provenance=study.provenance(),assumptions=dict(release_s=-300,miss_m=1000,
        mother_minimum_required_km=200,collector_drag='Prescribed v1.0.2 pulse',mother_drag=False,
        thrust=False,tether_force_after_release=False,connected_history_solved=False,
        length_rate_sign='Positive reel_in_m_s is decreasing separation',
        spin_sign='Positive prograde inertial, negative counter-rotating',
        angle_sign='Positive mother ahead of outward radial'),
        cases=cases,fixed_216km_screens=screens,zero_reel_40min=baseline,
        earlier_zero_reel=prior,faster_fixed_angle=faster,seconds=time.monotonic()-start,
        sources_sha256={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [HERE/'model.py',HERE/'run.py']})
    (HERE/'results.json').write_text(json.dumps(out,indent=2)+'\n')
    print('Seconds',out['seconds'])


if __name__=='__main__':
    main()
