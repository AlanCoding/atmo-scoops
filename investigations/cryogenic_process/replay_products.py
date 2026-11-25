"""Reconstruct finite refrigeration loads on one saved coast history.

No new trajectory or payoff: source flows/states are prescribed and every
power-rating exceedance is reported. The product separator remains an explicit
conditional boundary with its existing electrical allowance.
"""
import argparse,hashlib,json,time
from pathlib import Path
import numpy as np
import CoolProp.CoolProp as CP
from atmo_scoops.transient.io import read_result
from atmo_scoops.transient.thermo import properties,Y
from .product_train import FLUIDS,phase,cold_branch,circuit_at,exchanger

SOURCE=Path('results/transient/blade_count/restored/cycle.json.gz')
HERE=Path('investigations/cryogenic_process')


def main():
    p=argparse.ArgumentParser();p.add_argument('--output',type=Path,default=HERE/'product_replay.json');a=p.parse_args()
    if a.output.exists():raise FileExistsError('Keep completed evidence; choose a fresh output')
    started=time.monotonic();r=read_result(SOURCE);h=r['history'];d=r['inputs']['design'];c=r['inputs']['capabilities'];th=properties()
    t=np.array(r['time_s']);m=np.array(h['liquefaction_kg_s']);active=m>1e-12
    warm=np.array(h['warm_K'])+20.;T=np.array(h['gas_K'])[:,4];P=np.array(h['coast_suction_Pa'])
    # The reference has no changing composition or boosted reserve branch.
    if np.max(h['gas_fill_kg_s'])>0:raise ValueError('Valve-only reference required')
    species=np.array(r['gas_species_kg'])[:,4]
    if np.max(abs(species[active]/species[active].sum(axis=1)[:,None]-Y))>1e-9:raise ValueError('Fixed mixture replay required')
    feed=np.full(len(t),300.);old=np.zeros(len(t));heat=np.zeros((len(t),3))
    for j in np.flatnonzero(active):
        pin=P[j];temp=T[j];ratio=max(1.,1e5/pin)**(1/3)
        for _ in range(3):
            w=th.compression(temp,pin,pin*ratio,Y,c['eta_compressor'])
            temp=min(temp+w/max(th.at(temp,Y)[1],1),warm[j]);pin*=ratio
        feed[j]=temp;old[j]=th.liquid_duty(temp,Y,warm[j]-20,c['carnot_fraction'])[0]
    for i,f in enumerate(FLUIDS):
        heat[active,i]=CP.PropsSI('H','P',1e5,'T',feed[active],f)-phase(f)['h_liquid_J_kg']
    lo=np.floor(warm[active].min()/5)*5;hi=np.ceil(warm[active].max()/5)*5
    grid=np.arange(lo,hi+2.5,2.5);branches=[];eff=np.zeros((len(grid),5));row=[]
    for j,W in enumerate(grid):
        row=[]
        for i,f in enumerate(FLUIDS):
            b=cold_branch(f,float(W),samples=3);eff[j,i]=1/b['COP'];row.append(b)
        for i,level in enumerate((200.,130.),3):
            b=circuit_at(float(W),level-5,level-2,samples=3);eff[j,i]=1/b['COP'];row.append(b)
        branches.append(row)
    if min(feed[active])<=200:raise ValueError('This replay expects all feed above the first precooler')
    new=np.zeros(len(t));coarse=np.zeros(len(t));single=np.zeros(len(t));neon=np.zeros((len(t),5))
    duty=np.zeros((len(t),5))
    for i,f in enumerate(FLUIDS):
        h200=CP.PropsSI('H','P',1e5,'T',200.,f);h130=CP.PropsSI('H','P',1e5,'T',130.,f)
        cold=h130-phase(f)['h_liquid_J_kg']
        duty[active,i]=Y[i]*cold
        duty[active,3]+=Y[i]*(heat[active,i]-(h200-phase(f)['h_liquid_J_kg']))
        duty[active,4]+=Y[i]*(h200-h130)
        single[active]+=Y[i]*heat[active,i]*np.interp(warm[active],grid,eff[:,i])
    for i in range(5):
        new[active]+=duty[active,i]*np.interp(warm[active],grid,eff[:,i])
        coarse[active]+=duty[active,i]*np.interp(warm[active],grid[::2],eff[::2,i])
        qc=np.array([z[i]['cold_J_kg'] for z in branches])
        neon[active,i]=m[active]*duty[active,i]/np.interp(warm[active],grid,qc)
    # Existing coast compressor and rack friction are retained exactly as loaded.
    other=np.array(h['stage_compression_base_MW'])[:,4]+np.array(h['rack_loss_MW'])[:,4]+m*c['separation_J_kg']/1e6
    original=other+m*old/1e6;required=other+m*new/1e6
    refriger=m*new/1e6;limit=d['plant_electric_MW']
    integral=lambda v:float(np.trapezoid(v,t))
    peak=int(np.argmax(refriger));sample_indices=sorted(set([int(np.flatnonzero(active)[0]),peak,int(np.flatnonzero(active)[len(np.flatnonzero(active))//2]),int(np.flatnonzero(active)[-1])]))
    stations=[]
    for j in sample_indices:
        br=[];pre=[]
        for i,f in enumerate(FLUIDS):
            b=cold_branch(f,float(warm[j]));e=exchanger(b,130.,samples=401)
            fine=exchanger(b,130.,samples=801)
            e['UA_refinement_relative']=abs(e['UA_W_K_per_kg_s_product']/fine['UA_W_K_per_kg_s_product']-1)
            e['product_kg_s']=float(m[j]*Y[i]);e['branch']=b;br.append(e)
        for k,(enter,leave) in enumerate(((float(feed[j]),200.),(200.,130.)),3):
            b=circuit_at(float(warm[j]),leave-5,leave-2);items=[]
            for i,f in enumerate(FLUIDS):
                item=exchanger(dict(b,species=f,phase=phase(f)),enter,gas_exit_K=leave,samples=401)
                fine=exchanger(dict(b,species=f,phase=phase(f)),enter,gas_exit_K=leave,samples=801)
                item['UA_refinement_relative']=abs(item['UA_W_K_per_kg_s_product']/fine['UA_W_K_per_kg_s_product']-1)
                item['product_kg_s']=float(m[j]*Y[i]);items.append(item)
            pre.append(dict(enter_K=enter,exit_K=leave,branch=b,products=items,
                required_product_UA_W_K=sum(e['UA_W_K_per_kg_s_product']*e['product_kg_s'] for e in items),
                neon_flow_kg_s=sum(e['neon_kg_per_kg_product']*e['product_kg_s'] for e in items)))
        stations.append(dict(time_s=float(t[j]),receiver_Pa=float(P[j]),receiver_K=float(T[j]),warm_aftercooler_K=float(warm[j]),feed_K=float(feed[j]),air_kg_s=float(m[j]),products=br,precoolers=pre,
            required_product_UA_W_K=sum(e['UA_W_K_per_kg_s_product']*e['product_kg_s'] for e in br)+sum(e['required_product_UA_W_K'] for e in pre),
            required_neon_recuperator_UA_W_K=sum(e['neon_kg_per_kg_product']*e['product_kg_s']*e['branch']['recuperator_UA_per_kg_s'] for e in br)+sum(e['neon_flow_kg_s']*e['branch']['recuperator_UA_per_kg_s'] for e in pre)))
    path=a.output.with_suffix('.npz');np.savez_compressed(path,time_s=t,receiver_Pa=P,flow_kg_s=m,feed_K=feed,warm_K=warm,old_plant_MW=original,new_plant_MW=required,new_refrigerator_MW=refriger,neon_kg_s=neon,old_specific_refrigerator_J_kg=old,new_specific_refrigerator_J_kg=new,single_cold_specific_J_kg=single,level_heat_J_kg=duty)
    report=dict(source=str(SOURCE),source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        curves=str(path),curves_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),properties=CP.get_global_param_string('version'),
        method='Prescribed saved receiver/flow history. Separate pure-product refrigeration branches; no free product recuperation. No updated cycle or payoff.',
        primary_model_changed=False,qualified=False,grid_K=grid.tolist(),inverse_COP=eff.tolist(),stations=stations,
        product_kg=integral(m),source_plant_ledger_MJ=r['ledger']['plant_MJ'][-1],
        reconstructed_original_plant_MJ=integral(original),required_new_plant_MJ=integral(required),
        old_refrigerator_MJ=integral(m*old/1e6),new_refrigerator_MJ=integral(refriger),single_cold_refrigerator_MJ=integral(m*single/1e6),
        cold_load_MJ=integral(m*(heat@Y)/1e6),extra_warm_rejection_MJ=integral(m*(new-old)/1e6),
        source_refrigerator_rating_MW=limit,new_peak_refrigerator_MW=float(refriger.max()),peak_time_s=float(t[peak]),
        power_excess_MJ=integral(np.maximum(refriger-limit,0)),time_over_rating_s=integral((refriger>limit).astype(float)),
        maximum_required_flow_ratio_to_power_capacity=float(max(refriger)/limit),
        grid_refinement_relative=float(max(abs(new[active]-coarse[active])/new[active])),
        installed_product_condenser_UA_W_K=d['condenser_UA_W_K'],
        max_sampled_product_UA_W_K=max(s['required_product_UA_W_K'] for s in stations),
        max_sampled_neon_recuperator_UA_W_K=max(s['required_neon_recuperator_UA_W_K'] for s in stations),
        peak_neon_kg_s=np.max(neon,axis=0).tolist(),seconds=time.monotonic()-started,
        refrigeration_levels=['N2 condensation','O2 condensation','Ar condensation','200 K precooling','130 K precooling'],
        retained_assumptions=dict(separation_J_kg=c['separation_J_kg'],separator='Declared pure product branches, not a recovery/purity column model',effectiveness=.98,pressure_loss_fraction_each=.01,freeze_margin_K=1.,approach_K=2.,expander_energy_recovery=0.,gas_pressure_Pa=1e5),
        code_sha256={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in (HERE/'product_train.py',HERE/'brayton.py',HERE/'replay_products.py')})
    a.output.write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:v for k,v in report.items() if k not in ('stations','grid_K','inverse_COP')},indent=2))

if __name__=='__main__':main()
