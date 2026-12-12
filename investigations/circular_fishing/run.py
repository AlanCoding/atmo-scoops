"""Compact resonance, lift, finite-mother capture and Kevlar sizing screen."""
import json
from pathlib import Path
import numpy as np

from .model import solve,sortie
from investigations.v2_reel_capture.loads import payout,G0
from investigations.v2_reel_capture.reference import uniform_tether
from atmo_scoops.orbit import MU,R_EARTH

HERE=Path(__file__).resolve().parent


def calculate():
    source=json.loads((HERE.parent/'v2_reel_capture/reference_results.json').read_text())
    mass=source['spacecraft_mass_each_kg'];mother_mass=4*mass
    orbital=json.loads((HERE.parent/'v2_reel_capture/results.json').read_text())
    rp=R_EARTH+orbital['provenance']['perigee_km']*1000
    dv=source['drag']['scalar_delta_v_m_s']
    cases=[]
    for n,ld in [(5,0.),(5,1.),(4,0.),(4,1.)]:
        case=solve(n,rp,dv,ld)
        # Capture: mother is allowed to recoil; circular station control is off.
        captures=[]
        for g in [.02,.03,.05,.1]:
            load=payout(case['collector_state'],case['mother_state'],mass,g,mother_mass=mother_mass)
            if load['payout_stopped']:
                span=load['final_separation_km']*1000
                fiber=uniform_tether(load['tension_N'],span,.75e9)
                fiber['fraction_four_collectors_plus_mother']=fiber['fiber_mass_kg']/(4*mass+mother_mass)
            else:fiber=None
            captures.append(dict(collector_g=g,mother_g=g/4,payout=load,tether=fiber))
        case['captures']=captures
        launch_J=mass*abs(case['release_delta_v_m_s'])
        case['release_reaction_impulse_Ns']=launch_J
        case['mother_uncompensated_recoil_m_s']=launch_J/mother_mass
        case['launch_relative_energy_J']=.5*mass*case['release_delta_v_m_s']**2
        case['release_mean_acceleration_for_540m_m_s2']=case['release_delta_v_m_s']**2/(2*540)
        case['release_stroke_at_point1g_m']=case['release_delta_v_m_s']**2/(2*.1*G0)
        case['catch_interval_four_collectors_zero_service_s']=case['elapsed_s']/4
        case['catch_interval_four_collectors_one_hour_service_s']=(case['elapsed_s']+3600)/4
        # Transfer from corotating final radius to mother radius, point payload only.
        rm=case['mother_radius_m'];rc=R_EARTH+case['capture_altitude_km']*1000;w=np.sqrt(MU/rm**3)
        case['radial_retrieval_work_J']=mass*(MU*(1/rc-1/rm)-.5*w*w*(rm*rm-rc*rc))
        case['radial_retrieval_angular_momentum_kg_m2_s']=mass*w*(rm*rm-rc*rc)
        cases.append(case)
    fixed=[]
    radius=cases[0]['mother_radius_m']
    for ld in [-1.,0.,1.]:
        row=sortie(radius,4,rp,dv,ld)
        cs=np.array(row['collector_state']);ms=np.array(row['mother_state'])
        fixed.append(dict(lift_to_drag=ld,phase_error_deg=np.rad2deg(row['phase_error_rad']),
                          required_line_span_km=float(np.linalg.norm(ms[:2]-cs[:2])/1000),
                          elapsed_s=row['elapsed_s']))
    sensitivity=[]
    for factor in [.5,2.]:
        z=solve(5,rp,dv*factor,0.)
        sensitivity.append({key:z[key] for key in ['mother_altitude_km','reach_m','body_relative_speed_m_s','drag_dv_each_m_s']})
    mother_sensitivity=[]
    c=cases[0]
    for ratio in [1.,10.]:
        z=payout(c['collector_state'],c['mother_state'],mass,.05,mother_mass=ratio*mass)
        mother_sensitivity.append(dict(mother_mass_ratio=ratio,payout=z,
            fiber_mass_kg=uniform_tether(z['tension_N'],z['final_separation_km']*1000,.75e9)['fiber_mass_kg']
            if z['payout_stopped'] else None))
    return dict(assumptions=dict(collector_mass_kg=mass,mother_mass_kg=mother_mass,
                collectors=4,mother_mass_ratio=4,perigee_km=(rp-R_EARTH)/1000,
                drag_dv_each_m_s=dv,resonance_convention='mother turns : collector atmospheric passages',
                atmosphere='Fixed per-pass integrated reference drag; no primary system resizing',
                release='Direct from circular station altitude; required reaction reported',
                lift='L/D is aerodynamic lift-to-drag; positive inward; impulse-limit rotation',
                catch='Final collector apogee, radial station alignment; finite-mass mother free during payout',
                tether='Uniform Kevlar fiber at 0.75 GPa allowable; mass omitted from trajectories'),
                cases=cases,fixed_4_to_5_altitude_four_pass_attempts=fixed,drag_sensitivity=sensitivity,
                mother_mass_sensitivity=mother_sensitivity)


if __name__=='__main__':
    result=calculate();(HERE/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    for c in result['cases']:
        z=c['captures'][2]
        print(c['resonance_mother_collector'],c['lift_to_drag'],c['mother_altitude_km'],
              c['elapsed_s']/3600,c['reach_m']/1000,c['body_relative_speed_m_s'],
              z['payout']['final_separation_km'],z['tether']['fiber_mass_kg']/1000)
    print(result['fixed_4_to_5_altitude_four_pass_attempts'])
