"""Prescribed-heat fixed-store screening, without an invented coupled payoff."""
import argparse,json,hashlib,time
from dataclasses import replace
from pathlib import Path
import numpy as np
from atmo_scoops.transient.io import read_result
from atmo_scoops.chambers.materials import material
from .model import Channel,Water,simulate
SOURCE=Path('results/transient/blade_count/restored/cycle.json.gz')

def main():
    p=argparse.ArgumentParser();p.add_argument('--pitch',type=float,default=.5);p.add_argument('--area-scale',type=float,default=1.);p.add_argument('--nodes',type=int,default=30);p.add_argument('--signed',action='store_true');p.add_argument('--output-root',type=Path,default=Path('results/transient/fixed_stores/conservative_film'));a=p.parse_args()
    out=a.output_root/f"pitch_{a.pitch:g}_area_{a.area_scale:g}_n{a.nodes}_{'signed' if a.signed else 'positive'}"
    out.mkdir(parents=True,exist_ok=True)
    if (out/'summary.json').exists():raise FileExistsError('Preserve completed study; choose new parameters')
    source=read_result(SOURCE);t=np.asarray(source['time_s']);q=np.array(source['history']['heat_MW'])*1e6;d=source['inputs']['design'];al=material('aluminum');water=Water(5e6)
    if not a.signed:q=np.maximum(q,0.)
    c=replace(Channel(),pitch_m=a.pitch);rows=[];start=time.monotonic()
    for i in range(1,5):
        g=source['hardware']['geometry'][i]
        # Equal fixed radiator areas in the first comparison; area is an explicit design input.
        area=2500*a.area_scale
        r=simulate(t,q[:,i],mass=g['mass_kg'],thickness=g['thickness_m'],area=g['wetted_m2'],
            initial_K=d['rack_initial_K'][i],rad_area=area,channel=c,nodes=a.nodes,water=water)
        peak=r['peak_solid_K'];alpha=al.conductivity/(al.density*al.cp(peak))
        r.update(rack=i+1,half_thickness_diffusion_s=(g['thickness_m']/2)**2/alpha,
            half_channel_pitch_diffusion_s=(c.pitch_m/2)**2/alpha,
            old_peak_K=float(np.max(np.array(source['history']['rack_K'])[:,i])),
            old_final_K=source['history']['rack_K'][-1][i],
            old_rack_envelope_m3=g['envelope_m3'],tube_gas_displacement_fraction=r['geometry']['tube_gas_displacement_m3']/g['gas_m3'])
        rows.append(r)
        print(json.dumps({k:r[k] for k in ('rack','peak_solid_K','final_solid_max_K','added_dry_kg','added_working_kg','energy_residual_MJ','peak_pump_W')}),flush=True)
    compact=[]
    for r in rows:
        time_s=r.pop('time_s');h=r.pop('history');np.savez_compressed(out/f"rack_{r['rack']}.npz",time_s=time_s,**{k:[x[k] for x in h] for k in h[0]});compact.append(r)
    report=dict(source=str(SOURCE),source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        inputs=dict(pitch_m=a.pitch,area_scale=a.area_scale,nodes=a.nodes,heat_boundary='signed_saved' if a.signed else 'positive_saved_heat_only'),rows=compact,seconds=time.monotonic()-start,
        physical_cycle_changed=False,operating_payoff_days=None,
        interpretation='Same prescribed gas-to-solid heat history, not same gas response. Channel/support/loop masses and finite recovery retained; gas hydraulic penalties and packaging remain unvalidated. No active design release or payoff credit.')
    (out/'summary.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':main()
