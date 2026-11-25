# Working constrained optimizer: acceptance checkpoint

Issue #1 is accepted on the owner's clarified criterion: the constrained optimizer
works, its result satisfies the original physical constraints, and a tighter
independent forward replay confirms it. Publication-asset provenance is a separate
maintenance task; it is not a prerequisite for numerical development.

The existing dynamic-shear solve terminates successfully after one SLSQP iteration
and nine candidate evaluations from the explicitly restored start. Its tighter
replay gives **279.0437067 operating-orbit days**, only **0.00003627 days** different
from the selected search result. All original constraints pass. Perigee is on its
artificial search boundary; this is a local numerical result, not a physical
optimum or a released v1.0.2 design.

Run the fast evidence gate without rerunning the search:

```sh
PYTHONPATH=. .venv/bin/python investigations/reduced_optimization/check_checkpoint.py results/transient/reduced_optimization/dynamic_skin_closed
```

The gate checks successful constrained termination, exact active model-code hash,
all physical replay constraints, one forward integration, tighter numerical
settings, unchanged physical inputs, and payoff agreement within optimizer ftol.
It reads the full saved trajectory, not merely a success flag. A changed model
invalidates the evidence and requires a fresh solve/replay; it cannot inherit this
claim through stale cached results. This gate does not promise that arbitrary
future starts or expanded coordinates converge.

The published v1.0.1 reference remains unchanged at 306.398724 days. Baseline
reproduction evidence is in the reduced-coordinate investigation. Runner budget
and initialization improvements are tracked separately in issue #21.
