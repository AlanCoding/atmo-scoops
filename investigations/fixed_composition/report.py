import json,zipfile
from pathlib import Path
import numpy as np
from atmo_scoops.transient.io import read_result
from investigations.coupled_sizing.evaluate import model_hash
from investigations.model_evidence.archive import ROOT,digest,environment
HERE=Path('investigations/fixed_composition');FOLDER=Path('results/transient/fixed_composition')
def main():
    a=json.loads((ROOT/FOLDER/'fixed_air_power_only_1e-08/summary.json').read_text());b=json.loads((ROOT/FOLDER/'fixed_air_power_only_2e-09/summary.json').read_text())
    full=json.loads((ROOT/'results/transient/slit_cycle/density_inversion/power_only/summary.json').read_text())
    for r in (a,b):
        assert r['feasible'] and r['hardware_equal_to_source'] and r['model_sha256']==model_hash()
        assert r['coordinates']['initial_roundoff']==0 and r['coordinates']['maximum_invariant_rate_residual_kg_s']<1e-12
        assert r['audits']['species_kg']<1e-6 and r['audits']['energy_MJ']<1e-3
    assert abs(b['diagnostic_payoff_days']-a['diagnostic_payoff_days'])<1e-4
    f=read_result(ROOT/'results/transient/slit_cycle/density_inversion/power_only/cycle.json.gz')
    r=read_result(ROOT/FOLDER/'fixed_air_power_only_1e-08/cycle.json.gz')
    delta=np.array(r['physical_state']['terminal_before_offload'])-f['physical_state']['terminal_before_offload']
    result=dict(full_payoff_days=full['diagnostic_payoff_days'],reduced_payoff_days=a['diagnostic_payoff_days'],tighter_payoff_days=b['diagnostic_payoff_days'],
      reduced_minus_full_days=a['diagnostic_payoff_days']-full['diagnostic_payoff_days'],tighter_minus_reduced_days=b['diagnostic_payoff_days']-a['diagnostic_payoff_days'],
      full_seconds=full['seconds'],reduced_seconds=a['seconds'],tighter_seconds=b['seconds'],full_rhs=full['audits']['rhs_evaluations'],reduced_rhs=a['audits']['rhs_evaluations'],
      terminal_physical_state_delta=delta.tolist(),state_layout=r['physical_state']['layout'],coordinates=a['coordinates'],
      pressure_trial_status='unresolved within 300 seconds, stiff tail near +226 s',pressure_payoff_days=None,
      scope='Exact invariant-subspace option, default full species retained. No reduction of physics or source/closure resets; pressure branch not yet numerically resolved.')
    (ROOT/HERE/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    archive=ROOT/HERE/'primary_source.zip';manifest=ROOT/HERE/'evidence.json'
    if archive.exists() or manifest.exists():raise FileExistsError('Immutable evidence exists')
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in sorted((ROOT/'atmo_scoops').rglob('*.py')):z.write(p,p.relative_to(ROOT))
    files={str(p.relative_to(ROOT)):digest(p) for p in (ROOT/FOLDER).rglob('*') if p.is_file() and p.name in ('input.json','summary.json','curves.npz')}
    files[str(HERE/'results.json')]=digest(ROOT/HERE/'results.json')
    validation=dict(status='fixed-air-coordinates-verified-pressure-unresolved',qualified=False,nominal_and_tighter_feasible=True,
      delta_days=result['tighter_minus_reduced_days'],exported_physical_states=40,integrated_physical_coordinates=26)
    data=dict(canonical_equation_sha256=model_hash(),environment=environment(),source_files={str(HERE/'primary_source.zip'):digest(archive)},checkpoints={str(FOLDER):dict(original_validation=validation,artifact_files=files)})
    manifest.write_text(json.dumps(data,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items() if k not in ('terminal_physical_state_delta','state_layout')},indent=2))
if __name__=='__main__':main()
