"""Prescribed-history lower mass screen; deliberately no adjusted payoff."""
import hashlib
import json
from pathlib import Path
import numpy as np
from atmo_scoops.compressor import Compressor, RealAir
from atmo_scoops.transient.io import read_result
from atmo_scoops.transient.thermo import Y, properties
from .envelope import candidates

SOURCE = Path('results/transient/blade_count/restored/cycle.json.gz')


def main():
    r = read_result(SOURCE)
    h = r['history']; d = r['inputs']['design']; c = r['inputs']['capabilities']
    p = np.array(h['pressure_Pa']); T = np.array(h['gas_K'])
    m = np.array(h['pump_kg_s']); t = np.array(r['time_s'])
    work = np.divide(np.array(h['stage_compression_base_MW'])[:, :4] * 1e6 * c['eta_motor'],
                     m, out=np.zeros_like(m), where=m > 0)
    ramp = np.clip((p[:, :4] - d['cutoff_Pa']) / d['cutoff_Pa'], 0., 1.)
    denominator = np.maximum(p[:, :4] - .03, 0) * ramp
    # Same ideal-volume state equation as the primary inventory model; work is
    # the saved HEOS isentropic/efficiency result, not replaced by ideal calorics.
    q = np.divide(m * float(Y @ properties().R) * T[:, :4], denominator,
                  out=np.zeros_like(m), where=denominator > 0)
    spec = Compressor(module_diameter_m=.5, tip_speed_m_s=350., axial_velocity_m_s=100.)
    air = RealAir(); out = []
    for i, original in enumerate(r['hardware']['banks']):
        k = int(np.argmax(m[:, i]))
        inlet = air.state(float(p[k, i]), float(T[k, i]))
        variants = candidates(q[:, i], work[:, i], original['design_electric_W'], spec,
                              inlet, r['hardware']['geometry'][i]['frontal_m2'])
        fitting = [v for v in variants if v['fits_front']]
        if not fitting:
            raise ValueError('No full-speed capacity candidate fits the declared face')
        best = min(fitting, key=lambda v: v['bank']['total_kg'])
        cap = best['suction_m3_s'] * np.maximum(0, 1 - (work[:, i] / best['head_J_kg'])**2)
        binding = int(np.argmax(np.divide(q[:, i], np.maximum(1-(work[:, i]/best['head_J_kg'])**2, 1e-30))))
        high = int(np.argmax(work[:, i]))
        tails = []
        for stop in (120., 180., 240., 300.):
            active = t <= stop
            family = candidates(np.where(active, q[:, i], 0.), work[:, i],
                                original['design_electric_W'], spec, inlet,
                                r['hardware']['geometry'][i]['frontal_m2'])
            fitting_tail = [v for v in family if v['fits_front']]
            choice = min(fitting_tail, key=lambda v:v['bank']['total_kg']) if fitting_tail else None
            after = np.r_[stop, t[t>stop]]
            excluded = float(np.trapezoid(np.interp(after, t, m[:, i]), after))
            tails.append(dict(stop_s=stop, prescribed_after_stop_kg=excluded,
                              rows=choice['rows'] if choice else None,
                              mass_kg=choice['bank']['total_kg'] if choice else None,
                              head_J_kg=choice['head_J_kg'] if choice else None,
                              suction_m3_s=choice['suction_m3_s'] if choice else None))
        out.append(dict(block=i+1, original=original, selected=best,
                        demand_points=int(np.count_nonzero(q[:, i])),
                        prescribed_processed_kg=float(np.trapezoid(m[:, i], t)),
                        minimum_capacity_margin_m3_s=float(np.min(cap-q[:, i])),
                        peak_prescribed_work_J_kg=float(work[high, i]),
                        peak_work_time_s=float(t[high]), peak_work_flow_kg_s=float(m[high, i]),
                        binding_flow_time_s=float(t[binding]), binding_flow_kg_s=float(m[binding, i]),
                        prescribed_cutoff_comparisons=tails,
                        candidates=[{**{k:v[k] for k in ('rows','head_J_kg','suction_m3_s','occupied_face_m2','fits_front')},
                                     **{k:v['bank'][k] for k in ('total_kg','spin_energy_J','modules','bank_length_m')}} for v in variants]))
    result = dict(source=str(SOURCE), source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
                  spec=spec.__dict__, banks=out, qualified=False, payoff_days=None,
                  scope='Full-speed necessary map-capacity and footprint screen on a frozen history. New rotor acceleration, flow, temperatures, receiver volume and closure are NOT simulated.')
    Path('investigations/compressor_map/head_trade.json').write_text(json.dumps(result, indent=2)+'\n')
    for a in out:
        b = a['selected']; old = a['original']
        print(a['block'], dict(rows=(old['rows'], b['rows']),
            tonnes=(old['total_kg']/1000, b['bank']['total_kg']/1000),
            suction=b['suction_m3_s'], head=b['head_J_kg'], face=b['occupied_face_m2'],
            peak_work=a['peak_prescribed_work_J_kg']))


if __name__ == '__main__':
    main()
