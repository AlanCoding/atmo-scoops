"""Independent coast-radiation quadrature and material/phase validity checks."""
import math
from scipy.integrate import quad
import CoolProp.CoolProp as CP

SIGMA=5.670374419e-8

def exposure_required(hot,cold,*,mass,area,cp,emissivity=.8,view=.7,absorbed=80.,control_floor=None):
    """Integral of exposure fraction in seconds, not elapsed deployment time.

    area is both emitting faces; cp may depend on temperature. Absorbed flux is
    per emitting area under the same view-factor convention as the source model.
    None means the requested endpoint is at/below radiative equilibrium.
    """
    if min(mass,area,emissivity,view,cold)<=0 or hot<cold:raise ValueError('Invalid thermal geometry/state')
    if hot==cold:return 0.
    if emissivity*SIGMA*cold**4<=absorbed:return None
    if control_floor is not None and cold<=control_floor:return None
    def rate(T):
        control=1. if control_floor is None else min(1.,(T-control_floor)/.5)
        return cp(T)/(control*(emissivity*SIGMA*T**4-absorbed))
    return mass/(area*view)*quad(rate,cold,hot,epsabs=1e-7,epsrel=2e-8,points=[] if control_floor is None or not cold<control_floor+.5<hot else [control_floor+.5])[0]

def constant_cp_exposure(hot,cold,*,mass,area,cp,emissivity,view):
    """Independent exact vacuum limit for the numerical quadrature test."""
    return mass*cp/(3*area*view*emissivity*SIGMA)*(cold**-3-hot**-3)

def liquid_phase(fluid,T,pressure=None):
    critical=float(CP.PropsSI('Tcrit',fluid));triple=float(CP.PropsSI('Ttriple',fluid))
    saturation=float(CP.PropsSI('P','T',T,'Q',0,fluid)) if triple<T<critical else None
    return dict(fluid=fluid,T_K=T,critical_K=critical,triple_K=triple,saturation_Pa=saturation,
        liquid_possible=bool(triple<T<critical),
        liquid_at_pressure=None if pressure is None else bool(saturation is not None and pressure>saturation))

def transport_duty(power_W,fluid,cold_K,hot_K,pressure_Pa,delta_p_Pa,eta_pump=.7):
    """Single-phase enthalpy flow and pump work at a declared pressure/head."""
    if not 0<eta_pump<=1 or min(power_W,delta_p_Pa)<0:raise ValueError('Invalid pump duty')
    for T in (cold_K,hot_K):
        if not liquid_phase(fluid,T,pressure_Pa)['liquid_at_pressure']:raise ValueError('Liquid loop leaves declared phase range')
    dh=CP.PropsSI('H','P',pressure_Pa,'T',hot_K,fluid)-CP.PropsSI('H','P',pressure_Pa,'T',cold_K,fluid)
    if dh<=0:raise ValueError('Hot outlet must have greater enthalpy')
    rho=CP.PropsSI('D','P',pressure_Pa,'T',(cold_K+hot_K)/2,fluid)
    flow=power_W/dh
    return dict(flow_kg_s=flow,density_kg_m3=rho,enthalpy_rise_J_kg=dh,pump_W=flow*delta_p_Pa/(rho*eta_pump))
