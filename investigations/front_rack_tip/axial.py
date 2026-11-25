"""Conservative axial redistribution of saved rack heat; NOT an inlet CFD model."""
import numpy as np
from scipy.linalg import solve_banded

MW=.0400962
LOW=(20.55859,64.57962,-52.98827,16.95813,-.781847)
HIGH=(46.90222,5.845968,-1.085410,.093021,-3.448876)

def cp(T):
    T=np.asarray(T,dtype=float);t=np.maximum(T,298.)/1000
    a=np.array([np.where(T<=1000,l,h) for l,h in zip(LOW,HIGH)])
    return (a[0]+a[1]*t+a[2]*t*t+a[3]*t**3+a[4]/t**2)/MW

def primitive(T,coeff):
    t=np.asarray(T)/1000;A,B,C,D,E=coeff
    return 1000*(A*t+B*t*t/2+C*t**3/3+D*t**4/4-E/t)/MW

def enthalpy(T):
    T=np.asarray(T,dtype=float)
    low=primitive(np.maximum(T,298.),LOW)-primitive(298.,LOW)
    high=primitive(T,HIGH)-primitive(1000.,HIGH)+primitive(1000.,LOW)-primitive(298.,LOW)
    return np.where(T<298.,cp(298.)*(T-298.),np.where(T<=1000.,low,high))

def temperature(h):
    h=np.asarray(h,dtype=float)
    grid=np.linspace(298.,4000.,7405);values=enthalpy(grid)
    out=np.interp(h,values,grid)
    out=np.where(h<0,298.+h/cp(298.),out)
    if np.any(h>values[-1]):raise ValueError('SiC caloric domain exceeded (4000 K); no phase survival implied')
    # Correct interpolation without expensive per-cell scalar root-finding.
    for _ in range(2):out-=(enthalpy(out)-h)/cp(out)
    return out

def conduction_step(T,cell_mass,G,dt,delta_h,edge_J,whole_mass):
    """Implicit finite-volume step; edge heat replaces uniform heat, never adds it."""
    old=enthalpy(T);source=np.full(len(T),cell_mass*delta_h-cell_mass/whole_mass*edge_J)
    source[0]+=edge_J
    guess=np.asarray(T,dtype=float).copy()
    for _ in range(15):
        flux=G*np.diff(guess)
        conducted=np.r_[flux,0.]-np.r_[0.,flux]
        residual=cell_mass*(enthalpy(guess)-old)-source-dt*conducted
        diagonal=cell_mass*cp(guess)+dt*G*np.r_[1.,np.full(len(T)-2,2.),1.]
        band=np.zeros((3,len(T)));band[1]=diagonal;band[0,1:]=-dt*G;band[2,:-1]=-dt*G
        correction=solve_banded((1,1),band,-residual)
        guess+=correction
        if not np.all(np.isfinite(guess)) or np.min(guess)<200 or np.max(guess)>4000:raise ValueError('Thermal state outside 200–4000 K calculation domain')
        if np.max(np.abs(correction))<1e-9:return guess
    raise RuntimeError('Implicit thermal step failed to converge')

def simulate(times,bulk_K,flux_W_m2,*,mass_kg,row_length_m,edge_area_m2,rows=4,k=40.,nodes=256,dt=.5):
    """One spatial first-row model plus the remaining rows as a uniform inventory.

    flux_W_m2 is an imposed *additional concentration* of the saved heat on the
    first edge. Other rows pay the matching debit. It is not predicted gas flux.
    """
    if rows<2 or nodes<2 or min(mass_kg,row_length_m,edge_area_m2,k,dt)<=0:raise ValueError('Invalid solid geometry/discretization')
    times=np.asarray(times);bulk_K=np.asarray(bulk_K);flux_W_m2=np.asarray(flux_W_m2)
    if not np.all(np.diff(times)>0) or np.any(flux_W_m2<0):raise ValueError('Require increasing time and nonnegative edge-flux prescription')
    grid=np.linspace(times[0],times[-1],int(np.ceil((times[-1]-times[0])/dt))+1)
    bulk=np.interp(grid,times,bulk_K);bh=enthalpy(bulk)
    dx=row_length_m/nodes;cell_mass=mass_kg/rows/nodes;rest_mass=mass_kg*(1-1/rows)
    G=k*edge_area_m2/dx;T=np.full(nodes,bulk[0]);rest_h=float(bh[0])
    surface=[float(T[0])];rest=[float(bulk[0])];errors=[0.];peaks=T.copy();clipped=0;redistributed=0.
    for j,step in enumerate(np.diff(grid),1):
        delta=float(bh[j]-bh[j-1]);requested=float(np.interp((grid[j]+grid[j-1])/2,times,flux_W_m2))*edge_area_m2*step
        available=max(0.,mass_kg*delta);edge=min(requested,available)
        clipped+=int(requested>available and requested>1.)
        T=conduction_step(T,cell_mass,G,step,delta,edge,mass_kg)
        rest_h+=delta-edge/mass_kg
        surface.append(float(T[0]+edge/step/edge_area_m2*dx/(2*k)))
        rest.append(float(temperature(rest_h)));peaks=np.maximum(peaks,T)
        errors.append(float(cell_mass*enthalpy(T).sum()+rest_mass*rest_h-mass_kg*bh[j]))
        redistributed+=edge
    return dict(time_s=grid.tolist(),bulk_K=bulk.tolist(),edge_K=surface,other_rows_K=rest,
        final_first_row_K=T.tolist(),cell_peak_K=peaks.tolist(),cell_centers_m=((np.arange(nodes)+.5)*dx).tolist(),
        maximum_edge_K=max(surface),maximum_bulk_K=float(bulk.max()),
        maximum_energy_residual_J=max(abs(z) for z in errors),redistributed_J=redistributed,
        heat_budget_clipped_steps=clipped,nodes=nodes,dt_s=float(grid[1]-grid[0]),k_W_m_K=k)
