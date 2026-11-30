"""Re-extract registered fixtures from retained or regenerated full trajectories."""
import argparse,gzip,json
from pathlib import Path
from .fixtures import entries,compact,sha,full_read_result

def main():
 p=argparse.ArgumentParser();p.add_argument('--source-root',type=Path,required=True);p.add_argument('--output-root',type=Path,required=True);a=p.parse_args()
 a.output_root.mkdir(parents=True,exist_ok=False)
 for name,e in entries().items():
  source=a.source_root/name
  if sha(source)!=e['original_sha256']:raise ValueError('Different source bytes: '+name)
  result=compact(full_read_result(source),e['original_sha256'])
  output=a.output_root/Path(e['fixture']).name
  output.write_bytes(gzip.compress(json.dumps(result,separators=(',',':')).encode(),compresslevel=9,mtime=0))
  if sha(output)!=e['fixture_sha256']:raise ValueError('Extraction changed: '+name)
 print('All compact fixtures reproduce byte-for-byte.')
if __name__=='__main__':main()
