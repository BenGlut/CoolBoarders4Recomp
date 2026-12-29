#!/usr/bin/env python3
"""film.py <folder> [seed]: film 30 seconds of a run down the mountain (model: Tony Hawk 4's film.py): every guest picture (frames/f0000.png and up), the
game's sound (sound.wav), inputs.txt, take.txt. The same moves are played from the same save state twice: picture by picture, then at a stretch for the sound;
the two must end on the same picture. Another seed is another run. EVENT: the line of the event list (0, down hill). EVERY=150: a quick look at a seed.
Start: IR=4x PSX_X_DEBUG_PAUSE=1 [GAME_HD=<pack>] tools/run/run.sh build-measure tools/run/film.py <folder> [seed]
(build-measure: a player build records no sound)
SIDE=hd, then SIDE=original with the same <folder> and seed (farm.sh take): the two sides of one run for the site. The first saves the state with the
HD textures on and films it into <folder>/hd; the second loads that very state without them and films into <folder>/original. The console's memory at
the end of the run is compared: the two sides must have played the same."""
import random, sys, filecmp, hashlib
from cb4 import *

SIDE = os.environ.get('SIDE', ''); OUT = os.path.abspath(sys.argv[1]); FRAMES = f'{OUT}/{SIDE or "frames"}'; os.makedirs(FRAMES, exist_ok=True)
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 4; EVERY = int(os.environ.get('EVERY', '1')); EVENT = int(os.environ.get('EVENT', '0'))
RATE = 60 if DISC == 2 else 50; NEED = 30 * RATE; random.seed(SEED)
MOVES = [  # one move: (buttons, pictures) after one another
    [('UP', 60)], [('UP+CROSS', 30), ('UP', 40)], [('LEFT', 10), ('UP', 30)], [('RIGHT', 10), ('UP', 30)],
    [('UP+CROSS', 40), ('SQUARE', 10), ('UP', 40)], [('UP+CROSS', 40), ('CIRCLE', 14), ('UP', 40)]]
runs = [('UP', 100)]
while sum(n for _, n in runs) < NEED: runs += random.choices(MOVES, [5, 3, 3, 3, 2, 2])[0]
over = sum(n for _, n in runs) - NEED
while over > 0:                                              # the last moves are cut until the run is NEED pictures long
    k, n = runs.pop(); cut = min(n, over); over -= cut
    if n > cut: runs.append((k, n - cut))

def step(n):
    r = call('step', frames=n, wait=True)
    if not r.get('ok'): fail(f'no step: {r}')
def state(op):
    r = call('savestate', slot=4, op=op)
    if not r.get('ok'): fail(f'state {op}: {r}')
    step(2); end = time.time() + 20
    while call('savestate_status').get('pending'):
        if time.time() > end: fail(f'state {op} never happened')
        time.sleep(0.02)
def tap(): return call('audio_wav', path=f'{W}/logs/one.wav', tap=0, start=-1, count=1)['tap_total']
def still(path):
    if not call('screenshot_hires', path=path).get('ok'): fail('no picture')
def play(pictures, last):
    """the run from the save state -> the sound samples from its first picture to its last; its last picture goes to <last>"""
    state('load'); step(4); at = 0; a = tap()      # the first pictures after a load still show the state's own low resolution one
    for keys, n in runs:
        put(1, keys)
        if pictures:
            for _ in range(n):
                step(1)
                if at % EVERY == 0: still(f'{FRAMES}/f{at:04d}.png')
                at += 1
        else: step(n)
    b = tap(); still(last); put(1); return a, b

def memory(): return hashlib.sha1(b''.join(ram(a, 0x1000) for a in range(0x80010000, 0x80200000, 0x1000))).hexdigest()
to_main()
if SIDE != 'original':
    reach('name', at('name'), keys='CROSS', patience=120)
    reach('event', at('event'), keys='CROSS', patience=120)
    for _ in range(EVENT): press('DOWN', after=40)
    reach('race', racing, keys='CROSS', patience=150, limit=240)
r = call('pause')
if not r.get('ok'): fail(f'{r} (PSX_X_DEBUG_PAUSE=1 is missing)')
if SIDE != 'original': step(200); state('save')
state('load'); step(100)          # the first load of a run of the program does not replay the same
play(False, f'{OUT}/end-0.png')
a, b = play(True, f'{OUT}/end-1.png'); end = memory()
a2, b2 = play(False, f'{OUT}/end-2.png')
same = filecmp.cmp(f'{OUT}/end-1.png', f'{OUT}/end-2.png', shallow=False)
say('filmed and played again:', 'the same last picture' if same else 'NOT THE SAME', 'samples', a2, b2)
if SIDE != 'original':
    r = call('audio_wav', path=f'{OUT}/sound.wav', tap=0, start=str(a2), count=str(b2 - a2))
    if not r.get('ok'): fail(f'no sound: {r}')
with open(f'{OUT}/inputs.txt', 'w') as f:
    for keys, n in runs: f.write(f'{n} {keys or "-"}\n')
miss = call('dispatch_stats').get('miss_total')
open(f'{OUT}/take{"-" + SIDE if SIDE else ""}.txt', 'w').write(f'''Cool Boarders 4 ({"USA" if DISC == 2 else "Europe"}), build of this project on macOS, seed {SEED}: event {EVENT} of one player, single event
pictures: {SIDE or "frames"}/f0000.png and up, every {EVERY} of {NEED} guest pictures, {RATE} a second, internal resolution {os.environ.get('IR', 'native')}, HD textures {"on" if os.environ.get('GAME_HD') else "off"}, dithering {os.environ.get('PSX_DITHERING', '1')}
sound: sound.wav, 44100 Hz stereo, {b2 - a2} samples, the same inputs played again from the same save state
how it was played: by a script, not a person: from a save state at the start of the event
played again for the sound: {"the same last picture" if same else "NOT the same last picture"}
unknown dispatches: {miss}
console memory at the end of the filmed run: {end}
''')
if SIDE == 'hd': open(f'{OUT}/end-memory.txt', 'w').write(end)
if SIDE == 'original':
    was = open(f'{OUT}/end-memory.txt').read()
    say('console memory at the end:', 'the same on both sides' if was == end else 'DIFFERS between the sides')
    if was != end: fail('the two sides did not play the same')
if miss != 0: fail('code was called that nobody translated')
if not same: fail('the sound is not of the same play')
report(); print('FILM OK')
