"""Planar v2 release/encounter targeting; separate from the scoop optimizer.

The collector endpoint starts on the named reference orbit. Mother velocity is
shot to an offset closest pass. Initial center-of-mass orbit is therefore an
output of the chosen endpoint states, not a conserved input across candidates.
No pre-release maneuver, connected tether, mother drag, or capture is simulated.
"""
from dataclasses import dataclass
from functools import cached_property
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq, minimize_scalar, root

from atmo_scoops.atmosphere import make_profile
from atmo_scoops.encounter import orbit_state
from atmo_scoops.orbit import MU, OMEGA, R_EARTH, Orbit
from atmo_scoops.transient.drag import air_viscosity, flat_plate_laminar
from atmo_scoops.transient.thermo import Y, properties

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / 'investigations/ammonia_fins/cycles/orbit_tight10.json'


def cross2(a, b):
    return a[0] * b[1] - a[1] * b[0]


def gravity(position):
    return -MU * position / np.linalg.norm(position) ** 3


def kepler_state(orbit, time):
    mean = 2 * np.pi * time / orbit.period
    E = mean
    for _ in range(12):
        E -= (E - orbit.e * np.sin(E) - mean) / (1 - orbit.e * np.cos(E))
    n = 2 * np.pi / orbit.period
    den = 1 - orbit.e * np.cos(E)
    return np.array([orbit.a * (np.cos(E) - orbit.e),
                     orbit.a * np.sqrt(1 - orbit.e**2) * np.sin(E),
                     -orbit.a * n * np.sin(E) / den,
                     orbit.a * n * np.sqrt(1 - orbit.e**2) * np.cos(E) / den])


def reference_drag(config, *, half_window_s=1200.):
    """Prescribed pulse; independently reconcile duplicated Cf algebra below."""
    d, c = config['design'], config['capabilities']
    orbit = Orbit(d['perigee_km'], d['apogee_km'])
    t = np.linspace(-half_window_s, half_window_s, int(np.ceil(20*half_window_s))+1)
    state = orbit_state(orbit, t, make_profile())
    rho, speed, temperature = (state[k] for k in
        ('density_kg_m3', 'speed_m_s', 'temperature_K'))
    diameter = d['bore_m'] + 2 * d['clearance_m']
    length = diameter * d['length_diameter']
    p = properties()
    enthalpy = Y @ p.h
    he = np.interp(temperature, p.T, enthalpy)
    hw = np.interp(c['skin_wall_K'], p.T, enthalpy)
    ts = np.interp(.28 * he + .5 * hw + .22 * (he + np.sqrt(.72)*speed**2/2), enthalpy, p.T)
    tt = np.interp(.28 * he + .5 * hw + .22 * (he + .72**(1/3)*speed**2/2), enthalpy, p.T)
    mu = air_viscosity(temperature)
    mus, mut = air_viscosity(ts), air_viscosity(tt)
    re = rho * speed * length / mu
    lam = 1.328 * np.sqrt(temperature / ts * mus / mu / re)
    turb = temperature / tt * .074 / (re * temperature / tt * mu / mut)**.2
    crossover = np.minimum(1., (lam / 2 / (.8*turb))**(1/.3))
    cf = lam * np.sqrt(crossover) + turb * (1-crossover**.8)
    skin = .5 * rho * speed**2 * np.pi * diameter * length * c['skin_area_multiplier'] * cf
    check = flat_plate_laminar(t, rho, speed, temperature, diameter, length,
        c['skin_wall_K'], c['skin_area_multiplier'], turbulent_envelope=True)
    if not np.isclose(np.trapezoid(skin, t), check['impulse_Ns'], rtol=1e-12):
        raise ValueError('Skin force history no longer agrees with primary equations')
    force = np.pi * d['bore_m']**2 / 4 * rho * speed**2 + skin
    return t, force


def propagate_mother(y0, start, end, *, tight=False):
    sol = solve_ivp(lambda t, y: np.r_[y[2:], gravity(y[:2])], [start, end], y0,
        method='DOP853', rtol=2e-12 if tight else 1e-10,
        atol=1e-8 if tight else 1e-6, max_step=5 if tight else 60,
        dense_output=True)
    if not sol.success:
        raise RuntimeError(sol.message)
    return sol


def minimum_altitude(sol, start, end):
    """Check endpoints and every bracketed radial-velocity zero in the interval."""
    times = np.linspace(start, end, 301)
    def radial(time):
        y = sol.sol(time)
        return float(y[:2] @ y[2:] / np.linalg.norm(y[:2]))
    candidates = [start, end]
    rv = [radial(t) for t in times]
    for a, b, va, vb in zip(times[:-1], times[1:], rv[:-1], rv[1:]):
        if va * vb < 0:
            candidates.append(brentq(radial, a, b, xtol=1e-9))
    altitude = lambda t: (np.linalg.norm(sol.sol(t)[:2]) - R_EARTH) / 1000
    time = min(candidates, key=altitude)
    return float(altitude(time)), float(time)


@dataclass
class ReleaseStudy:
    release_s: float = -300.
    source: Path = SOURCE

    def __post_init__(self):
        self.reference = json.loads(self.source.read_text())
        d = self.reference['inputs']['design']
        self.orbit = Orbit(d['perigee_km'], d['apogee_km'])
        self.mass = self.reference['dry_kg']
        self.base = kepler_state(self.orbit, self.release_s)
        self.radial = self.base[:2] / np.linalg.norm(self.base[:2])
        self.tangent = np.array([-self.radial[1], self.radial[0]])
        self.omega = cross2(self.base[:2], self.base[2:]) / (self.base[:2] @ self.base[:2])
        self.force_t, self.force = reference_drag(self.reference['inputs'])

    def collector_path(self, *, tight=False):
        def rhs(t, y):
            r, v = y[:2], y[2:]
            relative = v - OMEGA * np.array([-r[1], r[0]])
            # Retain the prior short-study pulse interpolation convention;
            # negligible endpoint force outside +/-1200s is reported separately.
            drag = np.interp(t, self.force_t, self.force) / self.mass
            return np.r_[v, gravity(r) - drag * relative / np.linalg.norm(relative)]
        sol = solve_ivp(rhs, [self.release_s, 4200], self.base, method='DOP853',
            rtol=5e-13 if tight else 2e-12, atol=1e-8 if tight else 1e-7,
            max_step=1 if tight else 5, dense_output=True)
        if not sol.success:
            raise RuntimeError(sol.message)
        return sol

    @cached_property
    def collector(self):
        return self.collector_path()

    def unit(self, angle_deg):
        angle = np.deg2rad(angle_deg)
        return np.cos(angle)*self.radial + np.sin(angle)*self.tangent

    def initial(self, length_m, angle_deg, spin_rad_s, length_rate_m_s=0.):
        u = self.unit(angle_deg)
        relative_v = length_rate_m_s*u + length_m*spin_rad_s*np.array([-u[1], u[0]])
        return self.base + np.r_[length_m*u, relative_v]

    def summarize(self, y0, length_m, angle_deg, encounter_s):
        mother = propagate_mother(y0, self.release_s, encounter_s)
        m, c = mother.y[:, -1], self.collector.sol(encounter_s)
        dv0 = y0[2:] - self.base[2:]
        u = self.unit(angle_deg)
        spin = cross2(u, dv0) / length_m
        height, time = minimum_altitude(mother, self.release_s, encounter_s)
        # T / reduced mass, assuming instantaneous constant reel rate (length_ddot=0).
        tension_per_reduced_mass = spin**2*length_m + u @ (gravity(y0[:2])-gravity(self.base[:2]))
        return dict(length_m=float(length_m), release_s=self.release_s,
            angle_deg=float(angle_deg), encounter_s=float(encounter_s),
            disconnected_s=float(encounter_s-self.release_s),
            reel_in_m_s=float(-dv0 @ u), spin_rad_s=float(spin),
            spin_deg_min=float(np.rad2deg(spin)*60),
            capture_speed_m_s=float(np.linalg.norm(m[2:]-c[2:])),
            miss_m=float(np.linalg.norm(m[:2]-c[:2])),
            mother_min_altitude_km=height, mother_min_time_s=time,
            collector_encounter_altitude_km=float((np.linalg.norm(c[:2])-R_EARTH)/1000),
            mother_release_altitude_km=float((np.linalg.norm(y0[:2])-R_EARTH)/1000),
            initial_outward_km=float(length_m*u @ self.radial/1000),
            initial_ahead_km=float(length_m*u @ self.tangent/1000),
            initial_relative_radial_m_s=float(dv0 @ self.radial),
            initial_relative_tangential_m_s=float(dv0 @ self.tangent),
            initial_state=y0.tolist(), collector_encounter_state=c.tolist(),
            mother_encounter_state=m.tolist(),
            tension_per_reduced_mass_m_s2=float(tension_per_reduced_mass))

    def shoot(self, length_m, angle_deg, encounter_s, miss_m=1000.):
        """Solve two initial velocity components for an offset closest pass.

        A positive miss lies 90deg counterclockwise from relative velocity in
        Earth-centered inertial coordinates. This also enforces dr.dot(dv)=0.
        Uses the low-energy short-transfer branch from a straight-closure seed.
        """
        if not self.release_s < encounter_s <= 4000 or length_m <= 0 or miss_m <= 0:
            raise ValueError('Invalid positive-length, finite-window encounter')
        u = self.unit(angle_deg)
        pos = self.base[:2]+length_m*u
        c = self.collector.sol(encounter_s)
        def initial(components):
            return np.r_[pos, self.base[2:]+components[0]*self.radial+components[1]*self.tangent]
        def residual(components):
            m = propagate_mother(initial(components), self.release_s, encounter_s).y[:, -1]
            dv = m[2:]-c[2:]
            normal = np.array([-dv[1], dv[0]]) / np.linalg.norm(dv)
            return (m[:2]-c[:2]-miss_m*normal)/1000
        angle = np.deg2rad(angle_deg)
        seed = -length_m*np.array([np.cos(angle), np.sin(angle)])/(encounter_s-self.release_s)
        fit = root(residual, seed, tol=1e-9)
        error = float(np.linalg.norm(residual(fit.x))*1000)
        if not fit.success or error > .01:
            raise RuntimeError(f'Encounter solve failed: {fit.message}; residual {error}m')
        result = self.summarize(initial(fit.x), length_m, angle_deg, encounter_s)
        result.update(target_miss_m=miss_m, targeting_residual_m=error,
            root_success=bool(fit.success), root_evaluations=int(fit.nfev))
        return result

    def verify(self, result, tight_collector=None):
        t = result['encounter_s']
        y0 = np.array(result['initial_state'])
        nominal = propagate_mother(y0, self.release_s, t+30)
        tight = propagate_mother(y0, self.release_s, t+30, tight=True)
        if tight_collector is None:
            tight_collector = self.collector_path(tight=True)
        distance = lambda time: float(np.linalg.norm(tight.sol(time)[:2]-tight_collector.sol(time)[:2]))
        minimum = minimize_scalar(distance, bounds=(t-20,t+20), method='bounded', options={'xatol':1e-7})
        yy = tight.sol(np.linspace(self.release_s,t,1001))
        energy = np.sum(yy[2:]**2,axis=0)/2-MU/np.linalg.norm(yy[:2],axis=0)
        momentum = yy[0]*yy[3]-yy[1]*yy[2]
        min_h, min_t = minimum_altitude(tight,self.release_s,t)
        result['checks'] = dict(closest_time_s=float(minimum.x),closest_distance_m=float(minimum.fun),
            nominal_to_tight_mother_shift_m=float(np.linalg.norm(tight.sol(t)[:2]-nominal.sol(t)[:2])),
            nominal_to_tight_collector_shift_m=float(np.linalg.norm(tight_collector.sol(t)[:2]-self.collector.sol(t)[:2])),
            tight_mother_min_altitude_km=min_h,tight_mother_min_time_s=min_t,
            mother_energy_fraction_error=float(np.ptp(energy)/abs(energy[0])),
            mother_angular_momentum_fraction_error=float(np.ptp(momentum)/abs(momentum[0])))
        return result

    def provenance(self):
        return dict(source=str(self.source.relative_to(ROOT)),
            source_sha256=hashlib.sha256(self.source.read_bytes()).hexdigest(),
            perigee_km=self.orbit.perigee_km,apogee_km=self.orbit.apogee_km,
            period_s=self.orbit.period,collector_mass_kg=self.mass,
            prescribed_drag_impulse_Ns=float(np.trapezoid(self.force,self.force_t)),
            force_endpoint_N=float(self.force[-1]),
            release_radial_angular_rate_deg_min=float(np.rad2deg(self.omega)*60))
