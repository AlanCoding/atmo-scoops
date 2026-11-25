"""Cheap outer guidance estimates; never relabel these as closed cycles."""
import numpy as np
from scipy.optimize import brentq
from atmo_scoops.atmosphere import make_profile
from atmo_scoops.orbit import Orbit
from atmo_scoops.encounter import orbit_state
from atmo_scoops.reboost import arc_restore

def column(perigee,apogee):
    t=np.linspace(-1200,1200,2401);s=orbit_state(Orbit(perigee,apogee),t,make_profile())
    return float(np.trapezoid(s['density_kg_m3']*s['speed_m_s'],t))

def density_compensating_perigee(perigee,apogee,density_scale):
    if density_scale<=0:raise ValueError('Positive density scale required')
    target=column(perigee,apogee)
    height=brentq(lambda hp:density_scale*column(hp,apogee)-target,perigee-5,perigee+5,xtol=1e-8)
    return dict(perigee_km=height,offset_m=(height-perigee)*1000,
                relative_column_error=density_scale*column(height,apogee)/target-1,
                scope='Fixed diameter/apogee; scalar column-matching proposal, not flight-control or hardware replay')

def fixed_power_burn(result,density_scale):
    d=result['inputs']['design'];c=result['inputs']['capabilities'];hw=result['hardware']
    o=Orbit(d['perigee_km'],d['apogee_km'])
    thrust=2*c['eta_thruster']*hw['thrust_W']/(d['isp_s']*9.80665)
    exponent=.5 if c['skin_model']=='flat_plate_laminar' else 1.
    drag=density_scale*hw['geometric_impulse_Ns']+density_scale**exponent*hw['skin_friction']['impulse_Ns']
    required=lambda seconds:drag*arc_restore(o,0,seconds/2,samples=1001)['impulse_multiplier']
    seconds=brentq(lambda dt:thrust*dt-required(dt),.7*d['burn_s'],1.5*d['burn_s'],xtol=1e-7)
    return dict(burn_s=seconds,extra_s=seconds-d['burn_s'],thrust_N=thrust,
                extra_propellant_kg=thrust*(seconds-d['burn_s'])/(d['isp_s']*9.80665),
                extra_electric_J=hw['thrust_W']*(seconds-d['burn_s']),
                scope='Fixed installed thrust power, wider finite-burn arc; battery, reserve and full cycle still require validation')
