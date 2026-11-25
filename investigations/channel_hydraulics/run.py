"""Replay saved flow demands through a compressible slit screen, without ODE."""
import json
from pathlib import Path
import numpy as np
from atmo_scoops.transient.io import read_result
from atmo_scoops.transient.porous import viscosity
from atmo_scoops.transient.thermo import properties
from investigations.channel_hydraulics.model import coefficients,suction_for_displacement,suction_for_flow,applicability
from investigations.channel_hydraulics.thermal import mean_nusselt

SOURCE='results/transient/coupled_sizing/pressure1025/replay.json.gz'

def analyze(r):
    h=r['history'];t=np.array(r['time_s']);p=np.array(h['pressure_Pa']);T=np.array(h['gas_K'])
    flows=np.column_stack([h['pump_kg_s'],h['coast_kg_s']]);th=properties();out=[]
    for i,g in enumerate(r['hardware']['geometry']):
        f=flows[:,i];peak=int(np.argmax(f));active=f>0.1*f[peak]
        Q_equivalent=[];rows=[]
        for j in range(len(t)):
            if f[j]<=1e-10 or p[j,i]<=1e-8:Q_equivalent.append(1.);continue
            y=np.asarray(r['gas_species_kg'][j][i]);y=y/y.sum()
            cp,R=th.at(T[j,i],y)[1:];mu=viscosity(T[j,i]);ao=g['frontal_m2']*g['porosity']
            c1,c2=coefficients(ao,g['gap_m'],g['rack_depth_m'],mu,R,T[j,i],(g['row_count']-1)*g['restart_loss_K'])
            rho=p[j,i]/(R*T[j,i]);q=f[j]/rho
            intersection=suction_for_displacement(p[j,i],q,R,T[j,i],c1,c2)
            ratio=intersection['mass_kg_s']/f[j];Q_equivalent.append(ratio)
            required=suction_for_flow(p[j,i],f[j],c1,c2)
            valid=applicability(intersection['suction_Pa'],intersection['mass_kg_s'],ao,g['gap_m'],g['rack_depth_m'],g['row_count'],mu,R,T[j,i],cp/(cp-R))
            rows.append(dict(j=j,time_s=float(t[j]),demand_kg_s=float(f[j]),inlet_Pa=float(p[j,i]),old_drop_ratio=float(h['rack_drop_Pa'][j][i]/p[j,i]),
                same_Q_flow_ratio=ratio,suction_for_same_demand_Pa=required,
                required_Q_multiplier=None if required is None else float(p[j,i]/required),**intersection,**valid))
        weights=np.asarray(Q_equivalent)
        substantial=[z for z in rows if active[z['j']]]
        peakrow=next(z for z in rows if z['j']==peak)
        # Use the original flow and physical gap to isolate thermal geometry.
        Re=float(h['rack_Re'][peak][i]);xi=2*g['rack_depth_m']/(.71*Re*g['gap_m'])
        thermal=dict(xi=xi,physical_gap_m=g['gap_m'],credited_thermal_gap_m=g['thermal_gap_m'],
            aligned_mean_Nu=mean_nusselt(xi),perfect_remix_mean_Nu=mean_nusselt(xi,rows=g['row_count']),
            credited_equivalent_Nu=7.54*g['gap_m']/g['thermal_gap_m'],
            assumptions='Constant properties, isothermal walls; continuum benchmark only; mixing and rarefaction are not solved')
        out.append(dict(stage=i+1,peak=peakrow,thermal=thermal,
            weighted_same_Q_flow_ratio=float(np.trapezoid(f*weights,t)/np.trapezoid(f,t)),
            substantial_no_slit_solution_samples=sum(z['suction_for_same_demand_Pa'] is None for z in substantial),
            substantial_samples=len(substantial),valid_samples=sum(z['valid_screen'] for z in substantial),
            developed_core_samples=sum(z['developed_core'] for z in substantial),
            history=rows))
    return dict(source=SOURCE,scope='Frozen demands and states; fixed-displacement algebraic screen, not a new captured batch or a compressor map',stages=out)

def main():
    r=analyze(read_result(SOURCE));path=Path('results/transient/channel_hydraulics');path.mkdir(parents=True,exist_ok=True)
    compact=dict(r,stages=[{k:v for k,v in s.items() if k!='history'} for s in r['stages']])
    (path/'screen.json').write_text(json.dumps(compact,indent=2)+'\n')
    for z in r['stages']:print(json.dumps({k:v for k,v in z.items() if k!='history'}))
if __name__=='__main__':main()
