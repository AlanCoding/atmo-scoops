"""Reproducible finite-radiator hardware/transport trade; no new payoff credit."""
from dataclasses import asdict,replace
import hashlib,json,math
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from investigations.thermal_recovery.radiator import Panel,Radiator
from investigations.model_evidence.archive import environment

HERE=Path('investigations/thermal_recovery')
PEAK=441.049407


def main():
    p=Panel();cases={}
    designs={
        'reference':p,
        'close_tubes':replace(p,pitch_m=.05),
        'wide_tubes':replace(p,pitch_m=.2),
        'thick_fin':replace(p,fin_m=.001),
        'wide_thick':replace(p,pitch_m=.2,fin_m=.001),
        'low_flow':replace(p,flow_kg_s=450.),
        'high_flow':replace(p,flow_kg_s=1800.),
        'weak_bond':replace(p,contact_W_m2_K=1000.),
        'high_emissivity':replace(p,emissivity=.95),
        'low_view':replace(p,view=.5),
        'heavy_support':replace(p,support_kg_m2=5.),
    }
    for name,panel in designs.items():
        rad=Radiator(panel);values={}
        for T in (340.,400.,PEAK,450.):
            try: values[str(T)]=rad.evaluate(T)
            except ValueError as e: values[str(T)]={'unsupported':str(e)}
        cases[name]=dict(inputs=asdict(panel),states=values)
    ref=cases['reference']['states'][str(PEAK)]
    target=ref['ideal_W'];matched={}
    for name in ('reference','thick_fin','wide_thick'):
        basis=designs[name]
        def result(A):return Radiator(replace(basis,area_m2=A)).evaluate(PEAK)
        root=brentq(lambda A:result(A)['net_store_cooling_W']-target,p.area_m2,4*p.area_m2,xtol=.01)
        # Integer branch geometry: choose the next complete branch above the target.
        A=(math.floor(root/(basis.pitch_m*basis.path_m))+1)*basis.pitch_m*basis.path_m
        row=result(A)
        if row['net_store_cooling_W']<target: raise ValueError('Matched-area bracket failed')
        matched[name]=dict(target_net_W=target,inputs=asdict(replace(basis,area_m2=A)),result=row)
    refined=Radiator(nodes=64).evaluate(PEAK,rtol=2e-10)
    report=dict(inputs=asdict(p),cases=cases,matched_peak=matched,refined=refined,
        refinement_relative_heat=(refined['radiated_W']/ref['radiated_W']-1),
        original_primary_allowance=dict(radiator_kg=p.area_m2*10,package_m3=p.area_m2*.02),
        source={str(f):hashlib.sha256(f.read_bytes()).hexdigest() for f in [HERE/'radiator.py',HERE/'radiator_screen.py',Path('investigations/propulsion_calibration/coupled_basis.json')]},
        environment=environment(),meaning='Steady component comparison. No whole-cycle payoff or qualified deployment credit.')
    (HERE/'radiator_results.json').write_text(json.dumps(report,indent=2)+'\n')
    fig,axes=plt.subplots(1,2,figsize=(12,4.8),constrained_layout=True)
    r=ref['axial']
    for key,label in [('temperature_K','Water'),('root_K','Fin at tube'),('tip_K','Fin midway between tubes')]:
        axes[0].plot(r['x_m'],r[key],label=label)
    axes[0].set(xlabel='Distance along 20 m coolant branch, m',ylabel='Temperature, K')
    axes[0].legend(fontsize=9);axes[0].grid(alpha=.2)
    names=['close_tubes','reference','wide_tubes','thick_fin','wide_thick']
    labels=['50 mm / 0.3 mm','100 mm / 0.3 mm','200 mm / 0.3 mm','100 mm / 1 mm','200 mm / 1 mm']
    for name,label in zip(names,labels):
        row=cases[name]['states'][str(PEAK)]
        axes[1].scatter(row['hardware']['total_kg']/1000,row['net_store_cooling_W']/1e6,s=35)
        axes[1].annotate(label,(row['hardware']['total_kg']/1000,row['net_store_cooling_W']/1e6),xytext=(4,5),textcoords='offset points',fontsize=8)
    axes[1].axhline(target/1e6,ls='--',color='#777777',label='Original isothermal-area estimate')
    axes[1].set(xlabel='Declared installed radiator + loop mass, t',ylabel='Net cooling after pump heat, MW',ylim=(35,108),xlim=(160,350))
    axes[1].legend(fontsize=8,loc='upper left');axes[1].grid(alpha=.2)
    fig.suptitle('Finite radiator transport at 441 K inlet\nLabels: tube pitch / fin thickness; 35,906 m² physical area, two emitting faces',fontsize=12)
    fig.savefig(HERE/'radiator_transport.png',dpi=180);plt.close(fig)
    print(json.dumps(dict(reference={k:ref[k] for k in ('radiated_W','pump_W','heat_fraction','outlet_K')},
        matched={n:dict(area=r['result']['hardware']['physical_area_m2'],mass=r['result']['hardware']['total_kg']) for n,r in matched.items()},
        refinement=report['refinement_relative_heat']),indent=2))


if __name__=='__main__':main()
