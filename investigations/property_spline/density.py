"""Independent PT-flash comparison of the production density inversion."""
import json,time
from pathlib import Path
import CoolProp.CoolProp as C
import numpy as np
from atmo_scoops.low_density import gas_update

def main():
 f=C.AbstractState('HEOS','Nitrogen&Oxygen&Argon');f.set_mass_fractions([.755,.232,.013]);f.specify_phase(C.iphase_gas)
 rng=np.random.default_rng(7);states=list(zip(10**rng.uniform(2,np.log10(2e6),1000),rng.uniform(200,2000,1000)))
 def values():return np.array([f.p(),f.hmass(),f.smass(),f.cpmass(),f.rhomass()])
 def direct(p,T):f.update(C.PT_INPUTS,p,T);return values()
 def density(p,T):gas_update(f,p,T);return values()
 old=[];new=[]
 for _ in range(5):
  start=time.perf_counter();a=np.array([direct(p,T) for p,T in states]);old.append(time.perf_counter()-start)
  start=time.perf_counter();b=np.array([density(p,T) for p,T in states]);new.append(time.perf_counter()-start)
 r=dict(seed=7,points=1000,repeats=5,old_median_s=float(np.median(old)),new_median_s=float(np.median(new)),speedup=float(np.median(old)/np.median(new)),
   columns=['pressure_Pa','enthalpy_J_kg','entropy_J_kg_K','cp_J_kg_K','density_kg_m3'],
   max_absolute_error=np.max(abs(a-b),axis=0).tolist(),max_relative_error=np.max(abs(a-b)/np.maximum(abs(a),1),axis=0).tolist(),
   property_backend='CoolProp HEOS '+C.get_global_param_string('version'),caloric_approximation=False)
 assert max(r['max_relative_error'])<2e-10
 Path('investigations/property_spline/density_benchmark.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2))
if __name__=='__main__':main()
