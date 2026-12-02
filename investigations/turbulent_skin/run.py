"""Same five design coordinates; change only the exterior shear comparison."""
import argparse,json
from pathlib import Path
from functools import partial
from atmo_scoops.transient.inputs import read_config
from atmo_scoops.transient.hardware import compile_hardware
from investigations.starship_length.run import build as laminar_build
from investigations.extended_length.run import evaluate as cycle_evaluate
from investigations.row_thickness.search import values

HERE=Path(__file__).resolve().parent
EVIDENCE=HERE/'cycles'


def build(x):
    cfg,_=laminar_build(x)
    cfg['capabilities']['skin_model']='flat_plate_turbulent_envelope'
    d=cfg['design'];h=compile_hardware(*read_config(cfg))
    d['bus_MW']=d['battery_MW']=h['thrust_W']/1e6+sum(d['motor_MW'])+d['coast_motor_MW']+d['plant_electric_MW']+1
    return cfg,compile_hardware(*read_config(cfg))


evaluate=partial(cycle_evaluate,builder=build,evidence=EVIDENCE,
                 local_root=Path('.local-artifacts/turbulent_skin'))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--x');p.add_argument('--source',default='investigations/extended_length/guarded_selected.json');p.add_argument('--name',required=True);p.add_argument('--tight',action='store_true');a=p.parse_args()
    x=json.loads(a.x) if a.x else json.loads(Path(a.source).read_text())['x']
    evaluate(x,a.name,a.tight)
