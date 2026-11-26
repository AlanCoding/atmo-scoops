"""Exact, bounded memoization of fixed-geometry warm-loop fluid calculations.

Fin temperatures and primary spacecraft gas states do not affect water properties
or fixed-flow hydraulic conductance. Cache only by every participating fluid
state, without rounding. No interpolation or change to the component equations.
"""
from collections import OrderedDict
from types import MappingProxyType
import numpy as np
from .transient_radiator import Network
from .radiator import SIGMA


class CachedNetwork(Network):
    def __init__(self,*args,cache_limit=256,**kwargs):
        self.cache_limit=cache_limit;self._fluid_cache=OrderedDict();self._flow_cache=OrderedDict()
        self.hits=0;self.misses=0
        super().__init__(*args,**kwargs)

    def _cached(self,cache,key,calculate):
        if key in cache:
            self.hits+=1;cache.move_to_end(key);return cache[key]
        self.misses+=1;value=calculate()
        cache[key]=value
        if len(cache)>self.cache_limit:cache.popitem(last=False)
        return value

    def fluid(self,y):
        def calculate():
            r=super(CachedNetwork,self).fluid(y)
            for v in r.values():
                if isinstance(v,np.ndarray):v.setflags(write=False)
            return MappingProxyType(r)
        return self._cached(self._fluid_cache,tuple(y[:self.nf+1]),calculate)

    def transport(self,y):
        def calculate():
            G,diag=super(CachedNetwork,self).transport(y);G.setflags(write=False)
            return G,MappingProxyType(diag)
        return self._cached(self._flow_cache,tuple(y[:self.nf+1]),calculate)

    def cache_report(self):
        return dict(hits=self.hits,misses=self.misses,fluid_entries=len(self._fluid_cache),
                    transport_entries=len(self._flow_cache),limit=self.cache_limit,rounded=False)

    def solid_jacobian(self,y,exposure):
        """Exact thermal/radiation columns for passive solid temperatures.

        Water coefficients, pump power and the external load are independent of
        these coordinates. Differentiate the same common-pressure continuity /
        energy matrix and local conduction / fourth-power radiation equations.
        """
        a=self.fluid(y);h=a['h'];delta=np.roll(h,1)-h
        mD=np.column_stack((np.diag(a['mT']),a['mP']))
        UD=np.column_stack((np.diag(a['UT']),a['UP']))
        A=np.vstack((UD-h[:,None]*mD+delta[:,None]*(np.cumsum(mD,axis=0)-mD),np.sum(mD,axis=0)))
        G,_=self.transport(y);forcing=np.zeros((self.nf+1,self.nx))
        for i,g in enumerate(G):forcing[i+2,i]=g
        scale=np.max(abs(A),axis=1)
        response=np.linalg.solve(A/scale[:,None],forcing/scale[:,None])
        J=np.zeros((self.size,self.nr));S=np.zeros((self.nr,self.nr))
        stride=self.ny+1
        for i,g in enumerate(G):
            root=i*stride;J[:self.nf+1,root]=response[:,i];S[root,root]-=g
            for j in range(self.ny):
                left=root+j;right=left+1;link=self.Gfin*(2 if j==0 else 1)
                S[left,left]-=link;S[left,right]+=link;S[right,left]+=link;S[right,right]-=link
        area=np.tile(np.r_[2*self.rad.outer*self.length,np.full(self.ny,4*self.dy*self.length)],self.nx)
        radiation=exposure*4*self.p.emissivity*self.p.view*SIGMA*y[self.solid]**3*area
        S[np.diag_indices(self.nr)]-=radiation
        J[self.solid,:]=S/self.solid_capacity.ravel()[:,None]
        return J,radiation
