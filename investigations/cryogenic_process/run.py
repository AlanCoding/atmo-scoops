"""Real-state refrigerator and species duties; no free separation or new payoff."""
import hashlib,json
from pathlib import Path
import numpy as np
import CoolProp.CoolProp as CP
from atmo_scoops.transient.io import read_result
from .brayton import cycle

SOURCE=Path('results/transient/coupled_sizing/pressure1025/replay.json.gz')

def species_duty(T=380.,P=1e5,sink=380.,y=(.755,.232,.013)):
    if len(y)!=3 or min(y)<0 or not np.isclose(sum(y),1.,rtol=0,atol=1e-12):raise ValueError('Require three normalized nonnegative species mass fractions')
    rows=[];moles=np.array([v/CP.PropsSI('M',f) for v,f in zip(y,('Nitrogen','Oxygen','Argon'))])
    x=moles/moles.sum();positive=x>0
    separation=-8.314462618*sink*float(moles[positive]@np.log(x[positive]))
    for f,w in zip(('Nitrogen','Oxygen','Argon'),y):
        h=CP.PropsSI('H','P',P,'T',T,f);s=CP.PropsSI('S','P',P,'T',T,f)
        hl=CP.PropsSI('H','P',P,'Q',0,f);sl=CP.PropsSI('S','P',P,'Q',0,f)
        tb=CP.PropsSI('T','P',P,'Q',0,f);rho=CP.PropsSI('D','P',P,'Q',0,f)
        rows.append(dict(species=f,mass_fraction=w,feed_K=T,feed_Pa=P,liquid_K=tb,
            liquid_density_kg_m3=rho,triple_K=CP.PropsSI('Ttriple',f),
            cooling_J_kg_species=h-hl,latent_J_kg=CP.PropsSI('H','P',P,'Q',1,f)-hl,
            reversible_electric_J_kg_species=hl-h-sink*(sl-s)))
    return dict(species=rows,ideal_mixture_separation_J_kg=separation,
        cooling_J_kg=sum(a['mass_fraction']*a['cooling_J_kg_species'] for a in rows),
        reversible_electric_J_kg=separation+sum(a['mass_fraction']*a['reversible_electric_J_kg_species'] for a in rows),
        liquid_m3_per_kg=sum(a['mass_fraction']/a['liquid_density_kg_m3'] for a in rows),
        scope='Pure product branches plus ideal-mixture reversible separation bound; not a phase-equilibrium column or demonstrated recovery')

def main():
    r=read_result(SOURCE);d=r['inputs']['design'];duty=species_duty();sweep=[]
    for warm in (300.,340.,360.,400.,450.):
        for eff in (.95,.98,.99):
            c=cycle(warm_K=warm,effectiveness=eff)
            c['bulk_cooling_electric_J_kg_air']=duty['cooling_J_kg']/c['COP'] if c['COP'] else None
            sweep.append(c)
    reference=cycle(warm_K=300.,cold_out_K=77.,eta_motor=1.)
    nominal=dict(neon_flow_kg_s=.174,calculated_cold_W=.174*reference['cold_J_kg'],
        calculated_compressor_W=.174*reference['compressor_shaft_J_kg'],
        calculated_expander_W=.174*reference['expander_shaft_J_kg'],
        comparison='Zero-pressure-loss calculation, not a fit. Published design 2100 W cold / 31.3 kW compressor / 2.7 kW expander; measured cold duty 1229 W. Design and measurement must not be combined.')
    losses=cycle(warm_K=300.,cold_out_K=77.,eta_motor=1.,pressure_losses_Pa=(30000.,30000.,30000.,40000.))
    nominal['with_published_design_pressure_losses']=dict(cold_W=.174*losses['cold_J_kg'],compressor_W=.174*losses['compressor_shaft_J_kg'],expander_W=.174*losses['expander_shaft_J_kg'],states=losses['nodes'])
    out=dict(source=str(SOURCE),source_sha256=hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        properties=dict(CoolProp=CP.get_global_param_string('version'),backend='HEOS'),
        duty=duty,refrigerator_sweep=sweep,published_boundary_comparison=nominal,
        source_cycle=dict(plant_rating_MW=d['plant_electric_MW'],coast_motor_MW=d['coast_motor_MW'],
            flow_rating_kg_s=d['plant_flow_kg_s'],plant_plus_coast_energy_MJ=r['ledger']['plant_MJ'][-1],
            net_product_kg=r['net_liquid_kg'],liquid_volume_m3=r['net_liquid_kg']*duty['liquid_m3_per_kg']),
        selection='No replacement process or new payoff selected. Actual separator, cold-face freezing, pressure losses, cold retention and equipment mass remain explicit interfaces.')
    Path('investigations/cryogenic_process/results.json').write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(dict(duty=duty,benchmark=nominal,source_cycle=out['source_cycle']),indent=2))

if __name__=='__main__':main()
