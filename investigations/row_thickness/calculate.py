"""Offline serial-row thermal inertia and fixed-pitch hydraulic comparison.

No primary cycle equations or hardware budgets are altered here.
"""
import json
from pathlib import Path
from copy import deepcopy
import numpy as np
import cantera as ct
from scipy.optimize import brentq,least_squares
from scipy.integrate import quad
from atmo_scoops.transient.io import read_result
from atmo_scoops.transient.inputs import read_config
from atmo_scoops.transient.hardware import compile_hardware
from atmo_scoops.transient.plates import geometry,conductance,diagnostics
from atmo_scoops.transient.thermo import properties,Y
from atmo_scoops.racks import Racks
from investigations.front_rack_tip.axial import cp

HERE=Path(__file__).resolve().parent


class Experiment:
    def __init__(self,result,dt=2.):
        self.result=result;self.hw=compile_hardware(*read_config(result['inputs']))
        d=result['inputs']['design'];self.bank=self.hw['geometry'][0]
        self.initial=d['rack_initial_K'][0];self.dt=dt
        self.time=np.arange(-400.,401.,dt/2)
        t=np.array(result['time_s']);f=self.hw['forcing']
        self.flow=np.maximum(0,np.interp(self.time,t,result['history']['admitted_kg_s']))
        self.p=np.maximum(1e-5,np.interp(self.time,t,np.array(result['history']['pressure_Pa'])[:,0]))
        th=properties();self.wall_T=th.T;self.wall_h=Y@th.h
        self.hin=np.array([np.interp(T,th.T,self.wall_h)+.5*v*v for T,v in zip(
            np.interp(self.time,f['time'],f['temperature']),np.interp(self.time,f['time'],f['speed']))])
        # Shared HP-equilibrium table: the downstream rows receive the enthalpy
        # left by upstream rows, not four copies of the incident heat load.
        self.lp=np.linspace(np.log(1e-5),np.log(max(self.p)*1.01),24)
        self.hg=np.unique(np.r_[np.linspace(0,2e6,81),np.linspace(2e6,32e6,151)])
        species=ct.Species.list_from_file('airNASA9.yaml')
        species += [s for s in ct.Species.list_from_file('nasa_gas.yaml') if s.name=='Ar']
        gas=ct.Solution(thermo='ideal-gas',species=species);mix=dict(N2=.755,O2=.232,Ar=.013)
        gas.TPY=298.15,1e5,mix;href=gas.enthalpy_mass
        self.table=np.empty((len(self.lp),len(self.hg),3))
        for i,lp in enumerate(self.lp):
            for j,enthalpy in enumerate(self.hg):
                gas.TPY=298.15,np.exp(lp),mix;gas.HP=enthalpy+href,np.exp(lp)
                gas.equilibrate('HP',rtol=1e-8,max_steps=3000)
                self.table[i,j]=gas.T,gas.cp_mass,ct.gas_constant/gas.mean_molecular_weight
        self.pi=np.clip(np.searchsorted(self.lp,np.log(self.p))-1,0,len(self.lp)-2)
        self.pw=(np.log(self.p)-self.lp[self.pi])/(self.lp[self.pi+1]-self.lp[self.pi])
        self.spec=Racks(metal_conductivity_W_m_K=40.)

    def gas(self,h,index):
        j=int(np.clip(np.searchsorted(self.hg,h)-1,0,len(self.hg)-2))
        w=(h-self.hg[j])/(self.hg[j+1]-self.hg[j]);i=self.pi[index];p=self.pw[index]
        return (1-p)*((1-w)*self.table[i,j]+w*self.table[i,j+1])+p*((1-w)*self.table[i+1,j]+w*self.table[i+1,j+1])

    def rows(self,thickness,inventory_scale):
        b=self.bank;depth=b['rack_depth_m']*inventory_scale/b['row_count'];pitch=b['pitch_m']
        rows=[]
        for thick in thickness:
            g=geometry(b['frontal_m2'],depth,thick,pitch-thick,3210.)
            g.update(row_count=1,thermal_model='developing');rows.append(g)
        return rows

    def run(self,thickness,inventory_scale=1.,single=False):
        rows=self.rows(thickness,inventory_scale);mass=np.array([g['mass_kg'] for g in rows])
        T=np.full(len(rows),self.initial);peak=T.copy();energy=np.zeros(len(rows));bi=np.zeros(len(rows));max_re=0.
        def rate(index,T):
            nonlocal bi,max_re
            flow=self.flow[index];hin=self.hin[index];Q=[]
            if flow<1e-12:return np.zeros(len(rows)),np.zeros(len(rows))
            for i,g in enumerate(rows):
                Tg,cpg,R=self.gas(hin,index);wall=np.interp(T[i],self.wall_T,self.wall_h)
                dh=hin-wall;delta=Tg-T[i]
                if abs(delta)<1e-8:q=0.
                else:
                    UA,info=conductance(self.p[index],(Tg+T[i])/2,flow,g['frontal_m2'],g,self.spec,R=R,cp=cpg)
                    C=flow*max(dh/delta,100.)
                    q=-np.expm1(-UA/C)*flow*dh
                    bi[i]=max(bi[i],info['Bi']);max_re=max(max_re,info['Re'])
                Q.append(q);hin-=q/flow
            Q=np.array(Q)
            return Q/(mass*cp(T)),Q
        for j in range(0,len(self.time)-2,2):
            k1,_=rate(j,T);k2,Q=rate(j+1,T+self.dt*k1/2)
            T+=self.dt*k2;energy+=self.dt*Q;peak=np.maximum(peak,T)
        baseline_gap=self.bank['gap_m'];gaps=np.array([g['gap_m'] for g in rows])
        # Same p,T,mdot and equal physical row depths: fixed pitch means
        # Poiseuille drag scales as g^-3, including the open-area velocity change.
        ratios=(baseline_gap/gaps)**3
        return dict(thickness_mm=(np.array(thickness)*1000).tolist(),gap_mm=(gaps*1000).tolist(),
                    mass_kg=mass.tolist(),peak_K=peak.tolist(),end_K=T.tolist(),absorbed_MJ=(energy/1e6).tolist(),
                    max_Bi=bi.tolist(),max_Re=max_re,viscous_row_ratios=ratios.tolist(),
                    viscous_bank_ratio=float(np.mean(ratios)),bank_mass_kg=float(sum(mass)),
                    total_absorbed_MJ=float(sum(energy)/1e6),inventory_scale=inventory_scale)

    def hydraulics(self,thickness,inventory_scale,profile=True):
        # Same serial heat equations, diagnostic power-only friction along the
        # axial enthalpy profile. No pressure feedback or restart K credit.
        rows=self.rows(thickness,inventory_scale);mass=np.array([g['mass_kg'] for g in rows])
        T=np.full(len(rows),self.initial);work=0.;peak_drop=0.;peak_ratio=0.
        nodes,weights=np.polynomial.legendre.leggauss(12);nodes=(nodes+1)/2;weights=weights/2
        def rates(index,T):
            f=self.flow[index];hin=self.hin[index];Q=[];W=0.;dp=0.
            if f<1e-10:return np.zeros(len(rows)),0.,0.
            for i,g in enumerate(rows):
                Tg,cpg,R=self.gas(hin,index);wall=np.interp(T[i],self.wall_T,self.wall_h);dh=hin-wall;delta=Tg-T[i]
                if abs(delta)<1e-8:q=0.;ntu=0.
                else:
                    UA,_=conductance(self.p[index],(Tg+T[i])/2,f,g['frontal_m2'],g,self.spec,R=R,cp=cpg)
                    ntu=UA/(f*max(dh/delta,100.));q=-np.expm1(-ntu)*f*dh
                # Exponential enthalpy profile consistent with this row's
                # epsilon-NTU approximation, not the arithmetic inlet/outlet
                # mean (which overweights the short, very hot inlet region).
                samples=zip(nodes,weights) if profile else [(None,1.)]
                for node,weight in samples:
                    enthalpy=wall+dh*np.exp(-ntu*node) if profile else hin-q/f/2
                    Tg,_,R=self.gas(enthalpy,index);rho=self.p[index]/(R*Tg)
                    loss=weight*diagnostics(f,self.p[index],Tg,rho,g,R)['drop_Pa'];dp+=loss;W+=loss*f/rho
                Q.append(q);hin-=q/f
            return np.array(Q)/(mass*cp(T)),W,dp
        for j in range(0,len(self.time)-2,2):
            k,_,_=rates(j,T);k,W,dp=rates(j+1,T+self.dt*k/2);T+=self.dt*k
            work+=self.dt*W;peak_drop=max(peak_drop,dp)
            if self.flow[j+1]>.1*max(self.flow):peak_ratio=max(peak_ratio,dp/self.p[j+1])
        return dict(ideal_friction_work_MJ=work/1e6,peak_viscous_drop_Pa=peak_drop,
                    max_drop_to_pressure_main_collection=peak_ratio,
                    scope=('Exponential axial enthalpy profile, 12-point quadrature' if profile else 'Arithmetic mean-enthalpy state')+'; local-state Poiseuille work, no pressure feedback or geometry-dependent restart calibration')


def main():
    r=read_result('.local-artifacts/starship_length/tight.json.gz');ex=Experiment(r)
    t=ex.bank['thickness_m'];n=ex.bank['row_count'];scale=1/json.loads(Path('investigations/starship_length/selected.json').read_text())['x'][2]
    data=dict(source='investigations/starship_length/selected.json',pitch_mm=ex.bank['pitch_m']*1000,
              uniform_thickness_mm=t*1000,dt_s=ex.dt,scope='Fixed saved admission/pressure; offline serial equilibrium convection, no primary-cycle changes')
    data['current_uniform']=ex.run([t]*n)
    data['reduced_uniform']=ex.run([t]*n,scale)
    def first(Tgoal):
        thick=brentq(lambda v:ex.run([v],scale)['peak_K'][0]-Tgoal,t,ex.bank['pitch_m']*.8,xtol=1e-8)
        return ex.run([thick]+[t]*(n-1),scale)
    data['added_first_to_1000']=first(1000.)
    data['added_first_to_950']=first(950.)
    # Redistribute existing metal, retaining at least 0.2 mm full thickness
    # in each of four equal-length rows and exactly the same total solid volume.
    floor=.0002;free=n*t-n*floor
    def thickness(z):
        a=np.r_[z,0.];a=np.exp(a-max(a));return floor+free*a/a.sum()
    calls=0
    def residual(z):
        nonlocal calls
        calls+=1;s=ex.run(thickness(z),scale)
        return np.diff(s['peak_K'])/100
    sol=least_squares(residual,[3.,1.5,.5],diff_step=.01,max_nfev=35,ftol=1e-5,xtol=1e-5,gtol=1e-5)
    data['redistributed']=ex.run(thickness(sol.x),scale)
    data['redistribution_solver']=dict(solver_success=bool(sol.success),equal_temperatures_achieved=False,message=sol.message,evaluations=calls,
        peak_spread_K=float(np.ptp(data['redistributed']['peak_K'])),minimum_thickness_mm=floor*1000)
    # A clearer feasible engineering allocation: keep the last two rows at the
    # existing manufacturability floor and equalize the hottest two rows.
    def allocate(v):return [v,n*t-v-2*floor,floor,floor]
    first_thickness=brentq(lambda v:np.diff(ex.run(allocate(v),scale)['peak_K'][:2])[0],
                           3*t,n*t-3*floor,xtol=1e-8)
    data['balanced_hot_rows']=ex.run(allocate(first_thickness),scale)
    c=r['inputs']['capabilities'];view=c['rack_view'];emiss=.8;environment=c['environment_W_m2']
    for key in ('added_first_to_1000','balanced_hot_rows'):
        row=data[key];gs=ex.rows(np.array(row['thickness_mm'])/1000,scale)
        row['fully_exposed_cooldown_s']=[g['mass_kg']/g['wetted_m2']/view*quad(
            lambda T:float(cp(T))/(emiss*5.670374419e-8*T**4-environment),ex.initial,hot)[0]
            for g,hot in zip(gs,row['peak_K'])]
    # Reuse the equilibrium table and refine only the time integration.
    fine=deepcopy(ex);fine.dt=1.;fine.time=np.arange(-400.,401.,.5)
    for field in ('flow','p','hin'):setattr(fine,field,np.interp(fine.time,ex.time,getattr(ex,field)))
    fine.pi=np.clip(np.searchsorted(fine.lp,np.log(fine.p))-1,0,len(fine.lp)-2)
    fine.pw=(np.log(fine.p)-fine.lp[fine.pi])/(fine.lp[fine.pi+1]-fine.lp[fine.pi])
    data['time_refinement']=fine.run(allocate(first_thickness),scale)
    data['hydraulic_state_check']={
        'uniform':ex.hydraulics([t]*n,scale),
        'graded':ex.hydraulics(allocate(first_thickness),scale)}
    (HERE/'results.json').write_text(json.dumps(data,indent=2)+'\n');print(json.dumps(data,indent=2),flush=True)


if __name__=='__main__':main()
