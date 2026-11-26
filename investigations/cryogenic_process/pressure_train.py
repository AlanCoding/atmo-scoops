"""Product-pressure trade with an identical delivered liquid enthalpy.

Separated pure gases enter at 1 bar and warm_K. A declared product booster,
aftercooling, 200/130 K precooling, condensation and optional liquid subcooling
precede an isenthalpic return to 1 bar. No propulsion-reserve compressor is added
to the spacecraft; this is an offline product-processing calculation.
"""
import numpy as np
import CoolProp.CoolProp as CP
from scipy.integrate import simpson
from .product_train import FLUIDS,phase,circuit_at

Y=(.755,.232,.013)


def product_phase(fluid,p):
    if fluid not in FLUIDS or not 1e5<=p<=6e5:
        raise ValueError('Pure N2/O2/Ar pressure screen is limited to 1–6 bar')
    state=CP.AbstractState('HEOS',fluid)
    if not state.has_melting_line():raise ValueError('Pressure-dependent melting line required')
    return dict(P_Pa=p,T_K=CP.PropsSI('T','P',p,'Q',0,fluid),
                triple_K=CP.PropsSI('Ttriple',fluid),
                melting_K=state.melting_line(CP.iT,CP.iP,p),
                h_liquid_J_kg=CP.PropsSI('H','P',p,'Q',0,fluid),
                h_vapor_J_kg=CP.PropsSI('H','P',p,'Q',1,fluid),
                rho_liquid_kg_m3=CP.PropsSI('D','P',p,'Q',0,fluid))


def product_booster(fluid,p,warm_K,eta=.75,motor_eta=.95):
    if not 0<eta<=1 or not 0<motor_eta<=1:raise ValueError('Invalid booster efficiencies')
    start_h=CP.PropsSI('H','P',1e5,'T',warm_K,fluid)
    start_s=CP.PropsSI('S','P',1e5,'T',warm_K,fluid)
    after_h=CP.PropsSI('H','P',p,'T',warm_K,fluid)
    after_s=CP.PropsSI('S','P',p,'T',warm_K,fluid)
    shaft=0. if p==1e5 else max(0.,CP.PropsSI('H','P',p,'S',start_s,fluid)-start_h)/eta
    electric=shaft/motor_eta
    discharge_h=start_h+shaft
    return dict(inlet_Pa=1e5,outlet_Pa=p,inlet_K=warm_K,aftercooler_K=warm_K,
        discharge_K=CP.PropsSI('T','P',p,'H',discharge_h,fluid),
        shaft_J_kg=shaft,electric_J_kg=electric,
        warm_rejection_J_kg=electric+start_h-after_h,
        reversible_isothermal_J_kg=after_h-start_h-warm_K*(after_s-start_s),
        inlet_h_J_kg=start_h,aftercooler_h_J_kg=after_h,eta=eta,motor_eta=motor_eta)


def interval(fluid,p,h_in,h_out,branch,samples=201):
    """Finite counterflow exchanger along pure-product enthalpy, including phase."""
    if samples<3 or h_in<=h_out:raise ValueError('Positive heat interval and >=3 cells required')
    heat=h_in-h_out;ph=product_phase(fluid,p)
    boundaries=[v-h_out for v in (ph['h_liquid_J_kg'],ph['h_vapor_J_kg']) if h_out<v<h_in]
    edges=sorted([0.,*boundaries,heat])
    parts=[]
    for lo,hi in zip(edges,edges[1:]):
        n=max(3,int(np.ceil(samples*(hi-lo)/heat)))
        if n%2==0:n+=1
        parts.append(np.linspace(lo,hi,n))
    q=np.unique(np.concatenate(parts))
    product=CP.PropsSI('T','P',p,'H',h_out+q,fluid)
    flow=heat/branch['cold_J_kg'];n5=branch['nodes']['5'];n6=branch['nodes']['6']
    pressure=n5['P_Pa']+(n6['P_Pa']-n5['P_Pa'])*q/heat
    enthalpy=n5['h_J_kg']+q/flow
    neon=CP.PropsSI('T','P',pressure,'H',enthalpy,'Neon')
    pinch=product-neon
    if min(pinch)<=0:raise ValueError('Product/refrigerant temperature crossing')
    if min(neon)<ph['melting_K']+1-1e-6:raise ValueError('Pure-product freezing screen failed')
    UA=0.
    for lo,hi in zip(edges,edges[1:]):
        mask=(q>=lo)&(q<=hi)
        UA+=float(simpson(1/pinch[mask],x=q[mask]))
    rejection=flow*branch['warm_rejection_J_kg']
    return dict(heat_J_kg=heat,electric_J_kg=heat/branch['COP'],
        warm_rejection_J_kg=rejection,energy_residual_J_kg=rejection-heat-heat/branch['COP'],
        UA_W_K_per_kg_s=UA,neon_kg_per_kg=flow,
        recuperator_UA_W_K_per_kg_s=flow*branch['recuperator_UA_per_kg_s'],
        min_pinch_K=float(min(pinch)),min_freezing_margin_K=float(min(neon)-ph['melting_K']),
        product_in_K=float(product[-1]),product_out_K=float(product[0]),
        product_in_h_J_kg=h_in,product_out_h_J_kg=h_out,
        transferred_heat_J_kg=q.tolist(),product_K=np.asarray(product).tolist(),neon_K=np.asarray(neon).tolist())


def evaluate(p=1e5,warm_K=400.,*,effectiveness=.98,loss_fraction=.01,samples=201):
    if not 300<=warm_K<=480:raise ValueError('Declared warm-boundary screen is 300–480 K')
    if not 1e5<=p<=6e5:raise ValueError('Pressure screen is 1–6 bar')
    opts=dict(effectiveness=effectiveness,loss_fraction=loss_fraction,samples=samples)
    shared=[circuit_at(warm_K,end-5,end-2,**opts) for end in (200.,130.)]
    products=[]
    for fluid in FLUIDS:
        ph=product_phase(fluid,p);low=phase(fluid);boost=product_booster(fluid,p,warm_K)
        stages=[]
        for (start,end),b in zip(((warm_K,200.),(200.,130.)),shared):
            hin=CP.PropsSI('H','P',p,'T',start,fluid);hout=CP.PropsSI('H','P',p,'T',end,fluid)
            e=interval(fluid,p,hin,hout,b,samples);e.update(level=f'precool_{end:g}K',circuit=b);stages.append(e)
        cold_in=max(ph['melting_K']+1,ph['T_K']-5);cold_out=ph['T_K']-2
        b=circuit_at(warm_K,cold_in,cold_out,**opts)
        e=interval(fluid,p,CP.PropsSI('H','P',p,'T',130.,fluid),ph['h_liquid_J_kg'],b,samples)
        e.update(level='condense',circuit=b);stages.append(e)
        # Match final liquid enthalpy, not merely its high-pressure quality.
        hfinal=low['h_liquid_J_kg'];Tfinal=CP.PropsSI('T','P',p,'H',hfinal,fluid)
        if ph['h_liquid_J_kg']-hfinal>1e-6:
            b=circuit_at(warm_K,max(ph['melting_K']+1,Tfinal-5),ph['T_K']-2,**opts)
            e=interval(fluid,p,ph['h_liquid_J_kg'],hfinal,b,samples)
            e.update(level='liquid_subcool',circuit=b);stages.append(e)
        cold=sum(v['heat_J_kg'] for v in stages);refrigeration=sum(v['electric_J_kg'] for v in stages)
        final_s=CP.PropsSI('S','P',1e5,'Q',0,fluid)
        high_liquid_s=CP.PropsSI('S','P',p,'H',hfinal,fluid)
        initial_s=CP.PropsSI('S','P',1e5,'T',warm_K,fluid)
        reversible=hfinal-boost['inlet_h_J_kg']-warm_K*(final_s-initial_s)
        flash=(ph['h_liquid_J_kg']-hfinal)/(low['h_vapor_J_kg']-hfinal)
        if not -1e-10<=flash<1:raise ValueError('Flash would not remain a two-phase pure product')
        rejection=boost['warm_rejection_J_kg']+sum(v['warm_rejection_J_kg'] for v in stages)
        products.append(dict(fluid=fluid,pressure_Pa=p,phase=ph,booster=boost,stages=stages,
            subcooled_K=Tfinal,delivered_h_J_kg=hfinal,delivered_Pa=1e5,
            cold_heat_J_kg=cold,refrigerator_J_kg=refrigeration,
            electric_J_kg=boost['electric_J_kg']+refrigeration,
            warm_rejection_J_kg=rejection,
            energy_residual_J_kg=rejection-(boost['electric_J_kg']+refrigeration+boost['inlet_h_J_kg']-hfinal),
            product_UA_W_K_per_kg_s=sum(s['UA_W_K_per_kg_s'] for s in stages),
            recuperator_UA_W_K_per_kg_s=sum(s['recuperator_UA_W_K_per_kg_s'] for s in stages),
            reversible_J_kg=reversible,throttle_entropy_J_kg_K=final_s-high_liquid_s,
            flash_fraction_without_subcooling=max(0.,flash)))
    total=lambda k:sum(y*v[k] for y,v in zip(Y,products))
    return dict(pressure_Pa=p,warm_K=warm_K,effectiveness=effectiveness,loss_fraction=loss_fraction,
        products=products,refrigerator_J_kg=total('refrigerator_J_kg'),
        booster_J_kg=sum(y*v['booster']['electric_J_kg'] for y,v in zip(Y,products)),
        processing_J_kg_excluding_separator=total('electric_J_kg'),
        processing_J_kg_with_retained_separator_allowance=total('electric_J_kg')+.250e6,
        heat_removed_J_kg=total('cold_heat_J_kg'),warm_rejection_J_kg=total('warm_rejection_J_kg'),
        energy_residual_J_kg=total('energy_residual_J_kg'),reversible_J_kg=total('reversible_J_kg'),
        product_UA_W_K_per_air_kg_s=total('product_UA_W_K_per_kg_s'),
        recuperator_UA_W_K_per_air_kg_s=total('recuperator_UA_W_K_per_kg_s'),
        flash_fraction_without_subcooling=total('flash_fraction_without_subcooling'),
        independent_circuit_count=5+(3 if p>1e5 else 0),
        qualification='Offline separated-product boundary; same 1-bar final liquid enthalpy. Booster/subcooler/circuit count are charged in duties, not yet hardware mass. No cycle or payoff claim.')
