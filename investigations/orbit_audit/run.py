import json
from pathlib import Path
import numpy as np
from atmo_scoops.orbit import Orbit,OMEGA
from atmo_scoops.transient.io import read_result
from investigations.orbit_audit.lighting import seasonal,state,orientation,inclination
from investigations.orbit_audit.restoration import audit
from investigations.apogee_sizing.worksheet import availability
SOURCE='results/transient/coupled_sizing/pressure1025/replay.json.gz'

def main():
 r=read_result(SOURCE);d=r['inputs']['design'];o=Orbit(d['perigee_km'],d['apogee_km'])
 s=seasonal(o,area_m2=d['solar_area_m2']);ordinary=availability(r['inputs'],d['solar_area_m2'])
 speed={}
 for name,i in [('equatorial',0.),('sun_synchronous',inclination(o))]:
  p,v=state(o,np.array(0.),orientation(i));speed[name]=float(np.linalg.norm(v-np.cross([0,0,OMEGA],p)))
 runs={k:audit(r,sun_synchronous=(k=='sun_synchronous')) for k in ['equatorial_prograde','sun_synchronous']}
 refined=audit(r,step_s=5.,rtol=2e-11)
 report=dict(source=SOURCE,lighting=s,current_deployed_sun_s=ordinary,perigee_relative_speed_m_s=speed,
     orbit_runs=runs,resolution_refined={k:v for k,v in refined.items() if k not in ['time_s','altitude_displacement_m']},
     relative_speed_ratio=speed['sun_synchronous']/speed['equatorial'],
     delivered_payoff_days=None,reason='No qualified finite-burn export and return hardware/trajectory yet')
 folder=Path(__file__).parent;(folder/'results.json').write_text(json.dumps(report,indent=2)+'\n')
 for k,v in runs.items():print(k,{n:v[n] for n in ['perigee_error_m','apogee_error_m','inclination_error_deg','work_audit_J_kg','torque_audit_m2_s']})
 print('speed',speed,'current sun s',ordinary,'seasonal sun s',s['minimum_deployed_sun_s'],s['maximum_deployed_sun_s'],'inclination',s['inclination_deg'])
if __name__=='__main__':main()
