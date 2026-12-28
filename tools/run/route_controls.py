#!/usr/bin/env python3
"""route_controls.py: the game's own controller screen (options menu, first line), for the list of controls of the page of the game."""
from cb4 import *
to_main()
press('DOWN', after=40); reach('options', at('options'), keys='CROSS', patience=200); frames(100)
press('CROSS', after=250); shot('controller'); say(f'screen "{screen()}"')
press('DOWN', after=100); shot('controller-down')
press('RIGHT', after=100); shot('controller-right')
report()
