"""Neutral Air-5 finite-rate batch screens, isolated from capture and walls.

Forward Park rates cross-checked against SU2 CSU2TCLib.cpp revision
7048fd35f56d4bf52e586429d6746a36a10255f8. Reverse rates use NASA9 equilibrium,
not SU2's separate equilibrium-constant fit. One common mode temperature.
"""
import math
import cantera as ct
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from atmo_scoops.transient.jacobian import BoundedJacobian

NAMES=('N2','O2','NO','N','O')
# A in cm^3/(mol s), including the indicated temperature exponent convention;
# activation temperature in K. Atomic third bodies have relative efficiencies.
RATES=(
    ('N2 + M <=> 2 N + M',7e21,-1.6,113200.,{'N':30/7,'O':30/7}),
    ('O2 + M <=> 2 O + M',2e21,-1.5,59500.,{'N':5.,'O':5.}),
    ('NO + M <=> N + O + M',5e15,0.,75500.,{'N':22.,'O':22.}),
    ('N2 + O <=> NO + N',6.4e17,-1.,38400.,None),
    ('NO + O <=> O2 + N',8.4e12,0.,19450.,None),
)


def mixture():
    available={s.name:s for s in ct.Species.list_from_file('airNASA9.yaml')}
    reactions=[]
    for equation,A,b,theta,efficiencies in RATES:
        # cm³/mol -> m³/kmol is exactly 1e-3 for these bimolecular forward rates.
        r=ct.Reaction(equation=equation,rate=ct.ArrheniusRate(A*1e-3,b,theta*ct.gas_constant))
        if efficiencies is not None:r.third_body.efficiencies=efficiencies
        reactions.append(r)
    return ct.Solution(thermo='ideal-gas',kinetics='gas',species=[available[n] for n in NAMES],reactions=reactions)


def hot_state(T=5669.2802045547905,P=413.455467228755):
    g=mixture();g.TPY=T,P,{'N2':.755,'O2':.232};g.equilibrate('TP',rtol=1e-11)
    return dict(T_K=g.T,P_Pa=g.P,rho_kg_m3=g.density,Y=g.Y.tolist(),
        u_J_kg=g.int_energy_mass,h_J_kg=g.enthalpy_mass,element_O=g.elemental_mass_fraction('O'),element_N=g.elemental_mass_fraction('N'))


def batch(initial,quench_K,*,density_factor=1.,adiabatic=False,end_s=600.,rtol=1e-9,constant_pressure_Pa=None):
    """Instantaneous chemically frozen quench, then finite-rate bath chemistry.

    Isothermal: the external bath removes reaction heat as it appears.
    Adiabatic: chemical energy reheats the gas, no further heat extraction.
    Density-factor cases are distinct prescribed initial parcels, not compression
    work credited free to the spacecraft. No species or wall transport exists.
    An optional constant-pressure bath replaces the fixed-volume boundary;
    enthalpy/cp then include pressure-volume work in the mechanical environment.
    """
    if min(quench_K,density_factor,end_s)<=0:raise ValueError('Positive batch state required')
    isobaric=constant_pressure_Pa is not None
    if isobaric and (constant_pressure_Pa<=0 or density_factor!=1):raise ValueError('Declare pressure or density factor, not both')
    g=mixture();rho=initial['rho_kg_m3']*density_factor
    if isobaric:g.TPY=quench_K,constant_pressure_Pa,initial['Y'];rho=g.density
    else:g.TDY=quench_K,rho,initial['Y']
    u0=g.enthalpy_mass if isobaric else g.int_energy_mass;Y0=g.Y.copy()
    p0=g.P;elements=[g.elemental_mass_fraction(e) for e in ('N','O')]
    z0=np.r_[Y0,quench_K,0.]
    def set_state(z):
        if isobaric:g.TPY=z[5],constant_pressure_Pa,np.maximum(z[:5],0)
        else:g.TDY=z[5],rho,np.maximum(z[:5],0)
    def rates(t,z):
        set_state(z)
        molar=g.net_production_rates
        dy=molar*g.molecular_weights/g.density
        energy=g.partial_molar_enthalpies if isobaric else g.partial_molar_int_energies
        release=-float(energy@molar)/g.density
        capacity=g.cp_mass if isobaric else g.cv_mass
        return np.r_[dy,release/capacity if adiabatic else 0.,0. if adiabatic else release/1e6]
    sample=np.r_[0.,np.geomspace(1e-7,end_s,800)]
    jac=BoundedJacobian(rates,6,1e-13)
    sol=solve_ivp(rates,(0.,end_s),z0,method='BDF',rtol=rtol,atol=1e-13,
                  t_eval=sample,max_step=2.,dense_output=True,jac=jac)
    if not sol.success:raise RuntimeError(sol.message)
    press=[];energy=[];element_error=[];volumes=[]
    for z in sol.y.T:
        set_state(z)
        press.append(g.P);volumes.append(1/g.density)
        energy.append((g.enthalpy_mass if isobaric else g.int_energy_mass)+z[6]*1e6-u0)
        element_error.append(max(abs(g.elemental_mass_fraction(e)-v) for e,v in zip(('N','O'),elements)))
    oxygen=sol.y[4]/elements[1];nitrogen=sol.y[3]/elements[0]
    def first_below(v,fraction,index):
        hit=np.flatnonzero(v<=v[0]*fraction)
        if not len(hit):return None
        i=hit[0]
        return float(brentq(lambda t:sol.sol(t)[index]-Y0[index]*fraction,sample[i-1],sample[i],xtol=1e-10))
    # Independent equilibrium endpoint at identical density and thermal boundary.
    if isobaric:g.TPY=quench_K,constant_pressure_Pa,Y0
    else:g.TDY=quench_K,rho,Y0
    equilibrium_mode=('HP' if adiabatic else 'TP') if isobaric else ('UV' if adiabatic else 'TV')
    g.equilibrate(equilibrium_mode,rtol=1e-11,max_steps=5000)
    return dict(initial=initial,quench_K=quench_K,density_factor=density_factor,adiabatic=adiabatic,
        mechanical_boundary='constant_pressure' if isobaric else 'constant_volume',constant_pressure_Pa=constant_pressure_Pa,
        rho_kg_m3=rho,initial_post_quench_Pa=p0,
        instantaneous_quench_MJ_kg=(initial['h_J_kg' if isobaric else 'u_J_kg']-u0)/1e6,
        initial_specific_volume_m3_kg=volumes[0],final_specific_volume_m3_kg=volumes[-1],
        final_T_K=float(sol.y[5,-1]),final_P_Pa=press[-1],final_Y=sol.y[:5,-1].tolist(),
        finite_reaction_heat_removed_MJ_kg=float(sol.y[6,-1]),
        max_energy_residual_J_kg=max(abs(np.array(energy))),max_element_error=max(element_error),
        max_mass_fraction_sum_error=float(max(abs(sol.y[:5].sum(axis=0)-1))),min_mass_fraction=float(sol.y[:5].min()),
        oxygen_half_time_s=first_below(oxygen,.5,4),oxygen_tenth_time_s=first_below(oxygen,.1,4),
        nitrogen_half_time_s=first_below(nitrogen,.5,3),
        final_atomic_O_fraction=float(oxygen[-1]),final_atomic_N_fraction=float(nitrogen[-1]),
        equilibrium=dict(T_K=g.T,P_Pa=g.P,Y=g.Y.tolist()),rhs=sol.nfev,rtol=rtol,jacobian=jac.report(),
        time_s=sample.tolist(),Y=sol.y[:5].T.tolist(),temperature_K=sol.y[5].tolist(),pressure_Pa=press,removed_MJ_kg=sol.y[6].tolist(),specific_volume_m3_kg=volumes)
