from pathlib import Path
import pytest
from investigations.publication_v1_0_1.provenance import check,digest,verify_records,require_canonical_source

def test_current_publication_is_frozen_valve_design():
    report=check()
    assert report['figures']==24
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
