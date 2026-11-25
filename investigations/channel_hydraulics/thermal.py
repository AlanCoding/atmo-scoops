"""Independent Graetz benchmark for a smooth laminar plate passage.

Constant properties/isothermal walls/parabolic velocity, no axial conduction.
Explicitly prescribed perfect remixing between rows is a second comparison,
not a simulation of the actual staggered geometry.
"""
from functools import lru_cache
import numpy as np
from scipy.linalg import eigh_tridiagonal

@lru_cache(maxsize=8)
def modes(cells):
    if cells<8:raise ValueError('At least eight transverse cells required')
    y=(np.arange(cells)+.5)/cells;u=6*y*(1-y)
    diagonal=np.full(cells,-2.);diagonal[[0,-1]]=-3.
    lam,V=eigh_tridiagonal(diagonal*cells*cells/u,np.ones(cells-1)*cells*cells/np.sqrt(u[:-1]*u[1:]))
    # Flux-weighted bulk temperature with inlet theta=1. Coefficients are
    # nonnegative squares because diffusion is self-adjoint in the u measure.
    w=(V.T@np.sqrt(u))**2/u.sum()
    return lam,w

def log_bulk_temperature(xi,cells=160,rows=1):
    """Log outlet/inlet excess temperature at xi=alpha*L/(u_mean*gap²)."""
    if xi<0 or not isinstance(rows,int) or rows<1:raise ValueError('Invalid thermal coordinate')
    lam,w=modes(cells)
    z=lam*xi/rows
    # Shift by slowest decay so large NTU never underflows into a false zero.
    a=z[-1]
    return float(rows*(a+np.log(np.sum(w*np.exp(z-a)))))

def mean_nusselt(xi,cells=160,rows=1):
    if xi<=0:raise ValueError('Positive developed length required')
    return -log_bulk_temperature(xi,cells,rows)/xi
