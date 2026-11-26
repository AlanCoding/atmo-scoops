"""Curated thermal histories, hydraulic bounds and installed-volume accounting."""
import json,math,hashlib,zipfile
from pathlib import Path
import numpy as np
from CoolProp import AbstractState,PT_INPUTS,QT_INPUTS
from investigations.model_evidence.archive import digest,environment
from .transient_radiator import Network,Inventory,Properties
from .radiator import Panel

HERE=Path('investigations/thermal_recovery');ROOT=Path('results/transient/warm_loop')
NAMES=['uncontrolled_replay']+[f'rated35_pass{i}' for i in range(1,6)]+['rated35_tight']+[f'refined_pass{i}' for i in range(1,6)]


def report():
    props=Properties();rows={};curves={};snapshots={};selected=None
    for name in NAMES:
        folder=ROOT/name;req=json.loads((folder/'input.json').read_text());s=json.loads((folder/'summary.json').read_text())
        if 'error' in s:raise ValueError('Unresolved component case '+name)
        n=Network(Panel(**req['panel']),Inventory(**req['inventory']),axial=req['axial'],transverse=req['transverse'],properties=props)
        data=np.load(folder/'profiles.npz');t=data['time_s'];y=data['states'];solid=y[:,n.solid].reshape(len(t),n.nx,n.ny+1)
        # Curated columns replace regenerable full spatial histories in Git.
        curves[name+'_time_s']=t;curves[name+'_fluid_K']=y[:,:n.nf]
        curves[name+'_pressure_MPa']=y[:,n.Pidx]
        curves[name+'_root_K']=solid[:,:,0];curves[name+'_tip_K']=solid[:,:,-1]
        curves[name+'_energy_residual_MJ']=data['energy_residual_MJ'];curves[name+'_water_mass_kg']=data['water_mass_kg']
        enddiff=y[-1]-y[0]
        s.update(max_fluid_endpoint_change_K=float(max(abs(enddiff[:n.nf]))),
                 max_solid_endpoint_change_K=float(max(abs(enddiff[n.solid]))),
                 endpoint_pressure_change_Pa=float(enddiff[n.Pidx]*1e6),full_profile_sha256=digest(folder/'profiles.npz'))
        rows[name]=s
        if name in ('rated35_pass5','refined_pass5'):
            water=AbstractState('HEOS','Water');maxrho=maxcp=maxmach=maxpump=0.;boil=float('inf');maxhead=0.
            for state in y[::10]:
                _,q=n.transport(state);P=state[n.Pidx]*1e6;dp=q['drop_Pa'];maxpump=max(maxpump,q['pump_W']);maxhead=max(maxhead,dp)
                hottest=max(state[:n.nf]);water.update(QT_INPUTS,0,hottest);boil=min(boil,P-dp-water.p())
                for T in (min(state[:n.nf]),hottest):
                    water.update(PT_INPUTS,P,T);rho=water.rhomass();cp=water.cpmass()
                    maxmach=max(maxmach,n.p.flow_kg_s/(rho*math.pi*n.p.header_inner_m**2/4)/water.speed_sound())
                    for pp in (P-dp,P+dp):
                        water.update(PT_INPUTS,pp,T)
                        maxrho=max(maxrho,abs(water.rhomass()/rho-1));maxcp=max(maxcp,abs(water.cpmass()/cp-1))
            rad=n.rad.hardware(maxpump);s.update(conservative_boiling_margin_Pa=boil,
                pressure_offset_density_relative_bound=maxrho,pressure_offset_cp_relative_bound=maxcp,
                header_Mach_bound=maxmach,peak_pump_W=maxpump,max_hydraulic_drop_Pa=maxhead)
            masses=dict(store_water=n.inv.store_water_kg,store_nitrogen=n.gas_mass,
                store_pressure_skins=n.shell_mass,store_support_allowance=n.shell_mass*n.inv.support_fraction,
                **{'radiator_'+k:v for k,v in rad['masses_kg'].items()})
            package=dict(store_sphere_envelopes_m3=6/math.pi*(n.storeV+n.shellV),
                radiator_panel_stacks_m3=rad['panel_stack_m3'],header_cylinder_envelopes_m3=rad['header_cylinder_m3'])
            s['hardware']=dict(masses_kg=masses,total_kg=sum(masses.values()),packages_m3=package,
                package_total_m3=sum(package.values()),pump_connections_and_clearance_volume_complete=False,
                physical_radiator_m2=n.rad.area,emitting_faces_m2=2*n.rad.area,
                tank_module_outside_diameter_m=2*(3*(n.storeV+n.shellV)/(4*math.pi*n.inv.modules))**(1/3),
                tank_wall_m=((n.storeV+n.shellV)/n.storeV)**(1/3)*(3*n.storeV/(4*math.pi*n.inv.modules))**(1/3)-(3*n.storeV/(4*math.pi*n.inv.modules))**(1/3))
            j=int(np.argmax(y[:,0]));snapshots[name]=dict(time_s=float(t[j]),fluid_K=y[j,:n.nf].tolist(),
                solid_K=solid[j].tolist(),x_m=((np.arange(n.nx)+.5)*n.dx).tolist(),
                y_m=np.r_[0,(np.arange(n.ny)+.5)*n.dy].tolist())
            if name=='refined_pass5':selected=s
    outcome=dict(cases=rows,peak_snapshots=snapshots,
        time_refinement_peak_difference_K=rows['rated35_tight']['peak_store_K']-rows['rated35_pass1']['peak_store_K'],
        spatial_refinement_fifth_peak_difference_K=rows['refined_pass5']['peak_store_K']-rows['rated35_pass5']['peak_store_K'],
        qualified=False,operating_payoff_days=None,
        scope='Prescribed saved warm load; five explicit carried passes, no state reset. Not a coupled spacecraft or a new payoff.')
    (HERE/'transient_radiator_results.json').write_text(json.dumps(outcome,indent=2)+'\n')
    np.savez_compressed(HERE/'transient_radiator_curves.npz',**curves)
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'svg.fonttype':'none','font.size':10})
    fig,ax=plt.subplots(2,2,figsize=(12,7),layout='constrained')
    for name,label,color in [('rated35_pass1','First pass','#909090'),('rated35_pass5','Fifth pass, 8 × 6','#286caa'),('refined_pass5','Fifth pass, 16 × 12','#bb6326')]:
        t=curves[name+'_time_s']/60;T=curves[name+'_fluid_K']
        ax[0,0].plot(t,T[:,0],label=label,color=color)
        ax[0,1].plot(t,curves[name+'_pressure_MPa'],color=color)
    name='refined_pass5';t=curves[name+'_time_s']/60
    ax[1,0].plot(t,curves[name+'_fluid_K'][:,2],label='First radiator water cell')
    ax[1,0].plot(t,curves[name+'_root_K'][:,0],label='First tube/fin root')
    ax[1,0].plot(t,curves[name+'_tip_K'][:,0],label='First fin tip')
    for prefix,label in [('rated35','8 × 6'),('refined','16 × 12')]:
        ax[1,1].semilogy(range(1,6),[max(rows[f'{prefix}_pass{i}']['max_fluid_endpoint_change_K'],rows[f'{prefix}_pass{i}']['max_solid_endpoint_change_K']) for i in range(1,6)],'o-',label=label)
    ax[0,0].set(title='Warm-store water',ylabel='Temperature (K)');ax[0,0].legend(fontsize=9)
    ax[0,1].set(title='Common pressure; pump head is additional',ylabel='Pressure (MPa)');ax[0,1].axhline(3.5,color='.5',ls=':',label='3.5 MPa hardware rating');ax[0,1].legend(fontsize=9,loc='upper left')
    ax[1,0].set(title='Finite fluid, root and fin temperatures',ylabel='Temperature (K)');ax[1,0].legend(fontsize=8)
    ax[1,1].set(title='Carried states approach a repeatable cycle',xlabel='Explicit pass number',ylabel='Largest endpoint change (K)',xticks=range(1,6));ax[1,1].legend(fontsize=9)
    for a in (ax[0,0],ax[0,1],ax[1,0]):a.set_xlabel('Minutes from perigee');a.axvline(0,color='.6',ls=':',lw=.8)
    for a in ax.flat:a.grid(alpha=.2)
    fig.suptitle('Warm-loop component test — imposed heat load, no new spacecraft payoff',fontsize=13)
    fig.savefig(HERE/'transient_radiator.png',dpi=160);fig.savefig(HERE/'transient_radiator.svg')
    p=HERE/'transient_radiator.svg';p.write_text('\n'.join(x.rstrip() for x in p.read_text().splitlines())+'\n');plt.close(fig)
    print(json.dumps({k:v for k,v in outcome.items() if k not in ('cases','peak_snapshots')},indent=2));print(json.dumps(selected['hardware'],indent=2))


if __name__=='__main__':report()
