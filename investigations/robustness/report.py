"""Aggregate every predeclared case, including unresolved numerical trials."""
import json,hashlib
from pathlib import Path
import numpy as np
from atmo_scoops.transient.io import read_result
from .run import CASES,compact,SOURCE
from .guidance import density_compensating_perigee,fixed_power_burn

ROOT=Path('results/transient/robustness')
def main():
    missing=[name for name in CASES if not (ROOT/name/'summary.json').exists()]
    if missing:raise ValueError(f'Incomplete scenario set: {missing}')
    cases={};nominal=None;numeric=None
    for name in CASES:
        folder=ROOT/name;s=json.loads((folder/'summary.json').read_text());request=json.loads((folder/'input.json').read_text())
        if 'error' in s:
            cases[name]=dict(error=s['error'],seconds=s['seconds'],physical_rejection=False);continue
        r=read_result(folder/'cycle.json.gz');compact(r,folder)
        if name=='nominal':nominal=r
        if name=='vacuum_half':numeric=r
        hardware_key=hashlib.sha256(json.dumps([r['hardware']['masses_kg'],r['hardware']['packages_m3']],sort_keys=True).encode()).hexdigest()
        path={k:v for k,v in s['margins'].items() if k not in ('periodic','full_capture','receiver_fill_Pa')}
        cases[name]=dict(environment=request['environment'],design_change=request.get('design_change'),
            hardware_signature=hardware_key,dry_kg=s['dry_kg'],seconds=s['seconds'],
            repeat_cycle_feasible=s['feasible'],path_limits_pass=all(v>=-1e-6 for v in path.values()),
            product_kg=s['net_liquid_kg'],capture_fraction=s['capture_fraction'],minimum_feed_ratio=s['minimum_feed_ratio'],
            reserve_mass_change_kg=sum(s['closure']['gas_reserve_species_kg']),reserve_species_change_kg=s['closure']['gas_reserve_species_kg'],
            battery_change_MJ=s['closure']['battery_MJ'],warm_change_MJ=s['closure']['warm_MJ'],
            impulse_error_Ns=s['thrust_impulse_error_Ns'],fill_target_error_Pa=s['closure']['receiver_fill_Pa'],
            pressure_margin_Pa=s['margins']['pressure_Pa'],material_margin_K=s['margins']['material_K'],
            SOC_margin=s['margins']['SOC'],failed=s['failed'],audits=s['audits'])
    comparison=None
    if nominal is not None and numeric is not None:
        comparison=dict(payoff_change_days=numeric['operating_payoff_days']-nominal['operating_payoff_days'],
            net_product_change_kg=numeric['net_liquid_kg']-nominal['net_liquid_kg'],
            peak_pressure_changes_Pa=(np.max(numeric['history']['pressure_Pa'],axis=0)-np.max(nominal['history']['pressure_Pa'],axis=0)).tolist(),
            peak_rack_temperature_changes_K=(np.max(numeric['history']['rack_K'],axis=0)-np.max(nominal['history']['rack_K'],axis=0)).tolist(),
            max_audit_energy_MJ=max(numeric['audits']['energy_MJ'],nominal['audits']['energy_MJ']))
    source=read_result(SOURCE);d=source['inputs']['design'];guidance={}
    for scale in (.98,1.,1.02,1.05):
        guidance[str(scale)]=dict(column=density_compensating_perigee(d['perigee_km'],d['apogee_km'],scale),burn=fixed_power_burn(source,scale))
    report=dict(source=str(SOURCE),cases=cases,numerical_regularization_comparison=comparison,guidance=guidance,
        claim='Finite deterministic scenarios, no probability or qualification claim; identical endpoint inventories are not a realistic constraint for every uncommanded weather realization.')
    Path('investigations/robustness/results.json').write_text(json.dumps(report,indent=2)+'\n')
    plot(report)
    for name,c in cases.items():print(name,{k:c.get(k) for k in ('repeat_cycle_feasible','capture_fraction','reserve_mass_change_kg','battery_change_MJ','impulse_error_Ns','error')})
    print('numerical',comparison)

def plot(report):
    cases=report['cases']
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    names=[n for n,v in cases.items() if 'error' not in v and n not in ('vacuum_half','design_holdout','design_holdout_dense')]
    labels_map=dict(nominal='Nominal',density_low='Density\n−2%',density_high='Density\n+2%',solar_low='Sunlight\n−10%',composition='Mixture\n0.5 pp',radiative_high='Flux\n+20%',density_holdout='Density\n+5%')
    labels=[labels_map[n] for n in names];fig,axes=plt.subplots(2,2,figsize=(12,7),layout='constrained')
    metrics=[('capture_fraction','Captured incident gas, %',100),('reserve_mass_change_kg','Reserve inventory drift, kg',1),
             ('impulse_error_Ns','Thrust minus required impulse, MN s',1e-6),('battery_change_MJ','Battery energy drift, GJ',.001)]
    for ax,(key,label,factor) in zip(axes.flat,metrics):
        ax.bar(labels,[cases[n][key]*factor for n in names],color=['#27786a' if n=='nominal' else '#d58b30' for n in names])
        ax.set_ylabel(label);ax.axhline(0,color='#525252',lw=.7);ax.grid(axis='y',alpha=.2)
        if key=='capture_fraction':ax.set_ylim(min(cases[n][key]*100 for n in names)-.1,100.02)
    fig.suptitle('Fixed hardware and commands: one-cycle disturbance response\nOpen-loop inventory/orbit drift is not a new steady payoff')
    fig.savefig('investigations/robustness/response.png',dpi=160);plt.close(fig)

if __name__=='__main__':
    import sys
    if '--plot-only' in sys.argv:plot(json.loads(Path('investigations/robustness/results.json').read_text()))
    else:main()
