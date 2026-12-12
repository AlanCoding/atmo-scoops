"""Generate the compact comparison from ignored benchmark evidence.

Run only after benchmark fresh/reuse/warm and validate have completed.
"""
import json,hashlib
from pathlib import Path
import numpy as np
from investigations.ammonia_fins.release import Forward
from investigations.jacobian_reuse.cache import request,digest
root=Path('.local-artifacts/jacobian_reuse')
setup=json.loads((root/'setup.json').read_text())
runs={};records={};matrices={}
for mode in ['fresh','reuse','warm']:
 t=json.loads((root/mode/(mode+'_termination.json')).read_text())
 r=json.loads((root/mode/(mode+'_selected.json')).read_text());records[mode]=r
 j=json.loads((root/mode/'jacobians.json').read_text());matrices[mode]=j
 last=t['stages'][-1]
 assert t['success'] and r['feasible'] and last['solver_success']
 runs[mode]=dict(wall_seconds=t['seconds'],invocation_seconds=json.loads((root/mode/'invocation.json').read_text())['wall_seconds'],
    new_integrations=t['new_integrations'],evaluated_points=t['cycles'],solver_iterations=last['iterations'],
    success=t['success'],solver_message=last['message'],payoff_days=r['diagnostic_payoff_days'],
    equalities=last['eq'],minimum_inequality=last['min_inequality'],
    numerical_step_bound_hits=last['numerical_step_bound_hits'],
    half_step_checks=t['derivative_checks'],matrix_requests=len(j),
    reused_matrices=sum(e['decision']=='hit' for e in t.get('derivative_cache',[])),
    fresh_matrices=len(j)-sum(e['decision']=='hit' for e in t.get('derivative_cache',[])),
    capture_fraction=r['capture_fraction'],packing_utilization=t['layout']['utilization_with_envelopes'],
    package_collisions=len(t['layout']['collision']['collisions']),
    algorithm_sha256=t['algorithm_sha256'],derivative_matrices_sha256=digest(j))
assert request(records['fresh'])==request(records['reuse'])==request(records['warm'])
assert matrices['fresh']==matrices['reuse']==matrices['warm']
base=json.loads((root/'base.json').read_text());tight=json.loads((root/'validation/tight10.json').read_text())
f=Forward(base,0,1,root/'report')
try:v=f.values(tight)
finally:f.close()
assert tight['feasible'] and max(abs(v[1:4]))<.002 and min(v[4:])>=-.002
drift=tight['cooling_assessment']['drift']
entry=json.loads(next((root/'seed_jacobians').glob('*.json')).read_text())
result=dict(scope='Single matched eight-variable exact-point restart experiment, not nearby-point transport or a design-change speedup',
 date='2026-12-05',model_sha256=base['model_sha256'],implementation_context_at_benchmark=entry['context']['implementation'],
 dimensions=dict(coordinates=8,outputs=len(entry['values'])),start_x=base['x'],selected_x=records['reuse']['x'],
 setup=setup,runs=runs,
 comparison=dict(all_endpoints_identical=True,all_response_matrices_identical=True,
    wall_time_reduction_fraction=1-runs['reuse']['wall_seconds']/runs['fresh']['wall_seconds'],
    speed_ratio=runs['fresh']['wall_seconds']/runs['reuse']['wall_seconds'],
    saved_integrations=runs['fresh']['new_integrations']-runs['reuse']['new_integrations'],
    note='Fresh/reuse both lack full-step probe records; warm retains them. Initial matrix construction and tighter validation are excluded from search time. No concurrent simulation/test campaigns were launched during timed searches; one pair, not a statistical timing study.'),
 tighter_replay=dict(nodes=tight['nodes'],rtol=tight['inputs']['design']['rtol'],max_step_s=tight['inputs']['design']['max_step_s'],
    feasible=tight['feasible'],payoff_days=tight['diagnostic_payoff_days'],
    payoff_difference_days=tight['diagnostic_payoff_days']-records['reuse']['diagnostic_payoff_days'],
    equalities=v[1:4].tolist(),minimum_inequality=float(min(v[4:])),capture_fraction=tight['capture_fraction'],
    maximum_solid_recurrence_K=max(abs(z) for b in drift for z in b['solid_cell_K']),
    maximum_coolant_recurrence_K=max(abs(b[k]) for b in drift for k in ['local_K','remote_K']),
    input_sha256=digest(request(tight)),validation='One fresh tighter replay serves all three exactly identical endpoint inputs; it is not reused from the archived campaign.'),
 limitations=['Exact-point cache invalidates after equation/property/geometry/output-schema changes.',
    'An existing complete evaluation cache is faster still; matrix caching mainly supports compact restarts.',
    'No nearby derivative transport, selective refresh, or pressure-storage optimization is claimed.',
    'Numerical convergence and replay do not qualify the engineering assumptions.'])
Path('investigations/jacobian_reuse/results.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(dict(comparison=result['comparison'],tighter_replay=result['tighter_replay']),indent=2))
