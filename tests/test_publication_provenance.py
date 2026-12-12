from pathlib import Path
import pytest
from investigations.publication_v1_0_1.provenance import check,digest,verify_records,require_canonical_source

def test_current_publication_is_frozen_valve_design():
    report=check()
    assert report['figures']==26
    assert report['payoff_days']==pytest.approx(306.398724113)

def test_changed_and_missing_assets_require_review(tmp_path):
    p=tmp_path/'figure.svg';p.write_text('reviewed')
    record=dict(path=p.name,sha256=digest(p))
    assert not verify_records([record],tmp_path)
    p.write_text('obsolete reserve architecture')
    assert 'Changed without provenance review' in verify_records([record],tmp_path)[0]
    p.unlink()
    assert 'Missing' in verify_records([record],tmp_path)[0]

def test_layout_refuses_a_different_design_before_overwriting_figures(tmp_path):
    other=tmp_path/'other.json';other.write_text('{}')
    with pytest.raises(ValueError,match='separately versioned output'):
        require_canonical_source(other)


def test_reviewed_retirement_preserves_the_frozen_design():
    import json
    from investigations.publication_v1_0_1.provenance import MANIFEST,ROOT
    manifest=json.loads(MANIFEST.read_text())
    retired=manifest['retired_records'][0]
    assert retired['path']=='investigations/v1_layout/DRAWING_LENGTHS.md'
    assert not (ROOT/retired['path']).exists()
    assert retired['replacement_document']==manifest['publication_document']
    assert retired['replacement_anchor']=='physical-layout-and-reserve'
    assert len(manifest['assets'])==26


def test_unreviewed_publication_text_change_still_fails(tmp_path):
    import json
    from investigations.publication_v1_0_1.provenance import MANIFEST
    manifest=json.loads(MANIFEST.read_text())
    doc=next(r for r in manifest['tables'] if r['path']==manifest['publication_document'])
    path=tmp_path/doc['path'];path.parent.mkdir(parents=True)
    path.write_text('A changed numerical publication, with no provenance review')
    assert verify_records([doc],tmp_path)==['Changed without provenance review: '+doc['path']]
