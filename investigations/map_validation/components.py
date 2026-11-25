"""Non-overlapping component outputs and explicit shared boundary contracts."""
import numpy as np

MASS_GROUPS={
 'compressor_cooler':('racks','rack_mechanisms','dive_compressors'),
 'receiver_process':('pressure_vessels','gas_reserve_system','coast_compressors','refrigerator','external_exchangers','separator','warm_store','warm_radiator','liquid_tanks'),
 'propulsion_power':('solar','battery','bus','thrusters','auxiliary'),
 'shared_structure':('hull','margin')}

def metrics(r):
    hw=r['hardware'];m=hw['masses_kg'];t=np.asarray(r['time_s']);h=r['history'];out={}
    assigned=[k for group in MASS_GROUPS.values() for k in group]
    if len(set(assigned))!=len(assigned) or set(m)-set(assigned):raise ValueError('Mass ledger has missing/duplicated component assignment')
    for group,keys in MASS_GROUPS.items():out[group+'_mass_kg']=sum(m.get(k,0.) for k in keys)
    if abs(sum(out.values())-r['dry_kg'])>1e-6:raise ValueError('Grouped dry mass does not reconcile')
    stage=np.asarray(h['stage_compression_base_MW'])
    for i in range(4):out[f'bank_{i+1}_base_electric_MWh']=float(np.trapezoid(stage[:,i],t)/3600)
    for i in range(5):
        out[f'rack_{i+1}_peak_K']=float(np.max(np.asarray(h['rack_K'])[:,i]))
        out[f'gas_{i+1}_peak_K']=float(np.max(np.asarray(h['gas_K'])[:,i]))
    out.update(receiver_peak_Pa=float(np.max(np.asarray(h['pressure_Pa'])[:,4])),receiver_gas_m3=hw['geometry'][4]['gas_m3'],
        product_kg=r['net_liquid_kg'],plant_electric_MWh=r['ledger']['plant_MJ'][-1]/3600,
        reserve_periodic_mass_kg=sum(r['closure']['gas_reserve_species_kg']),reserve_periodic_MJ=r['closure']['gas_reserve_MJ'],
        receiver_fill_error_Pa=r['closure']['receiver_fill_Pa'],
        required_impulse_Ns=hw['required_impulse_Ns'],thruster_MW=hw['thrust_W']/1e6,
        minimum_SOC=float(min(h['SOC'])),warm_peak_K=float(max(h['warm_K'])),
        solar_area_m2=r['inputs']['design']['solar_area_m2'],battery_MWh=r['inputs']['design']['battery_MWh'],
        physical_payoff_days=r['diagnostic_payoff_days'])
    return out

BOUNDARIES={
 'compressor_cooler':dict(inputs=['admitted species/enthalpy flow versus time','receiver pressure history','electrical bus availability','rack initial enthalpies/geometry'],outputs=['four interbank mass/enthalpy flows','gas/rack P,T and energy histories','base compression and hydraulic electricity','mass and occupied volume']),
 'receiver_process':dict(inputs=['last dive-bank flow/enthalpy','reserve pressure and valve control','plant pressure-dependent capacity','warm-sink temperature','receiver rack exposure schedule'],outputs=['product species','coast withdrawal and electricity','main/reserve inventories and pressure','heat rejection and displaced volumes']),
 'propulsion_power':dict(inputs=['capture and exterior-shear impulse','orbit/restoration arc','reserve feed capability','compressor/plant and thermal loads','deployment and illumination histories'],outputs=['propellant demand','thrust and electrical ratings','SOC and warm-buffer history','solar/battery/radiator mass and folded volume'])}
