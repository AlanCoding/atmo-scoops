"""Regenerate the pressure comparison from named evidence, never cache guesses."""
import json
from pathlib import Path
import numpy as np
from atmo_scoops.transient.io import read_result
from atmo_scoops.orbit import Orbit
from investigations.coupled_sizing.checkpoint import check

ROOT=Path('results/transient/coupled_sizing')
def describe(r):
    h=r['history'];d=r['inputs']['design'];t=np.array(r['time_s']);hw=r['hardware'];m=hw['masses_kg']
    admitted=sum(r['ledger']['in_'+s][-1] for s in ('N2','O2','Ar'));lost=r['closure']['missed_capture_kg'];burn=np.abs(t)<d['burn_s']/2
    idx=np.flatnonzero(np.asarray(h['reserve_valve_open'])>.5)
    return dict(payoff_days=r['operating_payoff_days'] if r['feasible'] else None,diagnostic_days=r['diagnostic_payoff_days'],feasible=r['feasible'],
      perigee_km=d['perigee_km'],apogee_km=d['apogee_km'],receiver_peak_Pa=float(np.max(np.asarray(h['pressure_Pa'])[:,4])),
      receiver_target_Pa=d['receiver_fill_Pa'],dry_t=r['dry_kg']/1000,liquid_kg=r['net_liquid_kg'],
      liquid_kg_day=r['net_liquid_kg']*86400/Orbit(d['perigee_km'],d['apogee_km']).period,
      rack_t=m['racks']/1000,compressor_t=m['dive_compressors']/1000,pressure_vessel_t=m['pressure_vessels']/1000,
      receiver_volume_m3=hw['geometry'][4]['gas_m3'],reserve_depth_m=d['reserve_depth_m'],reserve_initial_kg=d['gas_reserve_kg'],
      thrust_consumed_kg=sum(r['ledger']['prop_'+s][-1] for s in ('N2','O2','Ar')),minimum_reserve_kg=min(h['buffer_kg']),
      first_valve_open_s=float(t[idx[0]]) if len(idx) else None,first_valve_open_Pa=float(h['buffer_Pa'][idx[0]]) if len(idx) else None,
      minimum_feed_ratio=float(np.asarray(h['feed_capacity_kg_s'])[burn].min()/(hw['propellant_reference_kg']/d['burn_s'])),
      capture_fraction=admitted/(admitted+lost),closure=r['closure'],audits=r['audits'],
      compressor_energy_MWh=r['ledger']['shaft_MJ'][-1]/3600,plant_energy_MWh=r['ledger']['plant_MJ'][-1]/3600,
      masses_kg=m,axial_geometry=hw['stage_packing'])

def main():
    from investigations.coupled_sizing.compiler import SOURCE
    cases={'source':describe(read_result(SOURCE)),'pressure1025':describe(read_result(ROOT/'pressure1025/replay.json.gz'))}
    p=ROOT/'pressure105'
    for name in ('corrected2','corrected','base'):
        if (p/(name+'.json')).exists():
            row=json.loads((p/(name+'.json')).read_text());cases['pressure105']=describe(read_result(p/'selected.json.gz'));break
    evidence=dict(checkpoint=check(ROOT/'pressure1025'),cases=cases)
    (ROOT/'comparison.json').write_text(json.dumps(evidence,indent=2)+'\n')
    for k,v in cases.items():print(k,{n:v[n] for n in ('payoff_days','diagnostic_days','feasible','perigee_km','receiver_peak_Pa','dry_t','liquid_kg')})
if __name__=='__main__':main()
