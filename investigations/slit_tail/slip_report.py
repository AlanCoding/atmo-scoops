"""Compare slip and paid passage enlargement at unchanged saved gas states."""
import copy,hashlib,json,math
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from atmo_scoops.transient.io import read_result
from atmo_scoops.transient.inputs import read_config
from atmo_scoops.transient.thermo import properties,Y
from atmo_scoops.transient.porous import viscosity
from atmo_scoops.transient.slit import pump as no_slip
from investigations.slit_tail.slip import pump as slip,sigma

HERE=Path('investigations/slit_tail')
SOURCE=Path('results/transient/slit_table/front_1.3_1e-08')


def main():
    raw=read_result(SOURCE/'cycle.json.gz');d,c=read_config(json.loads((SOURCE/'input.json').read_text())['config'])
    th=properties();th.table_enabled=True;R=float(Y@th.R)
    t=np.asarray(raw['time_s']);h=raw['history'];grid=np.arange(-180.,180.01,1.)
    P=np.array(h['pressure_Pa']);T=np.array(h['gas_K']);inc=np.interp(grid,t,h['incident_kg_s'])
    sampled={k:np.array([np.interp(grid,t,a[:,i]) for i in range(5)]).T for k,a in [('pressure_Pa',P),('gas_K',T)]}
    out=dict(source_input_sha256=hashlib.sha256((SOURCE/'input.json').read_bytes()).hexdigest(),
             source_summary_sha256=hashlib.sha256((SOURCE/'summary.json').read_bytes()).hexdigest(),
             source_trajectory_sha256=hashlib.sha256((SOURCE/'cycle.json.gz').read_bytes()).hexdigest(),
             scope='Full-speed conditional capacity at imposed source chamber states; NOT a capture or payoff rerun.',
             time_s=grid.tolist(),incident_kg_s=inc.tolist(),source_states={k:v.tolist() for k,v in sampled.items()},cases={})
    for name,scale,alpha in [('no_slip',1,None),('slip_diffuse',1,1.),('slip_alpha_0.8',1,.8),
                              ('wider_2_no_slip',2,None),('wider_4_no_slip',4,None)]:
        g=copy.deepcopy(raw['hardware']['geometry'][0]);old=g.copy()
        # Same mass, plate thickness, broad-face area and frontal envelope.
        # More rows preserve the OLD effective thermal gap as a hypothesis only.
        g['gap_m']=scale*(old['gap_m']+old['thickness_m'])-old['thickness_m']
        g['rack_depth_m']*=scale;g['row_count']*=scale
        g['porosity']=g['gap_m']/(g['gap_m']+g['thickness_m'])
        records=[]
        for j in range(len(grid)):
            p=sampled['pressure_Pa'][j,0];T0=sampled['gas_K'][j,0];pout=sampled['pressure_Pa'][j,1]
            args=(p,T0,pout,R,Y,g,d.suction_m3_s[0],d.head_J_kg[0],d.motor_MW[0]*1e6,
                  c.eta_motor,c.eta_compressor,th,d.cutoff_Pa,c.rack_loss_multiplier,viscosity(T0))
            if alpha is None:
                f,ps,w,info=no_slip(*args)
                row=dict(flow_kg_s=f,suction_Pa=ps,work_J_kg=w,Kn=info['Kn'],Re=info['Re'],Mach=info['pore_Mach'],
                         developed_length_ratio=info.get('developed_length_ratio',0.))
            else:row=slip(*args,accommodation=alpha)
            records.append(row)
        keys=('flow_kg_s','suction_Pa','work_J_kg','Kn','Re','Mach','developed_length_ratio')
        traces={k:[float(row.get(k,0.)) for row in records] for k in keys}
        out['cases'][name]=dict(gap_m=g['gap_m'],depth_m=g['rack_depth_m'],rows=g['row_count'],
            porosity=g['porosity'],extra_envelope_m3=(g['rack_depth_m']-old['rack_depth_m'])*g['frontal_m2'],
            thermal_gap_if_equivalent_m=(g['gap_m']+g['thickness_m'])/g['row_count']-g['thickness_m'],**traces)
    checks=[]
    # Independent hard-sphere Boltzmann data, transcribed from 1998 review
    # Table 2 (Ohwada/Sone/Aoki 1989), viscosity-normalized delta convention.
    for delta,G in [(.0393,2.2958),(.0982,1.9556),(.196,1.7498),(.393,1.5982),
                    (.785,1.5148),(.982,1.5066),(1.96,1.5602),(3.93,1.7998),(7.85,2.386)]:
        approx=delta/6+sigma()
        checks.append(dict(delta=delta,Kn=math.sqrt(math.pi)/(2*delta),Boltzmann_G=G,
                           first_order_G=approx,relative_error=approx/G-1))
    out['Boltzmann_comparison']=checks
    out['check_times']={str(ts):{name:{k:v[k][int(ts+180)] for k in keys} for name,v in out['cases'].items()}
                        for ts in [0,60,90,120,150,180]}
    a=out['cases']['no_slip'];b=out['cases']['slip_diffuse']
    gain=np.array(b['flow_kg_s'])/np.maximum(a['flow_kg_s'],1e-30)-1
    screen=(np.array(b['Kn'])<=.1)&(np.array(b['Mach'])<.3)
    out['comparison']=dict(maximum_gain_in_Kn_Mach_screen=float(max(gain[screen])),
        full_speed_capacity_integral_old_kg=float(np.trapezoid(a['flow_kg_s'],grid)),
        full_speed_capacity_integral_slip_kg=float(np.trapezoid(b['flow_kg_s'],grid)),
        warning='Capacity integrals are not collected inventory; no state, energy or closure feedback was solved.')
    (HERE/'slip_results.json').write_text(json.dumps(out,indent=2)+'\n')
    fig,axes=plt.subplots(3,1,figsize=(10,9),sharex=True,constrained_layout=True)
    colors=['#777777','#267da2','#a85a31','#579b42','#775bad']
    for (name,v),color in zip(out['cases'].items(),colors):
        label=name.replace('_',' ')
        axes[0].plot(grid/60,v['flow_kg_s'],label=label,color=color)
        axes[1].plot(grid/60,np.array(v['suction_Pa'])/sampled['pressure_Pa'][:,0],color=color)
    axes[0].plot(grid/60,inc,'k:',label='Incident atmosphere');axes[0].legend(ncol=2,fontsize=9)
    axes[2].plot(grid/60,b['Kn'],label='Slip solution Kn',color=colors[1]);axes[2].axhline(.1,color='black',ls=':',label='First-order slip screen')
    axes[2].set_yscale('log');axes[2].legend(fontsize=9)
    axes[0].set_ylabel('Conditional bank capacity, kg/s');axes[1].set_ylabel('Suction / chamber pressure');axes[2].set_ylabel('Kn based on gap');axes[2].set_xlabel('Minutes from perigee')
    for ax in axes:ax.grid(alpha=.2);ax.axvline(0,color='#777777',lw=.7)
    fig.suptitle('Slip is a limited correction; wider passages change the hydraulic capacity\nFixed saved temperatures and pressures — not new collection histories',fontsize=12)
    fig.savefig(HERE/'slip_capacity.png',dpi=170);plt.close(fig)
    print(json.dumps(dict(points=out['check_times'],comparison=out['comparison']),indent=2))


if __name__=='__main__':main()
