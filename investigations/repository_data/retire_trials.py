"""Retire exploratory trajectories, retaining exact inputs and scalar evidence.

Run only before the history filter. This never treats summaries as trajectories.
"""
import gzip
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess

ROOT = Path(__file__).resolve().parents[2]


def main():
    tracked = subprocess.check_output(['git', 'ls-files'], cwd=ROOT, text=True).splitlines()
    # Keep test inputs and the published reference byte-for-byte. Also preserve
    # every path explicitly registered by a historical validation manifest.
    protected = set()
    for p in list((ROOT / 'tests').glob('*.py')) + list((ROOT / 'investigations/publication_v1_0_1').glob('*.py')):
        for name in re.findall(r'results/[^\s\'"`<>]+?\.json(?:\.gz)?', p.read_text()):
            protected.add(name if name.endswith('.gz') else name + '.gz')
    for p in (ROOT / 'investigations').rglob('*.json'):
        if 'legacy_records' in str(p):
            continue
        try:
            obj = json.loads(p.read_text())
        except (ValueError, UnicodeError):
            continue
        if isinstance(obj, dict) and ('source_files' in obj or 'artifact_files' in obj):
            protected.update(re.findall(r'results/[^\s\"\\]+?\.json\.gz', p.read_text()))
    records = ROOT / 'investigations/repository_data/legacy_records'
    records.mkdir(exist_ok=True)
    register = {}
    for name in tracked:
        if not (name.startswith('results/transient/') and name.endswith('.json.gz')) or name in protected:
            continue
        path = ROOT / name
        raw = path.read_bytes()
        obj = json.loads(gzip.decompress(raw))
        if not isinstance(obj, dict) or 'time_s' not in obj or 'inputs' not in obj:
            continue
        n = len(obj['time_s'])
        # All top-level time histories are removed; scalar/nested metadata and
        # exact installed inputs, audits, closure and final ledgers are retained.
        removed = []
        def strip(v, prefix=''):
            if isinstance(v, dict):
                return {k: strip(w, prefix + '/' + k) for k, w in v.items()}
            if isinstance(v, list) and len(v) == n and n > 20:
                removed.append(prefix)
                return {'retired_time_series': True, 'samples': n, 'first': v[0], 'last': v[-1]}
            return v
        record = strip(obj)
        sha = hashlib.sha256(raw).hexdigest()
        commit = subprocess.check_output(['git', 'log', '-1', '--format=%H', '--', name], cwd=ROOT, text=True).strip()
        tree = subprocess.check_output(['git', 'rev-parse', commit + ':atmo_scoops'], cwd=ROOT, text=True).strip()
        record['_retired_trajectory'] = dict(original_path=name, original_sha256=sha,
            original_bytes=len(raw), removed_series=removed, recorded_commit=commit,
            source_subtree=tree, source_qualification='Source at the last commit of this output; not a certified generating-code fingerprint.',
            scope='Historical scalar evidence and exact inputs; NOT a trajectory or fresh validation.')
        dest = records / (sha + '.json.gz')
        dest.write_bytes(gzip.compress(json.dumps(record, separators=(',', ':')).encode(), mtime=0))
        register[name] = dict(record=dest.relative_to(ROOT).as_posix(), original_sha256=sha,
            original_bytes=len(raw), record_bytes=dest.stat().st_size, source_subtree=tree)
        backup = ROOT / '.local-artifacts/retired-trials' / name
        backup.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, backup)
    (records / 'register.json').write_text(json.dumps(register, indent=2) + '\n')
    (ROOT / '.local-artifacts/retired-trial-paths').write_text('\n'.join(register) + '\n')
    print(json.dumps(dict(files=len(register), original_bytes=sum(r['original_bytes'] for r in register.values()),
        record_bytes=sum(r['record_bytes'] for r in register.values()), protected=len(protected))))


if __name__ == '__main__':
    main()
