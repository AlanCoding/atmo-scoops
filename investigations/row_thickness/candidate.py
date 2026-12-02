"""Offline thickness correction on the new bulk-only candidate's actual pass."""
import json
import numpy as np
from scipy.optimize import brentq
from scipy.integrate import quad
from atmo_scoops.transient.io import read_result
from investigations.front_rack_tip.axial import cp
from .calculate import Experiment,HERE


def main():
    r=read_result('.local-artifacts/row_thickness/tight.json.gz');ex=Experiment(r,dt=1.)
    t=ex.bank['thickness_m'];n=ex.bank['row_count']
    result=dict(source='bulk_search/tight.json',pitch_mm=ex.bank['pitch_m']*1000,
                row_length_m=ex.bank['rack_depth_m']/n,uniform=ex.run([t]*n))
    for target in (1000.,950.):
        thick=brentq(lambda v:ex.run([v])['peak_K'][0]-target,t,3*t,xtol=1e-9)
        widths=[thick]+[(n*t-thick)/(n-1)]*(n-1)
        if min(widths)<.0002:raise ValueError('Redistribution violates retained thickness floor')
        graded=ex.run(widths);c=r['inputs']['capabilities'];g=ex.rows(widths,1.)[0]
        graded['first_row_cooldown_s']=g['mass_kg']/g['wetted_m2']/c['rack_view']*quad(
            lambda T:float(cp(T))/(.8*5.670374419e-8*T**4-c['environment_W_m2']),ex.initial,graded['peak_K'][0])[0]
        graded['through_thickness_diffusion_s']=(widths[0]/2)**2/(40/(3210*float(cp(target))))
        result[f'graded_{int(target)}']=graded
    result['hydraulics_uniform']=ex.hydraulics([t]*n,1.)
    result['hydraulics_graded_950']=ex.hydraulics(np.array(result['graded_950']['thickness_mm'])/1000,1.)
    c=r['inputs']['capabilities'];diff=(result['hydraulics_graded_950']['ideal_friction_work_MJ']-result['hydraulics_uniform']['ideal_friction_work_MJ'])/(c['eta_motor']*c['eta_compressor'])
    total=float(np.trapezoid(r['history']['load_MW'],r['time_s']))
    result.update(incremental_electrical_work_proxy_MJ=diff,cycle_electric_load_MJ=total,
                  incremental_cycle_energy_fraction=diff/total,
                  scope='Offline grading and hydraulic estimate only; primary payoff excludes this small correction. Absolute pressure losses remain a power-only surrogate.')
    (HERE/'candidate.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))


if __name__=='__main__':main()
