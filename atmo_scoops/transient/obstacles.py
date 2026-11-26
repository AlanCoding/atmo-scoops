"""Optional dilute crossflow-obstacle power screen, not an array flow solution.

Independent cylinder Cd=1+10/Re**(2/3), no slip or shielding credit. Geometry
supplies total projected area across serial faces. See fixed_stores/MANIFOLD_GAS.
Only the explicitly chosen power-surcharge model supports this component.
"""
import math


def screen(mdot,p,T,rho,g,mu,R=287.):
    if mdot<=0:return dict(drop_Pa=0.,valid=True,Re_min=0.,Re_max=0.,Kn_max=0.,Mach=0.)
    if not all(math.isfinite(x) and x>0 for x in (mdot,p,T,rho,mu,R)):
        raise ValueError('Positive finite obstacle flow state required')
    A=g['area_m2'];block=g['face_blockage'];multiplier=g.get('multiplier',1.)
    if not math.isfinite(A) or A<=0 or not 0<=block<.2 or not math.isfinite(multiplier) or multiplier<0:
        raise ValueError('Invalid dilute-obstacle geometry')
    u=mdot/(rho*A*(1-block));drop=0.;Re=[];Kn=[]
    for obj in g['objects']:
        D=obj['diameter_m'];area=obj['projected_m2']
        if not all(math.isfinite(x) and x>0 for x in (D,area)):raise ValueError('Invalid obstacle size')
        re=rho*u*D/mu;kn=mu/p*math.sqrt(math.pi*R*T/2)/D
        drop+=.5*rho*u*u*(1+10/re**(2/3))*area/A;Re.append(re);Kn.append(kn)
    if not Re:raise ValueError('At least one obstacle required')
    drop*=multiplier;mach=u/math.sqrt(1.4*R*T)
    return dict(drop_Pa=drop,Re_min=min(Re),Re_max=max(Re),Kn_max=max(Kn),Mach=mach,
        valid=bool(min(Re)>=1 and max(Re)<=180 and max(Kn)<.01 and mach<.3 and drop/p<.05))
