"""Preserve equation provenance across one exact validator-only extension.

This is deliberately narrow: any other byte change in inputs.py disables the
alias; any other physical-file edit still changes the full fingerprint. Saved
old cycles remain historical evidence; new L/D cases need their own replay.
"""
import hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
OLD="    if (d.bore_m,d.clearance_m,d.length_diameter)!=(30.,.85,10.):raise ValueError('This release fixes 30 m bore / 31.7 m outside / 317 m length')"
NEW="    if (d.bore_m,d.clearance_m)!=(30.,.85) or not 8<=d.length_diameter<=15:raise ValueError('Study fixes 30 m bore / 31.7 m outside; L/D 8–15 is a search scope, not a structural qualification')"

def canonical_inputs(current):
    old=Path(__file__).with_name('inputs_before.py.txt').read_bytes()
    extended=old.replace(OLD.encode(),NEW.encode())
    if current==extended:return old
    return current

def equation_hash():
    chunks=[]
    for p in sorted((ROOT/'atmo_scoops').rglob('*.py')):
        data=p.read_bytes()
        if p.relative_to(ROOT).as_posix()=='atmo_scoops/transient/inputs.py':data=canonical_inputs(data)
        chunks.append(p.relative_to(ROOT).as_posix().encode()+data)
    return hashlib.sha256(b''.join(chunks)).hexdigest()
