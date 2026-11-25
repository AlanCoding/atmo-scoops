"""Closed length continuation, axial volumes and finite-valve histories."""
import json,shutil,os
from pathlib import Path
import numpy as np
from atmo_scoops.transient.io import read_result
from atmo_scoops.transient.plate_optimize import constraint_vector
from investigations.coupled_sizing.report import describe
from investigations.coupled_sizing.compiler import shell_ledger

def main():
    root=Path('results/transient/length_sizing');cases={};full={}
    for label,path in [('10','results/transient/coupled_sizing/pressure1025/replay.json.gz'),('10.2',None),('10.4',str(root/'10.4/replay.json.gz'))]:
        if path is None:
            p=root/label;row=json.loads((p/'restored.json').read_text());shutil.copyfile(p/f'trajectory_{row["key"]}.json.gz',p/'selected.json.gz');path=p/'selected.json.gz'
        r=read_result(path);assert r['feasible'];names,v=constraint_vector(r);assert min(v)>=-1e-7
        full[label]=r;c=describe(r);h=r['hardware'];c.update(length_m=h['length_m'],skin_impulse_Ns=h['skin_friction']['impulse_Ns'],skin_fraction=h['skin_impulse_fraction'],
            shell=shell_ledger(r['inputs'],h),packages_m3=h['packages_m3'],gas_volume_m3=[g['gas_m3'] for g in h['geometry']],depth_m=[g['depth_m'] for g in h['geometry']])
        cases[label]=c
    selected=json.loads((root/'10.4/restored2.json').read_text());r=full['10.4']
    for sec in selected['inputs']:
        for key,value in selected['inputs'][sec].items():
            if sec=='design' and key in ('rtol','max_step_s'):continue
            assert r['inputs'][sec][key]==value,(sec,key)
    delta=r['operating_payoff_days']-selected['days'];assert abs(delta)<.001
    out=dict(cases=cases,replay_difference_days=delta,finite_length_optimum_established=False,
        scope='Continuation at L/D 10, 10.2 and extended upper bound 10.4; fixed diameter/receiver pressure; internally sized reserve. No continuous L/D optimum claimed.')
    (root/'comparison.json').write_text(json.dumps(out,indent=2)+'\n')
    os.environ.setdefault('MPLCONFIGDIR',str(Path('.cache/matplotlib').resolve()))
    import matplotlib;matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,ax=plt.subplots(3,1,figsize=(10,9),sharex=True)
    for label,r in full.items():
        t=np.asarray(r['time_s'])/60;h=r['history'];ax[0].plot(t,np.asarray(h['pressure_Pa'])[:,4]/1000,label='L/D '+label);ax[1].plot(t,np.asarray(h['buffer_Pa'])/1000);ax[2].plot(t,np.asarray(h['buffer_kg'])/1000)
    ax[0].set_ylabel('Main receiver (kPa)');ax[1].set_ylabel('Valve reserve (kPa)');ax[2].set_ylabel('Reserve gas (tonnes)');ax[2].set_xlabel('Minutes from perigee');ax[0].legend();ax[0].set_title('Longer hulls, internally sized valve-only reserves')
    for a in ax:a.grid(alpha=.25)
    fig.tight_layout();fig.savefig(Path(__file__).with_name('histories.png'),dpi=160);plt.close(fig)
    for k,v in cases.items():print(k,{n:v[n] for n in ('payoff_days','length_m','reserve_depth_m','perigee_km','dry_t','liquid_kg','minimum_feed_ratio','capture_fraction','first_valve_open_s')})
    print('replay change',delta)
if __name__=='__main__':main()
