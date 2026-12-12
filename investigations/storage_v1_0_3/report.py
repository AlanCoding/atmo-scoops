"""Compact comparison and figures; full trajectories stay outside Git."""
import json,math
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
from .trade import HERE,LOCAL,forcing
from .storage import vessel

def main():
 r,f=forcing();storage=json.loads((HERE/'storage_selected.json').read_text())['cases']
 cases=[]
 for name in ['compressor_full','compressor_full_tight','both','tail360','tail_restored','tail_restored_tight']:
  path=LOCAL/name
  if not (path/'result.json').exists():raise ValueError('Missing full-cycle replay '+name)
  request=json.loads((path/'input.json').read_text());result=json.loads((path/'result.json').read_text())
  cases.append(dict(name=name,request=request,result=result))
 (HERE/'compressor_replays.json').write_text(json.dumps(dict(source='investigations/ammonia_fins/orbit_selected.json',cases=cases),indent=2)+'\n')
 chosen=next(z for z in cases if z['name']=='tail_restored_tight');nominal=next(z for z in cases if z['name']=='tail_restored')
 assert chosen['result']['feasible'] and nominal['result']['feasible']
 summaries=[]
 for z in storage:
  v=z['result'];b=z['budget'];mode=z['mode'];sigma=150e6;limit=.6 if mode=='product' else 7.5
  base_vessel=v['vessel']['mass_kg']
  def extra_mass(stress):
   m=vessel(z['pressure_bar']*1.1e5,v['variables']['volume_m3'],limit,allowable=stress)['mass_kg']
   return b['delta_dry_kg']+(m-base_vessel)*(1+r['inputs']['capabilities']['margin'])
  if extra_mass(150e6)*extra_mass(2e9)<0:break_even=brentq(extra_mass,150e6,2e9)/1e6
  else:break_even=None
  summaries.append(dict(mode=mode,nominal_bar=z['pressure_bar'],conditional_days=b['conditional_payoff_days'],delta_days=b['conditional_payoff_days']-r['operating_payoff_days'],delta_dry_tonnes=b['delta_dry_kg']/1000,
   vessel_and_support_tonnes=v['vessel']['mass_kg']/1000,booster_tonnes=v['booster_mass_kg']/1000,tank_and_service_tonnes=v['tank_mass_kg']/1000,
   storage_m3=v['variables']['volume_m3'],package_m3=v['package_m3'],sphere_count=v['vessel']['count'],sphere_diameter_m=v['vessel']['outer_diameter_m'],
   initial_charge_kg=v['tank']['initial_kg'],protected_heel_kg=v['tank']['heel_kg'],peak_pressure_bar=v['tank']['maximum_Pa']/1e5,minimum_withdrawal_bar=v['tank']['minimum_feed_Pa']/1e5,
   break_even_aluminum_density_allowable_MPa=break_even,
   extra_cryogenic_machine_mass_to_reverse_sign_tonnes=max(0,b['delta_dry_kg'])/(1+r['inputs']['capabilities']['margin'])/1000))
 out=dict(reference=dict(days=r['operating_payoff_days'],dry_tonnes=r['dry_kg']/1000,product_kg=r['net_liquid_kg'],propellant_kg=f['propellant_kg'],period_min=(f['time'][-1]-f['time'][0])/60,
    diameter_m=9,length_m=540,perigee_km=r['inputs']['design']['perigee_km'],apogee_km=r['inputs']['design']['apogee_km']),
   compressors=dict(selected_case=chosen['name'],days=chosen['result']['operating_payoff_days'],dry_tonnes=chosen['result']['dry_kg']/1000,
    capture_fraction=chosen['result']['capture_fraction'],nominal_days=nominal['result']['operating_payoff_days'],
    resolution_difference_days=chosen['result']['operating_payoff_days']-nominal['result']['operating_payoff_days'],
    delta_days=chosen['result']['operating_payoff_days']-r['operating_payoff_days'],stop_s=360,
    status='Feasible capacity-optimized hardware replay, not a new global constrained design optimum'),storage=summaries,
   status='v1.0.3 investigation; published v1.0.2 unchanged. Storage budgets are conditional, not full-craft feasibility claims.')
 (HERE/'comparison.json').write_text(json.dumps(out,indent=2)+'\n')
 import matplotlib
 matplotlib.use('Agg')
 import matplotlib.pyplot as plt
 fig,ax=plt.subplots(figsize=(8.5,4.5))
 for mode,label in [('product','Product to gas'),('reserve','Thruster reserve to high pressure'),('shared','Shared product / thruster bank')]:
  points=[z for z in json.loads((HERE/f'{mode}_results.json').read_text())['cases'] if z['accepted']]
  ax.plot([z['pressure_bar'] for z in points],[z['budget']['conditional_payoff_days']-r['operating_payoff_days'] for z in points],marker='o',label=label)
 ax.axhline(0,color='black',lw=.8);ax.set_xscale('log');ax.set_xlabel('Nominal storage pressure (bar)');ax.set_ylabel('Conditional change in payoff (days)')
 ax.set_title('Gas-storage trade at fixed v1.0.2 collection');ax.grid(alpha=.2);ax.legend(fontsize=9);fig.tight_layout();fig.savefig(HERE/'storage_pressure.svg');fig.savefig(HERE/'storage_pressure.png',dpi=160);plt.close(fig)
 fig,axes=plt.subplots(2,1,figsize=(10,6),sharex=True)
 for mode,label in [('product','Product only'),('reserve','Reserve only'),('shared','Shared')]:
  h=np.load(LOCAL/f'{mode}_selected_history.npz')['history'];hours=(h[:,0]-f['time'][0])/3600
  axes[0].plot(hours,h[:,2]/1e5,label=label);axes[1].plot(hours,h[:,1],label=label)
 axes[0].set_ylabel('Tank pressure (bar)');axes[1].set_ylabel('Tank gas inventory (kg)');axes[1].set_xlabel('Elapsed time over five collection orbits (hours)')
 axes[0].set_title('Finite filling, propulsion withdrawal and fifth-coast product handoff')
 for ax in axes:ax.grid(alpha=.2);ax.legend(fontsize=9)
 fig.tight_layout();fig.savefig(HERE/'storage_histories.svg');fig.savefig(HERE/'storage_histories.png',dpi=160);plt.close(fig)
 print(json.dumps(out,indent=2))
if __name__=='__main__':main()
