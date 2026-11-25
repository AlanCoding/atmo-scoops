"""Freeze bounded numerical evidence, retaining incomplete trials explicitly."""
import json
import zipfile
from pathlib import Path
from investigations.coupled_sizing.evaluate import model_hash
from investigations.model_evidence.archive import ROOT, digest, environment

HERE = Path('investigations/slit_tail')
FOLDER = Path('results/transient/slit_tail')


def main():
    manifest = ROOT / HERE / 'evidence.json'
    archive = ROOT / HERE / 'primary_source.zip'
    if manifest.exists() or archive.exists():
        raise FileExistsError('Historical evidence is immutable')
    rows = {}
    for path in sorted((ROOT / FOLDER / 'bounded').glob('*/summary.json')):
        r = json.loads(path.read_text())
        assert r['model_sha256'] == model_hash()
        if 'error' not in r:
            assert r['hardware_equal_to_source']
            assert r['audits']['species_kg'] < 1e-6
            assert r['audits']['energy_MJ'] < 1e-3
            assert r['audits']['forward_integrations'] == 1
        rows[path.parent.name] = r
    a = rows['fixed_air_power_only_1e-08']
    b = rows['fixed_air_power_only_2e-09']
    p = rows['fixed_air_pressure_1e-08']
    assert a['feasible'] and b['feasible']
    assert abs(a['diagnostic_payoff_days'] - b['diagnostic_payoff_days']) < 1e-4
    assert not p['feasible'] and p['operating_payoff_days'] is None
    result = dict(cases=rows, earlier_local_source_manifest='investigations/fixed_composition/evidence.json',
                  scope='Numerical derivative fix; unchanged hardware. Infeasible quotients are not operating payoffs.')
    (ROOT / HERE / 'results.json').write_text(json.dumps(result, indent=2) + '\n')
    with zipfile.ZipFile(archive, 'w', compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for path in sorted((ROOT / 'atmo_scoops').rglob('*.py')):
            z.write(path, path.relative_to(ROOT))
    files = {str(p.relative_to(ROOT)): digest(p) for p in (ROOT / FOLDER).rglob('*')
             if p.is_file() and p.name in ('input.json', 'summary.json', 'curves.npz', 'report.json', 'snapshot.json')}
    files[str(HERE / 'results.json')] = digest(ROOT / HERE / 'results.json')
    validation = dict(status='bounded-adaptation-tested', qualified=False,
                      power_only_nominal_and_tighter_feasible=True,
                      pressure_nominal_completed=True, pressure_nominal_feasible=False,
                      tight_pressure_completed='error' not in rows['fixed_air_pressure_2e-09'])
    manifest.write_text(json.dumps(dict(canonical_equation_sha256=model_hash(), environment=environment(),
        source_files={str(HERE / 'primary_source.zip'): digest(archive)},
        checkpoints={str(FOLDER): dict(original_validation=validation, artifact_files=files)}), indent=2) + '\n')
    print(json.dumps(validation, indent=2))


if __name__ == '__main__':
    main()
