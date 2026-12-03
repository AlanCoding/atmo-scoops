"""One-source release budgets, axial mass placement and publication figures.

Inputs are compact accepted cycle metadata plus its reproducible ignored history.
No trajectory arrays or discrete box dump are written to tracked output.
"""
import argparse,json,math,os
from pathlib import Path
os.environ.setdefault('MPLCONFIGDIR',str(Path('.local-artifacts/mpl-cache').resolve()))
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from atmo_scoops.transient.io import read_result
from atmo_scoops.transient.ammonia_fins import FinLoop,shell
from .run import HERE,build
from .layout import check

IMAGES=Path('docs/images')
LABELS={'racks':'Cooling solids (SiC and aluminum)','rack_mechanisms':'Front SiC deployment mechanism','dive_compressors':'Dive compressors','coast_compressors':'Coast compressors','refrigerator':'Refrigerator','external_exchangers':'Plant heat exchangers','separator':'Gas separation','solar':'Solar arrays','battery':'Batteries','bus':'Power conversion and distribution','thrusters':'Thrusters','warm_store':'Equipment waste-heat buffer','warm_radiator':'Shared radiator: plant zone','liquid_tanks':'Liquid-product tanks','auxiliary':'Auxiliary equipment','gas_reserve_system':'Reserve valve / feed hardware','pressure_vessels':'Gas-vessel shells and supports','hull':'Hull','margin':'Mass contingency','fixed_cooling_hardware':'Ammonia circuit hardware incl. radiator zones','fixed_cooling_inventory':'Permanent ammonia inventory'}

def save(fig,name):
    for ext in ('svg','png'):
        p=IMAGES/f'v1_0_2_{name}.{ext}';fig.savefig(p,dpi=135)
        if ext=='svg':p.write_text('\n'.join(x.rstrip() for x in p.read_text().splitlines())+'\n')
    plt.close(fig)

def bar(rows,title,unit,name):
    items=sorted(rows.items(),key=lambda z:z[1]);fig,ax=plt.subplots(figsize=(11,max(4,.35*len(items)+1)),layout='constrained')
    bars=ax.barh([k for k,v in items],[v for k,v in items],color='#287a8a')
    ax.bar_label(bars,labels=[f'{v:,.2f}' for k,v in items],padding=4,fontsize=8)
    ax.set(xlabel=unit,title=title,xlim=(0,max(rows.values())*1.2));ax.grid(axis='x',alpha=.15);save(fig,name)

def register(cfg,h,boxes):
    d=cfg['design'];c=cfg['capabilities'];p=h['stage_packing'];m=h['masses_kg'];rows=[]
    def put(name,mass,a,b,reason='Uniform axial distribution inside stated envelope'):
        rows.append(dict(component=name,mass_kg=float(mass),range_m=[float(a),float(b)],center_m=(a+b)/2,placement=reason))
    for key in dict.fromkeys(b['component'] for b in boxes):
        if key.startswith(('cold_radiator','compensator','coolant_service')):continue
        group=[b for b in boxes if b['component']==key];weight=m[key]/len(group) if key=='coast_compressors' else None
        for b in group:
            x=b['center_m'][0];L=b['size_m'][0];put(key,b.get('mass_kg',weight),x-L/2,x+L/2,'Discrete stowed package envelope')
    for i,(g,s,b) in enumerate(zip(h['geometry'],p['stages'],h['banks'])):
        put(f'cooler_{i+1}',g['mass_kg'],s['rack_start_m'],s['rack_end_m'])
        put(f'compressor_{i+1}',b['total_kg'],s['compressor_start_m'],s['compressor_end_m'])
        if i==0:put('front_mechanism',m['rack_mechanisms'],s['hatch_start_m'],s['hatch_end_m'])
    x=p['receiver_start_m']+c['head_depth_m'];put('cooler_5',h['geometry'][4]['mass_kg'],x,x+h['geometry'][4]['installed_rack_depth_m'])
    for j,z in enumerate(h['fixed_ammonia']['banks']):
        i=j+1;x=p['stages'][i]['rack_start_m'] if i<4 else p['receiver_start_m']+c['head_depth_m']
        local=z['tube_kg']+z['header_kg']+z['support_kg']
        put(f'local_circuit_{i+1}',local+z['local_liquid_kg'],x,x+z['depth_m'])
        group=[b for b in boxes if b['component'].endswith(f'_{i+1}')];vol=sum(b['volume_m3'] for b in group)
        for b in group:
            cx=b['center_m'][0];L=b['size_m'][0];mass=(z['dry_hardware_kg']-local+z['remote_liquid_kg'])*b['volume_m3']/vol
            put(f'remote_circuit_{i+1}',mass,cx-L/2,cx+L/2,'Circuit mass distributed over its stowed service/radiator envelopes; approximate pipe routing')
    put('hull',m['hull'],0,h['length_m']);res=h['gas_system']
    put('reserve_shell',res['shell_and_support_kg'],res['start_m'],res['end_m'])
    for i in (1,2,3):
        s=p['stages'][i];put(f'shell_{i+1}',shell(d['bore_m']/2,h['geometry'][i]['depth_m'],d['rated_pressure_Pa'][i-1],c['head_depth_m']),s['gas_start_m'],s['gas_end_m'])
    put('receiver_shell',shell(p['receiver_radius_m'],h['geometry'][4]['depth_m'],d['rated_pressure_Pa'][-1],c['head_depth_m']),p['receiver_start_m'],p['receiver_end_m'])
    bay=p['coast_machinery_bay'];put('transfer_duct',bay['duct_mass_kg'],bay['start_m'],bay['end_m'])
    put('thrusters',m['thrusters'],h['length_m'],h['length_m']+8,'External tail placement allowance; head geometry and support are not qualified')
    total=sum(z['mass_kg'] for z in rows);assert math.isclose(total,h['dry_kg']-m['margin'],abs_tol=1e-5),(total,h['dry_kg']-m['margin'])
    cm=sum(z['mass_kg']*z['center_m'] for z in rows)/total
    grouped=[]
    for name in dict.fromkeys(z['component'] for z in rows):
        rr=[z for z in rows if z['component']==name];mm=sum(z['mass_kg'] for z in rr)
        grouped.append(dict(component=name,mass_kg=mm,range_m=[min(z['range_m'][0] for z in rr),max(z['range_m'][1] for z in rr)],center_m=sum(z['mass_kg']*z['center_m'] for z in rr)/mm))
    return dict(dry_center_m=cm,margin_policy='Proportional to every component; no separate point mass or volume',components=grouped),rows

def orbital_assets(cfg,h):
    from atmo_scoops.orbit import Orbit,R_EARTH
    d=cfg['design'];o=h['orbit'];pickup=Orbit(min(1000.,.75*d['apogee_km']),d['apogee_km']);E=np.linspace(0,2*np.pi,601)
    fig,ax=plt.subplots(figsize=(8,8),layout='constrained')
    ax.add_patch(plt.Circle((0,0),R_EARTH/1000,facecolor='#d3eff7',edgecolor='#77b5c6'))
    ax.text(0,0,'Earth',ha='center',va='center',color='#326053',fontsize=16)
    for orbit,color,style,label in [(o,'#c45d16','-',f"Diver: {d['perigee_km']:.2f} × {d['apogee_km']:,.0f} km"),(pickup,'#684397','--',f"Illustrative product collection: {pickup.rp/1000-R_EARTH/1000:,.0f} × {d['apogee_km']:,.0f} km")]:
        ax.plot(orbit.a*(np.cos(E)-orbit.e)/1000,orbit.a*np.sqrt(1-orbit.e**2)*np.sin(E)/1000,color=color,ls=style,label=label)
    ax.annotate('Atmospheric collection',xy=(o.rp/1000,0),xytext=(3500,-9500),ha='center',arrowprops={'arrowstyle':'->','color':'#c45d16'})
    ax.annotate('Shared apogee altitude',xy=(-o.ra/1000,0),xytext=(-4000,-9500),ha='center',arrowprops={'arrowstyle':'->','color':'#684397'})
    ax.set_aspect('equal');ax.set(xlim=(-11200,11200),ylim=(-10500,11200),xlabel='Orbit-plane distance (km)',ylabel='km',title=f'v1.0.2 orbit · {o.period/60:.2f} minutes');ax.legend(loc='upper center',fontsize=9)
    fig.text(.5,.01,'Pickup orbit is illustrative: phasing, velocity matching and delivery cost are not solved.',ha='center',fontsize=8);save(fig,'orbit')
    forcing=h['forcing'];ft=np.asarray(forcing['time']);fp=np.asarray(forcing['pressure']);threshold=.1*max(fp);hit=np.flatnonzero(fp>=threshold);i,j=hit[0],hit[-1]
    assert i>0 and j<len(ft)-1 and np.all(np.diff(hit)==1)
    cross=lambda a,b:float(ft[a]+(threshold-fp[a])*(ft[b]-ft[a])/(fp[b]-fp[a]))
    left,right=cross(i-1,i),cross(j,j+1)
    bars=[('Reboost',-d['burn_s']/120,d['burn_s']/60,'#ba4a46'),('Collection',left/60,(right-left)/60,'#c45d16'),('Coast processing window',d['plant_start_s']/60,(d['plant_stop_s']-d['plant_start_s'])/60,'#287a8a')]
    fig,ax=plt.subplots(figsize=(11,4),layout='constrained')
    for y,(label,start,width,color) in enumerate(bars):
        ax.barh(y,width,left=start,height=.45,color=color);ax.text(start+width+.5,y,f'{width:.2f} min',va='center')
    ax.set_yticks(range(3),[b[0] for b in bars]);ax.invert_yaxis();ax.set(xlim=(-max(12.,d['burn_s']/120+2),max(80.,d['plant_stop_s']/60+8)),xlabel='Minutes from perigee',title='v1.0.2 collection and recovery schedule');ax.grid(axis='x',alpha=.2)
    fig.text(.5,.01,'Collection bar: inlet-support ram pressure ≥ 10% of peak; lower-rate collection extends beyond it.',ha='center',fontsize=9);save(fig,'schedule')
    return dict(threshold_fraction=.1,pressure_definition='Prescribed inlet-support rho*v²; not resolved shock stagnation pressure',peak_Pa=float(max(fp)),collection_start_s=left,collection_end_s=right,collection_duration_s=right-left,reboost_duration_s=d['burn_s'])


def write_tables(report,compact):
    r=report;d=r['design'];lay=r['layout'];a=r['areas'];cm=r['axial_mass']['dry_center_m'];p=r['orbit']
    count='eight' if len(compact['x'])==9 else 'seven'
    heading=f'### {count.title()} coupled search coordinates'
    lines=[f"The validated cycle gives **{r['payoff_days']:.2f} days**, **{r['dry_kg']/1000:,.2f} tonnes dry**, and **{r['new_liquid_kg']:.2f} kg of new liquid per {p['period_s']/60:.2f}-minute orbit**. Atmospheric admission is **{r['admission_fraction']:.5%}**. This is a 540 m reference, with perigee **{p['perigee_km']:.3f} km** and apogee **{p['apogee_km']:,.0f} km**.",
      '',f"Isp is **{d['isp_s']:.1f} s**, burn duration **{d['burn_s']/60:.2f} min**, battery capacity **{d['battery_MWh']:.2f} MWh**, and bus rating **{d['bus_MW']:.2f} MW**. The stowed dry CM is **{cm:.2f} m** from the mouth ({cm/540:.2%} of length).",'',
      heading,'', '| Coordinate | Selected value | Meaning |','|---|---:|---|']
    if r['source'] in ('release_tight10','orbit_tight10'):
        prefix=r['source'].removesuffix('_tight10')
        validation=json.loads((HERE/(prefix+'_validation.json')).read_text());termination=json.loads((HERE/(prefix+'_termination.json')).read_text())
        assert validation['accepted'] and termination['success']
        assert validation['tight_days']==r['payoff_days'] and validation['model_sha256']==r['model_sha256']
        lines[2:2]=[f"The **{count}-coordinate constrained optimizer converged** at fixed 540 m. Its record contains {termination['cycles']} candidate/probe evaluations, including cached work, and {len(termination['iterations'])} major-iteration callbacks, taking **{termination['seconds']/60:.1f} minutes** for this invocation. The tighter ten-cell replay changes payoff by **{validation['difference_days']:+.5f} day** and passes the original physical gates. Largest fin-cell recurrence error: **{validation['largest_fin_cell_drift_K']:.4f} K**; coolant recurrence error: **{validation['largest_coolant_drift_K']:.4f} K**. Selected forward cycle: **{validation['nominal_seconds']:.0f} s**; tighter replay: **{validation['tight_seconds']:.0f} s**. [Termination](../investigations/ammonia_fins/{prefix}_termination.json) · [Validation](../investigations/ammonia_fins/{prefix}_validation.json).",'',f"Remaining scalar search-bound hits: **{', '.join(validation['search_bound_hits']) or 'none'}**. Fixed length is a release choice, not a stationarity claim in length.",'']
        if prefix=='orbit':
            campaign=json.loads((HERE/'orbit_campaign.json').read_text());assert campaign['success']
            lines[4:4]=[f"Combined optimizer campaign: approximately **{campaign['seconds']/60:.1f} minutes**, with **{campaign['new_integrations']} new full-cycle integrations**. This includes the narrow-window restart, an interrupted attempt, the budget-limited continuation and the final solve. The interrupted attempt's timing includes observation/setup delay; cached cycles are not new integrations. Independent tighter replay is additional. [Timing record](../investigations/ammonia_fins/orbit_campaign.json).",'']
    idx=lines.index(heading)
    lines[idx:idx]=[f"Per pass: **{r['gas_ledger']['in_kg']:.2f} kg admitted**, **{r['gas_ledger']['prop_kg']:.2f} kg used for thrust**, **{r['gas_ledger']['lost_kg']:.3f} kg vented/lost**. Missed incident supply is **{r['gas_ledger']['missed_incident_kg']:.3f} kg**; reserve inventory change is **{r['gas_ledger']['reserve_change_kg']:+.5f} kg**. Receiver pressure peaks at **{r['gas_ledger']['receiver_peak_Pa']/1000:.3f} kPa** and ends at **{r['gas_ledger']['receiver_final_Pa']:.3f} Pa**. The collection window above 10% of peak inlet-support pressure lasts **{r['schedule']['collection_duration_s']/60:.2f} min**.",'']
    names=[('Atmospheric batch scale','Rematched perigee and capacity sizing'),('Front SiC factor','Front inventory per batch'),('Downstream metal factor','Common factor on fixed bank allocations'),('Initial reserve mass factor','Valve-reserve recurrence'),('Initial reserve temperature, K','Reserve energy recurrence'),('Fin radiator factor','Independent of downstream metal scale'),('Receiver cooler initial offset, K','Explicit metal/coolant closure coordinate')]
    if len(compact['x'])==9:names.append(('Apogee, km','Independent orbit coordinate; perigee rematched to selected batch'))
    lines += [f'| {name} | {x:.9g} | {meaning} |' for (name,meaning),x in zip(names,compact['x'][1:])]
    lines += ['', '### Cooling inventory','', '| Bank | Material | Solid t | Installed depth m | Thickness mm | Clear gap mm | Start / end K | Peak mean K |','|---|---|---:|---:|---:|---:|---:|---:|']
    for z in r['racks']:lines.append(f"| {z['bank']} | {z['material']} | {z['mass_kg']/1000:.3f} | {z['depth_m']:.3f} | {z['thickness_mm']:.3f} | {z['gap_mm']:.3f} | {z['start_K']:.3f} / {z['end_K']:.3f} | {z['peak_K']:.1f} |")
    lines += ['', 'Downstream gaps are between fins; each bank has four rows. The gas-side thermal model uses the declared stagger-equivalent smaller gap. Peak mean temperature is distinct from the hottest radial cell.', '',
      f"Hottest downstream cell: **{max(compact['spatial_peak_K']):.2f} K**; hottest local/remote ammonia: **{max(compact['local_peak_K']+compact['remote_peak_K']):.2f} K**; hottest tube wall: **{max(compact['wall_peak_K']):.2f} K**.",
      '', '### Axial geometry','', '| Region | Start m | End m |','|---|---:|---:|']
    for z in r['stages']:
        for label,lo,hi in [('Gas chamber','gas_start_m','gas_end_m'),('Cooler within chamber','rack_start_m','rack_end_m'),('Compressor','compressor_start_m','compressor_end_m')]:
            lines.append(f"| {label} {z['stage']} | {z[lo]:.3f} | {z[hi]:.3f} |")
    for label,z in [('Coast-compressor bay',r['coast_bay']),('Main receiver',r['receiver']),('Valve-only reserve',r['reserve'])]:lines.append(f"| {label} | {z['start_m']:.3f} | {z['end_m']:.3f} |")
    lines += ['',f"The main receiver radius is **{r['receiver']['radius_m']:.3f} m**; the bore radius is **{d['bore_m']/2:.3f} m**. The compact register includes coast machinery and service allowances between the front blocks and receiver.",'',
      '### Deployed areas and folded packages','', '| System | Physical area m² | Equivalent square side m | Deploy / stow s each way |','|---|---:|---:|---:|',
      f"| Solar | {a['solar_m2']:,.2f} | {math.sqrt(a['solar_m2']):.2f} | {r['deployment_s']['solar']:.2f} |",
      f"| Shared radiator | {a['physical_m2']:,.2f} | {math.sqrt(a['physical_m2']):.2f} | {r['deployment_s']['shared_radiator']:.2f} |",
      f"| SiC emitting sheets | {a['SiC_m2']:,.2f} | {math.sqrt(a['SiC_m2']):.2f} | Bank-specific extraction schedule |",'',
      f"Solar receives no collection credit during its first **{r['deployment_s']['solar_clearance']:.2f} s** of travel, then unfolds over another square-side distance, at 10 m/s. The shared radiator pays 250 m translation before unfolding. Its area is **{a['plant_m2']:,.2f} m² plant + {a['fin_m2']:,.2f} m² fin recovery**, counted once.",'',
      f"Stowed check: **{lay['slots']['used_slots']} / {lay['slots']['available_slots']} annular slots**, no tested overlaps, **{lay['utilization_with_envelopes']:.2%}** of allocated equipment volume including installation and compensator envelopes.",'',
      '### Mass by system','', '| Component | Dry tonnes |','|---|---:|']
    lines += [f'| {LABELS[k]} | {v/1000:,.3f} |' for k,v in r['mass_kg'].items()]
    lines += [f"| **Total** | **{r['dry_kg']/1000:,.3f}** |",'',
      '### Additive stowed volume','', '| Allocation | m³ |','|---|---:|']
    lines += [f'| {k} | {v:,.2f} |' for k,v in r['volume_m3'].items()]
    lines += [f"| **Internal cylindrical envelope** | **{r['internal_envelope_m3']:,.2f}** |",'',
      '### Electrical energy per orbit','', '| End use | MWh |','|---|---:|']
    lines += [f'| {k} | {v:.4f} |' for k,v in r['electrical_MWh'].items()]
    lines += ['',f"Actual solar energy used: **{r['solar_used_MWh']:.4f} MWh**. The integrated electrical reconciliation error is **{r['electrical_balance_error_MWh']:.6f} MWh**. Recharge is a transfer, not an extra end use. Energy is distinct from installed power and battery capacity.", '',
      f"Source: `{r['source']}`; equation digest `{r['model_sha256']}`. The saved inputs and full acceptance evidence are in the [compact selected cycle](../investigations/ammonia_fins/cycles/{r['source']}.json)."]
    doc=Path('docs/V1_0_2.md');text=doc.read_text();start='<!-- BEGIN GENERATED REFERENCE -->';end='<!-- END GENERATED REFERENCE -->'
    doc.write_text(text.split(start)[0]+start+'\n\n'+'\n'.join(lines)+'\n\n'+end+text.split(end)[1])


def main():
    ap=argparse.ArgumentParser();ap.add_argument('--source',default='release_tight10');a=ap.parse_args()
    compact=json.loads((HERE/'cycles'/f'{a.source}.json').read_text());assert compact['feasible']
    cfg,h,_=build(compact['x'],FinLoop(**compact['loop']),nodes=compact['nodes'],allocation=compact['allocation'])
    r=read_result(f'.local-artifacts/ammonia_fins/{a.source}.json.gz');v=r['history'];t=np.asarray(r['time_s']);d=cfg['design'];c=cfg['capabilities'];p=h['stage_packing'];m=h['masses_kg'];g=h['geometry'];layout=check(cfg,h,include_boxes=True);boxes=layout.pop('boxes')
    cm,placements=register(cfg,h,boxes);A=math.pi*d['bore_m']**2/4
    volume={'Thruster reserve gas':h['gas_system']['usable_internal_m3'],'Main receiver gas incl. transfer duct':g[4]['gas_m3'],'Front / interstage free gas':sum(z['gas_m3'] for z in g[:4]),'Cooling solids':sum(z['solid_m3'] for z in g),'Local coolant circuits / supports':sum(z.get('coolant_hardware_displacement_m3',0) for z in g),'Dive compressor installed envelopes':sum(A*b['bank_length_m'] for b in h['banks']),'Stage mechanism / service slices':4*A*d['stage_hatch_buffer_m']}
    for name in dict.fromkeys(b['component'] for b in boxes):
        rr=[b for b in boxes if b['component']==name];vol=sum(b.get('volume_m3',math.prod(b['size_m'])) for b in rr)
        label=LABELS.get(name,name.replace('_',' '))
        if name.startswith('cold_radiator'):label='Shared radiator: fin zones'
        if name.startswith('compensator'):label='Ammonia expansion compensator envelopes'
        if name.startswith('coolant_service'):label='Ammonia service packages'
        volume[label]=volume.get(label,0)+vol
    annular=sum(b['volume_m3'] for b in boxes if b['component']!='coast_compressors')
    volume['Annular installation clearance and growth space']=p['aft_displacement_m3']-annular
    volume['Tank heads, bay clearance and shape allowances']=A*h['length_m']-sum(volume.values())
    assert min(volume.values())>=0
    # Disjoint end-use loads. Plant ledger includes its coast compressor and loss surcharge.
    led={k:val[-1] for k,val in r['ledger'].items()};integ=lambda val:float(np.trapezoid(val,t)/3600)
    load=integ(v['load_MW']);thrust=h['thrust_W']/1e6*d['burn_s']/3600;plant=led['plant_MJ']/3600;pumps=integ(v['cooling_power_MW'])
    hold=integ(c['tank_heat_W']*np.maximum((np.array(v['warm_K'])+20)/70-1,0)/c['carnot_fraction']/1e6);aux=c['auxiliary_W']*(t[-1]-t[0])/3.6e9
    energy={'Thrust':thrust,'Dive compressors incl. spin / idle / head loss':load-thrust-plant-pumps-hold-aux,'Coast compression, liquefaction, separation':plant,'Ammonia circulation pumps':pumps,'Cryogenic holding':hold,'Auxiliary load':aux}
    assert min(energy.values())>=0
    battery=np.array(v['SOC'])*d['battery_MWh'];delta=np.diff(battery);charge=float(delta[delta>0].sum())/c['charge_eta'];discharge=-float(delta[delta<0].sum())*c['discharge_eta'];loss=charge-discharge-(battery[-1]-battery[0]);solar=led['solar_MJ']/3600
    balance=solar-load-loss-(battery[-1]-battery[0]);assert abs(balance)<.1, balance
    energy['Battery conversion losses']=loss
    plt.rcParams.update({'svg.fonttype':'none','font.size':10})
    bar({LABELS[k]:val/1000 for k,val in m.items()},'v1.0.2 dry mass','Tonnes','mass')
    bar(volume,'v1.0.2 stowed volume — additive internal envelope','m³','volume')
    bar(energy,'v1.0.2 electrical energy per orbit','MWh / orbit','energy')
    fig,ax=plt.subplots(figsize=(12,4),layout='constrained');edges=np.linspace(0,h['length_m']+8,56);bins=np.zeros(55)
    for z in placements:
        lo,hi=z['range_m'];bins+=z['mass_kg']*np.maximum(0,np.minimum(edges[1:],hi)-np.maximum(edges[:-1],lo))/(hi-lo)/1000*(1+c['margin'])
    ax.bar(edges[:-1],bins,width=np.diff(edges),align='edge',color='#287a8a');ax.axvline(cm['dry_center_m'],color='#b94b27',label=f'Dry CM {cm["dry_center_m"]:.1f} m ({cm["dry_center_m"]/h["length_m"]:.1%} of length)');ax.set(xlabel='Axial position from mouth (m)',ylabel='Tonnes per axial bin',title='v1.0.2 stowed dry mass — envelope-based placement');ax.legend();save(fig,'axial_mass')
    fig,axes=plt.subplots(3,1,figsize=(11,9),sharex=True,layout='constrained');colors=['#c35e16','#287a8a','#547a37','#955797','#3b5fb1']
    for i,col in enumerate(colors):axes[0].plot(t/60,np.asarray(v['pressure_Pa'])[:,i]/1000,label=f'Volume {i+1}',color=col)
    axes[0].plot(t/60,np.asarray(v['buffer_Pa'])/1000,'--',label='Valve-only reserve',color='#222');axes[0].set(ylabel='Pressure (kPa)',title='v1.0.2 one-cycle pressure and inventory histories');axes[0].legend(ncol=3,fontsize=9)
    axes[1].plot(t/60,v['buffer_kg'],label='Propellant reserve');axes[1].plot(t/60,np.asarray(r['liquid_species_kg']).sum(axis=1),label='Liquid inventory');axes[1].set_ylabel('Inventory (kg)');axes[1].legend()
    axes[2].plot(t/60,v['solar_MW'],label='Available solar');axes[2].plot(t/60,v['load_MW'],label='Electrical load');axes[2].set(xlabel='Minutes from perigee',ylabel='Power (MW)');axes[2].legend()
    for ax in axes:ax.grid(alpha=.2)
    save(fig,'cycle')
    fig,axes=plt.subplots(3,1,figsize=(11,8),sharex=True,layout='constrained');axes[0].plot(t/60,np.asarray(v['rack_K'])[:,0],color=colors[0]);axes[0].set(ylabel='SiC (K)',title='v1.0.2 cooler recovery — all temperatures integrated through the coast')
    for j,col in enumerate(colors[1:]):
        axes[1].plot(t/60,np.asarray(v['rack_K'])[:,j+1],color=col,label=f'Bank {j+2} mean');axes[1].plot(t/60,np.asarray(v['cooling_solid_peak_K'])[:,j],color=col,ls='--',alpha=.7)
        axes[2].plot(t/60,np.asarray(v['cooling_local_K'])[:,j],color=col);axes[2].plot(t/60,np.asarray(v['cooling_remote_K'])[:,j],color=col,ls=':')
    axes[1].set_ylabel('Aluminum (K)')
    axes[1].text(.01,.95,'Solid: mean · dashed: hottest cell',transform=axes[1].transAxes,va='top',fontsize=9)
    axes[1].legend(ncol=2);axes[2].set(xlabel='Minutes from perigee',ylabel='Ammonia (K)');axes[2].text(.01,.85,'Solid: local tube fluid · dotted: remote loop',transform=axes[2].transAxes,va='top',fontsize=9);axes[2].axhline(350,color='#b44',label='350 K fluid / wall limit');axes[2].legend()
    for ax in axes:ax.grid(alpha=.2)
    save(fig,'coolers')
    schedule=orbital_assets(cfg,h)
    gas_ledger={stem+'_kg':sum(led[stem+'_'+sp] for sp in ('N2','O2','Ar')) for stem in ('in','lost','made','prop')}
    gas_ledger.update(missed_incident_kg=r['closure']['missed_capture_kg'],reserve_change_kg=sum(r['closure']['gas_reserve_species_kg']),receiver_final_Pa=v['pressure_Pa'][-1][-1],receiver_peak_Pa=max(row[-1] for row in v['pressure_Pa']))
    report=dict(gas_ledger=gas_ledger,schedule=schedule,source=a.source,model_sha256=compact['model_sha256'],payoff_days=compact['operating_payoff_days'],dry_kg=compact['dry_kg'],new_liquid_kg=compact['net_liquid_kg'],admission_fraction=compact['capture_fraction'],orbit=dict(perigee_km=d['perigee_km'],apogee_km=d['apogee_km'],period_s=h['orbit'].period),design=d,mass_kg=m,volume_m3=volume,internal_envelope_m3=A*h['length_m'],electrical_MWh=energy,solar_used_MWh=solar,electrical_balance_error_MWh=balance,axial_mass=cm,stages=p['stages'],coast_bay=p['coast_machinery_bay'],receiver=dict(start_m=p['receiver_start_m'],end_m=p['receiver_end_m'],radius_m=p['receiver_radius_m'],gas_m3=g[4]['gas_m3']),reserve=h['gas_system'],layout=layout,areas=dict(solar_m2=d['solar_area_m2'],SiC_m2=g[0]['deployed_physical_m2'],**h['shared_radiator']),deployment_s=dict(solar=h['array_motion_s'],solar_clearance=h['array_clearance_s'],shared_radiator=h['radiator_motion_s']),racks=[dict(bank=i+1,material=d['materials'][i],mass_kg=z['mass_kg'],depth_m=z['installed_rack_depth_m'],thickness_mm=z['thickness_m']*1000,gap_mm=z['gap_m']*1000,start_K=v['rack_K'][0][i],end_K=v['rack_K'][-1][i],peak_K=max(x[i] for x in v['rack_K'])) for i,z in enumerate(g)])
    # Store exact selected inputs once in cycle metadata, not a second full copy.
    report['design']={k:d[k] for k in ['bore_m','isp_s','burn_s','battery_MWh','bus_MW','solar_area_m2','rated_pressure_Pa']}
    (HERE/'publication.json').write_text(json.dumps(report,indent=2)+'\n')
    write_tables(report,compact)
    print(json.dumps({k:report[k] for k in ['payoff_days','dry_kg','new_liquid_kg','electrical_balance_error_MWh']},indent=2));print('Dry CM',cm['dry_center_m'])

if __name__=='__main__':main()
