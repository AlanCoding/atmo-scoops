"""Fixed circular aluminum fins, single-phase ammonia and finite coast recovery.

An explicitly selected thermal extension. No hidden cycle iteration. Four
circuits replace the downstream extraction mechanisms; front SiC is unchanged.
"""
from dataclasses import dataclass,asdict
from functools import lru_cache
from collections import OrderedDict
from scipy.optimize import brentq
import copy,math
import numpy as np
from CoolProp.CoolProp import PropsSI
from ..chambers.materials import material
from .thermal_ports import CoolingRates

@dataclass(frozen=True)
class FinLoop:
    reach_m: float=.12
    tube_outer_m: float=.01
    tube_inner_m: float=.008
    rows: int=4
    contact_W_m2_K: float=50000.
    liquid_speed_m_s: float=3.
    pressure_Pa: float=5e6
    rated_Pa: float=8e6
    initial_K: float=300.
    limit_K: float=350.
    inventory_per_metal: float=.75
    radiator_m2_per_metal_kg: float=.4
    radiator_clearance_m: float=150.
    shared_radiator: bool=False
    trunk_one_way_m: float=150.
    radiator_kg_m2: float=5.
    radiator_factors: tuple=(1.,1.,1.,1.)
    inventory_factors: tuple=(1.,1.,1.,1.)
    pump_eta: float=.7
    header_speed_m_s: float=2.
    radiator_U_W_m2_K: float=100.
    absorbed_W_m2: float=80.
    emissivity: float=.85
    view: float=.7

@lru_cache(None)
def fluid_table(pressure):
    T=np.linspace(260.,PropsSI('T','P',pressure,'Q',0,'Ammonia')-.2,501)
    data={k:np.array([PropsSI(k,'T',t,'P',pressure,'Ammonia') for t in T]) for k in ('H','D','C','V','L')}
    return T,data


def tube(flow,rho,mu,k,cp,diam,length,minor=0.):
    u=flow/(rho*math.pi*diam**2/4);re=max(rho*u*diam/mu,1e-10);pr=cp*mu/k
    ft=(.79*math.log(max(re,3000.))-1.64)**-2
    z=np.clip((re-2300)/1700,0,1);z=z*z*(3-2*z)
    f=(1-z)*64/re+z*ft
    nu_t=max(3.66,(ft/8)*(max(re,3000)-1000)*pr/(1+12.7*math.sqrt(ft/8)*(pr**(2/3)-1)))
    nu=(1-z)*3.66+z*nu_t
    return dict(h=nu*k/diam,drop=(f*length/diam+minor)*rho*u*u/2,Re=re,Pr=pr,u=u)


def shell(radius,length,rating,hd):
    barrel=2*math.pi*radius*(length-2*hd);heads=2*math.pi*(radius**2+hd**2);R=(radius**2+hd**2)/(2*hd)
    return (barrel*max(.001,1.5*rating*radius/150e6)+heads*max(.001,1.5*rating*R/(300e6)))*2700*1.5+barrel+heads


class AmmoniaFins:
    fixed_racks=(1,2,3,4)
    uses_local_gas_exchange=True

    def __init__(self,spec=FinLoop(),nodes=6):
        if nodes<3 or nodes>40:raise ValueError('3–40 radial cells required')
        self.spec=spec;self.nodes=nodes;self.state_size=4*(nodes+1);self.al=material('aluminum')
        self.fluid_T,self.fluid=fluid_table(spec.pressure_Pa)
        if not self.fluid_T[0]<spec.initial_K<spec.limit_K<self.fluid_T[-1]:raise ValueError('Invalid liquid ammonia envelope')
        if not 0<spec.tube_inner_m<spec.tube_outer_m<spec.reach_m:raise ValueError('Invalid fin/tube geometry')

    def value(self,key,T):return np.interp(T,self.fluid_T,self.fluid[key])

    def shape(self,g,d,c,bank=0):
        s=self.spec;ro=s.tube_outer_m/2;ri=s.tube_inner_m/2;b=ro+s.reach_m;A=g['frontal_m2'];M=g['mass_kg'];t=g['thickness_m']
        # Four complete tube rows. Each tube spans a transverse chord. Sum of
        # chord lengths = bore area / lateral tube pitch in the blended model.
        Lt=s.rows*A/(2*b);count=M/(2700*math.pi*(b*b-ro*ro)*t)
        pitch=Lt/count;gap=pitch-t
        if gap<=0:raise ValueError('Metal exceeds available fin pitch')
        depth=s.rows*2*b+(s.rows-1)*d.plate_row_clearance_m
        paths=Lt/d.bore_m;rho=float(self.value('D',s.initial_K))
        flow=paths*rho*math.pi*ri**2*s.liquid_speed_m_s
        tube_volume=math.pi*ri**2*Lt;tube_mass=math.pi*(ro*ro-ri*ri)*Lt*2700
        # Supply/return headers local to each bank plus twin transfer trunks to
        # its remote radiator. Explicit long paths are not free 2 m channels.
        hd=math.sqrt(4*flow/(rho*math.pi*s.header_speed_m_s))
        wall=max(.001,1.5*s.rated_Pa*hd/(2*100e6));header_length=4*d.bore_m
        header_volume=math.pi*hd**2/4*header_length
        header_metal=math.pi*((hd/2+wall)**2-(hd/2)**2)*header_length*2700
        rad_area=M*s.radiator_m2_per_metal_kg*s.radiator_factors[bank]
        trunk_length=2*s.trunk_one_way_m
        trunk_volume=math.pi*hd**2/4*trunk_length
        trunk_mass=math.pi*((hd/2+wall)**2-(hd/2)**2)*trunk_length*2700
        panel_volume=rad_area*.0002 # two 0.1 mm-equivalent flow-face volumes
        remote_mass=M*s.inventory_per_metal*s.inventory_factors[bank]+rho*(header_volume+trunk_volume+panel_volume)
        local_mass=rho*tube_volume
        # Pressurized reservoir and compensation stroke; h(T) includes P dV
        # displacement work. Constant-pressure compensator is a capability.
        stroke=(local_mass+remote_mass)*(1/self.value('D',s.limit_K)-1/rho)
        reservoir_V=M*s.inventory_per_metal*s.inventory_factors[bank]/rho+2*stroke
        rr=(3*reservoir_V/(4*math.pi))**(1/3)
        skin=max(.002,1.5*s.rated_Pa*rr/(2*100e6))
        reservoir_mass=4*math.pi*rr**2*skin*2700*1.5
        support=.1*(M+tube_mass+header_metal);mechanism=.5*rad_area
        # Install pump from its declared full operating property envelope.
        pump=0.;head=0.
        for T in (s.initial_K,s.limit_K):
            props=[float(self.value(k,T)) for k in ('D','V','L','C')]
            one=tube(flow/paths,*props,s.tube_inner_m,d.bore_m,4.)
            trunk=tube(flow,*props,hd,header_length+trunk_length,12.)
            drop=one['drop']+trunk['drop']+50000. # explicit radiator/manifold allowance
            pump=max(pump,flow*drop/(props[0]*s.pump_eta));head=max(head,drop)
        pump_mass=20+pump/100
        dry=tube_mass+header_metal+trunk_mass+reservoir_mass+support+mechanism+pump_mass+rad_area*s.radiator_kg_m2
        local_displacement=math.pi*ro**2*Lt+header_volume+header_metal/2700+support/2700
        package=rad_area*.02+reservoir_V+reservoir_mass/2700+trunk_volume+trunk_mass/2700+(mechanism+pump_mass)/c.machinery_kg_m3
        return dict(metal_kg=M,thickness_m=t,pitch_m=pitch,gap_m=gap,depth_m=depth,fin_count=count,tube_length_m=Lt,
            paths=paths,flow_kg_s=flow,header_diameter_m=hd,hydraulic_length_m=header_length+trunk_length,
            local_liquid_kg=local_mass,remote_liquid_kg=remote_mass,tube_kg=tube_mass,
            remote_metal_kg=header_metal+trunk_mass+reservoir_mass+rad_area*s.radiator_kg_m2,
            dry_hardware_kg=dry,inventory_kg=local_mass+remote_mass,radiator_m2=rad_area,
            pump_rating_W=pump,head_rating_Pa=head,local_displacement_m3=local_displacement,package_m3=package,
            stroke_m3=float(stroke),reservoir_m3=float(reservoir_V),reservoir_kg=reservoir_mass,
            header_kg=header_metal,trunk_kg=trunk_mass,support_kg=support,mechanism_kg=mechanism,pump_kg=pump_mass)

    def prepare(self,d,c,hardware):
        hw=copy.deepcopy(hardware);p=hw['stage_packing'];g=hw['geometry'];s=self.spec
        if d.propellant_storage not in ('valve','gas') or d.rack_loss_mode!='power_only' or d.rack_flow_layout!='parallel_plates':raise ValueError('Fin loop requires gas reserve and plate power-loss model')
        if tuple(d.materials[1:])!=('aluminum',)*4:raise ValueError('Four aluminum downstream banks required')
        old=copy.deepcopy(g);shapes=[self.shape(g[i],d,c,i-1) for i in (1,2,3)]
        increments=[0.]+[max(0.,z['depth_m']-g[i]['installed_rack_depth_m']) for i,z in zip((1,2,3),shapes)]
        shift=sum(increments);L=g[4]['depth_m']-shift;rad=d.bore_m/2
        radius=math.sqrt(rad**2-p['aft_displacement_m3']/(math.pi*(L-c.head_depth_m)))
        g[4]['frontal_m2']=math.pi*radius**2
        shapes.append(self.shape(g[4],d,c,3))
        for i,z in zip((1,2,3,4),shapes):
            a=g[i];a.update(pitch_m=z['pitch_m'],gap_m=z['gap_m'],hydraulic_diameter_m=2*z['gap_m'],
                rack_depth_m=s.rows*2*(s.reach_m+s.tube_outer_m/2),installed_rack_depth_m=z['depth_m'],
                porosity=1-z['thickness_m']/z['pitch_m'],row_count=s.rows,
                thermal_gap_m=z['pitch_m']/s.rows-z['thickness_m'])
            if a['thermal_gap_m']<=0:raise ValueError('Nonpositive stagger-equivalent gap')
            a['envelope_m3']=a['frontal_m2']*z['depth_m']
            if i<4:
                a['depth_m']+=increments[i];a['gross_m3']+=a['frontal_m2']*increments[i]
            else:
                a['depth_m']=L;a['gross_m3']=math.pi*radius**2*(L-c.head_depth_m)+math.pi*c.head_depth_m**3/3
            duct=p.get('coast_machinery_bay',{}).get('duct_gas_m3',0.) if i==4 else 0.
            a['gas_m3']=a['gross_m3']-a['solid_m3']-z['local_displacement_m3']+duct
            if a['gas_m3']<=0 or a['depth_m']<z['depth_m']+2*c.head_depth_m:raise ValueError('Fin bank exceeds chamber')
            a['coolant_hardware_displacement_m3']=z['local_displacement_m3']
            a['crossflow_obstruction']=dict(area_m2=a['frontal_m2'],face_blockage=s.tube_outer_m/(2*(s.reach_m+s.tube_outer_m/2)),
                multiplier=1.,objects=[dict(diameter_m=s.tube_outer_m,projected_m2=z['tube_length_m']*s.tube_outer_m)])
        delta=0.
        for i,stage in enumerate(p['stages']):
            inc=increments[i]
            for k in ('gas_start_m','rack_start_m'):stage[k]+=delta
            for k in ('gas_end_m','rack_end_m','compressor_start_m','compressor_end_m','hatch_start_m','hatch_end_m'):stage[k]+=delta+inc
            delta+=inc
        if 'coast_machinery_bay' in p:
            for k in ('start_m','end_m'):p['coast_machinery_bay'][k]+=shift
        p['receiver_start_m']+=shift;p['receiver_radius_m']=radius
        removed=sum(z['deployed_physical_m2'] for z in old[1:])*c.rack_mechanism_kg_m2
        aft_removed=old[4]['deployed_physical_m2']*c.rack_mechanism_kg_m2
        p['aft_packages_m3']['machines']-=aft_removed/c.machinery_kg_m3
        package=sum(z['package_m3'] for z in shapes)
        p['aft_packages_m3']['fixed_ammonia']=package
        required=sum(p['aft_packages_m3'].values())/c.fill_fraction
        if required>p['aft_displacement_m3']:raise ValueError('Ammonia packages exceed fixed equipment allowance')
        p.update(aft_required_m3=required,aft_spare_m3=p['aft_displacement_m3']-required,aft_utilization=required/p['aft_displacement_m3'])
        for i in (1,2,3):p['front_mechanisms_m3'][i]=0.
        masses=hw['masses_kg'];masses['rack_mechanisms']-=removed
        masses['pressure_vessels']=sum(shell(rad,g[i]['depth_m'],d.rated_pressure_Pa[i-1],c.head_depth_m) for i in (1,2,3))+shell(radius,L,d.rated_pressure_Pa[-1],c.head_depth_m)+(hw['gas_system']['shell_and_support_kg'] if d.propellant_storage=='valve' else 0.)+p.get('coast_machinery_bay',{}).get('duct_mass_kg',0.)
        masses['fixed_cooling_hardware']=sum(z['dry_hardware_kg'] for z in shapes)
        masses['fixed_cooling_inventory']=sum(z['inventory_kg'] for z in shapes)
        masses['margin']=sum(v for k,v in masses.items() if k!='margin')*c.margin;hw['dry_kg']=sum(masses.values())
        hw['packages_m3']['fixed_ammonia']=package
        hw['packages_m3']['machines']-=removed/c.machinery_kg_m3
        hw['fixed_ammonia']=dict(spec=asdict(s),banks=shapes,removed_extraction_kg=removed,extra_stage_length_m=shift,
            note='Homogenized staggered circular-fin rows; constant-pressure liquid loop screening, no component qualification')
        self.hw=hw;self.shapes=shapes;self.d=d;self.c=c;self.end=hw['end_s'];self._hydraulic_cache=OrderedDict()
        # Exact state keys, never rounded temperatures: repeated gas/Jacobian
        # queries share unchanged thermal states. Reset when hardware changes.
        self._decode_cache=OrderedDict();self._emission_cache=OrderedDict()
        self.M=np.array([z['metal_kg'] for z in shapes]);self.rad_area=sum(z['radiator_m2'] for z in shapes)
        # One deployable assembly can carry thermally isolated zones. Their
        # physical areas add; no zone gets another zone's rejection capacity.
        assembly_area=self.rad_area+(d.warm_radiator_m2 if s.shared_radiator else 0.)
        self.unfold_s=math.sqrt(assembly_area)/c.deployment_m_s
        self.motion=s.radiator_clearance_m/c.deployment_m_s+self.unfold_s
        if s.shared_radiator:
            hw['radiator_clearance_s']=s.radiator_clearance_m/c.deployment_m_s
            hw['radiator_motion_s']=self.motion
            hw['shared_radiator']=dict(physical_m2=assembly_area,plant_m2=d.warm_radiator_m2,
                fin_m2=self.rad_area,one_way_s=self.motion,
                scope='One deployment assembly, thermally isolated zones; not a common mixed-temperature fluid inventory')
        self.radiation_start=hw['safe_s']+s.radiator_clearance_m/c.deployment_m_s
        edges=np.linspace(s.tube_outer_m/2,s.tube_outer_m/2+s.reach_m,self.nodes+1);center=(edges[1:]+edges[:-1])/2
        self.weights=np.diff(edges**2)/(edges[-1]**2-edges[0]**2)
        self.conduct=[];self.root_conduct=[];self.local_curves=[];self.remote_curves=[]
        for z in shapes:
            factor=2*math.pi*self.al.conductivity*z['thickness_m']*z['fin_count']
            self.conduct.append(factor/np.log(center[1:]/center[:-1]))
            self.root_conduct.append(math.log(center[0]/edges[0])/factor)
            self.local_curves.append(z['local_liquid_kg']*self.fluid['H']+z['tube_kg']*900*self.fluid_T)
            self.remote_curves.append(z['remote_liquid_kg']*self.fluid['H']+z['remote_metal_kg']*900*self.fluid_T)
        self.idle_states=[]
        for j,z in enumerate(shapes):
            def local(Tr):
                return brentq(lambda Tl:z['flow_kg_s']*(self.value('H',Tl)-self.value('H',Tr))-self.hydraulics(j,Tl)[2],Tr,Tr+2)
            Tr=brentq(lambda T:self.emission(T,z['radiator_m2'],1.)-self.hydraulics(j,local(T))[2],s.initial_K,s.initial_K+2)
            self.idle_states.append((local(Tr),Tr))
        return hw

    def emission(self,Tr,area,exposure):
        key=(float(Tr),float(area),float(exposure))
        if key in self._emission_cache:return self._emission_cache[key]
        s=self.spec;floor=np.clip((Tr-s.initial_K)/.5,0,1)
        def emit(Ts):return 2*area*exposure*floor*max(0,s.view*s.emissivity*5.670374419e-8*Ts**4-s.absorbed_W_m2)
        UA=area*s.radiator_U_W_m2_K;skin=Tr
        for _ in range(4):skin-=(UA*(skin-Tr)+emit(skin))/(UA+8*area*exposure*floor*s.view*s.emissivity*5.670374419e-8*skin**3)
        result=emit(skin);self._emission_cache[key]=result
        if len(self._emission_cache)>256:self._emission_cache.popitem(last=False)
        return result

    def initial_state(self,rack_energy_MJ):
        return np.concatenate([np.r_[rack_energy_MJ[j+1]*self.weights[:-1],np.interp(self.idle_states[j][0],self.fluid_T,self.local_curves[j])/1e6,np.interp(self.idle_states[j][1],self.fluid_T,self.remote_curves[j])/1e6] for j in range(4)])

    def validate_state(self,state):
        a=np.asarray(state,dtype=float)
        if a.shape!=(self.state_size,) or not np.isfinite(a).all():raise ValueError('Invalid fin-loop state')
        for j,x in enumerate(a.reshape(4,self.nodes+1)):
            for index,curve in ((-2,self.local_curves[j]),(-1,self.remote_curves[j])):
                if not curve[0]<=x[index]*1e6<=curve[-1]:raise ValueError('Initial ammonia outside liquid property table')
        return a.copy()

    def decode(self,j,E,x):
        key=(j,float(E),x.tobytes())
        if key in self._decode_cache:return self._decode_cache[key]
        cells=np.r_[x[:-2],E-sum(x[:-2])]
        T=np.interp(cells*1e6/(self.M[j]*self.weights),self.al.h,self.al.T)
        result=T,float(np.interp(x[-2]*1e6,self.local_curves[j],self.fluid_T)),float(np.interp(x[-1]*1e6,self.remote_curves[j],self.fluid_T))
        self._decode_cache[key]=result
        if len(self._decode_cache)>256:self._decode_cache.popitem(last=False)
        return result

    def rack_temperatures(self,E,state,default_K):
        out=np.asarray(default_K).copy()
        for j,x in enumerate(state.reshape(4,self.nodes+1)):out[j+1]=self.weights@self.decode(j,E[j+1],x)[0]
        return out

    def hydraulics(self,j,T):
        key=(j,float(T))
        if key in self._hydraulic_cache:return self._hydraulic_cache[key]
        result=self._hydraulics(j,T);self._hydraulic_cache[key]=result
        if len(self._hydraulic_cache)>256:self._hydraulic_cache.popitem(last=False)
        return result

    def _hydraulics(self,j,T):
        z=self.shapes[j];s=self.spec;rho,mu,k,cp=[float(self.value(key,T)) for key in ('D','V','L','C')]
        branch=tube(z['flow_kg_s']/z['paths'],rho,mu,k,cp,s.tube_inner_m,self.d.bore_m,4.)
        main=tube(z['flow_kg_s'],rho,mu,k,cp,z['header_diameter_m'],z['hydraulic_length_m'],12.)
        drop=branch['drop']+main['drop']+50000.
        return branch['h'],drop,z['flow_kg_s']*drop/(rho*s.pump_eta),branch['Re']

    def power_request_W(self,t,E,state):
        return sum(self.hydraulics(j,self.decode(j,E[j+1],x)[1])[-2] for j,x in enumerate(state.reshape(4,self.nodes+1)))

    def event_times_s(self):
        return sorted(set(v for per in (0.,self.hw['orbit'].period) for dt in (self.radiation_start,self.hw['safe_s']+self.motion) for v in (per-dt,per+dt)))

    def rates(self,t,E,state,gas_K,gas_heat_W,allocated_W,gas_UA_W_K=None):
        s=self.spec;request=self.power_request_W(t,E,state);duty=min(1.,allocated_W/max(request,1e-30));rows=[];removed=np.zeros(5);radiation=0.;peaks=[];locals=[];remotes=[];heads=[];root_K=[]
        phase=t if t<=self.hw['orbit'].period/2 else t-self.hw['orbit'].period
        exposure=np.clip((abs(phase)-self.radiation_start)/self.unfold_s,0,1)
        for j,x in enumerate(state.reshape(4,self.nodes+1)):
            z=self.shapes[j];T,Tl,Tr=self.decode(j,E[j+1],x);film,head,power,re=self.hydraulics(j,Tl)
            film=2*self.value('L',Tl)/s.tube_inner_m+duty*(film-2*self.value('L',Tl)/s.tube_inner_m)
            film_R=1/(film*math.pi*s.tube_inner_m*z['tube_length_m'])
            wall_R=math.log(s.tube_outer_m/s.tube_inner_m)/(2*math.pi*150*z['tube_length_m'])
            joint_R=1/(s.contact_W_m2_K*math.pi*s.tube_outer_m*z['thickness_m']*z['fin_count'])
            q=(T[0]-Tl)/(self.root_conduct[j]+joint_R+wall_R+film_R);removed[j+1]=q
            cells=self.weights*gas_heat_W[j+1]
            if gas_UA_W_K is not None:cells=cells+self.weights*gas_UA_W_K[j+1]*(self.weights@T-T)
            flux=self.conduct[j]*(T[:-1]-T[1:]);cells[:-1]-=flux;cells[1:]+=flux;cells[0]-=q
            exchange=duty*z['flow_kg_s']*(self.value('H',Tl)-self.value('H',Tr))
            rad=self.emission(Tr,z['radiator_m2'],exposure);radiation+=rad
            rows.append(np.r_[cells[:-1],q-exchange+duty*power,exchange-rad]/1e6)
            peaks.append(float(max(T)));locals.append(Tl);remotes.append(Tr);heads.append(head);root_K.append(Tl+q*(film_R+wall_R))
        return CoolingRates(np.concatenate(rows),removed,radiation,dict(cooling_solid_peak_K=peaks,cooling_local_K=locals,cooling_remote_K=remotes,cooling_head_Pa=heads,cooling_tube_wall_K=root_K,cooling_exposure=float(exposure)))

    def energy_MJ(self,state):return float(np.asarray(state).reshape(4,self.nodes+1)[:,-2:].sum())
    def energy_rate_MW(self,derivative):return self.energy_MJ(derivative)

    def assess(self,times,rack_states,extra_states,diagnostics):
        drift=[];closure=0.;s=self.spec;margins=dict(material_K=1e9,liquid_K=1e9,boiling_K=1e9,property_MJ=1e9,pump_W=1e9)
        for j in range(4):
            before=self.decode(j,rack_states[0,j+1],extra_states[0].reshape(4,self.nodes+1)[j]);after=self.decode(j,rack_states[-1,j+1],extra_states[-1].reshape(4,self.nodes+1)[j])
            delta=np.r_[after[0]-before[0],after[1]-before[1],after[2]-before[2]]
            closure=max(closure,max(abs(delta[:-2]))/.5,max(abs(delta[-2:]))/.1)
            drift.append(dict(rack=j+2,solid_cell_K=delta[:-2].tolist(),local_K=float(delta[-2]),remote_K=float(delta[-1])))
            local=np.array(diagnostics['cooling_local_K'])[:,j];remote=np.array(diagnostics['cooling_remote_K'])[:,j];wall=np.array(diagnostics['cooling_tube_wall_K'])[:,j]
            head=max(np.array(diagnostics['cooling_head_Pa'])[:,j]);boil=PropsSI('T','P',max(1e4,s.pressure_Pa-head),'Q',0,'Ammonia')
            margins['material_K']=min(margins['material_K'],550-max(np.array(diagnostics['cooling_solid_peak_K'])[:,j]))
            margins['liquid_K']=min(margins['liquid_K'],s.limit_K-max(max(local),max(remote),max(wall)))
            margins['boiling_K']=min(margins['boiling_K'],boil-5-max(max(local),max(remote),max(wall)))
            block=extra_states[:,j*(self.nodes+1):(j+1)*(self.nodes+1)]
            for index,curve in ((-2,self.local_curves[j]),(-1,self.remote_curves[j])):
                margins['property_MJ']=min(margins['property_MJ'],float(np.min(block[:,index]-curve[0]/1e6)),float(np.min(curve[-1]/1e6-block[:,index])))
        margins['pump_W']=sum(z['pump_rating_W'] for z in self.shapes)-max(diagnostics['cooling_requested_MW'])*1e6
        return dict(closure=float(closure),drift=drift,margins={k:float(v) for k,v in margins.items()},hardware_complete=True,
            limitation='Complete reduced-model accounting, not hardware qualification. Stagger-equivalent gas exchange, dilute tube drag, constant-pressure compensation and radiator/support capabilities require refinement.')

    def describe(self):return dict(model='ammonia_circular_fins',nodes=self.nodes,spec=asdict(self.spec),hardware=self.hw['fixed_ammonia'],
        state_layout='Four blocks: n-1 radial solid-cell MJ, local liquid/tube MJ, remote liquid/panel MJ; final solid cell is residual of base rack total.',
        energy_convention='Single-pressure liquid enthalpy includes compensation P*dV work; permanent coolant counted in payoff mass. Continuous protective circulation; finite radiator exposure and finite inventories.')
