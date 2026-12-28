#!/usr/bin/env python3
"""route_pads.py: does the game see more than one pad? Main menu with a second pad, what the port says, and whether Two Player can be chosen."""
from cb4 import *
put(1); put(2)
to_main(); frames(200)
def look(n):
    say(n, 'pad_status', call('pad_status')); say(n, 'sio_state', {k: v for k, v in call('sio_state').items() if 'pad' in k or 'connect' in k or 'multi' in k}); shot(n)
look('two-pads')
press('DOWN', after=150); shot('down')
press('UP', after=150)
call('set_input', port=2, buttons=hex(NONE), connected=0); frames(150); put(2); frames(200); look('replugged')
press('DOWN', after=150); shot('down-replugged')
press('UP', after=100)
for _ in range(3): press('START', port=2, after=100)
look('after-start-2'); press('DOWN', after=150); shot('down-2')
report()
