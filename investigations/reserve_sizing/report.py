"""Compare derived reserve and frozen source; refuse to call failed trials payoff."""
import json
from pathlib import Path
import numpy as np
from atmo_scoops.transient.io import read_result
from investigations.reserve_sizing.reduced import SOURCE
ROOT=Path('results/transient/reserve_sizing')

def metrics(r):
    h=r['history'];t=np.asarray(r['time_s']);d=r['inputs']['design'];hw=r['hardware']
    burn=np.abs(t)<d['burn_s']/2;demand=hw['propellant_reference_kg']/d['burn_s']
    prop=sum(r['ledger'][f'prop_{s}'][-1] for s in ('N2','O2','Ar'))
    mass=np.asarray(h['buffer_kg']);cap=np.asarray(h['feed_capacity_kg_s'])
    cumulative=mass-mass[0]+sum(np.asarray(r['ledger'][f'prop_{s}']) for s in ('N2','O2','Ar'))
    return dict(depth_m=d['reserve_depth_m'],perigee_km=d['perigee_km'],feasible=r['feasible'],
        operating_payoff_days=r['operating_payoff_days'],diagnostic_days=r['diagnostic_payoff_days'],
        dry_kg=r['dry_kg'],net_liquid_kg=r['net_liquid_kg'],initial_reserve_kg=mass[0],minimum_reserve_kg=float(mass.min()),
        actual_propellant_kg=prop,required_propellant_kg=hw['propellant_reference_kg'],
        minimum_burn_feed_ratio=float(np.min(cap[burn])/demand),initial_reserve_K=d['gas_initial_K'],
        receiver_peak_Pa=max(np.asarray(h['pressure_Pa'])[:,4]),reserve_peak_Pa=max(h['buffer_Pa']),
        valve_net_transfer_kg=float(cumulative[-1]),opening=r['reserve_events'],
        capture_fraction=1-r['closure']['missed_capture_kg']/(sum(r['ledger'][f'in_{s}'][-1] for s in ('N2','O2','Ar'))+r['closure']['missed_capture_kg']),
        reserve_mass_closure_kg=sum(r['closure']['gas_reserve_species_kg']),reserve_energy_closure_MJ=r['closure']['gas_reserve_MJ'],
        thrust_relative=r['closure']['thrust_relative'],audits=r['audits'])

def main():
    paths={'baseline':Path(SOURCE)}
    for name in ('depth100','depth100_mass','depth100_temperature','depth100_corrected','reduced_cycle','restored1','restored2','replay'):
        path=ROOT/name/'cycle.json.gz'
        if path.exists():paths[name]=path
    selected_path=ROOT/'selected_replay.json.gz'
    if selected_path.exists():paths['replay']=selected_path
    cases={};curves={}
    for name,path in paths.items():
        r=read_result(path);cases[name]=metrics(r)
        curves[name]=(np.array(r['time_s']),r['history'],r['inputs']['design']['burn_s'],r['hardware']['propellant_reference_kg'])
    selected=next((name for name in ('replay','restored2','restored1','reduced_cycle') if name in cases),None)
    report=dict(source=SOURCE,selected_case=selected,cases=cases,
        interpretation='Derived reserve sizing with finite feed and valve; only feasible rows have operating payoff',
        interrupted_attempts=json.loads((ROOT/'execution_log.json').read_text())['interrupted_attempts'])
    (ROOT/'comparison.json').write_text(json.dumps(report,indent=2)+'\n')
    import matplotlib;matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,axes=plt.subplots(2,2,figsize=(12,8),layout='constrained')
    for name,color in [('baseline','gray'),(selected,'#007e91')]:
        t,h,burn,prop=curves[name];m=t/60;P=np.asarray(h['pressure_Pa'])[:,4]
        label='125 m reference' if name=='baseline' else f"{cases[name]['depth_m']:.2f} m derived reserve"
        axes[0,0].plot(m,P/1000,color=color,label=label+' — main')
        axes[0,0].plot(m,np.array(h['buffer_Pa'])/1000,color=color,ls='--',label=label+' — reserve')
        axes[0,1].plot(m,h['buffer_kg'],color=color,label=label)
        during=np.abs(t)<burn/2
        axes[1,0].plot(m[during],np.array(h['feed_capacity_kg_s'])[during]/(prop/burn),color=color,label=label)
        axes[1,1].plot(m,h['valve_transfer_kg_s'],color=color,label=label)
    axes[0,0].set(xlabel='Minutes from perigee',ylabel='Pressure (kPa)',title='Coast isolation and main receiver drawdown')
    axes[0,1].set(xlabel='Minutes from perigee',ylabel='Reserve gas (kg)',title='Preload, consumption and refill')
    axes[1,0].axhline(1,color='black',ls=':');axes[1,0].set(xlabel='Minutes from perigee',ylabel='Feed capacity / thrust demand',xlim=(-11,11),title='Finite feed-path margin during burn')
    axes[1,1].set(xlabel='Minutes from perigee',ylabel='Main → reserve (kg/s)',xlim=(-3,11),title='Pressure-triggered valve transfer')
    for ax in axes.flat:ax.grid(alpha=.2);ax.legend(fontsize=7)
    fig.savefig(Path(__file__).with_name('reserve.png'),dpi=140);plt.close(fig)
    print(json.dumps({k:v for k,v in cases.items() if k in ('baseline',selected)},indent=2))
if __name__=='__main__':main()
