#!/usr/bin/env python3
"""route_modes.py: the game types a single event does not show. CB4_MODE=two, four: Two or Four Player with two pads (the engine has two ports: four riders share them), the first event offered, every pad plays,
to its results, until the game asks for a set-up again.
CB4_MODE=tourney: One Player, the third game type (Tournament), then every event it gives, until the main menu is back. It does not steer: it holds UP and
jumps, presses CROSS on each screen between events, and writes each new screen with its picture. LIMIT: seconds for one event (420)."""
from cb4 import *
MODE = os.environ.get('CB4_MODE', 'tourney')       # not MODE: run.sh has a MODE of its own, the window
LIMIT = int(os.environ.get('LIMIT', '420')); PADS = dict(two=2, four=2).get(MODE, 1)
for p in range(1, PADS + 1): put(p)
to_main()
for _ in range(dict(two=1, four=2).get(MODE, 0)): press('DOWN', after=60)
shot('mode-chosen')
reach('next', lambda: screen() not in ('main', ''), keys='CROSS', patience=120); say(f'screen "{screen()}"'); shot('next')
TYPE = None                            # the screen that asks for the game type: the game comes back to it after the final standings
if MODE == 'tourney':
    reach('type', lambda: screen() not in ('main', 'name', ''), keys='CROSS', patience=120); shot('game-type'); TYPE = screen()
    frames(200); press('DOWN', after=60); press('DOWN', after=60); shot('tournament-chosen'); press('CROSS', after=200)
def play(n):
    gaps0 = sound()[0]; t0 = time.time(); f0 = frame(); k = 0; print('unknown dispatches:', call('dispatch_stats').get('miss_total'))
    while screen() == '':
        if time.time() - t0 > LIMIT: shot(f'e{n}-stuck'); fail(f'event {n} still running after {LIMIT} s')
        for p in range(1, PADS + 1): put(p, 'UP')
        frames(220)
        for p in range(1, PADS + 1): put(p, 'UP+CROSS')
        frames(30)
        for p in range(1, PADS + 1): put(p, 'UP')
        k += 1
        if time.time() - t0 > 150 and k % 4 == 0:      # a rider left against a fence never finishes: a touch of the direction
            for p in range(1, PADS + 1): put(p, 'UP+' + ('LEFT' if k % 8 else 'RIGHT'))
            frames(30)
        if PADS > 1 and k > 6 and k % 4 == 0: shot(f'e{n}-race-{k}')      # the later turns: riders 3 and 4
        if k in (1, 3, 6): shot(f'e{n}-race-{k}'); say(f'event {n}: %.1f new pictures a second, one every %.2f VBlanks' % pictures_a_second())
        for p in range(1, PADS + 1): put(p)
        for p in range(1, PADS + 1): press('TRIANGLE', port=p, after=60 // PADS)          # past the replay: each rider's own pad (they take turns)
    say(f'event {n} left after {time.time() - t0:.0f} s, {(frame() - f0) / (time.time() - t0):.2f} VBlanks a second, {sound()[0] - gaps0} sound gap(s), screen "{screen()}"')
events = 0; seen = []; last = None; same_screen = 0; steps_left = 2000; before = set(); wanted = int(os.environ.get('EVENTS', '1' if PADS > 1 else '0'))     # 0: all of them
while steps_left:
    steps_left -= 1; s = screen()
    if s == '':
        if racing(): events += 1; play(events); last = None
        else: frames(60)
        continue
    if s == 'main' and events: break
    if events and s == TYPE: break      # the tournament is over
    if not events and s != 'event': before.add(s)
    if wanted and events >= wanted and s in before: break      # past the results: the game asks for a set-up again
    same_screen = same_screen + 1 if s == last else 0; last = s
    if same_screen < 2: say(f'screen "{s}"'); shot(f'e{events}-screen')
    if same_screen > 25: shot('stuck'); fail(f'the screen "{s}" does not go on')
    seen.append(s); del seen[:-8]
    # two or three screens that send back to each other: "overwrite file?" answers NO by default, then asks for the block again
    if same_screen == 0 and seen.count(s) >= 3 and len(set(seen)) <= 3: press('UP', port=1, after=60); say('UP, then')
    press('CROSS', port=1 + same_screen // 3 % PADS, after=150)
else: fail('the screens after the events did not come to an end')
shot('end'); say(f'{events} event(s), screen "{screen()}"')
report(); print('sound gaps in all:', sound()[0], 'dropped:', sound()[1])
if not events or (not wanted and screen() not in ('main', TYPE)): fail('the events were not all played to their end')
print('MODE OK', MODE, events)
