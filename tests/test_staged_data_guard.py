from tools.check_staged_data import LIMIT, allowed, rejection


def test_compact_evidence_and_small_images_are_allowed():
    assert rejection('investigations/example/selected.json', 100, b'{"inputs":{},"closure":{},"feasible":true}') is None
    assert rejection('docs/images/reference.png', LIMIT) is None


def test_full_history_is_rejected_even_when_small():
    import gzip
    assert rejection('investigations/example/named_result.json', 100, b'{"time_s":[0,1],"history":{"rack_K":[]}}')
    assert rejection('results/transient/example/named.json.gz', 100)
    payload=gzip.compress(b'{"time_s":[0,1],"history":{"rack_K":[]}}')
    assert rejection('investigations/example/named_result.json.gz', len(payload), payload)
    compact=gzip.compress(b'{"feasible":true,"closure":{}}')
    assert rejection('investigations/example/summary.json.gz', len(compact), compact) is None


def test_large_files_and_caches_are_rejected():
    assert rejection('docs/images/new.png', LIMIT+1)
    assert rejection('investigations/example/eval_deadbeef.json', 10)
    assert rejection('sample.prof', 10)
    assert rejection('.local-artifacts/result.txt', 10)


def test_exception_requires_exact_blob_and_reason():
    assert allowed({'git_blob':'abc','reason':'Reviewed regression fixture'}, 'abc')
    assert not allowed({'git_blob':'abc','reason':'Reviewed regression fixture'}, 'def')
    assert not allowed({'git_blob':'abc','reason':''}, 'abc')


def test_checks_staged_bytes_not_unstaged_working_copy(tmp_path):
    import json
    from pathlib import Path
    import subprocess
    import sys
    script=Path('tools/check_staged_data.py').resolve()
    def git(*args):
        return subprocess.check_output(['git',*args],cwd=tmp_path,stderr=subprocess.DEVNULL).decode().strip()
    git('init','-q')
    p=tmp_path/'payload.bin';p.write_bytes(b'x'*(LIMIT+1));git('add','payload.bin')
    oid=git('rev-parse',':payload.bin');p.write_bytes(b'small unstaged replacement')
    rejected=subprocess.run([sys.executable,str(script)],cwd=tmp_path,capture_output=True,text=True)
    assert rejected.returncode==1 and '1,048,577' in rejected.stderr
    # An explicitly staged, content-addressed exception permits that one blob.
    (tmp_path/'tools').mkdir()
    (tmp_path/'tools/repository_data_exceptions.json').write_text(json.dumps({'payload.bin':{'git_blob':oid,'reason':'test fixture'}}))
    git('add','tools/repository_data_exceptions.json')
    accepted=subprocess.run([sys.executable,str(script)],cwd=tmp_path,capture_output=True,text=True)
    assert accepted.returncode==0
