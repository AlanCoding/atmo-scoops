"""Cold-circuit recovery versus recuperator size at common process boundaries."""
import argparse,json
from pathlib import Path
import CoolProp.CoolProp as CP
from .product_train import FLUIDS,phase,cold_branch,circuit_at,exchanger

Y=(.755,.232,.013)


def evaluate(warm_K=400.,feed_K=400.,effectiveness=.98,loss_fraction=.01):
    circuits=[];electric=0.;UA=0.;total_heat=0.;neon=0.
    for i,f in enumerate(FLUIDS):
        b=cold_branch(f,warm_K,effectiveness=effectiveness,loss_fraction=loss_fraction)
        e=exchanger(b,130.);flow=Y[i]*e['neon_kg_per_kg_product']
        electric+=Y[i]*e['electric_J_kg_product'];total_heat+=Y[i]*e['heat_J_kg_product']
        UA+=flow*b['recuperator_UA_per_kg_s'];neon+=flow
        circuits.append(dict(level=f,COP=b['COP'],neon_kg_s_per_air_kg_s=flow,pressure_ratio=b['nodes']['2']['P_Pa']/b['nodes']['1']['P_Pa']))
    for start,end in ((feed_K,200.),(200.,130.)):
        b=circuit_at(warm_K,end-5,end-2,effectiveness=effectiveness,loss_fraction=loss_fraction)
        heat=sum(y*(CP.PropsSI('H','P',1e5,'T',start,f)-CP.PropsSI('H','P',1e5,'T',end,f)) for y,f in zip(Y,FLUIDS))
        flow=heat/b['cold_J_kg'];electric+=heat/b['COP'];total_heat+=heat;neon+=flow
        UA+=flow*b['recuperator_UA_per_kg_s']
        circuits.append(dict(level=f'{end:g}K',COP=b['COP'],neon_kg_s_per_air_kg_s=flow,pressure_ratio=b['nodes']['2']['P_Pa']/b['nodes']['1']['P_Pa']))
    return dict(effectiveness=effectiveness,loss_fraction=loss_fraction,warm_K=warm_K,feed_K=feed_K,
                electric_J_kg_air=electric,cold_heat_J_kg_air=total_heat,
                recuperator_UA_W_K_per_air_kg_s=UA,neon_kg_s_per_air_kg_s=neon,circuits=circuits)


def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,default=Path('investigations/cryogenic_process/product_sensitivity.json'));a=p.parse_args()
    if a.output.exists():raise FileExistsError('Preserve evidence; choose a new output')
    r=[evaluate(effectiveness=e,loss_fraction=l) for l in (0.,.01,.03) for e in (.98,.995,.999)]
    a.output.write_text(json.dumps(dict(cases=r,scope='Fixed process/temperature sensitivity; no hardware fit or new cycle.'),indent=2)+'\n')
    for v in r:print(v['effectiveness'],v['loss_fraction'],v['electric_J_kg_air']/1e6,v['recuperator_UA_W_K_per_air_kg_s']/1e6)

if __name__=='__main__':main()
