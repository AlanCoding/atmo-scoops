"""Regenerate a retired exploratory result using its retained inputs/source tree."""
import argparse
import gzip
import hashlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile

ROOT=Path(__file__).resolve().parents[2]


def main():
    p=argparse.ArgumentParser()
    p.add_argument('original_path')
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--seconds',type=float,default=300.)
    a=p.parse_args()
    register=json.loads((ROOT/'investigations/repository_data/legacy_records/register.json').read_text())
    e=register[a.original_path]
    r=json.loads(gzip.decompress((ROOT/e['record']).read_bytes()))
    output=a.output.resolve()
    if output.exists():raise FileExistsError(output)
    output.parent.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='atmo-retired-trial-') as folder:
        raw=subprocess.check_output(['git','archive','--format=tar','--prefix=atmo_scoops/',e['source_subtree']],cwd=ROOT)
        with tarfile.open(fileobj=io.BytesIO(raw)) as archive:
            archive.extractall(folder,filter='data')
        cfg=Path(folder)/'inputs.json';cfg.write_text(json.dumps(r['inputs']))
        code="import gzip,json,sys;from atmo_scoops.transient.cycle import simulate;r=simulate(json.load(open(sys.argv[1])));gzip.open(sys.argv[2],'wt').write(json.dumps(r))"
        subprocess.run([sys.executable,'-c',code,str(cfg),str(output)],cwd=folder,timeout=a.seconds,check=True)
    output.with_suffix('.provenance.json').write_text(json.dumps(dict(original_path=a.original_path,source_subtree=e['source_subtree'],original_sha256=e['original_sha256'],generated_sha256=hashlib.sha256(output.read_bytes()).hexdigest(),qualification='New replay; independently check numerical and physical acceptance. Original source attribution is inferred from the output commit.'),indent=2)+'\n')
    print(output)


if __name__=='__main__':main()
