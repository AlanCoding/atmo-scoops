"""Bounded per-family core sizing; no aircraft/cycle or full-plant mass claim."""
import argparse
from dataclasses import replace
import hashlib
import json
from pathlib import Path
import signal
import time

import CoolProp.CoolProp as CP
import numpy as np

from .pressure_train import evaluate, Y
from .recuperator import Core, Recuperator

HERE=Path('investigations/cryogenic_process')


def branches(result):
    grouped={}
    for y,p in zip(Y,result['products']):
        for stage in p['stages']:
            name=stage['level'] if stage['level'].startswith('precool') else p['fluid']+'_'+stage['level']
            if name not in grouped:
                grouped[name]=dict(name=name,neon_kg_s_per_air_kg_s=0.,circuit=stage['circuit'])
            grouped[name]['neon_kg_s_per_air_kg_s']+=y*stage['neon_kg_per_kg']
    return list(grouped.values())


def boundary(branch):
    n=branch['circuit']['nodes']
    return dict(hot_K=n['3']['T_K'],hot_Pa=n['3']['P_Pa'],
                cold_K=n['6']['T_K'],cold_Pa=n['6']['P_Pa'])


def size_branch(branch,core,eff):
    r=Recuperator(core).size(eff,**boundary(branch))
    r.update(name=branch['name'],neon_kg_s_per_air_kg_s=branch['neon_kg_s_per_air_kg_s'])
    # Normalize solves to 1 kg/s Neon, then replicate channels, metal and fluid.
    f=branch['neon_kg_s_per_air_kg_s']
    r['per_air_kg_s']={k:r[k]*f for k in ('core_metal_kg','core_m3','neon_inventory_kg','heat_W','local_UA_W_K','cross_section_m2')}
    return r


def main():
    ap=argparse.ArgumentParser()
    ap.add_argument('--family',choices=('one_bar','five_bar','high_effectiveness','sensitivity'),required=True)
    ap.add_argument('--output',type=Path)
    a=ap.parse_args()
    output=a.output or HERE/f'recuperator_{a.family}.json'
    if output.exists():raise FileExistsError('Preserve evidence; choose a new output')
    def stop(*_):raise TimeoutError('300-second component budget')
    signal.signal(signal.SIGALRM,stop);signal.alarm(300)
    started=time.monotonic()
    pressure=1e5 if a.family=='one_bar' else 5e5
    eff=.995 if a.family=='high_effectiveness' else .98
    source=evaluate(pressure,effectiveness=eff,samples=51)
    grouped=branches(source)
    rows=[]
    if a.family=='sensitivity':
        n2=next(b for b in grouped if b['name']=='Nitrogen_condense')
        configs=[('mass_flux_4',Core(mass_flux_kg_m2_s=4)),
                 ('mass_flux_8',Core()),('mass_flux_12',Core(mass_flux_kg_m2_s=12)),
                 ('mass_flux_16',Core(mass_flux_kg_m2_s=16)),
                 ('no_axial_conduction',Core(axial_conduction_factor=0)),
                 ('metal_k_75',Core(metal_k_W_m_K=75)),
                 ('metal_k_250',Core(metal_k_W_m_K=250)),
                 ('gas_k_80pct',Core(gas_k_factor=.8)),
                 ('gas_k_120pct',Core(gas_k_factor=1.2)),
                 ('mu_120pct',Core(mu_factor=1.2))]
        for label,c in configs:
            row=size_branch(n2,c,eff);row['case']=label;rows.append(row)
            print(label,row['core_metal_kg'],row['pressure_drops_Pa'],flush=True)
    else:
        for b in grouped:
            row=size_branch(b,Core(),eff);rows.append(row)
            print(row['name'],row['core_metal_kg'],row['length_m'],flush=True)
    nominal=next(r for r in rows if r['name']=='Nitrogen_condense' and r['core']['mass_flux_kg_m2_s']==8)
    fine=Recuperator(Core(**nominal['core'])).solve(nominal['length_m'],
        **boundary(next(b for b in grouped if b['name']=='Nitrogen_condense')),
        tolerance=2e-7,samples=401)
    delta={k:(fine[k]/nominal[k]-1) for k in ('heat_W','local_UA_W_K','neon_inventory_kg')}
    delta['pressure_drop_relative']=max(abs(np.array(fine['pressure_drops_Pa'])/nominal['pressure_drops_Pa']-1))
    digest=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
    result=dict(family=a.family,product_pressure_Pa=pressure,warm_K=400.,target_effectiveness=eff,
        qualified=False,primary_model_changed=False,new_payoff_days=None,
        scope='Straight-fin recuperator CORE only; homogeneous scaling per kg/s air. Not Chang serrated-fin performance or a complete refrigerator.',
        transport='Bich et al. 1990 dilute-gas Table 6; dense-gas transport unqualified. Real HEOS thermodynamics.',
        cases=rows,refinement=delta,properties_version=CP.get_global_param_string('version'),
        source_files={str(p):digest(p) for p in (HERE/'recuperator.py',HERE/'recuperator_report.py',HERE/'pressure_train.py',HERE/'product_train.py',HERE/'brayton.py')},
        seconds=time.monotonic()-started)
    if a.family!='sensitivity':
        result['totals_per_air_kg_s']={k:sum(r['per_air_kg_s'][k] for r in rows) for k in rows[0]['per_air_kg_s']}
    output.write_text(json.dumps(result,indent=2)+'\n')
    signal.alarm(0)
    print(json.dumps({k:v for k,v in result.items() if k not in ('cases','source_files')},indent=2))


if __name__=='__main__':main()
