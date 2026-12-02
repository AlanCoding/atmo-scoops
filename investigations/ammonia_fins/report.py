"""Compact report and physical-history figure from the accepted full trajectory."""
import argparse,json,math,os
from pathlib import Path
os.environ.setdefault("MPLCONFIGDIR",str(Path(".local-artifacts/mpl-cache").resolve()))
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from atmo_scoops.transient.io import read_result
from atmo_scoops.transient.ammonia_fins import FinLoop
from .run import HERE,build
from .search import configuration
from .layout import check


def main():
    p=argparse.ArgumentParser();p.add_argument('--name',default='restore_balanced_tight10');a=p.parse_args()
    compact=json.loads((HERE/'cycles'/f'{a.name}.json').read_text());r=read_result(f'.local-artifacts/ammonia_fins/{a.name}.json.gz')
    alloc=configuration();cfg,h,cool=build(compact['x'],FinLoop(**alloc['spec']),allocation=alloc['allocation'],nodes=compact['nodes'])
    layout=check(cfg,h);(HERE/'layout.json').write_text(json.dumps(layout,indent=2)+'\n')
    t=np.array(r['time_s']);v=r['history'];fig,axes=plt.subplots(3,1,figsize=(10,9),sharex=True)
    colors=['#c35316','#1b659e','#189575','#8a529b']
    for j,color in enumerate(colors):
        axes[0].plot(t/60,np.array(v['rack_K'])[:,j+1],color=color,label=f'Bank {j+2} mean')
        axes[0].plot(t/60,np.array(v['cooling_solid_peak_K'])[:,j],color=color,ls='--',alpha=.7)
        axes[1].plot(t/60,np.array(v['cooling_local_K'])[:,j],color=color,label=f'Bank {j+2} local')
        axes[1].plot(t/60,np.array(v['cooling_remote_K'])[:,j],color=color,ls=':',alpha=.9)
    axes[0].set_ylabel('Aluminum temperature (K)');axes[0].legend(ncol=2,fontsize=9)
    axes[0].set_title('Fin temperature: mean (solid line), hottest cell (dashed)')
    axes[1].axhline(350,color='#c33',lw=1,label='Liquid/wall limit')
    axes[1].set_ylabel('Ammonia temperature (K)');axes[1].set_title('Coolant: tube bank (solid line), remote loop (dotted)')
    axes[2].plot(t/60,v['cooling_radiation_MW'],label='Ammonia radiator rejection',color='#157493')
    axes[2].plot(t/60,np.array(v['cooling_power_MW']),label='Pump electricity',color='#b95521')
    axes[2].set_ylabel('Power (MW)');axes[2].set_xlabel('Minutes from perigee');axes[2].legend()
    for ax in axes:ax.grid(alpha=.2);ax.axvline(0,lw=.7,color='#777')
    fig.suptitle('Four downstream banks — one integrated orbit',fontsize=14);fig.tight_layout();fig.savefig(HERE/'recovery.png',dpi=135);fig.savefig(HERE/'recovery.svg');plt.close(fig)
    svg=HERE/'recovery.svg'
    svg.write_text('\n'.join(line.rstrip() for line in svg.read_text().splitlines())+'\n')
    rows=[]
    from atmo_scoops.transient.obstacles import screen
    for j,z in enumerate(cool.shapes):
        i=j+1;flows=np.array(v['pump_kg_s'])[:,i] if i<4 else np.array(v['coast_kg_s']);k=int(np.argmax(flows));T=(v['gas_K'][k][i]+v['rack_K'][k][i])/2;p=v['pressure_Pa'][k][i]
        mu=1.716e-5*(T/273.15)**1.5*(273.15+110.4)/(T+110.4)
        drag=screen(flows[k],p,T,p/(287*T),h['geometry'][i]['crossflow_obstruction'],mu)
        drag['drop_over_p']=drag['drop_Pa']/p
        rows.append(dict(bank=j+2,gas_tube_drag_at_peak_flow=drag,liquid_h_head_pump_Re_at_320K=list(cool.hydraulics(j,320.)),metal_kg=z['metal_kg'],thickness_mm=z['thickness_m']*1000,pitch_mm=z['pitch_m']*1000,depth_m=z['depth_m'],tube_length_m=z['tube_length_m'],flow_kg_s=z['flow_kg_s'],inventory_kg=z['inventory_kg'],radiator_m2=z['radiator_m2'],hardware_kg=z['dry_hardware_kg'],pump_kW=z['pump_rating_W']/1000,metal_initial_K=cfg['design']['rack_initial_K'][j+1],metal_final_K=v['rack_K'][-1][j+1],metal_peak_K=compact['spatial_peak_K'][j],coolant_peak_K=max(compact['local_peak_K'][j],compact['remote_peak_K'][j]),wall_peak_K=compact['wall_peak_K'][j],drift=compact['cooling_assessment']['drift'][j]))
    baseline=json.load(open('investigations/packing_9m/cycles/deployment_tight.json'))
    report=dict(source=a.name,accepted=compact['feasible'],payoff_days=compact['operating_payoff_days'],dry_kg=compact['dry_kg'],net_kg=compact['net_liquid_kg'],capture_fraction=compact['capture_fraction'],banks=rows,masses_kg=h['masses_kg'],comparison_baseline_days=baseline['operating_payoff_days'],margins=compact['margins'],audits=compact['audits'],orbit=dict(perigee_km=cfg['design']['perigee_km'],apogee_km=cfg['design']['apogee_km'],period_s=h['orbit'].period,length_m=h['length_m']),hardware=dict(radiator_m2=cool.rad_area,unfold_s=cool.motion,inventory_kg=sum(z['inventory_kg'] for z in cool.shapes)),layout=layout)
    (HERE/'report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))

if __name__=='__main__':main()
