"""Independent blade-count audit at identical saved bank geometry and ratings."""
import json,math
from pathlib import Path
from atmo_scoops.transient.io import read_result

SOURCE='results/transient/coupled_sizing/pressure1025/replay.json.gz'

def revised(bank,*,rho=7800.,K=.12,hub=.5,aspect=2.,solidity=1.,allowable=400e6,
            minimum_disk=.005,accessory=1.3):
    D=bank['module_diameter_m'];rt=D/2;rh=hub*rt;span=rt-rh;chord=span/aspect
    N=max(3,math.ceil(solidity*math.pi*D/chord));blade_volume=K*span*chord**2
    rotor=N*blade_volume*rho;omega=bank['shaft_rpm']*2*math.pi/60;rm=(rt+rh)/2
    self_stress=.5*rho*(omega*rh)**2
    gauge=max(minimum_disk,rotor*omega**2*rm/(2*math.pi*rh*(allowable-self_stress)))
    disk=math.pi*rh**2*gauge*rho;count=bank['modules']*bank['rows']
    blades=2*rotor*count;disks=disk*count;structure=accessory*(blades+disks+bank['case_kg'])
    spin=.5*(rotor*rm**2+.5*disk*rh**2)*omega**2*count
    return dict(blades_per_row=N,single_blade_m3=blade_volume,row_rotating_m3=N*blade_volume,
        total_kg=structure+bank['motor_kg'],structural_kg=structure,motor_kg=bank['motor_kg'],
        rotor_and_stator_kg=blades,disk_kg=disks,case_kg=bank['case_kg'],disk_gauge_m=gauge,
        spin_energy_J=spin,minimum_spin_s=spin/(bank['design_electric_W']*.95),
        original_total_kg=bank['total_kg'],original_spin_J=bank['spin_energy_J'],
        unchanged=dict(modules=bank['modules'],rows=bank['rows'],module_diameter_m=D,
            suction_m3_s=bank['design_suction_m3_s'],head_J_kg=bank['design_head_J_kg'],
            electric_W=bank['design_electric_W']))

def main():
    r=read_result(SOURCE);out={}
    for name,key in [('dive','banks'),('coast','coast_banks')]:
        out[name]=[revised(b) for b in r['hardware'][key]]
    out['source']=SOURCE
    out['scope']='Identical geometry/ratings; not a closed-cycle payoff or qualified map. K is per-blade volume divided by span*chord^2.'
    Path('investigations/compressor_calibration/blade_audit.json').write_text(json.dumps(out,indent=2)+'\n')
    for name in ('dive','coast'):
        print(name,[(round(b['original_total_kg']/1000,1),round(b['total_kg']/1000,1),round(b['minimum_spin_s'],1)) for b in out[name]])

if __name__=='__main__':main()
