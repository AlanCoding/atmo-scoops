"""Conditional finite-capacity cylindrical wall and attached laminar boundary.

This is the existing frozen-air/reference-enthalpy screen, now evaluated at the
actual wall temperature. No reacting leading edge, transition or rarefied-flow
qualification is implied. External emission and inward conduction are distinct.
"""
import math
import numpy as np
from .drag import air_viscosity
from .thermo import properties, Y

SIGMA = 5.670374419e-8


class LaminarWall:
    def __init__(self, diameter, length, mass, cp, emissivity, conductance_per_area):
        if min(diameter, length, mass, cp) <= 0 or not 0 <= emissivity <= 1 or conductance_per_area < 0:
            raise ValueError('Invalid wall geometry, capacity or thermal connection')
        self.area = math.pi * diameter * length
        self.length = length
        self.capacity = mass * cp
        self.emissivity = emissivity
        self.UA = self.area * conductance_per_area
        self.th = properties()
        self.h = Y @ self.th.h

    def boundary(self, rho, speed, ambient, wall):
        if rho < 0 or speed < 0 or min(ambient, wall) < self.th.T[0] or max(ambient, wall) > self.th.T[-1]:
            raise ValueError('Wall boundary outside declared frozen-air domain')
        if rho == 0 or speed == 0:
            return dict(force_N=0.,heat_W=0.,reference_K=float(ambient))
        he = float(np.interp(ambient, self.th.T, self.h))
        hw = float(np.interp(wall, self.th.T, self.h))
        haw = he + math.sqrt(.72) * speed**2 / 2
        href = .28*he + .5*hw + .22*haw
        if href > self.h[-1]:
            raise ValueError('Wall reference enthalpy outside caloric table')
        reference = float(np.interp(href, self.h, self.th.T))
        cf = 1.328 * math.sqrt(ambient*float(air_viscosity(reference))/(reference*rho*speed*self.length))
        force = cf * .5*rho*speed**2 * self.area
        heat = cf/(2*.72**(2/3))*rho*speed*(haw-hw)*self.area
        return dict(force_N=force, heat_W=heat, reference_K=reference)

    def rates(self, wall, buffer, external_heat, absorbed_W_m2):
        emission = self.area*self.emissivity*SIGMA*wall**4
        inward = self.UA*(wall-buffer)
        absorbed = self.area*absorbed_W_m2
        return dict(wall_W=external_heat+absorbed-emission-inward,
                    buffer_W=inward, emission_W=emission, absorbed_W=absorbed)
