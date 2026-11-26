# Conservative rack-cooling extension

`transient.cycle.simulate` accepts an explicitly prepared `cooling` component.
The default is absent, so existing published configurations and the normal
forty-state trajectory retain their original equations. This interface supports
the fixed-store investigation without replacing the live gas volumes with a
prescribed heat history.

The component compiles its hardware before integration. It supplies initial
thermal states, rack surface temperatures, an electrical request and finite
energy-transfer rates. The normal allocator pays that request from the same
solar/battery/bus budgets as propulsion and processing. Requested power is not
silently treated as available power. The component's pump heat must have an
explicit recipient.
Its pump/deployment event times join the normal integration boundaries, so a
new controller's switch is not left to chance inside an integration step.

For every evaluation the interface checks

```
dE_extra/dt = sum(Q_removed_from_racks) + P_paid − Q_radiated
```

The existing gas-to-rack heat terms still enter gas and solid with opposite
signs. The extra coolant states then remove heat from those solid energies;
fixed racks cannot simultaneously claim their former deployed-surface radiation.
The total-cycle energy audit includes all extra stored energy.

Spatial solid coordinates require special care. In the routed investigation,
the base rack energy remains the total solid energy. Only the first `n−1` cell
energies are additional coordinates; the final cell is the total minus those
cells. Thus the cycle **does not count the same metal energy twice**. Local
coolant/tube and remote manifold/panel energies are additional physical energy.
The exact fixed-air species-coordinate reduction leaves these thermal
coordinates intact.

`initial_state` continues to mean the original forty spacecraft states, or
forty-one with the optional wall. An active cooling extension additionally
requires `initial_cooling_state` for a carried pass. Omitting it is an error,
not permission to reset the coolant. Both terminal arrays are exported; product
offload changes the base liquid inventory only.

The component must report signed physical margins and a closure norm covering
its spatial cells and fluid states. Temperature/property violations and lack of
thermal recurrence cannot be hidden by checking only the old blended rack
temperature. Its hardware-completeness flag also gates an accepted payoff.
A forward calculation can be useful while its hardware is still an explicitly
unqualified development case.

This is a component interface, not a new optimizer coordinate set. The routed
implementation and its numerical evidence live in
`investigations/fixed_stores/`. Its shape compilation accounts for added rack
span, pipe displacement, aft packages, receiver radius, pressure-vessel mass and
permanent thermal-fluid inventory; it retains old extraction machinery until a
separate mechanical design justifies removing it. Gas-side manifold loss,
pressure penetrations, real joint/support designs and lifetime remain outside
that algebraic package screen.
