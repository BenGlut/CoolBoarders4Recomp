#!/usr/bin/env python3
"""route_race.py: from power-on into one event (one player, single event, rookie, Vermont) and to its end, then CROSS through what follows. EVENT is
the line of the event list: 0 down hill, 1 slope style, 2 half pipe, 3 big air (the default: one jump, it ends by itself), 4 CBX. Holds UP (tuck) and
jumps now and then: it does not steer. Each sound gap is written with its clock time."""
from cb4 import *
EVENT = int(os.environ.get('EVENT', '3'))
LIMIT = int(os.environ.get('LIMIT', '200'))                                               # seconds in the event before the route gives up
to_main()
reach('name', at('name'), keys='CROSS', patience=120)
reach('event', at('event'), keys='CROSS', patience=120)
for _ in range(EVENT): press('DOWN', after=40)
shot('event-chosen')
reach('race', racing, keys='CROSS', patience=150, limit=240)
shot('race-start')
print('unknown dispatches at the start:', call('dispatch_stats').get('miss_total'))
gaps0 = sound()[0]; last = gaps0; t0 = time.time(); f0 = frame(); n = 0
while time.time() - t0 < LIMIT and screen() == '':
    put(1, 'UP')
    if n == 0: frames(100); say('in the event: %.1f new pictures a second, one every %.2f VBlanks' % pictures_a_second())
    else: frames(220)
    put(1, 'UP+CROSS'); frames(30); put(1, 'UP'); n += 1
    g = sound()[0]
    if g != last: say(f'{stamp()} sound: {g - last} gap(s), {g - gaps0} since the start of the race'); last = g
    shot(f'race-{n:03d}')
    put(1); press('TRIANGLE', after=60)                                                   # past the replay (NEXT)
put(1)
say(f'race left after {time.time() - t0:.0f} s, {(frame() - f0) / (time.time() - t0):.2f} VBlanks a second, screen "{screen()}"'); shot('after')
for k in range(8):
    press('CROSS', after=200); say(f'after {k}: screen "{screen()}"'); shot(f'after-{k}')
    if screen() == 'main': break
report(); print('sound gaps in the race:', last - gaps0, 'in all:', sound()[0], 'dropped:', sound()[1])
