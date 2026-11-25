import json,time,hashlib
from pathlib import Path
import numpy as np
from atmo_scoops.transient.property_table import Table,PATH

def run():
    table=Table();derivative=table.s.partial_derivative(1,0)
    rng=np.random.default_rng(73);T=rng.uniform(200,2000,1000);lp=rng.uniform(table.lp[0],table.lp[-1],1000)
    slow=table.s.ev(T,lp,dx=1);fast=derivative(T,lp,grid=False)
    assert np.array_equal(slow,fast)
    def elapsed(function):
        samples=[]
        for _ in range(5):
            start=time.perf_counter()
            for t,p in zip(T,lp):function(t,p)
            samples.append(time.perf_counter()-start)
        return float(np.median(samples))
    old=elapsed(lambda t,p:table.s.ev(t,p,dx=1));new=elapsed(lambda t,p:derivative(t,p,grid=False))
    result=dict(seed=73,points=1000,repeats=5,exact_equal=True,maximum_derivative_error=0.,old_median_s=old,new_median_s=new,speedup=old/new,
        table_sha256=hashlib.sha256(PATH.read_bytes()).hexdigest(),scope='Same spline coefficients and scalar evaluations. Wall time is machine/load dependent; no change to gas properties or Newton stopping tolerances.')
    Path('investigations/property_spline/benchmark.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
if __name__=='__main__':run()
