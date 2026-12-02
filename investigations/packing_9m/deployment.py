"""Endpoint geometry and conservative carrier travel; not deployment dynamics."""
import math


def endpoints(cfg,h,boxes):
    d=cfg['design'];c=cfg['capabilities'];p=h['stage_packing']
    side=math.sqrt(d['solar_area_m2']);root=p['receiver_start_m'];gap=10.;carrier_r=6.
    solar=[b for b in boxes if b['component']=='solar'];rad=[b for b in boxes if b['component']=='warm_radiator']
    def route(b,x,y):
        sign=1 if y>0 else -1;target=0 if sign>0 else math.pi
        da=abs(math.atan2(math.sin(b['angle_rad']-target),math.cos(b['angle_rad']-target)))
        r=math.hypot(*b['center_m'][1:])
        return (carrier_r-r)+abs(b['center_m'][0]-x)+carrier_r*da+abs(y)-carrier_r
    solar_travel=[]
    wing_widths=[sum(b['deployed_area_m2'] for b in solar[offset::2])/side for offset in (0,1)]
    for offset,sign in ((0,1),(1,-1)):
        group=solar[offset::2];area=sum(b['deployed_area_m2'] for b in group);cumulative=0.
        for b in group:
            x=root+side*(cumulative+b['deployed_area_m2']/2)/area
            solar_travel.append(route(b,x,sign*gap));cumulative+=b['deployed_area_m2']
    # Two square radiator halves outside the solar-wing footprint; model allows
    # sqrt(total area) for their unfolding, longer than either half's side.
    rs=math.sqrt(d['warm_radiator_m2']/2)
    y=gap+max(wing_widths)+15+rs/2
    rad_travel=[route(b,root+rs/2,(-1 if i%2 else 1)*y) for i,b in enumerate(rad)]
    solar_allow=side*c['solar_clearance_lengths'];rad_allow=d['radiator_clearance_m']
    if max(solar_travel)>solar_allow:raise ValueError('Solar carriers exceed paid clearance distance')
    if max(rad_travel)>rad_allow:raise ValueError('Radiator carriers exceed paid clearance distance')
    return dict(solar_square_side_m=side,solar_wing_axial_span_m=[root,root+side],
        solar_wing_transverse_widths_m=wing_widths,radiator_half_side_m=rs,
        solar_max_carrier_travel_m=max(solar_travel),solar_paid_clearance_m=solar_allow,
        radiator_max_carrier_travel_m=max(rad_travel),radiator_paid_clearance_m=rad_allow,
        solar_one_way_s=h['array_motion_s'],radiator_one_way_s=h['radiator_motion_s'],
        solar_unobstructed_projection_fraction=1.,
        endpoint_assumptions='Zero-thickness coplanar panels, Sun normal to plane; hull and panels have disjoint projected regions. Supports and other deployed equipment are excluded.',
        route_assumptions='Radial extraction to 6 m, axial carriage, circumferential carriage, outboard translation, then unfold. Parallel independently routed carriers; deployment collisions, drive forces and support mass are not certified.')
