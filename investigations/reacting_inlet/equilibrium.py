"""Element/enthalpy-conserving equilibrium bounds, not inlet reaction kinetics."""
import cantera as ct
import numpy as np
from scipy.optimize import brentq
from atmo_scoops.transient.thermo import properties

Y={'N2':.755,'O2':.232,'Ar':.013}
def mixture():
    species=ct.Species.list_from_file('airNASA9.yaml')
    species += [s for s in ct.Species.list_from_file('nasa_gas.yaml') if s.name=='Ar']
    return ct.Solution(thermo='ideal-gas',species=species)

def state(speed,pressure,*,ambient_K=200.,mix_kg_per_kg=0.):
    if min(speed,pressure,ambient_K)<=0 or mix_kg_per_kg<0:raise ValueError('Invalid encounter')
    g=mixture();g.TPY=max(200.,ambient_K),pressure,Y
    h_air=g.enthalpy_mass+g.cp_mass*min(0.,ambient_K-200.)
    ratio=mix_kg_per_kg;h_liquid=float(properties().liquid_h[0])
    target=(h_air+speed**2/2+ratio*h_liquid)/(1+ratio)
    initial=dict(Y);initial['N2']+=ratio
    g.TPY=300,pressure,initial
    elements=np.array([g.elemental_mass_fraction(e) for e in ('N','O','Ar')])
    g.HP=target,pressure;g.equilibrate('HP',solver='auto',rtol=1e-10,max_steps=3000)
    final_elements=np.array([g.elemental_mass_fraction(e) for e in ('N','O','Ar')])
    hot=g.T;hot_y=g.Y.copy();hot_h=g.enthalpy_mass
    fractions={name:float(x) for name,x in zip(g.species_names,g.Y) if x>1e-10}
    hot_density=g.density
    oxygen_atomic=(hot_y[g.species_index('O')]+hot_y[g.species_index('O+')])/g.elemental_mass_fraction('O')
    g.TP=1000,pressure;frozen_cold_h=g.enthalpy_mass
    g.equilibrate('TP',rtol=1e-10,max_steps=3000);recombined_cold_h=g.enthalpy_mass
    return dict(speed_m_s=speed,pressure_Pa=pressure,ambient_K=ambient_K,mixing_kg_per_new_kg=ratio,
        equilibrium_hot_K=hot,hot_mass_fractions=fractions,oxygen_in_atomic_forms_fraction=float(oxygen_atomic),
        enthalpy_error_J_kg=hot_h-target,element_error=float(np.max(abs(final_elements-elements))),
        gas_volume_m3_per_new_kg=(1+ratio)/hot_density,
        cooling_to_1000K_J_per_new_kg=(hot_h-recombined_cold_h)*(1+ratio),
        frozen_vs_recombined_at_1000K_J_per_new_kg=(frozen_cold_h-recombined_cold_h)*(1+ratio),
        qualification='Equilibrium complete-stagnation and ideal homogeneous injection bound; no reaction time, wall catalysis, survival or upstream prevention is established.')

def ratio_for_temperature(speed,pressure,target_K,ambient_K=200.):
    return brentq(lambda q:state(speed,pressure,ambient_K=ambient_K,mix_kg_per_kg=q)['equilibrium_hot_K']-target_K,0.,100.,xtol=1e-7)
