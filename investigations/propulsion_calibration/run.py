import json
from pathlib import Path
from atmo_scoops.transient.io import read_result
from investigations.propulsion_calibration.budget import chemistry_floor,shares,screen,footprint
SOURCE='results/transient/coupled_sizing/pressure1025/replay.json.gz'

def main():
    r=read_result(SOURCE);d=r['inputs']['design'];hw=r['hardware'];period=hw['end_s']-hw['start_s']
    rows=[screen(r,e) for e in (.6,.4,.2,.15)]
    out=dict(source=SOURCE,isp_s=d['isp_s'],chemistry=[chemistry_floor(d['isp_s'],atomic=x) for x in (False,True)],shares=shares(r),screens=rows,
        footprint=footprint(hw['thrust_W']),steering=hw['arc'],
        cycles_to_reference_payoff=r['diagnostic_payoff_days']*86400/period,
        firing_hours_to_reference_payoff=r['diagnostic_payoff_days']*86400/period*d['burn_s']/3600)
    folder=Path('results/transient/propulsion_calibration');folder.mkdir(parents=True,exist_ok=True)
    (folder/'screen.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({**out,'screens':[{k:v for k,v in z.items() if k!='masses_kg'} for z in rows]},indent=2))
if __name__=='__main__':main()
