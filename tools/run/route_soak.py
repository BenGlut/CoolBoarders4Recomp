#!/usr/bin/env python3
"""route_soak.py: 30 minutes without a stop (SOAK_MIN), Big Air after Big Air: results, rider, next event. Every minute: the new
pictures a second, the VBlanks a second, the sound gaps since the start and what the sound device took (audio_stats host) -> logs/soak.json.
Fails on a gap, on a minute below 48 VBlanks a second (58 on the American disc), or on code that nobody translated."""
import json
from cb4 import *
MINUTES = int(os.environ.get('SOAK_MIN', '30')); EVENT = int(os.environ.get('EVENT', '3'))
def host(): a = call('audio_stats'); h = a['taps'][2]; return h['frames'] / h['rate'], a.get('out', {})    # seconds of sound the device has taken
rows = []; events = 0
print('audio at the start:', {k: v for k, v in call('audio_stats').items() if k != 'taps'})
def minute():
    global mark, last
    g = sound()[0]
    if g != last: say(f'{stamp()} sound: {g - last} gap(s), {g - gaps0} since the start'); last = g    # the clock time, for stalls.py (C70)
    if time.time() - mark[0] < 60: return
    t, f = time.time(), frame(); pps, _ = pictures_a_second(); h, o = host()
    rows.append(dict(minute=len(rows) + 1, events=events, screen=screen(), pictures=round(pps, 1), vblanks=round((f - mark[1]) / (t - mark[0]), 2),
                     gaps=o.get('underruns', 0) - gaps0, host=round(h - heard, 1), seconds=round(t - start, 1)))
    say(rows[-1]); json.dump(rows, open(f'{W}/logs/soak.json', 'w'), indent=1); mark = (time.time(), frame())
to_main(); gaps0 = last = sound()[0]; heard = host()[0]; start = time.time(); mark = (start, frame())
reach('name', at('name'), keys='CROSS', patience=120)
reach('event', at('event'), keys='CROSS', patience=120)
for _ in range(EVENT): press('DOWN', after=40)
while time.time() - start < MINUTES * 60:
    # after its results the game goes back to the choice of the rider, not to the main menu: CROSS leads into the next event, as for a player
    reach('race', racing, keys='CROSS', patience=150, limit=240); t0 = time.time()
    while time.time() - t0 < 200 and screen() == '':
        put(1, 'UP'); frames(220); put(1, 'UP+CROSS'); frames(30); put(1); press('TRIANGLE', after=60); minute()
    if screen() != '': events += 1; shot(f'event-{events:02d}-end'); say(f'event {events} left, screen "{screen()}"')
    minute()
report()
print('audio at the end:', {k: v for k, v in call('audio_stats').items() if k != 'taps'})
bad = [r for r in rows if r['gaps'] or r['vblanks'] < (58 if DISC == 2 else 48)]
ran = time.time() - start; took = host()[0] - heard
print(f'host: the sound device took {took:.0f} s of sound in {ran:.0f} s ({took / ran:.3f})')     # C46: a count of 0 gaps says nothing below 0.97
if took < 0.97 * ran: fail('the sound device did not take the sound: the count of gaps says nothing')
print(f'{events} events in {MINUTES} minutes; minutes with a gap or below speed: {len(bad)}', bad[:3])
if bad: fail('a gap or a slow minute')
print('SOAK OK')
