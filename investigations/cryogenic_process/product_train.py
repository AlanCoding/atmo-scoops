"""Conditional separated-product train with phase-safe Neon cold branches.

Pure N2/O2/Ar product streams are an explicit separator boundary, not a modeled
separation column. Every branch pays for all feed sensible and latent heat at
its coldest temperature. No product-gas recuperation is invented. The returning
closed refrigerant supplies the recuperator's cold side.
"""
from functools import lru_cache
import numpy as np
import CoolProp.CoolProp as CP
from scipy.optimize import brentq
from .brayton import cycle, point

FLUIDS=('Nitrogen','Oxygen','Argon')

@lru_cache(None)
def phase(fluid):
    if fluid not in FLUIDS:raise ValueError('Unsupported product branch')
    P=1e5
    return dict(P_Pa=P,T_K=CP.PropsSI('T','P',P,'Q',0,fluid),
        triple_K=CP.PropsSI('Ttriple',fluid),
        h_liquid_J_kg=CP.PropsSI('H','P',P,'Q',0,fluid),
        h_vapor_J_kg=CP.PropsSI('H','P',P,'Q',1,fluid),
        rho_liquid_kg_m3=CP.PropsSI('D','P',P,'Q',0,fluid))


def circuit_at(warm_K,inlet_K,outlet_K,*,loss_fraction=.01,effectiveness=.98,samples=101):
    """Finite refrigerator at specified cold-fluid inlet and outlet temperatures."""
    if not 0<=loss_fraction<.1 or not 0<inlet_K<outlet_K<warm_K:
        raise ValueError('Invalid circuit boundary')
    high=1.05e6;loss=(high*loss_fraction,)*4
    def run(low,n=3):
        return cycle(warm_K=warm_K,cold_out_K=outlet_K,high_Pa=high,low_Pa=low,
                     effectiveness=effectiveness,samples=n,pressure_losses_Pa=loss)
    # Bound root probes to moderate ratios within the HEOS temperature domain.
    lower=max(.3*high,sum(loss[2:])+1000.);upper=high-sum(loss[:2])-1000.
    root=brentq(lambda p:run(p)['nodes']['5']['T_K']-inlet_K,lower,upper,xtol=1e-5,rtol=1e-12)
    r=run(root,samples)
    if not r['cooling_available']:raise ValueError('No finite cold duty')
    r.update(cold_inlet_target_K=inlet_K,cold_outlet_target_K=outlet_K,loss_fraction=loss_fraction)
    return r


def cold_branch(fluid,warm_K,*,loss_fraction=.01,freeze_margin_K=1.,approach_K=2.,
                effectiveness=.98,samples=101):
    """Pure-product branch; the full cold-fluid path stays above its triple point.

    The pressure root is a component-state calculation, never cycle shooting.
    Each of four pressure losses is an input fraction of high pressure.
    """
    ph=phase(fluid);outlet=ph['T_K']-approach_K
    inlet=max(ph['triple_K']+freeze_margin_K,ph['T_K']-5.)
    if min(freeze_margin_K,approach_K)<=0:raise ValueError('Invalid branch margin')
    if inlet>=outlet:raise ValueError('No phase-safe cold temperature span')
    r=circuit_at(warm_K,inlet,outlet,loss_fraction=loss_fraction,effectiveness=effectiveness,samples=samples)
    r.update(species=fluid,phase=ph,freeze_margin_K=freeze_margin_K,approach_K=approach_K)
    return r



def exchanger(branch,feed_K,*,samples=201,gas_exit_K=None):
    """Counterflow enthalpy paths and required UA per kg/s of pure product.

    The warm product and cold refrigerant traverse the SAME transferred heat.
    Phase transitions stay isothermal; sensible heating uses HEOS enthalpy.
    Wall temperatures lie between streams only for this passive, no-leak exchanger.
    """
    if samples<3:raise ValueError('At least three exchanger cells required')
    ph=branch['phase'];fluid=branch['species'];P=ph['P_Pa']
    if feed_K<=ph['T_K']:raise ValueError('Require a superheated gas feed')
    hg=CP.PropsSI('H','P',P,'T',feed_K,fluid)
    if gas_exit_K is None:
        hend=ph['h_liquid_J_kg'];latent=ph['h_vapor_J_kg']-hend
    else:
        if not ph['T_K']<gas_exit_K<feed_K:raise ValueError('Invalid gas cooling interval')
        hend=CP.PropsSI('H','P',P,'T',gas_exit_K,fluid);latent=0.
    duty=hg-hend;flow=duty/branch['cold_J_kg']
    # Include the phase boundary explicitly, rather than smearing the knee.
    q=np.unique(np.r_[np.linspace(0,duty,samples),latent])
    product=np.full(len(q),ph['T_K'] if gas_exit_K is None else gas_exit_K);hot=q>latent
    product[hot]=CP.PropsSI('T','P',P,'H',hend+q[hot],fluid)
    n5,n6=branch['nodes']['5'],branch['nodes']['6']
    neon=np.array([point(n5['P_Pa']+(n6['P_Pa']-n5['P_Pa'])*v/duty,
                         h=n5['h_J_kg']+v/flow)['T_K'] for v in q])
    delta=product-neon
    if min(delta)<=0:raise ValueError('Product exchanger temperature crossing')
    UA=float(np.trapezoid(1/delta,q))
    return dict(feed_K=feed_K,gas_exit_K=gas_exit_K,heat_J_kg_product=duty,latent_J_kg_product=latent,
        neon_kg_per_kg_product=flow,electric_J_kg_product=duty/branch['COP'],
        warm_rejection_J_kg_product=duty*(1+1/branch['COP']),
        UA_W_K_per_kg_s_product=UA,min_pinch_K=float(min(delta)),
        min_cold_fluid_K=float(min(neon)),min_freezing_margin_K=float(min(neon)-ph['triple_K']),
        cold_refrigerant_m3_s_per_kg_s_product=flow*(1/n5['rho_kg_m3']+1/n6['rho_kg_m3'])/2,
        # Last field is volume-flow, not a hardware envelope or stored inventory.
        transferred_heat_J_kg=q.tolist(),product_K=product.tolist(),neon_K=neon.tolist())
