"""Expansion containment on saved finite-loop states; no free rigid hot liquid."""
import math
import numpy as np
import CoolProp.CoolProp as CP

def screen(row,curve):
    g=row['geometry'];c=row['inputs']['channel'];P=c['pressure_Pa'];rho0=CP.PropsSI('D','T',c['coolant_start_K'],'P',P,'Water')
    tl=np.array(curve['local_K']);tr=np.array(curve['radiator_K']);ml=g['pipe_liquid_kg'];mr=g['header_liquid_kg']+g['rad_liquid_kg']
    # Interpolation avoids thousands of fluid flashes for a smooth liquid branch.
    grid=np.linspace(275,530,511);rho=np.array([CP.PropsSI('D','T',t,'P',P,'Water') for t in grid])
    V=ml/np.interp(tl,grid,rho)+mr/np.interp(tr,grid,rho);extra=max(0.,float(V.max()-(ml+mr)/rho0))
    ratio=1.1;n=1.4;gas=extra/(1-ratio**(-1/n));radius=(3*gas/(4*math.pi))**(1/3)
    skin=max(.001,ratio*P*radius/(2*c['allowable_Pa'])) if extra>0 else 0.
    vessel=4/3*math.pi*((radius+skin)**3-radius**3)*c['tube_density']
    work=P*gas*(ratio**((n-1)/n)-1)/(n-1)
    return dict(extra_water_volume_m3=extra,initial_gas_m3=gas,initial_pressure_Pa=P,max_pressure_Pa=ratio*P,
        polytropic_exponent=n,spherical_lower_bound_vessel_kg=vessel,
        gas_inventory_kg=gas*CP.PropsSI('D','T',300,'P',P,'Nitrogen'),
        compression_work_J=work,external_volume_m3=4/3*math.pi*(radius+skin)**3,
        scope='Separate finite-expansion containment screen; 10% pressure band, constant-5MPa thermal properties. Shape/diaphragm/joints/support need engineering; gas compression not an extra heat source in the fluid-enthalpy ledger.')
