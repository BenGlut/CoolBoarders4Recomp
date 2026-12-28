#!/usr/bin/env python3
"""rects_from_capture.py <rects-N.json> [<edition suffix>] - from what tools/run/route_rects.py noted in video memory to the tables of cb4_rects.py:
which rectangle of which sheet is drawn with which palette. Each disc has its own sheets (the American one is laid out differently), so each needs its
own capture. Coordinates only. Where the sheets sit in video memory: see cb4_textures.py."""
import json, sys
def tables(rows):
    T = dict(UI=set(), HUD=set(), HUD_OWN=set(), TILES=set())
    for front, mode, px, py, cx, cy, u, v, w, h in rows:
        if mode > 1: continue
        per = 4 if mode == 0 else 2
        def place(name, X, Y, words, high, at):
            x, y = (px - X) * per + u, py - Y + v
            if px >= X and py >= Y and x + w <= words * per and y + h <= high: T[name].add((mode, at, x, y, w, h)); return True
        in_ = lambda X, Y, words, high: X <= cx < X + words and Y <= cy < Y + high
        if front:
            if in_(256, 256, 753, 257): place('UI', 256, 256, 753, 257, (cy - 256) * 753 + cx - 256)
        elif cy == 255 and cx >= 640: place('HUD', 896, 0, 128, 250, cx - 640)
        elif in_(896, 0, 128, 250): place('HUD_OWN', 896, 0, 128, 250, cy * 128 + cx - 896)
        elif in_(0, 256, 1024, 192): place('TILES', 0, 256, 1024, 192, (cy - 256) * 1024 + cx)
    return {k: sorted(s) for k, s in T.items()}
if __name__ == '__main__':
    suffix = sys.argv[2] if len(sys.argv) > 2 else ''
    for name, entries in tables(json.load(open(sys.argv[1]))).items():
        out = []; line = '   '
        for e in entries:
            s = ' (%s),' % ','.join(map(str, e))
            if len(line) + len(s) > 150: out.append(line); line = '   '
            line += s
        print('%s%s = (' % (name, suffix)); print('\n'.join(out + [line + ')']))
