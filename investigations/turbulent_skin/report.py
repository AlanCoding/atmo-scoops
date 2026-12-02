"""Generate the checked result narrative from compact solver/cycle evidence."""
import json
from pathlib import Path
import numpy as np
from investigations.length_sizing.provenance import equation_hash

HERE=Path(__file__).resolve().parent


def main():
    read=lambda p:json.loads((HERE/p).read_text())
    rows=read('worksheet.json');s=read('comparison_selected.json');end=read('comparison_termination.json');tight=read('cycles/final_tight.json')
    if not (end['success'] and s['feasible'] and tight['feasible']):raise ValueError('Require solver success and feasible tighter replay')
    if s['model_sha256']!=equation_hash() or tight['model_sha256']!=s['model_sha256']:raise ValueError('Stale physical evidence')
    a=json.loads(json.dumps(s['inputs']));b=json.loads(json.dumps(tight['inputs']))
    for key in ('rtol','max_step_s'):a['design'].pop(key);b['design'].pop(key)
    if a!=b:raise ValueError('Tighter replay changed physical inputs')
    delta=tight['diagnostic_payoff_days']-s['diagnostic_payoff_days']
    if abs(delta)>.02:raise ValueError('Unresolved integration sensitivity')
    response=read('comparison_response.json');J=np.array(response['jacobian'])
    indices=[1,2,3,len(J)-4]  # three equalities and the second rack's thermal cap
    direction=np.r_[1.,np.linalg.solve(J[indices,1:],-J[indices,0])]
    tangent=dict(method='local measured response, equality + Al-bank-2 cap tangent',
      direction_per_LD=direction.tolist(),days_per_m=float(J[0]@direction/9))
    (HERE/'tangent.json').write_text(json.dumps(tangent,indent=2)+'\n')
    old=json.loads(Path('investigations/extended_length/guarded_selected.json').read_text())
    d=s['inputs']['design'];h=s['hardware'];skin=h['skin_friction']
    lines=['# Is laminar exterior friction justified?', '',
      '**Not as an established flow regime.** The Reynolds numbers do not justify',
      'silently treating this Mach-28 hull as laminar. Conversely, they do not',
      'establish fully turbulent flow everywhere either. Transition depends on',
      'disturbances, wall conditions and the actual exterior shock/boundary layer.', '',
      'The compressibility-corrected comparison still selects the longest allowed',
      f"craft: **{h['length_m']:.1f} m**, diameter 9 m, **{s['operating_payoff_days']:.2f} days** operating-orbit payoff.",
      f"Perigee is **{d['perigee_km']:.4f} km**, apogee 2,000 km.",
      f"This is **{s['operating_payoff_days']-old['operating_payoff_days']:+.2f} days** versus the laminar constrained result.",
      '**No interior length optimum was found within 135–540 m.** This is a local',
      'constrained comparison, not proof of unlimited length or a globally',
      'optimal design. The physical skin model remains unqualified.', '',
      '![Skin friction and length sensitivity](comparison.png)', '',
      '## Reynolds numbers at perigee', '',
      'These use freestream/edge density and viscosity, with Re_L=rho U L/mu.',
      'Re_D is provided for scale; it is not a replacement flat-plate transition criterion.', '',
      '| Length, m | Perigee, km | Re_L | Re_D | Mach |',
      '|---:|---:|---:|---:|---:|']
    for r in rows:lines.append(f"| {r['L_m']:.0f} | {r['perigee_km']:.3f} | {r['Re_L']:,.0f} | {r['Re_D']:,.0f} | {r['Mach']:.2f} |")
    lines+=['',
      'These are the saved feasible comparison geometries; the corrected solver',
      'slightly adjusts perigee and inventories at the final point. At the previous',
      '540 m point, rho=1.0551e-5 kg/m³, U=7,875 m/s and mu=1.2829e-5 Pa s.',
      'Despite the speed, Reynolds number is only about 6,477 per metre.', '',
      '## What was compared', '',
      'The [component dossier](../../modeling/aerodynamics/TURBULENT_SHEAR.md)',
      'gives the equations and primary NASA/experimental references. The new',
      'option uses the turbulent reference-enthalpy 1/5-power law. It integrates',
      'the larger of the local laminar/turbulent predictions over the full hull,',
      'then integrates force over the orbit. This envelope is a stated comparison',
      'policy, not a predicted transition location or a rigorous upper bound.', '',
      '| Length, m | Laminar skin / incident impulse | Corrected envelope | Van Driest II transform check | Uncorrected stress case |',
      '|---:|---:|---:|---:|---:|']
    for r in rows:lines.append(f"| {r['L_m']:.0f} | {100*r['skin_fraction_laminar']:.3f}% | {100*r['skin_fraction_envelope']:.3f}% | {100*r['vandriest_powerlaw_envelope_fraction']:.3f}% | {100*r['skin_fraction_uncorrected']:.2f}% |")
    lines+=['',
      'The independent Van Driest II transform check substitutes the same',
      'incompressible power law; it is a worksheet check, not a second coupled',
      'optimization. Agreement does not validate the shared extrapolations.', '',
      'At 540 m, the turbulent reference state has T*=5,259 K and Re_L*=15,824.',
      'The *raw*, fully turbulent reference law gives only 5.96% integrated skin',
      'impulse, below the existing 7.83% laminar result. It is extrapolated into',
      'low reference Reynolds numbers and must not be sold as a turbulence benefit.',
      'The local envelope avoids that credit, yielding 8.45% on the saved geometry.', '',
      'The corrected models also extrapolate frozen molecular calorics/transport',
      'and planar geometry. The Mach/enthalpy ranges in the cited experiments do',
      'not encompass this vehicle. External wall heating is not closed here.', '',
      '## Does stronger turbulent drag create a turnover?', '',
      'Yes in the **deliberately uncorrected stress diagnostic**, whose five',
      'sampled values are below. This removes the compressibility reduction and',
      'subtracts extra propellant from the saved liquid yield, while holding dry',
      'mass fixed. It omits additional power/thermal/reserve/packing requirements.',
      'It is neither a feasible design nor a second constrained optimum.', '',
      '| Length, m | Laminar feasible cycle, days | Uncorrected propellant-only diagnostic, days |',
      '|---:|---:|---:|']
    for r in rows:lines.append(f"| {r['L_m']:.0f} | {r['baseline_cycle_days']:.2f} | {r['uncorrected_fixed_dry_diagnostic_days']:.2f} |")
    lines+=['',
      'The lowest sampled stress diagnostic is near 270 m; there is no basis to',
      'freeze a 270 m craft from this. It demonstrates that a sufficiently larger',
      'shear penalty can overturn the long-craft preference.', '',
      'For roughly fixed speed/properties, turbulent side drag scales as',
      'D rho^0.8 L^0.8, whereas collection scales as D² rho. If density increases',
      'approximately with usable length, specific skin drag grows as L^0.6.',
      'That differs fundamentally from the near-constant specific laminar drag.',
      'A finite friction-driven optimum is plausible; its position is not yet',
      'established by a validated exterior-flow model.', '',
      '## Coupled numerical evidence', '',
      f"SLSQP exit: `{end['message']}`. Bound hits: {', '.join(end['bound_hits']) or 'none'}.",
      f"Final refinement: {end['iterations']} iteration(s), {end['cycles']} new forward cycle(s), {end['seconds']:.1f} s; plus one seed and five fresh derivative cycles.",
      f"Local response tangent preserving the three equalities and active Al-bank cap: {tangent['days_per_m']:+.4f} payoff days per additional metre. This derivative check also points toward greater length; it is not a long-range extrapolation.",
      f"Selected dry mass {s['dry_kg']/1000:.3f} t; new liquid {s['net_liquid_kg']:.3f} kg/pass; admitted {100*s['capture_fraction']:.5f}%.",
      f"Bulk rack peaks (tight replay): {' / '.join(f'{v:.2f}' for v in tight['peak_rack_K'])} K.",
      f"Tighter replay: {tight['seconds']:.1f} s, payoff change {delta:+.6f} days, admitted {tight['capture_fraction']*100:.5f}%.",
      f"Receiver-fill residual {tight['closure']['receiver_fill_Pa']:+.6g} Pa; reserve mass {sum(tight['closure']['gas_reserve_species_kg']):+.6g} kg; reserve energy {tight['closure']['gas_reserve_MJ']:+.6g} MJ.",
      f"Conservation errors: species {tight['audits']['species_kg']:.3g} kg, energy {tight['audits']['energy_MJ']:.3g} MJ.",
      'The five search coordinates, original material/collection/closure constraints',
      'and grouped capacity sizing remain. Each evaluation is one forward cycle.',
      'Initial reserve closure failure after changing drag is corrected by the',
      'optimizer; a favorable diagnostic payoff alone is not accepted.', '',
      'The current comparison does not implement fixed ammonia coolers, revise',
      'the published v1.0.1 or include product export/circularization.', '',
      '[Reproduction](README.md) · [Selected inputs/results](comparison_selected.json) ·',
      '[Solver exit](comparison_termination.json) · [Tighter replay](cycles/final_tight.json)', '']
    (HERE/'RESULTS.md').write_text('\n'.join(lines))
    print(f"Payoff {s['operating_payoff_days']:.6f} days; tighter delta {delta:+.6f}; all checks passed")

if __name__=='__main__':main()
