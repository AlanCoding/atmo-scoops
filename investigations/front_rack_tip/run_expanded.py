"""Apply one declared family of thermal policies to verified expanded designs."""
import json,hashlib
from pathlib import Path
from atmo_scoops.transient.io import read_result
from investigations.front_rack_tip.guard import Boundary,evaluate_cycle

CASES=dict(pressure='results/transient/coupled_sizing/pressure1025/replay.json.gz',
           length='results/transient/length_sizing/10.4/replay.json.gz',
           apogee='results/transient/apogee_sizing/optimization/replay.json.gz')

def main():
    out={}
    for name,path in CASES.items():
        p=Path(path);r=read_result(path);cases=[]
        for factor in (.03,.1,.3):
            b=Boundary(factor,'Prescribed fraction of free-stream kinetic flux concentrated at the first edge; unresolved inlet boundary')
            row=evaluate_cycle(r,b);cases.append(row)
            print(name,factor,row['physical_payoff_days'],row['objective_days'],row['temperature_margin_K'],flush=True)
        out[name]=dict(source=path,source_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),
            perigee_km=r['inputs']['design']['perigee_km'],length_diameter=r['inputs']['design']['length_diameter'],
            apogee_km=r['inputs']['design']['apogee_km'],cases=cases)
    r=read_result(CASES['pressure'])
    out['resolution']=[evaluate_cycle(r,Boundary(.1,'Same imposed 0.1 scenario; resolution check',nodes=n,step_s=dt)) for n,dt in [(512,.5),(1024,.25)]]
    p=Path('results/transient/expanded_guard');p.mkdir(parents=True,exist_ok=True)
    (p/'screen.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
