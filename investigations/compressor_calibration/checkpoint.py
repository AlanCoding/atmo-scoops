"""Strict live check and separate immutable archive for the blade correction."""
import json,zipfile
from pathlib import Path
import numpy as np
from atmo_scoops.transient.io import read_result
from investigations.model_evidence.archive import ROOT,digest,environment
from investigations.coupled_sizing.evaluate import model_hash

FOLDER=Path('results/transient/blade_count')
HERE=Path('investigations/compressor_calibration')

def check():
    a=read_result(ROOT/FOLDER/'restored/cycle.json.gz');b=read_result(ROOT/FOLDER/'tighter/cycle.json.gz')
    for name,r in (('restored',a),('tighter',b)):
        s=json.loads((ROOT/FOLDER/name/'summary.json').read_text())
        assert s['model_sha256']==model_hash(),'Different physical equations'
        assert r['feasible'] and r['audits']['forward_integrations']==1
        assert r['audits']['species_kg']<1e-4 and r['audits']['energy_MJ']<.01
    for section,values in a['inputs'].items():
        for k,v in values.items():
            if section=='design' and k in ('rtol','max_step_s'):continue
            assert b['inputs'][section][k]==v,(section,k)
    assert b['inputs']['design']['rtol']<a['inputs']['design']['rtol']
    assert b['inputs']['design']['max_step_s']<a['inputs']['design']['max_step_s']
    shift=b['operating_payoff_days']-a['operating_payoff_days']
    assert abs(shift)<.001,'Resolution change exceeds 0.001 day'
    h=b['history'];d=b['inputs']['design'];t=np.asarray(b['time_s']);burn=abs(t)<d['burn_s']/2
    ratio=float(min(np.asarray(h['feed_capacity_kg_s'])[burn])/(b['hardware']['propellant_reference_kg']/d['burn_s']))
    incoming=sum(b['ledger']['in_'+s][-1] for s in ('N2','O2','Ar'))
    capture=1-b['closure']['missed_capture_kg']/(incoming+b['closure']['missed_capture_kg'])
    assert capture>=1-d['capture_tolerance'] and ratio>1
    return dict(status='passed',kind='bounded initial-state restoration, not a new optimum',
        payoff_days=b['operating_payoff_days'],replay_change_days=shift,dry_kg=b['dry_kg'],
        capture_fraction=capture,minimum_feed_ratio=ratio,pump_lead_s=d['pump_lead_s'],
        initial_reserve_kg=d['gas_reserve_kg'],initial_reserve_K=d['gas_initial_K'])

def freeze():
    manifest=ROOT/HERE/'checkpoint_manifest.json';archive=ROOT/HERE/'primary_source.zip'
    if manifest.exists() or archive.exists():raise FileExistsError('Evidence is immutable')
    report=check()
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in sorted((ROOT/'atmo_scoops').rglob('*.py')):
            i=zipfile.ZipInfo(p.relative_to(ROOT).as_posix(),date_time=(1980,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED
            z.writestr(i,p.read_bytes())
    files={str(p.relative_to(ROOT)):digest(p) for p in (ROOT/FOLDER).rglob('*')
           if p.is_file() and p.name in ('config.json','summary.json','input.json','correction.json')}
    for name in ('restored','tighter'):
        p=ROOT/FOLDER/name/'cycle.json.gz';files[str(p.relative_to(ROOT))]=digest(p)
    data=dict(canonical_equation_sha256=model_hash(),environment=environment(),
        source_files={str(archive.relative_to(ROOT)):digest(archive)},
        checkpoints={str(FOLDER):dict(original_validation=report,artifact_files=files)},
        meaning='Historical correction checkpoint; never grants current-equation replay')
    manifest.write_text(json.dumps(data,indent=2)+'\n');return report

if __name__=='__main__':
    import sys
    print(json.dumps(freeze() if '--freeze' in sys.argv else check(),indent=2))
