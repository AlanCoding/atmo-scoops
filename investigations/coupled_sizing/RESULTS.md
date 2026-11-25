# A pressure-sized constrained cycle

The +2.5% receiver-pressure family now has a successful SLSQP termination and an
independent tighter replay: **278.55808 days** operating-orbit mass payoff.
This completes the scoped pressure/batch/hardware integration in #22. It is a
local continuation result, not a new published reference or a physical optimum.

| Quantity | Internally sized starting reference | +2.5% pressure, constrained | +5% pressure, restored |
|---|---:|---:|---:|
| Receiver peak, Pa | 4,993.12 | 5,117.92 | 5,242.85 |
| Perigee, km | 85.09807 | 84.99924 | 84.86927 |
| Dry mass, tonnes | 13,515.19 | 13,725.15 | 14,014.77 |
| Net new liquid per pass, kg | 3,566.22 | 3,627.94 | 3,711.94 |
| Operating-orbit payoff, days | 279.04737 | 278.55808 | 277.99561 |
| Total racks, tonnes | 448.07 | 454.80 | 470.48 |
| Dive compressors, tonnes | 922.21 | 923.33 | 924.84 |
| Pressure vessels, tonnes | 255.36 | 260.37 | 265.20 |
| Main receiver gas volume, m³ | 86,753.75 | 86,068.87 | 85,819.17 |
| Derived reserve depth, m | 106.38 | 106.63 | 105.96 |
| Minimum feed capacity / demand | 1.02184 | 1.04438 | 1.04320 |
| Captured fraction | 99.97597% | 99.97044% | 99.97991% |

The +5% point is a restored continuation point, **not another optimized result**,
and has ordinary-resolution validation only. The +2.5% point supplies the full
optimizer/tighter-replay acceptance checkpoint. Pressure raises gas production
and the extensive hardware together; it does not create free throughput. Its
net payoff improvement is modest in this narrow neighborhood.

The +2.5% case starts with 3,035.25 kg in its valve-only reserve and consumes
3,482.77 kg during the burn. The valve first opens at −56.33 s, with reserve
pressure 1,479.36 Pa. Minimum reserve inventory is 1,451.96 kg. Refill during
thrust is present; no booster compressor is introduced. Full state/pressure
histories and the axial packing ledger are retained in the tighter replay.

## Numerical evidence

Four independent probes plus the seed measure a closure Jacobian with condition
number **8.45** in the declared scaled units. The affine proposal is not itself
accepted: its reserve mass closure misses by 0.83 kg. SLSQP evaluates the real
transient, takes one reported iteration / two objective evaluations, and
terminates successfully after correcting that mismatch.

The selected replay halves maximum step (5 to 2.5 s) and tightens relative
tolerance (1e−8 to 1e−9). It passes every original cycle constraint. Payoff changes
by **0.0000407 day**, below the predeclared 0.001-day check. Receiver fill error is
−0.027 Pa; total reserve mass closure is −0.0140 kg and reserve energy closure is
−0.000207 MJ. No capture, species, energy or thermal tolerance was relaxed.
The main replay's material/battery/warm-loop constraints remain the existing
model's checks; they do not establish reacting-inlet or leading-edge life.

Twelve design-cycle integrations completed in this investigation: five seed/probe
cycles, two nonlinear-search cycles, one tighter replay, three +5% continuation
cycles, and one discrete topology trial. There were no failed or timed-out
integrations. The longest was the 272.85 s tighter replay under a 300 s budget.
The full repository validation passed **219 tests** and the eight-case
conservation/resolution plus Kepler audit.

## Bounds and discrete topology

The local search has batch ratio 1.01–1.04 and rack ratio 1.015–1.035 relative to
the source; reserve state can move ±50 kg and ±2 K around its family seed.
**Rack mass reaches the lower continuation bound.** The result does not identify
a physical rack-mass optimum. Perigee is derived from batch and does not touch
the 75–110 km atmosphere-model bracket. Diameter, L/D=10, apogee=2,000 km,
Isp=1,811.98 s, burn duration, material fractions, plate geometry, installed
suction/head allocation, equipment capability assumptions and thermal controls
remain fixed or follow the explicit grouped rule in [the method](README.md).

The continuous family holds bank (module count, row count) at
(1858,35), (422,45), (117,34), (47,30). A **separate** last-bank 29-row trial
completed with the same starting state. It missed periodic reserve mass by
2.07 kg and failed the closure gate. Its diagnostic 278.40-day value is not a
qualified payoff or evidence that this topology is physically worse. Comparing
that neighbor economically requires re-solving its own periodic state. This
exercise verifies the discrete-family boundary; it is not an exhaustive bank
architecture search. Compressor maps and mechanical qualification remain #6.

## Evidence and reproduction

- [Exact comparison and additive mass/volume data](../../results/transient/coupled_sizing/comparison.json).
- [Solver termination](../../results/transient/coupled_sizing/pressure1025/termination.json),
  [selected input](../../results/transient/coupled_sizing/pressure1025/selected_config.json),
  [tighter replay](../../results/transient/coupled_sizing/pressure1025/replay.json.gz).
- [Independent probes and response matrix](../../results/transient/coupled_sizing/pressure1025/response.json).
- [Higher-pressure continuation input](../../results/transient/coupled_sizing/pressure105/selected_config.json)
  and [full ordinary-resolution history](../../results/transient/coupled_sizing/pressure105/selected.json.gz).
- [Separate topology family](../../results/transient/coupled_sizing/neighbor_last_row/family.json)
  and [failed closure record](../../results/transient/coupled_sizing/neighbor_last_row/base.json).

```sh
PYTHONPATH=. .venv/bin/python investigations/coupled_sizing/checkpoint.py results/transient/coupled_sizing/pressure1025
PYTHONPATH=. .venv/bin/python investigations/coupled_sizing/report.py
PYTHONPATH=. .venv/bin/python investigations/coupled_sizing/local.py --folder results/transient/coupled_sizing/pressure1025 --max-evaluations 8
```

Fresh evaluations use `evaluate.py` with the saved family and the desired named
summary's four `x` values. Exact-input caches are regenerable and ignored by Git.
Source-code hashes prevent reuse across changed physical models.
