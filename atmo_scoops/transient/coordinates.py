"""Exact homogeneous-air subspace, with full exported physical inventories.

This is an explicit numerical coordinate choice, not a composition model or
species reset. Mixing and changing-composition cases retain the full coordinates.
"""
import numpy as np
from .thermo import Y
GROUPS=(0,3,6,9,12,27,35)
SPECIES_INDICES=np.array([[i,i+1,i+2] for i in GROUPS])

class Coordinates:
    def __init__(self,mode,initial,inlet_fractions,mixing_ratio,physical_size=40):
        self.mode=mode;self.size=len(initial);self.max_rate_residual=0.;self.exported_physical_size=physical_size
        if not isinstance(physical_size,int) or not 40<=physical_size<=len(initial):raise ValueError('Unsupported physical state layout')
        if mode=='full':
            self.physical_size=physical_size;self.initial_roundoff=0.;return
        if mode!='fixed_air':raise ValueError('Unknown state coordinates')
        if mixing_ratio!=0 or not np.array_equal(np.asarray(inlet_fractions),Y):
            raise ValueError('fixed_air coordinates require zero mixing and the fixed nominal inlet composition')
        groups=[];i=0
        while i<self.size:
            n=3 if i in GROUPS else 1;groups.append((i,n));i+=n
        self.groups=groups;self.physical_size=sum(i<physical_size for i,n in groups)
        self.C=np.zeros((len(groups),self.size));self.E=np.zeros((self.size,len(groups)))
        for j,(i,n) in enumerate(groups):
            self.C[j,i:i+n]=1;self.E[i:i+n,j]=Y if n==3 else 1
        reconstructed=self.expand(self.pack(initial))
        error=np.abs(reconstructed-initial)
        if np.any(error>5e-13*np.maximum(1.,np.abs(initial))):
            raise ValueError('Initial inventories do not lie in the fixed-air composition subspace')
        self.initial_roundoff=float(error.max())

    def pack(self,full):
        return full if self.mode=='full' else self.C@full

    def expand(self,reduced):
        return reduced if self.mode=='full' else self.E@reduced

    def derivative(self,full_rate):
        if self.mode=='full':return full_rate
        reduced=self.C@full_rate
        actual=full_rate[SPECIES_INDICES];expected=actual.sum(axis=1)[:,None]*Y
        errors=np.max(np.abs(actual-expected),axis=1)
        self.max_rate_residual=max(self.max_rate_residual,float(errors.max()))
        if np.any(errors>1e-10*np.maximum(1.,np.max(np.abs(actual),axis=1))):
            raise ValueError('A physical source leaves the fixed-air subspace; use full species coordinates')
        return reduced

    def report(self):
        return dict(mode=self.mode,integrated_physical_coordinates=self.physical_size,
                    exported_physical_coordinates=self.exported_physical_size,initial_roundoff=self.initial_roundoff,
                    maximum_invariant_rate_residual_kg_s=self.max_rate_residual)
