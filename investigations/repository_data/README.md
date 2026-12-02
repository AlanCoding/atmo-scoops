Current commit policy: [staged-data guard and latest audit](COMMIT_HYGIENE.md).

Current follow-up: [compact validation fixtures](COMPACT_FIXTURES.md) replace the
large replay files retained during the initial cleanup below.

# Generated-output audit

The cleanup removes eleven redundant selected-run histories, totaling 161,880,885
bytes (161.9 MB). Exact paths, original hashes, inputs, closure/audit summaries
and headline outputs are retained in [the removal register](removed_outputs.json).
Independent tighter replay trajectories and their immutable evidence manifests
remain tracked. No numerical result or physical acceptance criterion changes.

The removed files remain locally under `.local-artifacts/output-cleanup/` at their
original relative paths. That directory is ignored. Restoring one of those files
for an old plotting/search command does not make it tracked again. Fresh users
can regenerate trajectories using the saved input and the corresponding archived
source; old analysis entry points expecting a selected trajectory need that
regeneration first. Tests are checked with these files absent.

Only unpublished history is eligible for removal of these blobs. The remote
boundary is checked before rewriting, and a local bundle preserves the original
unpublished commits. Published history is not rewritten. Original commit IDs
mentioned in prior research records can be located through the cleanup commit
[mapping](history_cleanup.json); source/evidence hashes retain their original meaning.

Large retained data are mostly independent regression trajectories (roughly
17–23 MB each), the historical mouth-closure reproduction archive (22 MB), and
some compact thermal profiles. Deleting these would break existing regression
or provenance checks. A later conversion should introduce compact, independently
verified fixtures and an external archive together, rather than silently weaken
those checks or merely exclude all binary files.

The local `.git` directory is about 2.2 GB before cleanup, including older history
and unreachable/local objects. Removing current files does not make that number
an estimate of the next push. Backup refs/bundles and old published history are
retained locally; only the intended development branch should be pushed.

The rewrite reduced unpublished unique blob content from **512.7 MB to 350.8 MB**,
a **161.9 MB** reduction. These are uncompressed Git object sizes, not an exact
network-pack estimate. All 76 original unpublished commits are mapped; the
remote boundary is unchanged. The backup bundle was verified locally.
