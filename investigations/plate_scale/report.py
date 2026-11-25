"""Extract only named checkpoint evidence, never treat failed trials as payoff."""
import json,hashlib
from pathlib import Path
import numpy as np
from atmo_scoops.transient.io import read_result
from .run import SOURCE

def summarize(path,scale):
    r=read_result(path);h=r['hardware'];d=r['inputs']['design'];hist=r['history']
    pressure=np.array(hist['pressure_Pa']);flow=np.column_stack([hist['pump_kg_s'],hist['coast_kg_s']])
    drop=np.array(hist['rack_drop_Pa']);ratios=[]
    for i in range(5):
        active=flow[:,i]>.01*max(flow[:,i])
        ratios.append(float(np.max(drop[active,i]/pressure[active,i])))
    return dict(scale=scale,source=str(path),source_sha256=hashlib.sha256(Path(path).read_bytes()).hexdigest(),
        feasible=r['feasible'],payoff_days=r['operating_payoff_days'],dry_t=r['dry_kg']/1000,
        product_kg=r['net_liquid_kg'],rack_t=h['masses_kg']['racks']/1000,
        rack_physical_area_m2=sum(g['deployed_physical_m2'] for g in h['geometry']),
        rack_envelope_m3=sum(g['envelope_m3'] for g in h['geometry']),
        receiver_gas_m3=h['geometry'][4]['gas_m3'],reserve_gas_m3=h['gas_system']['usable_internal_m3'],
        perigee_km=d['perigee_km'],rack_depth_m=[g['rack_depth_m'] for g in h['geometry']],
        full_thickness_mm=[1000*v for v in d['plate_thickness_m']],clear_gap_mm=[1000*v for v in d['plate_gap_m']],
        rack_peak_K=np.max(hist['rack_K'],axis=0).tolist(),
        rack_drop_inlet_ratio_above_one_percent_flow=ratios,
        rack_friction_MJ=[r['ledger'][f'rack_loss_{i}_MJ'][-1] for i in range(5)],
        compressor_shaft_MJ=r['ledger']['shaft_MJ'][-1],coast_electric_MJ=r['ledger']['plant_MJ'][-1],
        mass_breakdown_t={k:v/1000 for k,v in h['masses_kg'].items()},closure=r['closure'])

def main():
    rows=[summarize(SOURCE,1)]
    for n in (2,4):rows.append(summarize(f'results/transient/plate_scale/{n}/optimization/replay.json.gz',n))
    Path('investigations/plate_scale/results.json').write_text(json.dumps(rows,indent=2)+'\n')
    for r in rows:print({k:r[k] for k in ('scale','feasible','payoff_days','dry_t','rack_t','product_kg','rack_envelope_m3','perigee_km','rack_drop_inlet_ratio_above_one_percent_flow')})

if __name__=='__main__':main()
