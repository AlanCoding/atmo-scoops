"""Render only accepted length cases; do not graph infeasible payoff quotients."""
import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from .survey import HERE
from investigations.length_sizing.provenance import equation_hash


def main():
    rows=[]
    for ld in (9,10,11,12):
        folder=HERE/f'ld{ld}'
        r=json.loads((folder/'restored.json').read_text())
        if not r['feasible'] or r['operating_payoff_days'] is None:raise ValueError(f'Unaccepted L/D {ld}')
        if r['model_sha256']!=equation_hash():raise ValueError('Model changed since replay')
        shell=r['shell']
        if shell['remaining_radial_m3']<0 or min(x['head_margin_m3'] for x in shell['rows'])<0 or min(x['radial_margin_m'] for x in shell['rows'])<0:raise ValueError('Shell allowance exceeded')
        if r['equipment_utilization']>1:raise ValueError('Equipment does not fit its allocation')
        r=dict(r,ld=ld)
        if (folder/'tight.json').exists():
            tight=json.loads((folder/'tight.json').read_text())
            if not tight['feasible'] or tight['model_sha256']!=r['model_sha256']:raise ValueError('Tight replay failed')
            a=json.loads(json.dumps(r['inputs']));b=json.loads(json.dumps(tight['inputs']))
            for key in ('rtol','max_step_s'):a['design'].pop(key);b['design'].pop(key)
            if a!=b:raise ValueError('Replay changed physical inputs')
            r['tight_payoff_change_days']=tight['operating_payoff_days']-r['operating_payoff_days']
            if abs(r['tight_payoff_change_days'])>.001:raise ValueError('Resolution discrepancy >0.001 day')
        rows.append(r)
    lines=['# Accepted capacity-scaled length survey','',
           'Conditional operating-orbit payoffs at **31.7 m diameter**, **2,000 km apogee**,',
           'with the existing deployable SiC/aluminum plates. This is a controlled sizing',
           'survey, not a global constrained optimum, a 9 m design or a v1.0.2 release.','',
           '**Subsequent thermal qualification:** these results passed the primary blended-bank',
           'cycle, not the independent first-row convection screen. That screen predicts',
           'about 2094 K for the 317 m case, exceeding the provisional 1000 K limit; see the',
           '[new diagnostic](../../modeling/metal_coolers/FIRST_ROW.md).','',
           '| Length, m | Perigee, km | Incident gas, kg/pass | Admission | New liquid, kg/pass | Dry mass, t | Payoff, days |',
           '|---:|---:|---:|---:|---:|---:|---:|']
    for r in rows:
        lines.append(f"| {r['length_m']:.1f} | {r['perigee_km']:.3f} | {r['incident_kg']:,.1f} | {100*r['capture_fraction']:.4f}% | {r['net_liquid_kg']:,.1f} | {r['dry_kg']/1000:,.1f} | {r['operating_payoff_days']:.3f} |")
    lines+=['','![Payoff and batch versus length](survey.png)','',
            'Each selected case passes the unchanged forward-cycle constraints, including',
            '99.9% admission, full required reboost impulse, reserve feed, periodic',
            'inventory and thermal/electrical recovery. Admission is not identical to',
            'retained inventory: small coast purge/backflow losses are counted below.',
            'Reboost propellant is deducted before calculating new liquid. Initial reserve',
            'gas is not credited as new production. Export to circular apogee is not included.','',
            '| Length, m | Rack mass, t | Dive motor rating, MW | Main receiver gas, m³ | Reserve gas, m³ | Equipment allocated, m³ | Equipment utilization |',
            '|---:|---:|---:|---:|---:|---:|---:|']
    for r in rows:
        d=r['inputs']['design'];lines.append(f"| {r['length_m']:.1f} | {sum(r['rack_masses_kg'])/1000:.2f} | {sum(d['motor_MW']):.2f} | {r['gas_volumes_m3'][-1]:,.0f} | {r['reserve_volume_m3']:,.0f} | {r['equipment_allocated_m3']:,.0f} | {100*r['equipment_utilization']:.2f}% |")
    lines+=['','| Length, m | Skin / incident momentum | Missed incident gas, kg | Subsequent gas loss, kg | Tight replay payoff change, days |',
            '|---:|---:|---:|---:|---:|']
    for r in rows:
        lines.append(f"| {r['length_m']:.1f} | {100*r['skin_impulse_fraction']:.4f}% | {r['closure']['missed_capture_kg']:.3f} | {r['lost_kg']:.3f} | {r.get('tight_payoff_change_days',float('nan')):.6f} |".replace('nan','—'))
    improvement=100*(1-rows[-1]['operating_payoff_days']/rows[0]['operating_payoff_days'])
    lines+=['',f"Payoff improves **{improvement:.2f}%** from the shortest to longest case.",
            'Absolute skin impulse grows, but its fraction of incident momentum falls',
            'slightly as density and batch rise. The large first-bank displacement does',
            'not scale directly with collected mass: from 317 to 380.4 m, incident gas',
            'rises about 23%, while total dive-compressor mass rises only about 7%.',
            'Solar area grows somewhat faster than the batch because larger arrays take',
            'longer to deploy. These effects are included rather than assumed to cancel.',
            'This range does not establish a finite',
            'optimal length. Plate loss remains the existing compressor-electricity proxy;',
            'inlet, material lifetime, compressor maps and structural qualification are',
            'not improved by numerical closure.','',
            'The source corrected-compressor case was 355.878 days on its older solar',
            'deployment and no-spare-volume basis. The new 317 m comparison pays the',
            'equipment headroom and the longer array travel, including the battery',
            'correction below. It is not an apples-to-apples deterioration from length alone.','',
            '## Bounded corrections and evidence','',
            'The first 317 and 348.7 m seeds met collection but ran out of usable battery',
            'near the end of reboost. Adding **5% battery energy capacity** fits in the',
            'existing equipment allocation, leaving perigee and tank volumes unchanged.',
            'The same explicit capacity allowance is used throughout the survey.','',
            'The shortest initial seed admits only 99.21% and is rejected. A separately',
            'recorded 12% increase in its first-bank suction and motor rating is charged',
            'for structural mass, startup energy, battery capacity, array generation',
            'and heat recovery. The batch/perigee is retained, rather than reducing',
            'the production requirement to make inadequate hardware look feasible.',
            'An intermediate 5% bank increase was also rejected for incomplete capture.',
            'These failed proposals are retained as diagnostics without accepted payoffs.','',
            'Each case then receives one external two-state reserve correction using the',
            'saved nearby response matrix: initial gas mass and temperature change, while',
            'length, perigee, rack allocation, tank volumes and hardware ratings remain fixed.',
            'Every correction is accepted only after a new forward cycle. There is no',
            'hidden repeated-cycle iteration inside the simulator and no relaxed constraint.','',
            'Fourteen forward integrations completed without an integration failure or',
            'timeout, including rejected sizing seeds and two tighter replays. Selected',
            'ordinary cycles took 112–114 seconds; tighter replays took 174–178 seconds.',
            'Both tighter checks change payoff by less than 0.00012 day. The full suite',
            'passes 502 tests; all eight conservation/resolution audit cases also pass.','',
            'Exact input families, corrections, scalar results and equation fingerprints',
            'are stored in `ld9/` through `ld12/`. Full trajectories are ignored local',
            'outputs. See [method and reproduction](README.md).','']
    (HERE/'RESULTS.md').write_text('\n'.join(lines))
    plt.rcParams.update({'svg.fonttype':'none','svg.hashsalt':'atmo-length-survey','font.size':11,'axes.spines.top':False,'axes.spines.right':False})
    fig,axes=plt.subplots(2,1,figsize=(9,7),sharex=True,layout='constrained')
    x=[r['length_m'] for r in rows];days=[r['operating_payoff_days'] for r in rows]
    axes[0].plot(x,days,'o-',color='#126b76',lw=2)
    for r in rows:axes[0].annotate(f"{r['operating_payoff_days']:.1f} d\n{r['perigee_km']:.2f} km perigee",(r['length_m'],r['operating_payoff_days']),xytext=(0,12),textcoords='offset points',ha='center',fontsize=9,bbox=dict(facecolor='white',edgecolor='none',alpha=.9,pad=2))
    axes[0].set_ylim(min(days)-3,max(days)+10);axes[0].set_ylabel('Operating-orbit payoff (days)')
    axes[0].set_title('Longer storage, deeper collection — same cooling architecture')
    axes[1].plot(x,[r['incident_kg'] for r in rows],'o-',label='Incident gas',color='#126b76',lw=2)
    axes[1].plot(x,[r['net_liquid_kg'] for r in rows],'s-',label='New liquid after reboost',color='#a76714',lw=2)
    axes[1].set_ylabel('Mass per pass (kg)');axes[1].set_xlabel('Overall spacecraft length (m)');axes[1].legend()
    for ax in axes:ax.grid(alpha=.18);ax.margins(x=.12)
    fig.savefig(HERE/'survey.png',dpi=160);fig.savefig(HERE/'survey.svg',metadata={'Date':None});plt.close(fig)
    svg=HERE/'survey.svg';svg.write_text('\n'.join(line.rstrip() for line in svg.read_text().splitlines())+'\n')
    print(json.dumps([dict(length_m=r['length_m'],days=r['operating_payoff_days'],capture=r['capture_fraction'],seconds=r['seconds']) for r in rows],indent=2))

if __name__=='__main__':main()
