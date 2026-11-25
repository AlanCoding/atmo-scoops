"""Navigation-height projection onto the encounter, separate from flight control."""
import json,hashlib,math
from pathlib import Path
import numpy as np
from atmo_scoops.atmosphere import make_profile
from atmo_scoops.encounter import orbit_state
from atmo_scoops.orbit import Orbit
from atmo_scoops.transient.io import read_result
from .run import SOURCE

def encounter(perigee,apogee,area):
    t=np.linspace(-1200,1200,4801);s=orbit_state(Orbit(perigee,apogee),t,make_profile())
    flow=area*s['density_kg_m3']*s['speed_m_s'];v=s['speed_m_s']
    return dict(perigee_km=perigee,incident_mass_kg=float(np.trapezoid(flow,t)),
        incident_momentum_Ns=float(np.trapezoid(flow*v,t)),
        arrival_kinetic_J=float(np.trapezoid(flow*v*v/2,t)),
        peak_density_kg_m3=float(max(s['density_kg_m3'])),perigee_relative_speed_m_s=float(v[len(t)//2]))

def main():
    r=read_result(SOURCE);d=r['inputs']['design'];A=math.pi*d['bore_m']**2/4
    base=encounter(d['perigee_km'],d['apogee_km'],A);cases=[]
    for dz in (-100.,0.,100.):
        c=encounter(d['perigee_km']+dz/1000,d['apogee_km'],A)
        c.update(height_offset_m=dz,mass_ratio=c['incident_mass_kg']/base['incident_mass_kg'],
            momentum_ratio=c['incident_momentum_Ns']/base['incident_momentum_Ns'],
            arrival_energy_ratio=c['arrival_kinetic_J']/base['arrival_kinetic_J'])
        cases.append(c)
    result=dict(source=str(SOURCE),source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),cases=cases,
        scope='Exact Kepler encounter projection at fixed apogee and mouth area. No hardware resizing or claim to restore a navigation-error orbit. Density-driven effects are compared with the coupled ±2% scenarios; full 3D guidance remains #11/#31.')
    Path('investigations/robustness/navigation.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
