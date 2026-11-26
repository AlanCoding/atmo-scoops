"""Ion-budget sizing, separated from the frozen earlier efficiency study."""
import copy,json
from atmo_scoops.transient.inputs import read_config
from atmo_scoops.transient.hardware import compile_hardware
from .coupled import SOURCE


def prepare(eta,*,warm_capacity_multiplier=1.,retained_loss_fraction=None):
    if not 0<eta<=1:raise ValueError('Efficiency must lie in (0,1]')
    source=json.loads(SOURCE.read_text());cfg=copy.deepcopy(source['inputs']);d,c=cfg['design'],cfg['capabilities']
    if retained_loss_fraction is not None:
        if not 0<=retained_loss_fraction<=1:raise ValueError('Retained non-thrust fraction must lie in [0,1]')
        c['retained_thruster_loss']=retained_loss_fraction
    q=source['load_shares'];mult=c['eta_thruster']/eta
    heat=q['thrust_electric_MJ']*mult*(1-eta)*c['retained_thruster_loss']
    thermal=(q['warm_total_MJ']+heat-q['thrust_heat_MJ']+(mult-1)*q['propulsion_battery_loss_MJ'])/q['warm_total_MJ']
    ratios={k:1+(mult-1)*q[k+'_fraction'] for k in ('battery','solar','bus')}
    for k in ('battery_MWh','battery_MW'):d[k]*=ratios['battery']
    d['solar_area_m2']*=ratios['solar'];d['bus_MW']*=ratios['bus']
    for k in ('warm_store_kg','warm_radiator_m2'):d[k]*=thermal
    if warm_capacity_multiplier<1:raise ValueError('Capacity correction may not remove source-sized thermal mass')
    d['warm_store_kg']*=warm_capacity_multiplier
    c['eta_thruster']=eta
    hw=compile_hardware(*read_config(cfg));volume_ratio=source['hardware']['geometry'][4]['gas_m3']/hw['geometry'][4]['gas_m3']
    d['gas_reserve_kg']*=volume_ratio;d['receiver_fill_Pa']*=volume_ratio
    d.update(state_coordinates='fixed_air',max_rhs_evaluations=250000)
    return source,cfg,dict(power_multiplier=mult,worksheet_ratios=ratios,thermal_mass_multiplier=thermal,
        receiver_volume_ratio=volume_ratio,source_load_shares=q,warm_capacity_multiplier=warm_capacity_multiplier,
        scope='Fixed orbit, Isp, burn, collection machinery and racks. Power/thermal hardware resized from source attributed loads; reserve preload and fill target scale by inverse receiver volume. No changed per-pass propellant demand is assumed.')
