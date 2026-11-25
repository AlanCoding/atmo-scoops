"""Ideal prescribed-surface pulse; separate from achievable gas-side transfer."""
import argparse,json,time,signal
from pathlib import Path
import numpy as np
from scipy.integrate import solve_ivp
from atmo_scoops.pcm import MATERIALS
from .model import radial,temperature


def main():
    p=argparse.ArgumentParser();p.add_argument('material',choices=MATERIALS);p.add_argument('--radius-mm',type=float,default=4.5);p.add_argument('--cells',type=int,default=32);p.add_argument('--hot-K',type=float,default=520.);a=p.parse_args()
    out=Path(f'results/transient/pcm_accessibility/{a.material}_{a.radius_mm:g}mm_{a.cells}_{a.hot_K:g}K.json')
    if out.exists():raise FileExistsError('Preserve completed evidence')
    def limit(*_):raise TimeoutError('60-second ideal-surface pulse cap')
    signal.signal(signal.SIGALRM,limit);signal.alarm(60);start=time.monotonic();m=MATERIALS[a.material]
    cfg=dict(radius=a.radius_mm/1000,density=m.density_kg_m3,latent=m.latent_J_kg,
             conductivity=min(m.k_s_W_m_K,m.k_l_W_m_K),cp_s=m.cp_s_J_kg_K,
             cp_l=m.cp_l_J_kg_K,melt=m.melt_K,cells=a.cells)
    initial=m.cp_s_J_kg_K*(300-m.melt_K);result=dict(config=cfg,material=a.material,hot_K=a.hot_K,pulse_s=60.,recovery_s=1800.,
                scope='Prescribed core-surface temperature; ideal contact, fixed geometry, no convection. No shell/gas-side/radiator performance or payoff credit.')
    try:
        hot=radial(**cfg,initial_h=initial,boundary_temperature=lambda t:a.hot_K,duration=60.)
        cold=radial(**cfg,initial_h=hot['final_enthalpy_J_kg'],boundary_temperature=lambda t:300.,duration=1800.)
        G_over_m=4*cfg['conductivity']/(cfg['density']*cfg['radius']**2)
        lump=solve_ivp(lambda t,h:G_over_m*(a.hot_K-temperature(h,m.melt_K,m.latent_J_kg,m.cp_s_J_kg_K,m.cp_l_J_kg_K)),
                       (0,60),[initial],rtol=1e-9,atol=1e-6,max_step=.1)
        if not lump.success:raise RuntimeError(lump.message)
        H=float(lump.y[0,-1]);peak_melt=max(hot['mean_liquid_fraction'])
        result.update(hot=hot,cold=cold,absorbed_core_J_kg=hot['core_heat_J'][-1]/hot['core_mass_kg'],
                      lumped_absorbed_J_kg=H-initial,lumped_melt_fraction=float(np.clip(H/m.latent_J_kg,0,1)),
                      peak_mean_melt_fraction=peak_melt,
                      final_center_K=cold['center_K'][-1],final_mean_melt_fraction=cold['mean_liquid_fraction'][-1])
    except Exception as exc:result['error']=repr(exc)
    finally:signal.alarm(0)
    result['seconds']=time.monotonic()-start;out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(result,indent=2)+'\n')
    print({k:v for k,v in result.items() if k not in ('hot','cold','config')})
    if 'error' in result:raise SystemExit(1)


if __name__=='__main__':main()
