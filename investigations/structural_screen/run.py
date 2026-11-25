"""Package-derived axial load and ideal beam/shell sensitivity."""
import hashlib,json,math
from pathlib import Path
import numpy as np
from atmo_scoops.transient.io import read_result
from investigations.robustness.run import SOURCE
from .model import shell,modes,axial_capture_load,distributed_components

HERE=Path(__file__).parent


def main():
    path=HERE.parent/'packaged_geometry/layout.json';layout=json.loads(path.read_text())
    r=read_result(SOURCE);mass=layout['mass'];hw=r['hardware'];components=mass['components']
    factor=mass['dry_kg']/mass['unmargined_kg']
    x,m,I=distributed_components(components,layout['boxes']);m*=factor;I*=factor
    L=hw['length_m'];R=hw['outside_m']/2
    # Tail heads use an explicitly ideal rigid extension of the hull-end slope.
    # Its kinematics retain both parallel-axis and translation/rotation terms.
    tail=x>L
    g=shell(R,hw['masses_kg']['hull']/(2*math.pi*R*L))
    modal={}
    for order in (8,12,16,24,32):
        a=modes(L,g['EI_Nm2'],order,positions=x,masses=m,rotary_inertias=I,rigid_tail_m=8.)
        modal[str(order)]=a['frequencies_Hz'][:3].tolist()
    force=np.load(HERE.parent/'attitude_flux/forcing.npz')
    drag=force['admitted_kg_s']*force['relative_speed_m_s']
    D=float(max(drag));T=hw['required_impulse_Ns']/r['inputs']['design']['burn_s']
    cuts=np.linspace(0,L,801);N=axial_capture_load(cuts,x,m,D,T)
    result=dict(source=str(SOURCE),source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        layout_sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
        force_sha256=hashlib.sha256((HERE.parent/'attitude_flux/forcing.npz').read_bytes()).hexdigest(),
        shell=g,modes_Hz=modal,capture_reaction_N=D,tail_thrust_N=T,
        peak_axial_compression_N=float(max(-N)),ideal_axial_utilization=float(max(-N))/g['ideal_local_axial_force_N'],
        axial_stress_MPa=float(max(-N))/g['axial_area_m2']/1e6,
        tail_arm_mass_kg=float(sum(m[tail])),
        note='Uncut shell and rigidly attached equipment; conditional load case and optimistic stiffness only. Tail support, cutouts, shell buckling imperfections and pressure-vessel load sharing are not resolved.',
        qualified=False,primary_mass_changed=False)
    (HERE/'results.json').write_text(json.dumps(result,indent=2)+'\n')
    np.savez_compressed(HERE/'axial_load.npz',x_m=cuts,compression_N=-N)
    print(json.dumps(result,indent=2))


if __name__=='__main__':main()
