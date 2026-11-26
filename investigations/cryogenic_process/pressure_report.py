"""Same-endpoint pressure sweep and prescribed saved-coast load reconstruction."""
import argparse,copy,hashlib,json,signal,time
from pathlib import Path
import numpy as np
import CoolProp.CoolProp as CP
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from .pressure_train import evaluate

HERE=Path('investigations/cryogenic_process')


def trim(r):
    r=copy.deepcopy(r)
    for p in r['products']:
        for s in p['stages']:
            for k in ('transferred_heat_J_kg','product_K','neon_K'):s.pop(k)
    return r


def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,default=HERE/'pressure_results.json');a=p.parse_args()
    if a.output.exists():raise FileExistsError('Preserve completed evidence; select a new output')
    started=time.monotonic()
    def stop(*_):raise TimeoutError('300-second component-study budget')
    signal.signal(signal.SIGALRM,stop);signal.alarm(300)
    cases=[];refine=[]
    for effectiveness in (.98,.995):
        for pressure in (1e5,1.5e5,2e5,3e5,5e5):
            r=evaluate(pressure,effectiveness=effectiveness,samples=201)
            cases.append(trim(r))
            if pressure in (1e5,3e5,5e5):
                fine=evaluate(pressure,effectiveness=effectiveness,samples=401)
                refine.append(dict(pressure_Pa=pressure,effectiveness=effectiveness,
                    product_UA_relative=r['product_UA_W_K_per_air_kg_s']/fine['product_UA_W_K_per_air_kg_s']-1,
                    recuperator_UA_relative=r['recuperator_UA_W_K_per_air_kg_s']/fine['recuperator_UA_W_K_per_air_kg_s']-1))
    source=HERE/'product_replay.npz';z=np.load(source);m=z['flow_kg_s'];t=z['time_s'];warm=z['warm_K'];active=m>1e-12
    if max(abs(z['feed_K'][active]-warm[active]))>1e-8:raise ValueError('Saved feed must reach the warm aftercooler temperature')
    old=json.loads((HERE/'product_replay.json').read_text())
    grid=np.arange(np.floor(min(warm[active])/5)*5,np.ceil(max(warm[active])/5)*5+1.25,2.5)
    replay=[];curves=dict(time_s=t,flow_kg_s=m,warm_K=warm,receiver_Pa=z['receiver_Pa'],old_plant_MW=z['old_plant_MW'])
    for pressure in (1e5,3e5,5e5):
        tab=[evaluate(pressure,float(W),samples=31) for W in grid]
        total=np.array([r['processing_J_kg_excluding_separator'] for r in tab]);refrigerator=np.array([r['refrigerator_J_kg'] for r in tab]);booster=total-refrigerator
        specific=np.interp(warm,grid,total);coarse=np.interp(warm,grid[::2],total[::2])
        refpower=m*np.interp(warm,grid,refrigerator)/1e6;boostpower=m*np.interp(warm,grid,booster)/1e6
        # Retain the original coast compressor/rack/separator ledger unchanged.
        other=z['old_plant_MW']-m*z['old_specific_refrigerator_J_kg']/1e6
        required=other+m*specific/1e6
        integ=lambda x:float(np.trapezoid(x,t))
        replay.append(dict(pressure_Pa=pressure,required_plant_MJ=integ(required),refrigerator_MJ=integ(refpower),
            booster_MJ=integ(boostpower),new_peak_refrigerator_MW=float(max(refpower)),peak_booster_MW=float(max(boostpower)),
            extra_warm_rejection_MJ=integ(required-z['old_plant_MW']),
            time_refrigerator_over_rating_s=integ((refpower>old['source_refrigerator_rating_MW']).astype(float)),
            interpolation_refinement_relative=float(max(abs(specific[active]-coarse[active])/specific[active])),
            grid_processing_J_kg=total.tolist(),grid_refrigerator_J_kg=refrigerator.tolist()))
        curves[f'plant_{int(pressure)}_MW']=required;curves[f'refrigerator_{int(pressure)}_MW']=refpower
        curves[f'booster_{int(pressure)}_MW']=boostpower
    path=a.output.with_suffix('.npz');np.savez_compressed(path,**curves)
    digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    result=dict(scope='Prescribed original receiver histories; separated pure products; same final 1-bar liquid enthalpies. No new spacecraft, installed booster, separator recovery or payoff.',
        qualified=False,primary_model_changed=False,properties=CP.get_global_param_string('version'),cases=cases,UA_refinement=refine,
        saved_coast=replay,warm_grid_K=grid.tolist(),source_plant_MJ=old['source_plant_ledger_MJ'],
        source_refrigerator_rating_MW=old['source_refrigerator_rating_MW'],source_product_kg=old['product_kg'],
        curves=str(path),curves_sha256=digest(path),source_files={str(p):digest(p) for p in (source,HERE/'product_replay.json')},
        code_sha256={str(p):digest(p) for p in (HERE/'pressure_train.py',HERE/'pressure_report.py',HERE/'product_train.py',HERE/'brayton.py')},
        maximum_energy_residual_J_kg=max(abs(r['energy_residual_J_kg']) for r in cases),seconds=time.monotonic()-started)
    a.output.write_text(json.dumps(result,indent=2)+'\n');signal.alarm(0)
    fig,axes=plt.subplots(2,1,figsize=(9,7),sharex=True,constrained_layout=True)
    for eff,color in [(.98,'#1c7d9c'),(.995,'#9e5d32')]:
        rows=[r for r in cases if r['effectiveness']==eff];pressure=np.array([r['pressure_Pa'] for r in rows])/1e5
        axes[0].plot(pressure,[r['processing_J_kg_excluding_separator']/1e6 for r in rows],'-o',color=color,label=f'{eff*100:g}% recuperator effectiveness')
        axes[1].plot(pressure,[r['recuperator_UA_W_K_per_air_kg_s']/1e6 for r in rows],'-o',color=color)
    axes[0].set_ylabel('Product processing electricity, MJ/kg');axes[0].legend(fontsize=9)
    axes[1].set_ylabel('Recuperator UA, MW/K\nper kg/s of air');axes[1].set_xlabel('Condensation pressure, bar')
    for ax in axes:ax.grid(alpha=.2)
    fig.suptitle('Condense at higher pressure, then pay to retain the same liquid\n400 K pure-gas feed; 1-bar liquid product; booster and subcooling included',fontsize=12)
    fig.savefig(a.output.with_suffix('.png'),dpi=180);plt.close(fig)
    print(json.dumps(dict(cases=[{k:r[k] for k in ('pressure_Pa','effectiveness','processing_J_kg_excluding_separator','product_UA_W_K_per_air_kg_s','recuperator_UA_W_K_per_air_kg_s','flash_fraction_without_subcooling')} for r in cases],saved_coast=replay,UA_refinement=refine,energy_J_kg=result['maximum_energy_residual_J_kg'],seconds=result['seconds']),indent=2))


if __name__=='__main__':main()
