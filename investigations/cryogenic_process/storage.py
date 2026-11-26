"""Rigid, saturated pure-product tanks over several collection cycles.

Pressure regulation, vapor displacement and restoration after export are
explicit. Feed and export are saturated liquid at the same pressure. This is
an equilibrium inventory/thermal boundary, not a microgravity acquisition,
transfer-mechanism or tank structural design.
"""
import math
import numpy as np
import CoolProp.CoolProp as CP
from .product_train import FLUIDS
from .pressure_train import Y


def saturated(fluid, pressure_Pa=1e5):
    if fluid not in FLUIDS or not 1e5<=pressure_Pa<=5e5:
        raise ValueError('Storage screen requires pure N2/O2/Ar at 1–5 bar')
    d=dict(fluid=fluid,pressure_Pa=pressure_Pa)
    for phase,quality in [('liquid',0),('vapor',1)]:
        for name,output in [('rho','D'),('h','H'),('u','U')]:
            d[f'{name}_{phase}']=CP.PropsSI(output,'P',pressure_Pa,'Q',quality,fluid)
    d['temperature_K']=CP.PropsSI('T','P',pressure_Pa,'Q',0,fluid)
    d['latent_J_kg']=d['h_vapor']-d['h_liquid']
    d['density_ratio']=d['rho_vapor']/d['rho_liquid']
    return d


def tanks(batch_kg, *, batches=5, max_liquid_fraction=.9, heel_fraction=.01,
          module_diameter_m=2., pressure_Pa=1e5):
    if not math.isfinite(batch_kg) or batch_kg<=0 or not isinstance(batches,int) or batches<1:
        raise ValueError('Positive batch mass and integer batch count required')
    if not 0<heel_fraction<max_liquid_fraction<1 or module_diameter_m<=0:
        raise ValueError('Positive heel, ullage and module envelope required')
    rows=[]
    for y,fluid in zip(Y,FLUIDS):
        s=saturated(fluid,pressure_Pa)
        # In a rigid tank, cooling without venting also condenses displaced
        # initial vapor. Size for this slightly larger liquid volume; restoring
        # that vapor after export is paid for explicitly in history().
        V=y*batch_kg*batches/((1-s['density_ratio'])*s['rho_liquid']*(max_liquid_fraction-heel_fraction))
        n=math.ceil(V/(math.pi*module_diameter_m**3/6))
        diameter=(6*V/(math.pi*n))**(1/3)
        rows.append(dict(**s,mass_fraction=y,volume_m3=V,modules=n,
            module_inner_diameter_m=diameter,inner_area_m2=n*math.pi*diameter**2,
            initial_liquid_kg=heel_fraction*V*s['rho_liquid'],
            initial_vapor_kg=(1-heel_fraction)*V*s['rho_vapor'],
            max_liquid_fraction=max_liquid_fraction,heel_fraction=heel_fraction))
    return rows


def repeat_history(time_s, cumulative_kg, repeats):
    t=np.asarray(time_s,float);m=np.asarray(cumulative_kg,float)
    if t.ndim!=1 or t.shape!=m.shape or len(t)<2 or np.any(np.diff(t)<=0):
        raise ValueError('Require equal, increasing one-dimensional histories')
    if not np.all(np.isfinite(t)) or not np.all(np.isfinite(m)) or m[0]!=0 or np.any(np.diff(m)<-1e-8):
        raise ValueError('Cumulative new liquid must start at zero and increase')
    if not isinstance(repeats,int) or repeats<1 or m[-1]<=0:
        raise ValueError('Require positive repeated batch')
    period=t[-1]-t[0]
    times=[];masses=[]
    for i in range(repeats):
        sl=slice(None) if i==0 else slice(1,None)
        times.extend((t[sl]-t[0]+i*period).tolist())
        masses.extend((m[sl]+i*m[-1]).tolist())
    return np.array(times),np.array(masses)


def history(t, cumulative_kg, tank_rows, *, mode='zero_vent', heat_flux_W_m2=5.,
            support_heat_W=100., refrigerator_COP=(.04,.04,.04)):
    """Exact finite-volume balances for a declared constant saturation boundary.

    passive_vent: ambient heat vaporizes liquid and displaced vapor vents.
    heat_only: refrigeration removes ambient heat, but displaced vapor vents.
    zero_vent: also condense displaced vapor, with its extra refrigeration duty.
    All modes restore initial liquid/vapor inventories after final liquid export
    by admitting the calculated warm-side heat to evaporate replacement vapor.
    """
    t=np.asarray(t,float);B=np.asarray(cumulative_kg,float)
    if t.ndim!=1 or t.shape!=B.shape or len(t)<2 or t[0]!=0 or B[0]!=0 or np.any(np.diff(t)<=0) or np.any(np.diff(B)<-1e-8):
        raise ValueError('Elapsed time and cumulative input must start at zero')
    if not np.all(np.isfinite(t)) or not np.all(np.isfinite(B)) or not all(math.isfinite(v) and v>=0 for v in (heat_flux_W_m2,support_heat_W)):
        raise ValueError('Finite nonnegative histories and heat leaks required')
    if mode not in ('passive_vent','heat_only','zero_vent'):
        raise ValueError('Unknown storage controller')
    if len(tank_rows)!=3 or len(refrigerator_COP)!=3 or not all(math.isfinite(v) and v>0 for v in refrigerator_COP):
        raise ValueError('Three pure-product tanks and positive cold-level COPs required')
    out=[];modules=sum(s['modules'] for s in tank_rows)
    for s,COP in zip(tank_rows,refrigerator_COP):
        feed=B*s['mass_fraction'];r=s['density_ratio'];L=s['latent_J_kg']
        leak=s['inner_area_m2']*heat_flux_W_m2+support_heat_W*s['modules']/modules
        external=leak*t
        if mode=='passive_vent':
            increase=feed-external/L
            cold=np.zeros_like(t)
            vent=r*feed+(1-r)*external/L
        elif mode=='heat_only':
            increase=feed
            cold=external
            vent=r*feed
        else:
            increase=feed/(1-r)
            cold=external+r*feed*L/(1-r)
            vent=np.zeros_like(t)
        ml=s['initial_liquid_kg']+increase
        mv=s['rho_vapor']*(s['volume_m3']-ml/s['rho_liquid'])
        if min(ml)<=0 or min(mv)<=0:
            raise ValueError('Liquid heel or vapor space exhausted; saturation model no longer applies')
        if max(ml/s['rho_liquid']/s['volume_m3'])>s['max_liquid_fraction']+1e-10:
            raise ValueError('Tank fill limit exceeded')
        m0=s['initial_liquid_kg']+s['initial_vapor_kg']
        U0=s['initial_liquid_kg']*s['u_liquid']+s['initial_vapor_kg']*s['u_vapor']
        U=ml*s['u_liquid']+mv*s['u_vapor']
        mass_error=ml+mv-m0-feed+vent
        energy_error=U-U0-feed*s['h_liquid']+vent*s['h_vapor']-external+cold
        export=(1-r)*increase[-1]
        if export<0:raise ValueError('Storage consumes more than the new product batch')
        makeup_heat=r*increase[-1]*L
        closed_mass=feed[-1]-vent[-1]-export
        closed_energy=feed[-1]*s['h_liquid']-vent[-1]*s['h_vapor']-export*s['h_liquid']+external[-1]-cold[-1]+makeup_heat
        out.append(dict(fluid=s['fluid'],input_kg=float(feed[-1]),export_kg=float(export),
            vent_kg=float(vent[-1]),liquid_before_export_kg=float(ml[-1]),
            vapor_before_export_kg=float(mv[-1]),initial_liquid_kg=s['initial_liquid_kg'],
            initial_vapor_kg=s['initial_vapor_kg'],heat_leak_W=leak,
            export_makeup_vapor_kg=float(r*increase[-1]),export_makeup_heat_J=float(makeup_heat),
            refrigerator_J=float(cold[-1]/COP),cold_heat_J=float(cold[-1]),
            warm_rejection_J=float(cold[-1]*(1+1/COP)),
            max_mass_residual_kg=float(max(abs(mass_error))),
            max_energy_residual_J=float(max(abs(energy_error))),
            closed_mass_residual_kg=float(closed_mass),closed_energy_residual_J=float(closed_energy),
            liquid_fraction_max=float(max(ml/s['rho_liquid']/s['volume_m3'])),
            liquid_kg=ml.tolist(),vapor_kg=mv.tolist(),cumulative_vent_kg=vent.tolist(),
            cumulative_refrigeration_J=(cold/COP).tolist()))
    total=lambda k:sum(s[k] for s in out)
    return dict(mode=mode,heat_flux_W_m2=heat_flux_W_m2,support_heat_W=support_heat_W,
        refrigerator_COP=list(refrigerator_COP),tanks=out,
        input_kg=float(B[-1]),export_kg=total('export_kg'),vent_kg=total('vent_kg'),
        liquid_export_fraction=total('export_kg')/B[-1],
        heat_leak_W=total('heat_leak_W'),refrigerator_J=total('refrigerator_J'),
        cold_heat_J=total('cold_heat_J'),warm_rejection_J=total('warm_rejection_J'),
        export_makeup_heat_J=total('export_makeup_heat_J'),
        max_mass_residual_kg=max(s['max_mass_residual_kg'] for s in out),
        max_energy_residual_J=max(s['max_energy_residual_J'] for s in out),
        closed_mass_residual_kg=total('closed_mass_residual_kg'),
        closed_energy_residual_J=total('closed_energy_residual_J'))
