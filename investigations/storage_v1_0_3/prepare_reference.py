"""Regenerate the ignored current reference history when absent."""
import json
from pathlib import Path
from atmo_scoops.transient.ammonia_fins import FinLoop
from investigations.ammonia_fins import run
from .compressor_screen import SOURCE
from .trade import LOCAL

def main():
 LOCAL.mkdir(parents=True,exist_ok=True)
 if SOURCE.exists():print('Using existing local reference:',SOURCE);return
 ref=json.loads(Path('investigations/ammonia_fins/orbit_selected.json').read_text())
 run.EVIDENCE=LOCAL/'reference';run.EVIDENCE.mkdir(parents=True,exist_ok=True)
 out=run.evaluate(ref['x'],'orbit_tight10',spec=FinLoop(**ref['loop']),allocation=ref['allocation'],nodes=10,tight=True,integrator=ref['inputs']['design']['integrator'],save_history=True)
 if not out['feasible']:raise ValueError('Reference reproduction failed')
if __name__=='__main__':main()
