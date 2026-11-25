import json
from pathlib import Path
import pytest
from investigations.model_evidence.archive import historical_check,digest,MANIFEST

def test_historical_artifact_tampering_is_rejected(tmp_path):
    (tmp_path/'source.zip').write_bytes(b'source');(tmp_path/'cycle.json').write_bytes(b'result')
    manifest=dict(canonical_equation_sha256='old',source_files={'source.zip':digest(tmp_path/'source.zip')},
        checkpoints={'case':dict(original_validation={'status':'passed'},artifact_files={'cycle.json':digest(tmp_path/'cycle.json')})})
    p=tmp_path/'manifest.json';p.write_text(json.dumps(manifest))
    r=historical_check('case',root=tmp_path,manifest_path=p)
    assert r['status']=='passed' and not r['current_equation_replay']
    (tmp_path/'cycle.json').write_bytes(b'changed')
    with pytest.raises(ValueError,match='changed'):historical_check('case',root=tmp_path,manifest_path=p)

def test_current_acceptance_still_rejects_changed_equations(monkeypatch):
    import investigations.coupled_sizing.checkpoint as live
    monkeypatch.setattr(live,'model_hash',lambda:'different physical model')
    with pytest.raises(AssertionError,match='Different physical model'):
        live.check('results/transient/coupled_sizing/pressure1025')

def test_all_frozen_checkpoints_are_integrity_checked():
    data=json.loads(MANIFEST.read_text())
    assert len(data['checkpoints'])==6
    assert 'pymsis' in data['environment']
    for folder in data['checkpoints']:
        r=historical_check(folder)
        assert r['status']=='passed' and not r['current_equation_replay']

def test_equation_hash_tracks_selected_source_bytes(tmp_path):
    from investigations.length_sizing.provenance import equation_hash
    p=tmp_path/'atmo_scoops';p.mkdir();(p/'__init__.py').write_text('a=1\n')
    first=equation_hash(p)
    (p/'__init__.py').write_text('a=2\n')
    assert equation_hash(p)!=first
