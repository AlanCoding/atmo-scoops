"""Matched-geometry shear/heating scenarios; no changed-cycle payoff claim."""
import json,hashlib
from pathlib import Path
import numpy as np
from atmo_scoops.transient.io import read_result
from atmo_scoops.atmosphere import make_profile
from atmo_scoops.orbit import Orbit
from atmo_scoops.encounter import orbit_state
from .model import surface,grazing_free_molecular

SOURCE=Path('results/transient/coupled_sizing/pressure1025/replay.json.gz')
def main():
    r=read_result(SOURCE);d=r['inputs']['design'];c=r['inputs']['capabilities'];hw=r['hardware']
    t=np.linspace(-1200,1200,4801);state=orbit_state(Orbit(d['perigee_km'],d['apogee_km']),t,make_profile())
    rho,U,T=(state[k] for k in ('density_kg_m3','speed_m_s','temperature_K'))
    D=hw['outside_m'];L=hw['length_m'];Jold=hw['skin_friction']['impulse_Ns'];arc=hw['required_impulse_Ns']/hw['total_drag_impulse_Ns'];u=d['isp_s']*9.80665
    cases=[]
    for transition in (1.,.5,0.):
      for wall in (300.,600.,1000.):
        a=surface(t,rho,U,T,D,L,wall,transition,roughness_m=.001)
        extraJ=(a['impulse_Ns']-Jold)*arc
        extraE=extraJ*u/(2*c['eta_thruster'])
        a.update(extra_restore_impulse_Ns=extraJ,extra_propellant_kg=extraJ/u,
          extra_thrust_electric_J=extraE,extra_thrust_W=extraE/d['burn_s'],
          extra_retained_thruster_heat_J=extraE*(1-c['eta_thruster'])*c['retained_thruster_loss'],
          surface_heat_MJ_m2=a['wall_heat_J']/a['wetted_m2']/1e6,
          peak_surface_kW_m2=a['peak_wall_W']/a['wetted_m2']/1000,
          unchanged_hardware=True,closed_cycle=False)
        for k in ('time_s','force_N','wall_heat_W'):a.pop(k)
        cases.append(a)
    molecular=[]
    for alpha in (0.,.5,1.):
        F=grazing_free_molecular(rho,U,T,D,L,alpha)
        molecular.append(dict(accommodation=alpha,impulse_Ns=float(np.trapezoid(F,t)),
            interpretation='Collisionless grazing-plane limit over the same history; not valid through its continuum peak, not added to continuum shear'))
    result=dict(source=str(SOURCE),source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        perigee_km=d['perigee_km'],apogee_km=d['apogee_km'],diameter_m=D,length_m=L,
        source_skin_impulse_Ns=Jold,source_required_impulse_Ns=hw['required_impulse_Ns'],
        source_warm_store_headroom_J=(d['warm_max_K']-max(r['history']['warm_K']))*d['warm_store_kg']*c['buffer_cp_J_kg_K'],
        cases=cases,independent_molecular_limits=molecular,
        qualification='Conditional smooth-wall calculations, not a rigorous physical uncertainty envelope. No forced blend across Knudsen regimes or invented roughness factor.')
    Path('investigations/aerothermal_envelope/results.json').write_text(json.dumps(result,indent=2)+'\n')
    for a in cases:
        if a['wall_K']==600:print({k:a[k] for k in ('transition_fraction','impulse_Ns','wall_heat_J','extra_propellant_kg','extra_thrust_electric_J','peak_reference_Re','peak_kplus','surface_heat_MJ_m2','peak_surface_kW_m2')})

if __name__=='__main__':main()
