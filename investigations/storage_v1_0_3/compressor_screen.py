"""Current-reference head/displacement trade, with explicit tail mass accounting."""
import json,hashlib
from pathlib import Path
import numpy as np
from atmo_scoops.transient.io import read_result
from atmo_scoops.transient.thermo import properties,Y
from atmo_scoops.compressor import Compressor,RealAir
from investigations.compressor_map.envelope import candidates
HERE=Path(__file__).resolve().parent
SOURCE=Path('.local-artifacts/ammonia_fins/orbit_tight10.json.gz')

def main():
 r=read_result(SOURCE);h=r['history'];d=r['inputs']['design'];c=r['inputs']['capabilities']
 t=np.array(r['time_s']);p=np.array(h['pressure_Pa']);T=np.array(h['gas_K']);m=np.array(h['pump_kg_s'])
 w=np.divide(np.array(h['stage_compression_base_MW'])[:,:4]*1e6*c['eta_motor'],m,out=np.zeros_like(m),where=m>1e-14)
 ramp=np.clip((p[:,:4]-d['cutoff_Pa'])/d['cutoff_Pa'],0,1)
 den=np.maximum(p[:,:4]-.03,0)*ramp
 q=np.divide(m*float(Y@properties().R)*T[:,:4],den,out=np.zeros_like(m),where=den>0)
 spec=Compressor(module_diameter_m=.5,tip_speed_m_s=350.,axial_velocity_m_s=100.);air=RealAir();banks=[]
 for i,old in enumerate(r['hardware']['banks']):
  k=np.argmax(m[:,i]);inlet=air.state(float(p[k,i]),float(T[k,i]));cases=[]
  for stop in [600.,360.,300.,240.,180.,120.]:
   active=(t<=stop)&(m[:,i]>1e-12)
   cs=candidates(np.where(active,q[:,i],0),w[:,i],old['design_electric_W'],spec,inlet,r['hardware']['geometry'][i]['frontal_m2'])
   fitting=[z for z in cs if z['fits_front']]
   best=min(fitting,key=lambda z:z['bank']['total_kg']) if fitting else None
   ts=np.r_[stop,t[t>stop]]
   tail=float(np.trapezoid(np.interp(ts,t,m[:,i]),ts))
   cases.append(dict(stop_s=stop,discarded_transfer_kg=tail,choice=best))
  kh=int(np.argmax(w[:,i]));banks.append(dict(stage=i+1,original=old,cases=cases,max_work_J_kg=float(w[kh,i]),max_work_time_s=float(t[kh]),flow_at_max_work_kg_s=float(m[kh,i]),throughput_kg=float(np.trapezoid(m[:,i],t))))
 out=dict(source=str(SOURCE),source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),source_days=r['operating_payoff_days'],banks=banks,scope='Prescribed-history capacity screen. No new payoff or closure claimed until coupled replay.')
 (HERE/'compressor_screen.json').write_text(json.dumps(out,indent=2)+'\n')
 for b in banks:
  print('Stage',b['stage'],'old_t',b['original']['total_kg']/1000,'peak_head',b['max_work_J_kg'],'peak_time',b['max_work_time_s'],'peak_flow',b['flow_at_max_work_kg_s'])
  for z in b['cases']:
   v=z['choice'];print(z['stop_s'],z['discarded_transfer_kg'],None if v is None else [v['rows'],v['bank']['total_kg']/1000,v['suction_m3_s'],v['head_J_kg']])
if __name__=='__main__':main()
