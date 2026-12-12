"""Finite-pass audit at frozen impulse-model station radii, and small retarget."""
import json
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
from .model import finite_sortie
from investigations.v2_reel_capture.model import ReleaseStudy,R_EARTH

HERE=Path(__file__).resolve().parent


def main():
    source=json.loads((HERE/'results.json').read_text());study=ReleaseStudy();rp=study.orbit.rp
    reports=[]
    for i in [0,1,3]:
        c=source['cases'][i];n=int(c['resonance_mother_collector'].split(':')[1]);ld=c['lift_to_drag']
        def run(radius,max_step=30):
            return finite_sortie(radius,n,rp,study.force_t,study.force/study.mass,ld,max_step=max_step)
        frozen=run(c['mother_radius_m']);tight=run(c['mother_radius_m'],10)
        # Retarget the phase with an independent finite-duration orbit calculation.
        radius=brentq(lambda x:run(x)['phase_error_rad'],c['mother_radius_m']-100e3,
                      c['mother_radius_m']+100e3,xtol=.05)
        retarget=run(radius)
        reports.append(dict(resonance=c['resonance_mother_collector'],lift_to_drag=ld,
                        impulse_mother_altitude_km=c['mother_altitude_km'],
                        finite_mother_altitude_km=(radius-R_EARTH)/1000,
                        frozen_phase_error_deg=np.rad2deg(frozen['phase_error_rad']),
                        frozen_timing_difference_s=frozen['elapsed_s']-c['elapsed_s'],
                        frozen_position_refinement_m=float(np.linalg.norm(np.array(frozen['collector_state'])[:2]-np.array(tight['collector_state'])[:2])),
                        frozen_timing_refinement_s=frozen['elapsed_s']-tight['elapsed_s'],
                        retargeted=retarget))
    (HERE/'verification.json').write_text(json.dumps(reports,indent=2)+'\n')
    for x in reports:print(x['resonance'],x['lift_to_drag'],x['finite_mother_altitude_km'],x['frozen_phase_error_deg'],x['frozen_position_refinement_m'])


if __name__=='__main__':main()
