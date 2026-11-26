"""Explicit component cycles with counted coolant paths and manifolds."""
import argparse
from dataclasses import replace
import hashlib
import json
from pathlib import Path
import signal
import time
import numpy as np
from atmo_scoops.transient.io import read_result
from .model import Channel, Water, simulate
from .routing import Routing, calculate, thermal_geometry
from .run import SOURCE


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--cycles',type=int,default=8)
    parser.add_argument('--nodes',type=int,default=30)
    parser.add_argument('--rtol',type=float,default=2e-7)
    parser.add_argument('--speed',type=float,default=.3)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    if not 1<=args.cycles<=10 or not 8<=args.nodes<=120:
        parser.error('Bounded component sequence: 1–10 cycles, 8–120 cells')
    if (args.output/'summary.json').exists():raise FileExistsError('Preserve completed evidence')
    args.output.mkdir(parents=True,exist_ok=True)
    def timeout(*unused):raise TimeoutError('300-second per-component integration cap')
    signal.signal(signal.SIGALRM,timeout)
    source=read_result(SOURCE);times=np.asarray(source['time_s'])
    heat=np.maximum(source['history']['heat_MW'],0.)*1e6
    water=Water(5e6);route=replace(Routing(),liquid_speed_m_s=args.speed)
    channel=replace(Channel(),outer_m=route.outer_m,wall_m=route.wall_m,
        pitch_m=route.spine_pitch_m,path_m=route.desired_path_m,liquid_speed_m_s=route.liquid_speed_m_s)
    gs=source['hardware']['geometry'][1:]
    networks=[calculate(g,water,route) for g in gs]
    shapes=[thermal_geometry(g,2500.,channel,water,n) for g,n in zip(gs,networks)]
    states=[None]*4;cycles=[];started=time.monotonic()
    for cycle in range(args.cycles):
        rows=[]
        for j,(g,shape) in enumerate(zip(gs,shapes)):
            signal.alarm(300)
            try:
                r=simulate(times,heat[:,j+1],mass=g['mass_kg'],thickness=g['thickness_m'],
                    area=g['wetted_m2'],initial_K=source['inputs']['design']['rack_initial_K'][j+1],
                    rad_area=2500.,channel=channel,nodes=args.nodes,water=water,rtol=args.rtol,
                    initial_state_MJ=states[j],routed_geometry=shape)
            finally:signal.alarm(0)
            states[j]=r['final_state_MJ']
            t,h=r.pop('time_s'),r.pop('history')
            arrays={k:np.asarray([v[k] for v in h]) for k in h[0]}
            np.savez_compressed(args.output/f'cycle_{cycle+1}_rack_{j+2}.npz',time_s=t,**arrays)
            # 5 MPa is the loop high side. Screen the hottest fluid against the
            # conservative minimum pressure; no all-loop 5 MPa boiling credit.
            lowP=channel.pressure_Pa-r['peak_head_Pa']
            import CoolProp.CoolProp as CP
            sat=float(CP.PropsSI('T','P',lowP,'Q',0,'Water')) if lowP>1e3 else float('nan')
            r.update(rack=j+2,minimum_screen_pressure_Pa=lowP,
                minimum_pressure_boiling_margin_K=sat-r['peak_fluid_K'],
                state_drift_max_MJ=float(np.max(np.abs(np.asarray(states[j])-r['initial_state_MJ']))),
                solid_start_mean_K=float(arrays['solid_mean_K'][0]))
            # Geometry is shared, rather than copied eight times in the archive.
            r.pop('geometry');rows.append(r)
        cycles.append(rows)
        print(json.dumps(dict(cycle=cycle+1,max_drift_MJ=max(r['state_drift_max_MJ'] for r in rows),
            solid_peak_K=[r['peak_solid_K'] for r in rows],
            final_solid_K=[r['final_solid_mean_K'] for r in rows])),flush=True)
    result=dict(source=str(SOURCE),source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        component_sha256={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in
            [Path(__file__),Path(__file__).with_name('routing.py'),Path(__file__).with_name('model.py')]},
        nodes=args.nodes,rtol=args.rtol,geometry=shapes,cycles=cycles,seconds=time.monotonic()-started,
        physical_cycle_changed=False,operating_payoff_days=None,
        scope='Counted routing; finite two-reservoir coolant and transverse solid conduction. Prescribed positive gas heat; no gas coupling, joint qualification, or hatch-removal credit.')
    (args.output/'summary.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n')


if __name__=='__main__':main()
