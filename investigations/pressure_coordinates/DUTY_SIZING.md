# Pressure and batch are different compressor-sizing directions

This is a completed **subsystem milestone within open issue #22**, not a new
spacecraft or a converged full-system search. The frozen-history duty compiler
uses the latest exploratory cycle, changes pressure/throughput, evaluates real-gas
isentropic compression with the existing efficiency and documented caloric continuation outside HEOS range, then resizes suction,
head and motor ratings separately. It also exposes pressure-wall displacement.
The primary cycle and published design remain unchanged.

## Numerical result

| Incident batch | Receiver pressure scale | Conditional perigee km | Dive compressor mass t | Base compression electricity GJ |
|---:|---:|---:|---:|---:|
| ×1.0 | ×1.0 | 85.0981 | 922.21 | 4.910 |
| ×1.0 | ×1.1 | 85.0981 | 936.57 | 5.056 |
| ×1.1 | ×1.1 | 84.5477 | 928.72 | 5.401 |
| ×1.5 | ×1.5 | 82.7588 | 954.74 | 7.364 |

The pressure-only direction adds specific work without adding collected mass.
By contrast, if mass flow and gas density increase together at fixed temperature,
`Q = m_dot / rho` stays the same. With nearly unchanged pressure ratios, specific
compression work stays nearly the same too. Motors carry greater power, while
the large low-pressure flow machinery does not grow in proportion to the batch.
Here +50% batch increases the conditional dive-compressor mass only **3.53%**.
This is the engineering reason to retain separate suction/head/power coordinates.
It is not evidence that the whole craft can collect that batch or survive its
column-matched altitude.

## Explicit assumptions and construction

For batch factor b and terminal pressure factor s, impose stage-pressure factors
`a_i = b (s/b)^(i/4)`, i=0…4. This preserves a declared logarithmic pressure
allocation; it is not an optimized allocation. Frozen temperatures, gas fractions
and timing come from the source. The perturbed mass flow is b times the saved
flow. Real-gas isentropic work with efficiency is evaluated at each new pressure
pair. Required suction, head and compression motor power are independent maxima,
not assumed to peak simultaneously.

Installed Q/H/P retain the reference ratio of rating to required maximum for
each quantity. Existing `bank_mass` charges modules, aerodynamic rows, structure,
rotor inertia and motors. Integer module/row choices are recorded; a later local
optimizer must hold a topology fixed and compare adjacent choices separately.
No derivative through `ceil()` is presented as a smooth design gradient.

The time grid covers −300 s to pump cutoff with 401 points plus the four saved
peak-flow times. Values are interpolated from the saved adaptive history; gas
flow below 10⁻⁸ kg/s is excluded from duty maxima. Doubling to 801 points changes energy by 0.000214% and mass by less than 0.000001%; the check is stored in
[duty_sizing.json](duty_sizing.json). These are subsystem duty integrals, not a
replacement for the primary cycle's exact energy ledger.

The orbits use the existing bracketed incident-column root. Density does not
scale perfectly uniformly along a changed orbit; using the same normalized
history is another reduction to validate. Increasing pressure does not itself
change the incident column.

## Vessel-volume debit

For each closed chamber and reserve, calculate the existing thickness prescription
and first-order inward metal volume `A_barrel t_barrel + A_heads t_heads`.
Only shell metal displaces gas; support factors and dry-mass margin do not become
an imaginary uniform inward layer. This ledger uses the existing vessel envelope
as an outer envelope for this **inward-placement scenario**. The current 30 m dimension is called an internal bore, and there is a separate 0.85 m radial packaging allowance. Before integrating the debit, explicitly allocate the shells: if that allowance already accommodates them, subtracting them inward as well would double-count space. The current ledger does not resolve that placement. The active compiler leaves fluid volume unchanged when rating rises; this screen exposes the metal volume that must fit somewhere.

At the reference, the proposed inward debits are 13.63 m³ for the main receiver and 17.67 m³ for the reserve, compared with fluid volumes of 73,589.51 and 87,300.54 m³. All five closed-vessel debits total 55.53 m³. Head/barrel thin-wall ratios are small. The calculation rejects
thickness exceeding 5% of the head depth or barrel radius and records the head
ratio so approximation error remains visible. This is a first-order displacement
estimate, not buckling or pressure-vessel certification. It has **not yet been
subtracted by the active transient compiler**; doing that requires a new physical
baseline and independent replay. The file reports both old fluid capacity and the
capacity after the proposed wall debit, without claiming the latter was simulated.

## Remaining integration gate

The saved history is a boundary contract, not a solution for the resized craft.
New gas temperatures, finite-rack heat transfer, friction electricity, coast
processing, scheduled power, packaging and reserve/fill closure must all be
recomputed. In particular, a larger batch cannot be injected into an unchanged
receiver without checking inventory and temperature. No full-cycle configuration
or payoff is exported from this partial compiler, and #22 stays open.

Reproduction:

```sh
PYTHONPATH=. OPENBLAS_NUM_THREADS=1 .venv/bin/python investigations/pressure_coordinates/duty_sizing.py
.venv/bin/python -m pytest -q tests/test_pressure_duty_sizing.py
```

Tests verify the density/throughput cancellation, pressure-only head penalty and
shell-volume scaling. Exact four-block ratings, topology and displacement are in
the saved JSON. Thermodynamic method and hardware provenance remain those of
[the compressor dossier](../../modeling/compressor/README.md).
