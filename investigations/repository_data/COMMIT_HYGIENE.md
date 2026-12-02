# Commit hygiene and the November 2026 audit

The current development batch is small. Against the local `origin/devel`
tracking ref on 2026-11-30, HEAD adds **293 blob objects totaling 3,148,978
uncompressed bytes**. The largest is the new comparison PNG at **183,504 bytes**.
The latest turbulent-shear commit changes approximately **0.57 MB** of file
content. These are uncompressed object/content counts, not network-pack sizes;
the tracking ref was inspected without fetching or pushing.

The complete tracked checkout still contains approximately **416 MB** across
3,973 files. Its largest retained file is the historical mouth-closure
reproduction archive, 22.3 MB. Other large files are publication/regression
trajectories and selected thermal profiles. They were deliberately retained
by the earlier [published-history cleanup](PUBLISHED_HISTORY.md). This audit
neither deletes their test inputs nor rewrites history. No new bulky trajectory
is included in the current batch.

## Prevention

- Full histories, research downloads, runtime logs and profiler dumps go under
  `.local-artifacts/`, which is ignored. The rules also ignore profiler files
  and per-evaluation optimizer payloads outside that directory.
- `.githooks/pre-commit` runs `tools/check_staged_data.py` against the **Git index**,
  so unstaged edits cannot disguise what will actually commit.
- Added/modified blobs over **1 MiB**, full transient histories and recognized
  local/cache outputs are rejected. Small named input/result summaries and
  ordinary figures are allowed. Existing unchanged baselines are untouched.
- An intentional large fixture or publication asset needs an entry in
  `tools/repository_data_exceptions.json` containing its exact `git_blob` ID and
  a nonempty review reason. The exception must be staged with the file and
  stops applying when its contents change. There are currently no exceptions.

Enable the hook in another checkout:

```sh
git config core.hooksPath .githooks
```

It is enabled in this checkout. The check requires only Python's standard
library. Run it manually with `python3 tools/check_staged_data.py` after staging.
The source hook is portable, but Git does not automatically enable hooks when
cloning. Like any local Git hook, it can be bypassed explicitly; it is an
accidental-data guard, not a server-side policy.

For an intentional exception, obtain the file's Git blob ID with
`git hash-object path/to/file` and add, for example:

```json
{
  "docs/images/reviewed_asset.png": {
    "git_blob": "<exact blob ID>",
    "reason": "Reviewed publication image; generation script retained"
  }
}
```

Keep scripts, exact input configurations, compact solver/closure evidence and
meaningful figures in source. A compression suffix or a name such as `selected`
does not by itself make a full trajectory an appropriate fixture.
