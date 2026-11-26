"""Freeze the exact equations for the initial coupled-store comparison."""
import hashlib,json,zipfile
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from investigations.coupled_sizing.evaluate import model_hash
from investigations.model_evidence.archive import environment
from atmo_scoops.transient.io import read_result

HERE=Path('investigations/fixed_stores');ROOT=Path('results/transient/fixed_stores/coupled')
NAMES=('baseline','routed_n4','routed_n8','routed_n4_tight')


def main():
    manifest=HERE/'coupled_evidence.json';archive=HERE/'coupled_primary_source.zip'
    if manifest.exists() or archive.exists():raise FileExistsError('Preserve frozen evidence')
    sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    cases={};checks={};identity=model_hash()
    for name in NAMES:
        folder=ROOT/name;request=json.loads((folder/'input.json').read_text());s=json.loads((folder/'summary.json').read_text())
        if request['primary_sha256']!=identity:raise ValueError('Cannot archive changed primary equations')
        cases[name]={k:v for k,v in s.items() if k!='description'}
        if 'error' not in s:
            r=read_result(folder/'cycle.json.gz')
            admitted=sum(r['ledger']['in_'+n][-1] for n in ('N2','O2','Ar'))
            cases[name].update(capture_fraction=admitted/(admitted+r['closure']['missed_capture_kg']),
                reserve_change_kg=sum(r['closure']['gas_reserve_species_kg']),
                peak_rack_exposure=np.max(r['history']['rack_exposure'],axis=0).tolist(),
                maximum_cooling_port_residual_W=max(np.abs(r['history'].get('cooling_port_residual_W',[0.]))),
                hardware_masses_kg=r['hardware']['masses_kg'],
                chamber_gas_m3=[g['gas_m3'] for g in r['hardware']['geometry']],
                receiver_radius_m=r['hardware']['stage_packing']['receiver_radius_m'],
                plant_MJ=r['ledger']['plant_MJ'][-1],
                gas_heat_MJ=np.trapezoid(np.array(r['history']['heat_MW']),r['time_s'],axis=0).tolist())
        paths=[folder/'input.json',folder/'summary.json']
        if 'error' not in s:paths.append(folder/'profiles.npz')
        checks[str(folder)]=dict(original_validation=dict(completed='error' not in s,
            feasible=s.get('feasible',False),qualified=False),artifact_files={str(p):sha(p) for p in paths})
    paths=sorted(Path('atmo_scoops').rglob('*.py'))+sorted(HERE.glob('*.py'))
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in paths:
            info=zipfile.ZipInfo(str(p),date_time=(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
            z.writestr(info,p.read_bytes())
    registry=dict(canonical_equation_sha256=identity,environment=environment(),
        source_files={str(archive):sha(archive)},checkpoints=checks,
        meaning='Initial coupled thermal-port comparison; archived equations and component source. Unclosed or unqualified cases are not accepted designs.')
    manifest.write_text(json.dumps(registry,indent=2)+'\n')
    result=dict(cases=cases,accepted_v1_1_release=False,
        scope='Fixed geometry/material family; coupled gas heat and finite coolant. Periodic closure, manifold loss and hardware qualification remain separate.')
    if all('error' not in cases[n] for n in ('routed_n4','routed_n8')):
        result['grid_product_difference_kg']=cases['routed_n8']['net_liquid_kg']-cases['routed_n4']['net_liquid_kg']
    if all('error' not in cases[n] for n in ('routed_n4','routed_n4_tight')):
        result['tight_product_difference_kg']=cases['routed_n4_tight']['net_liquid_kg']-cases['routed_n4']['net_liquid_kg']
    (HERE/'coupled_results.json').write_text(json.dumps(result,indent=2)+'\n')
    fig,axes=plt.subplots(2,2,figsize=(11,7),layout='constrained')
    for name,label,style in [('baseline','Deployed-sheet reference','--'),('routed_n4','Fixed stores (one pass)','-')]:
        z=np.load(ROOT/name/'profiles.npz');t=z['time_s']/60
        axes[0,0].plot(t,z['pressure_Pa'][:,4],style,label=label)
        axes[0,1].plot(t,z['liquefaction_kg_s'],style,label=label)
        for i in (1,4):axes[1,0].plot(t,z['rack_K'][:,i],style,color=plt.cm.tab10.colors[i],label=f'Rack {i+1}, {label}')
        if 'cooling_local_K' in z:
            for i in (0,3):axes[1,1].plot(t,z['cooling_local_K'][:,i],label=f'Rack {i+2} local coolant')
    axes[0,0].set(ylabel='Receiver pressure (Pa)',title='Gas response changes with the coolers')
    axes[0,1].set(ylabel='Liquid production (kg/s)',title='Coast drawdown')
    axes[1,0].set(ylabel='Mean solid temperature (K)',title='End temperatures are not reset')
    axes[1,1].set(ylabel='Coolant temperature (K)',title='Finite hot-pass coolant inventory')
    for ax in axes.flat:ax.set_xlabel('Minutes from perigee');ax.grid(alpha=.2);ax.legend(fontsize=7)
    fig.suptitle('First coupled fixed-store pass: conserved, not periodic or released')
    fig.savefig(HERE/'coupled_first_pass.png',dpi=150);plt.close(fig)
    print(json.dumps({k:v for k,v in result.items() if k!='cases'},indent=2))


def freeze_event_replay():
    """Separate exact-source checkpoint for explicit cooler event boundaries."""
    folder=ROOT/'event_replay';manifest=HERE/'coupled_event_evidence.json'
    archive=HERE/'coupled_event_source.zip';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    if manifest.exists() or archive.exists():raise FileExistsError('Preserve event replay')
    request=json.loads((folder/'input.json').read_text());s=json.loads((folder/'summary.json').read_text())
    if request['primary_sha256']!=model_hash():raise ValueError('Event replay source changed')
    if 'error' in s:raise ValueError('Event replay did not complete')
    for name in ('coupled_run.py','coupled_model.py','coupled_hardware.py','model.py','routing.py','accumulator.py'):
        p=HERE/name
        recorded=request['component_sha256'].get(str(p),request['component_sha256'].get(str(p.resolve())))
        if recorded!=sha(p):raise ValueError('Runtime component source changed: '+str(p))
    old=json.loads((ROOT/'routed_n4'/'summary.json').read_text())
    r=read_result(folder/'cycle.json.gz');d=r['cooling']['description']
    events=sorted(set([d['coast_start_s']]+[t for g in d['hardware']['geometry'] for t in
        (d['coast_start_s']+g['radiator_motion_s'],r['hardware']['end_s']-g['radiator_motion_s'])]))
    for t in events:
        if min(abs(np.array(r['time_s'])-t))>1e-10:raise ValueError('Cooling event missing from trajectory')
    result=dict(completed=True,qualified=False,operating_payoff_days=None,seconds=s['seconds'],
        product_difference_kg=s['net_liquid_kg']-old['net_liquid_kg'],
        explicit_event_times_s=events,audits=s['audits'],margins=s['margins'],
        diagnostic_payoff_days=s['diagnostic_payoff_days'],
        scope='Explicit pump/deployment boundaries and solid enthalpy-domain guards; no closure or qualification credit.')
    (HERE/'coupled_event_results.json').write_text(json.dumps(result,indent=2)+'\n')
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in sorted(Path('atmo_scoops').rglob('*.py'))+sorted(HERE.glob('*.py')):
            info=zipfile.ZipInfo(str(p),date_time=(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
            z.writestr(info,p.read_bytes())
    paths=[folder/n for n in ('input.json','summary.json','profiles.npz')]+[HERE/'coupled_event_results.json']
    registry=dict(canonical_equation_sha256=model_hash(),environment=environment(),
        source_files={str(archive):sha(archive)},checkpoints={str(folder):dict(original_validation=result,
            artifact_files={str(p):sha(p) for p in paths})})
    manifest.write_text(json.dumps(registry,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':
    import sys
    if sys.argv[1:]==['--event-replay']:freeze_event_replay()
    elif sys.argv[1:]:raise SystemExit('Choose no arguments or --event-replay')
    else:main()
