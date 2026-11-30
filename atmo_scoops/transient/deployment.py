"""Point-spacecraft solar deployment: translate clear, then expose the square."""
import math
import numpy as np


def solar_timing(area_m2, speed_m_s, clearance_lengths=1.):
    if min(area_m2, speed_m_s) <= 0 or clearance_lengths < 0:
        raise ValueError('Positive area/speed and nonnegative clearance required')
    sweep = math.sqrt(area_m2) / speed_m_s
    return dict(clearance_s=clearance_lengths * sweep,
                exposure_s=sweep, total_s=(1 + clearance_lengths) * sweep)


def solar_fraction(time_from_safe_s, area_m2, speed_m_s, clearance_lengths=1.):
    timing = solar_timing(area_m2, speed_m_s, clearance_lengths)
    return np.clip((np.asarray(time_from_safe_s) - timing['clearance_s']) / timing['exposure_s'], 0., 1.)
