import argparse,hashlib,json
from pathlib import Path
import numpy as np
from atmo_scoops.orbit import R_EARTH
from .static_taper import configuration
from .work import phases

HERE=Path('investigations/tether_hardware');SOURCE=Path('investigations/tether_orbits/results.json')


def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,default=HERE/'results.json');a=p.parse_args()
    if a.output.exists():raise FileExistsError('Preserve completed evidence; choose a fresh output')
    src=json.loads(SOURCE.read_text());rows=[];curves={}
    # 24.3 cN/dtex = 2.43 MJ/kg raw-yarn tenacity. Factor 3 is an assumed
    # overall allowable reduction, not a qualification from the data sheet.
    for fam in src['cases']:
        if not fam['release_below_mother']:continue
        rm=R_EARTH+fam['mother_altitude_km']*1000;rd=R_EARTH+fam['capture_altitude_km']*1000
        payload=fam['trajectory']['final_mass_kg'];L=rm-rd
        for sf in (2.,3.,5.):
            for ratio in (.5,1.,2.,4.):
                r=configuration(rm,rd,rm+ratio*L,payload,specific_allowable_J_kg=2.43e6/sf)
                label=f"{fam['ratio'].replace(':','_')}_factor{sf:g}_upper{ratio:g}"
                arrays={k:r.pop(k) for k in ('radius_lower_m','tension_lower_N','radius_upper_m','tension_upper_N')}
                r.update(label=label,family=fam['ratio'],allowable_reduction=sf,upper_lower_length_ratio=ratio)
                r['source_mother_mass_kg']=fam['inputs']['mother_mass_kg']
                r['support_to_mother_mass_ratio']=r['added_support_mass_kg']/r['source_mother_mass_kg']
                if fam['ratio']=='5:4' and sf==3:
                    curves.update({label+'_'+k:v for k,v in arrays.items()})
                    fine=configuration(rm,rd,rm+ratio*L,payload,specific_allowable_J_kg=2.43e6/sf,samples=8001)
                    r['mass_refinement_relative']=abs(r['added_support_mass_kg']/fine['added_support_mass_kg']-1)
                rows.append(r)
    a.output.parent.mkdir(parents=True,exist_ok=True);cp=a.output.with_suffix('.npz');np.savez_compressed(cp,**curves)
    result=dict(source=str(SOURCE),source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        cases=rows,point_payload_actuator_work=[phases(f) for f in src['cases'] if f['release_below_mother']],curves=str(cp),curves_sha256=hashlib.sha256(cp.read_bytes()).hexdigest(),
        material_source='https://vectran.kuraray.com/en/properties/basic-physical-properties/',
        raw_yarn_tenacity_cN_dtex=24.3,raw_specific_strength_J_kg=2.43e6,density_kg_m3=1400.,
        primary_model_changed=False,qualified=False,
        warning='No complete sortie mass or payoff. Circular controlled-family capture only; not the recoiling-mother family. Bare-fiber taper excludes deployer, protection, joints, retrieval and dynamic loads.',
        code_sha256={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (HERE/'static_taper.py',HERE/'work.py',HERE/'run.py')})
    a.output.write_text(json.dumps(result,indent=2)+'\n')
    for r in rows:
        if r['family']=='5:4' and r['allowable_reduction']==3:
            print({k:r[k] for k in ('upper_lower_length_ratio','lower_length_m','lower_mass_kg','upper_mass_kg','counterweight_kg','anchor_tension_N','support_to_mother_mass_ratio','mass_refinement_relative')})

if __name__=='__main__':main()
