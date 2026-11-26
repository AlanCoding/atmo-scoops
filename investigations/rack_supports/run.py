"""Saved-cycle support demands; no changes to cycle hardware or payoff."""
import json,math
from pathlib import Path
import numpy as np
from investigations.model_evidence.archive import digest
from atmo_scoops.transient.io import read_result
from .materials import properties,strain
from .model import restrained_sheet,plate_buckling,time_above

HERE=Path('investigations/rack_supports')
SOURCE=Path('results/transient/warm_coupled/refined15/cycle.json.gz')


def inputs():
    meta=HERE/'input.json';curves=HERE/'input.npz'
    if not meta.exists():
        r=read_result(SOURCE)
        np.savez_compressed(curves,time_s=r['time_s'],rack_K=r['history']['rack_K'])
        t=r['time_s']
        meta.write_text(json.dumps(dict(source=str(SOURCE),source_sha256=digest(SOURCE),curves_sha256=digest(curves),
            geometry=r['hardware']['geometry'],materials=r['inputs']['design']['materials'],
            period_s=t[-1]-t[0],conditional_days=r['diagnostic_payoff_days'],
            scope='Thermal history from the conditional finite-warm-loop development case, not published v1.0.1.'),indent=2)+'\n')
    m=json.loads(meta.read_text())
    if digest(curves)!=m['curves_sha256']:raise ValueError('Saved thermal history changed')
    return m,dict(np.load(curves))


def main():
    meta,h=inputs();t=h['time_s'];T=h['rack_K'];rows=[]
    cycles=meta['conditional_days']*86400/meta['period_s']
    for i,(name,g) in enumerate(zip(meta['materials'],meta['geometry'])):
        hot=float(max(T[:,i]));cold=float(T[0,i]);mat=properties(name,hot);eps=strain(name,hot,cold)
        # A favorable construction: both axial edges of each interrupted row
        # support it continuously. The long loaded direction runs across the bore.
        width=g['rack_depth_m']/g['row_count'];span=2*math.sqrt(g['frontal_m2']/math.pi);thickness=g['thickness_m']
        full=restrained_sheet(mat['E_Pa'],thickness,width,span,eps,spring_N_m=math.inf)
        buckling=plate_buckling(mat['E_Pa'],mat['nu'],thickness,width,span)
        limit=buckling['stress_Pa'];yield_stress=mat['yield_comparator_Pa']
        if yield_stress is not None:limit=min(limit,yield_stress)
        chi=min(1.,limit/abs(full['stress_Pa']))
        # Ratio is a diagnostic, not a new strength-qualified optimizer bound.
        spring=None if chi>=1 else chi/(1-chi)*full['sheet_stiffness_N_m']
        duration={str(C):time_above(t,T[:,i],C+273.15) for C in (160,200,250)}
        rows.append(dict(rack=i+1,material=name,start_K=cold,peak_K=hot,thickness_m=thickness,
            supported_row_width_m=width,loaded_span_m=span,free_strain=eps,free_extension_m=eps*span,
            expansion_per_m_mm=1000*eps,fully_restrained=full,elastic_plate_buckling=buckling,
            elastic_properties=mat,thickness_width_ratio=thickness/width,
            maximum_restraint_fraction_screen=chi,effective_mount_stiffness_ceiling_N_m=spring,
            exposure_per_cycle_s=duration,exposure_through_conditional_payoff_h={C:s*cycles/3600 for C,s in duration.items()}))
    result=dict(source=meta,cycles_at_conditional_payoff=cycles,racks=rows,
        code_sha256={str(p):digest(p) for p in HERE.glob('*.py')},
        qualified=False,payoff_days=None,
        scope='Cold-frame, elastic compatibility and favorable supported-edge buckling demands only. No support mass credit, aging/fatigue law, local shock stress or hardware qualification.')
    (HERE/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(rows,indent=2))


if __name__=='__main__':main()
