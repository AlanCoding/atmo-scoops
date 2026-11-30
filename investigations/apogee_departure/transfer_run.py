"""Retain a complete bounded attempt, including unsuccessful return legs."""
from dataclasses import replace
from pathlib import Path
import json,hashlib
import numpy as np
from .transfer import TransferCarrier,TransferLimit,production_state,elements,target_from_state,offload,fly,R_EARTH

HERE=Path(__file__).parent

def main():
    out=HERE/'transfer_results.json'
    if out.exists():raise FileExistsError('Preserve completed evidence')
    c=TransferCarrier();r,v=production_state(c)
    target=dict(a=R_EARTH+2e6,evec=np.zeros(3),normal=elements(r,v)['normal'])
    curves={};rows={}
    def save(label,z):
        idx=np.unique(np.r_[np.arange(0,len(z['time_s']),20),len(z['time_s'])-1])
        curves[label+'_time_s']=z.pop('time_s')[idx];curves[label+'_states']=z.pop('states')[idx]
        rows[label]=z
        print(label,z['status'],z['elapsed_s']/3600,z['mass_consumed'],flush=True)
    a=fly(c,target);save('outbound',a)
    initial,off=offload(a['terminal_state'],c.payload_mass_fraction)
    b=fly(c,target_from_state(r,v),initial=initial,start_s=a['elapsed_s'],already_delivered=c.payload_mass_fraction)
    save('return_fuel05',b)
    finer=fly(replace(c,step_s=20.),target);save('outbound_refined',finer)
    # Same outbound dynamics: reallocate 5% payload to fuel; installed power and
    # wet starting mass stay identical. No extra fuel is inserted at delivery.
    more=replace(c,propellant_mass_fraction=.10,payload_mass_fraction=.30)
    initial,_=offload(a['terminal_state'],more.payload_mass_fraction)
    try:
        z=fly(more,target_from_state(r,v),initial=initial,start_s=a['elapsed_s'],already_delivered=more.payload_mass_fraction)
        save('return_fuel10',z)
    except TransferLimit as exc:
        rows['return_fuel10']=dict(status='resource_cap',diagnostic=exc.diagnostic,
            qualification='Last RHS trial is not an accepted terminal integration state; physical feasibility unresolved.')
        print(rows['return_fuel10'],flush=True)
    archive=HERE/'transfer_curves.npz';np.savez_compressed(archive,**curves)
    report=dict(cases=rows,offload={k:np.asarray(v).tolist() for k,v in off.items()},
        refinement=dict(elapsed_difference_s=finer['elapsed_s']-a['elapsed_s'],mass_difference=finer['mass_consumed']-a['mass_consumed']),
        curve_sha256=hashlib.sha256(archive.read_bytes()).hexdigest(),
        source_sha256={str(HERE/p):hashlib.sha256((HERE/p).read_bytes()).hexdigest() for p in ('transfer.py','transfer_run.py')},
        qualified=False,rendezvous_complete=False,delivered_payoff_days=None,
        rejected_implementation='Unregularized unit-gradient steering failed with required step below floating spacing. Replaced by continuous low-gradient throttling, with power and fuel reduced together.',
        scope='Orbit-shape guidance only; no rendezvous, return closure, complete carrier hardware or delivered-payoff credit.')
    out.write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':main()
