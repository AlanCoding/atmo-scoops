import json,math
from pathlib import Path
from investigations.fixed_stores.trunk_packing import rings


def test_two_radial_tracks_avoid_ring_collisions_but_do_not_qualify_the_package():
    request=json.loads(Path('investigations/fixed_stores/trunk_packing_input.json').read_text())
    saved=json.loads(Path('investigations/fixed_stores/trunk_packing_results.json').read_text())
    for inputs,row in zip(request['racks'],saved['racks']):
        result=rings(inputs['geometry'],inputs['route'],request['outer_radius_m'])
        assert result=={k:v for k,v in row.items() if k!='rack'}
        assert result['annular_rings_fit'] and result['ring_count']==8
        assert result['minimum_ring_surface_clearance_m']>=result['clearance_m']
        assert result['outside_bore_margin_m']>=.003999
        assert result['extra_circumference_m']>0 and result['added_max_diameter_metal_kg']>0
        assert not result['full_package_validated'] and result['axial_overhang_each_end_m']>0
        # Putting every ring on the same radius produces actual overlap between
        # adjacent return/supply planes, not merely a small nominal row gap.
        circles=result['rings']
        assert min(abs(a['center_x_m']-b['center_x_m'])-a['tube_outer_radius_m']-b['tube_outer_radius_m']
                   for i,a in enumerate(circles) for b in circles[i+1:])<0
