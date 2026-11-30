import copy,gzip,json
import numpy as np
import pytest
from investigations.model_evidence.fixtures import compact,entries,read_regression,verify_replacement,ROOT,sha

def test_compaction_preserves_integrated_evidence_and_exact_extrema():
 t=np.linspace(-300,1500,10001);wave=np.sin(t/17.)
 r=dict(time_s=t.tolist(),inputs=dict(design=dict(burn_s=300.,pump_stop_s=200.),capabilities=dict(tank_heat_W=1.,carnot_fraction=.2)),
        history=dict(warm_K=(300+wave).tolist(),load_MW=(4+wave).tolist()),ledger={'work':np.cumsum(wave).tolist()},
        audits={'energy_MJ':1e-10},closure={'rack_K':[.001]},margins={'feed':.05})
 z=compact(r,'source')
 assert len(z['time_s'])<len(t)/3
 for k in ('inputs','audits','closure','margins'):assert z[k]==r[k]
 s=z['_regression_fixture']['full_history_statistics']['history/load_MW']
 assert min(z['history']['load_MW'])==min(r['history']['load_MW'])
 assert max(z['history']['load_MW'])==max(r['history']['load_MW'])
 assert s['integral'][0]==pytest.approx(np.trapezoid(4+wave,t),rel=1e-14)
 assert z['ledger']['work'][-1]==r['ledger']['work'][-1]
 assert z['_regression_fixture']['max_range_normalized_interpolation_error']>=0

def test_all_registered_fixtures_have_exact_metadata_and_frozen_sources():
 for path,e in entries().items():
  r=read_regression(path)
  assert verify_replacement(path,e['original_sha256'])==e
  assert sha(ROOT/e['source_archive'])==e['source_archive_sha256']
  assert r['_regression_fixture']['retained_samples']<r['_regression_fixture']['original_samples']/5
  assert r['audits']['energy_MJ']<.01
  with pytest.raises(ValueError):verify_replacement(path,'wrong original hash')

def test_fixture_tampering_rejected_without_skipping_missing_evidence(tmp_path,monkeypatch):
 import investigations.model_evidence.fixtures as f
 p=tmp_path/'fixture.gz';p.write_bytes(b'changed')
 monkeypatch.setattr(f,'entry',lambda path:dict(fixture=str(p),fixture_sha256='expected',original_sha256='old'))
 with pytest.raises(ValueError,match='changed'):f.read_regression('source')

def test_live_cycle_acceptance_never_accepts_compact_data(monkeypatch):
 import investigations.coupled_sizing.checkpoint as live
 folder=ROOT/'results/transient/coupled_sizing/pressure1025'
 done=json.loads((folder/'termination.json').read_text())
 monkeypatch.setattr(live,'model_hash',lambda:done['model_sha256'])
 monkeypatch.setattr(live,'read_result',read_regression)
 with pytest.raises(ValueError,match='cannot certify'):live.check(folder)

def test_normal_reader_does_not_silently_use_a_compact_fixture():
 from atmo_scoops.transient.io import read_result
 with pytest.raises(FileNotFoundError):read_result('results/transient/coupled_sizing/pressure1025/replay.json.gz')
