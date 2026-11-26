"""Conservative package/rack accounting for the routed-cooler experiment.

This debits all additions and retains original extraction hardware. It is an
algebraic volume allocation, not a collision-certified pressure penetration or
manufacturing design. No forward thermal cycle is called during compilation.
"""
import copy
import math
import numpy as np
from scipy.optimize import brentq
from .routing import calculate,thermal_geometry
from .accumulator import screen


def compile_routed(d,c,source,channel,routing,water):
    if d.propellant_storage!='valve' or not d.explicit_stage_packing or d.rack_flow_layout!='parallel_plates':
        raise ValueError('Routed experiment requires explicit plate stages and valve-only reserve')
    if tuple(d.materials[1:])!=('aluminum',)*4:raise ValueError('Four downstream aluminum stores required')
    hw=copy.deepcopy(source);original=source['geometry'];hd=c.head_depth_m;rad=d.bore_m/2
    def build(g):
        route=calculate(g,water,routing);shape=thermal_geometry(g,2500.,channel,water,route)
        # Installed pump rating comes from the declared property envelope,
        # not from observing the eventual cycle. Add the radiator's pipe loss.
        from .model import pipe
        pump=0.
        for h in route['hydraulics']:
            T=h['temperature_K'];rho=water.value('D',T)
            p=pipe(shape['flow_kg_s']/shape['radiator_paths'],rho,water.value('V',T),
                water.value('L',T),water.value('C',T),shape['rad_inner_m'],channel.radiator_branch_m)
            pump=max(pump,shape['flow_kg_s']*(h['total_screen_drop_Pa']+p['drop'])/(rho*channel.pump_eta))
        support=.1*(g['mass_kg']+shape['tube_kg']);mechanisms=.5*shape['radiator_m2'];pumphw=20+pump/100
        acc=screen(dict(geometry=shape,inputs=dict(channel=vars(channel))),
            dict(local_K=[290.,500.],radiator_K=[290.,400.]))
        dry=shape['tube_kg']+shape['header_kg']+shape['rad_kg']+support+mechanisms+pumphw+acc['spherical_lower_bound_vessel_kg']
        # Tube/header inventories already occupy their counted external volumes.
        # The panel's declared folded thickness includes its liquid channels.
        package=shape['radiator_m2']*.02+acc['external_volume_m3']+(support+mechanisms+pumphw)/c.machinery_kg_m3
        shape['installed']=dict(dry_hardware_kg=dry,permanent_water_kg=shape['coolant_kg'],
            permanent_accumulator_gas_kg=acc['gas_inventory_kg'],pump_rating_W=pump,
            support_kg=support,mechanism_kg=mechanisms,pump_hardware_kg=pumphw,
            accumulator=acc,aft_package_m3=package,
            local_fluid_limit_K=500.,remote_fluid_limit_K=400.)
        return shape
    shapes=[build(original[i]) for i in range(1,4)]
    increments=[0.]+[s['routing']['extra_depth_over_saved_m'] for s in shapes]
    delta=sum(increments);L=original[4]['depth_m']-delta
    if L<=2*hd:raise ValueError('No remaining receiver barrel')
    base_displacement=source['stage_packing']['aft_displacement_m3']
    calls=0
    def receiver(r):
        nonlocal calls
        calls+=1;g=copy.deepcopy(original[4]);A=math.pi*r*r
        g['rack_depth_m']*=g['frontal_m2']/A;g['frontal_m2']=A
        g['installed_rack_depth_m']=g['rack_depth_m']+(g['row_count']-1)*d.plate_row_clearance_m
        shape=build(g)
        package=sum(s['installed']['aft_package_m3'] for s in shapes)+shape['installed']['aft_package_m3']
        displacement=base_displacement+package/c.fill_fraction
        residual=math.pi*(rad*rad-r*r)*(L-hd)-displacement
        return residual,g,shape,displacement,package
    high=math.sqrt(original[4]['frontal_m2']/math.pi)
    radius=brentq(lambda r:receiver(r)[0],high/2,high,xtol=1e-10)
    residual,g,shape,displacement,package=receiver(radius)
    if abs(residual)>.001:raise ValueError('Discrete-routing package root did not close within 1 litre')
    shapes.append(shape)
    for i,shape in zip(range(1,5),shapes):
        part=hw['geometry'][i] if i<4 else g
        part['installed_rack_depth_m']=shape['routing']['installed_rack_and_service_depth_m']
        if i<4:
            part['depth_m']+=increments[i]
            part['gross_m3']+=part['frontal_m2']*increments[i]
        else:
            part['depth_m']=L;part['gross_m3']=math.pi*radius**2*(L-hd)+math.pi*hd**3/3
            part['equipment_displacement_m3']=displacement
        local_volume=shape['routing']['external_pipe_and_manifold_m3']
        part['gas_m3']=part['gross_m3']-part['solid_m3']-local_volume
        part['coolant_hardware_displacement_m3']=local_volume
        if part['gas_m3']<=0 or part['installed_rack_depth_m']+2*hd>part['depth_m']+1e-9:
            raise ValueError('Fixed cooler exceeds its chamber')
        hw['geometry'][i]=part
    packing=hw['stage_packing'];shift=0.
    for i,stage in enumerate(packing['stages']):
        change=increments[i]
        for k in ('gas_start_m','rack_start_m'):stage[k]+=shift
        for k in ('gas_end_m','rack_end_m','compressor_start_m','compressor_end_m','hatch_start_m','hatch_end_m'):
            stage[k]+=shift+change
        shift+=change
    packing['receiver_start_m']+=delta;packing['receiver_radius_m']=radius
    packing['aft_packages_m3']['fixed_cooling']=package;packing['aft_displacement_m3']=displacement
    packing['note']='Routed-cooler algebraic package debit; manifold penetrations, collisions and supports not qualified'
    hw['packages_m3']['fixed_cooling']=package
    def shell(r,length,rating):
        barrel=2*math.pi*r*(length-2*hd);heads=2*math.pi*(r*r+hd*hd);R=(r*r+hd*hd)/(2*hd)
        return (barrel*max(.001,1.5*rating*r/150e6)+heads*max(.001,1.5*rating*R/(2*150e6)))*2700*1.5+barrel+heads
    pressure=sum(shell(rad,hw['geometry'][i]['depth_m'],d.rated_pressure_Pa[i-1]) for i in range(1,4))
    pressure+=shell(radius,L,d.rated_pressure_Pa[3])+source['gas_system']['shell_and_support_kg']
    masses=hw['masses_kg'];masses['pressure_vessels']=pressure
    # Reusable thermal fluids are permanent craft inventory, not newly collected
    # product or propellant. Include them in this payoff mass convention.
    masses['fixed_cooling_hardware']=sum(s['installed']['dry_hardware_kg'] for s in shapes)
    masses['fixed_cooling_inventory']=sum(s['coolant_kg']+s['installed']['permanent_accumulator_gas_kg'] for s in shapes)
    masses['margin']=sum(v for k,v in masses.items() if k!='margin')*c.margin
    hw['dry_kg']=sum(masses.values())
    hw['fixed_cooling']=dict(geometry=shapes,extra_front_span_m=delta,receiver_radius_m=radius,
        package_root_residual_m3=residual,hardware_root_evaluations=calls,
        original_extraction_hardware_retained=True,
        gas_side_manifold_loss_implemented=False,hardware_complete=False)
    return hw,shapes
