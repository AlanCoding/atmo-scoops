import json,hashlib
from pathlib import Path
import numpy as np
from .accumulator import screen
from .model import ideal_isothermal_channel_limit
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path('results/transient/fixed_stores/conservative_film');HERE=Path('investigations/fixed_stores')
def main():
    cases={}
    for pitch,area,n in ((.25,1,30),(.5,1,30),(1,1,30),(.5,.5,30),(.5,2,30),(.5,1,60)):
        name=f'pitch_{pitch:g}_area_{area:g}_n{n}_positive';r=json.loads((ROOT/name/'summary.json').read_text());rows=r['rows']
        acc=[screen(row,np.load(ROOT/name/f"rack_{row['rack']}.npz")) for row in rows]
        cases[name]=dict(expansion_accumulators=acc,accumulator_lower_bound_t=sum(x['spherical_lower_bound_vessel_kg'] for x in acc)/1000,
            final_max_K=[x['final_solid_max_K'] for x in rows],peak_K=[x['peak_solid_K'] for x in rows],
            added_dry_t=sum(x['added_dry_kg'] for x in rows)/1000,working_liquid_t=sum(x['added_working_kg'] for x in rows)/1000,
            pump_MJ=sum(x['pump_MJ'] for x in rows),positive_gas_GJ=sum(x['gas_heat_MJ'] for x in rows)/1000,
            max_energy_residual_MJ=max(x['energy_residual_MJ'] for x in rows),
            all_phase_and_property_screens=all(x['property_domain_passed'] and x['boiling_margin_K']>0 and x['freezing_margin_K']>0 for x in rows),
            max_loop_delta_K=max(x['max_loop_delta_K'] for x in rows),
            gas_displacement_m3=sum(x['geometry']['tube_gas_displacement_m3'] for x in rows),
            external_header_volume_m3=sum(x['geometry']['header_external_volume_m3'] for x in rows),
            radiator_physical_m2=sum(x['geometry']['radiator_m2'] for x in rows))
    base='pitch_0.5_area_1_n30_positive';fine='pitch_0.5_area_1_n60_positive'
    report=dict(cases=cases,grid_final_max_difference_K=(np.array(cases[fine]['final_max_K'])-cases[base]['final_max_K']).tolist(),
        code_sha256={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(HERE.glob('*.py'))},
        ideal_1m_pitch_4500s=ideal_isothermal_channel_limit(490,290,1,4500,5.6e-5),
        comparison='Identical positive gas heat forcing; negative saved gas cooling omitted. No gas-flow/valve response, no periodic restoration or new payoff.')
    (HERE/'results.json').write_text(json.dumps(report,indent=2)+'\n')
    fig,axs=plt.subplots(2,2,figsize=(11,7),layout='constrained')
    colors=['#d97706','#2563eb','#059669','#7c3aed']
    for i,col in zip(range(2,6),colors):
        z=np.load(ROOT/base/f'rack_{i}.npz');t=z['time_s']/60
        axs[0,0].plot(t,z['solid_max_K'],color=col,label=f'Rack {i}')
        axs[0,0].plot(t,z['solid_min_K'],color=col,ls=':',alpha=.7)
        axs[0,1].plot(t,z['local_K'],color=col);axs[0,1].plot(t,z['radiator_K'],color=col,ls='--')
        axs[1,0].plot(t,z['radiation_W']/1e6,color=col)
    axs[0,0].set(title='Fixed Al stores: solid maximum / minimum',ylabel='Temperature (K)');axs[0,0].legend(ncol=2)
    axs[0,1].set(title='Local coolant / remote radiator loop (dashed)',ylabel='Temperature (K)')
    axs[1,0].set(title='Finite radiator rejection',ylabel='Heat rejected (MW)',xlabel='Minutes from perigee')
    for pitch in (.25,.5,1):
        r=cases[f'pitch_{pitch:g}_area_1_n30_positive'];axs[1,1].plot(range(2,6),r['final_max_K'],'o-',label=f'{pitch:g} m channel spacing')
    axs[1,1].axhline(300,color='gray',lw=1,ls=':');axs[1,1].set(title='Wider channels leave a warmer interior',xlabel='Rack number',ylabel='Final hottest solid (K)',xticks=range(2,6));axs[1,1].legend(fontsize=8)
    for ax in axs.flat:ax.grid(alpha=.2)
    fig.suptitle('v1.1 recovery screen: fixed heat input, not a coupled spacecraft result',fontsize=13)
    fig.savefig(HERE/'recovery.png',dpi=150);plt.close(fig)
    print(json.dumps(report,indent=2))
if __name__=='__main__':main()
