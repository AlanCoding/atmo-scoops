"""Compact evidence and pressure plots for the actual coupled reserve trade."""
import argparse,json
import numpy as np
from .coupled import LOCAL,HERE
from atmo_scoops.transient.io import read_result

def metrics(r):
 h=r['history'];t=np.asarray(r['time_s']);p=np.array(h['pressure_Pa']);m=np.array(r['gas_species_kg'])[:,4].sum(axis=1);k=int(p[:,4].argmax())
 prop=sum(r['ledger']['prop_'+s][-1] for s in ['N2','O2','Ar']);admit=sum(r['ledger']['in_'+s][-1] for s in ['N2','O2','Ar']);lost=sum(r['ledger']['lost_'+s][-1] for s in ['N2','O2','Ar'])
 gasfill=np.array(h['gas_fill_kg_s']);times=t[gasfill>1e-5]
 return dict(days=r['operating_payoff_days'],feasible=r['feasible'],dry_tonnes=r['dry_kg']/1000,product_kg=r['net_liquid_kg'],propellant_kg=prop,admitted_kg=admit,lost_kg=lost,capture_fraction=admit/(admit+r['closure']['missed_capture_kg']),retained_fraction=(admit-lost)/(admit+r['closure']['missed_capture_kg']),
  receiver_m3=r['hardware']['geometry'][4]['gas_m3'],receiver_peak_Pa=p[k,4],receiver_mass_at_peak_kg=m[k],receiver_temperature_at_peak_K=h['gas_K'][k][4],
  reserve_volume_m3=r['hardware']['gas_system']['usable_internal_m3'],reserve_depth_m=r['hardware']['gas_system']['depth_m'],
  collection_compressor_tonnes=sum(b['total_kg'] for b in r['hardware']['banks'])/1000,compressor_total_tonnes=(sum(b['total_kg'] for b in r['hardware']['banks'])+r['hardware']['masses_kg']['coast_compressors']+r['hardware']['gas_system']['fill_bank']['total_kg'])/1000,
  reserve_min_Pa=min(h['buffer_Pa']),reserve_max_Pa=max(h['buffer_Pa']),initial_reserve_kg=r['inputs']['design']['gas_reserve_kg'],
  reserve_refill_interval_s=[] if not len(times) else [float(times[0]),float(times[-1])],
  balanced_days=r['diagnostic_payoff_days']*r['net_liquid_kg']/(r['net_liquid_kg']+sum(r['closure']['gas_reserve_species_kg'])),
  liquid_only_days=r['diagnostic_payoff_days']*r['net_liquid_kg']/(r['net_liquid_kg']+min(0.,sum(r['closure']['gas_reserve_species_kg']))),
  shaft_MJ=r['ledger']['shaft_MJ'][-1],plant_MJ=r['ledger']['plant_MJ'][-1],
  stage_peak_Pa=p.max(axis=0).tolist(),bank_mass_tonnes=[b['total_kg']/1000 for b in r['hardware']['banks']],
  reserve_booster_tonnes=r['hardware']['gas_system']['fill_bank']['total_kg']/1000,coast_mass_tonnes=r['hardware']['masses_kg']['coast_compressors']/1000,masses_kg=r['hardware']['masses_kg'],closure=r['closure'],audits=r['audits'])

def main():
 a=argparse.ArgumentParser();a.add_argument('--key',required=True);a.add_argument('--control',required=True);a.add_argument('--search',default='reserve_final_branch');a.add_argument('--control-search',default='valve_feasible_finish');args=a.parse_args()
 rows=[read_result(LOCAL/k/'cycle.json.gz') for k in [args.control,args.key]]
 results=[json.loads((LOCAL/k/'result.json').read_text()) for k in [args.control,args.key]]
 search=json.loads((LOCAL/args.search/'summary.json').read_text())
 search['integer_hardware_branch']=json.loads((LOCAL/args.search/'module_branch.json').read_text())
 search['initial_x']=json.loads((LOCAL/args.search/'trace.json').read_text())[0]['x']
 control_search_path=LOCAL/args.control_search/'summary.json'
 control_search=json.loads(control_search_path.read_text()) if control_search_path.exists() else None
 if control_search is not None:
  control_search['integer_hardware_branch']=json.loads((LOCAL/args.control_search/'module_branch.json').read_text())
  control_search['initial_x']=json.loads((LOCAL/args.control_search/'trace.json').read_text())[0]['x']
  uncached=LOCAL/args.control_search/'summary_uncached.json'
  if uncached.exists():control_search['uncached_restart_seconds']=json.loads(uncached.read_text())['seconds']
 out=dict(control_key=args.control,candidate_key=args.key,control=metrics(rows[0]),candidate=metrics(rows[1]),
  control_request=dict(inputs=rows[0]['inputs'],loop=rows[0]['cooling']['description']['spec'],nodes=rows[0]['cooling']['description']['nodes'],initial_cooling_state_MJ=rows[0]['cooling']['initial_state_MJ']),
  candidate_request=dict(inputs=rows[1]['inputs'],loop=rows[1]['cooling']['description']['spec'],nodes=rows[1]['cooling']['description']['nodes'],initial_cooling_state_MJ=rows[1]['cooling']['initial_state_MJ']),
  control_search=None if control_search is None else {k:v for k,v in control_search.items() if k!='selected'},
  candidate_inputs=rows[1]['inputs'],candidate_x=results[1]['x'],candidate_packing=results[1]['packing'],
  search={k:v for k,v in search.items() if k!='selected'},nominal_days=search['selected']['operating_payoff_days'],
  tighter_difference_days=rows[1]['operating_payoff_days']-search['selected']['operating_payoff_days'])
 for label,nominal in [('candidate',search['selected']),('control',None if control_search is None else control_search['selected'])]:
  if nominal is not None:
   balanced=nominal['diagnostic_payoff_days']*nominal['net_liquid_kg']/(nominal['net_liquid_kg']+sum(nominal['closure']['gas_reserve_species_kg']))
   out[label]['nominal_balanced_days']=balanced
   out[label]['tighter_balanced_difference_days']=out[label]['balanced_days']-balanced
 proof=LOCAL/'packing_gate_fix.json'
 if proof.exists():out['packing_gate_fix']=json.loads(proof.read_text())
 (HERE/'coupled_comparison.json').write_text(json.dumps(out,indent=2)+'\n')
 control=out['control'];candidate=out['candidate']
 rowspec=[('Operating-orbit liquid payoff (days)','liquid_only_days',2),('Dry mass (t)','dry_tonnes',2),('Collection compressors (t)','collection_compressor_tonnes',2),('Coast compressors (t)','coast_mass_tonnes',2),('Reserve booster (t)','reserve_booster_tonnes',3),('All compressor hardware (t)','compressor_total_tonnes',2),('New liquid per orbit (kg)','product_kg',3),('Main receiver (m³)','receiver_m3',1),('Thruster reserve (m³)','reserve_volume_m3',1)]
 lines=['<!-- COUPLED_RESULTS_START -->','', '| Tighter-validated local candidate | Valve reserve | High-pressure reserve |','|---|---:|---:|']
 for label,key,precision in rowspec:lines.append(f"| {label} | {control[key]:,.{precision}f} | {candidate[key]:,.{precision}f} |")
 lines+=['',f"Both SLSQP searches terminated successfully, with a 0.05-day payoff accuracy setting: {out['control_search']['solver']['iterations']} iterations in the final feasible-start valve solve and {out['search']['solver']['iterations']} in the gas-reserve solve. These are local continuous solutions within the stated integer hardware branch, not global mixed-integer optima.",'',f"Admission is {100*control['capture_fraction']:.4f}% / {100*candidate['capture_fraction']:.4f}% (valve / high pressure). After later leakage and venting, retained incident mass is {100*control['retained_fraction']:.4f}% / {100*candidate['retained_fraction']:.4f}%. The existing capture constraint measures admission; it must not be described as a 99.9% total-retention guarantee. Later losses are {control['lost_kg']:.3f} / {candidate['lost_kg']:.3f} kg per orbit and are included in the product and payoff figures.",'',f"The high-pressure reserve ranges from {candidate['reserve_min_Pa']/1e5:.2f} to {candidate['reserve_max_Pa']/1e5:.2f} bar and refills from {candidate['reserve_refill_interval_s'][0]/60:.1f} to {candidate['reserve_refill_interval_s'][1]/60:.1f} minutes after perigee. Its axial bay is {candidate['reserve_depth_m']:.2f} m long, replacing the {control['reserve_depth_m']:.2f} m valve-reserve compartment.",'','![Coupled pressure and processing histories](coupled_histories.svg)','','The compact [coupled comparison](coupled_comparison.json) includes exact selected-cycle inputs, optimizer seeds, bounds, termination records, mass budgets, closure residuals and conservation audits.','', '<!-- COUPLED_RESULTS_END -->']
 lines[-1:-1]=[f"At this fixed mission point and integer hardware branch, compact storage saves {control['compressor_total_tonnes']-candidate['compressor_total_tonnes']:.2f} t of compressor hardware and {control['dry_tonnes']-candidate['dry_tonnes']:.2f} t of dry mass, while producing {control['product_kg']-candidate['product_kg']:.3f} kg less liquid per orbit. Payoff is {candidate['liquid_only_days']-control['liquid_only_days']:.2f} days longer. This is a near tie within model uncertainty, not a clear storage win or a general rejection of the architecture. Most of the improvement from the earlier 395.34-day compressor candidate is available with either reserve.",'']
 block='\n'.join(lines)
 readme=HERE/'README.md';text=readme.read_text();start='<!-- COUPLED_RESULTS_START -->';end='<!-- COUPLED_RESULTS_END -->'
 if start in text:text=text[:text.index(start)]+block+text[text.index(end)+len(end):]
 else:text=text.replace('## Coupled reserve conversion\n','## Coupled reserve conversion\n\n'+block+'\n',1)
 readme.write_text(text)

 import matplotlib
 matplotlib.use('Agg')
 import matplotlib.pyplot as plt
 fig,axes=plt.subplots(3,1,figsize=(10,8),sharex=True)
 for r,label in zip(rows,['Valve reserve','High-pressure reserve']):
  t=np.array(r['time_s'])/60;h=r['history']
  axes[0].plot(t,np.array(h['pressure_Pa'])[:,4]/1000,label=label)
  axes[1].plot(t,np.array(h['buffer_Pa'])/1e5,label=label)
  axes[2].plot(t,h['coast_kg_s'],label=label)
 axes[0].set_ylabel('Main receiver (kPa)');axes[1].set_ylabel('Thruster reserve (bar)');axes[1].set_yscale('log');axes[2].set_ylabel('Coast processing (kg/s)');axes[2].set_xlabel('Minutes from perigee')
 axes[0].set_title('Coupled reserve conversion: pressure and actual processing')
 for ax in axes:ax.grid(alpha=.2);ax.legend(fontsize=9)
 fig.tight_layout();fig.savefig(HERE/'coupled_histories.svg');fig.savefig(HERE/'coupled_histories.png',dpi=150);plt.close(fig)
 print(json.dumps({k:v for k,v in out.items() if k not in ['candidate_inputs','candidate_packing']},indent=2))
if __name__=='__main__':main()
