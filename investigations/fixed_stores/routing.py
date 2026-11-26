"""Discrete axial coolant legs and U-turns in the actual circular plate stacks.

This is a routing/containment/hydraulic screen, not a fabrication qualification.
A spine at fixed transverse z snakes between adjacent plate levels y. Odd leg
counts place inlet and outlet on opposite axial faces. Two face-manifold grids
connect these ports to perimeter trunks. No prescribed 2 m channel is assumed
inside a centimetre-deep sheet row.
"""
from dataclasses import dataclass,asdict
import math
import numpy as np
from .model import pipe


@dataclass(frozen=True)
class Routing:
    outer_m:float=.002
    wall_m:float=.0002
    spine_pitch_m:float=.5
    desired_path_m:float=2.
    liquid_speed_m_s:float=.3
    manifold_speed_m_s:float=2.
    minimum_bend_radius_to_outer:float=3.
    manifold_wall_floor_m:float=.0002
    pressure_Pa:float=5e6
    pressure_rating_Pa:float=5.5e6
    allowable_Pa:float=100e6
    density_kg_m3:float=8000.
    end_clearance_m:float=.002
    pump_efficiency:float=.7
    manifold_K:float=10.
    return_bend_K:float=1.


def calculate(g,water,c=Routing()):
    if not all(math.isfinite(v) and v>0 for v in asdict(c).values()):
        raise ValueError('Positive routing inputs required')
    if not c.pressure_Pa<=c.pressure_rating_Pa<c.allowable_Pa or c.pump_efficiency>1:
        raise ValueError('Invalid containment or efficiency')
    di=c.outer_m-2*c.wall_m
    if di<=0 or c.spine_pitch_m<=c.outer_m:raise ValueError('No coolant or gas passage')
    if c.pressure_rating_Pa*c.outer_m/(2*c.wall_m)>c.allowable_Pa:raise ValueError('Tube stress screen failed')
    pitch=g['pitch_m'];rows=int(g['row_count'])
    if rows<1 or rows!=g['row_count'] or min(pitch,g['rack_depth_m'],g['frontal_m2'])<=0:
        raise ValueError('Invalid rack geometry')
    L=g['rack_depth_m']/rows
    R=math.sqrt(g['frontal_m2']/math.pi)
    bend=pitch/2
    if bend<c.minimum_bend_radius_to_outer*c.outer_m:
        raise ValueError('Adjacent-plate return bend violates declared bend-radius floor')
    if L<c.outer_m:raise ValueError('Axial leg shorter than tube diameter')
    arc=math.pi*bend
    legs=int((c.desired_path_m+arc)/(L+arc))
    legs=max(1,legs if legs%2 else legs-1)
    rho=water.value('D',290.);mu=water.value('V',290.);k=water.value('L',290.);cp=water.value('C',290.)
    section=math.pi*di**2/4;oneflow=rho*section*c.liquid_speed_m_s
    circuits=[];grids=[];trunks=[];row_counts=[]
    offsets=g.get('row_offsets_m',[i*pitch/rows for i in range(rows)])
    z_values=np.arange(-math.floor(R/c.spine_pitch_m),math.floor(R/c.spine_pitch_m)+1)*c.spine_pitch_m
    for row in range(rows):
        y_values=np.arange(-math.ceil(R/pitch),math.ceil(R/pitch)+1)*pitch+offsets[row]
        before=len(circuits)
        for z in z_values:
            ys=y_values[y_values*y_values+z*z<(R-c.outer_m/2)**2]
            if not len(ys):continue
            count=len(ys);groups=[]
            while count:
                n=min(legs,count)
                if n%2==0:n-=1
                groups.append(n);count-=n
            for n in groups:
                circuits.append(dict(row=row,legs=n,active_m=n*L,return_m=(n-1)*arc,
                    path_m=n*L+(n-1)*arc,flow_kg_s=oneflow))
            flow=len(groups)*oneflow
            D=math.sqrt(4*flow/(math.pi*rho*c.manifold_speed_m_s))
            wall=max(c.manifold_wall_floor_m,c.pressure_rating_Pa*D/(2*(c.allowable_Pa-c.pressure_rating_Pa)))
            # A feed and return grid line spans this full chord. Constant full
            # branch flow over the whole line is a conservative pressure-loss
            # screen; actual withdrawal/collection is distributed.
            grids.append(dict(row=row,length_m=float(ys[-1]-ys[0]+pitch),inner_m=D,
                              wall_m=wall,flow_kg_s=flow,multiplicity=2))
        ncircuits=len(circuits)-before;row_counts.append(ncircuits)
        flow=ncircuits*oneflow
        D=math.sqrt(4*flow/(math.pi*rho*c.manifold_speed_m_s))
        wall=max(c.manifold_wall_floor_m,c.pressure_rating_Pa*D/(2*(c.allowable_Pa-c.pressure_rating_Pa)))
        trunks.append(dict(row=row,length_m=2*math.pi*R,inner_m=D,wall_m=wall,
                           flow_kg_s=flow,multiplicity=2))
    total_length=sum(x['path_m'] for x in circuits)
    active_length=sum(x['active_m'] for x in circuits)
    metal_volume=math.pi*(c.outer_m**2-di**2)/4*total_length
    liquid_volume=section*total_length
    manifold_metal=0.;manifold_liquid=0.;manifold_outer=0.
    for h in grids+trunks:
        length=h['length_m']*h['multiplicity'];D=h['inner_m'];outer=D+2*h['wall_m']
        manifold_metal+=math.pi*(outer**2-D**2)/4*length
        manifold_liquid+=math.pi*D**2/4*length
        manifold_outer+=math.pi*outer**2/4*length
    max_grid_outer=max(h['inner_m']+2*h['wall_m'] for h in grids)
    gap=pitch+c.outer_m+2*max_grid_outer+2*c.end_clearance_m
    installed=rows*L+rows*gap
    blockage=[]
    for row in range(rows):
        blockage.append(sum(h['length_m']*(h['inner_m']+2*h['wall_m']) for h in grids if h['row']==row)/g['frontal_m2'])
    hydraulics=[]
    for temp in np.linspace(275.,530.,52):
        rho=water.value('D',temp);mu=water.value('V',temp);k=water.value('L',temp);cp=water.value('C',temp)
        longest=max(circuits,key=lambda x:x['path_m'])
        p=pipe(oneflow,rho,mu,k,cp,di,longest['path_m'])
        leg=p['drop']+(longest['legs']-1)*c.return_bend_K*rho*p['u']**2/2
        grid=max(pipe(h['flow_kg_s'],rho,mu,k,cp,h['inner_m'],h['length_m'])['drop'] for h in grids)*2
        trunk=max(pipe(h['flow_kg_s'],rho,mu,k,cp,h['inner_m'],h['length_m'])['drop'] for h in trunks)*2
        minor=c.manifold_K*rho*(c.manifold_speed_m_s*water.value('D',290)/rho)**2/2
        head=leg+grid+trunk+minor
        flow=len(circuits)*oneflow
        hydraulics.append(dict(temperature_K=temp,channel_Re=p['Re'],channel_velocity_m_s=p['u'],
            channel_drop_Pa=leg,grid_drop_Pa=grid,trunk_drop_Pa=trunk,minor_drop_Pa=minor,
            total_screen_drop_Pa=head,pump_W=flow*head/(rho*c.pump_efficiency)))
    counts={str(n):sum(x['legs']==n for x in circuits) for n in sorted(set(x['legs'] for x in circuits))}
    return dict(assumptions=asdict(c),row_count=rows,plate_pitch_m=pitch,axial_leg_m=L,
        bend_radius_m=bend,bend_radius_over_outer=bend/c.outer_m,target_legs_per_circuit=legs,
        circuit_count=len(circuits),circuits_per_row=row_counts,leg_count_histogram=counts,
        min_path_m=min(x['path_m'] for x in circuits),max_path_m=max(x['path_m'] for x in circuits),
        active_tube_length_m=active_length,return_length_m=total_length-active_length,
        total_tube_length_m=total_length,
        homogenized_active_length_m=g['wetted_m2']/2/c.spine_pitch_m,
        max_grid_outer_m=max_grid_outer,face_grid_count=2*len(grids),
        face_grid_total_length_m=2*sum(h['length_m'] for h in grids),
        perimeter_trunk_length_m=2*sum(h['length_m'] for h in trunks),
        max_trunk_outer_m=max(h['inner_m']+2*h['wall_m'] for h in trunks),
        max_single_face_grid_frontal_fraction=max(blockage),
        required_row_gap_m=gap,installed_rack_and_service_depth_m=installed,
        extra_depth_over_saved_m=installed-g['installed_rack_depth_m'],
        tube_metal_kg=metal_volume*c.density_kg_m3,
        manifold_metal_kg=manifold_metal*c.density_kg_m3,
        coolant_kg=(liquid_volume+manifold_liquid)*water.value('D',290),
        tube_liquid_m3=liquid_volume,manifold_liquid_m3=manifold_liquid,
        tube_outer_m3=liquid_volume+metal_volume,manifold_outer_m3=manifold_outer,
        contained_liquid_m3=liquid_volume+manifold_liquid,
        external_pipe_and_manifold_m3=liquid_volume+metal_volume+manifold_outer,
        flow_kg_s=len(circuits)*oneflow,hydraulics=hydraulics,
        circuit_endpoint_count=2*len(circuits),
        qualification='Local tube routing and conservative liquid hydraulics only. Finite thermal recovery, gas-side manifold losses, joints, balancing, fatigue and full collision-check remain required.')


def thermal_geometry(g,rad_area,channel,water,routed):
    """Map the counted network into the two-inventory thermal approximation.

    Tube/return metal and liquid are local; face grids, perimeter trunks and
    radiator are remote. Only axial legs contact the sheets. This distinction
    prevents U-turns from inventing extra solid contact area.
    """
    from .model import geometry
    base=geometry(g['mass_kg'],g['thickness_m'],g['wetted_m2'],rad_area,channel,water)
    c=routed['assumptions'];rho=water.value('D',channel.coolant_start_K)
    base.update(pipe_length_m=routed['active_tube_length_m'],
        parallel_paths=routed['circuit_count'],flow_kg_s=routed['flow_kg_s'],
        pipe_liquid_kg=routed['tube_liquid_m3']*rho,
        header_liquid_kg=routed['manifold_liquid_m3']*rho,
        header_volume_m3=routed['manifold_liquid_m3'],
        header_kg=routed['manifold_metal_kg'],tube_kg=routed['tube_metal_kg'],
        header_diameter_m=None,header_wall_m=None,
        tube_gas_displacement_m3=routed['tube_outer_m3'],
        header_external_volume_m3=routed['manifold_outer_m3'],
        contact_area_m2=c['outer_m']*routed['active_tube_length_m'],
        projected_tube_cover_fraction=c['outer_m']/c['spine_pitch_m'],
        routing=routed)
    base['coolant_kg']=base['pipe_liquid_kg']+base['header_liquid_kg']+base['rad_liquid_kg']
    return base
