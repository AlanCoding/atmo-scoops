"""State-resolved closed neon refrigerator; separate from air feed compression.

No process iteration: specified boundary temperatures and recuperator
effectiveness determine one steady circuit. This is not a complete air separator.
"""
import numpy as np
from scipy.integrate import trapezoid
import CoolProp.CoolProp as CP

def point(p,T=None,h=None,s=None,fluid='Neon'):
    key,value=('T',T) if T is not None else ('H',h) if h is not None else ('S',s)
    if value is None:raise ValueError('State requires a second independent property')
    a=CP.AbstractState('HEOS',fluid)
    if key=='T':a.update(CP.PT_INPUTS,p,value)
    elif key=='H':a.update(CP.HmassP_INPUTS,value,p)
    else:a.update(CP.PSmass_INPUTS,p,value)
    return dict(P_Pa=p,T_K=a.T(),h_J_kg=a.hmass(),s_J_kg_K=a.smass(),rho_kg_m3=a.rhomass())

def cycle(*,warm_K=360.,cold_out_K=72.,high_Pa=1.05e6,low_Pa=.495e6,
          effectiveness=.98,eta_compressor=.75,eta_expander=.78,eta_motor=.95,
          expander_recovery=0.,samples=201,pressure_losses_Pa=(0.,0.,0.,0.)):
    if not 0<effectiveness<=1 or not 0<eta_compressor<=1 or not 0<eta_expander<=1 or not 0<eta_motor<=1 or not 0<=expander_recovery<=1:
        raise ValueError('Invalid component efficiency')
    if high_Pa<=low_Pa or warm_K<=cold_out_K:raise ValueError('Invalid pressure/temperature lift')
    if not isinstance(samples,int) or samples<3:raise ValueError('Require at least three recuperator samples')
    # Aftercooler, high-side recuperator, load exchanger, low-side recuperator.
    da,dh,dc,dl=pressure_losses_Pa
    if min(pressure_losses_Pa)<0:raise ValueError('Pressure losses must be nonnegative')
    p1=low_Pa-dc-dl;p3=high_Pa-da;p4=p3-dh;p6=low_Pa-dc
    if min(p1,p6)<=0 or p4<=low_Pa:raise ValueError('Pressure loss exhausts circuit pressure')
    n3=point(p3,T=warm_K);n6=point(p6,T=cold_out_K)
    qmax=min(n3['h_J_kg']-point(p4,T=cold_out_K)['h_J_kg'],point(p1,T=warm_K)['h_J_kg']-n6['h_J_kg'])
    qrec=effectiveness*qmax
    n4=point(p4,h=n3['h_J_kg']-qrec);n1=point(p1,h=n6['h_J_kg']+qrec)
    n2s=point(high_Pa,s=n1['s_J_kg_K']);wc=(n2s['h_J_kg']-n1['h_J_kg'])/eta_compressor
    n2=point(high_Pa,h=n1['h_J_kg']+wc)
    n5s=point(low_Pa,s=n4['s_J_kg_K']);we=eta_expander*(n4['h_J_kg']-n5s['h_J_kg'])
    n5=point(low_Pa,h=n4['h_J_kg']-we)
    qc=n6['h_J_kg']-n5['h_J_kg'];electric=wc/eta_motor-expander_recovery*we
    qw=n2['h_J_kg']-n3['h_J_kg']+(1-expander_recovery)*we+wc*(1/eta_motor-1)
    q=np.linspace(0,qrec,samples)
    delta=np.array([point(p3+(p4-p3)*v/qrec,h=n3['h_J_kg']-v)['T_K']-point(p1+(p6-p1)*v/qrec,h=n1['h_J_kg']-v)['T_K'] for v in q])
    pinch=float(delta.min());ua=None if pinch<=0 else float(trapezoid(1/delta,q))
    available=qc>0 and pinch>0 and electric>0
    return dict(nodes={str(i):n for i,n in enumerate((n1,n2,n3,n4,n5,n6),1)},
        cold_J_kg=qc,electric_J_kg=electric,compressor_shaft_J_kg=wc,expander_shaft_J_kg=we,warm_rejection_J_kg=qw,
        energy_residual_J_kg=qw-qc-electric,recuperator_J_kg=qrec,min_pinch_K=pinch,recuperator_UA_per_kg_s=ua,
        cooling_available=bool(available),COP=qc/electric if available else None,
        carnot_COP=cold_out_K/(warm_K-cold_out_K),
        assumptions=dict(warm_K=warm_K,cold_out_K=cold_out_K,high_Pa=high_Pa,low_Pa=low_Pa,effectiveness=effectiveness,eta_compressor=eta_compressor,eta_expander=eta_expander,eta_motor=eta_motor,expander_recovery=expander_recovery,pressure_losses_Pa=pressure_losses_Pa),
        qualification='Declared circuit pressure losses and no heat leak; finite recuperation and real Neon states. No hardware mass/space qualification.')
