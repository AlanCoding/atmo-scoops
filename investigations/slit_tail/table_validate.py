"""Independent direct-HEOS checks for interpolated isentropic work and slope."""
import hashlib,json,time
from pathlib import Path
import numpy as np
from atmo_scoops.transient.thermo import properties,Y
from investigations.model_evidence.archive import environment


def main():
    rng=np.random.default_rng(1415);th=properties();rows=[];start=time.monotonic()
    for _ in range(600):
        T=rng.uniform(210,1200);p1=10**rng.uniform(-2,5);ratio=np.exp(rng.uniform(.001,np.log(min(30,2e6/p1))))
        p2=p1*ratio;_,s,h=th.mixture(tuple(Y));target=np.interp(T,th.T,s)+float(Y@th.R)*np.log(ratio);seed=np.interp(target,s,th.T)
        if seed>1900:continue
        values=[]
        for mode in (False,True):
            th.table_enabled=mode
            work=th.compression(T,p1,p2,Y,.75);epsilon=1e-4
            slope=(th.compression(T,p1*np.exp(epsilon),p2,Y,.75)-th.compression(T,p1*np.exp(-epsilon),p2,Y,.75))/(2*epsilon)
            values.append((work,slope))
        direct,table=values
        rows.append(dict(T_K=T,inlet_Pa=p1,outlet_Pa=p2,direct_J_kg=direct[0],table_J_kg=table[0],
                         relative_work=abs(table[0]-direct[0])/direct[0],absolute_work=abs(table[0]-direct[0]),
                         relative_log_pressure_slope=abs(table[1]-direct[1])/max(abs(direct[1]),1.)))
    th.table_enabled=False
    result=dict(seed=1415,points=len(rows),seconds=time.monotonic()-start,
        maximum_relative_work=max(r['relative_work'] for r in rows),maximum_absolute_work_J_kg=max(r['absolute_work'] for r in rows),
        maximum_relative_log_pressure_slope=max(r['relative_log_pressure_slope'] for r in rows),
        worst_work=max(rows,key=lambda r:r['relative_work']),worst_slope=max(rows,key=lambda r:r['relative_log_pressure_slope']),
        environment=environment(),table_sha256=hashlib.sha256(Path('results/properties/air_heos.npz').read_bytes()).hexdigest(),
        scope='Sampled-domain numerical comparison, not a uniform certified error bound or new fluid EOS.')
    Path('investigations/slit_tail/table_validation.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
