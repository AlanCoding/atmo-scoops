"""Independent first physical SiC-row temperature diagnostic.

A finite-capacity row meets the admitted stagnated stream before bulk mixing.
Equilibrium stagnation supplies an enthalpy-conserving inlet boundary, not an
assigned fraction of kinetic power. The original cycle is never modified.
"""
from copy import deepcopy
import math
import numpy as np
import cantera as ct
from scipy.integrate import solve_ivp
from .plates import conductance
from .thermo import properties,Y
from ..racks import Racks
from ..chambers.materials import material
from .hardware import compile_hardware
from .inputs import read_config


def row_geometry(bank):
    if bank.get('lattice')!='parallel_plates':raise ValueError('Front-row diagnostic requires plates')
    n=bank.get('row_count',1);g=deepcopy(bank)
    for k in ('mass_kg','solid_m3','wetted_m2','envelope_m3','rack_depth_m'):
        g[k]/=n
    # A single physical row cannot borrow the smaller equivalent gap created
    # by all the successive offset rows. Use its actual channel clearance.
    g.update(row_count=1,thermal_model='developing')
    return g


def heat_rate(Tmetal,flow,hot_T,hot_h,hot_cp,hot_R,p,g):
    if flow<=0:return 0.,0.,0.
    th=properties();wall_h=float(Y@th.at(Tmetal)[0]);dh=max(0.,hot_h-wall_h)
    if hot_T<=Tmetal or dh==0:return 0.,0.,0.
    UA,info=conductance(p,(hot_T+Tmetal)/2,flow,g['frontal_m2'],g,
                        Racks(metal_conductivity_W_m_K=40.),R=hot_R,cp=hot_cp)
    # Secant enthalpy capacity includes the energy released on equilibrium
    # cooling/recombination. This is a reduced equilibrium HX, not kinetics.
    capacity=flow*dh/(hot_T-Tmetal)
    eps=-math.expm1(-UA/max(capacity,1e-30))
    return eps*flow*dh,eps,info['h_W_m2_K']


def evaluate(result,step_s=.5,limit_K=1000.,onset_K=900.):
    if result['inputs']['design']['materials'][0]!='sic':raise ValueError('Expected SiC first row')
    if not 0<step_s<=2 or not 298<onset_K<limit_K<=4000:raise ValueError('Invalid row settings')
    cfg=result['inputs'];d=cfg['design'];h=compile_hardware(*read_config(cfg));g=row_geometry(h['geometry'][0])
    t=np.asarray(result['time_s']);grid=np.arange(max(-300.,t[0]),min(d['pump_stop_s'],t[-1])+step_s/2,step_s)
    flow=np.maximum(0,np.interp(grid,t,result['history']['admitted_kg_s']))
    p=np.maximum(1e-5,np.interp(grid,t,np.asarray(result['history']['pressure_Pa'])[:,0]))
    # Tabulate smooth equilibrium boundary at 2 s, adding the grid endpoints.
    bt=np.unique(np.r_[grid[0],np.arange(grid[0],grid[-1],2.),grid[-1]])
    species=ct.Species.list_from_file('airNASA9.yaml')
    species += [z for z in ct.Species.list_from_file('nasa_gas.yaml') if z.name=='Ar']
    gas=ct.Solution(thermo='ideal-gas',species=species);mix=dict(N2=.755,O2=.232,Ar=.013)
    gas.TPY=298.15,1e5,mix;href=gas.enthalpy_mass
    boundary=[];max_error=0.
    for ti in bt:
        pressure=max(1e-5,float(np.interp(ti,grid,p)))
        ambient=float(np.interp(ti,h['forcing']['time'],h['forcing']['temperature']))
        v=float(np.interp(ti,h['forcing']['time'],h['forcing']['speed']))
        gas.TPY=max(200.,ambient),pressure,mix
        target=gas.enthalpy_mass+gas.cp_mass*min(0.,ambient-200.)+.5*v*v
        gas.HP=target,pressure;gas.equilibrate('HP',rtol=1e-9,max_steps=3000)
        max_error=max(max_error,abs(gas.enthalpy_mass-target))
        boundary.append((gas.T,gas.enthalpy_mass-href,gas.cp_mass,ct.gas_constant/gas.mean_molecular_weight))
    boundary=np.array(boundary);mat=material('sic')
    # Use the existing extended SiC caloric law, without the primary model's
    # 1000 K coefficient clamp. Above-limit temperatures must remain calculable.
    from investigations.front_rack_tip.axial import cp
    initial=d['rack_initial_K'][0]
    def rate(ti,y):
        a=[float(np.interp(ti,bt,boundary[:,i])) for i in range(4)]
        q,_,_=heat_rate(float(y[0]),float(np.interp(ti,grid,flow)),*a,float(np.interp(ti,grid,p)),g)
        return [q/(g['mass_kg']*float(cp(y[0])))]
    sol=solve_ivp(rate,(grid[0],grid[-1]),[initial],t_eval=grid,rtol=1e-7,atol=1e-6,max_step=step_s)
    if not sol.success:raise RuntimeError(sol.message)
    peak=float(max(sol.y[0]));j=int(np.argmax(sol.y[0]));power=[];eff=[];hc=[]
    for ti,Tm in zip(grid,sol.y[0]):
        a=[float(np.interp(ti,bt,boundary[:,i])) for i in range(4)]
        q,e,hc0=heat_rate(Tm,float(np.interp(ti,grid,flow)),*a,float(np.interp(ti,grid,p)),g)
        power.append(q);eff.append(e);hc.append(hc0)
    from investigations.front_rack_tip.penalty import Policy,score
    policy=Policy(onset_K=onset_K,limit_K=limit_K)
    result_score=score(result['diagnostic_payoff_days'],peak,policy)
    return dict(**result_score,peak_time_s=float(grid[j]),row_mass_kg=g['mass_kg'],row_wetted_m2=g['wetted_m2'],
        row_depth_m=g['rack_depth_m'],physical_gap_m=g['gap_m'],peak_gas_K=float(boundary[:,0].max()),
        peak_h_W_m2_K=max(hc),absorbed_J=float(np.trapezoid(power,grid)),
        equilibrium_enthalpy_error_J_kg=max_error,step_s=step_s,
        conditional_candidate_feasible=bool(result['feasible'] and peak<limit_K),
        boundary='Admitted gas, complete-stagnation chemical equilibrium at saved front pressure; finite-enthalpy single-row convection. No assigned heat fraction.',
        scope='Diagnostic physical-row average; no feedback, extra heat debit, inlet shock map, surface catalysis, or sub-row tip resolution.')
