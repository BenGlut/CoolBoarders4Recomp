"""cb4.py: what the game says about where it is, for the routes. DISC=1 (Europe) or 2 (USA), as in env.sh.
MENU holds a pointer to the description of the screen shown by the front end (FRONTEND.BIN, its data): Europe 0x800D5D98, read in four memory
captures (main menu, game type, event, options); USA 0x800D62B0, found by the instructions that use the address. In a race the front end is gone."""
import os
from steps import *
DISC = int(os.environ.get('DISC', '1'))
MENU = {1: 0x800D5D98, 2: 0x800D62B0}[DISC]
# "name" is the name entry that follows "one player". All four of the USA seen in memory or reached by a route.
SCREEN = {1: dict(main=0x800D0290, name=0x800D0330, event=0x800D1A10, options=0x800D1B08),
          2: dict(main=0x800D05C8, name=0x800D0668, event=0x800D1F28, options=0x800D2020)}[DISC]
def screen():
    """The name of the screen shown, its address when it has no name yet, '' outside the front end."""
    p = u32(MENU)
    if not 0x800AB000 <= p < 0x800E0000: return ''
    return next((n for n, a in SCREEN.items() if a == p), f'{p:08x}')
def at(name): return lambda: screen() == name
_gone = [None]
def racing():
    """The front end has been gone for 300 frames: the game is in an event."""
    if screen() != '': _gone[0] = None; return False
    f = frame(); _gone[0] = f if _gone[0] is None else _gone[0]
    return f - _gone[0] >= 300
def pictures_a_second(seconds=4):
    """New pictures the game shows: how often the displayed part of video memory changes, per second and per VBlank."""
    end = time.time() + seconds; last = None; n = 0; f0 = frame(); t0 = time.time()
    while time.time() < end:
        s = call('gpu_state'); k = (s.get('display_x'), s.get('display_y'))
        if last is not None and k != last: n += 1
        last = k
    return n / (time.time() - t0), (frame() - f0) / max(n, 1)
def sound():
    o = call('audio_stats').get('out', {}); return o.get('underruns', 0), o.get('overflow_drops', 0)
def stamp(): return time.strftime('%H:%M:%S')
def to_main():
    # CROSS too: with a save on the card the game stops on "Records & Options autoloaded" and waits for it
    put(1); reach('main', at('main'), keys='START CROSS', patience=250, limit=240); frames(200); shot('main')
