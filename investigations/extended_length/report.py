"""Generate wider-length numerical report and light-theme scientific figure."""
import json,os
from pathlib import Path
import numpy as np
from atmo_scoops.transient.hardware import compile_hardware
from atmo_scoops.transient.inputs import read_config
from investigations.length_sizing.provenance import equation_hash

HERE=Path(__file__).resolve().parent


def main():
    read=lambda name:json.loads((HERE/name).read_text())
    r=read('guarded_selected.json');done=read('guarded_termination.json');tight=read('cycles/final_tight.json')
    if not (done['success'] and r['feasible'] and tight['feasible']):
        raise ValueError('Successful constrained search and feasible tighter replay required')
    if r['model_sha256']!=equation_hash() or tight['model_sha256']!=r['model_sha256']:
        raise ValueError('Physical package differs from evidence')
    a=json.loads(json.dumps(r['inputs']));b=json.loads(json.dumps(tight['inputs']))
    for key in ('rtol','max_step_s'):
        a['design'].pop(key);b['design'].pop(key)
    if a!=b:raise ValueError('Tighter replay changed physical design')
    delta=tight['diagnostic_payoff_days']-r['diagnostic_payoff_days']
    if abs(delta)>.02:raise ValueError('Unresolved integration sensitivity')
    old=json.loads(Path('investigations/row_thickness/bulk_search/selected.json').read_text())
    h=compile_hardware(*read_config(old['inputs']))
    old['hardware']=dict(length_m=h['length_m'],skin_impulse_fraction=h['skin_impulse_fraction'])
    points=[('Previous constrained result',old)]
    for name in ('closed20','closed30','closed45'):
        p=HERE/'cycles'/f'{name}.json'
        if p.exists():
            row=json.loads(p.read_text())
            if not row['feasible']:raise ValueError('Infeasible comparison')
            points.append(('Feasible continuation',row))
    points.append(('Wider constrained result',r));d=r['inputs']['design']
    policy=read('guarded_policy.json')
    unique={}
    for path in (HERE/'cycles').glob('*.json'):
        row=json.loads(path.read_text())
        if 'inputs' in row:unique[json.dumps(row['inputs'],sort_keys=True)]=row
    durations=[row['seconds'] for row in unique.values()]
    lines=['# Wider length: constrained 9 m family','',
      f"The wider constrained search selects **{r['hardware']['length_m']:.1f} m**, with a **{r['diagnostic_payoff_days']:.2f}-day operating-orbit payoff**.",
      f"Perigee is {d['perigee_km']:.3f} km; apogee remains {d['apogee_km']:.0f} km.",
      f"Bound hits: {', '.join(done['bound_hits']) or 'none'}.",
      ('The length upper bound is still active: no interior optimum was established in the tested range.'
       if abs(d['length_diameter']-policy['bounds'][0][1])<1e-5 else
       'See the selected coordinate bounds and active constraints below.'),
      'The result must be read with the active constraints and the laminar shear',
      'screen below; it is not a structural or reusable-flight qualification.','',
      '![Feasible length comparisons](length_comparison.png)','',
      '| Length, m | Perigee, km | Payoff, days | Dry mass, t | Admitted | Skin / incident impulse | Bulk SiC peak, K |',
      '|---:|---:|---:|---:|---:|---:|---:|']
    for _,row in points:
        lines.append(f"| {row['hardware']['length_m']:.1f} | {row['inputs']['design']['perigee_km']:.3f} | {row['diagnostic_payoff_days']:.2f} | {row['dry_kg']/1000:.2f} | {row['capture_fraction']*100:.5f}% | {row['hardware']['skin_impulse_fraction']*100:.3f}% | {row['peak_rack_K'][0]:.1f} |")
    lines+=['',
      'Intermediate rows are feasible fixed-length/rack continuations, not separately',
      'optimized minima. Only the earlier and final endpoints have constrained',
      'optimizer termination evidence. Infeasible seed arithmetic is excluded.',
      'The earlier endpoint uses the same physical equations; the only primary',
      'package edit in this study widens the geometry validator. Historical hashes',
      'are retained, not relabeled as newly integrated results.','',
      '## Why skin friction does not necessarily turn the curve upward','',
      'For the implemented laminar finite-plate model, at approximately fixed speed',
      'and transport properties:','',
      '```text',
      'skin force ∝ D sqrt(rho L)',
      'captured mass rate ∝ D² rho',
      'skin impulse / captured mass ∝ sqrt(L/rho) / D',
      '```','',
      'Increasing length also permits more collected inventory and therefore a',
      'denser atmospheric column. If density rises with usable length, skin impulse',
      'per kilogram approaches a constant; fixed front-equipment overhead can make',
      'it decline toward that limit. Holding perigee fixed would be a different',
      'comparison: added side drag without added supply. The actual impulse ratios',
      'above include the orbit and atmosphere calculation, not just this scaling.','',
      'The first compressor retains its installed suction and motor capacity; its',
      'fixed mass is amortized over a larger batch. Later machinery and capacities',
      'scale with batch. Rack inventory remains independently adjustable as a total',
      'with fixed stage fractions. These are inherited grouped sizing assumptions,',
      'not proof that every component is optimally sized.','',
      '## Selected variables, active limits and numerical checks','',
      '| Coordinate | Selected | Lower | Upper |','|---|---:|---:|---:|']
    for name,x,(lo,hi) in zip(policy['variables'],r['x'],policy['bounds']):
        lines.append(f'| {name} | {x:.8g} | {lo:g} | {hi:g} |')
    lines += ['',
      f"Bulk rack peaks: {' / '.join(f'{v:.2f}' for v in tight['peak_rack_K'])} K; retained limits are SiC 1000 K and aluminum 550 K.",
      f"The final search uses an inward {policy['temperature_buffer_K']:.1f} K numerical buffer against material-cap roundoff; independent tighter replay still verifies the original physical limits.",
      f"Total rack mass: {sum(r['hardware']['rack_mass_kg'])/1000:.3f} t; first SiC bank: {r['hardware']['rack_mass_kg'][0]/1000:.3f} t.",
      f"Hatch-equipment capacity margin: {done['packing_margin']*100:.3f}%; aft equipment allowance utilization: {r['hardware']['equipment_utilization']*100:.2f}%.",
      f"Net new liquid: {r['net_liquid_kg']:.3f} kg/pass; incident atmospheric batch: {r['incident_kg']:.3f} kg/pass.",
      f"Receiver volume: {r['hardware']['receiver_m3']:.2f} m³.",
      f"SLSQP: `{done['message']}`; final refinement {done['iterations']} iterations / {done['cycles']} new cycles / {done['seconds']:.1f} s.",
      'This excludes physical continuation and derivative measurements. Local',
      'measured gradients guide actual full-cycle evaluations; it is a local',
      'constrained solution rather than a global optimum certificate.',
      f"The complete investigation retains {len(unique)} distinct forward-cycle configurations, including rejected seeds, derivative probes and replay; median recorded evaluation time is {np.median(durations):.1f} s. Duplicate summary aliases are excluded. Probe batches ran concurrently; these counts are not a claim of a cheap from-scratch search.",
      f"Tighter replay: {tight['seconds']:.1f} s, payoff change {delta:+.6f} days.",
      f"Tight receiver-fill residual: {tight['closure']['receiver_fill_Pa']:+.6g} Pa; reserve mass residual: {sum(tight['closure']['gas_reserve_species_kg']):+.6g} kg; reserve energy residual: {tight['closure']['gas_reserve_MJ']:+.6g} MJ.",
      f"Species/energy conservation errors: {tight['audits']['species_kg']:.3g} kg / {tight['audits']['energy_MJ']:.3g} MJ.",
      'Each candidate is exactly one forward integration. All original physical',
      'and periodic acceptance tests remain; the three equality rescalings only',
      'change numerical conditioning, not their zero sets or acceptance tolerances.','',
      '## Interpretation limits','',
      'The smooth laminar flat-plate law does not resolve transition, curvature,',
      'reacting flow, lip disturbances or wall heating. Long-hull structural and',
      'stability penalties are also incomplete. Consequently a continued preference',
      'for longer craft under this model is not evidence for unlimited feasible',
      'length. The separate first-row uniform-plate criterion remains omitted;',
      'the prior thickness-grading calculation is an engineering allowance, not',
      'a detailed requalification of every long-craft row.','',
      f"At selected perigee the skin screen reports Re_L ≈ {r['hardware']['skin_friction']['peak_dynamic_state']['Re_L']:.3g}, Kn_D ≈ {r['hardware']['skin_friction']['peak_dynamic_state']['Kn_D']:.3g}, and a reference-state boundary-layer thickness proxy of {r['hardware']['skin_friction']['peak_dynamic_state']['reference_thickness_proxy_m']:.1f} m. That proxy exceeds the 4.5 m hull radius and specifically cautions against treating the planar laminar screen as a validated exterior-flow prediction.",'',
      'These are development results with deployable coolers. The published v1.0.1',
      'is unchanged; ammonia-cooled fixed stores are not introduced here. Payoff',
      'excludes product export/circularization to a high delivery orbit.','',
      'Evidence: [selected inputs and results](guarded_selected.json),',
      '[tighter replay](cycles/final_tight.json), [solver exit](guarded_termination.json),',
      '[bounds and method](guarded_policy.json), [method and scope](README.md).','']
    (HERE/'RESULTS.md').write_text('\n'.join(lines))
    cache=Path('.local-artifacts/extended_length/matplotlib');cache.mkdir(parents=True,exist_ok=True)
    os.environ.setdefault('MPLCONFIGDIR',str(cache.resolve()))
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False})
    fig,axes=plt.subplots(2,1,figsize=(9,7),sharex=True,layout='constrained')
    L=[row['hardware']['length_m'] for _,row in points]
    for ax,key,ylabel in [(axes[0],'payoff','Operating-orbit payoff (days)'),(axes[1],'skin','Skin / incident-air impulse (%)')]:
        y=[row['diagnostic_payoff_days'] if key=='payoff' else row['hardware']['skin_impulse_fraction']*100 for _,row in points]
        ax.plot(L,y,':',color='#8b9baa',lw=1.5)
        ax.scatter(L,y,color='#166b8c',s=48,zorder=3)
        ax.scatter([L[-1]],[y[-1]],color='#b84c24',s=85,marker='D',zorder=4)
        for xx,yy in zip(L,y):ax.annotate(f'{yy:.1f}' if key=='payoff' else f'{yy:.2f}%',(xx,yy),xytext=(0,9),textcoords='offset points',ha='center')
        ax.set_ylabel(ylabel);ax.grid(alpha=.2);ax.margins(y=.16)
    axes[1].set_xlabel('Spacecraft length (m); diameter fixed at 9 m')
    axes[0].set_title('Wider length study: feasible cycle comparisons\nIntermediate points are continuations; orange = final constrained result')
    fig.savefig(HERE/'length_comparison.png',dpi=160)
    fig.savefig(HERE/'length_comparison.svg');plt.close(fig)


if __name__=='__main__':main()
