"""Independent accumulator envelope, refinement and material capability checks."""
from dataclasses import asdict,replace
import json,hashlib
from pathlib import Path
import numpy as np
from atmo_scoops.transient.warm_store import WaterAccumulator,AccumulatorSpec


def main():
    mass=278217.4945;spec=AccumulatorSpec();base=WaterAccumulator(mass,spec)
    finer=WaterAccumulator(mass,replace(spec,table_points=1777))
    Ts=np.linspace(278.123,499.876,301);direct=[base.exact(T) for T in Ts]
    error=dict(temperature_K=max(abs(base.temperature(q['energy_J'])-T) for T,q in zip(Ts,direct)),
               pressure_Pa=max(abs(base.pressure(T)-q['pressure_Pa']) for T,q in zip(Ts,direct)),
               refined_temperature_K=max(abs(finer.temperature(q['energy_J'])-T) for T,q in zip(Ts,direct)),
               refined_pressure_Pa=max(abs(finer.pressure(T)-q['pressure_Pa']) for T,q in zip(Ts,direct)))
    cases={}
    for allowable in (50e6,100e6,150e6):
        for fraction in (.15,.2,.3):
            m=WaterAccumulator(mass,replace(spec,shell_allowable_Pa=allowable,gas_fraction=fraction,maximum_K=450.,table_points=689))
            end=m.exact(450.);initial=m.exact(340.)
            cases[f'stress{allowable/1e6:g}_void{fraction:g}']=dict(hardware=m.hardware(),initial=initial,hot=end,
                thermal_capacity_340_450_GJ=(end['energy_J']-initial['energy_J'])/1e9,
                rating_margin_Pa=spec.rated_Pa-end['pressure_Pa'])
    result=dict(spec=asdict(spec),water_kg=mass,base_hardware=base.hardware(),table_error=error,cases=cases,
                meaning='Finite expansion/pressure/storage calculation; shell allowable and support fraction are declared design capabilities, not code certification.')
    Path('investigations/thermal_recovery/water_screen.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(dict(table_error=error,cases={k:{'mass_t':v['hardware']['mass_kg']/1000,'package_m3':v['hardware']['package_m3'],'hot_MPa':v['hot']['pressure_Pa']/1e6,'capacity_GJ':v['thermal_capacity_340_450_GJ'],'rating_margin_MPa':v['rating_margin_Pa']/1e6} for k,v in cases.items()}),indent=2))

if __name__=='__main__':main()
