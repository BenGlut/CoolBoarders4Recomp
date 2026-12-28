"""cb4.py: what the game says about where it is, for the routes. DISC=1 (Europe) or 2 (USA), as in env.sh.
MENU holds a pointer to the description of the screen shown by the front end (FRONTEND.BIN, its data): Europe 0x800D5D98, read in four memory
captures (main menu, game type, event, options); USA 0x800D62B0, found by the instructions that use the address. In a race the front end is gone."""
import os
from steps import *
DISC = int(os.environ.get('DISC', '1'))
MENU = {1: 0x800D5D98, 2: 0x800D62B0}[DISC]
# "name" is the name entry that follows "one player". USA: main and options read in memory, the two others found by comparing the two files.
SCREEN = {1: dict(main=0x800D0290, name=0x800D0330, event=0x800D1A10, options=0x800D1B08),
          2: dict(main=0x800D05C8, name=0x800D08C8, event=0x800D1F28, options=0x800D2020)}[DISC]
def screen():
    """The name of the screen shown, its address when it has no name yet, '' outside the front end."""
    p = u32(MENU)
    if not 0x800AB000 <= p < 0x800E0000: return ''
    return next((n for n, a in SCREEN.items() if a == p), f'{p:08x}')
def at(name): return lambda: screen() == name
def racing():
    """Europe only so far: the front end is gone and three words of the program say 1 (0 in every menu captured)."""
    return screen() == '' and all(u32(a) == 1 for a in (0x80073ABC, 0x80073CC0, 0x8007438C))
def sound():
    o = call('audio_stats').get('out', {}); return o.get('underruns', 0), o.get('overflow_drops', 0)
def stamp(): return time.strftime('%H:%M:%S')
def to_main():
    # CROSS too: with a save on the card the game stops on "Records & Options autoloaded" and waits for it
    put(1); reach('main', at('main'), keys='START CROSS', patience=250, limit=240); frames(200); shot('main')
