"""Export compact, auditable Blender dimensions using the repository venv."""
import hashlib
import json
from pathlib import Path

from atmo_scoops.transient.inputs import read_config
from atmo_scoops.transient.hardware import compile_hardware
from atmo_scoops.transient.ammonia_fins import AmmoniaFins, FinLoop

ROOT=Path(__file__).resolve().parents[2]


def main():
    source=ROOT/'investigations/storage_v1_0_3/coupled_comparison.json'
    r=json.loads(source.read_text());req=r['candidate_request'];cfg=req['inputs']
    cooling=AmmoniaFins(FinLoop(**req['loop']),nodes=req['nodes'])
    hw=cooling.prepare(*read_config(cfg),compile_hardware(*read_config(cfg)))
    trade=json.loads((ROOT/'investigations/storage_v1_0_3/pressure_trade.json').read_text())
    bank=next(z['thirty_rails'] for z in trade['rows'] if z['full_pressure_bar']==40)
    layout=json.loads((ROOT/'investigations/storage_v1_0_3/shared_layout.json').read_text())
    stages=[]
    for s,b,g in zip(hw['stage_packing']['stages'],hw['banks'],hw['geometry']):
        stages.append(dict(**s,modules=b['modules'],module_diameter_m=b['module_diameter_m'],
            material=cfg['design']['materials'][s['stage']-1],
            plate_thickness_m=g['thickness_m'],plate_gap_m=g['gap_m']))
    out=dict(units='metres',status='Provisional 40-bar layout; not a new integrated numerical release',
        source_sha256=hashlib.sha256(source.read_bytes()).hexdigest(),
        hull=dict(length_m=540.,diameter_m=9.,bore_m=cfg['design']['bore_m']),
        stages=stages,receiver=layout['receiver'],bank=bank,
        collection_duct=hw['stage_packing']['coast_machinery_bay'],
        ammonia_geometry={k:req['loop'][k] for k in ['reach_m','tube_outer_m','tube_inner_m','rows']},
        packages_m3=layout['packing']['packages_m3'],
        solar_area_m2=cfg['design']['solar_area_m2'],solar_root_x_m=hw['stage_packing']['receiver_start_m'],
        solar_inner_y_m=r['candidate_packing']['solar_inner_edge_m'],
        radiator=r['candidate_packing']['shared_rectangle'],
        sic_physical_m2=hw['geometry'][0]['deployed_physical_m2'],
        visual_assumptions=['Compressed-gas layout is provisional; 40 bar / 30 rails chosen for illustration.',
            'Equipment boxes are stowed envelopes, not fabricated machine details.',
            'Rotor fronts and coolant fins are simplified; the module counts and stage extents come from the saved hardware.',
            'SiC deployment is an area-equivalent sheet field; extraction/retraction mechanism is not qualified.',
            'Solar and radiator areas are inherited numerical-reference allowances, not resized shared-gas hardware.',
            'Deployment booms, feed piping, nozzles and aft stabilizers are illustrative, not mass/stability-qualified.',
            'All principal lengths/diameters and deployed areas use the same metre scale.'])
    (Path(__file__).parent/'scene_inputs.json').write_text(json.dumps(out,indent=2)+'\n')
    print('Exported geometry and source provenance to illustration/v1_0_3/scene_inputs.json')


if __name__=='__main__':main()
