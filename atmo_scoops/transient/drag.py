"""Axial skin-friction impulse screen; coefficient is an engineering scenario.

Cf is an effective, wetted-area mean coefficient referenced to freestream
q = rho*v_relative**2/2. It is not a frontal-area drag coefficient, a calibrated
hypersonic correlation, or a model of wall heating.
"""
import math
import numpy as np


def skin_impulse(time_s, density_kg_m3, speed_m_s, diameter_m, length_m,
                 coefficient=0., area_multiplier=1.):
    if min(diameter_m,length_m)<=0 or min(coefficient,area_multiplier)<0:
        raise ValueError('Invalid external skin geometry/coefficient')
    area=math.pi*diameter_m*length_m*area_multiplier
    force=.5*np.asarray(density_kg_m3)*np.asarray(speed_m_s)**2*coefficient*area
    return dict(coefficient=coefficient,wetted_area_m2=area,
                impulse_Ns=float(np.trapezoid(force,time_s)),
                peak_force_N=float(np.max(force)),
                mechanical_work_J=float(np.trapezoid(force*np.asarray(speed_m_s),time_s)))


def air_viscosity(T):
    """Sutherland molecular-air approximation (SI); high-T extrapolation flagged."""
    T=np.asarray(T,dtype=float)
    return 1.716e-5*(T/273.15)**1.5*(273.15+110.4)/(T+110.4)


def flat_plate_laminar(time_s, density_kg_m3, speed_m_s, temperature_K,
                       diameter_m, length_m, wall_K=600., area_multiplier=1.,
                       *, turbulent_envelope=False):
    """Finite plate, frozen-air Eckert enthalpy/Blasius shear screening model.

    Boundary-layer edge is assumed equal to freestream. Not a transition,
    reacting-flow, shock-interaction or rarefied-flow solution. See
    modeling/aerodynamics/FLAT_PLATE_SHEAR.md before selecting this option.
    """
    from .thermo import properties,Y
    t,rho,U,T=np.broadcast_arrays(*[np.asarray(x,dtype=float) for x in
                                  (time_s,density_kg_m3,speed_m_s,temperature_K)])
    if t.ndim!=1 or len(t)<2 or np.any(np.diff(t)<=0):
        raise ValueError('Skin history requires increasing one-dimensional times')
    if (min(diameter_m,length_m,wall_K)<=0 or area_multiplier<0 or
        np.any(rho<=0) or np.any(U<=0) or np.any(T<=0) or
        not all(np.all(np.isfinite(x)) for x in (t,rho,U,T))):
        raise ValueError('Invalid skin-flow state or geometry')
    p=properties();R=float(Y@p.R);hh=Y@p.h
    if min(T.min(),wall_K)<p.T[0] or max(T.max(),wall_K)>p.T[-1]:
        raise ValueError('Skin temperature outside caloric table')
    he=np.interp(T,p.T,hh);hw=float(np.interp(wall_K,p.T,hh));Pr=.72
    haw=he+np.sqrt(Pr)*U**2/2
    href=.28*he+.5*hw+.22*haw
    if href.max()>hh[-1]:raise ValueError('Reference enthalpy outside caloric table')
    Ts=np.interp(href,hh,p.T)
    mu=air_viscosity(T);mus=air_viscosity(Ts)
    ratio=T/Ts;C=ratio*mus/mu
    Re=rho*U*length_m/mu
    cf=1.328*np.sqrt(C/Re)  # length average; local coefficient is half this
    laminar_cf=cf.copy()
    Restar=Re*ratio*mu/mus
    turbulent=None
    if turbulent_envelope:
        # NASA TP-2914, section 4.2: reference enthalpy, turbulent recovery,
        # local cf*=0.0592/Re_x*^.2. Integrating from 0 to L gives 0.074.
        # Convert reference dynamic pressure back to freestream q explicitly.
        ht=.28*he+.5*hw+.22*(he+Pr**(1/3)*U**2/2)
        if ht.max()>hh[-1]:raise ValueError('Turbulent reference enthalpy outside caloric table')
        Tt=np.interp(ht,hh,p.T);mut=air_viscosity(Tt)
        Rt=Re*(T/Tt)*mu/mut
        ct=(T/Tt)*.074/Rt**.2
        # Integrate max(local laminar, local turbulent) along the actual plate.
        # Taking max of the two LENGTH AVERAGES misses the laminar forebody
        # contribution when the turbulent branch dominates farther aft.
        # This is an explicit envelope, NOT a transition-location prediction.
        a=laminar_cf/2;b=.8*ct
        cross=np.minimum(1.,(a/b)**(1/.3))  # crossover x/L
        cf=2*a*np.sqrt(cross)+ct*(1-cross**.8)
        turbulent=(Tt,Rt,ct,cross)
    area=math.pi*diameter_m*length_m*area_multiplier
    q=.5*rho*U**2;force=q*area*cf
    J=float(np.trapezoid(force,t));qdt=float(np.trapezoid(q,t))
    peak=int(np.argmax(q));mfp=mu/rho*np.sqrt(np.pi/(2*R*T))
    # Reference-state thickness is a scale diagnostic, not a compressible profile.
    delta_proxy=5*length_m/np.sqrt(Restar)
    def weighted(mask):return float(np.trapezoid(force*np.asarray(mask),t)/J) if J else 0.
    out=dict(model='flat_plate_turbulent_envelope' if turbulent_envelope else 'flat_plate_laminar',wall_K=wall_K,Pr=Pr,
      coefficient=J/(area*qdt) if area*qdt else 0.,wetted_area_m2=area,
      impulse_Ns=J,peak_force_N=float(force.max()),
      mechanical_work_J=float(np.trapezoid(force*U,t)),
      peak_dynamic_state=dict(time_s=float(t[peak]),rho_kg_m3=float(rho[peak]),
        speed_m_s=float(U[peak]),temperature_K=float(T[peak]),dynamic_Pa=float(q[peak]),
        Re_L=float(Re[peak]),Re_reference_L=float(Restar[peak]),
        reference_K=float(Ts[peak]),Cf=float(cf[peak]),
        mean_free_path_m=float(mfp[peak]),Kn_D=float(mfp[peak]/diameter_m),
        reference_thickness_proxy_m=float(delta_proxy[peak])),
      impulse_fraction_Kn_D_above_001=weighted(mfp/diameter_m>.01),
      impulse_fraction_reference_above_2000K=weighted(Ts>2000),
      assumptions=['laminar attached smooth wall; zero pressure gradient',
        'freestream edge; frozen molecular air calorics; Sutherland viscosity',
        'no rarefaction correction or transition prediction; no wall-heating budget'])
    if turbulent is not None:
        Tt,Rt,ct,cross=turbulent
        out['peak_dynamic_state'].update(turbulent_reference_K=float(Tt[peak]),
          turbulent_Re_reference_L=float(Rt[peak]),turbulent_raw_Cf=float(ct[peak]),
          laminar_Cf=float(laminar_cf[peak]),envelope_crossover_x_m=float(cross[peak]*length_m))
        out.update(raw_turbulent_impulse_Ns=float(np.trapezoid(q*area*ct,t)),
          impulse_fraction_entire_hull_laminar_floor=weighted(cross>=1.),
          impulse_fraction_turbulent_Re_reference_above_1e7=weighted(Rt>1e7))
        out['assumptions'][0]='axial integral of maximum(local laminar, local turbulent); NOT a transition prediction'
        out['assumptions'].append('turbulent local 0.0592 law integrated to mean 0.074; low-Re floor is a comparison policy, not measured transition')
    return out
