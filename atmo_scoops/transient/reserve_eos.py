"""Optional finite-density reserve EOS, aligned to primary energy references.

Tabulated frozen molecular air, not reacting gas. Linear density/temperature
interpolation avoids calling a nonlinear flash inside the differential solver.
The primary energy offset is matched at 1 bar / 340 K; enthalpy always satisfies
h = u + p/rho, so gas ports conserve the stored real-gas internal energy.
"""
from functools import lru_cache
import numpy as np
import CoolProp.CoolProp as CP
from ..compressor import RealAir
from .thermo import properties,Y

class ReserveEOS:
 def __init__(self):
  self.T=np.linspace(180.,800.,311);self.rho=np.geomspace(.0001,80.,161)
  air=RealAir();f=air.fluid;th=properties()
  f.update(CP.PT_INPUTS,1e5,340.)
  offset=float(Y@th.at(340.)[0])-f.hmass()
  self.u=np.empty((len(self.rho),len(self.T)));self.p=np.empty_like(self.u)
  for i,rho in enumerate(self.rho):
   for j,T in enumerate(self.T):
    f.update(CP.DmassT_INPUTS,rho,T);self.u[i,j]=f.umass()+offset;self.p[i,j]=f.p()
  if np.any(np.diff(self.u,axis=1)<=0):raise ValueError('Nonmonotonic gas caloric table')
 def curves(self,rho):
  if not self.rho[0]<=rho<=self.rho[-1]:raise ValueError('Reserve density outside EOS table')
  i=int(np.clip(np.searchsorted(self.rho,rho)-1,0,len(self.rho)-2))
  a=(rho-self.rho[i])/(self.rho[i+1]-self.rho[i])
  return (1-a)*self.u[i]+a*self.u[i+1],(1-a)*self.p[i]+a*self.p[i+1]
 def at(self,rho,T):
  if not self.T[0]<=T<=self.T[-1]:raise ValueError('Reserve temperature outside EOS table')
  u,p=self.curves(rho);uu=float(np.interp(T,self.T,u));pp=float(np.interp(T,self.T,p))
  return dict(T=T,p=pp,u=uu,h=uu+pp/rho)
 def from_u(self,rho,u):
  curve,_=self.curves(rho)
  if not curve[0]<=u<=curve[-1]:raise ValueError('Reserve energy outside EOS table')
  return self.at(rho,float(np.interp(u,curve,self.T)))
 def delivery_h(self,p,T):
  # Fixed-temperature pressure is monotonic in the single-phase table.
  j=int(np.clip(np.searchsorted(self.T,T)-1,0,len(self.T)-2));a=(T-self.T[j])/(self.T[j+1]-self.T[j])
  pp=(1-a)*self.p[:,j]+a*self.p[:,j+1]
  if not pp[0]<=p<=pp[-1] or not 0<=a<=1:raise ValueError('Reserve delivery outside EOS table')
  rho=float(np.interp(p,pp,self.rho))
  return self.at(rho,T)['h']

@lru_cache(maxsize=1)
def reserve_eos():return ReserveEOS()
