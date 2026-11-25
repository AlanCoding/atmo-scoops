import json,hashlib
from pathlib import Path
from atmo_scoops.transient.io import read_result
from investigations.tether_orbits.families import solve,solve_recoiling,descent,ellipse,capture_miss
SOURCE=Path('results/transient/coupled_sizing/pressure1025/replay.json.gz')

def main():
 r=read_result(SOURCE);h=r['hardware'];c=r['inputs']['capabilities'];d=r['inputs']['design']
 # Conservative carryover, not a new optimized diver: remove heads and their
 # margin only. Keep every other component including oversized power hardware.
 dry=r['dry_kg']-(1+c['margin'])*h['masses_kg']['thrusters']
 initial=sum(sum(a) for a in r['gas_species_kg'][0])+sum(r['liquid_species_kg'][0])+sum(r['gas_reserve_species_kg'][0])
 batch=sum(r['ledger']['in_'+s][-1] for s in ['N2','O2','Ar'])
 inputs=dict(perigee_km=d['perigee_km'],dry_kg=dry,initial_inventory_kg=initial,batch_kg=batch,extra_impulse_Ns=h['skin_friction']['impulse_Ns'],mother_mass_kg=dry)
 cases=[solve(n,**inputs) for n in range(3,11)];sensitivity=[]
 for n in range(3,11):
  for mass_factor in [.25,.5,1.]:
   for drag_factor in [.9,1.,1.1]:
    c=solve(n,**dict(inputs,dry_kg=dry*mass_factor,batch_kg=batch*drag_factor,extra_impulse_Ns=inputs['extra_impulse_Ns']*drag_factor))
    sensitivity.append({k:v for k,v in c.items() if k!='trajectory'})
 finite=[]
 for n in range(3,11):
  for ratio in [1.,3.,10.]:
   try:
    a=solve_recoiling(n,**dict(inputs,mother_mass_kg=dry*ratio));a['mother_diver_dry_ratio']=ratio
    a['capture_sensitivity']=[capture_miss(a,batch_multiplier=z,extra_drag_multiplier=z) for z in [.99,1.,1.01]]+[capture_miss(a,timing_error_s=z) for z in [-1.,1.]]
    finite.append(a)
   except (ValueError,RuntimeError) as exc:finite.append(dict(ratio=f'{n}:{n-1}',mother_diver_dry_ratio=ratio,error=str(exc)))
 out=dict(finite_mother=finite,source=str(SOURCE),source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),inputs=inputs,cases=cases,sensitivity=sensitivity,
     declaration='Mass and batch are carryover kinematic inputs, not a thermal/storage-qualified multi-pass diver. Mother mass is one diver dry mass for finite-reaction reporting, not an optimized mother.',
     closure='Positions coincide at the same rotating radial capture station, radial velocities both vanish, tangential velocities match; epoch matches N−1 controlled-mother turns',
     unresolved=['Saved batch does not vary with changing orbit/atmosphere','Multi-pass storage, liquid capacity, heat and power require #18',
         'Mothership orbit must be actively held; reaction impulse/torque and retrieval energy are not free',
         'J2, finite-duration drag, winds and capture guidance can break the impulsive resonance'])
 p=Path(__file__).parent;(p/'results.json').write_text(json.dumps(out,indent=2)+'\n')
 for c in cases:print(c['ratio'],{k:round(c[k],3) for k in ['mother_altitude_km','release_altitude_km','capture_altitude_km','capture_depth_km','release_delta_v_m_s','sortie_s','retrieval_energy_J']},c['release_below_mother'])
if __name__=='__main__':main()
