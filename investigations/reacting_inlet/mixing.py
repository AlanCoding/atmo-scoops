"""Homogeneous LN2 mixing and finite-rate chemistry, not an injector model.

One kg of new Air-5 and r kg of recycled nitrogen share enthalpy at a declared
pressure. The two initial chemical histories bracket mixing before/after
dissociation. Neither resolves mixing, shock relaxation or surface protection.
"""
import math
import numpy as np
import CoolProp.CoolProp as CP
from scipy.optimize import brentq
from .kinetics import mixture, batch


def liquid_reference(species='N2', pressure_Pa=1e5):
    """Real liquid enthalpy shifted to the same NASA9 gas reference at 298 K."""
    fluid = {'N2': 'Nitrogen', 'O2': 'Oxygen'}[species]
    g = mixture()
    g.TPY = 298.15, pressure_Pa, {species: 1.}
    h = g.enthalpy_mass + CP.PropsSI('H', 'P', pressure_Pa, 'Q', 0, fluid)
    h -= CP.PropsSI('H', 'P', pressure_Pa, 'T', 298.15, fluid)
    return dict(h_J_kg=h, T_K=CP.PropsSI('T', 'P', pressure_Pa, 'Q', 0, fluid),
                pressure_Pa=pressure_Pa, rho_kg_m3=CP.PropsSI('D', 'P', pressure_Pa, 'Q', 0, fluid))


def prepare(hot, ratio, *, history='after_dissociation', pressure_Pa=None):
    """An energy-conserving homogeneous gas initial state, if inside NASA9 bounds.

    Liquid injection/evaporation is instantaneous and adiabatic in this thought
    experiment. Sub-200 K frozen-mixture roots are rejected as outside this
    model, not rejected as spacecraft designs. The equilibrium endpoint remains
    calculable, because chemistry releases the stored formation energy.
    """
    if not math.isfinite(ratio) or ratio < 0:
        raise ValueError('Finite nonnegative coolant/new-air mass ratio required')
    if history not in ('after_dissociation', 'before_dissociation'):
        raise ValueError('Declare the initial chemical history')
    p = hot['P_Pa'] if pressure_Pa is None else pressure_Pa
    if not math.isfinite(p) or p <= 0:
        raise ValueError('Positive finite comparison pressure required')
    g = mixture()
    g.TPY = hot['T_K'], hot['P_Pa'], hot['Y']
    hot_h = g.enthalpy_mass
    elements = {e: g.elemental_mass_fraction(e) for e in ('N', 'O')}
    liquid = liquid_reference()
    target = (hot_h + ratio * liquid['h_J_kg']) / (1 + ratio)
    if history == 'after_dissociation':
        y = g.Y.copy()
    else:
        # Chemically frozen molecular composition with the SAME elemental and
        # stagnation-enthalpy inventory. No removal of arrival energy is credited.
        y = np.array([elements['N'], elements['O'], 0., 0., 0.])
    y[0] += ratio
    y /= 1 + ratio
    g.TPY = 1000., p, y
    expected = dict(N=(elements['N'] + ratio)/(1+ratio), O=elements['O']/(1+ratio))
    element_error = max(abs(g.elemental_mass_fraction(e)-v) for e,v in expected.items())
    # HP equilibrium is independent of the chosen initial chemical composition.
    # Seed with molecules so a post-dissociation frozen root below 200 K never
    # forces the equilibrium solver to initialize outside the species tables.
    g.TPY = 1000., p, {'N2': elements['N'] + ratio, 'O2': elements['O']}
    g.HP = target, p
    g.equilibrate('HP', rtol=1e-11, max_steps=5000)
    equilibrium = dict(T_K=g.T, Y=g.Y.tolist(), volume_m3_per_new_kg=(1+ratio)/g.density,
        atomic_O_element_fraction=g.Y[4]/expected['O'], enthalpy_error_J_per_new_kg=(g.enthalpy_mass-target)*(1+ratio))
    g.TPY = 200., p, y
    h_floor = g.enthalpy_mass
    g.TP = 20000., p
    h_ceiling = g.enthalpy_mass
    record = dict(history=history, new_air_kg=1., recycled_N2_kg=ratio, total_gas_kg=1+ratio,
        pressure_Pa=p, target_h_J_kg=target, liquid_N2=liquid, hot_enthalpy_J_per_new_kg=hot_h,
        element_error=element_error, equilibrium=equilibrium, initial=None,
        frozen_200K_enthalpy_J_kg=h_floor, frozen_20000K_enthalpy_J_kg=h_ceiling)
    # If all injected coolant and all new air are eventually recovered as pure
    # liquids at the stated endpoints, recycled liquid enthalpy cancels exactly.
    liquid_air = sum(elements[e]*liquid_reference(s)['h_J_kg'] for e,s in (('N','N2'),('O','O2')))
    final_liquids_h = liquid_air + ratio*liquid['h_J_kg']
    record['gas_enthalpy_drop_to_recover_all_liquids_J_per_new_kg'] = (1+ratio)*target-final_liquids_h
    record['new_product_kg_if_lossless'] = 1.
    if not h_floor <= target <= h_ceiling:
        record['status'] = 'frozen_gas_outside_200_to_20000K_thermo_domain'
        return record
    def residual(T):
        g.TPY = T, p, y
        return g.enthalpy_mass-target
    T = brentq(residual, 200., 20000., xtol=1e-9)
    g.TPY = T, p, y
    record.update(status='prepared', initial=dict(T_K=g.T, P_Pa=p, Y=g.Y.tolist(),
        rho_kg_m3=g.density, h_J_kg=g.enthalpy_mass, u_J_kg=g.int_energy_mass,
        element_N=expected['N'], element_O=expected['O']),
        mixing_enthalpy_error_J_per_new_kg=(g.enthalpy_mass-target)*(1+ratio),
        initial_volume_m3_per_new_kg=(1+ratio)/g.density)
    return record


def react(prepared, *, end_s=600., rtol=1e-9):
    """Adiabatic constant-pressure reaction of the prepared homogeneous parcel."""
    if prepared['status'] != 'prepared':
        raise ValueError('A valid frozen-gas initial state is required')
    initial = prepared['initial']
    r = batch(initial, initial['T_K'], adiabatic=True, constant_pressure_Pa=initial['P_Pa'],
              end_s=end_s, rtol=rtol)
    y = np.asarray(r['Y'])
    element_O = initial['element_O']
    oxygen = y[:,4]/element_O
    n = prepared['total_gas_kg']
    for key in ('oxygen_half_time_s', 'oxygen_tenth_time_s', 'nitrogen_half_time_s'):
        # The inherited batch diagnostic is relative to initial atoms. It has
        # no meaning for a molecular starting state with zero atomic inventory.
        if prepared['history'] == 'before_dissociation':
            r[key] = None
    r.update(atomic_O_element_fraction=oxygen.tolist(),
        volume_m3_per_new_kg=(n*np.asarray(r['specific_volume_m3_kg'])).tolist(),
        atomic_O_kg_per_new_kg=(n*y[:,4]).tolist(),
        peak_atomic_O_element_fraction=float(max(oxygen)),
        final_atomic_O_kg_per_new_kg=float(n*y[-1,4]),
        peak_T_K=max(r['temperature_K']),
        max_enthalpy_error_J_per_new_kg=n*r['max_energy_residual_J_kg'])
    return r
