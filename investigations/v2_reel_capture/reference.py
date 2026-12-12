"""Select the low-load 15-minute example and size a uniform Kevlar strength member.

This is an endpoint-load sizing screen, not a finite-mass tether trajectory.
Reproduces compact numbers and publication figures; stores no full trajectories.
"""
import hashlib
import json
from pathlib import Path

import numpy as np

from .loads import G0, payout
from .model import ReleaseStudy

HERE = Path(__file__).resolve().parent
KEVLAR_DENSITY = 1440.  # kg/m3, DuPont Kevlar 49 yarn
KEVLAR_STRENGTH = 3e9  # Pa, conditioned yarn, not resin-impregnated strand


def uniform_tether(tension_N, length_m, allowable_Pa, density=KEVLAR_DENSITY):
    """Solid-fiber-equivalent area/diameter; neither is a finished rope rating."""
    if min(tension_N, length_m, allowable_Pa, density) <= 0:
        raise ValueError('Tension, length, allowable stress and density must be positive')
    area = tension_N / allowable_Pa
    return dict(allowable_Pa=allowable_Pa, fiber_area_m2=area,
                fiber_equivalent_diameter_m=float(np.sqrt(4*area/np.pi)),
                fiber_linear_density_kg_m=density*area,
                fiber_volume_m3=area*length_m,
                fiber_mass_kg=density*area*length_m)


def calculate():
    source = json.loads((HERE/'results.json').read_text())
    mass = source['provenance']['collector_mass_kg']
    name = 'compact_prograde_15min'
    selected = next(c for c in source['cases'] if c['name'] == name)
    capture_g = .02  # Chosen load limit; not a fitted optimum.
    comparison = []
    for c in source['cases']:
        load = payout(c['collector_encounter_state'], c['mother_encounter_state'],
                      mass, capture_g)
        release_a = c['tension_per_reduced_mass_m_s2']/2
        rated_load = max(mass*release_a, load['tension_N'])
        sized = uniform_tether(rated_load, c['length_m'], KEVLAR_STRENGTH/4)
        comparison.append(dict(name=c['name'], release_length_km=c['length_m']/1000,
                               encounter_min=c['encounter_s']/60,
                               reel_in_m_s=c['reel_in_m_s'],
                               capture_speed_m_s=c['capture_speed_m_s'],
                               mother_min_altitude_km=c['mother_min_altitude_km'],
                               release_tether_g=release_a/G0,
                               release_tension_N=mass*release_a,
                               release_mechanical_power_W=mass*release_a*c['reel_in_m_s'],
                               sizing_tension_N=rated_load, payout=load, tether=sized))
    chosen = next(c for c in comparison if c['name'] == name)
    study = ReleaseStudy()
    i = int(np.argmax(study.force))
    peak_drag = float(study.force[i])
    drag = dict(peak_force_N=peak_drag, peak_time_s=float(study.force_t[i]),
                peak_acceleration_m_s2=peak_drag/mass, peak_acceleration_g=peak_drag/mass/G0,
                impulse_Ns=float(np.trapezoid(study.force, study.force_t)),
                scalar_delta_v_m_s=float(np.trapezoid(study.force, study.force_t)/mass),
                release_to_peak_drag_ratio=chosen['release_tether_g']/(peak_drag/mass/G0),
                capture_to_peak_drag_ratio=capture_g/(peak_drag/mass/G0))
    strengths = [uniform_tether(chosen['sizing_tension_N'], selected['length_m'], s)
                 for s in [KEVLAR_STRENGTH, 1e9, .75e9, .5e9]]
    for row in strengths:
        row['fraction_one_craft_mass'] = row['fiber_mass_kg']/mass
        row['fraction_both_craft_mass'] = row['fiber_mass_kg']/(2*mass)
    core = chosen['tether']
    return dict(selected_case=name, spacecraft_mass_each_kg=mass,
                basis='Equal v1.0.2 dry-mass proxies, not sized v2 craft; '
                'uniform total line length, counted once across the two craft; '
                'fiber-only mass not added to trajectory.',
                kevlar=dict(density_kg_m3=KEVLAR_DENSITY, yarn_strength_Pa=KEVLAR_STRENGTH,
                            reference_design_factor=4, assumed_rope_fiber_packing_fraction=.65),
                source_sha256=hashlib.sha256((HERE/'results.json').read_bytes()).hexdigest(),
                selected=selected, comparison=comparison, drag=drag, strength_sensitivity=strengths,
                illustrative_rope_diameter_m=core['fiber_equivalent_diameter_m']/np.sqrt(.65),
                reel_mass_flux_kg_s=core['fiber_linear_density_kg_m']*selected['reel_in_m_s'],
                reel_momentum_flux_N=core['fiber_linear_density_kg_m']*selected['reel_in_m_s']**2,
                capture_g=capture_g)


def draw(r):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'svg.fonttype':'none', 'font.family':'DejaVu Sans',
                         'font.size':11, 'savefig.facecolor':'white'})
    chosen = next(x for x in r['comparison'] if x['name'] == r['selected_case'])
    fig, axes = plt.subplots(1, 2, figsize=(13, 6.4))
    fig.subplots_adjust(left=.19, right=.97, bottom=.27, top=.73, wspace=.75)
    fig.suptitle('Selected v2 encounter: 260 km release → capture at +15 minutes',
                 x=.04, ha='left', fontsize=18, weight='bold', y=.97)
    fig.text(.04,.875,'391 m/s reel-in  •  130 m/s encounter  •  mothership minimum altitude 207 km',fontsize=12)
    vals=[r['drag']['peak_acceleration_g'],chosen['release_tether_g'],r['capture_g']]
    ax=axes[0]
    ax.barh(['Peak atmospheric drag','Tether at release¹','Controlled capture payout'],vals,
            color=['#07816f','#1769aa','#c47b24'])
    ax.invert_yaxis();ax.set_xlim(0,.025);ax.set_xlabel('Acceleration on collector (g)')
    ax.set_title('Tether loads are 12–15 times peak drag',loc='left',pad=16,fontsize=12)
    for i,v in enumerate(vals):ax.text(v+.0004,i,f'{v:.4f} g',va='center',fontsize=10)
    ax=axes[1]
    rows=list(reversed(r['strength_sensitivity'][1:]))
    ax.barh([f"{x['allowable_Pa']/1e9:g} GPa allowable" for x in rows],
            [x['fiber_mass_kg']/1000 for x in rows],color=['#91acc1','#1769aa','#91acc1'])
    ax.invert_yaxis();ax.set_xlim(0,430);ax.set_xlabel('Kevlar strength-member mass (tonnes)')
    ax.set_title('260 km line; 4,872 t combined craft mass',loc='left',pad=16,fontsize=11)
    for i,x in enumerate(rows):
        ax.text(x['fiber_mass_kg']/1000+6,i,f"{x['fiber_mass_kg']/1000:.1f} t",va='center')
    for ax in axes:
        ax.spines[['top','right']].set_visible(False)
        ax.grid(axis='x',alpha=.18);ax.set_axisbelow(True)
    fig.text(.04,.16,'Payout at 0.02 g: 5.6 minutes to 22.6 km maximum separation; subsequent connected motion remains unsolved.',fontsize=11)
    fig.text(.04,.105,'Reference: 239 t of fiber = 9.8% of one craft or 4.9% of both. Reels, jackets and electrical conductors are additional.',fontsize=11)
    fig.text(.04,.05,'¹ Constant reel speed at the release instant. Equal 2,436 t craft proxies; line mass is not yet included in trajectory dynamics.',fontsize=10,color='#52616d')
    folder=HERE/'images';folder.mkdir(exist_ok=True)
    fig.savefig(folder/'reference_loads.svg')
    fig.savefig(folder/'reference_loads.png',dpi=130)
    plt.close(fig)


def main():
    result=calculate()
    (HERE/'reference_results.json').write_text(json.dumps(result,indent=2)+'\n')
    draw(result)


if __name__=='__main__':
    main()
