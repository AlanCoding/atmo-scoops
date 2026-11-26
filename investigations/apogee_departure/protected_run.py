"""Bounded protected-carrier sensitivity, not a complete delivery mission."""
from dataclasses import replace
import hashlib,json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from .protected import Carrier,fly


def main():
    here=Path('investigations/apogee_departure');rows=[];curves={}
    for fraction in (.5,.8):
        for beta in (100.,1000.,10000.):
            r=fly(Carrier(power_mass_fraction=fraction,ballistic_kg_m2=beta))
            name=f'f{fraction:g}_b{beta:g}'
            curves[name]={k:r.pop(k) for k in ('time_s','altitude_km','mass_fraction')}
            r['name']=name;rows.append(r)
            print(name,r['elapsed_s']/3600,r['termination'],[p['altitude_km'] for p in r['perigees']],flush=True)
    fine=fly(Carrier(step_s=10.));nominal=next(r for r in rows if r['name']=='f0.8_b1000')
    fine={k:v for k,v in fine.items() if k not in ('time_s','altitude_km','mass_fraction')}
    result=dict(cases=rows,fine=fine,refinement=dict(elapsed_difference_s=fine['elapsed_s']-nominal['elapsed_s'],
        first_perigee_difference_km=fine['perigees'][0]['altitude_km']-nominal['perigees'][0]['altitude_km']),
        qualified=False,delivered_payoff_days=None,
        assumptions=['Protected stowed carrier explicitly replaces unprotected 250 km first-return requirement',
            'Inherited favorable electric-propulsion mass/efficiency; explicit normalized power, propellant and remaining mass allocations',
            'Full sunlight available above 400 km; no eclipse, Sun pointing, deployment energy, thermal system or validated shield',
            'Reference atmosphere, Earth corotation, 99.3513 deg inclination; no J2 or density weather',
            'Beta is initial mass/(Cd projected area), a declared sensitivity independent of an engineered geometry',
            'Stop at osculating 250 km perigee, not 2000 km circularization or return to pickup'],
        source_files={str(here/n):hashlib.sha256((here/n).read_bytes()).hexdigest() for n in ('protected.py','model.py','protected_run.py')})
    (here/'protected_results.json').write_text(json.dumps(result,indent=2)+'\n')
    np.savez_compressed(here/'protected_curves.npz',**{name+'_'+k:v for name,c in curves.items() for k,v in c.items()})
    fig,axes=plt.subplots(1,2,figsize=(11,4.8),layout='constrained')
    for r in rows:
        c=curves[r['name']];label=f'Power fraction {r["inputs"]["power_mass_fraction"]:.1f}, β={r["inputs"]["ballistic_kg_m2"]:g}'
        axes[0].plot(c['time_s']/3600,c['altitude_km'],label=label)
        axes[1].plot([p['time_s']/3600 for p in r['perigees']],[p['altitude_km'] for p in r['perigees']],'-o',label=label)
    axes[0].set(xlabel='Hours after apogee pickup',ylabel='Altitude (km)',title='Finite thrust over several orbits')
    axes[1].axhline(250,color='black',ls=':',label='Target osculating perigee')
    axes[1].set(xlabel='Hours after pickup',ylabel='Actual return perigee (km)',title='Atmospheric returns must be tolerated')
    for ax in axes:ax.grid(alpha=.2)
    axes[0].legend(fontsize=7);fig.suptitle('Protected-carrier clearance sensitivity — no delivered payoff')
    fig.savefig(here/'protected.png',dpi=150);plt.close(fig)


if __name__=='__main__':main()
