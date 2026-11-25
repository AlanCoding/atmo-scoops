"""Freeze the source load partition so new runs need no untracked full history."""
import argparse,hashlib,json
from pathlib import Path
from atmo_scoops.transient.io import read_result
from .budget import shares

SOURCE=Path('results/transient/compressor_resized/full_restored/cycle.json.gz')
DEFAULT=Path('investigations/propulsion_calibration/coupled_basis.json')


def main():
    p=argparse.ArgumentParser();p.add_argument('--source',type=Path,default=SOURCE);p.add_argument('--output',type=Path,default=DEFAULT);a=p.parse_args()
    if a.output.exists():raise FileExistsError('Preserve completed basis')
    r=read_result(a.source)
    if not r['feasible']:raise ValueError('A feasible source is required')
    result={k:r[k] for k in ('inputs','hardware','dry_kg','net_liquid_kg','operating_payoff_days')}
    result.update(load_shares=shares(r),source=str(a.source),source_sha256=hashlib.sha256(a.source.read_bytes()).hexdigest(),
        source_propellant_kg=sum(r['ledger']['prop_'+s][-1] for s in ('N2','O2','Ar')),
        provenance='Load partition from the verified resized-compressor cycle; not a new efficiency capability or primary-model coefficient.')
    a.output.write_text(json.dumps(result,indent=2)+'\n')

if __name__=='__main__':main()
