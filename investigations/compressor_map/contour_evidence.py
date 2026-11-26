"""Preserve the contour equations separately from the unchanged primary source."""
import json
import zipfile
from pathlib import Path
from investigations.coupled_sizing.evaluate import model_hash
from investigations.model_evidence.archive import digest,environment


def main():
    here=Path('investigations/compressor_map');manifest=here/'contour_evidence.json'
    archive=here/'contour_source.zip'
    if manifest.exists() or archive.exists():raise FileExistsError('Preserve contour evidence')
    primary=Path('investigations/fixed_stores/coupled_event_evidence.json')
    old=json.loads(primary.read_text())
    if model_hash()!=old['canonical_equation_sha256']:raise ValueError('Primary equations changed')
    for p,sha in old['source_files'].items():
        if digest(p)!=sha:raise ValueError('Primary source archive changed')
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in sorted(here.glob('contour*.py')):
            info=zipfile.ZipInfo(str(p),date_time=(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED
            z.writestr(info,p.read_bytes())
    paths=[here/n for n in ('contour_input.json','contour_input.npz','contour_results.json')]
    validation=dict(completed=True,qualified=False,payoff_days=None,
        scope='Prescribed-history annulus and mass screen; no coupled payoff or validated map')
    result=dict(canonical_equation_sha256=model_hash(),environment=environment(),
        source_files={**old['source_files'],str(archive):digest(archive)},
        checkpoints={str(here):dict(original_validation=validation,artifact_files={str(p):digest(p) for p in paths})})
    manifest.write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':main()
