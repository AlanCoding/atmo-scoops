"""Generate the comparison from compact evidence and the offline row audit."""
import json
from pathlib import Path
from atmo_scoops.transient.hardware import compile_hardware
from atmo_scoops.transient.inputs import read_config
from investigations.length_sizing.provenance import equation_hash

HERE=Path(__file__).resolve().parent


def main():
    read=lambda p:json.loads((HERE/p).read_text())
    r=read('bulk_search/selected.json');tight=read('bulk_search/tight.json')
    done=read('bulk_search/termination.json');audit=read('candidate.json')
    old=read('../starship_length/selected.json');policy=read('bulk_search/refined_policy.json')
    if not (done['success'] and r['feasible'] and tight['feasible']):
        raise ValueError('Successful constrained search and tighter replay required')
    if r['model_sha256']!=equation_hash() or tight['model_sha256']!=r['model_sha256']:
        raise ValueError('Evidence does not match physical equations')
    a=json.loads(json.dumps(r['inputs']));b=json.loads(json.dumps(tight['inputs']))
    for key in ('rtol','max_step_s'):
        a['design'].pop(key);b['design'].pop(key)
    if a!=b:raise ValueError('Tighter replay changed physical inputs')
    delta=tight['diagnostic_payoff_days']-r['diagnostic_payoff_days']
    if abs(delta)>.01:raise ValueError('Unresolved integration sensitivity')
    h=compile_hardware(*read_config(r['inputs']));d=r['inputs']['design']
    c=audit['graded_950'];u=audit['uniform'];cap=audit['graded_1000']
    if max(c['peak_K'])>950.1 or abs(c['bank_mass_kg']-u['bank_mass_kg'])>.001:
        raise ValueError('Row grading failed thermal or fixed-mass requirement')
    lines=['# First-row thickness and the conditional bulk-only search','',
      'A small thickness redistribution satisfies the local row screen on the new',
      'candidate. Retain the whole-bank material limit in the system optimization',
      'and use the separate row calculation as a component check. This does not',
      'establish that an arbitrary bank-average temperature bounds every hotspot.','',
      '## Actual selected candidate: how much thicker?','',
      '| Quantity | Uniform rows | Graded to 1000 K | Graded to 950 K |',
      '|---|---:|---:|---:|']
    for label,key,fmt in [('First-row thickness, mm','thickness_mm','.4f'),('First-row clear gap, mm','gap_mm','.4f'),('First-row peak, K','peak_K','.2f')]:
        lines.append('| '+label+' | '+' | '.join(format(v[key][0],fmt) for v in (u,cap,c))+' |')
    lines += [f"| Total SiC mass, t | {u['bank_mass_kg']/1000:.4f} | {cap['bank_mass_kg']/1000:.4f} | {c['bank_mass_kg']/1000:.4f} |",'',
      f"At the cap, this is **{cap['thickness_mm'][0]-u['thickness_mm'][0]:.3f} mm extra** in the first row; a 50 K margin needs **{c['thickness_mm'][0]-u['thickness_mm'][0]:.3f} mm extra**.",
      f"The 950 K allocation is {' / '.join(f'{v:.4f}' for v in c['thickness_mm'])} mm.",
      f"Its row peaks are {' / '.join(f'{v:.1f}' for v in c['peak_K'])} K.",
      'The extra first-row material is taken equally from the other three rows.',
      'Center pitch, axial lengths, total mass, wetted area and total fluid volume',
      'are unchanged. Uniform temperature is unnecessary: every row passes.','',
      f"At a common gas state, first-row viscous resistance increases {(c['viscous_row_ratios'][0]-1)*100:.2f}%; the whole-bank increase is {(c['viscous_bank_ratio']-1)*100:.4f}%.",
      f"The serial hot-gas diagnostic changes ideal friction work from {audit['hydraulics_uniform']['ideal_friction_work_MJ']:.2f} to {audit['hydraulics_graded_950']['ideal_friction_work_MJ']:.2f} MJ.",
      f"That is {audit['incremental_electrical_work_proxy_MJ']:.2f} MJ additional electrical-work proxy, or {100*audit['incremental_cycle_energy_fraction']:.3f}% of the cycle electrical load.",
      f"The first row's fully exposed cooldown is {c['first_row_cooldown_s']/60:.2f} minutes; through-thickness diffusion scale is {c['through_thickness_diffusion_s']:.3f} s.",
      'The absolute hot-gas hydraulic calculation is not a validated pressure-flow',
      'solution. It holds the saved pressure history fixed; significant pressure',
      'loss requires a coupled inlet model. The [method](README.md) states these',
      'limits and the separate, deliberately aggressive smaller-bank example.','',
      '## Full-cycle result','',
      '| Quantity | Earlier guarded search | Bulk-only comparison |','|---|---:|---:|',
      f"| Physical operating-orbit payoff, days | {old['diagnostic_payoff_days']:.3f} | **{r['diagnostic_payoff_days']:.3f}** |",
      f"| Dry mass, t | {old['dry_kg']/1000:.3f} | {r['dry_kg']/1000:.3f} |",
      f"| Net new liquid, kg/pass | {old['net_liquid_kg']:.3f} | {r['net_liquid_kg']:.3f} |",
      f"| Admitted incident gas | {old['capture_fraction']*100:.5f}% | {r['capture_fraction']*100:.5f}% |",
      f"| Perigee, km | {old['inputs']['design']['perigee_km']:.5f} | {d['perigee_km']:.5f} |",'',
      f"Both craft are {h['outside_m']:.0f} m in diameter, {h['length_m']:.0f} m long, with {d['apogee_km']:.0f} km apogee.",
      f"Improvement: {old['diagnostic_payoff_days']-r['diagnostic_payoff_days']:.2f} days ({100*(1-r['diagnostic_payoff_days']/old['diagnostic_payoff_days']):.2f}%).",
      f"The five blended rack peaks are {' / '.join(f'{v:.1f}' for v in r['peak_rack_K'])} K.",
      'The existing 1000 K SiC and 550 K aluminum material limits remain active.',
      'Only the independent uniform-first-row cap and synthetic temperature',
      'preference are removed. The primary cycle still uses uniform plates;',
      'grading and its incremental hydraulic correction remain offline as requested.',
      'This is therefore a conditional pre-result, not a new published version.',
      'Payoff excludes export/circularization to a high circular delivery orbit.','',
      '## Search scope and numerical evidence','',
      '| Independent coordinate | Selected | Lower | Upper |','|---|---:|---:|---:|']
    for name,x,(lo,hi) in zip(policy['variables'],r['x'],policy['bounds']):
        lines.append(f'| {name} | {x:.8g} | {lo:.8g} | {hi:.8g} |')
    lines += ['',f"Only boundary hit: {', '.join(done['bound_hits'])}. Length remains scope-limited; no finite best length is established.",
      'Rack proportions remain fixed. Lower total rack inventory is limited by',
      'collection/cooling/pumping performance: the 3.0 multiplier admits only',
      '99.8395%, below the unchanged 99.9% requirement. Bulk SiC temperature alone',
      'would permit less material, but that would not be an accepted scoop.','',
      f"SLSQP: `{done['message']}`. Final refinement: {done['iterations']} iteration(s), {done['cycles']} new cycles, {done['seconds']:.1f} s.",
      'This excludes the exploratory trials and fresh derivative probes described',
      'in the method. Measured local response gradients guide the optimizer;',
      'actual integrated objective/constraints determine acceptance. This is a',
      'successful local constrained comparison, not a global optimality certificate.',
      f"Tighter replay: {tight['seconds']:.1f} s, payoff change {delta:+.6f} days, admission {tight['capture_fraction']*100:.5f}%.",
      f"Tight receiver-fill residual: {tight['closure']['receiver_fill_Pa']:+.6g} Pa; total reserve-mass residual {sum(tight['closure']['gas_reserve_species_kg']):+.6g} kg.",
      f"Tight species conservation error {tight['audits']['species_kg']:.3g} kg; energy error {tight['audits']['energy_MJ']:.3g} MJ.",
      'Each candidate is one forward integration. Complete collection, reserve',
      'feed, receiver fill, thermal/electrical periodicity and conservation checks',
      'retain their existing acceptance tolerances.','',
      'Exact compact evidence: [selected](bulk_search/selected.json), [tight](bulk_search/tight.json),',
      '[solver exit](bulk_search/termination.json), [row audit](candidate.json).',
      'Regenerate this report with `.venv/bin/python -m investigations.row_thickness.report`.','']
    (HERE/'RESULTS.md').write_text('\n'.join(lines))


if __name__=='__main__':main()
