"""Independent Newtonian audit of saved propulsion and capture schedules.

Saved inventories/forcing make this an offline one-way audit, not a newly closed
collector. The orbit is integrated; gas/thermal states are not re-integrated.
"""
import numpy as np
from scipy.integrate import solve_ivp
from atmo_scoops.orbit import Orbit,MU,OMEGA
from atmo_scoops.transient.hardware import compile_hardware
from atmo_scoops.transient.inputs import read_config
from atmo_scoops.transient.drag import air_viscosity
from atmo_scoops.transient.thermo import properties,Y
from investigations.orbit_audit.lighting import state,orientation,inclination

def invariants(pos,vel):
    r=np.linalg.norm(pos);energy=vel@vel/2-MU/r;h=np.cross(pos,vel)
    ev=((vel@vel-MU/r)*pos-(pos@vel)*vel)/MU;a=-MU/(2*energy);e=np.linalg.norm(ev)
    return dict(energy=float(energy),h=h,perigee_m=a*(1-e),apogee_m=a*(1+e),inclination_deg=np.degrees(np.arccos(h[2]/np.linalg.norm(h))))

def audit(source,*,sun_synchronous=False,step_s=10.,rtol=1e-10,load_factor=1.):
    cfg=source['inputs'];d=cfg['design'];c=cfg['capabilities'];o=Orbit(d['perigee_km'],d['apogee_km']);hw=compile_hardware(*read_config(cfg));f=hw['forcing']
    rot=orientation(inclination(o) if sun_synchronous else 0.)
    t=np.asarray(source['time_s']);pos,vel=state(o,t,rot)
    # Summation includes product still aboard, all process gas and preload. Internal
    # compression/liquefaction does not change translational inertial mass.
    wet=source['dry_kg']+np.asarray(source['gas_species_kg']).sum(axis=(1,2))+np.asarray(source['liquid_species_kg']).sum(axis=1)+np.asarray(source['gas_reserve_species_kg']).sum(axis=1)
    ft=np.asarray(f['time']);U=np.asarray(f['speed']);temp=np.asarray(f['temperature']);rho=np.asarray(f['pressure'])/U**2
    # The forcing is inlet-windowed. The omitted upper-tail impulse is exposed;
    # normalize the reference profile to the hardware's exact geometric budget.
    A=np.pi*d['bore_m']**2/4;inlet=A*rho*U**2
    inlet*=hw['geometric_impulse_Ns']/np.trapezoid(inlet,ft)
    if c['skin_model']=='flat_plate_laminar':
        p=properties();hh=Y@p.h;he=np.interp(temp,p.T,hh);wall=np.interp(c['skin_wall_K'],p.T,hh)
        Ts=np.interp(.28*he+.5*wall+.22*(he+np.sqrt(.72)*U**2/2),hh,p.T)
        muc=air_viscosity(Ts)*temp/Ts
        skin=.664*np.pi*hw['outside_m']*np.sqrt(hw['length_m']*rho*muc)*U**1.5*c['skin_area_multiplier']
    else:skin=.5*rho*U**2*np.pi*hw['outside_m']*hw['length_m']*c['skin_friction_coefficient']*c['skin_area_multiplier']
    skin*=hw['skin_friction']['impulse_Ns']/np.trapezoid(skin,ft)
    lam=hw['arc']['steering_lagrange_multiplier'];vp=o.h/o.rp;vex=d['isp_s']*9.80665
    thrust=2*c['eta_thruster']*hw['thrust_W']/vex
    def rhs(now,y):
        rp,vp_ref=state(o,np.array(now),rot);er=rp/np.linalg.norm(rp);et=np.cross(rot[:,2],er)
        rr=np.linalg.norm(rp);vr=vp_ref@er;vt=vp_ref@et
        radial=lam*vr/vp;tangential=rr/o.rp+lam*(vt/vp-rr/o.rp)
        direction=(radial*er+tangential*et)/np.hypot(radial,tangential)
        relative=y[3:6]-np.cross([0,0,OMEGA],y[:3]);speed=np.linalg.norm(relative);nominal=np.interp(now,ft,U)
        ratio=speed/nominal
        # Compare same density history; incidence orientation changes molecular
        # momentum flux. Sutherland-state skin speed dependence is approximate.
        F=(np.interp(now,ft,inlet)*ratio**2+np.interp(now,ft,skin)*ratio**1.5)*load_factor
        external=-F*relative/speed
        if abs(now)<d['burn_s']/2:external+=thrust*load_factor*direction
        acceleration=external/np.interp(now,t,wet)
        gravity=-MU*y[:3]/np.linalg.norm(y[:3])**3
        return np.r_[y[3:6],gravity+acceleration,y[3:6]@acceleration,np.cross(y[:3],acceleration)]
    initial=np.r_[pos[0],vel[0],0.,0.,0.,0.];y=initial;states=[];times=[]
    points=sorted(set([float(t[0]),-d['burn_s']/2,d['burn_s']/2,float(t[-1])]))
    for a,b in zip(points[:-1],points[1:]):
        result=solve_ivp(rhs,(a,b),y,method='DOP853',rtol=rtol,atol=1e-7,max_step=step_s,dense_output=True)
        if not result.success:raise RuntimeError(result.message)
        ts=t[(t>=a)&(t<b)];states.extend(result.sol(ts).T);times.extend(ts);y=result.y[:,-1]
    states.append(y);times.append(t[-1]);states=np.array(states);start=invariants(initial[:3],initial[3:6]);end=invariants(y[:3],y[3:6])
    refp,refv=state(o,np.asarray(times),rot)
    return dict(geometry='sun_synchronous' if sun_synchronous else 'equatorial_prograde',source_mass_range_kg=[float(wet.min()),float(wet.max())],
        perigee_error_m=float(end['perigee_m']-start['perigee_m']),apogee_error_m=float(end['apogee_m']-start['apogee_m']),
        inclination_error_deg=float(end['inclination_deg']-start['inclination_deg']),
        energy_change_J_kg=end['energy']-start['energy'],specific_h_change_m2_s=(end['h']-start['h']).tolist(),
        work_audit_J_kg=float(end['energy']-start['energy']-y[6]),torque_audit_m2_s=(end['h']-start['h']-y[7:10]).tolist(),
        time_s=list(times),altitude_displacement_m=(np.linalg.norm(states[:,:3],axis=1)-np.linalg.norm(refp,axis=1)).tolist(),
        final_position_offset_m=float(np.linalg.norm(states[-1,:3]-refp[-1])),load_factor=load_factor,
        limitations=['Saved density and internal mass histories: no coupled atmosphere/collector feedback',
          'No J2 or wind in the single-pass Cartesian integrator; rotation included',
          'Forward schedule replay, not a restored or feasible new mission',
          'Capture/spillage momentum follows current geometric budget; no extra pressure drag'])
