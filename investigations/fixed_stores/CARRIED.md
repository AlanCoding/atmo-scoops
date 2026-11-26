# Fixed coolers over consecutive collection passes

The first live-gas cooler case does not sustain its declared thermal sizing
envelope on its second pass. This is a completed calculation with conserved
states, not a numerical timeout. It establishes why a single successful pass
cannot be used as a v1.1 payoff result.

The [first-pass comparison](COUPLED.md) starts the coolant at 290 K and uses the
development reference's initial metal and reserve states. Here the entire base
state and every spatial-solid/coolant state are carried into the next pass.
Only newly produced liquid is offloaded, with its enthalpy, using the existing
operating-orbit bookkeeping. Hardware is identical; no temperature, battery,
rotor or reserve reset is allowed. There is one forward integration per pass.

## The slow-circulation case

The test uses the counted 2 mm tubes, 0.3 m/s nominal tube flow, four 2,500 m²
coolant radiators, and eight lateral solid cells per downstream rack. The
declared local/remote coolant sizing limits are 500/400 K. It requested five
passes and stopped after the second because two non-periodic constraints failed.

| Quantity | First pass | Second pass |
|---|---:|---:|
| New liquid | 3,618.505 kg | 3,629.869 kg |
| Incident gas captured | 99.98065% | 99.98063% |
| Peak local coolant temperature | 496.355 K | **501.326 K** |
| Peak resolved downstream solid temperature | 497.243 K | 502.214 K |
| Receiver pressure minus 5,117.952 Pa fill target | −11.899 Pa | **−135.044 Pa** |
| Reserve inventory change | +10.008 kg | −1.297 kg |
| Reserve energy change | −1.341 MJ | −18.653 MJ |
| Largest local-coolant end/start temperature change | 10.328 K | 0.509 K |
| One-pass craft-mass/product diagnostic | 358.790 days | 357.667 days |
| Accepted periodic or delivered payoff | **Not established** | **Not established** |

The liquid increase is partly redistribution of carried gas inventory, not an
improved repeatable production claim. The reserve remains supplied and collection
does not collapse. The receiver fill target has a ±50 Pa matching tolerance;
its miss is distinct from a pressure-vessel overpressure or collection failure.
Colder downstream metal changes the receiver state and the passive reserve
transfer. A different coolant design will therefore need its own target/perigee
match after thermal recovery is established.

Exceeding 500 K is a failure of this **declared sizing envelope**, not proof that
the water boils. The conservative boiling margin remains 24.55 K and the metal
limit retains 47.79 K. The expansion vessel was sized from simultaneous 500 K
local and 400 K remote fluid states. Actual combined expansion could permit a
different temperature combination, but that requires an explicit pressure/volume
check; this run does not quietly waive its chosen limits.

The rack-2 coolant carries 10.33 K into the second pass and then another 0.51 K
into the next handoff. Recovery is approaching a repeatable state, but its
temperature level matters. Faster coast circulation, more radiator conductance,
or a different conduction distance are meaningful design changes. Resetting
water to 290 K is not.

![Two carried passes and their temperature, receiver and reserve response](carried_slow.png)

## Verification and scope

Both passes complete in approximately 254 s, below the 300 s cap, with fewer
than 210,000 RHS evaluations each. Species residuals are below 4e−11 kg and
energy residuals below 2.4e−8 MJ. Handoffs are checked for exact equality in all
base and coolant coordinates, and installed hardware has an identical hash.
The [immutable evidence](carried_slow_evidence.json) retains the failed margins,
inputs, compact profiles and exact source archive.

Gas-side manifold loss, mechanical joints and deployment/lifetime qualification
remain outside this cooler prototype. The inherited gas-side effective thermal
spacing and compressor map are unchanged assumptions. No publication reference
or accepted payoff is replaced by these calculations.

```sh
.venv/bin/python -m investigations.fixed_stores.coupled_sequence --nodes 8 --output results/transient/fixed_stores/coupled_sequence/slow_n8
MPLCONFIGDIR=/tmp/atmo-mpl .venv/bin/python -m investigations.fixed_stores.sequence_evidence results/transient/fixed_stores/coupled_sequence/slow_n8 carried_slow
```

Completed evidence paths deliberately refuse overwrite.
