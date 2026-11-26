"""Curated coupled warm-loop evidence, separate from published references."""
import json
from pathlib import Path
import numpy as np
from scipy.integrate import trapezoid
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from atmo_scoops.transient.io import read_result
from investigations.model_evidence.archive import digest

HERE=Path('investigations/thermal_recovery');ROOT=Path('results/transient/warm_coupled')
NAMES=('first','cached','analytic','tight','pass2','pass3','reserve_probe','restored','final_refined','refined15')
SOURCE=Path('results/transient/water_store/smaller_refined/cycle.json.gz')


def report():
    source=read_result(SOURCE);rows={};curves={};complete={}
    for name in NAMES:
        folder=ROOT/name
        if not (folder/'summary.json').exists():continue
        s=json.loads((folder/'summary.json').read_text());req=json.loads((folder/'input.json').read_text())
        if 'error' in s:
            rows[name]=dict(error=s['error'],seconds=s['seconds'],resolved=False,qualified=False);continue
        r=read_result(folder/'cycle.json.gz');t=np.asarray(r['time_s']);h=r['history'];net=r['warm_network'];state=np.asarray(net['state_history'])
        a=r['audits'];valid=(all(v>=-1e-6 for v in r['margins'].values()) and a['species_kg']<1e-4 and a['energy_MJ']<.01 and a['min_gas_kg']>-.0001
            and all(e['hatch_allowed'] for e in r['events']) and r['thermodynamic_audit']['low_density_chamber_EOS_screen_passed'] and r['thermodynamic_audit']['max_compressor_work_relative_error']<1e-5)
        rows[name]=dict(dry_kg=r['dry_kg'],product_kg=r['net_liquid_kg'],diagnostic_days=r['diagnostic_payoff_days'],
            conditional_cycle_constraints_passed=bool(valid),qualified=False,operating_payoff_days=None,
            peak_store_K=max(h['warm_K']),pressure_rating_margin_Pa=r['margins']['warm_network_rating_Pa'],
            water_mass_error_kg=net['assessment']['maximum_water_mass_error_kg'],
            thermal_endpoint_K=net['assessment']['endpoint_temperature_K'],warm_energy_drift_MJ=r['closure']['warm_MJ'],
            reserve_mass_drift_kg=sum(r['closure']['gas_reserve_species_kg']),reserve_energy_drift_MJ=r['closure']['gas_reserve_MJ'],
            capture_fraction=1-r['closure']['missed_capture_kg']/(r['closure']['missed_capture_kg']+sum(r['ledger'][k][-1] for k in ('in_N2','in_O2','in_Ar'))),
            approximate_pump_MJ=float(trapezoid(h['warm_pump_MW'],t)),approximate_warm_load_MJ=float(trapezoid(h['warm_load_MW'],t)),
            approximate_warm_radiation_MJ=float(trapezoid(h['warm_radiation_MW'],t)),peak_pump_W=1e6*max(h['warm_pump_MW']),
            audits=a,seconds=s['seconds'],failed_margins={k:v for k,v in r['margins'].items() if v< -1e-6})
        # Select exact integrated states; do not interpolate a new trajectory.
        target=np.r_[np.linspace(t[0],t[-1],1001),np.linspace(-150,150,301)]
        idx=np.unique(np.minimum(np.searchsorted(t,target),len(t)-1))
        for key,value in dict(time_s=t,state=state,store_K=h['warm_K'],head_Pa=h['warm_head_Pa'],pressure_Pa=h['warm_store_Pa'],
            gas_pressure_Pa=h['pressure_Pa'],reserve_Pa=h['buffer_Pa'],reserve_kg=h['buffer_kg'],
            pump_MW=h['warm_pump_MW'],load_MW=h['warm_load_MW'],radiation_MW=h['warm_radiation_MW']).items():
            curves[name+'__'+key]=np.asarray(value)[idx]
        rows[name]['input_sha256']=digest(folder/'input.json');rows[name]['trajectory_sha256']=digest(folder/'cycle.json.gz')
        complete[name]=r
    if not complete:raise ValueError('No completed coupled thermal cases')
    last=next(reversed(complete));r=complete[last];hw=r['hardware'];old=source['hardware']
    result=dict(source_sha256=digest(SOURCE),source_days=source['diagnostic_payoff_days'],cases=rows,
        final_case=last,final_is_conditionally_periodic=rows[last]['conditional_cycle_constraints_passed'],qualified=False,
        mass_change_kg={k:hw['masses_kg'][k]-old['masses_kg'].get(k,0.) for k in hw['masses_kg'] if abs(hw['masses_kg'][k]-old['masses_kg'].get(k,0.))>1e-6},
        folded_package_change_m3=sum(hw['packages_m3'].values())-sum(old['packages_m3'].values()),
        receiver_gas_volume_change_m3=hw['geometry'][4]['gas_m3']-old['geometry'][4]['gas_m3'],
        scope='Conditional operating-orbit development comparison; no flight-qualified hardware or circular-apogee delivery claim.',
        history_integrals='Pump/load/radiation summaries use trapezoidal diagnostic histories, including event jumps; they are approximate, not the integrated conservation ledgers. Closure and audit values use the solver states and ledgers.')
    (HERE/'warm_coupled_results.json').write_text(json.dumps(result,indent=2)+'\n');np.savez_compressed(HERE/'warm_coupled_curves.npz',**curves)
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
    fig,ax=plt.subplots(2,2,figsize=(12,8.2),layout='constrained')
    full_t=np.asarray(r['time_s'])
    target=np.r_[np.linspace(full_t[0],full_t[-1],1001),np.linspace(-150,150,301)]
    idx=np.unique(np.minimum(np.searchsorted(full_t,target),len(full_t)-1))
    h={k:np.asarray(v)[idx] for k,v in r['history'].items()};t=full_t[idx]/60
    ax[0,0].plot(np.asarray(source['time_s'])/60,source['history']['warm_K'],color='.55',label='Earlier lumped-water model')
    ax[0,0].plot(t,h['warm_K'],label='Coupled accumulator');ax[0,0].fill_between(t,h['warm_fin_min_K'],h['warm_fin_max_K'],alpha=.2,label='Radiator metal range')
    ax[0,0].set(ylabel='Temperature (K)',title='Finite heat storage and radiation');ax[0,0].legend(fontsize=8)
    P=np.asarray(h['warm_store_Pa']);dp=np.asarray(h['warm_head_Pa'])
    ax[0,1].plot(t,P/1e6,label='Accumulator pressure');ax[0,1].plot(t,(P+dp)/1e6,label='Pressure + hydraulic head')
    ax[0,1].axhline(3.5,color='#b54b38',ls='--',label='Hardware rating');ax[0,1].set(ylabel='Water-loop pressure (MPa)',title='Warm loop, not propellant reserve');ax[0,1].legend(fontsize=8)
    ax[1,0].plot(t,h['warm_load_MW'],label='Heat entering loop');ax[1,0].plot(t,h['warm_radiation_MW'],label='Net radiation');ax[1,0].set(ylabel='Thermal power (MW)',title='Pump work is included in the energy audit');ax[1,0].legend(fontsize=8)
    seq=[k for k in ('tight','pass2','pass3','pass4','pass5') if k in rows]
    ax[1,1].plot(range(1,len(seq)+1),[abs(rows[k]['warm_energy_drift_MJ']) for k in seq],marker='o',label='Warm energy endpoint mismatch')
    ax[1,1].axhline(100,color='#b54b38',ls='--',label='100 MJ closure limit');ax[1,1].set(yscale='log',xlabel='Explicit carried cycle',ylabel='Absolute energy drift (MJ)',title='No state resets between cycles');ax[1,1].legend(fontsize=8)
    for a in (ax[0,0],ax[0,1],ax[1,0]):a.set_xlabel('Minutes from perigee');a.grid(alpha=.2)
    ax[1,1].set_xticks(range(1,len(seq)+1));ax[1,1].grid(alpha=.2)
    fig.suptitle('Finite warm-loop spacecraft coupling — '+last+' (development case)',fontsize=14)
    for ext in ('png','svg'):fig.savefig(HERE/('warm_coupled.'+ext),dpi=160,facecolor='white')
    svg=HERE/'warm_coupled.svg';svg.write_text('\n'.join(line.rstrip() for line in svg.read_text().splitlines())+'\n')
    plt.close(fig);print(json.dumps({k:rows[k] for k in rows},indent=2))

if __name__=='__main__':report()
