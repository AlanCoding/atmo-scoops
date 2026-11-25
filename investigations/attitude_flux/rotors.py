"""Angular momentum implied by already-charged rotor kinetic energies.

Algebraic layout requirements only. Handed compressor modules are a proposed
control/design choice, not selected or physically calibrated hardware.
"""
import hashlib
import json
import math
from pathlib import Path
import numpy as np
from atmo_scoops.transient.io import read_result
from atmo_scoops.reboost import state_at
from atmo_scoops.orbit import Orbit, MU, OMEGA
from investigations.robustness.run import SOURCE

HERE=Path(__file__).parent


def bank_momentum(bank):
    omega=bank['shaft_rpm']*2*math.pi/60
    if omega<=0 or bank['modules']<1:
        raise ValueError('Positive shaft speed and module count required')
    momentum=2*bank['spin_energy_J']/omega
    n=bank['modules']
    return dict(modules=n, shaft_rad_s=omega, angular_momentum_Nms=momentum,
        polar_inertia_kg_m2=momentum/omega,
        paired_opposite_module_counts=[n//2,n//2], unpaired_modules=n%2,
        paired_residual_Nms=momentum/n*(n%2))


def free_body_spin(relative_momenta, relative_energies, total_axial_inertia):
    """Zero initial angular momentum, internal motors, no external roll torque.

Total inertia includes rotor inertia. The state coordinate is rotor speed
relative to the craft. The cross term matters for the inertial energy balance.
"""
    H=sum(relative_momenta)
    omega=-H/total_axial_inertia
    return dict(body_rate_rad_s=omega, body_angular_momentum_Nms=total_axial_inertia*omega,
        total_angular_momentum_Nms=total_axial_inertia*omega+H,
        total_inertial_energy_J=sum(relative_energies)-H*H/(2*total_axial_inertia),
        body_rotation_energy_J=.5*total_axial_inertia*omega**2)


def velocity_heading_rate(radius, radial_speed, tangential_speed, mu=MU, atmosphere_omega=OMEGA):
    """cross(v_air, d(v_air)/dt)/|v_air|² in inertial axes."""
    vr=np.asarray(radial_speed);vt=np.asarray(tangential_speed);r=np.asarray(radius)
    uy=vt-atmosphere_omega*r
    ax=-mu/r**2+atmosphere_omega*vt
    ay=-atmosphere_omega*vr
    return (vr*ay-uy*ax)/(vr**2+uy**2)


def main():
    source=read_result(SOURCE)
    layout_path=HERE.parent/'packaged_geometry/layout.json'
    layout=json.loads(layout_path.read_text());hw=source['hardware'];d=source['inputs']['design']
    I=layout['mass']['inertia_about_CM_kg_m2'][0][0]
    families={}
    for name,banks in (('dive',hw['banks']),('coast',hw['coast_banks'])):
        rows=[bank_momentum(b) for b in banks]
        H=sum(r['angular_momentum_Nms'] for r in rows)
        residual=sum(r['paired_residual_Nms'] for r in rows)
        families[name]=dict(banks=rows, all_same_direction_Nms=H,
            paired_residual_upper_Nms=residual,
            free_body=free_body_spin([H],[sum(b['spin_energy_J'] for b in banks)],I),
            paired_free_body_rate_rad_s=-residual/I,
            simultaneous_1percent_pair_speed_mismatch_upper_Nms=.01*(H-residual)+residual,
            energy_J=sum(b['spin_energy_J'] for b in banks))
    # Nominal inertial pointing-rate scale for atmosphere-relative velocity in
    # the existing equatorial rotating-air orbit. A sun-synchronous vector orbit
    # has a different forcing and is explicitly outside this conditional audit.
    o=Orbit(d['perigee_km'],d['apogee_km'])
    t=np.linspace(-d['pump_lead_s'],d['pump_stop_s'],4001)
    r,vr,vt=state_at(o,t);h=r*vt;e=o.e
    anomaly=np.unwrap(np.arctan2(vr*h/(MU*e),(h*h/(MU*r)-1)/e))
    heading=anomaly+np.arctan2(vt-OMEGA*r,vr)
    pointing=velocity_heading_rate(r,vr,vt)
    numerical=np.gradient(heading,t)
    rate=float(max(abs(pointing)))
    arm=hw['length_m']+4-layout['mass']['center_m'][0]
    thrust=hw['required_impulse_Ns']/d['burn_s']
    dive=families['dive']
    gyro=dive['all_same_direction_Nms']*rate
    result=dict(source=str(SOURCE),source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        layout_sha256=hashlib.sha256(layout_path.read_bytes()).hexdigest(),
        inertia_kg_m2=I,families=families,
        nominal_max_pointing_rate_rad_s=rate,all_co_rotating_gyro_torque_Nm=gyro,
        heading_derivative_relative_error=float(max(abs(pointing[2:-2]-numerical[2:-2]))/rate),
        paired_gyro_torque_upper_Nm=dive['paired_residual_upper_Nms']*rate,
        equivalent_tail_gimbal_deg=math.degrees(math.asin(gyro/(arm*thrust))),
        qualified=False,physics_changed=False,
        interpretation='Full-speed bounds, with synchronous equal-speed counter-rotating module pairs proposed. No actual actuator trajectory, paired-machine qualification or free control hardware is assumed.')
    (HERE/'rotor_results.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
