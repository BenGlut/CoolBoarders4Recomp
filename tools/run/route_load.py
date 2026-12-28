#!/usr/bin/env python3
"""route_load.py: after route_save.py and a restart: options menu (FIGHTING reads ON again), LOAD OPTIONS, and the pictures show FIGHTING OFF."""
from cb4 import *
to_main()
press('DOWN', after=40); reach('options', at('options'), keys='CROSS', patience=200); shot('before-load')
for _ in range(5): press('DOWN', after=40)
shot('on-load-options')
for k in range(3):
    press('CROSS', after=300); shot(f'load-{k}')
report()
