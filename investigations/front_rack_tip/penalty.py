"""Explicit design preference in days, not an alteration of physical payoff."""
from dataclasses import dataclass,asdict
import math

@dataclass(frozen=True)
class Policy:
    onset_K: float=900.
    limit_K: float=1000.
    weight_days: float=1.
    continuation_fraction: float=1e-4
    def validate(self):
        if not all(math.isfinite(v) for v in asdict(self).values()):raise ValueError('Nonfinite policy')
        if not 0<self.onset_K<self.limit_K or self.weight_days<=0 or not 0<self.continuation_fraction<.1:raise ValueError('Invalid thermal penalty policy')

def score(physical_days,edge_K,policy=Policy()):
    policy.validate()
    if not math.isfinite(physical_days) or physical_days<=0 or not math.isfinite(edge_K) or edge_K<=0:raise ValueError('Invalid objective/state')
    width=policy.limit_K-policy.onset_K;z=max(0.,(edge_K-policy.onset_K)/width)
    cut=1-policy.continuation_fraction
    if z<=cut:
        penalty=policy.weight_days*(z/(1-z))**2
        derivative=policy.weight_days*2*z/(1-z)**3/width
    else:
        # Finite C1 convex continuation for infeasible solver probes. The hard
        # temperature inequality remains separate and rejects the boundary.
        eps=policy.continuation_fraction;u=z-cut
        v=(cut/eps)**2;first=2*cut/eps**3;second=2*(1+2*cut)/eps**4
        penalty=policy.weight_days*(v+first*u+.5*second*u*u)
        derivative=policy.weight_days*(first+second*u)/width
    return dict(physical_payoff_days=physical_days,temperature_penalty_days=penalty,
        objective_days=physical_days+penalty,temperature_margin_K=policy.limit_K-edge_K,
        thermal_feasible=edge_K<policy.limit_K,penalty_derivative_days_K=derivative,
        numerical_continuation=z>cut,policy=asdict(policy))
