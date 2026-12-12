"""Five-pass real-gas downstream storage experiment with fixed upstream forcing.

This is a subsystem trade, not a replacement coupled flight model. Compression
uses HEOS isentropic endpoints and finite efficiency; tank temperatures evolve
with finite UA and mass/enthalpy ports. Product and startup charge stay separate.
"""
from dataclasses import dataclass
import math
import numpy as np
import CoolProp.CoolProp as CP
from scipy.optimize import brentq
from atmo_scoops.compressor import RealAir,Compressor,bank_mass
from atmo_scoops.low_density import gas_update

class Air(RealAir):
 def state(self,p,T):
  if not 1e-4<=p<=3.3e7 or not 180<=T<=2000:raise ValueError('Storage property domain')
  f=gas_update(self.fluid,p,T)
  return dict(p_Pa=float(p),T_K=float(T),h_J_kg=f.hmass(),s_J_kg_K=f.smass(),cp_J_kg_K=f.cpmass(),rho_kg_m3=f.rhomass(),sound_m_s=f.speed_sound(),mu_Pa_s=f.viscosity(),Z=f.compressibility_factor())
 def density_state(self,rho,T):
  self.fluid.update(CP.DmassT_INPUTS,float(rho),float(T))
  f=self.fluid
  return f.p(),f.umass(),f.hmass(),f.cvmass(),f.cpmass()

def vessel(P,V,diameter_limit,*,allowable=150e6,density=2700.,support=1.5,proof=1.5,fitting_kg=3.):
 # Exact spherical Lamé inner-wall hoop stress. No thin-wall extrapolation at
 # large P/S. The allowable is conditional, not a certified fatigue allowable.
 pd=P*proof
 if pd>=2*allowable:raise ValueError('Pressure exceeds thick-sphere domain')
 ratio=((2*allowable+2*pd)/(2*allowable-pd))**(1/3)
 rmax=max(1e-4,(diameter_limit-.02)/(2*ratio))
 count=math.ceil(V/(4*math.pi*rmax**3/3))
 ri=(3*V/(4*math.pi*count))**(1/3);ro=max(ri+.001,ri*ratio)
 wall=count*4*math.pi/3*(ro**3-ri**3)*density
 boxes=count*(2*ro+.02)**3
 return dict(count=count,internal_m3=V,outer_diameter_m=2*ro,wall_m=ro-ri,
  shell_kg=wall,support_kg=wall*(support-1),fittings_kg=count*fitting_kg,
  mass_kg=wall*support+count*fitting_kg,package_m3=boxes,rated_Pa=P)

@dataclass
class StorageProblem:
 time: np.ndarray
 warm_K: np.ndarray
 product_flow: np.ndarray
 prop_flow: np.ndarray
 low_compressor_MW: np.ndarray
 old_plant_MW: np.ndarray
 product_kg: float
 propellant_kg: float
 eta_motor: float
 eta_compressor: float
 exchanger_UA_per_kg: float
 baseline: dict
 mode: str='product'
 pressure_bar: float=50.
 steps_s: float=10.

 def prepare(self):
  self.air=Air();self.P=self.pressure_bar*1e5
  self.store_product=self.mode in ('product','shared');self.store_prop=self.mode in ('reserve','shared')
  self.ratio=(self.product_kg*self.store_product+self.propellant_kg*self.store_prop)/self.product_kg
  self.rate=self.product_flow*self.ratio
  self.out=self.prop_flow if self.store_prop else self.prop_flow*0
  # Constant delivery-pressure booster followed by a regulator. It deliberately
  # does not claim the benefit of lower head when the product bank is emptier.
  self.stages=max(1,math.ceil(math.log(self.P/1e5)/math.log(3)))
  tempgrid=np.linspace(min(self.warm_K)+20,max(self.warm_K)+20,17)
  powers=[];hin=[];qs=[];heads=[]
  for T in tempgrid:
   train=self.air.train(1e5,float(T),self.P,self.stages,float(T),self.eta_compressor)
   powers.append(sum(z['shaft_J_kg'] for z in train));hin.append(self.air.state(self.P,T)['h_J_kg'])
   qs.append([1/z['inlet']['rho_kg_m3'] for z in train]);heads.append([z['shaft_J_kg'] for z in train])
  self.work=np.interp(self.warm_K+20,tempgrid,powers)
  self.hin=np.interp(self.warm_K+20,tempgrid,hin)
  self.inlet_h=np.array([self.air.state(1e5,T+20)['h_J_kg'] for T in self.warm_K])
  self.booster_W=self.rate*self.work/self.eta_motor
  spec=Compressor(module_diameter_m=.5,tip_speed_m_s=350.,axial_velocity_m_s=100.)
  self.banks=[]
  for j in range(self.stages):
   Q=1.15*max(self.rate)*max(q[j] for q in qs);H=1.25*max(h[j] for h in heads)
   W=1.15*max(self.rate)*max(h[j] for h in heads)/self.eta_motor
   self.banks.append(bank_mass(Q,H,W,spec,self.air.state(1e5,400)))
  self.booster_mass=sum(b['total_kg'] for b in self.banks)
  self.booster_UA=1.15*max(self.rate*self.work)/20
  self.booster_mass+=self.booster_UA/self.exchanger_UA_per_kg
  self.booster_heat=self.booster_W+self.rate*(self.inlet_h-self.hin)
  self.grid=np.unique(np.r_[self.time[0],np.arange(self.time[0],self.time[-1],self.steps_s),self.time[-1],-self.baseline['burn_s']/2,self.baseline['burn_s']/2,self.baseline['plant_start_s'],self.baseline['plant_stop_s']])
  self.grid=self.grid[(self.grid>=self.time[0])&(self.grid<=self.time[-1])]
  self.dt=np.diff(self.grid);mid=(self.grid[1:]+self.grid[:-1])/2
  self.dm_in=np.interp(mid,self.time,self.rate)*self.dt
  self.dm_out=np.interp(mid,self.time,self.out)*self.dt
  # Correct only temporal quadrature to exact source ledgers; not collection
  # efficiency. The multipliers are retained in output for resolution review.
  self.in_scale=(self.product_kg*self.store_product+self.propellant_kg*self.store_prop)/sum(self.dm_in)
  self.out_scale=self.propellant_kg/sum(self.dm_out) if self.store_prop else 1.
  self.dm_in*=self.in_scale;self.dm_out*=self.out_scale
  self.export=np.where(mid>=self.baseline['plant_stop_s'],self.dt,0.)
  self.export*=5*self.product_kg*self.store_product/max(sum(self.export),1e-30)
  self.warm=np.interp(mid,self.time,self.warm_K);self.feed_h=np.interp(mid,self.time,self.hin)
  self.maxnew=5*self.product_kg*self.store_product+self.propellant_kg*self.store_prop
  return self

 def cycle(self,V,UA,heel,T0,*,histories=False):
  initial=heel+self.propellant_kg*self.store_prop;m=initial;T=T0
  p,u,h,cv,cp=self.air.density_state(m/V,T);U=m*u
  min_feed=math.inf;maxP=p;minT=T;maxT=T;Q=0.;flowH=0.;mass_error=0.;history=[]
  for cyc in range(5):
   for k,dt in enumerate(self.dt):
    mi=self.dm_in[k];mo=self.dm_out[k]+(self.export[k] if cyc==4 else 0.);mn=m+mi-mo
    if mn<=0:return dict(valid=False,reason='inventory exhausted')
    target=U+mi*self.feed_h[k];Tw=self.warm[k]
    guess=T
    for it in range(12):
     if not 180<=guess<=800:return dict(valid=False,reason='temperature domain')
     pp,uu,hh,ccv,ccp=self.air.density_state(mn/V,guess)
     residual=mn*uu+mo*hh+dt*UA*(guess-Tw)-target
     correction=residual/(mn*ccv+mo*ccp+dt*UA)
     guess-=correction
     if abs(correction)<1e-8:break
    else:raise RuntimeError('Tank thermal Newton did not converge')
    T=guess;p,u,h,cv,cp=self.air.density_state(mn/V,T)
    newU=mn*u;qh=dt*UA*(T-Tw)
    balance=newU-U-mi*self.feed_h[k]+mo*h+qh
    mass_error=max(mass_error,abs(balance));Q+=qh;flowH+=mi*self.feed_h[k]-mo*h
    U=newU;m=mn;maxP=max(maxP,p);minT=min(minT,T);maxT=max(maxT,T)
    if mo>0:min_feed=min(min_feed,p)
    if histories:history.append([cyc*(self.time[-1]-self.time[0])+self.grid[k+1],m,p,T,qh/dt])
   # Product remains until five passes. No product is consumed as propulsion
   # beyond the explicit scheduled mass and protected heel inventory.
  product=5*self.product_kg*self.store_product
  # Offload was a finite enthalpy port during the last coast, not an
  # instantaneous deletion of internal energy at unchanged temperature.
  before=initial+product
  return dict(valid=True,final_K=T,initial_K=T0,maximum_Pa=maxP,minimum_feed_Pa=min_feed if (self.store_prop or self.store_product) else None,
    min_K=minT,max_K=maxT,heat_J_per_cycle=Q/5,initial_kg=initial,pre_offload_kg=before,post_offload_kg=m,
    produced_kg=product,mass_recurrence_kg=m-initial,energy_balance_max_J=mass_error,
    closure_K=T-T0,heel_kg=heel,history=history,quadrature_in_scale=self.in_scale,quadrature_out_scale=self.out_scale)

 def evaluate(self,z,histories=False):
  V,UA,heel=np.exp(z[:3]);T0=z[3]
  tank=self.cycle(V,UA,heel,T0,histories=histories)
  if not tank['valid']:return dict(valid=False,objective=1e6,constraints=[-1e3]*5,closure=1e3,tank=tank)
  # Product-only must fit existing annular package slots. A reserve conversion
  # can occupy a short full-bore end section; its low-pressure-buffer displacement
  # is separately tested, not silently deleted.
  limit=.60 if self.mode=='product' else 7.5
  vessel_info=vessel(self.P*1.1,V,limit)
  tank_mass=vessel_info['mass_kg']+UA/self.exchanger_UA_per_kg+500.
  mass=tank_mass+self.booster_mass
  available=self.baseline['annular_spare_m3'] if self.mode=='product' else self.baseline['buffer_spare_m3']
  package=vessel_info['package_m3']+(mass-vessel_info['mass_kg'])/self.baseline['machinery_kg_m3']
  constraints=[1-tank['maximum_Pa']/self.P,(tank['minimum_feed_Pa']/1e5-1) if (self.store_prop or self.store_product) else 1.,(500-tank['max_K'])/100,(tank['min_K']-200)/100,(available-package)/max(available,1)]
  return dict(valid=True,objective=mass/10000,constraints=constraints,closure=tank['closure_K']/10,
   tank=tank,vessel=vessel_info,mass_kg=mass,tank_mass_kg=tank_mass,booster_mass_kg=self.booster_mass,
   package_m3=package,variables=dict(volume_m3=V,UA_W_K=UA,heel_kg=heel,initial_K=T0))
