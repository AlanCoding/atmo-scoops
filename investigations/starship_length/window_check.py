"""Bound heat omitted by the independent observer's pre-pass time window."""
import json
import numpy as np
from atmo_scoops.transient.io import read_result
from atmo_scoops.transient.hardware import compile_hardware
from atmo_scoops.transient.inputs import read_config
from atmo_scoops.transient.thermo import properties,Y
from investigations.front_rack_tip.axial import cp
from .run import HERE


def main():
    r=read_result('.local-artifacts/starship_length/tight.json.gz')
    t=np.array(r['time_s']);flow=np.array(r['history']['admitted_kg_s'])
    grid=np.r_[t[t<-300],-300.]
    m=float(np.trapezoid(np.interp(grid,t,flow),grid))
    selected=json.loads((HERE/'selected.json').read_text())
    row=selected['front_row'];h=compile_hardware(*read_config(r['inputs']))
    f=h['forcing'];th=properties()
    maximum_h=max(float(Y@th.at(T)[0])+.5*v*v for T,v in zip(f['temperature'],f['speed']))
    minimum_cp=float(min(cp(np.linspace(298,1000,1001))))
    bound=m*maximum_h/(row['row_mass_kg']*minimum_cp)
    if bound>.1:raise ValueError('Observer time window needs extension')
    record=dict(source='tight',omitted_before_s=-300,early_admitted_kg=m,
                maximum_available_enthalpy_J_kg=maximum_h,minimum_cp_J_kg_K=minimum_cp,
                worst_case_all_energy_row_rise_K=bound,
                scope='All omitted early-stream energy assigned to first row for an error bound, not the heat-transfer model')
    (HERE/'window_check.json').write_text(json.dumps(record,indent=2)+'\n')
    print(record)


if __name__=='__main__':main()
