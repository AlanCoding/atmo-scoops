"""Finite warm thermal inventory; optional real-fluid water/diaphragm accumulator.

The rigid outer boundary contains separate liquid-water and nitrogen inventories
at a common temperature and pressure. Internal diaphragm work cancels: total U,
not water enthalpy at arbitrarily constant pressure, is the conserved coordinate.
Pressure-shell sizing is an ideal spherical stress calculation, not certification.
"""
from dataclasses import dataclass
from functools import lru_cache
import math
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.optimize import brentq
from CoolProp import AbstractState, PT_INPUTS, QT_INPUTS


@dataclass(frozen=True)
class AccumulatorSpec:
    initial_K: float=340.
    initial_Pa: float=1e6
    gas_fraction: float=.2
    rated_Pa: float=3e6
    modules: int=64
    shell_density_kg_m3: float=8030.
    shell_allowable_Pa: float=100e6
    shell_cp_J_kg_K: float=500.
    support_fraction: float=.2
    minimum_K: float=278.
    maximum_K: float=500.
    table_points: int=889


class WaterAccumulator:
    def __init__(self,water_kg,spec=AccumulatorSpec()):
        self.mass=float(water_kg);self.spec=spec
        if not self.mass>0 or not 0<spec.gas_fraction<.8 or not spec.minimum_K<=spec.initial_K<spec.maximum_K<600:
            raise ValueError('Invalid accumulator inventory, expansion volume or liquid temperature domain')
        if not spec.rated_Pa>=spec.initial_Pa>0 or not 0<3*spec.rated_Pa<2*spec.shell_allowable_Pa:
            raise ValueError('Accumulator pressure rating outside elastic spherical-shell domain')
        if not isinstance(spec.modules,int) or spec.modules<1 or spec.table_points<3 or min(spec.shell_density_kg_m3,spec.shell_cp_J_kg_K)<=0 or spec.support_fraction<0:
            raise ValueError('Invalid accumulator hardware properties')
        self.water=AbstractState('HEOS','Water');self.gas=AbstractState('HEOS','Nitrogen')
        self.water.update(QT_INPUTS,0,spec.initial_K)
        if spec.initial_Pa<=self.water.p():raise ValueError('Initial water must be subcooled liquid')
        self.water.update(PT_INPUTS,spec.initial_Pa,spec.initial_K)
        self.volume=self.mass/self.water.rhomass()/(1-spec.gas_fraction)
        self.gas.update(PT_INPUTS,spec.initial_Pa,spec.initial_K)
        self.gas_mass=self.gas.rhomass()*self.volume*spec.gas_fraction
        # Lame solution: maximum von Mises stress occurs at the inside surface.
        self.shell_volume=self.volume*3*spec.rated_Pa/(2*spec.shell_allowable_Pa-3*spec.rated_Pa)
        self.shell_mass=self.shell_volume*spec.shell_density_kg_m3
        self.support_mass=self.shell_mass*spec.support_fraction
        self.inner_radius=(3*self.volume/(4*math.pi*spec.modules))**(1/3)
        self.outer_radius=(3*(self.volume+self.shell_volume)/(4*math.pi*spec.modules))**(1/3)
        # Each sphere occupies a cube. The global packing factor is charged later.
        self.package_volume=spec.modules*(2*self.outer_radius)**3
        self.temperature_grid=np.linspace(spec.minimum_K,spec.maximum_K,spec.table_points)
        rows=[self.exact(T) for T in self.temperature_grid]
        self.energy_grid=np.array([r['energy_J'] for r in rows])
        if np.any(np.diff(self.energy_grid)<=0):raise ValueError('Nonmonotonic thermal inventory')
        self._T=PchipInterpolator(self.energy_grid,self.temperature_grid,extrapolate=False)
        self._U=PchipInterpolator(self.temperature_grid,self.energy_grid,extrapolate=False)
        self._P=PchipInterpolator(self.temperature_grid,[r['pressure_Pa'] for r in rows],extrapolate=False)
        self._gasV=PchipInterpolator(self.temperature_grid,[r['gas_m3'] for r in rows],extrapolate=False)

    def exact(self,T):
        s=self.spec
        if not s.minimum_K<=T<=s.maximum_K:raise ValueError('Water store outside declared liquid-temperature domain')
        self.water.update(QT_INPUTS,0,T);saturation=self.water.p()
        lo=saturation*(1+1e-4)
        def volume_residual(P):
            self.water.update(PT_INPUTS,P,T);self.gas.update(PT_INPUTS,P,T)
            return self.mass/self.water.rhomass()+self.gas_mass/self.gas.rhomass()-self.volume
        if volume_residual(lo)<=0:raise ValueError('Accumulator would require boiling/two-phase water')
        hi=max(self.spec.rated_Pa,2*lo)
        while volume_residual(hi)>0 and hi<1e8:hi*=2
        P=brentq(volume_residual,lo,hi,xtol=1e-5,rtol=1e-12)
        volume_residual(P)
        # Supports/diaphragm get mass but no unearned thermal-capacity credit.
        U=self.mass*self.water.umass()+self.gas_mass*self.gas.umass()+self.shell_mass*s.shell_cp_J_kg_K*T
        gasV=self.gas_mass/self.gas.rhomass()
        return dict(temperature_K=float(T),pressure_Pa=P,saturation_Pa=saturation,energy_J=U,
                    water_m3=self.mass/self.water.rhomass(),gas_m3=gasV,
                    volume_residual_m3=volume_residual(P),water_density_kg_m3=self.water.rhomass())

    def temperature(self,U):
        T=float(self._T(U))
        if not math.isfinite(T):raise ValueError('Warm-store energy outside bounded real-fluid table')
        return T

    def energy(self,T):
        U=float(self._U(T))
        if not math.isfinite(U):raise ValueError('Warm-store temperature outside bounded real-fluid table')
        return U

    def pressure(self,T):
        P=float(self._P(T))
        if not math.isfinite(P):raise ValueError('Warm-store pressure outside bounded real-fluid table')
        return P

    def hardware(self):
        return dict(model='water_accumulator',water_kg=self.mass,nitrogen_kg=self.gas_mass,
                    shell_kg=self.shell_mass,support_and_diaphragm_allowance_kg=self.support_mass,
                    mass_kg=self.mass+self.gas_mass+self.shell_mass+self.support_mass,
                    internal_m3=self.volume,shell_m3=self.shell_volume,package_m3=self.package_volume,
                    module_count=self.spec.modules,module_outer_diameter_m=2*self.outer_radius,
                    shell_thickness_m=self.outer_radius-self.inner_radius,rated_Pa=self.spec.rated_Pa,
                    initial_pressure_Pa=self.spec.initial_Pa,initial_gas_fraction=self.spec.gas_fraction,
                    scope='Equilibrium water/N2 inventory with ideal spherical pressure skins and explicit support allowance; external pumps/HX/panels remain separate')


class GenericStore:
    def __init__(self,mass,cp):self.mass=mass;self.capacity=mass*cp
    def energy(self,T):return self.capacity*T
    def temperature(self,U):return U/self.capacity
    def pressure(self,T):return 0.
    def hardware(self):return dict(model='generic',mass_kg=self.mass,package_m3=self.mass/800)


@lru_cache(maxsize=8)
def _make(kind,mass,cp,initial_K,initial_Pa,gas_fraction,rated_Pa,modules,density,allowable,shell_cp,support):
    if kind=='generic':return GenericStore(mass,cp)
    if kind!='water_accumulator':raise ValueError('Unknown warm-store model')
    return WaterAccumulator(mass,AccumulatorSpec(initial_K,initial_Pa,gas_fraction,rated_Pa,modules,density,allowable,shell_cp,support))


def model(d,c):
    return _make(c.warm_store_model,d.warm_store_kg,c.buffer_cp_J_kg_K,d.warm_initial_K,
                 d.warm_initial_Pa,d.warm_gas_fraction,d.warm_rated_Pa,d.warm_modules,
                 c.warm_shell_density_kg_m3,c.warm_shell_allowable_Pa,c.warm_shell_cp_J_kg_K,c.warm_support_fraction)
