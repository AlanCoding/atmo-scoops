"""Installed head/displacement trade against a prescribed flow history.

This is a necessary capacity screen at full rotor speed, not a forward cycle,
surge map, efficiency calibration or proposed physical operating schedule.
"""
import math
import numpy as np
from atmo_scoops.compressor import bank_mass


def required_displacement(volume_flow, work, head):
    q, w = np.broadcast_arrays(np.asarray(volume_flow, float), np.asarray(work, float))
    if head <= 0 or np.any(q < 0) or np.any(w < 0):
        raise ValueError('Nonnegative demand and positive head required')
    active = q > 0
    if np.any(w[active] >= head):
        return math.inf
    if not np.any(active):
        return 0.
    return float(np.max(q[active] / (1 - (w[active] / head)**2)))


def candidates(q, work, power, spec, inlet, frontal_area, max_rows=150, packing=.8):
    """Enumerate physical integer row counts, retaining infeasible footprints."""
    row_head = spec.loading_coefficient * (spec.tip_speed_m_s * (1 + spec.hub_tip_ratio) / 2)**2
    result = []
    for rows in range(1, max_rows + 1):
        head = rows * row_head
        S = required_displacement(q, work, head)
        if not np.isfinite(S) or S <= 0:
            continue
        # A tiny downward roundoff guard avoids a spurious extra geometric row.
        b = bank_mass(S, np.nextafter(head, 0.), power, spec, inlet)
        assert b['rows'] == rows
        outer = b['annulus_m2'] / (1 - spec.hub_tip_ratio**2)
        occupied = outer / packing
        result.append(dict(rows=rows, head_J_kg=head, suction_m3_s=S,
                           bank=b, occupied_face_m2=occupied,
                           fits_front=occupied <= frontal_area))
    return result
