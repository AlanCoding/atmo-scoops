"""Matched one-dimensional solar sizing with the existing finite deployment law.

Replay fixed actual load histories; integrate battery charge clipping and both
conversion efficiencies. This is an electrical subsystem, not gas/thermal closure.
"""
import numpy as np
from scipy.optimize import brentq
from atmo_scoops.transient.hardware import compile_hardware
from atmo_scoops.transient.inputs import read_config
from atmo_scoops.transient.deployment import solar_fraction
from atmo_scoops.reboost import state_at
from atmo_scoops.orbit import MU,R_EARTH

class PowerReplay:
 def __init__(self,r):
  self.r=r;self.d=r['inputs']['design'];self.c=r['inputs']['capabilities']
  self.t=np.array(r['time_s']);self.dt=np.diff(self.t);self.mid=(self.t[:-1]+self.t[1:])/2
  self.hw=compile_hardware(*read_config(r['inputs']));o=self.hw['orbit'];f=self.hw['forcing'];rr,vr,vt=state_at(o,f['time'])
  angle=np.arctan2(vr*o.h/(MU*o.e),(o.h**2/(MU*rr)-1)/o.e)
  sunny=~((rr*np.cos(angle)<0)&(abs(rr*np.sin(angle))<R_EARTH))
  self.sun=np.interp(self.mid,f['time'],sunny.astype(float))
  self.phase=np.where(self.mid<=o.period/2,self.mid,self.mid-o.period)
  self.capacity=self.d['battery_MWh']*3600;self.initial=self.capacity*self.d['battery_initial_soc']
  self.floor=self.capacity*(1-self.c['battery_usable']);self.target=self.initial-100.
  self.load=np.array(r['history']['load_MW'])
  self.baseline=None
 def evaluate(self,area,delta):
  generation=area*self.c['solar_W_m2']/1e6*solar_fraction(abs(self.phase)-self.hw['safe_s'],area,self.c['deployment_m_s'],self.c['solar_clearance_lengths'])*self.sun
  loads=self.load+delta;load=(loads[1:]+loads[:-1])/2
  energy=self.initial;minimum=energy;max_discharge=0.
  for dt,Ps,Pl in zip(self.dt,generation,load):
   surplus=Ps-Pl
   if surplus<=0:
    discharge=-surplus;energy-=dt*discharge/self.c['discharge_eta'];max_discharge=max(max_discharge,discharge)
   else:
    rate=min(surplus,self.d['battery_MW'],max(0,self.d['bus_MW']-Pl))*self.c['charge_eta']
    gap=max(0,self.initial-energy)
    if rate>0:
     crossing=max(0,(gap-20*rate)/rate)
     if dt<=crossing:energy+=dt*rate
     else:energy=self.initial-min(gap,20*rate)*np.exp(-(dt-crossing)/20)
   minimum=min(minimum,energy)
  return dict(terminal_MJ=energy-self.initial,minimum_SOC=minimum/self.capacity,
   margin_MJ=min(energy-self.target,minimum-self.floor),maximum_discharge_MW=max_discharge,
   maximum_load_MW=float(max(loads)))
 def size(self,delta):
  area=self.d['solar_area_m2'];fn=lambda A:self.evaluate(A,delta)['margin_MJ']
  if fn(area*1.5)<0:raise ValueError('Electrical replay has no bracketed feasible array')
  chosen=brentq(fn,area*.3,area*1.5,xtol=1e-5)
  return dict(area_m2=chosen,**self.evaluate(chosen,delta))
 def compare(self,delta):
  if self.baseline is None:self.baseline=self.size(np.zeros_like(self.load))
  new=self.size(delta)
  if new['maximum_discharge_MW']>self.d['battery_MW']*(1+1e-9) or new['maximum_load_MW']>self.d['bus_MW']*(1+1e-9):
   raise ValueError('Electrical replay exceeds installed battery or bus power')
  return dict(baseline_resized=self.baseline,new=new,
   reference_replay=self.evaluate(self.d['solar_area_m2'],np.zeros_like(self.load)),
   delta_solar_kg=(new['area_m2']-self.baseline['area_m2'])*self.c['solar_W_m2']/self.c['solar_W_kg'])
