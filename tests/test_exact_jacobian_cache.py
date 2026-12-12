import json
import numpy as np
import pytest
from investigations.jacobian_reuse.cache import ExactJacobians


def example(path):
    cache=ExactJacobians(path,{'model':'a','outputs':['objective','closure']})
    req={'inputs':{'parameter':2},'x':[1.]}
    cache.save(req,[1.],[3.,0.],[.01],[[2.],[4.]],['probe'])
    return cache,req


def test_exact_matrix_round_trip_and_mutation_isolation(tmp_path):
    cache,req=example(tmp_path)
    J=cache.load(req,[1.],[3.,0.],[.01],['probe'])
    np.testing.assert_array_equal(J,[[2.],[4.]])
    J[:]=999
    np.testing.assert_array_equal(cache.load(req,[1.],[3.,0.],[.01],['probe']),[[2.],[4.]])


@pytest.mark.parametrize('change',['nearby','values','steps','probe','model','schema','inputs'])
def test_changed_identity_falls_back_instead_of_transporting(tmp_path,change):
    cache,req=example(tmp_path);x=[1.];v=[3.,0.];steps=[.01];probes=['probe']
    if change=='nearby':x=[1.000000001]
    if change=='values':v=[3.,1e-12]
    if change=='steps':steps=[.02]
    if change=='probe':probes=['other']
    if change=='model':cache.context={'model':'b','outputs':['objective','closure']}
    if change=='schema':cache.context={'model':'a','outputs':['closure','objective']}
    if change=='inputs':req={'inputs':{'parameter':3},'x':[1.]}
    assert cache.load(req,x,v,steps,probes) is None
    assert cache.events[-1]['decision']=='fresh'


def test_corrupt_matrix_falls_back(tmp_path):
    cache,req=example(tmp_path);path=cache.filename(req)
    body=json.loads(path.read_text());body['jacobian'][0][0]=100
    path.write_text(json.dumps(body))
    assert cache.load(req,[1.],[3.,0.],[.01],['probe']) is None
    assert cache.events[-1]['reason']=='content checksum'


@pytest.mark.parametrize('text',['null','{broken'])
def test_invalid_cache_document_falls_back(tmp_path,text):
    cache,req=example(tmp_path)
    cache.filename(req).write_text(text)
    assert cache.load(req,[1.],[3.,0.],[.01],['probe']) is None
    assert cache.events[-1]['decision']=='fresh'
