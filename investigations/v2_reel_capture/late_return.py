"""Late paired encounters, not a solved push/reel/service cycle.

Optimize two mother velocity components at a coincident-position encounter.
Backward Kepler propagation establishes the required release state. The
collector retains the prescribed v1 drag pulse and a stated mass proxy.
No velocity matching impulse is applied to either vehicle.
"""
import hashlib
import json
from pathlib import Path

import numpy as np
from scipy.optimize import brentq, minimize

from .model import (ReleaseStudy, MU, R_EARTH, cross2, gravity,
                    propagate_mother)

HERE = Path(__file__).resolve().parent


def perigee_radius(state):
    r, v = state[:2], state[2:]
    h = cross2(r, v)
    ev = ((v @ v - MU / np.linalg.norm(r)) * r - (r @ v) * v) / MU
    return h * h / MU / (1 + np.linalg.norm(ev))


def departure(study, encounter_state, time, *, tight=False):
    mother = propagate_mother(encounter_state, time, study.release_s, tight=tight)
    initial = mother.y[:, -1]
    dr = initial[:2] - study.base[:2]
    dv = initial[2:] - study.base[2:]
    length = np.linalg.norm(dr)
    u = dr / length
    return dict(length_km=float(length / 1000),
                angle_ahead_of_outward_radial_deg=float(np.degrees(np.arctan2(
                    u @ study.tangent, u @ study.radial))),
                reel_in_m_s=float(-u @ dv),
                transverse_relative_m_s=float(cross2(u, dv)),
                total_relative_m_s=float(np.linalg.norm(dv)),
                spin_deg_min=float(np.degrees(cross2(u, dv) / length) * 60),
                mother_state=initial.tolist(),
                collector_state=study.base.tolist())


def target(study, time, floor_km=200., length_cap_km=None):
    collector = study.collector.sol(time)
    er = collector[:2] / np.linalg.norm(collector[:2])
    et = np.array([-er[1], er[0]])

    def state(x):
        return collector + np.r_[np.zeros(2), x[0] * er + x[1] * et]

    def constraints(x):
        mother = state(x)
        values = [(perigee_radius(mother) - R_EARTH) / 1000 - floor_km]
        if length_cap_km is not None:
            values.append(length_cap_km - departure(study, mother, time)["length_km"])
        return np.array(values)

    fit = minimize(lambda x: x @ x / 1000, [0., 40.], method="SLSQP",
                   bounds=[(-300., 300.), (-300., 300.)],
                   constraints={"type": "ineq", "fun": constraints},
                   options={"ftol": 1e-10, "maxiter": 70})
    if not fit.success or min(constraints(fit.x)) < -1e-5:
        return dict(encounter_min=float(time / 60), length_cap_km=length_cap_km,
                    feasible=False, optimizer_message=str(fit.message),
                    constraint_residuals_km=constraints(fit.x).tolist())
    mother = state(fit.x)
    d = departure(study, mother, time)
    tight = departure(study, mother, time, tight=True)
    forward = propagate_mother(np.array(d["mother_state"]), study.release_s,
                               time, tight=True)
    close_error = np.linalg.norm(forward.y[:2, -1] - collector[:2])
    states = forward.y
    energy = np.sum(states[2:] ** 2, axis=0) / 2 - MU / np.linalg.norm(states[:2], axis=0)
    angular = states[0] * states[3] - states[1] * states[2]
    return dict(feasible=True, encounter_min=float(time / 60), floor_km=floor_km,
                length_cap_km=length_cap_km,
                encounter_altitude_km=float((np.linalg.norm(collector[:2]) - R_EARTH) / 1000),
                capture_speed_m_s=float(np.linalg.norm(fit.x)),
                encounter_radial_delta_v_m_s=float(fit.x[0]),
                encounter_tangential_delta_v_m_s=float(fit.x[1]),
                mother_perigee_km=float((perigee_radius(mother) - R_EARTH) / 1000),
                mother_encounter_state=mother.tolist(),
                collector_encounter_state=collector.tolist(), departure=d,
                optimizer=dict(success=bool(fit.success), iterations=int(fit.nit)),
                checks=dict(forward_position_error_m=float(close_error),
                            tight_release_shift_m=float(np.linalg.norm(
                                np.array(d["mother_state"])[:2] - np.array(tight["mother_state"])[:2])),
                            energy_relative_error=float(np.ptp(energy) / abs(energy[0])),
                            angular_momentum_relative_error=float(np.ptp(angular) / abs(angular[0]))))


def lasso(study, time, floor_km=200.):
    """Equal inertial velocities at radially separated, simultaneous apogees."""
    c = study.collector.sol(time)
    rc = np.linalg.norm(c[:2])
    er = c[:2] / rc
    def state(r):
        return np.r_[r * er, c[2:]]
    rm = brentq(lambda r: perigee_radius(state(r)) - R_EARTH - floor_km * 1000,
                rc, rc + 1e6)
    m = state(rm)
    return dict(encounter_min=float(time / 60), separation_km=float((rm - rc) / 1000),
                relative_speed_m_s=0., mother_perigee_km=floor_km,
                initial_relative_gravity_m_s2=float(np.linalg.norm(gravity(m[:2]) - gravity(c[:2]))),
                departure=departure(study, m, time),
                qualification="Instantaneous rest at finite separation, not stationkeeping or docking")


def pusher_screen(case, service_s=600.):
    """Passive separation sensitivity after service on the mother's orbit.

    This omits the subsequent pull. It tests whether a tiny initial push alone
    creates the required release distance, not whether it creates its velocity.
    """
    t = case["encounter_min"] * 60
    m = np.array(case["mother_encounter_state"])
    back = propagate_mother(m, t, -5000.)
    apo = brentq(lambda s: back.sol(s)[:2] @ back.sol(s)[2:], -4000., -2000.)
    start, end = apo + service_s, -600.
    base = back.sol(start)
    unperturbed = propagate_mother(base, start, end).y[:, -1]
    columns = []
    for j in range(2):
        p = base.copy(); p[2 + j] += .1
        q = base.copy(); q[2 + j] -= .1
        columns.append((propagate_mother(p, start, end).y[:2, -1] -
                        propagate_mother(q, start, end).y[:2, -1]) / .2)
    _, singular, vh = np.linalg.svd(np.array(columns).T)
    direction = vh[0]
    trials = []
    for speed in [1., 5., 10.]:
        p = base.copy(); p[2:] += speed * direction
        final = propagate_mother(p, start, end).y[:, -1]
        trials.append(dict(push_m_s=speed, separation_km=float(
            np.linalg.norm(final[:2] - unperturbed[:2]) / 1000)))
    return dict(service_min=service_s / 60, drift_min=(end - start) / 60,
                largest_position_gain_s=float(singular[0]), trials=trials,
                linear_push_for_release_distance_m_s=case["departure"]["length_km"] * 1000 / singular[0],
                qualification="Optimistic instantaneous relative push, best direction for distance only; "
                "passive drift, no tension, no mother thrust or finite pusher stroke; "
                "not the desired complete release state")


def calculate():
    study = ReleaseStudy(release_s=-600.)
    study.mass = 1e6  # Prior collector-only proxy; not a new swappable-module design mass.
    apogee = brentq(lambda t: study.collector.sol(t)[:2] @ study.collector.sol(t)[2:],
                    2000., 3700.)
    cases = [target(study, t, length_cap_km=cap)
             for t in (1800., 2400., apogee) for cap in (None, 260., 150.)]
    tight_c = study.collector_path(tight=True)
    check = max(float(np.linalg.norm(tight_c.sol(z["encounter_min"] * 60)[:2] -
                                     study.collector.sol(z["encounter_min"] * 60)[:2]))
                for z in cases)
    return dict(scope="Late free-flight endpoint families, not a repeatable tether maneuver",
                provenance=study.provenance(), script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
                assumptions=dict(collector_mass_kg=study.mass, mother_thrust_on_free_arc=False,
                                 release_min=-10., mother_perigee_floor_km=200.,
                                 service_allowance_min=10., connected_cycle_solved=False,
                                 capture_position="Coincidence target only; physical engagement must precede it"),
                collector_apogee_min=apogee / 60,
                collector_tight_position_shift_m=check, cases=cases,
                pusher_screen=pusher_screen(next(z for z in cases if z["feasible"] and
                                                z["length_cap_km"] == 260. and z["encounter_min"] > 45)),
                lasso=lasso(study, apogee))


if __name__ == "__main__":
    result = calculate()
    (HERE / "late_return_results.json").write_text(json.dumps(result, indent=2) + "\n")
    for c in result["cases"]:
        if not c["feasible"]:
            print("No accepted target:", c)
            continue
        d = c["departure"]
        print(f"{c['encounter_min']:.2f} min, cap={c['length_cap_km']}: "
              f"catch {c['capture_speed_m_s']:.2f} m/s, release {d['length_km']:.2f} km, "
              f"reel {d['reel_in_m_s']:.2f}, transverse {d['transverse_relative_m_s']:.2f} m/s")
    print("lasso", result["lasso"])
