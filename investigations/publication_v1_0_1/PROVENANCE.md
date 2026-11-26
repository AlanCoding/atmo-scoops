# Frozen publication asset provenance

`asset_manifest.json` records the accepted source configuration/trajectory,
generator code, all 24 SVG/PNG figures linked directly by the v1.0.1 publication
document, and its numerical/table references. Files have SHA-256 identities.
Manually written tables are explicitly identified rather than assigned a fictitious
generator. The original rejected design remains a labeled comparison/archive.

```sh
PYTHONPATH=. .venv/bin/python investigations/publication_v1_0_1/provenance.py
```

The checker verifies file identities, complete coverage of the publication's
figure links, valve-only source architecture, canonical 306.398724-day payoff and
metrics-to-trajectory provenance. A change is a review failure, not an automatic
manifest update. The scale-drawing generator additionally refuses a different
trajectory before overwriting the published image paths. Removed obsolete
initialization reads no longer make that generator load the rejected design first.

When intentionally revising publication assets, review the physical source and
version first, regenerate the affected files with their documented generators,
then explicitly update their manifest entries in the same reviewed change. Keep
new design versions in separate outputs. Do not bless arbitrary changed hashes
just to make tests pass. PNG rasterization and diagram annotations can differ
between tool versions; the guard preserves reviewed output identities, rather
than claiming bit-for-bit rendering across environments or validating diagram
engineering details.

The main publication document and manually written supporting tables are frozen
identities too. Editorial changes require a deliberate manifest update. Model
experiments are free to change their own outputs: this guard does not require
rerunning the old optimizer or blocking the current 279-day investigation.

Editorial review of `6e535b7` replaced the supporting README's private planning
link with the implemented worksheet. The manifest retains both hashes and the
exact review scope. Numerical tables, canonical source and figures are unchanged.
