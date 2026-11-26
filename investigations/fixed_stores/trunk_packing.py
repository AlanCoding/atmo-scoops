"""Analytic torus-to-torus clearance for an alternative two-track perimeter route.

This does not qualify stems, penetrations or the surrounding equipment package.
No displacement or mass saving is fed to the numerical craft model.
"""
import itertools,json,math
from pathlib import Path
from investigations.model_evidence.archive import digest
from atmo_scoops.transient.io import read_result
from .manifold_gas import SOURCE,HERE


def rings(g,route,outer_radius,clearance=.004):
    D=route['max_trunk_outer_m'];R=math.sqrt(g['frontal_m2']/math.pi)
    gap=route['required_row_gap_m'];L=route['axial_leg_m'];n=route['row_count']
    radii=(R+D/2+clearance,R+1.5*D+2*clearance)
    items=[]
    for row in range(n):
        for name,radius,x in (('supply',radii[0],row*(L+gap)+gap/4),
                              ('return',radii[1],(row+1)*(L+gap)-gap/4)):
            items.append(dict(row=row+1,service=name,center_x_m=x,center_radius_m=radius,tube_outer_radius_m=D/2))
    separations=[math.hypot(a['center_x_m']-b['center_x_m'],a['center_radius_m']-b['center_radius_m'])-D
                 for a,b in itertools.combinations(items,2)]
    extent=max(radii)+D/2+clearance
    extra=2*math.pi*n*(sum(radii)-2*R)
    a=route['assumptions'];inner=D*(a['allowable_Pa']-a['pressure_rating_Pa'])/a['allowable_Pa']
    if (D-inner)/2<a['manifold_wall_floor_m']:raise ValueError('Thin-wall inversion not applicable')
    return dict(bore_radius_m=R,outer_radius_m=outer_radius,clearance_m=clearance,ring_count=len(items),rings=items,
        minimum_ring_surface_clearance_m=min(separations),required_outer_radius_m=extent,
        outside_bore_margin_m=min(radii)-D/2-R,outer_shell_margin_m=outer_radius-extent,
        axial_overhang_each_end_m=max(0,D/2-gap/4),extra_circumference_m=extra,
        added_max_diameter_metal_kg=extra*math.pi*(D*D-inner*inner)/4*a['density_kg_m3'],
        added_max_diameter_liquid_m3=extra*math.pi*inner*inner/4,
        annular_rings_fit=bool(min(separations)>=clearance and extent<outer_radius),
        full_package_validated=False,
        limitation='Two radial tracks only. Stems, pressure-wall penetrations, axial end overlap and other equipment collisions unresolved; quantities are uncredited proposals.')


def main():
    target=HERE/'trunk_packing_results.json';source=HERE/'trunk_packing_input.json'
    if target.exists():raise FileExistsError('Preserve route screen')
    if source.exists():request=json.loads(source.read_text())
    else:
        r=read_result(SOURCE);cfg=r['inputs']['design']
        request=dict(source=str(SOURCE),source_sha256=digest(SOURCE),
            outer_radius_m=cfg['bore_m']/2+cfg['clearance_m'],
            racks=[dict(geometry=g,route=s['routing']) for g,s in zip(r['hardware']['geometry'][1:],r['cooling']['description']['hardware']['geometry'])])
        source.write_text(json.dumps(request,indent=2)+'\n')
    rows=[dict(rack=i+2,**rings(x['geometry'],x['route'],request['outer_radius_m'])) for i,x in enumerate(request['racks'])]
    target.write_text(json.dumps(dict(source_sha256=digest(source),racks=rows,credited=False),indent=2)+'\n')
    print(json.dumps([{k:v for k,v in row.items() if k!='rings'} for row in rows],indent=2))


if __name__=='__main__':main()
