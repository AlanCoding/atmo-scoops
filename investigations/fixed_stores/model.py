"""One fixed plate bank, finite water inventory, and deployable radiator.

Prescribed gas-side heat is an external boundary, not a newly coupled gas cycle.
The solid is resolved across half the coolant-channel spacing. Two fluid/metal
inventories retain energy during pump-off and finite coast exchange. All terms
have an equal/opposite recipient or an explicit external ledger.
"""
from dataclasses import dataclass,asdict
import math
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq
import CoolProp.CoolProp as CP
from atmo_scoops.chambers.materials import material

SIGMA=5.670374419e-8

@dataclass(frozen=True)
class Channel:
    pitch_m:float=.5
    outer_m:float=.01
    wall_m:float=.0005
    path_m:float=2.
    pressure_Pa:float=5e6
    contact_W_m2_K:float=5000.
    liquid_speed_m_s:float=.3
    pump_eta:float=.7
    header_speed_m_s:float=2.
    header_length_m:float=80.
    header_K:float=10.
    allowable_Pa:float=100e6
    tube_density:float=8000.
    radiator_kg_m2:float=5.
    radiator_tube_pitch_m:float=.05
    radiator_tube_outer_m:float=.004
    radiator_tube_wall_m:float=.00025
    radiator_branch_m:float=5.
    coolant_start_K:float=290.
    radiator_floor_K:float=290.
    emissivity:float=.85
    view:float=.7
    absorbed_W_m2:float=80.
    deployment_speed_m_s:float=10.

class Water:
    def __init__(self,P):
        self.P=P;self.T=np.linspace(275,530,511)
        self.data={k:np.array([CP.PropsSI(k,'T',t,'P',P,'Water') for t in self.T]) for k in ('H','C','D','V','L')}
        self.saturation_K=float(CP.PropsSI('T','P',P,'Q',0,'Water'))
    def value(self,key,T):return np.interp(T,self.T,self.data[key])
    def temperature(self,h):return np.interp(h,self.data['H'],self.T)

def pipe(flow,rho,mu,k,cp,diam,length):
    area=math.pi*diam**2/4;u=flow/(rho*area);Re=rho*u*diam/mu;Pr=cp*mu/k
    lam=64/max(Re,1e-30);turb=(.79*math.log(max(Re,1000.))-1.64)**-2
    blend=float(np.clip((Re-2000)/2000,0,1));blend=blend*blend*(3-2*blend)
    f=(1-blend)*lam+blend*turb
    # Explicit low-performance film scenario. No turbulent heat-transfer credit;
    # 3.66 is the laminar constant-wall limit, not a validated all-Re correlation.
    Nu=3.66
    return dict(Re=Re,Pr=Pr,Nu=Nu,h=Nu*k/diam,drop=f*length/diam*rho*u*u/2,u=u,
                transition=2000<=Re<4000,film_scenario='laminar_floor')

def geometry(mass,thickness,area,rad_area,channel,water):
    c=channel;di=c.outer_m-2*c.wall_m
    if min(mass,thickness,area,rad_area,di,c.pitch_m,c.path_m)<=0 or c.pitch_m<=c.outer_m:
        raise ValueError('Invalid fixed-store geometry')
    if c.pressure_Pa*c.outer_m/(2*c.wall_m)>c.allowable_Pa:raise ValueError('Tube hoop-stress screen failed')
    length=area/2/c.pitch_m;paths=length/c.path_m;rho=water.value('D',c.coolant_start_K)
    flow=paths*rho*math.pi*di**2/4*c.liquid_speed_m_s
    header_d=math.sqrt(4*flow/(rho*math.pi*c.header_speed_m_s))
    header_wall=max(.001,c.pressure_Pa*header_d/(2*c.allowable_Pa))
    header_V=math.pi*header_d**2/4*c.header_length_m
    header_metal=math.pi*((header_d/2+header_wall)**2-(header_d/2)**2)*c.header_length_m
    rad_di=c.radiator_tube_outer_m-2*c.radiator_tube_wall_m
    rad_length=rad_area/c.radiator_tube_pitch_m;rad_volume=math.pi*rad_di**2/4*rad_length
    volume=math.pi*di**2/4*length
    tube_kg=math.pi*(c.outer_m**2-di**2)/4*length*c.tube_density
    header_kg=header_metal*c.tube_density
    return dict(pipe_length_m=length,parallel_paths=paths,pipe_liquid_kg=volume*rho,
        header_diameter_m=header_d,header_wall_m=header_wall,header_volume_m3=header_V,
        header_kg=header_kg,tube_kg=tube_kg,flow_kg_s=flow,rad_liquid_kg=rad_volume*rho,
        header_liquid_kg=header_V*rho,rad_kg=rad_area*c.radiator_kg_m2,
        coolant_kg=(volume+header_V+rad_volume)*rho,
        tube_gas_displacement_m3=math.pi*c.outer_m**2/4*length,
        header_external_volume_m3=header_V+header_metal,
        radiator_m2=rad_area,radiator_motion_s=math.sqrt(rad_area)/c.deployment_speed_m_s,
        radiator_paths=rad_length/c.radiator_branch_m,rad_inner_m=rad_di,
        contact_area_m2=c.outer_m*length,
        projected_tube_cover_fraction=c.outer_m/c.pitch_m,
        pressure_Pa=c.pressure_Pa)

def simulate(times,gas_W,*,mass,thickness,area,initial_K,rad_area,channel=Channel(),nodes=30,
             coast_start_s=650.,water=None,rtol=2e-7,initial_state_MJ=None,routed_geometry=None):
    c=channel;w=water or Water(c.pressure_Pa)
    g=geometry(mass,thickness,area,rad_area,c,w) if routed_geometry is None else routed_geometry
    al=material('aluminum')
    route=g.get('routing')
    if route:
        rc=route['assumptions']
        for name,value in (('outer_m',c.outer_m),('wall_m',c.wall_m),('pressure_Pa',c.pressure_Pa),('spine_pitch_m',c.pitch_m)):
            if rc[name]!=value:raise ValueError('Thermal and routed geometry disagree')
        hydraulic_T=np.array([h['temperature_K'] for h in route['hydraulics']])
        hydraulic_head=np.array([h['total_screen_drop_Pa'] for h in route['hydraulics']])
    dx=c.pitch_m/(2*nodes);node_m=mass/nodes
    # Exact total lateral cross section follows from mass/rho = A_lateral*(pitch/2).
    cross=mass/al.density/(c.pitch_m/2);conduct=al.conductivity*cross/dx
    fluid_m=g['pipe_liquid_kg'];remote_m=g['header_liquid_kg']+g['rad_liquid_kg']
    # Tube metal resides with local fluid; panel/header metal with remote loop.
    local_cp=g['tube_kg']*500.;remote_cp=g['header_kg']*500.+g['rad_kg']*900.
    temps=w.T;hl=fluid_m*w.data['H']+local_cp*temps;hr=remote_m*w.data['H']+remote_cp*temps
    y0=np.zeros(nodes+6);y0[:nodes]=al.energy(initial_K)*node_m/1e6
    y0[nodes]=np.interp(c.coolant_start_K,temps,hl)/1e6;y0[nodes+1]=np.interp(c.coolant_start_K,temps,hr)/1e6
    if initial_state_MJ is not None:
        state=np.asarray(initial_state_MJ,dtype=float)
        if state.shape!=(nodes+2,) or not np.all(np.isfinite(state)):
            raise ValueError('Expected all solid, local-fluid and remote-fluid enthalpies')
        if (np.any(state[:nodes]*1e6/node_m<al.h[0]) or np.any(state[:nodes]*1e6/node_m>al.h[-1])
            or not hl[0]<=state[nodes]*1e6<=hl[-1] or not hr[0]<=state[nodes+1]*1e6<=hr[-1]):
            raise ValueError('Carried state outside material/property domain')
        y0[:nodes+2]=state
    di=c.outer_m-2*c.wall_m;end=times[-1];motion=g['radiator_motion_s']
    def decode(y):
        return np.interp(y[:nodes]*1e6/node_m,al.h,al.T),float(np.interp(y[nodes]*1e6,hl,temps)),float(np.interp(y[nodes+1]*1e6,hr,temps))
    def rates(t,y,detail=False):
        T,Tl,Tr=decode(y);active=coast_start_s<=t<end-motion
        rho=w.value('D',Tl);mu=w.value('V',Tl);k=w.value('L',Tl);cp=w.value('C',Tl)
        one=pipe(g['flow_kg_s']/g['parallel_paths'],rho,mu,k,cp,di,c.path_m)
        # Pump-off: stationary-water conduction, Nu=2, no forced-flow credit.
        h=one['h'] if active else 2*k/di
        U=1/(1/(h*math.pi*di*g['pipe_length_m'])+
             math.log(c.outer_m/di)/(2*math.pi*15*g['pipe_length_m'])+
             1/(c.contact_W_m2_K*g['contact_area_m2'])+1/(2*conduct))
        q=U*(T[0]-Tl);dy=np.zeros_like(y);internal=conduct*(T[:-1]-T[1:])
        dy[:nodes-1]-=internal/1e6;dy[1:nodes]+=internal/1e6
        heat=float(np.interp(t,times,gas_W));dy[:nodes]+=heat/nodes/1e6;dy[0]-=q/1e6
        remote=pipe(g['flow_kg_s']/g['radiator_paths'],w.value('D',Tr),w.value('V',Tr),w.value('L',Tr),w.value('C',Tr),g['rad_inner_m'],c.radiator_branch_m)
        if route:
            # The counted network includes both grids/trunks, channel bends and
            # balancing to the longest path. No fictitious 80 m shared header.
            head=float(np.interp(Tl,hydraulic_T,hydraulic_head))+remote['drop']
        else:
            header=pipe(g['flow_kg_s'],rho,mu,k,cp,g['header_diameter_m'],c.header_length_m)
            head=one['drop']+remote['drop']+header['drop']+c.header_K*rho*c.header_speed_m_s**2/2
        pump=g['flow_kg_s']*head/(rho*c.pump_eta) if active else 0.
        exchange=g['flow_kg_s']*(w.value('H',Tl)-w.value('H',Tr)) if active else 0.
        exposure=max(0,min(1,(t-coast_start_s)/motion,(end-t)/motion))
        # Radiation control at the coolant floor; hardware is a declared louver/bypass allowance.
        floor=max(0,min(1,(Tr-c.radiator_floor_K)/.5))
        rad_UA=remote['h']*math.pi*g['rad_inner_m']*rad_area/c.radiator_tube_pitch_m
        fin_m=math.sqrt(2*4*c.view*c.emissivity*SIGMA*Tr**3/(al.conductivity*.0003))
        x=fin_m*c.radiator_tube_pitch_m/2;fin_eta=math.tanh(x)/x
        def emit(Ts):return 2*rad_area*exposure*floor*fin_eta*max(0,c.view*c.emissivity*SIGMA*Ts**4-c.absorbed_W_m2)
        skin=brentq(lambda Ts:rad_UA*(Tr-Ts)-emit(Ts),max(1.,Tr-100),Tr) if emit(Tr)>0 else Tr
        rad=emit(skin)
        dy[nodes]=(q-exchange+pump)/1e6;dy[nodes+1]=(exchange-rad)/1e6
        dy[nodes+2:]=np.array([heat,pump,rad,q])/1e6
        if detail:return dict(local_K=Tl,radiator_K=Tr,solid_mean_K=float(T.mean()),solid_max_K=float(T.max()),solid_min_K=float(T.min()),
            pump_W=pump,head_Pa=head,pipe_Re=one['Re'],rad_pipe_Re=remote['Re'],coolant_delta_K=Tl-Tr,
            tube_heat_W=q,radiation_W=rad,radiator_skin_K=skin,radiator_fin_efficiency=fin_eta)
        return dy
    breaks=sorted(set([float(times[0]),coast_start_s,coast_start_s+motion,end-motion,float(end)]))
    current=y0;tt=[];yy=[]
    for left,right in zip(breaks[:-1],breaks[1:]):
        sol=solve_ivp(lambda t,y:rates(max(np.nextafter(left,right),min(t,np.nextafter(right,left))),y),(left,right),current,method='BDF',rtol=rtol,atol=1e-8,max_step=5,dense_output=True)
        if not sol.success:raise RuntimeError(sol.message)
        sample=np.linspace(left,right,max(2,int((right-left)/5)),endpoint=False);tt.extend(sample);yy.extend(sol.sol(sample).T);current=sol.y[:,-1]
    tt.append(end);yy.append(current);states=np.array(yy);history=[rates(t,y,True) for t,y in zip(tt,states)]
    energy=states[:,:nodes+2].sum(axis=1)-y0[:nodes+2].sum()-states[:,nodes+2]-states[:,nodes+3]+states[:,nodes+4]
    T,Tl,Tr=decode(current);peak_solid=max(h['solid_max_K'] for h in history);peak_fluid=max(max(h['local_K'],h['radiator_K']) for h in history)
    peakpump=max(h['pump_W'] for h in history);pump_hardware=20+peakpump/100.
    support=.1*(mass+g['tube_kg']);mechanisms=.5*rad_area
    return dict(inputs=dict(channel=asdict(c),nodes=nodes,mass_kg=mass,thickness_m=thickness,wetted_m2=area,initial_K=initial_K),geometry=g,
        final_solid_min_K=float(T.min()),final_solid_max_K=float(T.max()),final_solid_mean_K=float(T.mean()),
        final_local_K=Tl,final_radiator_K=Tr,peak_solid_K=peak_solid,peak_fluid_K=peak_fluid,
        freezing_margin_K=min(min(h['local_K'],h['radiator_K']) for h in history)-273.15,
        property_domain_passed=bool(np.all(states[:,nodes]*1e6>=hl[0]) and np.all(states[:,nodes]*1e6<=hl[-1]) and np.all(states[:,nodes+1]*1e6>=hr[0]) and np.all(states[:,nodes+1]*1e6<=hr[-1])),
        boiling_margin_K=w.saturation_K-peak_fluid,energy_residual_MJ=float(abs(energy).max()),
        gas_heat_MJ=float(current[nodes+2]),pump_MJ=float(current[nodes+3]),radiated_MJ=float(current[nodes+4]),
        solid_to_coolant_MJ=float(current[nodes+5]),peak_pump_W=peakpump,
        max_loop_delta_K=max(abs(h['coolant_delta_K']) for h in history if h['pump_W']>0),
        peak_head_Pa=max(h['head_Pa'] for h in history),
        solid_retained_kg=mass,added_dry_kg=g['tube_kg']+g['header_kg']+g['rad_kg']+support+mechanisms+pump_hardware,
        added_working_kg=g['coolant_kg'],support_kg=support,mechanism_kg=mechanisms,pump_hardware_kg=pump_hardware,
        initial_state_MJ=y0[:nodes+2].tolist(),final_state_MJ=current[:nodes+2].tolist(),
        forward_integrations=1,time_s=tt,history=history)

def ideal_isothermal_channel_limit(hot,cold,pitch,time,alpha):
    """Analytical plane slab: one cold face and symmetry at half channel pitch.

    Perfect contact, infinite coolant/rejection capacity, constant diffusivity.
    An optimistic recovery reference, not the finite loop model above.
    """
    if min(pitch,alpha)<=0 or time<0:raise ValueError('Invalid slab')
    if time==0:return dict(center_K=hot,mean_K=hot)
    n=np.arange(200);odd=2*n+1;decay=np.exp(-odd**2*np.pi**2*alpha*time/(4*(pitch/2)**2))
    return dict(center_K=float(cold+(hot-cold)*4/np.pi*np.sum((-1.)**n/odd*decay)),
        mean_K=float(cold+(hot-cold)*8/np.pi**2*np.sum(decay/odd**2)))
