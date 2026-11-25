"""Rectangular packages in a cylindrical annulus and radial extraction paths.

All coordinates are metres; x points mouth-to-tail, y/z span the bore. This is
an explicit envelope construction, not internal equipment or support design.
"""
import math
import numpy as np


def corners(box):
    x, y, z = box['center_m']
    a, b, c = np.array(box['size_m']) / 2
    angle = box['angle_rad']
    radial = np.array([math.cos(angle), math.sin(angle)])
    tangent = np.array([-math.sin(angle), math.cos(angle)])
    yz = np.array([y, z])
    return np.array([[x + sx*a, *(yz + sy*b*radial + sz*c*tangent)]
                     for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)])


def overlap(a, b, tolerance=1e-9):
    """Exact separating-axis test for x-aligned, independently rotated boxes."""
    ac, bc = np.array(a['center_m']), np.array(b['center_m'])
    if abs(ac[0]-bc[0]) >= (a['size_m'][0]+b['size_m'][0])/2-tolerance:
        return False
    pa, pb = corners(a)[:, 1:], corners(b)[:, 1:]
    for box in (a, b):
        angle = box['angle_rad']
        for axis in ([math.cos(angle), math.sin(angle)], [-math.sin(angle), math.cos(angle)]):
            u, v = pa @ axis, pb @ axis
            if min(u.max(), v.max())-max(u.min(), v.min()) <= tolerance:
                return False
    return True


def radial_bounds(box):
    # Construction has positive radial center and symmetric tangential extent.
    r = math.hypot(*box['center_m'][1:])
    half_r, half_t = np.array(box['size_m'][1:]) / 2
    return r-half_r, math.hypot(r+half_r, half_t)


def allocate(packages, *, start, end, inner_radius, outer_radius,
             radial_center=14.05, radial_size=1.65, tangent_size=1.65,
             axial_pitch=5., axial_size=4.95, around=50):
    """Allocate declared envelope volumes, rounding slots up without adding mass."""
    columns = math.floor((end-start-axial_size)/axial_pitch)+1
    if columns <= 0:
        raise ValueError('No package length available')
    maximum = columns*around
    capacity = axial_size*radial_size*tangent_size
    boxes = []
    occupied = np.zeros((columns,around),dtype=bool)
    for item in packages:
        if item['volume_m3'] <= 0 or item['mass_kg'] < 0:
            raise ValueError('Invalid package quantity')
        remaining = item['volume_m3']
        while remaining > 1e-8:
            dimensions=item.get('dimensions_m')
            if dimensions:
                length,radial_width,tangent_width=dimensions
                if radial_width>radial_size or tangent_width>tangent_size:
                    raise ValueError('Indivisible module exceeds cell width')
                if not math.isclose(np.prod(dimensions),remaining,rel_tol=1e-9):
                    raise ValueError('Module dimensions disagree with volume')
                amount=remaining
            else:
                amount=min(remaining,capacity)
                radial_width,tangent_width=radial_size,tangent_size
                length=amount/(radial_size*tangent_size)
            span=math.ceil((length+axial_pitch-axial_size)/axial_pitch-1e-12)
            candidates=[(j,k) for j in range(columns-span+1) for k in range(around)
                        if not occupied[j:j+span,k].any()]
            if not candidates:
                raise ValueError('Discrete package cells exceed available barrel')
            row,column=candidates[0];slot=row*around+column
            occupied[row:row+span,column]=True
            angle = 2*math.pi*column/around
            x0 = start + row*axial_pitch
            box = dict(id=f"{item['name']}_{slot}", component=item['name'],
                       slot=slot, axial_row=slot//around,
                       center_m=[x0+length/2, radial_center*math.cos(angle), radial_center*math.sin(angle)],
                       size_m=[length, radial_width, tangent_width], angle_rad=angle,
                       volume_m3=amount, mass_kg=item['mass_kg']*amount/item['volume_m3'],
                       deployed_area_m2=item.get('deployed_area_m2', 0.)*amount/item['volume_m3'],
                       meaning='Allocated package envelope, not a selected manufactured module')
            lo, hi = radial_bounds(box)
            if lo < inner_radius or hi > outer_radius:
                raise ValueError('Package intersects tank or hull')
            boxes.append(box)
            remaining -= amount
    return boxes, dict(available_slots=maximum,used_slots=int(occupied.sum()),axial_rows=columns,
                       full_slot_m3=capacity,radial_center_m=radial_center,
                       axial_pitch_m=axial_pitch,around=around)


def collision_report(boxes):
    """Check every relevant pair; x-separated pairs are provably disjoint."""
    collisions = []
    checked = 0
    ordered=sorted(boxes,key=lambda b:b['center_m'][0]-b['size_m'][0]/2)
    for i,a in enumerate(ordered):
        tail=a['center_m'][0]+a['size_m'][0]/2
        for b in ordered[i+1:]:
            if b['center_m'][0]-b['size_m'][0]/2>=tail-1e-9:break
            checked+=1
            if overlap(a,b):collisions.append([a['id'],b['id']])
    return dict(pair_checks=checked,collisions=collisions)


def extraction_wedge(box):
    """Fixed radial translation stays within this angular sector at every time.

    As radius increases, the angular footprint decreases. Disjoint stowed
    sectors therefore prove nonintersection for arbitrary asynchronous outward
    translation, without sparse time samples that might miss a collision.
    """
    r = math.hypot(*box['center_m'][1:])
    half_angle = math.atan2(box['size_m'][2]/2,r-box['size_m'][1]/2)
    return box['angle_rad']-half_angle, box['angle_rad']+half_angle


def union_length(intervals):
    total, stop = 0., -math.inf
    for a, b in sorted((min(a,b),max(a,b)) for a,b in intervals):
        if b > stop:
            total += b-max(a,stop)
            stop = b
    return total


def solar_projection(boxes, sun_angle=0., root_radius=16.):
    """Exact projected union for zero-thickness radial fan sheets.

    Sun lies in yz; sheet spans x and radial direction. Union of projected
    rectangles accounts for mutual shadowing, optimistically allowing either
    face to convert light. Supports/hull shadowing can only reduce this result.
    """
    panels = []
    ideal = unshadowed = 0.
    for b in boxes:
        if b['component'] != 'solar':
            continue
        area = b['deployed_area_m2']
        width = b['size_m'][0]
        length = area/width
        projection = math.sin(b['angle_rad']-sun_angle)
        x = b['center_m'][0]
        interval = sorted([root_radius*projection,(root_radius+length)*projection])
        panels.append((x-width/2,x+width/2,*interval))
        ideal += area
        unshadowed += area*abs(projection)
    edges = sorted(set(x for p in panels for x in p[:2]))
    silhouette = 0.
    for a,b in zip(edges,edges[1:]):
        mid = (a+b)/2
        silhouette += (b-a)*union_length([(p[2],p[3]) for p in panels if p[0]<mid<p[1]])
    return dict(physical_area_m2=ideal,unshadowed_projected_m2=unshadowed,
                illuminated_projection_m2=silhouette,projection_fraction=silhouette/ideal,
                unshadowed_fraction=unshadowed/ideal)


def box_inertia(box):
    """Uniform-envelope inertia about its centroid, in spacecraft axes."""
    a,b,c = box['size_m'];m=box['mass_kg'];angle=box['angle_rad']
    local = np.diag([m*(b*b+c*c)/12,m*(a*a+c*c)/12,m*(a*a+b*b)/12])
    rot = np.array([[1,0,0],[0,math.cos(angle),-math.sin(angle)],[0,math.sin(angle),math.cos(angle)]])
    return rot@local@rot.T
