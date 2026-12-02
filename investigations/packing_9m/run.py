"""Five-coordinate continuation with a counted coast bay and discrete fit gate."""
import argparse,json
from pathlib import Path
from functools import partial
from scipy.optimize import brentq
from investigations.turbulent_skin.run import build as previous_build
from investigations.extended_length.run import evaluate as cycle_evaluate
from investigations.row_thickness.search import values
from atmo_scoops.transient.inputs import read_config
from atmo_scoops.transient.hardware import compile_hardware
from .layout import construct
from .deployment import endpoints
HERE=Path(__file__).resolve().parent
EVIDENCE=HERE/'cycles'
SOURCE=Path('investigations/turbulent_skin/comparison_selected.json')

def build(x):
    cfg,_=previous_build(x)
    cfg['design'].update(coast_machinery_bay=1,radiator_clearance_m=400.)
    h=compile_hardware(*read_config(cfg))
    layout=construct(cfg,h)
    endpoints(cfg,h,layout['boxes'])
    return cfg,h

evaluate=partial(cycle_evaluate,builder=build,evidence=EVIDENCE,local_root=Path('.local-artifacts/packing_9m'))

def seed():
    old=json.loads(SOURCE.read_text());x=old['x'].copy()
    specific=old['hardware']['receiver_m3']/x[1]
    def residual(q):
        y=x.copy();y[1]=q
        return build(y)[1]['geometry'][-1]['gas_m3']/q-specific
    x[1]=brentq(residual,x[1]*.97,x[1],xtol=1e-9)
    return x

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--x');p.add_argument('--source');p.add_argument('--name',required=True);p.add_argument('--tight',action='store_true');a=p.parse_args()
    x=json.loads(a.x) if a.x else json.loads(Path(a.source).read_text())['x'] if a.source else seed()
    evaluate(x,a.name,a.tight)
