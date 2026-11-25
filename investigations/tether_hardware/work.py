"""Separate point-payload winch work from orbital control work.

The source is the controlled-platform kinematic family. These quantities do not
include newly sized cable/counterweight motion, finite actuator scheduling or a
free-recoiling mother. They must not be presented as a complete v2.0 budget.
"""
import math
from atmo_scoops.orbit import MU,R_EARTH


def phases(family):
    if not family['controlled_platform']:raise ValueError('Controlled circular family required')
    rm=R_EARTH+family['mother_altitude_km']*1000
    rl=R_EARTH+family['release_altitude_km']*1000;rc=R_EARTH+family['capture_altitude_km']*1000
    w=math.sqrt(MU/rm**3);m=family['inputs']['dry_kg']+family['inputs']['initial_inventory_kg'];mf=family['trajectory']['final_mass_kg']
    hs=(m*w*(rl**2-rm**2),m*rl*family['release_delta_v_m_s'],mf*w*(rm**2-rc**2))
    es=(family['lowering_energy_J'],family['release_kick_energy_J'],family['retrieval_energy_J'])
    rows=[dict(phase=n,energy_change_J=e,angular_momentum_change_kg_m2_s=h,orbital_control_work_J=w*h,mechanical_work_J=e-w*h) for n,e,h in zip(('lower','release','retrieve'),es,hs)]
    positive=sum(max(0,r['mechanical_work_J']) for r in rows);negative=sum(max(0,-r['mechanical_work_J']) for r in rows)
    # Positive work motor efficiency and negative-work recovery are explicit.
    electrical=[dict(motoring_efficiency=eta,regeneration_efficiency=regen,
                     electrical_work_J=positive/eta-negative*regen,
                     rejected_heat_J=positive*(1/eta-1)+negative*(1-regen)) for eta,regen in ((1.,1.),(.95,.9),(.9,.5),(.9,0.))]
    return dict(family=family['ratio'],phases=rows,positive_mechanical_J=positive,recoverable_mechanical_J=negative,
                net_mechanical_J=positive-negative,orbital_restore_impulse_Ns=family['net_control_angular_momentum_kg_m2_s']/rm,
                actuator_electrical_cases=electrical,scope='Point-payload controlled-family ledger only; no tether/counterweight kinetic or gravitational changes, actuator rating, schedule or new payoff')
