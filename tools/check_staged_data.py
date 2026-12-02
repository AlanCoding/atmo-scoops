#!/usr/bin/env python3
"""Reject accidental generated data and >1 MiB blobs from the Git index.

Only added/modified staged files are checked; retained historical fixtures are
not deleted or grandfathered when their contents change. No third-party deps.
"""
import fnmatch
import gzip
import io
import json
from pathlib import PurePosixPath
import subprocess
import sys

LIMIT = 1024 * 1024
EXCEPTIONS = 'tools/repository_data_exceptions.json'


def rejection(path, size, content=None):
    p = PurePosixPath(path)
    if path.startswith('.local-artifacts/') or p.suffix in ('.prof', '.pstats'):
        return 'local trajectory/profile artifact'
    if p.parts[0] in ('results', 'investigations'):
        if any(fnmatch.fnmatch(p.name, pat) for pat in ('eval_*.json', 'task_*.json', 'trajectory_*.json', 'trajectory_*.json.gz')):
            return 'regenerable optimizer/trajectory payload'
    if path.startswith('results/transient/') and path.endswith('.json.gz'):
        return 'full transient output; retain compact evidence and reproduction inputs'
    if size > LIMIT:
        return f'blob is {size:,} bytes; limit is {LIMIT:,} bytes'
    if path.endswith(('.json', '.json.gz')) and content is not None:
        if path.endswith('.gz'):
            try:
                with gzip.GzipFile(fileobj=io.BytesIO(content)) as f:
                    content = f.read(LIMIT + 1)
            except (OSError, EOFError):
                return 'invalid compressed JSON'
            if len(content) > LIMIT:
                return 'compressed JSON expands beyond 1 MiB; review as an explicit fixture'
        try:
            obj = json.loads(content)
        except (ValueError, UnicodeDecodeError):
            return None
        if isinstance(obj, dict) and isinstance(obj.get('history'), dict) and isinstance(obj.get('time_s'), list):
            return 'full cycle history; write it under .local-artifacts/'
    return None


def allowed(entry, oid):
    return (isinstance(entry, dict) and entry.get('git_blob') == oid
            and isinstance(entry.get('reason'), str) and bool(entry['reason'].strip()))


def git(*args):
    return subprocess.check_output(['git', *args], stderr=subprocess.DEVNULL)


def main():
    try:
        exceptions = json.loads(git('show', ':' + EXCEPTIONS))
    except subprocess.CalledProcessError:
        exceptions = {}
    paths = git('diff', '--cached', '--name-only', '--diff-filter=ACMR', '-z').decode().split('\0')
    errors = []
    for path in filter(None, paths):
        oid = git('rev-parse', '--verify', ':' + path).decode().strip()
        size = int(git('cat-file', '-s', oid))
        content = git('cat-file', 'blob', oid) if size <= LIMIT and path.endswith(('.json', '.json.gz')) else None
        reason = rejection(path, size, content)
        if reason and not allowed(exceptions.get(path), oid):
            errors.append(f'{path}: {reason}')
    if errors:
        print('Staged-data check rejected:\n  ' + '\n  '.join(errors), file=sys.stderr)
        print('Keep generated outputs in .local-artifacts/. For an intentional fixture or asset,\n'
              'stage an exact git_blob + reason entry in ' + EXCEPTIONS + '.', file=sys.stderr)
        return 1
    print('Staged-data check passed (size/history policy and exact-blob exceptions checked).')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
