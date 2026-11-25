"""Offline conduction scales; no change to the cycle or optimizer.
Run from repo root: .venv/bin/python investigations/front_rack_tip/screen.py
"""
import json
import math
import sys
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from atmo_scoops.chambers.materials import material
from atmo_scoops.transient.io import read_result

SOURCE = 'results/transient/reduced_optimization/dynamic_skin_closed/replay.json.gz'

def calculate():
    r = read_result(SOURCE)
    g = r['hardware']['geometry'][0]
    m = material('sic')
    peak = float(np.max(np.asarray(r['history']['rack_K'])[:, 0]))
    cp = m.cp(peak)
    alpha = m.conductivity / (m.density * cp)
    # Semi-infinite solid, constant normal edge heat flux, no lateral exchange:
    # Delta T_surface = 2 q sqrt(alpha*t)/(k sqrt(pi)).
    cases = []
    for duration in (60., 120., 180.):
        penetration = math.sqrt(alpha * duration)
        q = (m.limit_K - peak)*m.conductivity*math.sqrt(math.pi)/(2*penetration)
        cases.append(dict(duration_s=duration, diffusion_length_m=penetration,
                          flux_to_study_cap_W_m2=q))
    return dict(source=SOURCE, rack_mass_kg=g['mass_kg'], bulk_peak_K=peak,
                study_cap_K=m.limit_K, cp_J_kg_K=cp, conductivity_W_m_K=m.conductivity,
                diffusivity_m2_s=alpha, thickness_m=g['thickness_m'],
                gap_m=g['gap_m'], row_length_m=g['rack_depth_m']/g['row_count'],
                row_count=g['row_count'], projected_first_row_edge_m2=g['frontal_m2']*(1-g['porosity']),
                half_thickness_diffusion_s=(g['thickness_m']/2)**2/alpha,
                row_length_diffusion_s=(g['rack_depth_m']/g['row_count'])**2/alpha,
                constant_flux_sensitivity=cases)

if __name__ == '__main__':
    result = calculate()
    destination = Path(__file__).with_name('screen.json')
    destination.write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))
