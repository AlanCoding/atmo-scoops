"""Uniform-stress radial tether at one circular capture configuration.

This is a supported instantaneous configuration, not a release/retrieval cycle.
A real upper counterweight AND its tether balance the lower assembly load.
No infinite-mass anchor, massless tension member or hidden radial thrust.
"""
import math
import numpy as np
from scipy.integrate import simpson
from atmo_scoops.orbit import MU,R_EARTH


def configuration(rm,rd,ru,diver_kg,*,specific_allowable_J_kg=8.1e5,
                  density_kg_m3=1400.,samples=4001):
    """All radii from Earth's center, rm the zero-load circular anchor radius.

    Specific allowable = axial stress / density, not coupon ultimate strength.
    Effective gravity includes rotation at sqrt(mu/rm^3); tension contributes
    no net external force to the complete two-sided assembly.
    """
    if not R_EARTH<rd<rm<ru or min(diver_kg,specific_allowable_J_kg,density_kg_m3)<=0 or samples<5:
        raise ValueError('Positive masses/properties and ordered exterior radii required')
    w=math.sqrt(MU/rm**3);s=specific_allowable_J_kg;stress=s*density_kg_m3
    low=np.linspace(rd,rm,samples);up=np.linspace(rm,ru,samples)
    gl=lambda r:MU/r**2-w*w*r
    gu=lambda r:w*w*r-MU/r**2
    # Exact potentials; lower integration runs from the payload toward anchor.
    vl=MU*(1/rd-1/low)-.5*w*w*(low**2-rd**2)
    vu=.5*w*w*(ru**2-up**2)+MU*(1/ru-1/up)
    tip=diver_kg*gl(rd);Tl=tip*np.exp(vl/s);anchor=float(Tl[-1])
    top_tip=anchor*math.exp(-vu[0]/s);counterweight=top_tip/gu(ru)
    Tu=top_tip*np.exp(vu/s)
    lm=Tl/s;um=Tu/s  # linear mass T/(stress/rho)
    lower_mass=float(simpson(lm,x=low));upper_mass=float(simpson(um,x=up))
    # Independent force, energy and angular momentum sums include cable self-mass.
    scalar_force=diver_kg*gl(rd)+simpson(lm*gl(low),x=low)-counterweight*gu(ru)-simpson(um*gu(up),x=up)
    lower_force=diver_kg*gl(rd)+simpson(lm*gl(low),x=low)
    upper_force=counterweight*gu(ru)+simpson(um*gu(up),x=up)
    cable_mass=lower_mass+upper_mass
    total=diver_kg+counterweight+cable_mass
    first=diver_kg*rd+counterweight*ru+simpson(lm*low,x=low)+simpson(um*up,x=up)
    inertia=diver_kg*rd**2+counterweight*ru**2+simpson(lm*low**2,x=low)+simpson(um*up**2,x=up)
    potential=-MU*(diver_kg/rd+counterweight/ru+simpson(lm/low,x=low)+simpson(um/up,x=up))
    return dict(inputs=dict(rm=rm,rd=rd,ru=ru,diver_kg=diver_kg,specific_allowable_J_kg=s,density_kg_m3=density_kg_m3,samples=samples),
        angular_rate_s=w,lower_length_m=rm-rd,upper_length_m=ru-rm,
        lower_tip_tension_N=tip,anchor_tension_N=anchor,upper_tip_tension_N=top_tip,
        lower_mass_kg=lower_mass,upper_mass_kg=upper_mass,counterweight_kg=counterweight,
        cable_mass_kg=cable_mass,added_support_mass_kg=cable_mass+counterweight,
        anchor_solid_equivalent_diameter_m=math.sqrt(4*anchor/stress/math.pi),
        lower_tip_solid_equivalent_diameter_m=math.sqrt(4*tip/stress/math.pi),
        maximum_stress_Pa=stress,lower_area_taper=anchor/tip,upper_area_taper=anchor/top_tip,
        max_static_end_force_residual_N=float(max(abs(lower_force-anchor),abs(upper_force-anchor))),
        whole_configuration_force_residual_N=float(scalar_force),
        suspended_mass_kg=total,CM_radius_m=first/total,angular_momentum_kg_m2_s=w*inertia,
        mechanical_energy_J=.5*w*w*inertia+potential,
        radius_lower_m=low,tension_lower_N=Tl,radius_upper_m=up,tension_upper_N=Tu,
        scope='Conditional circular capture configuration; cables and counterweight included. No mother mass, reel, capture shock, lifetime, attitude control, deployment or repeated-sortie claim.')
