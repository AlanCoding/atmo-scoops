import json,hashlib
from pathlib import Path
import numpy as np
from atmo_scoops.transient.io import read_result
from investigations.coupled_sizing.evaluate import model_hash

HERE=Path('investigations/propulsion_calibration');ROOT=Path('results/transient/propulsion_coupled')
NAMES=('eta04','eta04_thermal','eta04_mass_probe','eta04_temperature_probe','eta04_perigee_probe','eta04_restored','eta04_tighter')


def main():
    destination=HERE/'coupled_evidence.json'
    if destination.exists():raise FileExistsError('Preserve evidence registry')
    base=json.loads(Path('investigations/aerothermal_envelope/wall_evidence.json').read_text())
    if base['canonical_equation_sha256']!=model_hash():raise ValueError('Primary equations changed; archive them separately')
    common=[HERE/n for n in ('coupled.py','restore.py','budget.py','coupled_basis.json','make_coupled_basis.py')]+[ROOT/'restoration.json']
    checks={}
    for name in NAMES:
        folder=ROOT/name;r=json.loads((folder/'summary.json').read_text())
        if 'error' in r:raise ValueError(f'Unresolved run: {name}')
        paths=common+[folder/n for n in ('input.json','summary.json','curves.npz')]
        checks[str(folder)]=dict(original_validation=dict(feasible=r['feasible'],qualified=False,forward_integrations=r['audits']['forward_integrations'],operating_payoff_days=r['operating_payoff_days']),
                artifact_files={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in paths})
    result={k:base[k] for k in ('canonical_equation_sha256','environment','source_files')};result['checkpoints']=checks
    result['meaning']='Archived-equation numerical sensitivity; no measured propulsion efficiency map or qualified hardware.'
    destination.write_text(json.dumps(result,indent=2)+'\n')
    source=json.loads((HERE/'coupled_basis.json').read_text());nom=json.loads((ROOT/'eta04_restored'/'summary.json').read_text());tight=json.loads((ROOT/'eta04_tighter'/'summary.json').read_text())
    r=read_result(ROOT/'eta04_tighter'/'cycle.json.gz');cfg=r['inputs']['design'];h=r['history'];t=np.array(r['time_s']);burn=abs(t)<cfg['burn_s']/2
    demand=r['hardware']['propellant_reference_kg']/cfg['burn_s']
    outcome=dict(source_payoff_days=source['operating_payoff_days'],new_payoff_days=tight['operating_payoff_days'],
        payoff_increase_days=tight['operating_payoff_days']-source['operating_payoff_days'],
        tighter_payoff_difference_days=tight['operating_payoff_days']-nom['operating_payoff_days'],
        perigee_km=cfg['perigee_km'],receiver_peak_Pa=max(np.array(h['pressure_Pa'])[:,4]),
        reserve_initial_kg=cfg['gas_reserve_kg'],reserve_initial_K=cfg['gas_initial_K'],
        feed_min_demand_ratio=float(min(np.array(h['feed_capacity_kg_s'])[burn])/demand),
        capture_fraction=tight['capture_fraction'],nominal_seconds=nom['seconds'],tighter_seconds=tight['seconds'],
        source_dry_kg=source['dry_kg'],new_dry_kg=tight['dry_kg'],net_liquid_kg=tight['net_liquid_kg'],
        mass_difference_kg={k:tight['masses_kg'][k]-v for k,v in source['hardware']['masses_kg'].items()},
        propellant_kg=tight['propellant_kg'],source_propellant_kg=source['source_propellant_kg'],
        scope='Feasible within declared numerical tolerances; an assumed-efficiency sensitivity, not an optimized or qualified propulsion design.')
    (HERE/'coupled_results.json').write_text(json.dumps(outcome,indent=2)+'\n');print(json.dumps(outcome,indent=2))

if __name__=='__main__':main()
