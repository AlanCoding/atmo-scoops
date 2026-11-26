"""Finite-volume water/store/radiator network with a shared gas accumulator.

Rigid water volumes, a variable-volume water/N2 store, finite metal temperatures
and a quasi-static common thermodynamic pressure. Hydraulic pressure differences
are separately charged and bounded; acoustic waves are outside this model.
No temperature, mass or energy is reset during a forward integration.
"""
from dataclasses import dataclass
import math
import numpy as np
from scipy.interpolate import RectBivariateSpline
from CoolProp import AbstractState,PT_INPUTS,iphase_liquid
from .radiator import Panel,Radiator,correlations,header_friction,SIGMA


class Properties:
    """Bounded HEOS table; differentiate the same interpolants used for energy."""
    def __init__(self):
        self.T=np.linspace(295.,470.,351);self.P=np.linspace(1.7,6.,44) # MPa
        self.tables={}
        for name in ('Water','Nitrogen'):
            gas=AbstractState('HEOS',name);fields={k:np.empty((len(self.T),len(self.P))) for k in ('rho','u','mu','k')}
            for i,T in enumerate(self.T):
                for j,P in enumerate(self.P):
                    gas.update(PT_INPUTS,P*1e6,T)
                    if name=='Water' and gas.phase()!=iphase_liquid:raise ValueError('Property table crossed water phase boundary')
                    for k,value in [('rho',gas.rhomass()),('u',gas.umass()),('mu',gas.viscosity()),('k',gas.conductivity())]:fields[k][i,j]=value
            self.tables[name]={k:RectBivariateSpline(self.T,self.P,v) for k,v in fields.items()}

    def at(self,name,T,P):
        T=np.asarray(T,float);P=float(P)
        if not np.isfinite(T).all() or not self.P[0]<=P<=self.P[-1] or np.min(T)<self.T[0] or np.max(T)>self.T[-1]:
            raise ValueError('Transient radiator left bounded liquid/gas property table')
        f=self.tables[name];a={k:s.ev(T,np.full_like(T,P)) for k,s in f.items()}
        for k in ('rho','u'):
            a[k+'T']=f[k].ev(T,np.full_like(T,P),dx=1)
            a[k+'P']=f[k].ev(T,np.full_like(T,P),dy=1) # per MPa
        a['h']=a['u']+P*1e6/a['rho']
        a['cp']=a['uT']-P*1e6*a['rhoT']/a['rho']**2
        return a


@dataclass(frozen=True)
class Inventory:
    store_water_kg: float=222573.99558266392
    initial_K: float=340.
    initial_MPa: float=2.
    gas_fraction: float=.4
    rated_Pa: float=3e6
    shell_allowable_Pa: float=100e6
    shell_density: float=8030.
    shell_cp: float=500.
    support_fraction: float=.2
    modules: int=64


class Network:
    def __init__(self,panel=Panel(),inventory=Inventory(),*,axial=8,transverse=6,properties=None):
        panel.validate();self.p=panel;self.inv=inventory;self.prop=properties or Properties()
        if not isinstance(axial,int) or not isinstance(transverse,int) or min(axial,transverse)<2:raise ValueError('At least two spatial cells in each direction')
        if inventory.store_water_kg<=0 or not 0<inventory.gas_fraction<.8 or inventory.rated_Pa<inventory.initial_MPa*1e6:
            raise ValueError('Invalid warm inventory')
        self.nx=axial;self.ny=transverse;self.nf=axial+3
        self.nr=axial*(transverse+1);self.size=self.nf+1+self.nr
        self.Pidx=self.nf;self.solid=slice(self.nf+1,self.size)
        self.rad=Radiator(panel);self.branches=self.rad.branches;self.dx=panel.path_m/axial
        self.width=self.rad.width;self.dy=self.width/transverse
        cold=self.prop.at('Water',inventory.initial_K,inventory.initial_MPa)
        ng=self.prop.at('Nitrogen',inventory.initial_K,inventory.initial_MPa)
        waterV=inventory.store_water_kg/float(cold['rho'])
        self.storeV=waterV/(1-inventory.gas_fraction);self.gas_mass=float(ng['rho'])*self.storeV*inventory.gas_fraction
        Vbranch=self.branches*math.pi*panel.inner_m**2/4*self.dx
        Vheader=math.pi*panel.header_inner_m**2/4*panel.header_length_m/2
        self.volumes=np.r_[waterV,Vheader,np.full(axial,Vbranch),Vheader]
        s=inventory
        if 2*s.shell_allowable_Pa<=3*s.rated_Pa:raise ValueError('Unbounded pressure shell')
        self.shellV=self.storeV*3*s.rated_Pa/(2*s.shell_allowable_Pa-3*s.rated_Pa)
        self.shell_mass=self.shellV*s.shell_density
        self.fluid_metal_capacity=np.zeros(self.nf);self.fluid_metal_capacity[0]=self.shell_mass*s.shell_cp
        geom=self.rad.hardware(0.)
        self.fluid_metal_capacity[[1,-1]]=geom['masses_kg']['headers']*500/2
        # Root includes the steel tube and the aluminum strip below its OD.
        length=self.branches*self.dx;outer=self.rad.outer
        root=(math.pi*(outer**2-panel.inner_m**2)/4*panel.tube_density_kg_m3*500
              +outer*panel.fin_m*panel.fin_density_kg_m3*900)*length
        fins=2*self.dy*panel.fin_m*panel.fin_density_kg_m3*900*length
        self.solid_capacity=np.tile(np.r_[root,np.full(transverse,fins)],(axial,1))
        self.Gfin=2*panel.fin_k_W_m_K*panel.fin_m/self.dy*length
        self.length=length
        self.initial=np.r_[np.full(self.nf,s.initial_K),s.initial_MPa,np.full(self.nr,s.initial_K)]
        self.initial_water_mass=float(self.fluid(self.initial)['mass'].sum())
        self.initial_energy=self.energy(self.initial)

    def fluid(self,y):
        T=np.asarray(y[:self.nf]);P=float(y[self.Pidx]);a=self.prop.at('Water',T,P)
        g=self.prop.at('Nitrogen',T[0],P)
        V=self.volumes.copy();V[0]=self.storeV-self.gas_mass/g['rho']
        if V[0]<=0 or V[0]>=self.storeV:raise ValueError('Accumulator diaphragm exhausted')
        VT=np.zeros(self.nf);VP=np.zeros(self.nf)
        VT[0]=self.gas_mass*g['rhoT']/g['rho']**2;VP[0]=self.gas_mass*g['rhoP']/g['rho']**2
        m=V*a['rho'];mT=V*a['rhoT']+VT*a['rho'];mP=V*a['rhoP']+VP*a['rho']
        U=m*a['u']+self.fluid_metal_capacity*T
        UT=mT*a['u']+m*a['uT']+self.fluid_metal_capacity;UP=mP*a['u']+m*a['uP']
        U[0]+=self.gas_mass*g['u'];UT[0]+=self.gas_mass*g['uT'];UP[0]+=self.gas_mass*g['uP']
        return dict(a,volume=V,mass=m,mT=mT,mP=mP,U=U,UT=UT,UP=UP)

    def energy(self,y):
        return float(self.fluid(y)['U'].sum()+np.sum(self.solid_capacity*y[self.solid].reshape(self.nx,self.ny+1)))

    def fluid_rates(self,y,heat_W,flow_kg_s):
        """Eliminate node mass-flow changes using continuity and common pressure.

        Input mass flow enters the tank from the return header. Thermal expansion
        changes each succeeding mass flow by minus the node's accumulation; the
        last continuity row conserves total water inventory around the loop.
        """
        a=self.fluid(y);h=a['h'];hu=np.roll(h,1);delta=hu-h
        mD=np.column_stack((np.diag(a['mT']),a['mP']))
        UD=np.column_stack((np.diag(a['UT']),a['UP']))
        before=np.cumsum(mD,axis=0)-mD
        A=np.vstack((UD-h[:,None]*mD+delta[:,None]*before,np.sum(mD,axis=0)))
        b=np.r_[flow_kg_s*delta+np.asarray(heat_W),0.]
        scale=np.max(np.abs(A),axis=1);derivative=np.linalg.solve(A/scale[:,None],b/scale)
        accumulation=mD@derivative;outflow=flow_kg_s-np.cumsum(accumulation)
        return derivative,dict(mass_rate_kg_s=float(sum(accumulation)),
            energy_rate_W=float(np.sum(UD@derivative)),outflow_kg_s=outflow,
            matrix_condition=float(np.linalg.cond(A/scale[:,None])))

    def transport(self,y):
        """Finite fluid film/bond and smooth-tube hydraulic pump requirement."""
        a=self.fluid(y);p=self.p;branch=p.flow_kg_s/self.branches
        film=[];drops=[];Revalues=[]
        for i in range(2,self.nf-1):
            Re=4*branch/(math.pi*p.inner_m*a['mu'][i]);Pr=a['cp'][i]*a['mu'][i]/a['k'][i]
            f,Nu,_=correlations(float(Re),float(Pr));h=Nu*a['k'][i]/p.inner_m
            R=1/(h*math.pi*p.inner_m)+math.log(self.rad.outer/p.inner_m)/(2*math.pi*p.tube_k_W_m_K)+1/(p.contact_W_m2_K*self.rad.outer)
            film.append(self.length/R);u=branch/(a['rho'][i]*math.pi*p.inner_m**2/4)
            drops.append(f*self.dx/p.inner_m*a['rho'][i]*u*u/2);Revalues.append(Re)
        for i in (1,self.nf-1):
            u=p.flow_kg_s/(a['rho'][i]*math.pi*p.header_inner_m**2/4)
            Re=a['rho'][i]*u*p.header_inner_m/a['mu'][i]
            f=header_friction(float(Re));drops.append((f*p.header_length_m/2/p.header_inner_m+p.header_K/2)*a['rho'][i]*u*u/2)
        dp=float(sum(drops));pump=p.flow_kg_s/a['rho'][0]*dp/p.pump_efficiency
        return np.asarray(film),dict(drop_Pa=dp,pump_W=float(pump),branch_Re_min=float(min(Revalues)),branch_Re_max=float(max(Revalues)))

    def rates(self,y,load_W,exposure):
        if not 0<=exposure<=1:raise ValueError('Exposure outside [0,1]')
        T=y[:self.nf];solid=y[self.solid].reshape(self.nx,self.ny+1)
        G,transport=self.transport(y);exchange=G*(T[2:-1]-solid[:,0])
        Q=np.zeros(self.nf);Q[0]=load_W+transport['pump_W'];Q[2:-1]=-exchange
        S=np.zeros_like(solid);S[:,0]=exchange
        for j in range(self.ny):
            link=self.Gfin*(2 if j==0 else 1)*(solid[:,j]-solid[:,j+1])
            S[:,j]-=link;S[:,j+1]+=link
        p=self.p;flux=p.emissivity*p.view*SIGMA*solid**4-p.absorbed_W_m2
        area=np.r_[2*self.rad.outer*self.length,np.full(self.ny,4*self.dy*self.length)]
        emission=exposure*flux*area;S-=emission
        dfluid,diag=self.fluid_rates(y,Q,p.flow_kg_s)
        derivative=np.r_[dfluid,(S/self.solid_capacity).ravel()]
        radiation=float(emission.sum())
        diag.update(transport,radiated_W=radiation,
            energy_port_residual_W=diag['energy_rate_W']+float(S.sum())-load_W-transport['pump_W']+radiation)
        return derivative,diag
