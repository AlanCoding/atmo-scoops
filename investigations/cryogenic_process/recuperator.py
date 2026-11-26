"""Finite straight-fin recuperator: real Neon states, conduction and momentum.

This is a component screen, not a flight-qualified heat exchanger. In particular,
the transport table is dilute-gas data, not a dense-Neon correlation. No serrated
fin enhancement, header loss, vacuum shell or complete refrigerator mass credit
is inferred from this core model. See RECUPERATOR.md for the boundaries.
"""
from dataclasses import asdict, dataclass
import math

import CoolProp.CoolProp as CP
import numpy as np
from scipy.integrate import simpson, solve_bvp
from scipy.interpolate import PchipInterpolator
from scipy.optimize import brentq


# Bich, Millat & Vogel (1990), Table 6; ZERO-density columns. Units below
# become SI. Values above 320 K are the table's common low-density column.
_TABLE = np.array([
    [70,10.64,16.45], [75,11.31,17.49], [80,11.96,18.50],
    [85,12.60,19.48], [90,13.21,20.43], [95,13.80,21.35],
    [100,14.39,22.26], [110,15.52,24.02], [120,16.61,25.71],
    [130,17.66,27.34], [140,18.67,28.91], [150,19.65,30.43],
    [160,20.60,31.90], [170,21.52,33.34], [180,22.42,34.74],
    [190,23.30,36.10], [200,24.16,37.43], [210,24.99,38.74],
    [220,25.82,40.02], [230,26.62,41.27], [240,27.42,42.50],
    [250,28.20,43.71], [260,28.96,44.90], [270,29.72,46.08],
    [273.15,29.96,46.45], [280,30.47,47.24], [290,31.20,48.38],
    [298.15,31.79,49.30], [300,31.93,49.50], [320,33.34,51.71],
    [340,34.73,53.86], [360,36.09,55.96], [380,37.41,58.02],
    [400,38.70,60.02], [420,39.98,62.01], [440,41.24,63.97],
    [460,42.48,65.89], [480,43.71,67.79], [500,44.91,69.66],
])
_MU = PchipInterpolator(_TABLE[:,0], _TABLE[:,1]*1e-6, extrapolate=False)
_K = PchipInterpolator(_TABLE[:,0], _TABLE[:,2]*1e-3, extrapolate=False)


def transport(T, mu_factor=1., k_factor=1.):
    if np.any(np.asarray(T) < 70.) or np.any(np.asarray(T) > 500.):
        raise ValueError('Transport table is restricted to 70–500 K')
    if min(mu_factor, k_factor) <= 0:
        raise ValueError('Transport multipliers must be positive')
    return _MU(T)*mu_factor, _K(T)*k_factor


def rectangular_limits(aspect):
    """Fully developed isothermal-wall Nu and DARCY f*Re, Shah–London."""
    if not 0 <= aspect <= 1:
        raise ValueError('Aspect is min(width,height)/max(width,height)')
    a = aspect
    Nu = 7.541*(1-2.610*a+4.970*a*a-5.119*a**3+2.702*a**4-.548*a**5)
    fRe = 96*(1-1.3553*a+1.9467*a*a-1.7012*a**3+.9564*a**4-.2537*a**5)
    return Nu, fRe


@dataclass(frozen=True)
class Core:
    width_m: float = .0013
    height_m: float = .003
    fin_m: float = .0001
    plate_m: float = .0003
    metal_k_W_m_K: float = 150.
    metal_density_kg_m3: float = 2700.
    mass_flux_kg_m2_s: float = 8.
    mu_factor: float = 1.
    gas_k_factor: float = 1.
    axial_conduction_factor: float = 1.

    def validate(self):
        values = asdict(self)
        if not all(math.isfinite(v) for v in values.values()):
            raise ValueError('Nonfinite core input')
        if self.axial_conduction_factor < 0 or any(
            v <= 0 for k,v in values.items() if k != 'axial_conduction_factor'
        ):
            raise ValueError('Nonpositive core input')


class Neon:
    def __init__(self):
        self.state = CP.AbstractState('HEOS', 'Neon')

    def __call__(self, P, T):
        # The BVP must not silently extrapolate into a different thermodynamic
        # regime. Wider bounds than the final screen permit Newton trial states.
        if not 1e5 < P < 1.5e6 or not 70 <= T <= 500:
            raise ValueError('Neon trial state outside the component domain')
        s = self.state
        s.update(CP.PT_INPUTS, P, T)
        return dict(h=s.hmass(), cp=s.cpmass(), rho=s.rhomass(), a=s.speed_sound(),
                    hP=s.first_partial_deriv(CP.iHmass, CP.iP, CP.iT),
                    rhoP=s.first_partial_deriv(CP.iDmass, CP.iP, CP.iT),
                    rhoT=s.first_partial_deriv(CP.iDmass, CP.iT, CP.iP))


class Recuperator:
    def __init__(self, core=Core(), *, flow_kg_s=1., gas=None, transport_fn=None):
        core.validate()
        if not math.isfinite(flow_kg_s) or flow_kg_s <= 0:
            raise ValueError('Positive flow required on each side')
        self.core = core
        self.flow = flow_kg_s
        self.gas = gas or Neon()
        self.transport = transport_fn or transport
        c = core
        self.free_area = flow_kg_s/c.mass_flux_kg_m2_s
        # Homogenized large stack; two alternating fluid layers per unit cell.
        self.channels = self.free_area/(c.width_m*c.height_m)
        self.cross_area = self.channels*2*(c.width_m+c.fin_m)*(c.height_m+c.plate_m)
        self.metal_area = self.cross_area-2*self.free_area
        self.Dh = 2*c.width_m*c.height_m/(c.width_m+c.height_m)
        self.Nu, self.fRe = rectangular_limits(min(c.width_m,c.height_m)/max(c.width_m,c.height_m))
        self.base_per_m = self.channels*2*c.width_m
        self.fin_per_m = self.channels*2*c.height_m
        self.kA = c.metal_k_W_m_K*self.metal_area*c.axial_conduction_factor

    def local(self, P, T):
        c = self.core
        s = self.gas(P,T)
        mu,k = self.transport(T,c.mu_factor,c.gas_k_factor)
        h = self.Nu*k/self.Dh
        z = math.sqrt(2*h/(c.metal_k_W_m_K*c.fin_m))*c.height_m/2
        eta = math.tanh(z)/z
        side_G = 1/(1/(h*(self.base_per_m+eta*self.fin_per_m))
                    +c.plate_m/(2*c.metal_k_W_m_K*self.base_per_m))
        G = c.mass_flux_kg_m2_s
        Re = G*self.Dh/mu
        # Validity is reported on the converged profile, not imposed on Newton
        # probes. The screen rejects Re>=2000 rather than switching correlations.
        friction = (self.fRe/Re)/self.Dh*G*G/(2*s['rho'])
        return dict(**s,mu=float(mu),k=float(k),film=h,fin_eta=eta,conductance=side_G,
                    friction=friction,Re=Re,Pr=s['cp']*mu/k,Ma=G/(s['rho']*s['a']),
                    Kn=mu/P*math.sqrt(math.pi*411.999/2*T)/self.Dh)

    def derivatives(self, s, heat_per_m, friction_sign):
        """Steady total-enthalpy and momentum equations, including kinetic energy.

        heat_per_m is d(m*(h+u²/2))/dx. For the cold counterflow this is
        minus its locally absorbed heat. friction_sign=-1 hot, +1 cold.
        """
        G2 = self.core.mass_flux_kg_m2_s**2
        rho = s['rho']
        eT = s['cp']-G2*s['rhoT']/rho**3
        eP = s['hP']-G2*s['rhoP']/rho**3
        mT = -G2*s['rhoT']/rho**2
        mP = 1-G2*s['rhoP']/rho**2
        determinant = eT*mP-eP*mT
        if determinant <= 0:
            raise ValueError('Choked or nonphysical component state')
        E = heat_per_m/self.flow
        F = friction_sign*s['friction']
        return (E*mP-eP*F)/determinant, (eT*F-mT*E)/determinant

    def solve(self, length_m, *, hot_K=400., cold_K=92., hot_Pa=1.0395e6,
              cold_Pa=.729e6, tolerance=2e-5, samples=201):
        if not 0 < length_m <= 40 or not 70 <= cold_K < hot_K <= 500:
            raise ValueError('Invalid recuperator length or thermal boundary')
        if not 1e5 < min(hot_Pa,cold_Pa) <= max(hot_Pa,cold_Pa) < 1.5e6:
            raise ValueError('Unsupported boundary pressure')
        if tolerance <= 0 or samples < 3:
            raise ValueError('Invalid BVP accuracy input')
        L = length_m
        axial = self.kA > 0
        temperature_scale = hot_K
        pressure_scale = 1e6
        qscale = self.flow*1000*(hot_K-cold_K)

        def fun(x, y):
            out = np.zeros_like(y)
            for j in range(len(x)):
                Th,Tc = y[:2,j]*temperature_scale
                Ph,Pc = y[2:4,j]*pressure_scale
                sh,sc = self.local(Ph,Th),self.local(Pc,Tc)
                gh,gc = sh['conductance'],sc['conductance']
                Tw = y[4,j]*temperature_scale if axial else (gh*Th+gc*Tc)/(gh+gc)
                qh,qc = gh*(Th-Tw),gc*(Tw-Tc)
                dh,dph = self.derivatives(sh,-qh,-1)
                dc,dpc = self.derivatives(sc,-qc,1)
                out[:4,j] = [dh/temperature_scale,dc/temperature_scale,
                              dph/pressure_scale,dpc/pressure_scale]
                if axial:
                    out[4,j] = -y[5,j]*qscale/(self.kA*temperature_scale)
                    out[5,j] = (qh-qc)/qscale
            return out

        def bc(a,b):
            r = [a[0]-hot_K/temperature_scale,b[1]-cold_K/temperature_scale,
                 a[2]-hot_Pa/pressure_scale,b[3]-cold_Pa/pressure_scale]
            if axial: r += [a[5],b[5]]
            return np.array(r)

        x = np.linspace(0,L,65)
        approach = .05*(hot_K-cold_K)
        Th = hot_K-(hot_K-cold_K-approach)*x/L
        Tc = Th-approach
        y = [Th/temperature_scale,Tc/temperature_scale,
             (hot_Pa-1000*x/L)/pressure_scale,
             (cold_Pa-1000*(1-x/L))/pressure_scale]
        if axial:
            y.extend([(Th+Tc)/(2*temperature_scale),np.zeros_like(x)])
        sol = solve_bvp(fun,bc,x,np.array(y),tol=tolerance,max_nodes=4000)
        if not sol.success:
            raise RuntimeError(f'Recuperator BVP failed: {sol.message}')
        x = np.linspace(0,L,samples)
        y = sol.sol(x)
        Th,Tc = y[:2]*temperature_scale
        Ph,Pc = y[2:4]*pressure_scale
        hot = [self.local(p,t) for p,t in zip(Ph,Th)]
        cold = [self.local(p,t) for p,t in zip(Pc,Tc)]
        gh = np.array([s['conductance'] for s in hot])
        gc = np.array([s['conductance'] for s in cold])
        Tw = y[4]*temperature_scale if axial else (gh*Th+gc*Tc)/(gh+gc)
        energy = lambda s: s['h']+.5*(self.core.mass_flux_kg_m2_s/s['rho'])**2
        qhot = self.flow*(energy(hot[0])-energy(hot[-1]))
        qcold = self.flow*(energy(cold[0])-energy(cold[-1]))
        qmax = self.flow*min(hot[0]['h']-self.gas(hot_Pa,cold_K)['h'],
                              self.gas(cold_Pa,hot_K)['h']-cold[-1]['h'])
        all_states = hot+cold
        density_integral = simpson(np.array([a['rho']+b['rho'] for a,b in zip(hot,cold)]),x=x)
        drops = [float(Ph[0]-Ph[-1]),float(Pc[-1]-Pc[0])]
        valid = max(s['Re'] for s in all_states) < 2000 and max(s['Ma'] for s in all_states) < .1 and max(s['Kn'] for s in all_states) < .001
        result = dict(length_m=L,flow_kg_s_each_side=self.flow,core=asdict(self.core),
            hot_in_K=hot_K,cold_in_K=cold_K,hot_in_Pa=hot_Pa,cold_in_Pa=cold_Pa,
            hot_out_K=float(Th[-1]),cold_out_K=float(Tc[0]),
            heat_W=qhot,cold_heat_W=qcold,energy_residual_W=qhot-qcold,
            effectiveness=qhot/qmax,pressure_drops_Pa=drops,
            cross_section_m2=self.cross_area,free_area_m2_each_side=self.free_area,
            metal_m3=self.metal_area*L,core_m3=self.cross_area*L,
            core_metal_kg=self.metal_area*L*self.core.metal_density_kg_m3,
            neon_inventory_kg=float(self.free_area*density_integral),
            local_UA_W_K=float(simpson(gh*gc/(gh+gc),x=x)),
            axial_W_max=float(max(abs(y[5]*qscale))) if axial else 0.,
            min_local_pinch_K=float(min(Th-Tc)),
            Re_range=[min(s['Re'] for s in all_states),max(s['Re'] for s in all_states)],
            Ma_max=max(s['Ma'] for s in all_states),Kn_max=max(s['Kn'] for s in all_states),
            fin_efficiency_min=min(s['fin_eta'] for s in all_states),
            domain_pass=bool(valid),loss_budget_pass=bool(max(drops)<=10500),
            BVP_nodes=len(sol.x),BVP_max_residual=float(max(sol.rms_residuals)),
            x_m=x.tolist(),hot_K=Th.tolist(),cold_K=Tc.tolist(),wall_K=Tw.tolist(),
            hot_Pa=Ph.tolist(),cold_Pa=Pc.tolist())
        if abs(qhot-qcold) > max(1e-3,1e-5*qhot):
            raise RuntimeError('Recuperator failed total-energy conservation')
        return result

    def size(self, target_effectiveness=.98, **kwargs):
        if not 0 < target_effectiveness < 1:
            raise ValueError('Finite target effectiveness required')
        cache = {}
        def f(L):
            r = self.solve(L,**kwargs)
            cache[L] = r
            return r['effectiveness']-target_effectiveness
        lo,hi = .02,.25
        f(lo)
        while f(hi) < 0:
            lo,hi = hi,hi*2
            if hi>40:
                raise ValueError('Target not bracketed within 40 m per core')
        root = brentq(f,lo,hi,xtol=1e-7,rtol=1e-8)
        return cache[root] if root in cache else self.solve(root,**kwargs)
