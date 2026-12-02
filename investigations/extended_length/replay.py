"""Replay an exact saved coordinate set, optionally with tighter integration."""
import argparse,json
from .run import HERE,build,evaluate
from investigations.length_sizing.provenance import equation_hash


def main():
    p=argparse.ArgumentParser();p.add_argument('source');p.add_argument('--name',required=True);p.add_argument('--tight',action='store_true');a=p.parse_args()
    r=json.loads((HERE/a.source).read_text());cfg,_=build(r['x'])
    if r['model_sha256']!=equation_hash():raise ValueError('Use the saved equation checkpoint')
    expected=json.loads(json.dumps(r['inputs']))
    for key in ('rtol','max_step_s'):
        cfg['design'].pop(key);expected['design'].pop(key)
    if cfg!=expected:raise ValueError('Sizing code changed the saved physical inputs')
    evaluate(r['x'],a.name,a.tight)


if __name__=='__main__':main()
