#!/usr/bin/env python3
"""route_state.py save|load: a save state in slot 1, made in a Big Air run or loaded from the main menu (to prove that a state made by the last public
version is still there, and works, after the update)."""
import sys
from cb4 import *
to_main()
mode = call('dithering').get('mode'); say(f'dithering mode {mode} (1 on, 0 off)')      # 0.3.0: off for a player who never chose, updates included
if sys.argv[1] == 'load' and mode != 0: fail('dithering is not off after the update')
if sys.argv[1] == 'save':
    reach('name', at('name'), keys='CROSS', patience=120); reach('event', at('event'), keys='CROSS', patience=120)
    for _ in range(3): press('DOWN', after=40)
    reach('race', racing, keys='CROSS', patience=150, limit=240); put(1, 'UP'); frames(400); put(1); shot('state-saved')
    say('save:', call('savestate', op='save', slot=1)); frames(200)
else:
    say('load:', call('savestate', op='load', slot=1)); time.sleep(5); frames(200); shot('state-loaded')
    say(f'after the load: screen "{screen()}"'); 
    if screen() != '': fail('the state did not bring the game back into the run')
report(); print('STATE', sys.argv[1], 'OK')
