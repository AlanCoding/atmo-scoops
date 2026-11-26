"""Fixed-duty Isp/chemistry sensitivity, with an analytic paper optimum.

This worksheet holds captured mass, impulse, burn schedule and all collection
hardware fixed. It cannot accept a repeating spacecraft: new gas/feed/cooling
inventories, volume, orbit restoration and electrical control require replay.
"""
import math
from .budget import G0
from .ion_budget import point


def mass_law(source,other_efficiency=.8,retained_other_fraction=.2):
    """Dry kg = intercept kg + slope kg/MJ * propulsion electricity MJ."""
    if not 0<other_efficiency<=1 or not 0<=retained_other_fraction<=1:raise ValueError('Invalid capability')
    q=source['load_shares'];m=source['hardware']['masses_kg'];E0=q['thrust_electric_MJ']
    intercept=sum(v for k,v in m.items() if k!='margin');slope=0.
    for k in ('battery','solar','bus'):
        slope+=m[k]*q[k+'_fraction']/E0;intercept-=m[k]*q[k+'_fraction']
    intercept-=m['thrusters'];slope+=m['thrusters']/E0
    thermal=m['warm_store']+m['warm_radiator']
    intercept-=thermal*(q['thrust_heat_MJ']+q['propulsion_battery_loss_MJ'])/q['warm_total_MJ']
    slope+=thermal*((1-other_efficiency)*retained_other_fraction+q['propulsion_battery_loss_MJ']/E0)/q['warm_total_MJ']
    margin=1+source['inputs']['capabilities']['margin']
    return intercept*margin,slope*margin


def evaluate(source,isp_s,*,atomic=True,other_efficiency=.8,retained_other_fraction=.2):
    r=point(isp_s,other_efficiency,retained_other_fraction,atomic=atomic)
    J=source['hardware']['required_impulse_Ns'];u=G0*isp_s
    propellant=J/u;E=propellant*r['electric_J_kg']/1e6
    intercept,slope=mass_law(source,other_efficiency,retained_other_fraction)
    # Source product plus propellant is the recoverable batch at closed inventory.
    batch=source['net_liquid_kg']+source['source_propellant_kg'];net=batch-propellant
    dry=intercept+slope*E
    period=source['hardware']['end_s']-source['hardware']['start_s']
    return dict(isp_s=isp_s,capability=r,propellant_kg=propellant,net_paper_liquid_kg=net,
        thrust_electric_MJ=E,thrust_MW=E/source['inputs']['design']['burn_s'],
        retained_heat_MJ=propellant*r['retained_J_kg']/1e6,paper_dry_kg=dry,
        paper_payoff_days=dry/net*period/86400 if net>0 else None,
        qualified=False,operating_payoff_days=None)


def optimum(source,*,atomic=True,other_efficiency=.8,retained_other_fraction=.2):
    M,K=mass_law(source,other_efficiency,retained_other_fraction)
    if M<=0 or K<=0:raise ValueError('Positive fixed mass and energy slope required')
    e=point(1812.,other_efficiency,retained_other_fraction,atomic=atomic)['chemical_J_kg']
    J=source['hardware']['required_impulse_Ns'];A=source['net_liquid_kg']+source['source_propellant_kg']
    b=K*J/other_efficiency/1e6
    # f(u) = [M*u + b*(u²/2+e)]/[A*u-J]. Its physical domain is u>J/A.
    u=(J+math.sqrt(J*J+2*A*(M*J/b+A*e)))/A
    return dict(evaluate(source,u/G0,atomic=atomic,other_efficiency=other_efficiency,
                         retained_other_fraction=retained_other_fraction),
        energy_minimum_isp_s=math.sqrt(2*e)/G0,positive_product_threshold_isp_s=J/A/G0,
        mass_intercept_kg=M,mass_slope_kg_MJ=K,
        scope='Analytic fixed-duty paper optimum. No coupled feasibility, changed packaging, gas-state closure, or measured efficiency map.')
