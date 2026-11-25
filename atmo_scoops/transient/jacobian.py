"""Bounded adaptive finite differences for physical states plus passive ledgers.

Reuse SciPy's roundoff-aware step selection, with an explicit finite factor cap.
Ledgers never feed this vector field and therefore have exactly zero columns.
See investigations/slit_tail for the measured inactive-column overflow case.
"""
import numpy as np
from scipy.integrate._ivp.common import num_jac

class BoundedJacobian:
    def __init__(self,rhs,physical_size,atol,factor_cap=1e-4):
        self.rhs=rhs;self.physical_size=physical_size;self.atol=atol;self.cap=factor_cap
        self.factor=None;self.calls=0;self.skipped=0;self.capped=0
    def __call__(self,t,y):
        self.calls+=1;base=self.rhs(t,y)
        factor=np.full(len(y),np.sqrt(np.finfo(float).eps)) if self.factor is None else self.factor.copy()
        factor=np.clip(factor,1000*np.finfo(float).eps,self.cap)
        factor[self.physical_size:]=np.sqrt(np.finfo(float).eps)
        def batch(t,states):
            values=[]
            for state in states.T:
                if np.array_equal(state[:self.physical_size],y[:self.physical_size]):
                    values.append(base);self.skipped+=1
                else:
                    if not np.all(np.isfinite(state)):raise FloatingPointError('Nonfinite finite-difference perturbation')
                    values.append(self.rhs(t,state))
            return np.column_stack(values)
        j,updated=num_jac(batch,t,y,base,self.atol,factor)
        self.capped+=int(np.count_nonzero(updated[:self.physical_size]>self.cap))
        self.factor=np.clip(updated,1000*np.finfo(float).eps,self.cap)
        j[:,self.physical_size:]=0.
        if not np.all(np.isfinite(j)):raise FloatingPointError('Nonfinite adaptive Jacobian')
        return j
    def report(self):
        return dict(calls=self.calls,physical_coordinates=self.physical_size,ledger_evaluations_skipped=self.skipped,
                    physical_factor_caps=self.capped,factor_cap_between_calls=self.cap,
                    maximum_internal_retry_factor=10*self.cap,
                    dependency='scipy.integrate._ivp.common.num_jac; validated against installed version in evidence manifest')
