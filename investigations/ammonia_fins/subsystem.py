"""Cheap independent bank sizing; full-cycle acceptance remains authoritative.

Prescribed positive heat with a 10% allowance, conservative gas-UA floor, finite
radial conduction, coolant inventories, pump heat and nonlinear radiation.
Implicit thermal stepping is only a proposal model, not the coupled simulator.
"""
import json,math,hashlib
from pathlib import Path
from dataclasses import replace,asdict
import numpy as np
from scipy.optimize import brentq,minimize
from atmo_scoops.transient.ammonia_fins import AmmoniaFins,FinLoop
from atmo_scoops.transient.io import read_result
from atmo_scoops.transient.inputs import read_config
from atmo_scoops.racks import conductance,Racks
from .run import HERE,build,SOURCE


def forcing():
    file=HERE/'forcing.npz';meta=HERE/'forcing.json'
    if file.exists():return dict(np.load(file)),json.loads(meta.read_text())
    src=Path('.local-artifacts/packing_9m/deployment_tight.json.gz');r=read_result(src);t=np.array(r['time_s'])
    grid=np.unique(np.r_[np.arange(t[0],-200,10),np.arange(-200,400,2),np.arange(400,t[-1],10),t[-1]])
    heat=np.maximum(r['history']['heat_MW'],0)[:,1:]*1e6
    data=dict(time_s=grid,heat_W=np.column_stack([np.interp(grid,t,heat[:,j]) for j in range(4)]))
    h=r['history'];spec=Racks(metal_conductivity_W_m_K=150.)
    conditions=[]
    for j in range(1,5):
        flow=np.array(h['pump_kg_s'])[:,j] if j<4 else np.array(h['coast_kg_s'])
        k=int(np.argmax(heat[:,j-1]));p=h['pressure_Pa'][k][j];T=(h['gas_K'][k][j]+h['rack_K'][k][j])/2
        UA=conductance(p,T,flow[k],r['hardware']['geometry'][j]['frontal_m2'],r['hardware']['geometry'][j],spec)[0]
        conditions.append(dict(p_Pa=p,T_K=T,flow_kg_s=float(flow[k]),UA_W_K=UA))
    record=dict(source=str(src),source_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),inputs_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),conditions=conditions,
                scope='Compact prescribed forcing for subsystem proposals; not a full validation trajectory')
    np.savez_compressed(file,**data);meta.write_text(json.dumps(record,indent=2)+'\n');return data,record


def solve():
    force,meta=forcing();old=json.loads(SOURCE.read_text())['x'];x=old[:3]+[3.]+old[3:]
    cfg,h,cooling=build(x);d,c=read_config(cfg);times=force['time_s'];spec=FinLoop();results=[]
    for j in range(4):
        baseg=h['geometry'][j+1];original_mass=baseg['mass_kg'];bench=meta['conditions'][j]
        def shape(M,rad=.4,inventory=.75):
            obj=AmmoniaFins(replace(spec,radiator_m2_per_metal_kg=rad,inventory_per_metal=inventory),nodes=6)
            g=dict(baseg,mass_kg=M,solid_m3=M/2700,wetted_m2=2*M/(2700*baseg['thickness_m']))
            z=obj.shape(g,d,c,j)
            g.update(pitch_m=z['pitch_m'],gap_m=z['gap_m'],hydraulic_diameter_m=2*z['gap_m'],row_count=4,
                     porosity=1-g['thickness_m']/z['pitch_m'],rack_depth_m=1.,installed_rack_depth_m=z['depth_m'])
            if z['pitch_m']/4<=g['thickness_m']:raise ValueError('Thermal gap exhausted')
            return obj,g,z
        def ua(M):
            _,g,_=shape(M)
            return conductance(bench['p_Pa'],bench['T_K'],bench['flow_kg_s'],g['frontal_m2'],g,Racks(metal_conductivity_W_m_K=150.))[0]
        Mmin=brentq(lambda M:ua(M)-bench['UA_W_K'],original_mass*.05,original_mass*1.5)
        cache={}
        def trial(v):
            key=tuple(v)
            if key in cache:return cache[key]
            M,rad=np.exp(v[:2]);inv=v[2];obj,g,z=shape(M,rad,inv);s=obj.spec
            ro=s.tube_outer_m/2;ri=s.tube_inner_m/2;edges=np.linspace(ro,ro+s.reach_m,7);centers=(edges[1:]+edges[:-1])/2
            weights=np.diff(edges**2)/(edges[-1]**2-edges[0]**2);factor=2*math.pi*150*g['thickness_m']*z['fin_count']
            links=factor/np.log(centers[1:]/centers[:-1])
            from atmo_scoops.transient.ammonia_fins import tube
            rho,mu,k,cp=[obj.value(k,315.) for k in ('D','V','L','C')]
            hyd=tube(z['flow_kg_s']/z['paths'],rho,mu,k,cp,s.tube_inner_m,d.bore_m,4)
            wall_R=math.log(ro/ri)/(2*math.pi*150*z['tube_length_m']);film_R=1/(hyd['h']*math.pi*2*ri*z['tube_length_m'])
            root=1/(math.log(centers[0]/ro)/factor+1/(s.contact_W_m2_K*2*math.pi*ro*g['thickness_m']*z['fin_count'])+wall_R+film_R)
            capacities=np.r_[M*weights*960,z['local_liquid_kg']*cp+z['tube_kg']*900,z['remote_liquid_kg']*cp+z['remote_metal_kg']*900]
            G=np.zeros((8,8));full_links=[*links,root,z['flow_kg_s']*cp]
            for a,b,link in [(i,i+1,vv) for i,vv in enumerate(links)]+[(0,6,root),(6,7,z['flow_kg_s']*cp)]:
                G[a,a]+=link;G[b,b]+=link;G[a,b]-=link;G[b,a]-=link
            # Rounded-up installed pump rating is conservative in this cheap screen.
            power=z['pump_rating_W'];T=np.full(8,300.);T[:7]+=power/(z['flow_kg_s']*cp)
            peak=T.copy();peak_wall=300.;heat=1.1*force['heat_W'][:,j]
            qrad=0.;inputJ=0.;initial=T.copy()
            start=h['safe_s']+s.radiator_clearance_m/c.deployment_m_s;motion=math.sqrt(sum(zz['radiator_m2'] for zz in cooling.shapes))/c.deployment_m_s
            for idx,dt in enumerate(np.diff(times),1):
                phase=times[idx] if times[idx]<=h['orbit'].period/2 else times[idx]-h['orbit'].period
                exposure=np.clip((abs(phase)-start)/motion,0,1)
                Cdt=capacities/dt;matrix=np.diag(Cdt)+G
                rhs=Cdt*T+np.r_[weights*heat[idx],power,0.]
                current=T.copy()
                for _ in range(5):
                    qr=obj.emission(current[-1],z['radiator_m2'],exposure)
                    derivative=(obj.emission(current[-1]+.01,z['radiator_m2'],exposure)-obj.emission(current[-1]-.01,z['radiator_m2'],exposure))/.02
                    A=matrix.copy();A[-1,-1]+=derivative
                    bvec=rhs.copy();bvec[-1]+=derivative*current[-1]-qr
                    current=np.linalg.solve(A,bvec)
                T=current;peak=np.maximum(peak,T);peak_wall=max(peak_wall,T[6]+root*(T[0]-T[6])*(wall_R+film_R))
            # Coolant difference permits the known pump-heated idle offset.
            terminal=max(max(T[:6]-initial[:6])/.4,max(T[6:]-initial[6:])/.08)
            cv=np.array([M/Mmin-1,(545-max(peak[:6]))/100,(345-max(peak[6:]))/50,(345-peak_wall)/50,1-terminal])
            val=dict(objective=(M+z['dry_hardware_kg']+z['inventory_kg'])/10000,constraints=cv,M=M,rad=rad,inventory=inv,peak_K=peak.tolist(),terminal_K=T.tolist(),terminal_limit=terminal,shape=z,UA_ratio=ua(M)/bench['UA_W_K'])
            cache[key]=val;return val
        initial=np.r_[np.log([max(Mmin*1.05,original_mass*.6),.4]),.1]
        bounds=[*np.log([[Mmin,original_mass*1.5],[.015,.8]]),[0.,.8]]
        opt=minimize(lambda v:trial(v)['objective'],initial,method='SLSQP',bounds=bounds,
                     constraints=[dict(type='ineq',fun=lambda v:trial(v)['constraints'])],options=dict(maxiter=35,ftol=1e-6,eps=1e-4))
        z=trial(opt.x);out={k:v for k,v in z.items() if k not in ('constraints','shape')};out.update(bank=j+2,success=bool(opt.success),message=opt.message,constraints=z['constraints'].tolist(),evaluations=len(cache),mass_floor_kg=Mmin,source_mass_kg=original_mass)
        results.append(out);print(json.dumps(out),flush=True)
    (HERE/'subsystem.json').write_text(json.dumps(dict(results=results,scope='Proposal from frozen gas loading with UA floor; full cycle remains acceptance'),indent=2)+'\n')

if __name__=='__main__':solve()
