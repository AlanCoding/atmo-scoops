# Historical evidence and live-model acceptance

A saved numerical result should remain reproducible when the model improves.
It should not silently become evidence for the improved equations. These are
different validation operations.

The immutable [manifest](manifest.json) records six verified development
checkpoints, hashes their named configurations/termination/replay artifacts and
preserves the **exact physical Python source** in `primary_source.zip`. Before
freezing, the current-equation gates checked original feasibility, constrained
termination where applicable, unchanged hardware and tighter numerical replay.
The L/D continuation is labeled a derived feasible point, not an optimized length.

`historical_check()` verifies those artifact and archive hashes and reports
`current_equation_replay=false`. It does not reinterpret old residuals using new
physics. Historical regression tests use this interface. Algebra, conservation,
resolution and active-model tests remain independent and continue to exercise
the current package.

The existing live `checkpoint.check()` and evaluator/response-map caches still
require the live equation fingerprint to match. A physics change invalidates
those caches. The narrow, exact-byte validator-only compatibility rule has not
been broadened. A regression test deliberately changes the live fingerprint and
requires the current-equation gate to reject the old result.

## Isolated reproduction

```sh
PYTHONPATH=. .venv/bin/python investigations/model_evidence/archive.py --check results/transient/coupled_sizing/pressure1025
PYTHONPATH=. .venv/bin/python investigations/model_evidence/replay.py results/transient/coupled_sizing/pressure1025 --output /tmp/historical-pressure.json
```

The second command extracts the archived package into a temporary directory and
runs **one** forward cycle in a separate process. It checks that Python imports
that package, not the editable working checkout. It does not optimize or shoot
to closure, and refuses to overwrite an output. Python, numerical-library and
atmosphere-library versions and thermochemical/atmosphere data fingerprints are
recorded. Dependency drift is rejected unless explicitly acknowledged, and is
then recorded on the output; a drifted run is not silently an exact reproduction.

`--import-check-only` verifies package isolation without spending a forward cycle.
The archive's byte identity with the validated source was checked when created;
this migration does not require redoing identical costly physics runs.
The current saved designs use direct HEOS, not the optional generated property
table. A historical configuration needing additional external data would need
those assets archived before being supported by this entry point.

Later physical versions receive a new named archive and manifest. Do not rewrite
this historical archive to make a later implementation pass its checks. The
published v1.0.1 assets retain their separate publication provenance guard.

Current investigation entry points can also be run with explicitly archived
physics, for example:

```sh
.venv/bin/python -m investigations.model_evidence.command investigations.reserve_sizing.identity
.venv/bin/python -m investigations.model_evidence.command --manifest investigations/compressor_calibration/checkpoint_manifest.json investigations.compressor_calibration.checkpoint
```

The helper verifies the selected source archive and dependency/property-data
fingerprints, imports that physical package in a subprocess, and leaves the
checkout untouched. The equation fingerprint follows the actually imported
package. This never makes an old result pass a live changed-equation gate.
