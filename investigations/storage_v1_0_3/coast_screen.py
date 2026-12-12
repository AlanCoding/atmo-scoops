"""Current coast train capacity envelope; retain head/displacement coupling."""
import json,math
from pathlib import Path
import numpy as np
from atmo_scoops.transient.io import read_result
from atmo_scoops.transient.thermo import properties,Y
from atmo_scoops.compressor import Compressor,bank_mass,RealAir
from .compressor_screen import SOURCE,HERE

def main():
 r=read_result(SOURCE);h=r['history'];d=r['inputs']['design'];c=r['inputs']['capabilities'];t=np.array(r['time_s']);m=np.array(h['coast_kg_s']);th=properties();th.table_enabled=True
 mask=m>1e-12;ids=np.flatnonzero(mask);T=np.array(h['gas_K'])[:,4];p=np.array(h['coast_suction_Pa']);Tw=np.array(h['warm_K']);R=float(Y@th.R)
 w=np.zeros((len(t),3));q=np.zeros_like(w)
 for k in ids:
  pin=p[k];temp=T[k];ratio=max(1.,1e5/pin)**(1/3)
  for j in range(3):
   q[k,j]=m[k]*R*temp/pin
   w[k,j]=th.compression(temp,pin,pin*ratio,Y,c['eta_compressor'])
   temp=min(temp+w[k,j]/th.at(temp,Y)[1],Tw[k]+20);pin*=ratio
 spec=Compressor(module_diameter_m=.5,tip_speed_m_s=350.,axial_velocity_m_s=100.);inlet=RealAir().state(float(p[np.argmax(m)]),float(T[np.argmax(m)]))
 rowhead=spec.loading_coefficient*(spec.tip_speed_m_s*(1+spec.hub_tip_ratio)/2)**2
 cases=[]
 for floor in [d['cutoff_Pa'],.3,1.,3.,10.,30.]:
  active=mask&(p>=floor);choices=[]
  for n in range(1,100):
   H=n*rowhead
   if max(w[active].ravel())>=H:continue
   S=max(np.max(q[active,j]/(d['coast_suction_fractions'][j]*(1-(w[active,j]/H)**2))) for j in range(3))
   ramp=np.clip((p[active]-d['cutoff_Pa'])/d['cutoff_Pa'],1e-20,1)
   agg=m[active]*R*T[active]/(np.maximum(p[active]-.03,1e-20)*ramp*(1-(w[active].sum(axis=1)/(3*H))**2))
   S=max(S,float(max(agg)))
   banks=[bank_mass(S*f,np.nextafter(H,0.),d['coast_motor_MW']*1e6/3,spec,inlet) for f in d['coast_suction_fractions']]
   choices.append(dict(head_J_kg=3*H,suction_m3_s=S,rows=n,mass_kg=sum(b['total_kg'] for b in banks),banks=banks))
  best=min(choices,key=lambda z:z['mass_kg'])
  omitted=float(np.trapezoid(np.where(active,0,m),t))
  cases.append(dict(cutoff_Pa=floor,omitted_prescribed_kg=omitted,selected=best))
 out=dict(original_mass_kg=r['hardware']['masses_kg']['coast_compressors'],cases=cases,scope='Fixed-history capacity screen; tiny pressure-tail cutoff is not implicitly acceptable collection loss')
 (HERE/'coast_screen.json').write_text(json.dumps(out,indent=2)+'\n')
 for z in cases:print(z['cutoff_Pa'],z['omitted_prescribed_kg'],{k:v for k,v in z['selected'].items() if k!='banks'})
if __name__=='__main__':main()
