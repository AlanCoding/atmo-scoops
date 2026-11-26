"""Offline first-order slip comparison; not a qualified rarefied cooler map.

The slip length is sigma*mu*sqrt(2*R*T)/p. sigma uses the convention in
Sharipov & Seleznev (1998), Eq. 3.70/3.75/3.80. It is NOT sigma times our
viscosity-based mean free path: those differ by 2/sqrt(pi).
"""
import math
from functools import lru_cache
from scipy.optimize import brentq
from atmo_scoops.transient.slit import coefficients


def sigma(accommodation=1.):
    """Hard-sphere diffuse value 0.985; diffuse/specular interpolation, Eq. 3.80."""
    if not 0 < accommodation <= 1:
        raise ValueError('Momentum accommodation must be in (0, 1]')
    return (2-accommodation)/accommodation*(.985-.1211*(1-accommodation))


def slip_pressure(T, R, gap, mu, accommodation=1.):
    """Coefficient A [Pa] in p_in²-p_out²+A*(p_in-p_out)."""
    if min(T, R, gap, mu) <= 0:
        raise ValueError('Positive gas properties and gap required')
    return 12*sigma(accommodation)*mu*math.sqrt(2*R*T)/gap


def flow(p, ps, c1, c2, A):
    """Positive root, with the same provisional row-entry charge as the baseline."""
    if min(p, ps, c2, A) < 0 or c1 <= 0 or ps > p:
        raise ValueError('Invalid pressure/drag boundary')
    delta=(p-ps)*(p+ps+A)
    return 2*delta/(c1+math.sqrt(c1*c1+4*c2*delta))


def pump(p, T, pout, R, y, g, S, head, motor, eta_motor, eta_comp,
         thermo, cutoff, multiplier, mu, accommodation=1.):
    """Conditional operating point at imposed chamber states, no cycle feedback.

    Outputs retain validity diagnostics even outside the first-order slip domain;
    an extrapolated value must never be interpreted as a qualified capacity.
    """
    c1,c2=coefficients(T,R,g,multiplier,mu)
    A=slip_pressure(T,R,g['gap_m'],mu,accommodation)
    @lru_cache(maxsize=64)
    def at(x):
        ps=p*x
        if ps<=cutoff:return 0.,0.
        w=thermo.compression(T,ps,pout,y,eta_comp)
        f=S*max(ps-.03,0)/(R*T)*max(0.,1-(w/max(head,1.))**2)*min(1.,max(0.,(ps-cutoff)/cutoff))
        return min(f,motor/max(w/eta_motor,1e-30)),w
    if p<=cutoff or at(1.)[0]<=0:
        return dict(flow_kg_s=0.,suction_Pa=max(p,0.),work_J_kg=0.,active=False)
    x=brentq(lambda x:at(x)[0]-flow(p,p*x,c1,c2,A),cutoff/p,1.,xtol=1e-12,rtol=1e-10)
    mdot,w=at(x);ps=p*x
    area=g['frontal_m2']*g['porosity'];gap=g['gap_m']
    kn=mu/ps*math.sqrt(math.pi*R*T/2)/gap
    re=mdot/area*2*gap/mu
    mach=mdot*R*T/(ps*area*math.sqrt(1.4*R*T))
    row_length=g['rack_depth_m']/g.get('row_count',1)
    # Locally-small pressure gradient and an inertial/developing-flow screen.
    # These are diagnostics, not certification of an offset geometry.
    gradient=gap/row_length*(p-ps)/ps
    return dict(flow_kg_s=mdot,suction_Pa=ps,work_J_kg=w,active=True,
        Kn=kn,Re=re,Mach=mach,gradient_parameter=gradient,
        row_length_over_gap=row_length/gap,
        developed_length_ratio=row_length/max(.05*re*2*gap,1e-30),
        slip_low_Mach=bool(kn<=.1 and mach<.3 and re<1000 and gradient<.1))


def integrated_plane_flow(p, ps, T, R, mu, gap, area, length, accommodation=1.):
    """Analytical isothermal plane-Poiseuille result without restart losses."""
    A=slip_pressure(T,R,gap,mu,accommodation)
    return area*gap**2*((p-ps)*(p+ps+A))/(24*mu*length*R*T)
