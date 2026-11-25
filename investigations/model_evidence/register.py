"""Register later checkpoints against an already frozen, identical source."""
import argparse,json
from pathlib import Path
from .archive import ROOT,MANIFEST,digest
from investigations.coupled_sizing.checkpoint import check
from investigations.coupled_sizing.evaluate import model_hash

def register(folder,destination):
    destination=Path(destination)
    if destination.exists():raise FileExistsError('Historical evidence is immutable')
    prior=json.loads(MANIFEST.read_text())
    if prior['canonical_equation_sha256']!=model_hash():
        raise ValueError('Freeze a new source archive before registering changed physics')
    folder=Path(folder);validation=check(folder)
    names=('family.json','termination.json','selected_config.json','selected_summary.json',
           'replay.json.gz','replay_summary.json','validation.json')
    files={str(folder/n):digest(ROOT/folder/n) for n in names if (ROOT/folder/n).exists()}
    data={k:prior[k] for k in ('canonical_equation_sha256','environment','source_files')}
    data.update(checkpoints={str(folder):dict(original_validation=validation,artifact_files=files)},
        meaning='Historical checkpoint integrity; live model acceptance remains a separate replay')
    destination.write_text(json.dumps(data,indent=2)+'\n')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('folder');p.add_argument('destination');a=p.parse_args()
    register(a.folder,a.destination)
