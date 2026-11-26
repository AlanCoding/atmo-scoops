"""Attached-face loss diagnostic on the row contours, with no map credit."""
from dataclasses import replace
import json
from pathlib import Path
import numpy as np
from scipy.optimize import brentq
from atmo_scoops.compressor import Compressor
from .contour import inputs,DiluteAir,geometry
from .screen import blade_skin_screen


def minimum_speed(flow,p,T,R,suction,work,head):
    """Necessary speed in the existing favorable map, ignoring power limits.

    Peak-state pressures are well above cutoff; the cutoff ramp is one. Motor,
    rack-power and electrical restrictions can only require greater speed.
    This inversion is not a measured compressor characteristic.
    """
    ratio=work/head; demand=flow*R*T/((p-.03)*suction)
    lower=np.sqrt(ratio)
    if p<=.03 or ratio<0 or lower>=1:raise ValueError('Outside assumed head/map domain')
    residual=lambda s:s-ratio**2/max(s**3,1e-30)-demand
    if residual(1)<-1e-6:raise ValueError('Saved demand exceeds nominal map')
    return float(brentq(residual,max(lower,1e-12),1.)) if residual(1)>=0 else 1.


def main():
    meta,data=inputs();report=json.loads(Path('investigations/compressor_map/contour_results.json').read_text())
    air=DiluteAir();base=Compressor(module_diameter_m=.5,tip_speed_m_s=350.,axial_velocity_m_s=100.)
    rows=[]
    for j,b in enumerate(report['banks']):
        k=int(np.argmax(data['flow_kg_s'][:,j]));p=float(data['suction_Pa'][k,j]);T=float(data['temperature_K'][k,j])
        w=float(data['shaft_J_kg'][k,j]);m=float(data['flow_kg_s'][k,j]);old=b['original'];inlet=air.air.state(p,T)
        speed=minimum_speed(m,p,T,air.R,old['design_suction_m3_s'],w,old['design_head_J_kg'])
        cases={}
        for label,g in [('constant',geometry(old,[1.]*(old['rows']+1),base,inlet)),('contour',b['contoured'])]:
            details=[]
            for i,row in enumerate(g['rows']):
                pr,tr,_=air.path(p,T,w,meta['eta_compressor'],i/len(g['rows']))
                state=air.air.state(float(pr),float(tr));state['R_J_kg_K']=air.R
                ca=m/(state['rho_kg_m3']*row['annulus_m2'])
                spec=replace(base,hub_tip_ratio=row['hub_tip_ratio'],axial_velocity_m_s=ca,tip_speed_m_s=base.tip_speed_m_s*speed)
                screen=blade_skin_screen(row,state,spec)
                details.append(dict(row=i+1,state=state,axial_velocity_m_s=ca,**screen))
            loss=sum(r['rotor_skin_J_kg_row']+r['stator_skin_J_kg_row'] for r in details)
            reversible=meta['eta_compressor']*w
            cases[label]=dict(rows=details,attached_face_loss_J_kg=loss,
                attached_face_diagnostic_ratio=reversible/(reversible+loss),
                loss_power_MW=loss*m/1e6,
                min_rotor_Re=min(r['Re_rotor_chord'] for r in details),max_rotor_Re=max(r['Re_rotor_chord'] for r in details))
        rows.append(dict(bank=j+1,time_s=float(data['time_s'][k]),flow_kg_s=m,pressure_Pa=p,temperature_K=T,
            saved_shaft_J_kg=w,isentropic_loss_allowance_J_kg=(1-meta['eta_compressor'])*w,
            necessary_speed_fraction_in_existing_map=speed,cases=cases))
    result=dict(banks=rows,qualified=False,payoff_days=None,
        scope='Attached smooth flat-face analogy at each bank peak mass flow, at a necessary minimum speed in the provisional map. Not measured efficiency, a rigorous bound, or a new power charge; no turning, separation, slip, clearance or cascade interactions.')
    Path('investigations/compressor_map/contour_aero_results.json').write_text(json.dumps(result,indent=2)+'\n')
    for r in rows:
        print(r['bank'],r['necessary_speed_fraction_in_existing_map'],[(n,c['min_rotor_Re'],c['attached_face_loss_J_kg']/1000,c['attached_face_diagnostic_ratio']) for n,c in r['cases'].items()])


if __name__=='__main__':main()
