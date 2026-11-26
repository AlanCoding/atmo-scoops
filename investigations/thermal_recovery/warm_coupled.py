"""Finite warm-loop adapter for one primary forward cycle.

The pump operates at its declared fixed flow or the candidate is rejected for
insufficient electrical power. No unsupported partial-flow heat-transfer map,
free thermostat or hidden repeat-to-closure operation is supplied here.
"""
from dataclasses import asdict
import copy, math
import numpy as np
from CoolProp import AbstractState,QT_INPUTS
from .transient_radiator import Inventory
from .warm_cache import CachedNetwork
from .radiator import Panel


class WarmLoop:
    def __init__(self,*,axial=8,transverse=6,pump_rating_W=300000.,seed=None):
        if not np.isfinite(pump_rating_W) or pump_rating_W<=0:raise ValueError('Positive pump rating required')
        self.axial=axial;self.transverse=transverse;self.pump_rating_W=pump_rating_W
        self.seed=seed;self._transport_key=None;self._transport_value=None

    def prepare(self,d,c,source):
        if c.warm_store_model!='water_accumulator' or d.propellant_storage!='valve' or not d.explicit_stage_packing:
            raise ValueError('Warm-loop experiment requires explicit packing and a water accumulator with valve-only propellant reserve')
        p=Panel(area_m2=d.warm_radiator_m2,pressure_Pa=d.warm_initial_Pa,rated_Pa=d.warm_rated_Pa,
                emissivity=c.radiator_emissivity,view=c.radiator_view,absorbed_W_m2=c.environment_W_m2)
        inv=Inventory(store_water_kg=d.warm_store_kg,initial_K=d.warm_initial_K,initial_MPa=d.warm_initial_Pa/1e6,
                      gas_fraction=d.warm_gas_fraction,rated_Pa=d.warm_rated_Pa,modules=d.warm_modules,
                      shell_allowable_Pa=c.warm_shell_allowable_Pa,shell_density=c.warm_shell_density_kg_m3,
                      shell_cp=c.warm_shell_cp_J_kg_K,support_fraction=c.warm_support_fraction)
        self.n=CachedNetwork(p,inv,axial=self.axial,transverse=self.transverse);n=self.n;self.state_size=n.size
        self._transport_key=None;self._transport_value=None
        warm=source['warm_store']
        for actual,expected in [(n.shell_mass,warm['shell_kg']),(n.gas_mass,warm['nitrogen_kg']),(n.storeV,warm['internal_m3'])]:
            if not math.isclose(float(actual),expected,rel_tol=1e-7):raise ValueError('Accumulator hardware and distributed network disagree')
        hw=copy.deepcopy(source);panel=n.rad.hardware(self.pump_rating_W)
        # Distinct loop water inventory; its reference mass is not subtracted
        # from the separately specified accumulator water inventory.
        panel['masses_kg']['coolant']=n.initial_water_mass-inv.store_water_kg
        panel['total_kg']=sum(panel['masses_kg'].values())
        package=panel['panel_stack_m3']+panel['header_cylinder_m3']+panel['masses_kg']['pump']/c.machinery_kg_m3
        old_package=hw['packages_m3']['warm_radiator'];packing=hw['stage_packing'];g=hw['geometry'][4]
        displacement=packing['aft_displacement_m3']+(package-old_package)/c.fill_fraction
        hd=c.head_depth_m;L=g['depth_m'];r2=(d.bore_m/2)**2-displacement/(math.pi*(L-hd))
        if r2<=0:raise ValueError('Warm network packages exceed receiver annulus')
        r=math.sqrt(r2);old_r=packing['receiver_radius_m'];A=math.pi*r2
        g['rack_depth_m']*=g['frontal_m2']/A;g['frontal_m2']=A
        g['installed_rack_depth_m']=g['rack_depth_m']+(g['row_count']-1)*d.plate_row_clearance_m
        g['gross_m3']=A*(L-hd)+math.pi*hd**3/3
        # Preserve explicitly counted local rack hardware if another extension
        # compiled it before this one. The annulus is already outside this tank.
        local=g.get('coolant_hardware_displacement_m3',0.)
        g['gas_m3']=g['gross_m3']-g['solid_m3']-local;g['equipment_displacement_m3']=displacement
        if g['gas_m3']<=g['envelope_m3']-g['solid_m3'] or g['installed_rack_depth_m']+2*hd>L:
            raise ValueError('Warm-loop allocation leaves no receiver rack space')
        def shell(radius):
            barrel=2*math.pi*radius*(L-2*hd);heads=2*math.pi*(radius**2+hd**2);R=(radius**2+hd**2)/(2*hd)
            rating=d.rated_pressure_Pa[3]
            return (barrel*max(.001,1.5*rating*radius/150e6)+heads*max(.001,1.5*rating*R/(2*150e6)))*2700*1.5+barrel+heads
        hw['masses_kg']['pressure_vessels']+=shell(r)-shell(old_r)
        hw['masses_kg']['warm_radiator']=panel['total_kg'];hw['packages_m3']['warm_radiator']=package
        packing['aft_packages_m3']['warm_radiator']=package;packing['aft_displacement_m3']=displacement;packing['receiver_radius_m']=r
        hw['masses_kg']['margin']=sum(v for k,v in hw['masses_kg'].items() if k!='margin')*c.margin
        hw['dry_kg']=sum(hw['masses_kg'].values());hw['radiator_motion_s']=math.sqrt(n.rad.area)/c.deployment_m_s
        self.hardware=dict(panel=panel,package_m3=package,pump_rating_W=self.pump_rating_W,
            receiver_radius_m=r,receiver_gas_volume_change_m3=g['gas_m3']-source['geometry'][4]['gas_m3'],
            physical_hardware_complete=False,
            limitations='Pump specific power and deployment supports are capability allowances; pressure skins, bonds, penetrations, deployment life and distributed heat pickup are not qualified.')
        hw['warm_network']=self.hardware
        return hw

    def initial_state(self):return self.n.initial.copy() if self.seed is None else np.asarray(self.seed,float)

    def validate_state(self,y):
        y=np.asarray(y,float)
        if y.shape!=(self.state_size,) or not np.isfinite(y).all():raise ValueError('Carry all finite warm-network temperatures and pressure')
        mass=float(self.n.fluid(y)['mass'].sum())
        if abs(mass/self.n.initial_water_mass-1)>1e-7:raise ValueError('Carried warm network changes the installed water inventory')
        if min(y[self.n.solid])<=0:raise ValueError('Nonpositive radiator solid temperature')
        return y.copy()

    def temperature(self,y):return float(y[0])
    def pressure(self,y):return float(y[self.n.Pidx]*1e6)
    def energy_MJ(self,y):return self.n.energy(y)/1e6

    def passive_jacobian(self,y,exposure):
        J,rad=self.n.solid_jacobian(y,exposure)
        return np.arange(self.n.solid.start,self.n.solid.stop),J,rad

    def power_request_W(self,y):
        key=tuple(y[:self.n.nf+1])
        if key!=self._transport_key:
            self._transport_key=key;self._transport_value=self.n.transport(y)[1]['pump_W']
        if self._transport_value>self.pump_rating_W*(1+1e-9):raise ValueError('Warm-loop pump rating exceeded')
        return self._transport_value

    def rates(self,y,load_W,exposure,power_W):
        request=self.power_request_W(y)
        if not math.isclose(power_W,request,rel_tol=1e-10,abs_tol=1e-7):
            raise ValueError('Fixed-flow warm pump lacks allocated electrical power; no partial-flow performance assumed')
        derivative,diag=self.n.rates(y,load_W,exposure)
        if abs(diag['energy_port_residual_W'])>1e-7*max(1.,abs(load_W),power_W):raise ValueError('Warm network violates instantaneous energy conservation')
        return dict(derivative=derivative,radiated_W=diag['radiated_W'],details=dict(
            warm_head_Pa=diag['drop_Pa'],warm_port_residual_W=diag['energy_port_residual_W'],
            warm_water_min_K=float(min(y[:self.n.nf])),warm_water_max_K=float(max(y[:self.n.nf])),
            warm_fin_min_K=float(min(y[self.n.solid])),warm_fin_max_K=float(max(y[self.n.solid]))))

    def assess(self,t,states,history):
        n=self.n;temperature=np.c_[states[:,:n.nf],states[:,n.solid]]
        pressure=states[:,n.Pidx]*1e6;drops=np.asarray(history['warm_head_Pa'])
        mass=np.asarray([sum(n.fluid(y)['mass']) for y in states])
        water=AbstractState('HEOS','Water');saturation=[]
        for T in np.max(states[:,:n.nf],axis=1):water.update(QT_INPUTS,0,T);saturation.append(water.p())
        delta=float(np.max(abs(temperature[-1]-temperature[0])));dp=float(pressure[-1]-pressure[0])
        closure=max(delta/.1,abs(dp)/1000.)
        return dict(closure=closure,hardware_complete=False,endpoint_temperature_K=delta,endpoint_pressure_Pa=dp,cache=self.n.cache_report(),
            maximum_water_mass_error_kg=float(max(abs(mass-mass[0]))),
            margins=dict(rating_Pa=float(min(n.inv.rated_Pa-pressure-drops)),boiling_Pa=float(min(pressure-drops-saturation)),
                mass_kg=.1-float(max(abs(mass-mass[0]))),pump_W=self.pump_rating_W-1e6*max(history['warm_pump_MW'])))

    def describe(self):
        return dict(model='finite_water_warm_loop',axial=self.axial,transverse=self.transverse,panel=asdict(self.n.p),inventory=asdict(self.n.inv),
            layout=dict(fluid_temperature_K=[0,self.n.nf],pressure_MPa=[self.n.Pidx,self.n.Pidx+1],solid_temperature_K=[self.n.solid.start,self.n.solid.stop]),
            policy='Full fixed flow, pump power priority after thrust/auxiliaries and before compressors; reject unpaid circulation. No thermal reset or shutter.',hardware=self.hardware)
