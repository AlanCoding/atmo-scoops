"""Mass/low-Re trade without inventing a compressor stall/efficiency map."""
from dataclasses import replace
import math
from atmo_scoops.compressor import Compressor,bank_mass

def blade_skin_screen(bank,inlet,spec):
    """Attached smooth laminar blade-face analogy, not calibrated turbomachinery.

    Reversible row head and viscous dissipation are separated. Neglects adverse
    gradients, separation, clearance, turning, wakes and compressibility.
    """
    c=bank['row_chord_m'];D=bank['module_diameter_m'];h=D*(1-spec.hub_tip_ratio)/2
    annulus=math.pi*D**2/4*(1-spec.hub_tip_ratio**2)
    area_ratio=2*bank['blades_per_row']*c*h/annulus
    U=spec.tip_speed_m_s*(1+spec.hub_tip_ratio)/2;Ca=spec.axial_velocity_m_s
    W=math.hypot(U,Ca);Re=inlet['rho_kg_m3']*W*c/inlet['mu_Pa_s']
    cf=1.328/math.sqrt(Re)
    rotor_loss=.5*cf*W**3*area_ratio/Ca
    Res=inlet['rho_kg_m3']*Ca*c/inlet['mu_Pa_s']
    stator_loss=.5*(1.328/math.sqrt(Res))*Ca**2*area_ratio
    ideal=spec.loading_coefficient*U**2
    mean_free_path=inlet['mu_Pa_s']/inlet['rho_kg_m3']*math.sqrt(math.pi/(2*inlet['R_J_kg_K']*inlet['T_K']))
    pitch=math.pi*D/bank['blades_per_row']
    return dict(Re_rotor_chord=Re,Re_stator_chord=Res,relative_Mach=W/inlet['sound_m_s'],
        blade_surface_to_annulus=area_ratio,rotor_skin_J_kg_row=rotor_loss,
        stator_skin_J_kg_row=stator_loss,ideal_row_head_J_kg=ideal,
        attached_skin_efficiency_ratio=ideal/(ideal+rotor_loss+stator_loss),
        Kn_pitch=mean_free_path/pitch,
        qualified_map=False,
        scope='Conditional smooth attached blade-face dissipation only; neither measured block efficiency nor a rigorous efficiency bound')

def family(Q,head,power,inlet,diameters=(.25,.5,1.,2.)):
    base=Compressor(module_diameter_m=.5,tip_speed_m_s=350.,axial_velocity_m_s=100.)
    result=[]
    for D in diameters:
        spec=replace(base,module_diameter_m=D)
        b=bank_mass(Q,head,power,spec,inlet)
        result.append(dict(module_cap_m=D,bank=b,skin=blade_skin_screen(b,inlet,spec)))
    return result
