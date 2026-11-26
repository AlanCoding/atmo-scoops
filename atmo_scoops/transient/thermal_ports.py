"""Conservative interface for an explicitly selected rack-cooling sidecar.

The default spacecraft has no sidecar. An investigation can supply finite
coolant/spatial-solid states without replacing the gas equations or granting
unpaid electricity. Base rack energies remain in the normal forty-state layout;
additional spatial coordinates must not count the same solid energy twice.
"""
from dataclasses import dataclass
from typing import Protocol
import numpy as np


@dataclass
class CoolingRates:
    state_MW: np.ndarray
    rack_removed_W: np.ndarray
    radiation_W: float
    details: dict


class RackCooling(Protocol):
    """Prepared component: hardware is compiled before integration, once.

    `prepare` returns an explicit hardware copy with its additions debited.
    `initial_state` and carry use MJ coordinates. `energy_MJ` counts only energy
    not already represented by the five base rack-energy states. The derivative
    counterpart provides an instantaneous port-balance audit. `assess` returns
    dimensionless closure and signed physical margins; a component cannot bypass
    cycle closure by omitting its internal temperatures.
    """
    state_size: int
    fixed_racks: tuple

    def prepare(self, design, capabilities, hardware): ...
    def initial_state(self, rack_energy_MJ): ...
    def validate_state(self, state): ...
    def rack_temperatures(self, rack_energy_MJ, state, default_K): ...
    def power_request_W(self, t, rack_energy_MJ, state): ...
    def rates(self,t,rack_energy_MJ,state,gas_K,gas_heat_W,allocated_W): ...
    def energy_MJ(self, state): ...
    def energy_rate_MW(self, derivative): ...
    def event_times_s(self): ...
    def assess(self, times, rack_states, extra_states, diagnostics): ...
    def describe(self): ...


def validate_ports(network, rates, paid_W):
    change=np.asarray(rates.state_MW,dtype=float)
    removed=np.asarray(rates.rack_removed_W,dtype=float)
    if change.shape!=(network.state_size,) or removed.shape!=(5,):
        raise ValueError('Thermal port derivative shape mismatch')
    if not np.isfinite(change).all() or not np.isfinite(removed).all() or not np.isfinite(rates.radiation_W):
        raise ValueError('Nonfinite thermal port')
    for i in set(range(5))-set(network.fixed_racks):
        if removed[i]!=0:raise ValueError('Cooling port connected to an undeclared rack')
    residual=network.energy_rate_MW(change)*1e6-sum(removed)-paid_W+rates.radiation_W
    scale=max(1.,abs(paid_W),sum(abs(removed)),abs(rates.radiation_W))
    if abs(residual)>1e-8*scale:
        raise ValueError(f'Thermal extension violates instantaneous energy balance: {residual:g} W')
    return residual
