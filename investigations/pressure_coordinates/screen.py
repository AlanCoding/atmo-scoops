"""Hold the orbit and all flow hardware fixed; isolate pressure-target semantics."""
from copy import deepcopy
import json
from pathlib import Path
from atmo_scoops.transient.hardware import compile_hardware
from atmo_scoops.transient.inputs import read_config
import numpy as np

SOURCE=Path('results/transient/reduced_optimization/dynamic_skin_closed/selected_config.json')
def screen():
    base=json.loads(SOURCE.read_text());original=compile_hardware(*read_config(base));rows=[]
    for factor in (1.,1.1,2.):
        config=deepcopy(base)
        config['design']['receiver_fill_Pa']*=factor
        config['design']['rated_pressure_Pa'][-1]*=factor
        h=compile_hardware(*read_config(config))
        assert h['geometry']==original['geometry']
        assert h['banks']==original['banks']
        assert h['coast_banks']==original['coast_banks']
        for key in h['forcing']:np.testing.assert_array_equal(h['forcing'][key],original['forcing'][key])
        assert h['thrust_W']==original['thrust_W']
        assert h['packages_m3']==original['packages_m3']
        rows.append(dict(factor=factor,target_Pa=config['design']['receiver_fill_Pa'],
            structural_rating_Pa=config['design']['rated_pressure_Pa'][-1],dry_kg=h['dry_kg'],
            receiver_gas_m3=h['geometry'][-1]['gas_m3'],compressor_mass_kg=h['masses_kg']['dive_compressors'],
            vessel_mass_kg=h['masses_kg']['pressure_vessels']))
    return dict(source=str(SOURCE),method='unchanged-orbit static compilation; no new transient or optimized payoff',
        invariant=['forcing','gas volumes','compressor banks','coast banks','package volumes','required thrust power'],rows=rows)

if __name__=='__main__':
    result=screen();Path(__file__).with_name('screen.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
