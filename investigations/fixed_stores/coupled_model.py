"""Routed solid stores exchanging heat with the live five-volume gas cycle.

The gas/rack heat port is the primary model's well-mixed approximation. The
extra solid coordinates resolve lateral conduction, not a new gas-flow field.
This development component explicitly declines hardware qualification.
"""
from dataclasses import replace,asdict
from collections import OrderedDict
from types import MappingProxyType
import math
import numpy as np
from scipy.optimize import brentq
import CoolProp.CoolProp as CP
from atmo_scoops.chambers.materials import material
from atmo_scoops.transient.thermal_ports import CoolingRates
from .model import Channel,Water,pipe,SIGMA
from .routing import Routing
from .coupled_hardware import compile_routed


class RoutedCooling:
    fixed_racks=(1,2,3,4)

    def __init__(self,nodes=8,speed=.3,cache_hydraulics=True,manifold_loss_multiplier=0.):
        if not isinstance(nodes,int) or not 2<=nodes<=60:raise ValueError('2–60 solid cells per rack required')
        self.nodes=nodes;self.state_size=4*(nodes+1)
        self.routing=replace(Routing(),liquid_speed_m_s=speed)
        self.channel=replace(Channel(),outer_m=self.routing.outer_m,wall_m=self.routing.wall_m,
            liquid_speed_m_s=speed)
        self.water=Water(self.channel.pressure_Pa);self.al=material('aluminum')
        self.cache_hydraulics=cache_hydraulics
        self._hydraulic_cache=OrderedDict();self._cache_hits=0;self._cache_misses=0
        if not math.isfinite(manifold_loss_multiplier) or manifold_loss_multiplier<0:
            raise ValueError('Finite nonnegative manifold loss multiplier required')
        self.manifold_loss_multiplier=manifold_loss_multiplier

    def prepare(self,d,c,hw):
        # Exact temperature keys are reusable only within this compiled network.
        self._hydraulic_cache.clear();self._cache_hits=0;self._cache_misses=0
        hw,shapes=compile_routed(d,c,hw,self.channel,self.routing,self.water)
        if self.manifold_loss_multiplier:
            if d.rack_loss_mode!='power_only' or c.rack_loss_multiplier!=1:
                raise ValueError('Manifold experiment requires unit-multiplier power-only rack losses')
            from .manifold_gas import obstruction
            for g,shape in zip(hw['geometry'][1:],shapes):
                g['crossflow_obstruction']=dict(obstruction(g,shape['routing']),multiplier=self.manifold_loss_multiplier)
            hw['fixed_cooling']['gas_side_manifold_power_screen_implemented']=True
            hw['fixed_cooling']['gas_side_manifold_flow_solution_implemented']=False
        self.hw=hw;self.shapes=shapes;self.end=hw['end_s'];self.coast_start=max(650.,hw['safe_s'])
        self.masses=np.array([g['mass_kg'] for g in hw['geometry'][1:]])
        self.conduct=[];self.local_curves=[];self.remote_curves=[]
        for mass,g in zip(self.masses,shapes):
            dx=self.channel.pitch_m/(2*self.nodes)
            self.conduct.append(self.al.conductivity*(mass/self.al.density/(self.channel.pitch_m/2))/dx)
            self.local_curves.append(g['pipe_liquid_kg']*self.water.data['H']+g['tube_kg']*500*self.water.T)
            self.remote_curves.append((g['header_liquid_kg']+g['rad_liquid_kg'])*self.water.data['H']+
                (g['header_kg']*500+g['rad_kg']*900)*self.water.T)
        return hw

    def validate_state(self,state):
        state=np.asarray(state,dtype=float)
        if state.shape!=(self.state_size,) or not np.isfinite(state).all():raise ValueError('Carry all finite cooler states')
        for j,x in enumerate(state.reshape(4,self.nodes+1)):
            if not self.local_curves[j][0]<=x[-2]*1e6<=self.local_curves[j][-1] or not self.remote_curves[j][0]<=x[-1]*1e6<=self.remote_curves[j][-1]:
                raise ValueError('Coolant state outside property table')
        return state.copy()

    def initial_state(self,rack_energy_MJ):
        rows=[]
        for i in range(4):
            x=np.zeros(self.nodes+1);x[:self.nodes-1]=rack_energy_MJ[i+1]/self.nodes
            x[-2]=np.interp(self.channel.coolant_start_K,self.water.T,self.local_curves[i])/1e6
            x[-1]=np.interp(self.channel.coolant_start_K,self.water.T,self.remote_curves[i])/1e6
            rows.append(x)
        return np.concatenate(rows)

    def decode(self,j,energy,x):
        cells=np.r_[x[:self.nodes-1],energy-sum(x[:self.nodes-1])]
        h=cells*1e6/(self.masses[j]/self.nodes)
        if np.any(~np.isfinite(h)) or min(h)<self.al.h[0]-1e-6 or max(h)>self.al.h[-1]+1e-6:
            raise ValueError('Spatial solid cell outside its enthalpy domain')
        solid=np.interp(h,self.al.h,self.al.T)
        local=float(np.interp(x[-2]*1e6,self.local_curves[j],self.water.T))
        remote=float(np.interp(x[-1]*1e6,self.remote_curves[j],self.water.T))
        return solid,local,remote

    def rack_temperatures(self,rack_energy_MJ,state,default_K):
        temps=np.asarray(default_K).copy()
        for j,x in enumerate(state.reshape(4,self.nodes+1)):
            temps[j+1]=self.decode(j,rack_energy_MJ[j+1],x)[0].mean()
        return temps

    def hydraulics(self,j,Tl,Tr):
        key=(j,float(Tl),float(Tr))
        if self.cache_hydraulics and key in self._hydraulic_cache:
            self._cache_hits+=1;self._hydraulic_cache.move_to_end(key)
            return self._hydraulic_cache[key]
        self._cache_misses+=1
        result=self._calculate_hydraulics(*key)
        # Cached results cannot be modified by a caller. No temperature bins,
        # rounding, new property interpolation, or cross-candidate reuse.
        result=(MappingProxyType(result[0]),MappingProxyType(result[1]),*result[2:])
        if self.cache_hydraulics:
            self._hydraulic_cache[key]=result
            if len(self._hydraulic_cache)>512:self._hydraulic_cache.popitem(last=False)
        return result

    def hydraulic_cache_info(self):
        return dict(enabled=self.cache_hydraulics,hits=self._cache_hits,misses=self._cache_misses,
            size=len(self._hydraulic_cache),limit=512)

    def _calculate_hydraulics(self,j,Tl,Tr):
        g=self.shapes[j];w=self.water;c=self.channel;di=c.outer_m-2*c.wall_m
        local=pipe(g['flow_kg_s']/g['parallel_paths'],w.value('D',Tl),w.value('V',Tl),w.value('L',Tl),w.value('C',Tl),di,c.path_m)
        remote=pipe(g['flow_kg_s']/g['radiator_paths'],w.value('D',Tr),w.value('V',Tr),w.value('L',Tr),w.value('C',Tr),g['rad_inner_m'],c.radiator_branch_m)
        curve=g['routing']['hydraulics']
        head=float(np.interp(Tl,[a['temperature_K'] for a in curve],[a['total_screen_drop_Pa'] for a in curve]))+remote['drop']
        power=g['flow_kg_s']*head/(w.value('D',Tl)*c.pump_eta)
        return local,remote,head,power

    def active(self,t,j):
        return self.coast_start<=t<self.end-self.shapes[j]['radiator_motion_s']

    def event_times_s(self):
        return sorted(set([self.coast_start]+[x for g in self.shapes for x in
            (self.coast_start+g['radiator_motion_s'],self.end-g['radiator_motion_s'])]))

    def power_request_W(self,t,rack_energy_MJ,state):
        total=0.
        for j,x in enumerate(state.reshape(4,self.nodes+1)):
            if self.active(t,j):
                _,Tl,Tr=self.decode(j,rack_energy_MJ[j+1],x)
                total+=self.hydraulics(j,Tl,Tr)[-1]
        return total

    def rates(self,t,rack_energy_MJ,state,gas_K,gas_heat_W,allocated_W):
        c=self.channel;w=self.water;di=c.outer_m-2*c.wall_m
        request=self.power_request_W(t,rack_energy_MJ,state)
        duty=allocated_W/request if request>0 else 0.
        if not -1e-12<=duty<=1+1e-10:raise ValueError('Coolant power exceeds its request')
        derivatives=[];removed=np.zeros(5);radiation=0.;peaks=[];localtemps=[];remotetemps=[];heads=[]
        max_subcell_balance=0.
        for j,x in enumerate(state.reshape(4,self.nodes+1)):
            g=self.shapes[j];T,Tl,Tr=self.decode(j,rack_energy_MJ[j+1],x)
            local,remote,head,power=self.hydraulics(j,Tl,Tr)
            fraction=duty if self.active(t,j) else 0.
            # If electrical supply is limited, a declared duty-cycle control
            # alternates full-speed circulation with pump-off conduction.
            # It does not grant full coolant flow at reduced electric power.
            h=(2+(3.66-2)*fraction)*w.value('L',Tl)/di
            U=1/(1/(h*math.pi*di*g['pipe_length_m'])+
                math.log(c.outer_m/di)/(2*math.pi*15*g['pipe_length_m'])+
                1/(c.contact_W_m2_K*g['contact_area_m2'])+1/(2*self.conduct[j]))
            q=U*(T[0]-Tl);removed[j+1]=q
            cells=np.full(self.nodes,gas_heat_W[j+1]/self.nodes)
            internal=self.conduct[j]*(T[:-1]-T[1:])
            cells[:-1]-=internal;cells[1:]+=internal;cells[0]-=q
            max_subcell_balance=max(max_subcell_balance,abs(sum(cells)-gas_heat_W[j+1]+q))
            exchange=fraction*g['flow_kg_s']*(w.value('H',Tl)-w.value('H',Tr))
            pump=fraction*power
            motion=g['radiator_motion_s'];area=g['radiator_m2']
            exposure=max(0,min(1,(t-self.coast_start)/motion,(self.end-t)/motion))
            floor=max(0,min(1,(Tr-c.radiator_floor_K)/.5))
            rad_UA=remote['h']*math.pi*g['rad_inner_m']*area/c.radiator_tube_pitch_m
            fin_m=math.sqrt(2*4*c.view*c.emissivity*SIGMA*Tr**3/(self.al.conductivity*.0003))
            z=fin_m*c.radiator_tube_pitch_m/2;eta=math.tanh(z)/z
            def emit(skin):return 2*area*exposure*floor*eta*max(0,c.view*c.emissivity*SIGMA*skin**4-c.absorbed_W_m2)
            skin=brentq(lambda Ts:rad_UA*(Tr-Ts)-emit(Ts),max(1.,Tr-100),Tr) if emit(Tr)>0 else Tr
            rad=emit(skin);radiation+=rad
            derivatives.append(np.r_[cells[:self.nodes-1],q-exchange+pump,exchange-rad]/1e6)
            peaks.append(float(max(T)));localtemps.append(Tl);remotetemps.append(Tr);heads.append(head)
        return CoolingRates(np.concatenate(derivatives),removed,radiation,
            dict(cooling_solid_peak_K=peaks,cooling_local_K=localtemps,cooling_remote_K=remotetemps,
                 cooling_head_Pa=heads,cooling_subcell_residual_W=max_subcell_balance))

    def energy_MJ(self,state):return float(np.asarray(state).reshape(4,self.nodes+1)[:,-2:].sum())
    def energy_rate_MW(self,derivative):return self.energy_MJ(derivative)

    def assess(self,times,rack_states,extra_states,diagnostics):
        drift=[];margins=dict(material_K=float('inf'),local_K=float('inf'),remote_K=float('inf'),
            freezing_K=float('inf'),boiling_K=float('inf'),property_MJ=float('inf'))
        for j in range(4):
            before=self.decode(j,rack_states[0,j+1],extra_states[0].reshape(4,self.nodes+1)[j])
            after=self.decode(j,rack_states[-1,j+1],extra_states[-1].reshape(4,self.nodes+1)[j])
            drift.append(dict(rack=j+2,solid_cell_K=(after[0]-before[0]).tolist(),
                local_K=after[1]-before[1],remote_K=after[2]-before[2]))
            local=np.array(diagnostics['cooling_local_K'])[:,j];remote=np.array(diagnostics['cooling_remote_K'])[:,j]
            solid=np.array(diagnostics['cooling_solid_peak_K'])[:,j]
            lowP=self.channel.pressure_Pa-max(np.array(diagnostics['cooling_head_Pa'])[:,j])
            boiling=float(CP.PropsSI('T','P',max(1e3,lowP),'Q',0,'Water'))
            margins['material_K']=min(margins['material_K'],self.al.limit_K-max(solid))
            margins['local_K']=min(margins['local_K'],500-max(local))
            margins['remote_K']=min(margins['remote_K'],400-max(remote))
            margins['freezing_K']=min(margins['freezing_K'],min(min(local),min(remote))-273.15)
            margins['boiling_K']=min(margins['boiling_K'],boiling-max(max(local),max(remote)))
            block=extra_states[:,j*(self.nodes+1):(j+1)*(self.nodes+1)]
            for idx,curve in ((-2,self.local_curves[j]),(-1,self.remote_curves[j])):
                margins['property_MJ']=min(margins['property_MJ'],float(min(block[:,idx]-curve[0]/1e6)),float(min(curve[-1]/1e6-block[:,idx])))
        closure=max(max(max(abs(np.array(d['solid_cell_K'])))/.5,abs(d['local_K'])/.1,abs(d['remote_K'])/.1) for d in drift)
        return dict(closure=closure,margins=margins,drift=drift,hardware_complete=False,
            limitation='Gas-side manifold loss, detailed penetration/clearance, joints and fatigue unqualified. Original extraction hardware retained; no v1.1 release.')

    def describe(self):
        return dict(model='routed_fixed_stores_development',nodes=self.nodes,channel=asdict(self.channel),routing=asdict(self.routing),
            manifold_power_screen_multiplier=self.manifold_loss_multiplier,
            state_layout='Four blocks: first n-1 solid-cell MJ, local coolant/tube MJ, remote manifold/panel MJ. Final solid cell is base rack MJ minus the other cells.',
            energy_accounting='Only coolant/tube and manifold/panel energies augment base total rack energy; no duplicate solid inventory.',
            coast_start_s=self.coast_start,permanent_coolant_counted_in_craft_mass=True,
            gas_heat_distribution='Uniform gas power across lateral cells; base well-mixed gas approximation retained.',
            hardware=self.hw['fixed_cooling'])
