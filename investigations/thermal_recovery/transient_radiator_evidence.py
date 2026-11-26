"""Freeze the evaluated component equations and exact carried-state handoffs."""
import hashlib,json,zipfile
from pathlib import Path
from investigations.model_evidence.archive import digest,environment
from .transient_radiator_report import HERE,ROOT,NAMES


def early_driver(text):
    """Recover the first run's verified pre-diagnostic driver, never its physics."""
    text=text.replace("\n        previous_input=json.loads((a.initial_state.parent/'input.json').read_text())\n        if previous_input['axial']!=a.axial or previous_input['transverse']!=a.transverse:raise ValueError('Carried mesh mismatch')",'')
    return text.replace("final_energy_drift_MJ=float((energy[-1]-energy[0])/1e6),\n            max_fluid_endpoint_change_K=float(max(abs(ys[-1,:n.nf]-ys[0,:n.nf]))),\n            max_solid_endpoint_change_K=float(max(abs(ys[-1,n.solid]-ys[0,n.solid]))),\n            endpoint_pressure_change_Pa=float((ys[-1,n.Pidx]-ys[0,n.Pidx])*1e6),\n            seconds=time.monotonic()-tic)","final_energy_drift_MJ=float((energy[-1]-energy[0])/1e6),seconds=time.monotonic()-tic)")


def freeze():
    manifest=HERE/'transient_radiator_evidence.json';archive=HERE/'transient_radiator_source.zip'
    if manifest.exists() or archive.exists():raise FileExistsError('Preserve completed thermal evidence')
    driver=HERE/'transient_radiator_run.py';old=early_driver(driver.read_text()).encode();oldsha=hashlib.sha256(old).hexdigest()
    reports={};files=[]
    for name in NAMES:
        folder=ROOT/name;req=json.loads((folder/'input.json').read_text());s=json.loads((folder/'summary.json').read_text())
        if 'error' in s or not s['completed_cycle']:raise ValueError('Unresolved integration '+name)
        driver_name=str(driver)
        for p,h in req['source_sha256'].items():
            if p==str(driver) and digest(p)!=h:
                if h!=oldsha:raise ValueError('Unrecognized evaluated driver')
                driver_name='historical_driver/rated35_pass1.py'
            elif digest(p)!=h:raise ValueError('Evaluated input/equations changed '+p)
        for prefix in ('rated35','refined'):
            if name.startswith(prefix+'_pass'):
                i=int(name.split('pass')[-1])
                if i>1:
                    previous=ROOT/f'{prefix}_pass{i-1}'/'final_state.json'
                    if req['initial_state_sha256']!=digest(previous):raise ValueError('Changed handoff source')
                    if req['initial_state']!=json.loads(previous.read_text())['state']:raise ValueError('State reset between passes')
        reports[name]=dict(completed_cycle=True,driver_archive_path=driver_name,
            rating_passed=s['conservative_rated_margin_Pa']>0,qualified=False,operating_payoff_days=None)
        files += [folder/n for n in ('input.json','summary.json','final_state.json')]
    if reports['uncontrolled_replay']['rating_passed']:raise ValueError('Lost failed pressure case')
    for name in ('rated35_pass5','refined_pass5'):
        r=json.loads((ROOT/name/'summary.json').read_text())
        if max(r['max_fluid_endpoint_change_K'],r['max_solid_endpoint_change_K'])>.01:raise ValueError('Carried thermal state has not approached stated repeatability')
    with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=9) as z:
        for p in sorted(Path('atmo_scoops').rglob('*.py'))+sorted(HERE.glob('*.py')):
            info=zipfile.ZipInfo(str(p),date_time=(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,p.read_bytes())
        info=zipfile.ZipInfo('historical_driver/rated35_pass1.py',date_time=(1980,1,1,0,0,0));info.compress_type=zipfile.ZIP_DEFLATED;z.writestr(info,old)
    files += [HERE/n for n in ('transient_radiator_forcing.json','transient_radiator_forcing.npz','transient_radiator_results.json','transient_radiator_curves.npz','transient_radiator.png','transient_radiator.svg')]
    equations=hashlib.sha256((HERE/'transient_radiator.py').read_bytes()+(HERE/'radiator.py').read_bytes()).hexdigest()
    value=dict(canonical_equation_sha256=equations,environment=environment(),source_files={str(archive):digest(archive)},
        scope='Historical component equations and imposed load, not current primary-cycle acceptance.',
        checkpoints={str(ROOT):dict(original_validation=dict(cases=reports,exact_carried_states=True,qualified=False,operating_payoff_days=None),artifact_files={str(p):digest(p) for p in files})})
    manifest.write_text(json.dumps(value,indent=2)+'\n');print(json.dumps(reports,indent=2))


if __name__=='__main__':freeze()
