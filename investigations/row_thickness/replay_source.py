"""Reconstruct the previous study's scalar input without archiving trajectories."""
import json
from pathlib import Path
from atmo_scoops.transient.cycle import simulate
from atmo_scoops.transient.io import write_trajectory
from investigations.length_sizing.provenance import equation_hash


def main():
    evidence=json.loads(Path('investigations/starship_length/tight.json').read_text())
    if evidence['model_sha256']!=equation_hash():
        raise ValueError('Replay at the source equation checkpoint')
    output=Path('.local-artifacts/starship_length/tight.json')
    output.parent.mkdir(parents=True,exist_ok=True)
    r=simulate(evidence['inputs'],samples=1601)
    if not r['feasible']:raise ValueError('Source cycle no longer feasible')
    if abs(r['diagnostic_payoff_days']-evidence['diagnostic_payoff_days'])>.01:
        raise ValueError('Source replay differs from saved payoff')
    write_trajectory(output,r)


if __name__=='__main__':main()
