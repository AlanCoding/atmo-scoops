# Turbulent exterior shear: conditional comparison, not transition prediction

The laminar exterior model is an assumption, not an established flow regime.
The [9 m length investigation](../../investigations/turbulent_skin/RESULTS.md)
reports the actual Reynolds numbers and a comparison with turbulent shear.
These are exterior hull calculations; neither compressor-channel Reynolds
numbers nor the SiC bulk-temperature constraint determine hull transition.

## Definitions and scales

Use boundary-layer-edge quantities, presently approximated by the freestream:

\[
Re_x=\rho_e U_e x/\mu_e,\quad q_e=\rho_e U_e^2/2,\quad
D_f=q_e\pi D\int_0^L c_{f,x}\,dx.
\]

Thus the drag uses one exterior cylindrical surface. A local coefficient at
x=L cannot simply be multiplied by the entire wetted area. Density, speed,
edge temperature and viscosity vary during the orbit; impulse integrates the
instantaneous force over time. Incoming-air impulse remains separate.

At the saved 9 × 540 m candidate's perigee, rho is 1.0551e-5 kg/m³,
U is 7875 m/s, Te is 192.05 K, mu is approximately 1.28e-5 Pa s,
and Re_L is 3.497 million. Re_D is only 58,291; Reynolds number per metre is
6,477. The smaller 135 m candidate has Re_L=151,202. Neither a generic
incompressible transition threshold nor the low density by itself establishes
whether this disturbed, cold-wall, approximately Mach-28 hull stays laminar.

## Implemented reference-enthalpy comparison

[NASA TP-2914, Tauber (1989), §4.2, eqs. 53a–55](https://ntrs.nasa.gov/api/citations/19890017745/downloads/19890017745.pdf)
presents the reference-enthalpy engineering approach and local turbulent
power law. We use its power-law branch, not the subsequent fitted heating
formula for inclined surfaces:

\[
h^*=0.28h_e+0.5h_w+0.22h_{aw},\qquad
h_{aw}=h_e+Pr^{1/3}U_e^2/2,
\]
\[
Re_x^*=\rho^*U_ex/\mu^*,\qquad
c_{f,x,t}=\frac{\rho^*}{\rho_e}\frac{0.0592}{(Re_x^*)^{1/5}}.
\]

At constant pressure, rho*/rho_e=Te/T*. The frozen-air enthalpy table is
inverted for T*, and the existing Sutherland transport approximation gives
mu*. The laminar branch retains its own sqrt(Pr) recovery factor. The
length-average turbulent coefficient is **0.074**, not 0.0592. The code flags
impulse evaluated above Re_L*=1e7, where this power-law branch is not the
report's recommended branch; that flag is zero in this investigation.

The cold-edge and reference-property Reynolds numbers are different quantities.
At 540 m, turbulent Re_L* is only 15,824 and T* about 5259 K. The formal
fully turbulent extrapolation consequently produces *less* total shear than
the existing laminar calculation. We do not credit that as a performance gain.

`skin_model: flat_plate_turbulent_envelope` instead integrates
max(local laminar shear, local turbulent shear) along the hull. This is an
explicit comparison policy, **not a transition criterion or rigorous upper
bound on real drag**. For u=x/L, write the local branches as a u^-1/2 and
b u^-1/5. Their crossover is u_c=min(1,(a/b)^(10/3)), giving

\[
\overline C_f=2a\sqrt{u_c}+\frac{b}{0.8}(1-u_c^{0.8}).
\]

Using max of the two *average* coefficients would omit the laminar forebody
contribution and understate this chosen envelope. The implementation is tested
against independent spatial quadrature and rho^0.8/L^0.8 turbulent scaling.
The crossover location is a mathematical switch, not a predicted transition.
No external wall-heating or skin-temperature capability is added by this option.
The existing lumped-wall experiment remains restricted to its laminar law.

## Evidence limits

[NASA TN D-5089, Hopkins et al. (1969)](https://ntrs.nasa.gov/citations/19690019766)
compares measured hypersonic friction with several compressibility methods.
Its tested Mach range is about 5–7.4. At very cold walls the theories do not
reproduce the wall-temperature trend reliably. This supports using a sensitivity
comparison, not declaring a universal transition boundary or a validated coefficient.

[Goyne, Stalker & Paull (2003), JFM](https://www.cambridge.org/core/journals/journal-of-fluid-mechanics/article/abs/skinfriction-measurements-in-highenthalpy-hypersonic-boundary-layers/66E43D7F66F05F28B4ED96D7392B83FA)
reports measurements spanning laminar, transitional and turbulent conditions,
Mach 4.4–6.7 and stagnation enthalpy 3–13 MJ/kg. Our kinetic energy alone is
about 31 MJ/kg and edge Mach about 28: these measurements do not qualify our
correlation. The reference temperature also puts frozen calorics and Sutherland
viscosity beyond their reliable molecular-air regime. Reacting transport,
wall catalysis, roughness, inlet-lip/shock disturbances and cylindrical
boundary-layer growth are unresolved.

The old 20.7 m reference-property thickness proxy at 540 m is not a physical
compressible boundary-layer solution. Its size relative to the 4.5 m hull
radius is another warning against treating an unwrapped planar screen as
validated cylinder drag.

## Separate high-friction stress case

The investigation also integrates the *uncorrected* mean law
0.074/Re_L^0.2 using edge viscosity. This deliberately removes the compressibility
reduction. It is **not a second qualified Mach-28 prediction and not a guaranteed
upper bound**. Its payoff diagnostic subtracts additional propellant from the
saved new product, retaining old dry mass. No extra battery, solar, warm-loop,
reserve or packing closure is credited. It answers whether a larger friction
penalty could turn the length curve; it cannot select a buildable length.

For approximately constant speed and properties,

\[
D_{f,t}\propto D\rho^{4/5}L^{4/5},\qquad
\frac{D_{f,t}}{\dot m_{in}}\propto\frac{L^{4/5}}{D\rho^{1/5}}.
\]

With useful tank volume and incident density both roughly proportional to L,
specific turbulent friction therefore grows as L^0.6. Unlike the laminar
approximation, this has an eventual length penalty even while perigee decreases.
Whether it overtakes other improvements within any usable length range requires
both a credible shear coefficient and a closed, physically sized cycle.

## Independent transform cross-check

[Jewell's Caltech thesis (2014), §3.1.2.2, eqs. 3.22–3.28](https://shepherd.caltech.edu/EDL/publications/reprints/jewell_thesis.pdf)
gives the Van Driest II friction/Reynolds transforms and discusses their
hypersonic applicability. The worksheet uses those transforms with the same
incompressible 1/5-power law (instead of that thesis's logarithmic local law).
With A=Taw/Te, B=Tw/Te and recovery 0.9:

```text
k = (A + B - 2) / sqrt((A+B)^2 - 4B)
n = (A - B)     / sqrt((A+B)^2 - 4B)
Fc = (A - 1) / (asin(k) + asin(n))^2
FRe = (mu_e/mu_w) / Fc
mean_Cf = 0.074 / (Re_L FRe)^0.2 / Fc
```

Here A uses the calorically perfect recovery-temperature relation, with edge
cp; no reacting-gas validity is implied. Integrating its local envelope with
the existing laminar prediction gives 8.46% skin/incident impulse at the saved
540 m point versus 8.45% from the reference-enthalpy envelope. This checks
sensitivity to the compressibility transform; the shared turbulent power law
and unvalidated Mach/chemistry/curvature assumptions remain.
