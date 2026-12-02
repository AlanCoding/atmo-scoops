"""Report solver success and independent replay without archiving trajectories."""
import json
from pathlib import Path
import numpy as np
from atmo_scoops.transient.inputs import read_config
from atmo_scoops.transient.hardware import compile_hardware
from investigations.pressure_coordinates.column import incident_batch
from investigations.length_sizing.provenance import equation_hash

HERE=Path(__file__).resolve().parent


def main():
    read=lambda name:json.loads((HERE/(name+'.json')).read_text())
    r=read('selected');termination=read('termination');tight=read('tight')
    if not termination['success'] or not r['feasible'] or not tight['feasible']:
        raise ValueError('Require successful constrained search and feasible tighter replay')
    if r['model_sha256']!=equation_hash() or tight['model_sha256']!=r['model_sha256']:
        raise ValueError('Physical package differs from evidence')
    a=json.loads(json.dumps(r['inputs']));b=json.loads(json.dumps(tight['inputs']))
    for k in ('rtol','max_step_s'):
        a['design'].pop(k);b['design'].pop(k)
    if a!=b:raise ValueError('Tighter replay changed physical inputs')
    delta=tight['diagnostic_payoff_days']-r['diagnostic_payoff_days']
    deltaT=r['front_row']['temperature_margin_K']-tight['front_row']['temperature_margin_K']
    if abs(delta)>.01 or abs(deltaT)>.1:raise ValueError('Resolution discrepancy')
    d=r['inputs']['design'];h=compile_hardware(*read_config(r['inputs']));f=r['front_row']
    policy=read('optimizer_policy');base=read('restored2')
    lines=['# Preliminary 9 m constrained length result','',
           'The SLSQP search and independent tighter replay both pass. This is a',
           'local, grouped-variable development result with deployable SiC/Al coolers,',
           'not a v1.0.2 release or a new publication reference.','',
           '| Quantity | Result |','|---|---:|',
           f"| Outside diameter / length | {h['outside_m']:.1f} m / {h['length_m']:.2f} m |",
           f"| L/D | {d['length_diameter']:.6f} |",
           f"| Perigee / apogee | {d['perigee_km']:.4f} / {d['apogee_km']:.0f} km |",
           f"| Physical operating-orbit payoff | **{r['diagnostic_payoff_days']:.3f} days** |",
           f"| Starting feasible payoff | {base['diagnostic_payoff_days']:.3f} days |",
           f"| Synthetic temperature penalty | {f['temperature_penalty_days']:.4f} days |",
           f"| Optimization score | {r['objective_days']:.3f} days |",
           f"| Dry mass | {r['dry_kg']/1000:.3f} t |",
           f"| Incident atmospheric batch | {incident_batch(r['inputs']):.3f} kg/pass |",
           f"| Admitted fraction | {r['capture_fraction']*100:.5f}% |",
           f"| Net new liquid | {r['net_liquid_kg']:.3f} kg/pass |",
           f"| First physical SiC row peak | {1000-f['temperature_margin_K']:.3f} K |",
           f"| Provisional row cap | 1000 K |",
           f"| Total rack inventory | {sum(g['mass_kg'] for g in h['geometry'])/1000:.3f} t |",
           f"| Main-receiver gas volume | {r['receiver_m3']:.3f} m³ |",
           f"| Equipment allowance utilization | {100*r['equipment_utilization']:.2f}% |",'',
           'Physical payoff excludes product export/circularization. Synthetic penalty',
           'days are a design preference, not energy or production losses.','',
           '## Search coordinates and limits','',
           '| Coordinate | Selected | Lower | Upper |','|---|---:|---:|---:|']
    for name,x,(lo,hi) in zip(policy['coordinates'],r['x'],policy['bounds']):
        lines.append(f'| {name} | {x:.7g} | {lo:.7g} | {hi:.7g} |')
    lines+=['',f"Bound hits: {', '.join(termination['bound_hits']) or 'none'}.",
            'A length-bound result does not establish a finite best length. The initial',
            'length bound is scope, not a material or structural limit. The thermal',
            'screen can favor more SiC instead of necessarily imposing a minimum altitude.',
            'See the [sizing and fixed-capacity assumptions](README.md).','',
            '## Physical cooler dimensions','',
            '| Rack | Material | Mass, t | Full flow depth, m | Physical clearance, mm | Plate thickness, mm |',
            '|---|---|---:|---:|---:|---:|']
    for i,g in enumerate(h['geometry']):
        lines.append(f"| {i+1} | {d['materials'][i]} | {g['mass_kg']/1000:.4f} | {g['rack_depth_m']:.4f} | {g['gap_m']*1000:.3f} | {g['thickness_m']*1000:.3f} |")
    lines+=['',f"The first physical row has {f['row_mass_kg']/1000:.3f} t of SiC, {f['row_depth_m']:.3f} m axial depth",
            f"and {f['row_wetted_m2']:.1f} m² wetted area. It starts at {d['rack_initial_K'][0]:.3f} K.",
            f"Its integrated absorbed heat is {f['absorbed_J']/1e9:.4f} GJ; peak calculated h is {f['peak_h_W_m2_K']:.3f} W/(m² K).",
            'The diagnostic uses its actual channel gap, not the narrower equivalent',
            'thermal gap attributed to all offset rows together. This is a row-average',
            'temperature under a complete-stagnation equilibrium boundary, not a tip',
            'hotspot, shock/reaction-rate or reusable-life validation.','',
            '## Convergence and replay','',
            f"Final solver: `{termination['message']}`; iterations: {termination['iterations']}; new full cycles: {termination['cycles']}; elapsed: {termination['seconds']/60:.2f} minutes.",
            'This excludes the seed, measured derivative probes and bounded outer closure restoration.',
            'Six earlier full-cycle search trials established the thermal response; their',
            'runtime is recorded in `coarse_opt*.json`. They initialized this final search.',
            'There were also the unshifted roundoff trial and three stale-derivative',
            'trials, followed by five smaller derivative probes near the solution.',
            'The final one-iteration exit is not a claim of one-cycle optimization from scratch.',
            'Measured local derivatives guide SLSQP; objective and constraint values',
            'are evaluated on actual full cycles. Local derivative accuracy limits any',
            'optimality claim; this is a successful constrained search, not a global certificate.','',
            f"Tighter replay: {tight['seconds']:.1f} s, payoff change {delta:+.6f} days, first-row change {deltaT:+.5f} K.",
            f"Selected receiver-fill residual: {r['closure']['receiver_fill_Pa']:+.6f} Pa.",
            f"Selected reserve mass residuals: {r['closure']['gas_reserve_species_kg']} kg; energy {r['closure']['gas_reserve_MJ']:+.6g} MJ.",
            f"Species conservation error {r['audits']['species_kg']:.3g} kg; energy error {r['audits']['energy_MJ']:.3g} MJ.",
            'Both passes retain the original physical and periodic acceptance tests.',
            'The numerical empty-liquid constraint correction is documented in the',
            '[method](README.md); it uses an existing tolerance, not relaxed physics.','',
            'Compact exact inputs and results: [selected](selected.json), [tight replay](tight.json),',
            '[solver exit](termination.json), [bounds](optimizer_policy.json), [local derivatives](response.json).','']
    (HERE/'RESULTS.md').write_text('\n'.join(lines))
    print('\n'.join(lines[:30]))


if __name__=='__main__':main()
