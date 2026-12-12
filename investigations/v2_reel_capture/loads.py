"""Ideal massless-line capture loads, separate from release targeting.

Starts with a taut 1 km line at the saved closest pass, then applies constant
tension. No engagement impulse, cable dynamics, drag, thrust or next-cycle fit.
"""
import json
from pathlib import Path

import numpy as np
from scipy.integrate import solve_ivp

from .model import gravity, MU, R_EARTH

G0 = 9.80665


def payout(collector, mother, mass, g_each, *, max_step=4., rtol=1e-10,
           mother_mass=None, return_solution=False):
    """End at first payout maximum or descending 200 km.

    Equal masses by default; g_each sets the collector load when unequal.
    State contains the two planar position/velocity states and reel work.
    Work is positive when energy is extracted from the orbital motion.
    """
    mother_mass = mass if mother_mass is None else mother_mass
    if min(mass,mother_mass,g_each)<=0:
        raise ValueError('Masses and acceleration must be positive')
    tension = mass * G0 * g_each
    y0 = np.r_[collector, mother, 0.]

    def rhs(t, y):
        dr = y[4:6] - y[:2]
        u = dr / np.linalg.norm(dr)
        rate = (y[6:8] - y[2:4]) @ u
        return np.r_[y[2:4], gravity(y[:2]) + tension / mass * u,
                     y[6:8], gravity(y[4:6]) - tension / mother_mass * u,
                     tension * rate]

    def stopped(t, y):
        if t < .1:  # Initial closest pass has zero radial separation rate.
            return 1.
        dr = y[4:6] - y[:2]
        return (y[6:8] - y[2:4]) @ dr / np.linalg.norm(dr)

    def altitude_floor(t, y):
        return min(np.linalg.norm(y[:2]), np.linalg.norm(y[4:6])) - R_EARTH - 200000

    stopped.direction = altitude_floor.direction = -1
    stopped.terminal = altitude_floor.terminal = True
    sol = solve_ivp(rhs, [0, 6000], y0, method='DOP853', rtol=rtol,
                    atol=1e-8, max_step=max_step, events=(stopped, altitude_floor),
                    dense_output=True)
    if not sol.success:
        raise RuntimeError(sol.message)
    if return_solution:
        return sol
    y = sol.sol(np.linspace(0, sol.t[-1], 2001))
    dr = y[4:6] - y[:2]
    dv = y[6:8] - y[2:4]
    length = np.linalg.norm(dr, axis=0)
    rate = np.sum(dr * dv, axis=0) / length
    energy = (mass * (.5 * np.sum(y[2:4]**2,axis=0)-MU/np.linalg.norm(y[:2],axis=0))
              + mother_mass * (.5 * np.sum(y[6:8]**2,axis=0)-MU/np.linalg.norm(y[4:6],axis=0)))
    angular = mass*(y[0]*y[3]-y[1]*y[2])+mother_mass*(y[4]*y[7]-y[5]*y[6])
    return dict(g_each=g_each, collector_g=g_each,mother_g=g_each*mass/mother_mass,tension_N=tension,
                payout_stopped=bool(len(sol.t_events[0])),
                altitude_floor_reached=bool(len(sol.t_events[1])),
                elapsed_min=sol.t[-1]/60, final_separation_km=length[-1]/1000,
                final_relative_speed_m_s=float(np.linalg.norm(dv[:, -1])),
                peak_payout_m_s=float(max(rate)),
                extracted_work_GJ=y[8, -1]/1e9,
                peak_reel_power_MW=tension*max(rate)/1e6,
                energy_plus_work_error_J=float(max(abs(energy+y[8]-energy[0]))),
                angular_momentum_relative_error=float(max(abs(angular/angular[0]-1))),
                work_length_error_J=float(max(abs(y[8]-tension*(length-length[0])))))


def main():
    folder = Path(__file__).resolve().parent
    source = json.loads((folder/'results.json').read_text())
    rows = []
    for case in source['cases'][:2]:
        for g in [.01, .03, .05]:
            row = payout(case['collector_encounter_state'], case['mother_encounter_state'],
                         source['provenance']['collector_mass_kg'], g)
            row['name'] = case['name']
            rows.append(row)
    result = dict(assumptions='Equal current-reference masses; ideal massless line; '
                  'constant tension; start taut at closest pass; no engagement shock, '
                  'drag or thrust; stop at payout maximum or descending 200 km.',
                  mass_each_kg=source['provenance']['collector_mass_kg'], cases=rows)
    (folder/'loads_results.json').write_text(json.dumps(result, indent=2)+'\n')


if __name__ == '__main__':
    main()
