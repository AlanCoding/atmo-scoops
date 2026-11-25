"""One-cycle disturbances applied after nominal hardware compilation.

These are scenarios, not optimizer capabilities or a probabilistic atmosphere.
Density scaling retains temperature, velocity and the selected exterior law.
"""
from dataclasses import dataclass,asdict
import math
import numpy as np

@dataclass(frozen=True)
class Environment:
    density_scale: float=1.
    solar_scale: float=1.
    inlet_mass_fractions: tuple=(.755,.232,.013)
    absorbed_flux_scale: float=1.

    def validate(self):
        values=(self.density_scale,self.solar_scale,self.absorbed_flux_scale,*self.inlet_mass_fractions)
        if any(not isinstance(v,(int,float)) or isinstance(v,bool) or not math.isfinite(v) or v<0 for v in values):raise ValueError('Invalid environmental scenario')
        if self.density_scale<=0:raise ValueError('Positive atmospheric density required')
        if len(self.inlet_mass_fractions)!=3 or abs(sum(self.inlet_mass_fractions)-1)>1e-9:raise ValueError('Require N2/O2/Ar fractions summing to one')

def apply(hw,c,scenario=None):
    e=Environment(**(scenario or {}));e.validate()
    f={k:np.array(v,copy=True) for k,v in hw['forcing'].items()}
    f['supply']*=e.density_scale;f['pressure']*=e.density_scale
    f['density']*=e.density_scale
    # Both existing exterior laws have exact density scaling at fixed T,U.
    exponent=.5 if c.skin_model=='flat_plate_laminar' else 1.
    drag=hw['geometric_impulse_Ns']*e.density_scale+hw['skin_friction']['impulse_Ns']*e.density_scale**exponent
    required=drag*hw['arc']['impulse_multiplier']
    return e,f,dict(scenario=asdict(e),required_impulse_Ns=required,
        nominal_required_impulse_Ns=hw['required_impulse_Ns'],
        hardware_resized=False,
        scope='Fixed trajectory and nominal burn command; disturbance impulse uses the same reduced restoration law. No 3D navigation or reacting-composition correction.')
