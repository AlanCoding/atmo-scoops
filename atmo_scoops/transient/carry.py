"""Explicit physical cycle handoff; diagnostic ledgers are never carried."""
import numpy as np

STATE_SIZE=40
STATE_LAYOUT={
    'chamber_species_kg':[0,15], 'chamber_internal_energy_MJ':[15,20],
    'rack_energy_MJ':[20,25], 'battery_MJ':[25,26], 'warm_energy_MJ':[26,27],
    'liquid_species_kg':[27,30], 'compressor_rotor_MJ':[30,35],
    'reserve_species_kg':[35,38], 'reserve_internal_energy_MJ':[38,39],
    'reserve_booster_rotor_MJ':[39,40],
}

def physical_state(values,physical_size=STATE_SIZE):
    a=np.asarray(values,dtype=float)
    if physical_size not in (40,41) or a.shape!=(physical_size,) or not np.isfinite(a).all():
        raise ValueError(f'Carry exactly {physical_size} finite physical states, without ledgers')
    # Preserve solver-scale signed residuals rather than silently create mass.
    if min(a[:15].min(),a[27:30].min(),a[35:38].min()) < -1e-4:
        raise ValueError('Negative carried inventory')
    if a[25]<0 or min(a[30:35].min(),a[39]) < -1e-6:
        raise ValueError('Negative carried battery/rotor energy')
    if physical_size==41 and a[40]<=0:raise ValueError('Nonpositive carried wall energy')
    return a.copy()

def inventory(values,liquid_h):
    a=physical_state(values,physical_size=len(values))
    return dict(species_kg=(a[:15].reshape(5,3).sum(axis=0)+a[27:30]+a[35:38]).tolist(),
        energy_MJ=float(sum(a[15:27])+sum(a[30:35])+a[38]+a[39]+a[27:30]@liquid_h/1e6+(a[40] if len(a)==41 else 0.)))

def apply_controls(d,hw,controls=None):
    """Finite centered burn command on already compiled nominal hardware."""
    from dataclasses import replace
    from ..reboost import arc_restore
    values=dict(controls or {})
    if set(values)-{'burn_s'}:raise ValueError('Only finite burn duration is a supported runtime control')
    burn=values.get('burn_s',d.burn_s)
    if isinstance(burn,bool) or not isinstance(burn,(float,int)) or not np.isfinite(burn) or burn<=0:
        raise ValueError('Positive finite burn duration required')
    changed=burn!=d.burn_s
    if -burn/2<hw['start_s'] or burn/2>hw['end_s'] or (changed and burn/2>d.plant_start_s):
        raise ValueError('Burn must fit the compiled orbit interval and finish before coast processing')
    arc=arc_restore(hw['orbit'],0,burn/2,samples=1001) if changed else hw['arc']
    return replace(d,burn_s=float(burn)),dict(burn_s=float(burn),nominal_burn_s=d.burn_s,
        installed_thrust_W=hw['thrust_W'],arc=arc,hardware_resized=False)
