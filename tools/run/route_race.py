#!/usr/bin/env python3
"""route_race.py: from power-on into the first race (one player, single event, rookie, Vermont, downhill) and to its end, then CROSS through what
follows. Holds UP (tuck) and jumps now and then: it does not steer, so it is slow and falls. Each sound gap is written with its clock time."""
from cb4 import *
to_main()
reach('type', at('type'), keys='CROSS', patience=120)
reach('event', at('event'), keys='CROSS', patience=120)
reach('race', racing, keys='CROSS', patience=150, limit=240)
frames(100); shot('race-start')
print('unknown dispatches at the start:', call('dispatch_stats').get('miss_total'))
gaps0 = sound()[0]; last = gaps0; t0 = time.time(); f0 = frame(); n = 0
while time.time() - t0 < 420 and screen() == '':
    put(1, 'UP'); frames(220); put(1, 'UP+CROSS'); frames(30); put(1, 'UP'); n += 1
    g = sound()[0]
    if g != last: say(f'{stamp()} sound: {g - last} gap(s), {g - gaps0} since the start of the race'); last = g
    if n % 3 == 0: shot(f'race-{n:03d}')
put(1)
say(f'race left after {time.time() - t0:.0f} s, {(frame() - f0) / (time.time() - t0):.2f} VBlanks a second, screen "{screen()}"'); shot('after')
for k in range(8):
    press('CROSS', after=200); say(f'after {k}: screen "{screen()}"'); shot(f'after-{k}')
    if screen() == 'main': break
report(); print('sound gaps in the race:', last - gaps0, 'in all:', sound()[0], 'dropped:', sound()[1])
