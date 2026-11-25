"""Bounded offline heat-localization scenarios from the current saved cycle."""
import gzip,json
from pathlib import Path
import numpy as np
from atmo_scoops.transient.io import read_result
from atmo_scoops.transient.hardware import compile_hardware
from atmo_scoops.transient.inputs import read_config
from investigations.front_rack_tip.axial import simulate
SOURCE='results/transient/reduced_optimization/dynamic_skin_closed/replay.json.gz'

def main():
    r=read_result(SOURCE);g=r['hardware']['geometry'][0];h=compile_hardware(*read_config(r['inputs']))
    grid=np.arange(-300.,600.001,.25)
    bulk=np.interp(grid,r['time_s'],np.asarray(r['history']['rack_K'])[:,0])
    f=h['forcing'];incident=.5*np.asarray(f['supply'])/g['frontal_m2']*np.asarray(f['speed'])**2
    flux=np.interp(grid,f['time'],incident)
    kwargs=dict(mass_kg=g['mass_kg'],row_length_m=g['rack_depth_m']/g['row_count'],edge_area_m2=g['frontal_m2']*(1-g['porosity']),rows=g['row_count'])
    cases={}
    for fraction in (0.,.01,.03,.1,.3,1.):
        cases[str(fraction)]=simulate(grid,bulk,fraction*flux,**kwargs,nodes=512,dt=.5)
    resolution=[]
    for nodes,dt in [(128,1.),(256,.5),(512,.25),(1024,.125)]:
        a=simulate(grid,bulk,.1*flux,**kwargs,nodes=nodes,dt=dt)
        resolution.append({key:a[key] for key in ['nodes','dt_s','maximum_edge_K','maximum_energy_residual_J']})
    conductivity=[]
    for k in (20.,40.,80.):
        a=simulate(grid,bulk,.1*flux,**kwargs,nodes=512,dt=.5,k=k)
        conductivity.append({key:a[key] for key in ['k_W_m_K','maximum_edge_K','maximum_energy_residual_J']})
    report=dict(source=SOURCE,geometry=kwargs,peak_free_stream_kinetic_flux_W_m2=float(flux.max()),
        interpretation='Prescribed redistribution of saved heat, not a predicted edge heat flux or coupled-gas solution',cases=cases,resolution=resolution,conductivity=conductivity)
    folder=Path(__file__).parent
    with gzip.open(folder/'axial_results.json.gz','wt') as stream:json.dump(report,stream)
    summary={key:value for key,value in report.items() if key!='cases'}
    summary['cases']={factor:{key:value for key,value in case.items() if not isinstance(value,list)} for factor,case in cases.items()}
    from atmo_scoops.transient.porous import viscosity
    j=int(np.argmax(f['supply']));T=float(f['temperature'][j]);v=float(f['speed'][j]);rho=float(f['supply'][j])/g['frontal_m2']/v
    mean_path=viscosity(T)/(rho*287.*T)*np.sqrt(np.pi*287.*T/2)
    thickness=r['inputs']['design']['plate_thickness_m'][0]
    summary['freestream_edge_regime']=dict(mean_free_path_m=mean_path,thickness_m=thickness,Kn_half_thickness=2*mean_path/thickness,note='Free-stream screen only; post-shock edge conditions remain unknown')
    (folder/'axial_summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    import matplotlib;matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    fig,(ax,bx)=plt.subplots(2,1,figsize=(10,8),layout='constrained')
    ax.plot(grid/60,bulk,'k--',label='Saved bulk temperature')
    for fraction,a in cases.items():
        if fraction!='0.0':ax.plot(np.array(a['time_s'])/60,a['edge_K'],label=f'Edge deposition factor {fraction}')
    ax.axhline(1000,color='gray',ls=':',label='Current study cap (not melting)');ax.set(xlabel='Minutes from perigee',ylabel='Temperature (K)',title='Prescribed edge heating: same total rack energy');ax.legend(fontsize=8);ax.grid(alpha=.2)
    a=cases['0.1'];bx.plot(a['cell_centers_m'],a['cell_peak_K']);bx.set(xlabel='Distance behind first edge (m)',ylabel='Maximum cell temperature (K)',xlim=(0,.2),title='Axial penetration — deposition factor 0.1');bx.grid(alpha=.2)
    fig.savefig(folder/'axial.png',dpi=140);plt.close(fig)
    print(json.dumps(dict(peaks={key:a['maximum_edge_K'] for key,a in cases.items()},resolution=resolution,conductivity=conductivity),indent=2))
if __name__=='__main__':main()
