"""Read-only guard for the reviewed v1.0.1 publication assets and source identity.

The manifest is reviewed data, not regenerated automatically by this checker.
"""
import hashlib
import json
from pathlib import Path
import re
ROOT=Path(__file__).resolve().parents[2]
MANIFEST=Path(__file__).with_name('asset_manifest.json')

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def direct_figures(document,root=ROOT):
    doc=root/document
    targets=re.findall(r'\]\(([^)]+\.(?:svg|png))\)',doc.read_text())
    return sorted({str((doc.parent/target).resolve().relative_to(root.resolve())) for target in targets})

def verify_records(records,root=ROOT):
    errors=[]
    for record in records:
        p=root/record['path']
        if not p.is_file():errors.append('Missing: '+record['path'])
        elif digest(p)!=record['sha256']:errors.append('Changed without provenance review: '+record['path'])
    return errors

def require_canonical_source(path,manifest_path=MANIFEST,root=ROOT):
    m=json.loads(Path(manifest_path).read_text())
    expected=next(x['sha256'] for x in m['sources'] if x['path']==m['canonical_trajectory'])
    if digest(path)!=expected:
        raise ValueError('Not the frozen v1.0.1 trajectory; use a separately versioned output instead of overwriting publication assets')


def check(manifest_path=MANIFEST,root=ROOT):
    m=json.loads(Path(manifest_path).read_text())
    errors=verify_records(m['sources']+m['generators']+m['assets']+m['tables'],root)
    # Retired handoffs must not be silently recreated by a stale generator.
    # Their replacement remains part of the reviewed publication contract.
    for retired in m.get('retired_records',[]):
        if (root/retired['path']).exists():
            errors.append('Retired asset unexpectedly restored: '+retired['path'])
        replacement=root/retired['replacement_document']
        if not replacement.is_file():
            errors.append('Missing retirement replacement: '+retired['replacement_document'])
        else:
            headings=re.findall(r'^#+ (.+)$',replacement.read_text(),re.MULTILINE)
            anchors=[re.sub(r'[^a-z0-9 -]','',h.lower()).replace(' ','-') for h in headings]
            if retired['replacement_anchor'] not in anchors:
                errors.append('Missing retirement replacement anchor: '+retired['replacement_anchor'])
    actual=direct_figures(m['publication_document'],root)
    expected=sorted(x['path'] for x in m['assets'])
    if actual!=expected:errors.append('Publication figure links differ from the reviewed manifest')
    doc=(root/m['publication_document']).read_text()
    for term in m['required_publication_terms']:
        if term not in doc:errors.append('Missing publication/version distinction: '+term)
    # A checksum alone is not a statement of architecture: check source semantics too.
    from atmo_scoops.transient.io import read_result
    r=read_result(root/m['canonical_trajectory'])
    if r['inputs']['design']['propellant_storage']!='valve':errors.append('Canonical source is not valve-only')
    if abs(r['operating_payoff_days']-m['payoff_days'])>1e-8:errors.append('Canonical payoff changed')
    metrics=json.loads((root/'investigations/publication_v1_0_1/metrics.json').read_text())
    if metrics['source']!=m['canonical_trajectory'] or metrics['sha256']!=digest(root/m['canonical_trajectory']):errors.append('Metrics refer to another trajectory')
    if errors:raise ValueError('\n'.join(errors))
    return dict(status='passed',version=m['version'],figures=len(m['assets']),tables=len(m['tables']),
                payoff_days=r['operating_payoff_days'],scope='Reviewed asset/source identity; not new physical validation or pixel-level proof of generator reproducibility')

if __name__=='__main__':print(json.dumps(check(),indent=2))
