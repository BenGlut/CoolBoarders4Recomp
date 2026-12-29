#!/usr/bin/env python3
"""route_hd.py: menus, start of a run, down the hill, pause, with a picture at each place (logs/walk). With GAME_HD=<pack> (run.sh) it also prints,
place by place, the engine's count of textured draws that took an HD picture and the live uploads that the pack does not hold -> logs/hd-count.json.
DITHER=1: each place also in the three dithering modes -> logs/dither.
Run it without GAME_HD too and compare the pictures."""
import json
from cb4 import *
ON = bool(os.environ.get('GAME_HD')); rows = {}; old = [0, 0]
def read():
    r = call('hd_textures')
    if not r.get('replacements') or not r.get('replacement_count'): fail(f'no HD pack is loaded: {r}')
    return [r['applied_draws'], r['draw_queries']]
def place(name):
    global old
    frames(100); shot(('hd-' if ON else 'sd-') + name)
    if os.environ.get('DITHER'):    # rule C92: the same place in the three dithering modes (1 on the console's grid, 0 off, 2 fine); 6 VBlanks: the screen is one game frame behind
        os.makedirs(f'{W}/logs/dither', exist_ok=True)
        for m in (1, 0, 2): call('dithering', mode=m); frames(6); call('screenshot_hires', path=f"{W}/logs/dither/{'hd' if ON else 'sd'}-{name}-{m}.png")
        call('dithering', mode=1)
    if not ON: return
    os.makedirs(f'{W}/logs/stills', exist_ok=True)                                        # the picture at the internal resolution, for the page of the game
    if not call('screenshot_hires', path=f'{W}/logs/stills/{name}.png').get('ok'): say(name, 'no picture at the internal resolution')
    old = read(); frames(100); now = read(); d = [a - b for a, b in zip(now, old)]; miss = {}
    for y in range(0, 512, 8):
        for x in range(0, 1024, 8):
            for u in call('hd_uploads', x=x, y=y).get('uploads', []):
                if not u['in_pack'] and u['h'] > 1: miss[u['hash']] = [u['w'], u['h'], u['rect']]
    rows[name] = dict(applied=d[0], draws=d[1], not_in_pack=miss); say(name, f'{d[0]} of {d[1]} textured draws with HD, {len(miss)} uploads not in the pack:', list(miss.values()))
to_main(); place('main')
reach('name', at('name'), keys='CROSS', patience=120)
reach('event', at('event'), keys='CROSS', patience=120); place('event')
for k in range(3): press('CROSS', after=300)
place('board')
reach('race', racing, keys='CROSS', patience=150, limit=240); place('start')
put(1, 'UP'); frames(600); place('slope'); frames(500); place('slope-2'); put(1)
press('START', after=100); place('pause')
if ON: json.dump(rows, open(f'{W}/logs/hd-count.json', 'w'), indent=1); print({k: v for k, v in call('hd_textures').items() if k in ('replacement_count', 'diagnostic', 'format')})
report(); print('HD ROUTE OK')
