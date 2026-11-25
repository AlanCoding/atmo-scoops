"""Audit saved heat paths without pretending to re-optimize new hardware."""
import json
from pathlib import Path
import numpy as np
from atmo_scoops.transient.io import read_result
from atmo_scoops.chambers.materials import material
from investigations.thermal_recovery.model import exposure_required,liquid_phase,transport_duty,SIGMA

SOURCE='results/transient/coupled_sizing/pressure1025/replay.json.gz'
def main():
    r=read_result(SOURCE);d=r['inputs']['design'];c=r['inputs']['capabilities'];hw=r['hardware'];t=np.array(r['time_s']);H=r['history'];temps=np.array(H['rack_K']);exposure=np.array(H['rack_exposure']);out=[]
    for i,g in enumerate(hw['geometry']):
        mat=material(d['materials'][i]);event=next(e for e in r['events'] if e['chamber']==i);release=event['time_s'];initial=d['rack_initial_K'][i];hot=float(np.interp(release,t,temps[:,i]))
        tau=float(np.trapezoid(exposure[:,i],t));scenarios=[]
        for epsilon,view,env in ((.8,.7,80),(.4,.7,80),(.8,.35,80),(.8,.7,240),(.4,.35,240)):
            needed=exposure_required(hot,initial+.1,mass=g['mass_kg'],area=g['wetted_m2'],cp=mat.cp,emissivity=epsilon,view=view,absorbed=env,control_floor=initial)
            scenarios.append(dict(emissivity=epsilon,view=view,absorbed_W_m2=env,required_exposure_s=needed,schedule_margin_s=None if needed is None else tau-needed))
        peak=float(max(temps[:,i]));alpha=mat.conductivity/(mat.density*mat.cp(peak));thickness=g['thickness_m']
        out.append(dict(rack=i+1,material=mat.name,mass_kg=g['mass_kg'],peak_K=peak,release_K=hot,start_K=initial,end_K=float(temps[-1,i]),release_s=release,
            exposure_s=tau,wetted_and_emitting_m2=g['wetted_m2'],peak_stored_J=g['mass_kg']*(mat.energy(peak)-mat.energy(initial)),
            diffusion_half_thickness_s=(thickness/2)**2/alpha,diffusion_1m_s=1/alpha,maximum_Bi=float(np.max(np.array(H['Bi'])[:,i])),
            assumed_k_W_m_K=mat.conductivity,scenarios=scenarios,hatch_allowed=event['hatch_allowed']))
    Tw=np.array(H['warm_K']);peak=float(Tw.max());warm_delta=d['warm_store_kg']*c['buffer_cp_J_kg_K']*(peak-d['warm_initial_K'])
    water=transport_duty(100e6,'Water',340,400,1e6,2e5)
    radiator_flux=2*(c['radiator_view']*c['radiator_emissivity']*SIGMA*Tw**4-c['environment_W_m2'])
    result=dict(source=SOURCE,physical_cycle_changed=False,racks=out,warm=dict(start_K=float(Tw[0]),peak_K=peak,stored_heat_rise_J=warm_delta,buffer_kg=d['warm_store_kg'],buffer_cp_J_kg_K=c['buffer_cp_J_kg_K'],
        ammonia_at_peak=liquid_phase('Ammonia',peak),ammonia_at_340K=liquid_phase('Ammonia',340),
        water_at_peak=liquid_phase('Water',peak,1e6),water_example_100MW_340to400K_1MPa_200kPa_head=water,
        two_face_radiator_peak_MW=float(max(radiator_flux)*d['warm_radiator_m2']/1e6)),
        qualification='Heat-path and phase audit only. No qualified coating, radiator network, buffer material, pressure vessel or cyclic fatigue life is selected.')
    path=Path('results/transient/thermal_recovery/screen.json');path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
