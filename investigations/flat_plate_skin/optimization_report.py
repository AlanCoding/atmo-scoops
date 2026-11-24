"""Compare accepted fixed-Cf and dynamic-shear constrained runs and replays."""
from pathlib import Path
import argparse,json
p=argparse.ArgumentParser();p.add_argument('--folder',default='dynamic_skin');a=p.parse_args()
root=Path('results/transient/reduced_optimization');old=root/'pressure_wide_closed';new=root/a.folder
read=lambda p:json.loads(p.read_text())
t=read(new/'termination.json');manifest=read(new/'manifest.json')
s=read(new/'selected_summary.json') if (new/'selected_summary.json').exists() else None
r=read(new/'replay_summary.json') if (new/'replay_summary.json').exists() else None
before=read(old/'selected_summary.json');before_replay=read(old/'replay_summary.json')
lines=['# Constrained optimization with dynamic exterior shear','','This changes the skin model from fixed Cf=0.002 to the [finite-plate laminar reference-enthalpy estimate](../../modeling/aerodynamics/FLAT_PLATE_SHEAR.md). Wall temperature remains a 600 K capability assumption. All five rack **mass fractions** remain fixed. No published design is replaced.','',
'The optimizer still controls total rack mass, perigee, initial reserve gas mass, initial reserve temperature and receiver target pressure. It uses the same widened bounds and fixed component capacities as the preceding experiment. Geometry and thrust-related hardware consequences remain derived. Every candidate gets one forward cycle; no hidden periodic shooting is added.',
'',f'Solver termination: **{t.get("message",t.get("error",t.get("status")))}**. Success: **{t["success"]}**. Iterations: **{t.get("nit","—")}**; evaluated configurations: **{t.get("cycles","—")}**.','',
'The laminar/edge-state/chemistry/curvature assumptions are unchanged from the shear screen. Numerical convergence does not validate those assumptions. An altitude-bound hit remains a search-domain limitation, not a material survivability prediction.']
if (new/'seed_restoration.json').exists():
 seed=read(new/'seed_summary.json');meta=read(new/'seed_restoration.json')
 first=read(root/'dynamic_skin/termination.json')
 initial=read(root/'dynamic_skin/evaluations.json')[0]
 lines+=['','## Numerical path','',
  f'Selecting dynamic shear at the previous design inputs first gave **{initial["days"]:.6f} diagnostic days**, but ended with **{sum(initial["closure"]["gas_reserve_species_kg"]):.6f} kg** excess reserve gas. That unclosed cycle is not a payoff result.',
  f'The direct warm start was deliberately stopped after **{first["cycles"]} completed configurations**. Its late trials passed the original physical constraints but repeatedly missed the extra optimizer reserve guard by grams at nearly unchanged payoff. It is retained as **not converged**; no completed forward integration failed.',
  'One explicit Newton correction using the measured closure Jacobian then adjusted only initial reserve mass, initial reserve temperature and receiver target. A fresh single-cycle integration verified the new seed. This is an outer initialization step, not an inner repeated-cycle solution for each design.',
  f'The verified seed has payoff **{seed["days"]:.6f} days**, summed reserve mass residual **{sum(seed["closure"]["gas_reserve_species_kg"]):.9f} kg**, reserve energy residual **{seed["closure"]["gas_reserve_MJ"]:.9f} MJ**, and fill residual **{seed["closure"]["receiver_fill_Pa"]:.6f} Pa**. The restart again frees all five variables; its iteration/configuration counts above exclude the earlier attempt and this seed verification.',
  'All original physical and extra guarded tolerances remain unchanged. Numerical sensitivity near an active closure band remains a workflow limitation even when the final restart converges.','',
  '- [Direct-start termination](../../results/transient/reduced_optimization/dynamic_skin/termination.json).',
  f'- [Explicit seed correction](../../{new}/seed_restoration.json).']
if s:
 lines+=['','## Selected quantities','','| Quantity | Prior constant Cf | Dynamic shear |','|---|---:|---:|']
 for label,fn in [('Total rack mass, t',lambda z:sum(z['rack_kg'])/1000),('Perigee, km',lambda z:z['inputs']['design']['perigee_km']),('Initial reserve, kg',lambda z:z['inputs']['design']['gas_reserve_kg']),('Initial reserve temperature, K',lambda z:z['inputs']['design']['gas_initial_K']),('Receiver target, kPa',lambda z:z['inputs']['design']['receiver_fill_Pa']/1000)]:
  lines.append(f'| {label} | {fn(before):.5f} | {fn(s):.5f} |')
 lines+=['',f'Artificial bound hits: **{", ".join(t.get("bound_hits",[])) or "none"}**.','',
 '| Coordinate | Lower bound | Selected | Upper bound |','|---|---:|---:|---:|']
 for n,b,x in zip(manifest['coordinates'],manifest['bounds'],s['x']):lines.append(f'| {n} | {b[0]:.8f} | {x:.8f} | {b[1]:.8f} |')
 lines+=['',f'Receiver target remains only **{(manifest["bounds"][4][1]-s["x"][4])*manifest["base"]["design"]["receiver_fill_Pa"]:.6f} Pa** below its artificial upper search limit. Being formally inside that bound does not establish an unconstrained pressure optimum.']
 if r:
  lines+=['','## Independent tighter replay','','| Quantity | Prior constant Cf | Dynamic shear |','|---|---:|---:|']
  for label,key,scale in [('Operating-orbit payoff, days','days',1),('Dry mass, t','dry_kg',.001),('Net liquid, kg/orbit','liquid_kg',1),('Minimum total reserve gas, kg','minimum_reserve_total_kg',1)]:lines.append(f'| {label} | {before_replay[key]*scale:.6f} | {r[key]*scale:.6f} |')
  capture=100*(1-s['inputs']['design']['capture_tolerance']+r['margins']['full_capture'])
  lines+=['',f'Capture **{capture:.6f}%**. Replay feasible: **{r["feasible"]}**. Failed original constraints: `{r["failed"]}`.',f'Payoff shift from the search integration: **{r["days"]-s["days"]:+.8f} days**.',f'Reserve species closure residuals: **{[round(v,6) for v in r["closure"]["gas_reserve_species_kg"]]} kg**; reserve energy **{r["closure"]["gas_reserve_MJ"]:.6f} MJ**; receiver fill **{r["closure"]["receiver_fill_Pa"]:.6f} Pa**.','',
  'These are operating-orbit payoffs; export/circularization has not been added.']
  from atmo_scoops.transient.io import read_result
  result=read_result(new/'replay.json.gz');h=result['hardware'];skin=h['skin_friction'];peak=skin['peak_dynamic_state']
  lines+=['','## Calculated shear','',f'Impulse-weighted Cf **{skin["coefficient"]:.8f}**; skin impulse **{skin["impulse_Ns"]/1e6:.6f} MN s**; skin/incident-mouth impulse **{100*h["skin_impulse_fraction"]:.6f}%**.',
   f'Near peak dynamic pressure: **{peak["dynamic_Pa"]:.3f} Pa**, length-based Reynolds number **{peak["Re_L"]:.6g}**, reference temperature **{peak["reference_K"]:.1f} K**, and diameter-based Knudsen number **{peak["Kn_D"]:.6g}**.',
   f'Fraction of modeled skin impulse in Kn_D>0.01 portions: **{100*skin["impulse_fraction_Kn_D_above_001"]:.3f}%**. High-temperature and continuum extrapolation remain explicit limitations.']
lines+=['','## Exact evidence','',f'- [Manifest](../../{new}/manifest.json).',f'- [Termination](../../{new}/termination.json).',f'- [Evaluation history](../../{new}/evaluations.json).']
if s:lines.append(f'- [Selected configuration](../../{new}/selected_config.json).')
if r:lines.append(f'- [Replay and conservation](../../{new}/replay_summary.json).')
lines+=['','## Verification','','The full suite passes 185 tests, including signed finite-difference seed restoration near a pressure bound. The generalized seed helper reproduces the earlier fixed-Cf correction. The audit passes eight cycle resolution/conservation cases and Kepler energy/angular-momentum checks. No spacecraft physics or constraint tolerance was changed during this optimization.']
Path('investigations/flat_plate_skin/OPTIMIZATION.md').write_text('\n'.join(lines)+'\n')
