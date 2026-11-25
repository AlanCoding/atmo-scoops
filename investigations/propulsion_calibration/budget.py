"""Propulsion evidence screens with explicit power and thermal boundaries.

Paper sizing at fixed impulse/Isp and saved collection duty. Not a new repeating
cycle: deployment, packaging, feed transients and trajectory must be revalidated.
"""
import math
import numpy as np
from atmo_scoops.thermochemistry import gas

FARADAY=96485.33212
G0=9.80665

def chemistry_floor(isp_s,mass_fractions=(.755,.232,.013),atomic=False):
    """Complete singly-ionized, equal-speed, collimated beam energy floor.

    Chemical energy leaves with the plume; no on-board recovery. This is a
    conditional ideal-beam ceiling, not a universal bound for partial ionization
    or a kinetic plasma model. No second charge states or excitation included.
    """
    y=np.asarray(mass_fractions,float)
    if y.shape!=(3,) or min(y)<0 or abs(y.sum()-1)>1e-8 or isp_s<=0:raise ValueError('Invalid propellant/impulse')
    mol=np.array([.0280134,.0319988,.039948])
    energies=np.array([15.581,12.0697,15.759610])*FARADAY/mol
    diss=np.zeros(3)
    if atomic:
        g=gas()
        for i,(molecule,atom) in enumerate((('N2','N'),('O2','O'))):
            g.TPY=298.15,1e5,{molecule:1};h0=g.enthalpy_mass
            g.TPY=298.15,1e5,{atom:1};diss[i]=g.enthalpy_mass-h0
        energies=np.array([2*14.5341,2*13.61805,15.759610])*FARADAY/mol+diss
    chemical=float(y@energies);jet=.5*(G0*isp_s)**2
    return dict(chemical_J_kg=chemical,minimum_electric_J_kg=jet+chemical,
                collimated_jet_J_kg=jet,ideal_complete_ionization_efficiency_ceiling=jet/(jet+chemical),atomic=atomic)

def shares(r):
    """Exactly partition existing mass; no inferred measured propulsion mass."""
    h=r['history'];d=r['inputs']['design'];c=r['inputs']['capabilities'];hw=r['hardware']
    t=np.array(r['time_s']);T=np.array(h['warm_K']);load=np.array(h['load_MW']);solar=np.array(h['solar_MW']);thr=np.array(h['thrust_MW'])
    integral=lambda a:float(np.trapezoid(a,t))
    share=np.divide(thr,load,out=np.zeros_like(thr),where=load>0);discharge=np.maximum(load-solar,0)
    bf=integral(discharge*share)/integral(discharge)
    be=np.array(h['SOC'])*d['battery_MWh']*3600;db=np.diff(be)
    loss=float(db[db>0].sum()/c['charge_eta']+db[db<0].sum()*c['discharge_eta']-(be[-1]-be[0]))
    E=hw['thrust_W']*d['burn_s']/1e6
    sun=r['ledger']['solar_MJ'][-1]
    period=hw['end_s']-hw['start_s'];phase=np.where(t>period/2,t-period,t)
    exposed=np.clip((np.abs(phase)-hw['safe_s'])/hw['radiator_motion_s'],0,1)
    q=exposed*2*d['warm_radiator_m2']*np.maximum(0,c['radiator_emissivity']*c['radiator_view']*5.670374419e-8*T**4-c['environment_W_m2'])*np.clip((T-d['warm_initial_K'])/.5,0,1)/1e6
    warm=integral(q)+(T[-1]-T[0])*d['warm_store_kg']*c['buffer_cp_J_kg_K']/1e6
    thrust_heat=E*(1-c['eta_thruster'])*c['retained_thruster_loss']
    return dict(battery_fraction=bf,solar_fraction=(E+loss*bf)/sun,
        bus_fraction=hw['thrust_W']/1e6/d['bus_MW'],warm_total_MJ=warm,thrust_heat_MJ=thrust_heat,
        propulsion_battery_loss_MJ=loss*bf,thrust_electric_MJ=E)

def screen(r,eta,retained_loss_fraction=None,head_kg_kW=None):
    if not 0<eta<=1:raise ValueError('Efficiency must lie in (0,1]')
    d=r['inputs']['design'];c=r['inputs']['capabilities'];hw=r['hardware'];m=hw['masses_kg'];s=shares(r)
    retained=c['retained_thruster_loss'] if retained_loss_fraction is None else retained_loss_fraction
    kgkw=c['thruster_kg_kW'] if head_kg_kW is None else head_kg_kW
    if not 0<=retained<=1 or kgkw<=0:raise ValueError('Invalid heat/mass coefficient')
    multiplier=c['eta_thruster']/eta;E=s['thrust_electric_MJ']*multiplier
    heat=E*(1-eta)*retained
    thermal=(s['warm_total_MJ']+heat-s['thrust_heat_MJ']+(multiplier-1)*s['propulsion_battery_loss_MJ'])/s['warm_total_MJ']
    masses={k:v for k,v in m.items() if k!='margin'}
    for k in ('battery','solar','bus'):masses[k]*=1+(multiplier-1)*s[k+'_fraction']
    for k in ('warm_store','warm_radiator'):masses[k]*=thermal
    masses['thrusters']=hw['thrust_W']/1000*multiplier*kgkw
    masses['margin']=sum(masses.values())*c['margin']
    period=hw['end_s']-hw['start_s'];rate=r['net_liquid_kg']*86400/period
    return dict(eta=eta,head_kg_kW=kgkw,retained_loss_fraction=retained,power_multiplier=multiplier,
        thrust_MW=hw['thrust_W']/1e6*multiplier,electric_GJ=E/1000,retained_heat_GJ=heat/1000,
        thruster_heads_t=masses['thrusters']/1000,thermal_mass_multiplier=thermal,
        masses_kg=masses,paper_dry_kg=sum(masses.values()),paper_payoff_days=sum(masses.values())/rate,
        reference_product_rate_kg_day=rate,propellant_kg=hw['required_impulse_Ns']/(G0*d['isp_s']),
        accepted_cycle=False,scope='Fixed duty/accounting screen; shared masses resized by attributable loads; packaging and nonlinear cycle not re-solved')

def footprint(power_W,diameter_m=.8,module_power_W=99000.,packing=.8):
    if min(power_W,diameter_m,module_power_W,packing)<=0 or packing>1:raise ValueError('Invalid packaging screen')
    n=math.ceil(power_W/module_power_W);area=n*math.pi*diameter_m**2/4
    return dict(modules=n,bare_face_m2=area,envelope_face_m2=area/packing,
                equivalent_diameter_m=math.sqrt(4*area/packing/math.pi),packing_fraction=packing,
                analogy='X3 xenon test dimensions at 99kW; not an air-qualified module')
