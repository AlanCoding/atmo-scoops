"""Conditional edge-temperature gate for full-cycle candidates.

The boundary factor is mandatory metadata, not a fitted property. A numerical
pass never grants reusable-flight qualification or a new design version.
"""
from dataclasses import asdict,dataclass
import numpy as np
from atmo_scoops.transient.hardware import compile_hardware
from atmo_scoops.transient.inputs import read_config
from .axial import simulate
from .penalty import Policy,score

@dataclass(frozen=True)
class Boundary:
    deposition_fraction: float
    description: str
    conductivity_W_m_K: float=40.
    nodes: int=256
    step_s: float=1.

    def validate(self):
        if not 0<=self.deposition_fraction<=1 or not self.description.strip():
            raise ValueError('An explicitly described heat-deposition scenario is required')
        if self.conductivity_W_m_K<=0 or self.nodes<16 or self.step_s<=0:
            raise ValueError('Invalid solid discretization')

def evaluate_cycle(result,boundary,policy=Policy()):
    boundary.validate();policy.validate()
    if result['inputs']['design']['materials'][0] not in ('SiC','sic'):
        raise ValueError('Axial guard supports the declared SiC front rack only')
    g=result['hardware']['geometry'][0]
    hw=compile_hardware(*read_config(result['inputs']));f=hw['forcing']
    # Full saved hot interval, extended through cooling until the next orbit's
    # atmospheric approach. This is a postprocessor, never a cycle shooting loop.
    t=np.asarray(result['time_s']);phase_end=min(600.,t[-1]);phase_start=max(-300.,t[0])
    grid=np.linspace(phase_start,phase_end,int(np.ceil((phase_end-phase_start)/boundary.step_s))+1)
    bulk=np.interp(grid,t,np.asarray(result['history']['rack_K'])[:,0])
    incident=.5*np.asarray(f['supply'])/g['frontal_m2']*np.asarray(f['speed'])**2
    flux=np.interp(grid,f['time'],incident)*boundary.deposition_fraction
    a=simulate(grid,bulk,flux,mass_kg=g['mass_kg'],row_length_m=g['rack_depth_m']/g['row_count'],
        edge_area_m2=g['frontal_m2']*(1-g['porosity']),rows=g['row_count'],
        k=boundary.conductivity_W_m_K,nodes=boundary.nodes,dt=boundary.step_s)
    s=score(result['diagnostic_payoff_days'],a['maximum_edge_K'],policy)
    return dict(**s,boundary=asdict(boundary),cycle_feasible=bool(result['feasible']),
        conditional_candidate_feasible=bool(result['feasible'] and s['thermal_feasible']),
        flight_qualified=False,design_version_promoted=False,
        heat_budget_clipped_steps=a['heat_budget_clipped_steps'],redistributed_J=a['redistributed_J'],
        maximum_energy_residual_J=a['maximum_energy_residual_J'],bulk_peak_K=a['maximum_bulk_K'],
        meaning='Conditional numerical gate; imposed edge deposition is not a reacting-inlet prediction')
