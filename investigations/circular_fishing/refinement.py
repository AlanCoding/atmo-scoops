"""Collector-only mass sensitivity and finite launch screen; no v1 redesign."""
import json
from pathlib import Path
import numpy as np
from .model import solve,sortie,R_EARTH
from .launch import launch,G0
from investigations.v2_reel_capture.loads import payout
from investigations.v2_reel_capture.reference import uniform_tether

HERE=Path(__file__).resolve().parent


def calculate():
    old=json.loads((HERE/'results.json').read_text())
    assumptions=old['assumptions'];original_mass=assumptions['collector_mass_kg']
    impulse=original_mass*assumptions['drag_dv_each_m_s']
    rp=R_EARTH+assumptions['perigee_km']*1000
    mother_mass=assumptions['mother_mass_kg'];mass=1e6
    sensitivity=[]
    for m in [original_mass,847496.6643146229,900000.,mass,1100000.,1200000.]:
        c=solve(5,rp,impulse/m)
        sensitivity.append(dict(mass_kg=m,**{k:c[k] for k in ['mother_altitude_km','reach_m',
            'body_relative_speed_m_s','radial_tip_velocity_mismatch_m_s','drag_dv_each_m_s']}))
    cases=[solve(n,rp,impulse/mass,ld) for n,ld in [(5,0.),(5,1.),(4,0.),(4,1.)]]
    c=cases[0]
    capture=payout(c['collector_state'],c['mother_state'],mass,.05,mother_mass=mother_mass)
    assert capture['payout_stopped']
    capture['fiber_mass_kg']=uniform_tether(capture['tension_N'],capture['final_separation_km']*1000,.75e9)['fiber_mass_kg']
    launches=[]
    for offset,g in [(100000.,.1),(-100000.,.1),(-200000.,.05),(100000.,.05)]:
        row=launch(c['mother_radius_m'],offset,rp,g)
        if row['target_reached']:
            row['shared_launch_capture_fiber_kg']=uniform_tether(mass*max(g,.05)*G0,
                max(row['max_line_km'],capture['final_separation_km'])*1000,.75e9)['fiber_mass_kg']
        launches.append(row)
    phase=[]
    for ld in [0.,1.]:
        row=sortie(c['mother_radius_m'],4,rp,impulse/mass,ld)
        phase.append(dict(lift_to_drag=ld,phase_error_deg=float(np.rad2deg(row['phase_error_rad']))))
    dv=abs(c['release_delta_v_m_s'])
    ideal=[dict(g=g,acceleration_min=dv/(g*G0)/60,stroke_km=dv**2/(2*g*G0)/1000) for g in [.02,.05,.1]]
    return dict(assumptions=dict(collector_kg=mass,mother_kg=mother_mass,drag_impulse_Ns=impulse,
        peak_drag_N=32494.137864,perigee_km=assumptions['perigee_km'],
        caveat='Prescribed inherited drag, fixed dry inertial mass, no new collection/thermal cycle; '
        'finite launches reach target perigee but require resonance retargeting. '
        'Capture permits recoil; launch actively holds mother circular; massless cable dynamics.'),
        mass_sensitivity=sensitivity,resonant_cases=cases,capture=capture,launch_cases=launches,
        fixed_station_four_pass_attempts=phase,ideal_aligned_acceleration=ideal)


if __name__=='__main__':
    data=calculate();(HERE/'refinement.json').write_text(json.dumps(data,indent=2)+'\n')
    print(json.dumps({k:v for k,v in data.items() if k!='resonant_cases'},indent=2))
