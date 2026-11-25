import json,hashlib
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
from atmo_scoops.transient.io import read_result
from atmo_scoops.orbit import Orbit
from .model import integrate,power_acceleration,ideal_apogee_delta_v,linear_perigee_gain

SOURCE=Path('results/transient/blade_count/restored/cycle.json.gz');HERE=Path('investigations/apogee_departure')
def main():
    src=read_result(SOURCE);d=src['inputs']['design'];c=src['inputs']['capabilities'];o=Orbit(d['perigee_km'],d['apogee_km'])
    alpha=(c['thruster_kg_kW']+c['bus_kg_kW'])/1000
    solar_alpha=alpha+1/c['solar_W_kg'];specific=c['battery_Wh_kg']*3600*c['battery_usable']*c['discharge_eta']
    def row(name,a,duration=None):
        r=integrate(o,a,duration);r['name']=name;r['linear_perigee_gain_m']=linear_perigee_gain(o,a,o.period/2 if duration is None else duration);return r
    rows=[row('unpowered',0),row('massless_power_source',power_acceleration(d['isp_s'],c['eta_thruster'],alpha)),
        row('always_sunlit_solar',power_acceleration(d['isp_s'],c['eta_thruster'],solar_alpha))]
    battery=[]
    for duration in (120.,300.,600.,900.,1200.,1800.,2400.,3000.):
        # Same battery must meet both energy and power; motors/PPU remain separate.
        ab=alpha+max(duration/specific,1/c['battery_W_kg'])
        r=row('battery_upper_acceleration',power_acceleration(d['isp_s'],c['eta_thruster'],ab),duration);r['kg_per_W']=ab;battery.append(r)
    threshold=brentq(lambda a:integrate(o,a)['first_perigee_altitude_km']-250,.001,.05,xtol=1e-10)
    fine=integrate(o,threshold,step=5);coarse=integrate(o,threshold)
    result=dict(source=str(SOURCE),source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        orbit=dict(perigee_km=d['perigee_km'],apogee_km=d['apogee_km'],period_s=o.period),
        capabilities=dict(isp_s=d['isp_s'],eta=c['eta_thruster'],thruster_plus_bus_kg_W=alpha,
            solar_kg_W=1/c['solar_W_kg'],usable_delivered_battery_J_kg=specific,battery_W_kg=c['battery_W_kg']),
        ideal_impulse_to_250km_m_s=ideal_apogee_delta_v(o,250),ideal_impulse_to_circle_m_s=ideal_apogee_delta_v(o,d['apogee_km']),
        local_policy_acceleration_to_250km_m_s2=threshold,threshold_grid_difference_km=fine['first_perigee_altitude_km']-coarse['first_perigee_altitude_km'],
        rows=rows,battery_sweep=battery,
        assumptions=['Zero payload, tank, propellant, structural, thermal and deployment mass in acceleration denominator: optimistic ceilings under current power-specific masses',
            'Solar case has continuous full sunlight and no shading; battery case starts charged and omits recharge hardware',
            'Constant maximum acceleration even though real carried propellant lowers it; no drag below the chosen clearance',
            'Local perigee-gradient steering, not a globally certified transfer optimum',
            '250 km is a stated product-carrier clearance, not a scoop material-survival limit',
            'Only first-return clearance. No cargo rendezvous/phasing, completed circularization, return mission or delivered payoff'],delivered_payoff_days=None)
    for i,r in enumerate(rows+battery):
        np.savez_compressed(HERE/f'curve_{i}.npz',time_s=r.pop('time_s'),altitude_km=r.pop('altitude_km'))
    (HERE/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__':main()
