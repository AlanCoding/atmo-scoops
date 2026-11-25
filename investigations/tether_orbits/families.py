"""Impulse-limit N:(N−1) release/capture families for a controlled mothership.

This is a kinematic boundary solver, not a free infinite-momentum platform.
The mother's orbit is explicitly maintained by external control. Reaction
impulse/torque and retrieval changes are reported for hardware sizing.
"""
import math
import numpy as np
from scipy.optimize import brentq
from atmo_scoops.orbit import MU,R_EARTH,OMEGA

def ellipse(rp,ra):
    if not R_EARTH<rp<=ra:raise ValueError('Require bound exterior ellipse')
    a=(rp+ra)/2
    return dict(rp=rp,ra=ra,a=a,period=2*np.pi*np.sqrt(a**3/MU),vp=np.sqrt(2*MU*ra/(rp*(rp+ra))),va=np.sqrt(2*MU*rp/(ra*(rp+ra))))

def descent(rp,ra,passes,dry_kg,initial_inventory_kg,batch_kg,extra_impulse_Ns):
    """Perfectly retained equatorial co-rotating air plus explicit extra drag.

    Half of the pre-pass and post-pass orbital periods contributes to each
    encounter leg. Impulses occur exactly at perigee; rp therefore stays fixed.
    """
    o=ellipse(rp,ra);mass=dry_kg+initial_inventory_kg;rows=[];elapsed=0.
    for j in range(passes):
        before=o;v_before=o['vp'];v_air=OMEGA*rp
        v_after=(mass*v_before+batch_kg*v_air-extra_impulse_Ns)/(mass+batch_kg)
        if v_after<=np.sqrt(MU/rp):raise ValueError('Perigee becomes apogee; assumed dive family invalid')
        energy=v_after*v_after/2-MU/rp
        new_a=-MU/(2*energy);o=ellipse(rp,2*new_a-rp)
        elapsed+=(before['period']+o['period'])/2
        # Translational kinetic loss including the captured stream; explicit
        # extra-drag work is not mistaken for retained-gas thermal energy.
        rows.append(dict(pass_number=j+1,mass_before_kg=mass,mass_after_kg=mass+batch_kg,
            incoming_air_kg=batch_kg,air_speed_m_s=v_air,perigee_speed_before_m_s=v_before,perigee_speed_after_m_s=v_after,
            momentum_residual_Ns=(mass+batch_kg)*v_after-mass*v_before-batch_kg*v_air+extra_impulse_Ns,
            kinetic_loss_J=.5*mass*v_before**2+.5*batch_kg*v_air**2-.5*(mass+batch_kg)*v_after**2,
            apogee_km=(o['ra']-R_EARTH)/1000,period_s=o['period']))
        mass+=batch_kg
    return dict(final=o,elapsed_s=elapsed,final_mass_kg=mass,passes=rows)

def solve(passes,*,perigee_km=85.,dry_kg=3e6,initial_inventory_kg=0.,batch_kg=7000.,extra_impulse_Ns=1e6,mother_mass_kg=1e7):
    if passes<2 or min(dry_kg,mother_mass_kg)<=0 or min(initial_inventory_kg,batch_kg,extra_impulse_Ns)<0:raise ValueError('Invalid sortie inputs')
    rp=R_EARTH+perigee_km*1000
    def trial(ra):
        path=descent(rp,ra,passes,dry_kg,initial_inventory_kg,batch_kg,extra_impulse_Ns);f=path['final'];omega=f['va']/f['ra']
        return omega*path['elapsed_s']-2*np.pi*(passes-1),path,omega
    # A low trial can circularize before the final pass. It is outside this
    # family, not a root failure and not grounds to discard a higher valid root.
    valid=[]
    for h in np.linspace(max(400.,perigee_km+100.),20000.,101):
        try:valid.append((R_EARTH+h*1000,trial(R_EARTH+h*1000)[0]))
        except ValueError:continue
    brackets=[(a[0],b[0]) for a,b in zip(valid[:-1],valid[1:]) if a[1]*b[1]<=0]
    if len(brackets)!=1:raise ValueError('Require one bracketed resonance in 400–20,000 km scope')
    lower,upper=brackets[0]
    release=brentq(lambda x:trial(x)[0],lower,upper,xtol=1e-5)
    residual,path,omega=trial(release);final=path['final'];rm=(MU/omega**2)**(1/3);initial=ellipse(rp,release)
    release_delta=initial['va']-omega*release;mass0=dry_kg+initial_inventory_kg;J=mass0*release_delta
    capture=final['ra'];mf=path['final_mass_kg'];relative=final['va']-omega*capture
    # At a release kick, a finite mother receives -J and a compensating
    # attitude/angular impulse. Keeping its orbit prescribed costs external
    # actuation. Hardware closure cannot erase these terms.
    torque=J*(release-rm)
    # Moving the captured mass from the radial tip to the orbital radius while
    # retaining the fixed angular rate changes both energy and angular momentum.
    retrieval_E=mf*(.5*omega**2*(rm**2-capture**2)+MU*(1/capture-1/rm))
    retrieval_H=mf*omega*(rm**2-capture**2)
    lowering_E=mass0*(.5*omega**2*(release**2-rm**2)+MU*(1/rm-1/release))
    lowering_H=mass0*omega*(release**2-rm**2)
    kick_E=.5*mass0*(initial['va']**2-(omega*release)**2)
    kick_H=mass0*release*release_delta
    control_E=lowering_E+kick_E+retrieval_E
    control_H=lowering_H+kick_H+retrieval_H
    new_mass=mf-mass0
    air_E=new_mass*(.5*(OMEGA*rp)**2-MU/rp)
    dissipation=sum(z['kinetic_loss_J'] for z in path['passes'])
    final_E=new_mass*(-MU/(2*rm))
    final_H=new_mass*omega*rm**2
    energy_residual=control_E+air_E-dissipation-final_E
    angular_residual=control_H+new_mass*OMEGA*rp**2-passes*extra_impulse_Ns*rp-final_H
    return dict(ratio=f'{passes}:{passes-1}',passes=passes,inputs=dict(perigee_km=perigee_km,dry_kg=dry_kg,initial_inventory_kg=initial_inventory_kg,batch_kg=batch_kg,extra_impulse_Ns=extra_impulse_Ns,mother_mass_kg=mother_mass_kg),
        release_altitude_km=(release-R_EARTH)/1000,capture_altitude_km=(capture-R_EARTH)/1000,mother_altitude_km=(rm-R_EARTH)/1000,
        release_depth_km=(rm-release)/1000,capture_depth_km=(rm-capture)/1000,sortie_s=path['elapsed_s'],mother_period_s=2*np.pi/omega,
        phase_error_rad=residual,capture_speed_error_m_s=relative,release_delta_v_m_s=release_delta,release_impulse_Ns=J,
        mother_uncompensated_delta_v_m_s=-J/mother_mass_kg,release_attitude_impulse_N_m_s=-torque,
        relative_release_kinetic_J=.5*mass0*release_delta**2,finite_mother_recoil_kinetic_J=J**2/(2*mother_mass_kg),
        retrieval_energy_J=retrieval_E,retrieval_angular_momentum_kg_m2_s=retrieval_H,
        lowering_energy_J=lowering_E,release_kick_energy_J=kick_E,net_control_energy_J=control_E,
        net_control_angular_momentum_kg_m2_s=control_H,orbital_control_work_J=omega*control_H,
        net_mechanical_work_J=control_E-omega*control_H,energy_balance_J=energy_residual,angular_balance_kg_m2_s=angular_residual,
        dissipated_encounter_energy_J=dissipation,
        controlled_platform=True,release_below_mother=bool(release<rm),trajectory=path,physical_payoff_days=None,
        scope='Impulse-limit equatorial controlled-platform kinematics; no finite-thrust diver, no hardware/thermal qualification')


def solve_recoiling(passes,**inputs):
    """Finite-mass mother flies its post-release ellipse without powered holding.

    The radial tether follows local vertical; its attitude torque is a separate
    requirement. At capture both mother and diver return to their initial apsis
    direction. This closes translational position, velocity and epoch in the
    impulsive two-body approximation, not full flexible-tether attitude motion.
    """
    from scipy.optimize import least_squares
    reference=solve(passes,**inputs);q=reference['inputs'];rp=R_EARTH+q['perigee_km']*1000
    mass0=q['dry_kg']+q['initial_inventory_kg'];M=q['mother_mass_kg']
    def calculate(x):
        ra,rm=R_EARTH+np.array(x)*1000
        path=descent(rp,ra,passes,q['dry_kg'],q['initial_inventory_kg'],q['batch_kg'],q['extra_impulse_Ns'])
        initial=ellipse(rp,ra);v0=np.sqrt(MU/rm);omega0=v0/rm;dv=initial['va']-omega0*ra;J=mass0*dv
        vm=v0-J/M;em=vm*vm/2-MU/rm
        if em>=0:raise ValueError('Release unbinds mother')
        am=-MU/(2*em);Tm=2*np.pi*np.sqrt(am**3/MU);omega=vm/rm;f=path['final']
        residual=np.array([(omega*f['ra']-f['va'])/1000.,(path['elapsed_s']-(passes-1)*Tm)/1000.])
        return residual,path,dict(rm=rm,ra=ra,vm=vm,omega=omega,omega0=omega0,J=J,dv=dv,Tm=Tm,am=am)
    x0=[reference['release_altitude_km'],reference['mother_altitude_km']]
    # Parameter ranges are solver scope. Restrict step/domain explicitly, and
    # fail on an invalid family rather than replacing a failed state with zero.
    opt=least_squares(lambda x:calculate(x)[0],x0,bounds=([max(400.,q['perigee_km']+200),300.],[20000.,20000.]),xtol=1e-12,ftol=1e-12,gtol=1e-12,max_nfev=80)
    residual,path,a=calculate(opt.x);f=path['final'];mf=path['final_mass_kg'];rc=f['ra'];rm=a['rm']
    if not opt.success or np.max(abs(residual))>1e-8:raise RuntimeError('Finite-mother resonance did not close')
    center=(M*rm+mf*rc)/(M+mf);center_v=a['omega']*center
    center_E=center_v**2/2-MU/center;center_a=-MU/(2*center_E);center_e=abs(center*center_v**2/MU-1)
    return dict(ratio=reference['ratio'],inputs=q,solver=dict(success=bool(opt.success),nfev=int(opt.nfev),scaled_residual=residual.tolist()),
        release_altitude_km=float(opt.x[0]),mother_release_altitude_km=float(opt.x[1]),capture_altitude_km=(rc-R_EARTH)/1000,
        mother_other_apsis_km=(2*a['am']-rm-R_EARTH)/1000,release_below_mother=bool(a['ra']<rm),capture_depth_km=(rm-rc)/1000,
        release_delta_v_m_s=a['dv'],release_impulse_Ns=a['J'],mother_recoil_delta_v_m_s=-a['J']/M,
        mother_period_s=a['Tm'],sortie_s=path['elapsed_s'],epoch_error_s=residual[1]*1000,capture_speed_error_m_s=residual[0]*1000,
        release_attitude_impulse_N_m_s=-a['J']*(a['ra']-rm),
        postcapture_combined_CM_altitude_km=(center-R_EARTH)/1000,postcapture_combined_perigee_km=(center_a*(1-center_e)-R_EARTH)/1000,
        postcapture_combined_apogee_km=(center_a*(1+center_e)-R_EARTH)/1000,
        trajectory=path,scope='Finite translating mother; impulsive perigee drag/release, prescribed radial tether attitude, no external thrust during separated coast; no structural/attitude qualification')


def capture_miss(family,*,batch_multiplier=1.,extra_drag_multiplier=1.,timing_error_s=0.):
    """Uncontrolled off-nominal capture miss at a frozen finite-mother design."""
    from atmo_scoops.orbit import Orbit
    from investigations.orbit_audit.lighting import state
    q=family['inputs'];rp=R_EARTH+q['perigee_km']*1000;ra=R_EARTH+family['release_altitude_km']*1000
    path=descent(rp,ra,int(family['ratio'].split(':')[0]),q['dry_kg'],q['initial_inventory_kg'],q['batch_kg']*batch_multiplier,q['extra_impulse_Ns']*extra_drag_multiplier)
    mother=Orbit(family['mother_release_altitude_km'],family['mother_other_apsis_km'])
    pos,vel=state(mother,np.array(path['elapsed_s']+timing_error_s));radius=np.linalg.norm(pos);er=pos/radius;et=np.cross([0,0,1],er)
    L=family['capture_depth_km']*1000;tip=(radius-L)*er
    tip_velocity=(vel@er)*er+(1-L/radius)*(vel@et)*et
    diver=np.array([path['final']['ra'],0.,0.]);dv=np.array([0.,path['final']['va'],0.])
    return dict(batch_multiplier=batch_multiplier,extra_drag_multiplier=extra_drag_multiplier,timing_error_s=timing_error_s,
        arrival_shift_s=path['elapsed_s']-family['sortie_s'],position_miss_m=float(np.linalg.norm(tip-diver)),velocity_miss_m_s=float(np.linalg.norm(tip_velocity-dv)),
        radial_miss_m=float(tip[0]-diver[0]),along_track_miss_m=float(tip[1]-diver[1]))
