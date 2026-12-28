#!/usr/bin/env python3
"""route_save.py: options menu, turn FIGHTING off, SAVE OPTIONS to the memory card (saves-test/), and check that the card holds the save."""
import glob
from cb4 import *
to_main()
press('DOWN', after=40); reach('options', at('options'), keys='CROSS', patience=200)
press('DOWN', after=40); shot('on-fighting'); press('CROSS', after=60); shot('fighting-toggled')
for _ in range(3): press('DOWN', after=40)
shot('on-save-options')
for k in range(4):
    press('CROSS', after=300); shot(f'save-{k}')
serial = {1: b'BESCES-02283', 2: b'BASCUS-94559'}[DISC]
cards = [p for p in glob.glob(f'{W}/saves-test/*.mc*') if serial in open(p, 'rb').read()]
print('cards with', serial.decode(), ':', [os.path.basename(p) for p in cards])
report()
if not cards: fail('nothing was saved on the memory card')
