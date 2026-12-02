"""Exterior shear on saved feasible cycles; no claim of new cycle closure."""
import json,math,os
from pathlib import Path
import numpy as np
from atmo_scoops.transient.inputs import read_config
from atmo_scoops.transient.hardware import compile_hardware
from atmo_scoops.transient.drag import flat_plate_laminar,air_viscosity
from atmo_scoops.transient.thermo import properties,Y
from atmo_scoops.orbit import Orbit

HERE=Path(__file__).resolve().parent
SOURCES=['investigations/row_thickness/bulk_search/selected.json',
 *[f'investigations/extended_length/cycles/closed{i}.json' for i in [20,30,45]],
 'investigations/extended_length/guarded_selected.json']


def main():
    rows=[]
    for path in SOURCES:
        r=json.loads(Path(path).read_text());d,c=read_config(r['inputs']);h=compile_hardware(d,c)
        f=h['forcing'];t=f['time'];rho=f['density'];v=f['speed'];T=f['temperature'];L=h['length_m'];D=h['outside_m']
        a=h['skin_friction'];b=flat_plate_laminar(t,rho,v,T,D,L,c.skin_wall_K,turbulent_envelope=True)
        Re=rho*v*L/air_viscosity(T);q=.5*rho*v*v;A=math.pi*D*L
        # Deliberately remove the compressibility correction: stress test only.
        uncorrected=.074/Re**.2
        Ju=float(np.trapezoid(q*uncorrected*A,t))
        delta_prop=(Ju-a['impulse_Ns'])*h['arc']['impulse_multiplier']/(d.isp_s*9.80665)
        net=r['net_liquid_kg']-delta_prop
        # Optimistic diagnostic: charge the extra propellant, but NO extra
        # power-system dry mass. NOT a feasible-cycle payoff or optimized point.
        stress=r['dry_kg']/net*Orbit(d.perigee_km,d.apogee_km).period/86400 if net>0 else None
        peak=int(np.argmax(q));p=properties();R=float(Y@p.R);cp=np.interp(T[peak],p.T,Y@p.cp)
        gamma=cp/(cp-R);Mach=v[peak]/np.sqrt(gamma*R*T[peak])
        # Independent compressibility-method check: Van Driest II, with the
        # same incompressible 1/5-power law substituted into its transform.
        # Calorically perfect recovery relation; NOT reacting-air validation.
        cp_edge=np.interp(T,p.T,Y@p.cp)
        aw=1+.9*v*v/(2*cp_edge*T);wall=c.skin_wall_K/T
        den=np.sqrt((aw+wall)**2-4*wall)
        Fc=(aw-1)/(np.arcsin((aw+wall-2)/den)+np.arcsin((aw-wall)/den))**2
        FRe=air_viscosity(T)/air_viscosity(c.skin_wall_K)/Fc
        vd=.074/(Re*FRe)**.2/Fc
        # Recover the laminar local coefficient at the trailing edge.
        from atmo_scoops.transient.drag import air_viscosity as mu
        he=np.interp(T,p.T,Y@p.h);hw=np.interp(c.skin_wall_K,p.T,Y@p.h)
        hs=.28*he+.5*hw+.22*(he+np.sqrt(.72)*v*v/2)
        Ts=np.interp(hs,Y@p.h,p.T)
        al=.664*np.sqrt((T/Ts)*mu(Ts)/mu(T)/Re)
        cross=np.minimum(1.,(al/(.8*vd))**(1/.3))
        vd_envelope=2*al*np.sqrt(cross)+vd*(1-cross**.8)
        Jvd=float(np.trapezoid(q*vd_envelope*A,t))
        mask=q>=.1*q.max()
        rows.append(dict(source=path,L_m=L,perigee_km=d.perigee_km,
          Re_L=float(Re[peak]),Re_D=float(Re[peak]*D/L),Re_per_m=float(Re[peak]/L),
          Mach=float(Mach),peak_density_kg_m3=float(rho[peak]),peak_viscosity_Pa_s=float(air_viscosity(T[peak])),
          collection_window_s=float(t[mask][-1]-t[mask][0]),
          Re_L_in_collection_min=float(Re[mask].min()),
          laminar=a,corrected_envelope=b,
          skin_fraction_laminar=h['skin_impulse_fraction'],
          skin_fraction_envelope=b['impulse_Ns']/h['geometric_impulse_Ns'],
          skin_fraction_raw_turbulent=b['raw_turbulent_impulse_Ns']/h['geometric_impulse_Ns'],
          skin_fraction_uncorrected=Ju/h['geometric_impulse_Ns'],
          vandriest_powerlaw_envelope_fraction=Jvd/h['geometric_impulse_Ns'],
          vandriest_peak_Fc=float(Fc[peak]),vandriest_peak_transformed_Re=float((Re*FRe)[peak]),
          baseline_cycle_days=r['diagnostic_payoff_days'],
          uncorrected_extra_propellant_kg=delta_prop,
          uncorrected_fixed_dry_diagnostic_days=stress))
    (HERE/'worksheet.json').write_text(json.dumps(rows,indent=2)+'\n')
    os.environ.setdefault('MPLCONFIGDIR',str(Path('.local-artifacts/turbulent_skin/mpl').resolve()))
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.size':10,'axes.spines.top':False,'axes.spines.right':False})
    fig,ax=plt.subplots(2,1,figsize=(9,8),layout='constrained');L=[r['L_m'] for r in rows]
    for key,label,color,style in [('skin_fraction_laminar','Existing laminar','#176a8a','o-'),
       ('skin_fraction_envelope','Corrected turbulent / laminar local envelope','#be5b20','s-'),
       ('skin_fraction_raw_turbulent','Raw corrected turbulent extrapolation','#778596',':'),
       ('skin_fraction_uncorrected','Uncorrected turbulent stress case','#b33054','^--')]:
        ax[0].plot(L,[r[key]*100 for r in rows],style,label=label,color=color)
    ax[0].set_ylabel('Skin / incident-air impulse (%)');ax[0].legend(fontsize=9)
    ax[0].set_title('9 m diameter: transition and compressibility matter\nSame saved geometry, atmosphere and orbit at each point')
    ax[1].plot(L,[r['baseline_cycle_days'] for r in rows],'o-',color='#176a8a',label='Feasible laminar cycle results')
    ax[1].plot(L,[r['uncorrected_fixed_dry_diagnostic_days'] for r in rows],'^--',color='#b33054',label='Stress diagnostic: extra propellant only, dry mass held fixed')
    selected=HERE/'comparison_selected.json'
    if selected.exists():
        s=json.loads(selected.read_text());done=json.loads((HERE/'comparison_termination.json').read_text())
        if not (s['feasible'] and done['success']):raise ValueError('Cannot plot unsuccessful constrained result')
        ax[1].plot([s['hardware']['length_m']],[s['operating_payoff_days']],'D',ms=9,color='#be5b20',label='Corrected-envelope constrained result')
    ax[1].set_ylabel('Days (stress curve is NOT a closed-cycle design)');ax[1].set_xlabel('Length (m); perigee decreases as collection increases')
    ax[1].legend(fontsize=8)
    for a in ax:a.grid(alpha=.2)
    fig.savefig(HERE/'comparison.png',dpi=160);fig.savefig(HERE/'comparison.svg');plt.close(fig)
    svg=HERE/'comparison.svg'
    svg.write_text('\n'.join(line.rstrip() for line in svg.read_text().splitlines())+'\n')
    print(json.dumps([{k:r[k] for k in ['L_m','Re_L','Re_D','Mach','skin_fraction_envelope','uncorrected_fixed_dry_diagnostic_days']} for r in rows],indent=2))

if __name__=='__main__':main()
