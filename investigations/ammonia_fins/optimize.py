"""Primary fixed-540 m search: seven hardware/closure coordinates plus apogee.

The fixed-apogee release remains an archived checkpoint in release_*.json.
Continuation records use orbit_*; full histories and probe caches stay local.
"""
import sys
from .release import main

if __name__=='__main__':
    main(['--apogee','--base','speed_seed.json','--label','orbit','--workers','8',*sys.argv[1:]])
