"""Offline single-phase water radiator with finite fins, film and pipe losses.

Parallel straight branches share a specified total flow. Real water enthalpy
and pressure evolve along each branch. The transverse fin is solved, not given
an arbitrary efficiency. This steady component is not a cycle closure solver.
"""
from dataclasses import dataclass, asdict
import math
import numpy as np
import CoolProp.CoolProp as CP
from scipy.integrate import solve_ivp
from scipy.linalg import solve_banded
from scipy.optimize import brentq

SIGMA = 5.670374419e-8


@dataclass(frozen=True)
class Panel:
    area_m2: float = 35907.90459910026  # physical area; both faces radiate
    path_m: float = 20.
    pitch_m: float = .1
    inner_m: float = .01
    wall_m: float = .0005
    fin_m: float = .0003
    fin_k_W_m_K: float = 150.
    fin_density_kg_m3: float = 2700.
    tube_k_W_m_K: float = 16.2
    tube_density_kg_m3: float = 8030.
    contact_W_m2_K: float = 5000.
    pressure_Pa: float = 2e6
    rated_Pa: float = 3e6
    allowable_Pa: float = 100e6
    flow_kg_s: float = 900.
    header_inner_m: float = .5
    header_length_m: float = 200.  # total equivalent full-flow supply + return
    header_K: float = 10.
    pump_efficiency: float = .7
    pump_W_kg: float = 500.  # explicit motor/pump capability, not measured here
    support_kg_m2: float = 2.  # deployment/structure allowance, not a mechanism design
    package_clearance_m: float = .01
    emissivity: float = .85
    view: float = .8
    absorbed_W_m2: float = 80.  # per face

    def validate(self):
        if not all(math.isfinite(x) for x in asdict(self).values()):
            raise ValueError('Nonfinite radiator input')
        if min(self.area_m2, self.path_m, self.inner_m, self.wall_m, self.fin_m,
               self.fin_k_W_m_K, self.fin_density_kg_m3, self.tube_k_W_m_K,
               self.tube_density_kg_m3, self.contact_W_m2_K, self.flow_kg_s,
               self.pressure_Pa, self.rated_Pa, self.allowable_Pa,
               self.header_inner_m, self.header_length_m, self.pump_W_kg) <= 0:
            raise ValueError('Nonpositive radiator geometry/capability')
        if self.pitch_m <= self.inner_m + 2*self.wall_m:
            raise ValueError('Tube exceeds transverse pitch')
        if not (0 < self.pump_efficiency <= 1 and 0 < self.emissivity <= 1
                and 0 < self.view <= 1 and self.pressure_Pa <= self.rated_Pa):
            raise ValueError('Invalid efficiency or pressure rating')
        if min(self.header_K, self.support_kg_m2, self.package_clearance_m,
               self.absorbed_W_m2) < 0:
            raise ValueError('Negative allowance or external absorption')
        # Exact closed-end thick-cylinder inner-surface von Mises stress.
        a = self.inner_m/2; b = a+self.wall_m
        if math.sqrt(3)*self.rated_Pa*b*b/(b*b-a*a) > self.allowable_Pa:
            raise ValueError('Tube fails rated-pressure stress screen')


def correlations(Re, Pr):
    """Darcy friction and tube Nu. Reject transition instead of inventing a map."""
    if Re <= 0 or Pr <= 0:
        raise ValueError('Nonpositive Reynolds/Prandtl number')
    if Re < 2300:
        return 64/Re, 3.66, 'laminar_constant_wall'
    if not (4000 <= Re <= 5e6 and .5 <= Pr <= 2000):
        raise ValueError('Tube correlation outside adopted turbulent domain')
    f = (.79*math.log(Re)-1.64)**-2
    Nu = (f/8)*(Re-1000)*Pr/(1+12.7*math.sqrt(f/8)*(Pr**(2/3)-1))
    return f, Nu, 'Gnielinski_smooth_tube'


def header_friction(Re):
    """Smooth-wall Colebrook/Prandtl friction only; no header heat-transfer credit."""
    if Re <= 0: raise ValueError('Nonpositive header Reynolds number')
    if Re < 2300: return 64/Re
    if Re < 4000 or Re > 1e8: raise ValueError('Header outside adopted friction domain')
    return brentq(lambda f: 1/math.sqrt(f)+2*math.log10(2.51/(Re*math.sqrt(f))),1e-4,.2)


def fin(Tfluid, Gline, *, width, thickness, conductivity, root_width,
        emissivity_view, absorbed, nodes=32, linear_h=None):
    """Two fins per tube, two radiating faces. Cell-centered finite volumes.

    Gline [W/(m K)] joins fluid to the common root per metre of axial tube.
    ``linear_h`` is an independent analytic-benchmark mode, with absorbed/h
    interpreted as its sink temperature. Production uses the nonlinear T^4 law.
    """
    if min(Tfluid, Gline, width, thickness, conductivity) <= 0 or nodes < 2:
        raise ValueError('Invalid fin geometry or state')
    dx = width/nodes; kline = conductivity*thickness
    g = kline/dx; g0 = 2*g
    if linear_h is None:
        q = lambda T: emissivity_view*SIGMA*T**4-absorbed
        dq = lambda T: 4*emissivity_view*SIGMA*T**3
    else:
        q = lambda T: linear_h*T-absorbed
        dq = lambda T: np.full_like(T, linear_h)
    # Temperature differences are the unknowns, avoiding cancellation as k→∞.
    theta = np.zeros(nodes+1)
    for _ in range(30):
        T = Tfluid+theta
        flux = q(T); deriv = dq(T)
        R = np.zeros(nodes+1); J = np.zeros((3,nodes+1))
        R[0] = Gline*theta[0]+2*g0*(theta[0]-theta[1])+2*root_width*flux[0]
        J[1,0] = Gline+2*g0+2*root_width*deriv[0]; J[0,1] = -2*g0
        for i in range(1,nodes+1):
            left = g0 if i == 1 else g
            right = g if i < nodes else 0.
            R[i] = left*(theta[i]-theta[i-1])+2*dx*flux[i]
            if right: R[i] += right*(theta[i]-theta[i+1])
            J[1,i] = left+right+2*dx*deriv[i]
            J[2,i-1] = -left
            if right: J[0,i+1] = -right
        if np.max(np.abs(R)) < 1e-8:
            break
        step = solve_banded((1,1),J,-R)
        theta += step
        if np.min(Tfluid+theta) <= 0: raise ValueError('Nonphysical fin Newton step')
    else:
        raise RuntimeError('Fin residual failed to converge')
    Q = float(4*dx*np.sum(q(T[1:]))+2*root_width*q(T[0]))
    return dict(q_W_m=Q, root_K=float(T[0]), tip_K=float(T[-1]),
                profile_K=T, y_m=np.r_[0,(np.arange(nodes)+.5)*dx],
                energy_error_W_m=float(-Gline*theta[0]-Q),
                residual_W_m=float(np.max(np.abs(R))))


class Radiator:
    def __init__(self, panel=Panel(), nodes=32):
        panel.validate(); self.p = panel; self.nodes = nodes
        self.water = CP.AbstractState('HEOS','Water')
        self.branches = math.floor(panel.area_m2/(panel.pitch_m*panel.path_m))
        if self.branches < 1: raise ValueError('Area cannot contain one branch')
        self.area = self.branches*panel.pitch_m*panel.path_m
        self.branch_flow = panel.flow_kg_s/self.branches
        self.outer = panel.inner_m+2*panel.wall_m
        self.width = (panel.pitch_m-self.outer)/2

    def state(self, P, T=None, h=None):
        if T is None: self.water.update(CP.HmassP_INPUTS,h,P)
        else: self.water.update(CP.PT_INPUTS,P,T)
        if self.water.phase() != CP.iphase_liquid:
            raise ValueError('Water left the supported liquid domain')
        return dict(T=self.water.T(), h=self.water.hmass(), rho=self.water.rhomass(),
                    cp=self.water.cpmass(), mu=self.water.viscosity(), k=self.water.conductivity())

    def local(self, P, h):
        s = self.state(P,h=h); p = self.p
        u = self.branch_flow/(s['rho']*math.pi*p.inner_m**2/4)
        Re = 4*self.branch_flow/(math.pi*p.inner_m*s['mu'])
        Pr = s['cp']*s['mu']/s['k']; f,Nu0,regime = correlations(Re,Pr); Nu=Nu0
        for _ in range(12):
            film = Nu*s['k']/p.inner_m
            Rline = 1/(film*math.pi*p.inner_m)+math.log(self.outer/p.inner_m)/(2*math.pi*p.tube_k_W_m_K)+1/(p.contact_W_m2_K*self.outer)
            a = fin(s['T'],1/Rline,width=self.width,thickness=p.fin_m,
                    conductivity=p.fin_k_W_m_K,root_width=self.outer,
                    emissivity_view=p.emissivity*p.view,absorbed=p.absorbed_W_m2,nodes=self.nodes)
            if Re<2300: break
            wall=self.state(P,T=s['T']-a['q_W_m']/(film*math.pi*p.inner_m))
            ratio=Pr/(wall['cp']*wall['mu']/wall['k'])
            if not .05<=ratio<=20: raise ValueError('Wall-property correction outside domain')
            corrected=Nu0*ratio**.11
            if abs(corrected/Nu-1)<1e-8: break
            Nu=corrected
        else: raise RuntimeError('Film/wall-property solve failed')
        a.update(s); a.update(Re=Re,Pr=Pr,Nu=Nu,film_W_m2_K=film,regime=regime,wall_correction=Nu/Nu0,
                            velocity_m_s=u,drop_Pa_m=f/p.inner_m*s['rho']*u*u/2)
        return a

    def evaluate(self, inlet_K, *, rtol=1e-8, samples=41):
        p=self.p; inlet=self.state(p.pressure_Pa,T=inlet_K)
        def rhs(x,y):
            a=self.local(y[1],y[0])
            # h includes pressure work; negligible kinetic-energy change is checked.
            return [-a['q_W_m']/self.branch_flow,-a['drop_Pa_m']]
        sol=solve_ivp(rhs,(0,p.path_m),[inlet['h'],p.pressure_Pa],rtol=rtol,
                      atol=[1e-5,1e-4],dense_output=True,max_step=p.path_m/10)
        if not sol.success: raise RuntimeError(sol.message)
        x=np.linspace(0,p.path_m,samples); h,P=sol.sol(x)
        rows=[self.local(pp,hh) for pp,hh in zip(P,h)]
        Q=p.flow_kg_s*(h[0]-h[-1]); meanT=np.mean([r['T'] for r in rows])
        mean=self.state(float(np.mean(P)),T=meanT)
        uh=p.flow_kg_s/(mean['rho']*math.pi*p.header_inner_m**2/4)
        Reh=mean['rho']*uh*p.header_inner_m/mean['mu']
        fh=header_friction(Reh)
        header_drop=(fh*p.header_length_m/p.header_inner_m+p.header_K)*mean['rho']*uh*uh/2
        drop=P[0]-P[-1]+header_drop; pump=p.flow_kg_s/mean['rho']*drop/p.pump_efficiency
        if P[-1]-header_drop <= CP.PropsSI('P','T',inlet_K,'Q',0,'Water'):
            raise ValueError('Conservative hottest-fluid boiling margin exhausted')
        ideal=2*self.area*(p.emissivity*p.view*SIGMA*inlet_K**4-p.absorbed_W_m2)
        geom=self.hardware(pump)
        transit=self.branch_flow and math.pi*p.inner_m**2/4*p.path_m*mean['rho']/self.branch_flow
        return dict(inlet_K=inlet_K,outlet_K=rows[-1]['T'],radiated_W=float(Q),pump_W=float(pump),
            net_store_cooling_W=float(Q-pump),ideal_W=ideal,heat_fraction=float(Q/ideal),
            branch_drop_Pa=float(P[0]-P[-1]),header_drop_Pa=float(header_drop),total_drop_Pa=float(drop),
            pressure_fraction=float(drop/p.pressure_Pa),branch_transit_s=float(transit),
            header_Re=float(Reh),header_velocity_m_s=float(uh),
            Re_range=[min(r['Re'] for r in rows),max(r['Re'] for r in rows)],
            Pr_range=[min(r['Pr'] for r in rows),max(r['Pr'] for r in rows)],
            wall_correction_range=[min(r['wall_correction'] for r in rows),max(r['wall_correction'] for r in rows)],
            velocity_range_m_s=[min(r['velocity_m_s'] for r in rows),max(r['velocity_m_s'] for r in rows)],
            max_fin_balance_W_m=max(abs(r['energy_error_W_m']) for r in rows),
            kinetic_W=p.flow_kg_s*(rows[-1]['velocity_m_s']**2-rows[0]['velocity_m_s']**2)/2,
            hardware=geom,axial=dict(x_m=x.tolist(),temperature_K=[r['T'] for r in rows],
                root_K=[r['root_K'] for r in rows],tip_K=[r['tip_K'] for r in rows],
                pressure_Pa=P.tolist(),q_W_m=[r['q_W_m'] for r in rows]),
            inlet_fin=dict(y_m=rows[0]['y_m'].tolist(),temperature_K=rows[0]['profile_K'].tolist()))

    def hardware(self,pump_W):
        p=self.p; length=self.branches*p.path_m
        tubeV=math.pi*(self.outer**2-p.inner_m**2)/4*length
        # Full sheet under tube, deliberately conservative relative to a cut-away fin.
        finV=self.area*p.fin_m
        a=p.header_inner_m/2
        ratio=p.allowable_Pa/(p.allowable_Pa-math.sqrt(3)*p.rated_Pa)
        b=a*math.sqrt(ratio)
        headerV=math.pi*(b*b-a*a)*p.header_length_m
        liquidV=math.pi*p.inner_m**2/4*length+math.pi*a*a*p.header_length_m
        cold=self.state(p.pressure_Pa,T=340.)
        masses=dict(fins=finV*p.fin_density_kg_m3,tubes=tubeV*p.tube_density_kg_m3,
                    headers=headerV*p.tube_density_kg_m3,coolant=liquidV*cold['rho'],
                    pump=pump_W/p.pump_W_kg,supports=self.area*p.support_kg_m2)
        return dict(branches=self.branches,physical_area_m2=self.area,emitting_faces_m2=2*self.area,
                    tube_length_m=length,header_wall_m=b-a,liquid_volume_m3=liquidV,
                    solid_volume_m3=tubeV+finV+headerV,masses_kg=masses,total_kg=sum(masses.values()),
                    panel_stack_m3=self.area*(self.outer+p.fin_m+p.package_clearance_m),
                    header_cylinder_m3=math.pi*b*b*p.header_length_m,
                    inventory_boundary='All loop fluid charged here. Subtract/repartition shared store fluid before coupled integration.')
