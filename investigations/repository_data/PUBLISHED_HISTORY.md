# Published-history data cleanup

The owner authorized rewriting the published `devel` history to reduce fresh
clone size. The starting remote tip is
`5a5a91216418d5afb6f8ce5ddfdd9bcb57f0d9db`. Its complete packed ancestry was
1,456,251,579 bytes; this is distinct from any incremental push size.

398 exploratory full-cycle outputs (1,286,813,093 bytes in the checkout) are
replaced with 3,103,196 bytes of compressed scalar records. Exact input
configurations, hardware, feasibility, audits, closure residuals and payoff
values remain. Removed series retain their first/last values and sample counts.
These records are explicitly **not trajectories or regression curves**. Existing
compact validation fixtures, frozen source archives, property tables, plots,
publication reference and directly used test baselines are retained.

The [register](legacy_records/register.json) identifies every retired file and
original checksum. Each record identifies the original output commit and the
`atmo_scoops` source subtree at that commit. Git retains these source trees even
after commit IDs change. This source attribution is an inference from the output
commit, not a certified original execution fingerprint. Modern frozen validation
archives retain their stronger provenance unchanged.

To regenerate a historical exploratory trajectory (one forward cycle):

```sh
.venv/bin/python -m investigations.repository_data.replay_trial \
  results/transient/reduced_optimization/pressure/replay.json.gz \
  --output .local-artifacts/pressure-replay.json.gz
```

The script uses retained inputs and the source subtree, with a 300-second limit.
The current installed dependency versions may differ from those used originally.
Check regenerated results rather than assuming bitwise identity or current-model
acceptance. Historical plotting scripts that need a retired full history require
regeneration to that ignored path. Named configs, reports and scripts remain.

Original files remain in `.local-artifacts/retired-trials/`; a verified complete
Git bundle is `.local-artifacts/before-published-history-cleanup.bundle`. Neither
is uploaded. A force-with-lease update is used so a concurrent remote change
cannot be overwritten unnoticed. Collaborators must re-clone or deliberately
reset to the rewritten history; merging old branches would restore the data.

The complete rewritten branch packs to **201,864,488 bytes (201.9 MB)**, down
from **1,456,251,579 bytes (1.46 GB)**: an **86.1% reduction**. This measures all
reachable history, not merely new commits. All 398 retired paths are absent
from that history, and every retained source subtree is still accessible.
The suite passed **493 tests** with retired originals absent (including three
new deployment tests); the ordinary publication/reference inputs remain.
The [machine-readable audit](published_cleanup.json) records the measured tips.
