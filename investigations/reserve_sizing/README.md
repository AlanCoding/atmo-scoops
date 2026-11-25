# Deriving the valve-only reserve from the burn and refill schedule

This investigation replaces an externally fixed 125 m reserve with an internal
sizing calculation. It produces a **106.38 m reserve** that passes the complete
cycle constraints. This is a derived feasible design, not a globally optimal
partition. The frozen v1.0.1 publication is unchanged; the comparison baseline is
the later 279.04-day dynamic-shear exploratory cycle.

## Result

| Quantity | 125 m source | Derived reserve |
|---|---:|---:|
| Reserve depth | 125.00 m | 106.38 m |
| Reserve gas volume | 87,300.5 m³ | 74,136.3 m³ |
| Main receiver gas volume | 73,589.5 m³ | 86,753.8 m³ |
| Starting reserve gas | 4,158.27 kg | 2,951.42 kg |
| Gas consumed by thrust | 3,424.30 kg | 3,424.30 kg |
| Minimum reserve inventory | 2,552.89 kg | 1,396.86 kg |
| Minimum feed capacity / demand | 1.662 | 1.022 |
| Valve opening, relative to perigee | −38.62 s | −57.11 s |
| Pressure at opening | 2,420.3 Pa | 1,419.6 Pa |
| Peak main-receiver pressure | 5,740.9 Pa | 4,993.1 Pa |
| New liquid per cycle | 3,565.99 kg | 3,566.22 kg |
| Dry mass | 13,514.16 t | 13,515.19 t |
| Operating-orbit mass payoff | 279.044 days | about 279.047 days |

The reserve starts with **less gas than a complete burn consumes**. Refill during
thrust supplies the difference and restores the preload; net valve transfer is
about 3,424.28 kg. The initial tank need not carry a whole burn's propellant in
addition to residual feed inventory. The pressure-triggered connection has the
existing finite 4 m² area, and the thruster feed path has the existing 1 m² area.
No booster or high-pressure storage is introduced.

The combined main-plus-reserve fluid capacity is unchanged: moving the partition
reallocates the same available space. Packages remain ahead of the reserve and
are charged once. Perigee stays 85.09807 km; diameter, L/D and 2000 km apogee stay
fixed. **99.976% admission** passes the existing 99.9% criterion. This is admission
of incident air, not conversion of all incident air to saleable liquid. The lower
working pressure is an integrated result of the smaller cyclic preload, not an
independent command. The structural rating is unchanged.

The payoff change is negligible. This partition primarily removes about 1.21 t
of initial *wet gas* and relocates storage; it barely changes the 13,515 t dry
hardware. It does not remove the momentum of newly captured air or the energy
and mass of reboost equipment. Further pressure/batch sizing remains #22.

![Reserve, receiver and finite feed histories](reserve.png)

## Reduced sizing equations

Use the saved cycle as an explicit boundary contract: gas delivered to the main
receiver, its temperature history, the burn demand and the states at valve
isolation. During pre-catch withdrawal the reserve is a well-mixed adiabatic
vessel. Variable caloric properties are retained:

`m_r(t) = m_r0 − m_dot_prop (t − t_burn_start)`

`s°(T_r) − R ln(T_r) = s°(T_r0) − R ln(T_r0) + R ln(m_r/m_r0)`.

This is constant ideal-mixture specific entropy at changing density; it does not
assume constant gamma or isothermal blowdown. Convert mass and temperature to
pressure, and use the primary finite-orifice equation to calculate available
feed flow. Reconstruct the hypothetical pre-valve main inventory from its saved
mass plus cumulative valve transfer. Catch occurs when that main pressure reaches
the declining reserve pressure.

At valve isolation, the periodic reserve inventory has the reduced estimate

`m_r0 = m_fresh_remaining (V_r/V_main) (T_main/T_r) (P_r/P_main)`.

The pressure ratio retains the saved finite-valve departure from exact equality.
This gives preload for each trial partition; it does not require the user to
specify reserve length. A bracketed scalar root over 80–140 m chooses a nominal
5% pre-catch feed margin. It runs no full gas/compressor cycles. The source
partition reconstructs its preload and catch time; the changed partition gets a
new full-cycle check rather than being accepted from that reconstruction.

The final coupled minimum margin is **2.18%, not 5%**. Finite post-catch transfer
and the restored initial temperature are not identical to the reduced boundary
contract. This is a useful measured correction, not a robust manufacturing or
atmosphere margin. Robust sizing remains #19; no minimum feasible length or
unique mass optimum is claimed.

## Physical rejection and explicit closure restoration

An initial 100 m test, with preload scaled by reserve volume, appears to pay off
in 254 days but fails to replace **350.74 kg** of gas. That number is invalid as a
repeat-cycle payoff. Two state perturbations measured mass/temperature response.
The scaled closure Jacobian has condition number 3.86, using mass coordinate
1000 kg, temperature coordinate 100 K, mass residual 100 kg and energy residual
10 MJ. The condition number depends on these declared scales.

Correcting the 100 m preload uncovers a real feed limit: minimum capacity falls
to 0.835 of demand and the pass misses 0.723% of required impulse. Its simulation
completed and conserved mass/energy; the hardware is insufficient at that state.
A negative feed margin is not numerical instability.

The internally sized 106.38 m candidate initially supplies full thrust but has
−19.12 kg and +6.59 MJ reserve closure error. One **external**, measured-Jacobian
correction changes preload by −43.96 kg and starting temperature by +3.38 K.
It predicts the working pressure before running the validation cycle. The result
passes every original constraint, with total reserve mass error −0.0160 kg,
reserve energy error +0.4766 MJ and full required impulse. All five rack closures,
battery, warm storage, capture, pressure/temperature and conservation limits are
checked. No constraint tolerance is loosened.

Working fill pressure is a derived quantity in this reserve study. Its acceptance
target is predicted from measured sensitivities before validation; it is not
optimized to claim more collection. Changing that reporting target never changes
the primary flow equations. More complete pressure sizing is explicitly #22.

## Evidence and reproduction

Each candidate is a single forward cycle with fixed installed hardware. State
corrections are visible new outer inputs, not hidden repeated-cycle shooting.
[Comparison](../../results/transient/reserve_sizing/comparison.json),
[sizing](../../results/transient/reserve_sizing/reduced/sizing.json), and
[closure correction](../../results/transient/reserve_sizing/restored1/correction.json)
retain inputs, failures, events and numerical budgets. Large exploratory histories
are ignored; the selected tighter replay is retained separately.

All trials have a 300 s wall-time and 250,000 RHS-evaluation cap. Two initial
concurrent derivative workers exited externally with status 143 and no trajectory;
the cause was not established. They were retried serially and completed. This is
recorded in the execution log and is not hidden as a physical rejection. Completed
ordinary trials take about 156–163 s each. No large constrained search is needed
for this internal sizing step.

Run from the repository root with `PYTHONPATH=.` and the local venv:

```sh
export PYTHONPATH=. OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
.venv/bin/python investigations/reserve_sizing/trial.py --depth 100 --output results/transient/reserve_sizing/depth100
.venv/bin/python investigations/reserve_sizing/trial.py --depth 100 --mass-delta -100 --output results/transient/reserve_sizing/depth100_mass
.venv/bin/python investigations/reserve_sizing/trial.py --depth 100 --temperature-delta 10 --output results/transient/reserve_sizing/depth100_temperature
.venv/bin/python investigations/reserve_sizing/trial.py --depth 100 --mass-delta -704.1794256883927 --temperature-delta 4.774631295059457 --output results/transient/reserve_sizing/depth100_corrected
.venv/bin/python investigations/reserve_sizing/reduced.py
.venv/bin/python investigations/reserve_sizing/trial.py --config results/transient/reserve_sizing/reduced/config.json --output results/transient/reserve_sizing/reduced_cycle
.venv/bin/python investigations/reserve_sizing/correct.py --source results/transient/reserve_sizing/reduced_cycle --output results/transient/reserve_sizing/restored1
.venv/bin/python investigations/reserve_sizing/trial.py --config results/transient/reserve_sizing/restored1/config.json --output results/transient/reserve_sizing/restored1
.venv/bin/python investigations/reserve_sizing/trial.py --config results/transient/reserve_sizing/restored1/config.json --tight --output results/transient/reserve_sizing/replay
.venv/bin/python investigations/reserve_sizing/report.py
```

Use one numerical worker at a time; set `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1`.
The reduced calculation is tested against the source preload/catch and the
100–110 m feed/volume trade. The main cycle remains the acceptance referee.

The independent replay uses rtol=10⁻⁹ and maximum step 2.5 s, versus 10⁻⁸ and 5 s for the selected ordinary run. It passes all original constraints at **279.0473719 days**, a change of +0.0000399 days. Its total reserve mass error is −0.01556 kg and energy error +0.47639 MJ. It uses 229,624 RHS evaluations and 245 s. The [checkpoint audit](../../results/transient/reserve_sizing/checkpoint.json) checks the physical-code hash, identical physical inputs, tighter numerical settings, full constraints and feed margin. Seven completed forward cycles and two interrupted/retried attempts are recorded. No global optimizer termination is claimed by this internally derived sizing method.
