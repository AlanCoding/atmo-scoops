import json,hashlib
from pathlib import Path
import numpy as np
import cantera as ct
import CoolProp
from atmo_scoops.transient.io import read_result
from atmo_scoops.atmosphere import make_profile
from atmo_scoops.orbit import Orbit
from atmo_scoops.encounter import orbit_state
from atmo_scoops.transient.inputs import read_config
from investigations.reacting_inlet.equilibrium import state,ratio_for_temperature

def main():
    source='results/transient/coupled_sizing/pressure1025/replay.json.gz';r=read_result(source)
    d,c=read_config(r['inputs'])
    s=orbit_state(Orbit(d.perigee_km,d.apogee_km),np.array([0.]),make_profile())
    speed=float(s['speed_m_s'][0]);ambient=float(s['temperature_K'][0]);pressure=float(np.interp(0,r['time_s'],np.asarray(r['history']['pressure_Pa'])[:,0]))
    cases=[state(speed,pressure,ambient_K=ambient,mix_kg_per_kg=q) for q in (0,2,10,15,30)]
    ratios={str(T):ratio_for_temperature(speed,pressure,T,ambient) for T in (1000,2000,3000)}
    pressure_cases=[state(speed,p,ambient_K=ambient) for p in (pressure/10,pressure,pressure*10)]
    data=dict(source=source,unmixed_source_inlet_pressure_Pa=pressure,kinetic_energy_J_kg=speed**2/2,
        cases=cases,mixing_ratio_for_target_K=ratios,pressure_sensitivity=pressure_cases,
        library_versions=dict(cantera=ct.__version__,CoolProp=CoolProp.__version__),
        thermochemical_data_sha256={name:hashlib.sha256(next((Path(folder)/name).read_bytes() for folder in ct.get_data_directories() if (Path(folder)/name).exists())).hexdigest() for name in ('airNASA9.yaml','nasa_gas.yaml')},
        primary_cycle_changed=False,note='Static pressure is a comparison boundary, not solved shock recovery. Perfect premixing has no kinetic or material-life validation.')
    path=Path('results/transient/reacting_inlet/equilibrium.json');path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(data,indent=2)+'\n')
    for row in cases:print(row['mixing_kg_per_new_kg'],row['equilibrium_hot_K'],row['oxygen_in_atomic_forms_fraction'],row['frozen_vs_recombined_at_1000K_J_per_new_kg'])
    print(ratios)
if __name__=='__main__':main()
