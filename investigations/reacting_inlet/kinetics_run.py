import argparse,hashlib,json,time
from pathlib import Path
import numpy as np
import cantera as ct
from .kinetics import hot_state,batch

HERE=Path(__file__).parent


def main():
    p=argparse.ArgumentParser();p.add_argument('--output-root',type=Path,default=HERE);a=p.parse_args()
    output=a.output_root/'kinetics_results.json';curves=a.output_root/'kinetics_curves'
    if output.exists() or curves.exists():raise FileExistsError('Preserve completed evidence; choose a fresh output root')
    a.output_root.mkdir(parents=True,exist_ok=True)
    initial=hot_state();rows=[];start=time.monotonic()
    scenarios=[(T,d,False,1e-9,None) for T in (1000.,2000.,3000.) for d in (1.,10.)]
    scenarios += [(1000.,1.,True,1e-9,None),(1000.,1.,False,1e-11,None),(1000.,1.,True,1e-11,None)]
    scenarios += [(T,1.,False,1e-9,initial['P_Pa']) for T in (1000.,2000.,3000.)]
    scenarios += [(1000.,1.,False,1e-11,initial['P_Pa'])]
    for T,d,adiabatic,rtol,P in scenarios:
        r=batch(initial,T,density_factor=d,adiabatic=adiabatic,rtol=rtol,constant_pressure_Pa=P)
        boundary=f'rho{d:g}' if P is None else 'held_pressure'
        label=f"T{T:g}_{boundary}_{'adiabatic' if adiabatic else 'isothermal'}_{rtol:g}"
        arrays={k:np.asarray(r.pop(k)) for k in ('time_s','Y','temperature_K','pressure_Pa','removed_MJ_kg','specific_volume_m3_kg')}
        path=curves/f'{label}.npz';path.parent.mkdir(exist_ok=True)
        np.savez_compressed(path,**arrays);r.update(label=label,curve=str(path),curve_sha256=hashlib.sha256(path.read_bytes()).hexdigest())
        rows.append(r)
        print(label,r['oxygen_half_time_s'],r['nitrogen_half_time_s'],r['final_T_K'],flush=True)
    data=next(Path(p)/'airNASA9.yaml' for p in ct.get_data_directories() if (Path(p)/'airNASA9.yaml').exists())
    result=dict(cases=rows,seconds=time.monotonic()-start,cantera_version=ct.__version__,
        rates_source='https://github.com/su2code/SU2/blob/7048fd35f56d4bf52e586429d6746a36a10255f8/SU2_CFD/src/fluid/CSU2TCLib.cpp',
        data_sha256=hashlib.sha256(data.read_bytes()).hexdigest(),
        code_sha256={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (HERE/'kinetics.py',Path('atmo_scoops/transient/jacobian.py'))},
        qualified=False,primary_model_changed=False,
        scope='Neutral Air-5 single-temperature fixed-volume and held-pressure quench batches. No shock relaxation, wall catalysis, transport, oxidation, lifetime or capture prediction.')
    output.write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':main()
