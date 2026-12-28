#!/usr/bin/env python3
"""route_load.py: after route_save.py and a restart. The game loads the options from the card by itself: the options menu then reads FIGHTING OFF
(look at the picture "after-restart")."""
from cb4 import *
to_main()
press('DOWN', after=40); reach('options', at('options'), keys='CROSS', patience=200); frames(100); shot('after-restart')
report()
