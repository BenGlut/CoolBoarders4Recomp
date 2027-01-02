#!/usr/bin/env python3
"""route_wide.py (a measure build, GAME_HD=<pack>): many more screens than route_hd. PART=menus (the main menu's entries), race (the choices before a run,
tricks, the pause), two (two players) or tourney (the last two are route_modes.py). It notes every rectangle of texture drawn, with its page and palette
(as route_rects.py), and at every picture the textured draws that got no HD picture, with the uploads the pack does not hold.
-> logs/ram/wide-<edition>-<part>.json. Coordinates, counts and hashes only."""
import json, os, sys, runpy
import steps, cb4
from cb4 import *
PART = os.environ.get('PART', 'menus'); HD = bool(os.environ.get('GAME_HD'))
IDX = {0x24: (2, 4, 6), 0x2c: (2, 4, 6, 8), 0x34: (2, 5, 8), 0x3c: (2, 5, 8, 11)}
seen = set(); done = [-99]; page = [0]; places = []; old = [0, 0]; scans = [0]
wait, plain_shot, see = steps.frames, steps.shot, cb4.screen
def note(front, t, clut, u, v, w, h):
    if w >= 2 and h >= 2: seen.add((front, t >> 7 & 3, (t & 15) * 64, (t >> 4 & 1) * 256, (clut & 63) * 16, clut >> 6 & 511, u, v, w, h))
def collect():
    s = call('gpu_ring_stats'); f = s['newest_frame'] - 2
    if f - done[0] < 20: return
    done[0] = f; front = int(see() != '')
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
def frames(n):
    while n > 0: k = min(n, 30); wait(k); n -= k; collect()
def save():
    os.makedirs(f'{W}/logs/ram', exist_ok=True)
    json.dump(dict(rects=sorted(seen), places=places), open(f'{W}/logs/ram/wide-{DISC}-{PART}.json', 'w'))
def shot(name):
    p = plain_shot(name)
    if name == 'look' or not HD: return p
    r = call('hd_textures'); now = [r['applied_draws'], r['draw_queries']]; d = [a - b for a, b in zip(now, old)]; old[:] = now; miss = {}
    if d[0] < d[1] and scans[0] < 50:
        scans[0] += 1
        for y in range(0, 512, 8):
            for x in range(0, 1024, 8):
                for u in call('hd_uploads', x=x, y=y).get('uploads', []):
                    if not u['in_pack'] and u['h'] > 1: miss[u['hash']] = [u['w'], u['h'], u['rect']]
        say(name, f'{d[0]} of {d[1]} textured draws with HD, {len(miss)} uploads not in the pack')
    places.append([os.path.basename(p), d[0], d[1], list(miss.values())]); save()
    return p
steps.frames = cb4.frames = frames; steps.shot = cb4.shot = shot

def back_to_main():
    for _ in range(10):
        if screen() == 'main': return True
        press('TRIANGLE', after=150)
    return False
def menus():
    to_main()
    for item in range(6):
        if not back_to_main(): say('main menu not reached before entry', item); break
        for _ in range(8): press('UP', after=20)
        for _ in range(item): press('DOWN', after=30)
        shot(f'm{item}-main'); press('CROSS', after=300); shot(f'm{item}-in'); say(f'entry {item}: screen "{screen()}"')
        if screen() in ('', 'name'): continue          # the events are the other parts'
        for row in range(6):                           # each line of the entry, what its choices show, and one level below
            for c in range(3): press('RIGHT', after=60); shot(f'm{item}-r{row}-right{c}')
            press('CROSS', after=250); shot(f'm{item}-r{row}-cross')
            for k in range(4): press('DOWN', after=50); shot(f'm{item}-r{row}-sub{k}')
            press('TRIANGLE', after=200)
            if screen() in ('', 'main'): break
            press('DOWN', after=60); shot(f'm{item}-r{row}-down')
def race():
    to_main(); reach('name', at('name'), keys='CROSS', patience=120); reach('event', at('event'), keys='CROSS', patience=120)
    stuck = 0
    for step in range(12):                             # game type done: difficulty, mountain, event, rider, board, stance
        s = screen()
        if s == '': break
        for k in range(8): press('RIGHT', after=60); shot(f'c{step}-right{k}')
        for k in range(8): press('DOWN', after=60); shot(f'c{step}-down{k}')
        press('CROSS', after=300); shot(f'c{step}-next'); say(f'choice {step}: screen "{s}" -> "{screen()}"')
        stuck = stuck + 1 if screen() == s else 0
        if stuck: press('UP', after=60)
        if stuck > 3: break
    reach('race', racing, keys='CROSS', patience=150, limit=240); shot('start')
    tricks = ('SQUARE', 'CIRCLE', 'TRIANGLE', 'L1', 'R1', 'L2', 'R2', 'LEFT+SQUARE', 'RIGHT+CIRCLE', 'UP+SQUARE', 'DOWN+CIRCLE', 'LEFT', 'RIGHT')
    t0 = time.time(); k = 0
    while time.time() - t0 < 200 and screen() == '':
        put(1, 'UP'); frames(150); put(1, 'UP+CROSS'); frames(40); put(1, tricks[k % len(tricks)]); frames(30); shot(f'trick{k}')
        put(1); frames(30); k += 1
        if k == 12:
            press('START', after=100); shot('pause')
            for j in range(6): press('DOWN', after=40); shot(f'pause-{j}')
            press('START', after=100)
    for j in range(6): press('CROSS', after=200); shot(f'after{j}')
try:
    if PART in ('menus', 'race'): globals()[PART](); report()
    else:
        os.environ['CB4_MODE'] = PART; os.environ.setdefault('LIMIT', '200')
        runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'route_modes.py'), run_name='__main__')
finally:
    save(); bad = [p for p in places if p[1] < p[2]]
    print(f'{len(seen)} rectangles; {len(places)} pictures, {len(bad)} with textured draws without HD; draws with HD '
          f'{sum(p[1] for p in places)} of {sum(p[2] for p in places)}')
print('WIDE OK', PART)
