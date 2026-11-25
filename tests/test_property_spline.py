import numpy as np
from atmo_scoops.transient.property_table import Table


def test_precomputed_entropy_derivative_is_exact():
    table=Table();rng=np.random.default_rng(73)
    T=rng.uniform(200,2000,1000);lp=rng.uniform(table.lp[0],table.lp[-1],1000)
    old=table.s.ev(T,lp,dx=1)
    assert np.array_equal(old,table.dsdT(T,lp,grid=False))


def test_compression_work_preserves_old_newton_path():
    fast=Table();old=Table()
    old.dsdT=lambda t,p,grid=False:old.s.ev(t,p,dx=1)
    rng=np.random.default_rng(74)
    for _ in range(100):
        T=rng.uniform(210,1000);p=10**rng.uniform(-3,5);ratio=rng.uniform(1.001,8)
        seed=T*ratio**.286
        assert fast.work(T,p,p*ratio,seed,.73)==old.work(T,p,p*ratio,seed,.73)
