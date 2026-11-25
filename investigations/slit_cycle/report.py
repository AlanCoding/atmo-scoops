import json,zipfile
from pathlib import Path
from investigations.coupled_sizing.evaluate import model_hash
from investigations.model_evidence.archive import ROOT,digest,environment
HERE=Path('investigations/slit_cycle');FOLDER=Path('results/transient/slit_cycle')
def main():
    rows={}
    for p in sorted((ROOT/FOLDER).rglob('summary.json')):
        r=json.loads(p.read_text());rows[str(p.relative_to(ROOT/FOLDER).parent)]={k:r[k] for k in ('mode','seconds','error','feasible','diagnostic_payoff_days','capture_fraction','audits','failed','model_sha256') if k in r}
    current=json.loads((ROOT/FOLDER/'density_inversion/power_only/summary.json').read_text())
    assert current['feasible'] and current['hardware_equal_to_source'] and current['model_sha256']==model_hash()
    assert abs(current['nominal_payoff_delta_days'])<1e-4
    assert current['audits']['species_kg']<1e-6 and current['audits']['energy_MJ']<1e-3
    result=dict(attempts=rows,pressure_cycle_status='unresolved within fixed budgets',pressure_payoff_days=None,
        source_payoff_days=364.9708783882441,power_only_payoff_days=current['diagnostic_payoff_days'],
        scope='Optional continuum hydraulic hypothesis; nominal power-only reproduction verified. No converged pressure-coupled comparison or new design/payoff.')
    (ROOT/HERE/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    archive=ROOT/HERE/'primary_source.zip';manifest=ROOT/HERE/'evidence.json'
    if archive.exists() or manifest.exists():raise FileExistsError('Immutable evidence already exists')
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in sorted((ROOT/'atmo_scoops').rglob('*.py')):z.write(p,p.relative_to(ROOT))
    files={str(p.relative_to(ROOT)):digest(p) for p in (ROOT/FOLDER).rglob('*') if p.is_file() and p.name in ('input.json','summary.json','curves.npz','primary_source.zip')}
    files[str(HERE/'results.json')]=digest(ROOT/HERE/'results.json')
    validation=dict(status='nominal-reproduced-pressure-unresolved',qualified=False,pressure_cycle_complete=False,
        nominal_payoff_delta_days=current['nominal_payoff_delta_days'])
    data=dict(canonical_equation_sha256=model_hash(),environment=environment(),source_files={str(HERE/'primary_source.zip'):digest(archive)},checkpoints={str(FOLDER):dict(original_validation=validation,artifact_files=files)})
    manifest.write_text(json.dumps(data,indent=2)+'\n');print(json.dumps(validation))
if __name__=='__main__':main()
