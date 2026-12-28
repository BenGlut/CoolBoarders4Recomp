#!/usr/bin/env python3
"""route_rects.py (a measure build): through the menus, one Big Air to its results, the pause, the options and the credits, noting every rectangle of
texture that is drawn with its page and palette -> logs/ram/rects-<edition>.json. Letters and icons sit on large sheets with many palettes: this says
which palette goes with which rectangle. Coordinates only."""
import json
import steps
from cb4 import *
IDX = {0x24: (2, 4, 6), 0x2c: (2, 4, 6, 8), 0x34: (2, 5, 8), 0x3c: (2, 5, 8, 11)}
seen = set(); done = [-99]; page = [0]; wait = steps.frames
def note(front, t, clut, u, v, w, h):
    if w >= 2 and h >= 2: seen.add((front, t >> 7 & 3, (t & 15) * 64, (t >> 4 & 1) * 256, (clut & 63) * 16, clut >> 6 & 511, u, v, w, h))
def collect():
    s = call('gpu_ring_stats'); f = s['newest_frame'] - 2
    if f - done[0] < 20: return
    done[0] = f; front = int(screen() != '')
    for e in call('gpu_frame_dump', frame=f, count=8000).get('entries', []):
        op = int(e['op'], 16); w = [int(x, 16) for x in e['w']]
        if op == 0xe1: page[0] = w[0] & 511
        elif op & 0xfc in IDX:
            uv = [w[i] for i in IDX[op & 0xfc] if i < len(w)]
            if len(uv) < 3: continue
            page[0] = uv[1] >> 16 & 511; us = [a & 255 for a in uv]; vs = [a >> 8 & 255 for a in uv]; a, b = max(us) - min(us), max(vs) - min(vs)
            note(front, page[0], uv[0] >> 16, min(us), min(vs), a + (a & 1), b + (b & 1))
        elif op & 0xfc in (0x64, 0x74, 0x7c):
            a, b = {0x74: (8, 8), 0x7c: (16, 16)}.get(op & 0xfc) or (w[3] & 1023, w[3] >> 16 & 511)
            note(front, page[0], w[2] >> 16, w[2] & 255, w[2] >> 8 & 255, a, b)
def save():
    os.makedirs(f'{W}/logs/ram', exist_ok=True); json.dump(sorted(seen), open(f'{W}/logs/ram/rects-{DISC}.json', 'w')); say(len(seen), 'rectangles so far')
def frames(n):
    while n > 0: k = min(n, 60); wait(k); n -= k; collect()
steps.frames = frames
to_main(); save()
reach('name', at('name'), keys='CROSS', patience=120)
reach('event', at('event'), keys='CROSS', patience=120)
for _ in range(4): press('DOWN', after=60)
for _ in range(1): press('UP', after=60)
save()
for k in range(3): press('CROSS', after=300); shot(f'select-{k}')
reach('race', racing, keys='CROSS', patience=150, limit=240); save()
press('START', after=100); shot('pause')
for _ in range(5): press('DOWN', after=40)
press('START', after=100)
t0 = time.time()
while time.time() - t0 < 120 and screen() == '':
    put(1, 'UP'); frames(220); put(1, 'UP+CROSS'); frames(30); put(1); press('TRIANGLE', after=60)
save(); shot('results')
for k in range(8):
    press('CROSS', after=200); shot(f'after-{k}'); say('screen', screen())
    if screen() == 'main': break
save()
if screen() == 'main':
    press('DOWN', after=40); press('CROSS', after=300); shot('options')
    for k in range(8): press('DOWN', after=40)
    press('TRIANGLE', after=300); press('DOWN', after=40); press('CROSS', after=600); shot('credits')
save(); report(); print('RECTS OK')
