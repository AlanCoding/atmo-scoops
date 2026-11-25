"""Compare retained-margin apogee families with full-cycle acceptance."""
import json,shutil
from pathlib import Path
import numpy as np
from atmo_scoops.orbit import Orbit
from atmo_scoops.transient.io import read_result
from atmo_scoops.transient.plate_optimize import constraint_vector
from investigations.coupled_sizing.report import describe
from investigations.coupled_sizing.checkpoint import check
from investigations.apogee_sizing.worksheet import availability

def main():
 root=Path('results/transient/apogee_sizing');p=root/'2100';row=json.loads((p/'restored2.json').read_text())
 shutil.copyfile(p/f'trajectory_{row["key"]}.json.gz',p/'selected.json.gz')
 cases={};full={}
 for label,path in [('1900',root/'optimization/replay.json.gz'),('2000',Path('results/transient/coupled_sizing/pressure1025/replay.json.gz')),('2100',p/'selected.json.gz')]:
  r=read_result(path);names,v=constraint_vector(r);assert r['feasible'] and min(v)>=-1e-7
  full[label]=r;d=r['inputs']['design'];hw=r['hardware'];c=describe(r)
  c.update(period_s=Orbit(d['perigee_km'],d['apogee_km']).period,solar_area_m2=d['solar_area_m2'],warm_radiator_m2=d['warm_radiator_m2'],battery_MWh=d['battery_MWh'],
    plant_flow_kg_s=d['plant_flow_kg_s'],plant_interval_s=[d['plant_start_s'],d['plant_stop_s']],coast_motor_MW=d['coast_motor_MW'],plant_electric_MW=d['plant_electric_MW'],
    deployment_s=dict(solar=hw['array_motion_s'],warm_radiator=hw['radiator_motion_s']),deployed_sun_s=availability(r['inputs'],d['solar_area_m2']),
    status='local constrained optimum at declared bound, tighter replay' if label=='1900' else 'source tighter replay' if label=='2000' else 'restored feasible continuation; ordinary resolution, not optimized')
  cases[label]=c
 out=dict(cases=cases,checkpoint=check(root/'optimization'),delivered_payoff_days=None,scope='Fixed L/D 10, internally sized source reserve held for conditional apogee study; local 1900–2000 km optimizer plus 2100 km continuation')
 (root/'comparison.json').write_text(json.dumps(out,indent=2)+'\n')
 import matplotlib;matplotlib.use('Agg')
 import matplotlib.pyplot as plt
 fig,ax=plt.subplots(3,1,figsize=(10,9),sharex=True,layout='constrained')
 for label,r in full.items():
  t=np.asarray(r['time_s'])/60;h=r['history'];ax[0].plot(t,np.asarray(h['pressure_Pa'])[:,4]/1000,label=label+' km');ax[1].plot(t,h['SOC']);ax[2].plot(t,h['warm_K'])
 for a in ax:a.grid(alpha=.25)
 ax[0].legend();ax[0].set_ylabel('Receiver (kPa)');ax[1].set_ylabel('Battery state of charge');ax[2].set(ylabel='Warm store (K)',xlabel='Minutes from perigee');fig.savefig(Path(__file__).with_name('histories.png'),dpi=150);plt.close(fig)
 for label,c in cases.items():print(label,{k:c[k] for k in ['payoff_days','period_s','dry_t','liquid_kg','liquid_kg_day','perigee_km','solar_area_m2','warm_radiator_m2','capture_fraction','minimum_feed_ratio']})
if __name__=='__main__':main()
