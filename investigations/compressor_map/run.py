"""Saved-state compressor geometry and low-Re screening, no new cycle."""
import json,hashlib
from pathlib import Path
from dataclasses import replace
import numpy as np
from atmo_scoops.transient.io import read_result
from atmo_scoops.compressor import RealAir,Compressor
from .screen import family,blade_skin_screen

SOURCE=Path('results/transient/blade_count/restored/cycle.json.gz')
def main():
    r=read_result(SOURCE);h=r['history'];d=r['inputs']['design'];t=np.asarray(r['time_s']);air=RealAir();out=[]
    mass=np.asarray(r['gas_species_kg']).sum(axis=2);T=np.asarray(h['gas_K']);p=np.asarray(h['pressure_Pa']);flow=np.asarray(h['pump_kg_s'])
    for i,bank in enumerate(r['hardware']['banks']):
        k=int(np.argmax(flow[:,i]));state=air.state(float(p[k,i]),float(T[k,i]));state.update(T_K=float(T[k,i]),R_J_kg_K=state['cp_J_kg_K']-air.fluid.cvmass())
        variants=family(bank['design_suction_m3_s'],bank['design_head_J_kg'],bank['design_electric_W'],state)
        for v in variants:
            b=v['bank'];ca=float(flow[k,i]/state['rho_kg_m3']/b['annulus_m2'])
            spec=replace(Compressor(),module_diameter_m=v['module_cap_m'],tip_speed_m_s=350.,axial_velocity_m_s=ca)
            v['skin_at_saved_peak_flow']=blade_skin_screen(b,state,spec)
            v['actual_face_velocity_m_s_at_peak']=ca
        out.append(dict(bank=i+1,time_peak_s=float(t[k]),flow_kg_s=float(flow[k,i]),
            inlet_state=state,outlet_Pa=float(p[k,i+1]),
            saved_compression_GJ=float(np.trapezoid(np.asarray(h['stage_compression_base_MW'])[:,i],t)/1000),
            variants=variants))
    result=dict(source=str(SOURCE),source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),banks=out,
        meaning='Geometry/mass and attached-blade loss comparisons at saved own-bank peak flow. Nominal rotor speed, not a replayed off-design or surge map; no payoff adjustment.')
    Path('investigations/compressor_map/results.json').write_text(json.dumps(result,indent=2)+'\n')
    for b in out:
        print('bank',b['bank'],'Pin',b['inlet_state']['p_Pa'],'Tin',b['inlet_state']['T_K'],'flow',b['flow_kg_s'])
        print([(v['module_cap_m'],round(v['bank']['total_kg']/1000,1),round(v['skin_at_saved_peak_flow']['Re_rotor_chord']),round(v['skin_at_saved_peak_flow']['attached_skin_efficiency_ratio'],3)) for v in b['variants']])

if __name__=='__main__':main()
