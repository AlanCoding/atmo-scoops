# Compact validation fixtures

Thirteen full validation/seed trajectories totaling **265.10 MB** are replaced
by **13.28 MB** of explicitly labeled regression fixtures. Primary equations,
physical criteria and published results are unchanged.

Each fixture retains exact inputs, installed hardware, feasibility/closure and
conservation results, integrated ledger endpoints, material/feed margins and
payoff values. Approximately 1,550 original sample rows remain per case, including
all per-channel extrema, discrete switches, burn/isolation boundaries, a uniform
coast grid and denser collection/feed samples. Values are selected, not rounded.

For every full-history series, the fixture also stores exact original minima,
maxima, first/last values, trapezoidal integrals and positive/negative variation.
The worksheet uses these original aggregates for electrical budgets, including
battery charge/discharge. It does not integrate sparse curves and claim that the
result equals the original conservation audit. Sampled interpolation error is
reported; a compact history is unsuitable for arbitrary new transport/chemistry
calculations. Regenerate the full trajectory for those analyses.

## Evidence boundaries

`read_regression` is an explicit regression-only loader. Ordinary simulation and
analysis readers still require full trajectories. Live checkpoint acceptance
rejects compact fixtures; a cache miss still requires a simulation. Archived
command tests opt in explicitly, while ordinary archived commands do not.

Original historical manifests are preserved. If a retired trajectory is absent,
`historical_check` verifies its original SHA against the conversion register and
checks the compact fixture's SHA, returning **historical compact fixture
integrity** rather than claiming the old full file was read. Source archives
remain hash-checked. Tampered or unregistered missing evidence still fails.

The [conversion register](../model_evidence/fixtures/register.json) maps every
original path/hash to its fixture, exact inputs, source archive and dependency
environment. Accepted replay cases use their original validation archive;
auxiliary seed/selected files identify the same-family archive without claiming
that this alone proves every original equation version. No new numerical
acceptance follows from reading a fixture.

## Reproduction

Regenerate one complete forward cycle without an internal closure iteration:

```sh
.venv/bin/python -m investigations.model_evidence.fixtures \
  results/transient/coupled_sizing/pressure1025/replay.json.gz \
  --output .local-artifacts/regenerated-replay.json.gz
```

The runner extracts the frozen source into an isolated temporary directory,
passes the retained inputs and enforces a 300-second execution cap. Existing
outputs are not overwritten. Dependency drift requires explicit acknowledgement;
reproduction provenance records the actual environment. New gzip bytes may
have a different header or sampling grid: compare physical results and
conservation, not the compressed-file hash of a newly integrated trajectory.

Original full files are preserved locally under
`.local-artifacts/full-validation/<original path>`. These local files are not
needed by the test suite. To verify deterministic extraction from those exact
original bytes:

```sh
.venv/bin/python -m investigations.model_evidence.fixture_migrate \
  --source-root .local-artifacts/full-validation \
  --output-root /tmp/fresh-fixture-extraction
```

Independent source archives, configs, scripts, historical validation reports,
publication assets and component conservation/resolution tests remain in Git.
Only unpublished history is rewritten to eliminate the retired large blobs;
a local Git bundle and a commit mapping preserve the earlier history.

A [fresh archived-source replay](compact_replay_validation.json) of the pressure-1.025
checkpoint reproduced **278.55807845 days**, liquid production and all saved
conservation diagnostics exactly. This is the historical checkpoint, not a new
reference design. The full replay remains outside source control.

## Final cleanup verification

- **490 tests passed** with original full trajectories absent; all eight
  cycle/conservation and Kepler audits passed.
- All thirteen compact fixtures re-extracted byte-for-byte from retained originals.
- Unpublished unique blob content fell **350.8 → 99.1 MB**, including new fixtures
  and code. A local thin-pack preview against `origin/devel` was **70.5 MB**;
  actual push negotiation can differ slightly.
- The retired paths are absent from the unpublished object history. Published
  history is unchanged. Nothing was pushed.
- [Commit mapping and byte counts](compact_history_cleanup.json) preserve this
  second rewrite; the preceding cleanup has its own mapping.

Sparse histories can have large interpolation error across short transients
(up to approximately one channel range in this collection). This is deliberately
reported rather than hidden. Exact aggregate statistics and integrated audit
results provide the regression evidence; these samples are not a replacement
for full-resolution transport, control or heat-transfer calculations.
