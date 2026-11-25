"""Replay saved admission against explicitly incomplete attitude-error dynamics."""
import hashlib,json,math
from pathlib import Path
import numpy as np
from atmo_scoops.transient.io import read_result
from atmo_scoops.reboost import state_at
from atmo_scoops.orbit import Orbit,OMEGA
from investigations.robustness.run import SOURCE
from .model import error_response

HERE=Path(__file__).resolve().parent


def main():
    r=read_result(SOURCE);layout_path=HERE.parent/'packaged_geometry/layout.json'
    layout=json.loads(layout_path.read_text());d=r['inputs']['design'];h=r['hardware']
    o=Orbit(d['perigee_km'],d['apogee_km']);t0=np.array(r['time_s']);q0=np.array(r['history']['admitted_kg_s'])
    # Preserve all saved samples inside the interval, including dense hot-pass
    # points. Add exact interval ends; no atmosphere extrapolation is required.
    t=np.r_[-600.,t0[(t0>-600)&(t0<600)],600.];q=np.interp(t,t0,q0)
    rr,vr,vt=state_at(o,t);V=np.hypot(vr,vt-OMEGA*rr)
    arm=layout['mass']['center_m'][0];I=layout['mass']['inertia_about_CM_kg_m2'][2][2]
    K=q*V*arm
    nominal=error_response(t,K,I);refined=error_response(t,K,I,step=.25,rtol=2e-10)
    tail_arm=h['length_m']+4-arm;force=h['required_impulse_Ns']/d['burn_s']
    torque=float(max(K)*math.sin(math.radians(1.)))
    gas=np.asarray(r['gas_species_kg']).sum(axis=(1,2))+np.asarray(r['gas_reserve_species_kg']).sum(axis=1)
    liquid=np.asarray(r['liquid_species_kg']).sum(axis=1)
    # Upper bound on stored-fluid contribution if every kilogram were at the
    # most distant x endpoint; an evidence bound, not a guessed inertia history.
    max_fluid_I=float(max(gas+liquid)*(max(arm,h['length_m']-arm)**2+(d['bore_m']/2)**2))
    result=dict(source=str(SOURCE),source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        package_source_sha256=hashlib.sha256(layout_path.read_bytes()).hexdigest(),
        qualified=False,scope='Incremental inlet-flux contribution with held dry inertia; not a complete stability or controlled-flight result',
        equation='I*theta_ddot = mdot*V*arm*theta; nominal attitude tracking, exterior moments and incremental controls separated',
        arm_m=arm,inertia_kg_m2=I,peak_coefficient_Nm_rad=float(max(K)),
        peak_efold_s=math.sqrt(I/max(K)),torque_at_one_degree_Nm=torque,
        nominal=nominal,refined_final_angle=refined['final_angle'],
        relative_final_angle_difference=refined['final_angle']/nominal['final_angle']-1,
        initial_angle_example_deg=.01,final_angle_example_deg=.01*nominal['final_angle'],
        tail_arm_m=tail_arm,thrust_N=force,
        equivalent_tail_lateral_force_N=torque/tail_arm,
        equivalent_gimbal_deflection_deg=math.degrees(math.asin(torque/tail_arm/force)),
        differential_thrust_fraction_at_hull_radius=torque/(force*h['outside_m']/2),
        retained_fluid_inertia_upper_fraction=max_fluid_I/I,
        exclusions=['Exterior inlet/spillage/side/fin force and moment maps',
            'Finite-steering nominal attitude and gravity-gradient tracking torque',
            'Incremental control, actuator dynamics and saturation',
            'Internal gas angular momentum, rotating-machine gyros and flexible structure',
            'Coupled incidence-dependent admission and thermal response'])
    forcing=HERE/'forcing.npz'
    np.savez_compressed(forcing,time_s=t,admitted_kg_s=q,relative_speed_m_s=V,coefficient_Nm_rad=K)
    result['forcing_sha256']=hashlib.sha256(forcing.read_bytes()).hexdigest()
    (HERE/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k not in ('histories','nominal','exclusions')},indent=2))


if __name__=='__main__':main()
