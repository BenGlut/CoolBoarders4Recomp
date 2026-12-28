#!/usr/bin/env python3
"""cb4_hdpack.py - make an HD texture pack for Cool Boarders 4 (PS1, European or American disc) from your own disc. Python 3, standard library only.

  cb4_hdpack.py <disc.cue | disc.bin> --out <pack dir> [--ai [<Real-ESRGAN dir>]] [--gpu N] [--jobs N]

The launcher runs it for you: Mods page, "HD Textures (from your disc)". This is the command line version.
Every picture is made 4 times larger, with its own colours. Keep the pack on your machine: it is made from the game's artwork. This tool contains no
game data. The two passes are explained in dualpass.py (common to several ports); what is on the disc, in cb4_textures.py.

Files read by psxrecomp: Hashes.ini + cb4-texture-replacements/TTTTTTTT-PPPPPPPP.png, T = CRC-32 of what the game sends to the video memory, P = CRC-32
of the palette."""
import os, struct, sys, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cb4_rects as r, cb4_textures as t, dualpass as d
VERSION = 4      # raise it when the pictures change: the launcher then makes the pack again
PIECE = 256      # a large picture is cut into pieces that the AI's pages can hold; each piece sees what lies around it

def piece(full, W, H, pal, x, y, w, h, across):
    """the Art of the rectangle of a picture that goes on around it. across: the picture's left and right edges join (the panorama)"""
    m = d.PAD; col = lambda i, j: pal[full[min(max(j, 0), H - 1) * W + (i % W if across else min(max(i, 0), W - 1))]]
    px = b''.join(full[(y + j) * W + x:(y + j) * W + x + w] for j in range(h))
    return px, [col(i, j) for j in range(y - m, y + h + m) for i in range(x - m, x + w + m)]

def tile(px, pal, w, h):
    """a tile of the snow, the rocks, the huts: where its opposite borders join, both passes go on over the joint"""
    col = [pal[i] for i in px]; ys, xs = d.around(w, h, *d.opposite(col, w, h))
    return d.Art(w, h, px, pal, [col[y * w + x] for y in ys for x in xs], d.PAD, flat=False)

def rects(s, sheet, table, block, add, follow):
    """letters and icons: each rectangle with its own palette, taken from the sheet or from the palette block. follow: the mode (0 or 1) whose palettes
    the disc cannot tell (they spill over the sheet, or change with the mountain): those rectangles go into the picture that follows any palette"""
    W = s.words * 2
    for mode, at, x, y, w, h in table:
        per = 4 if mode == 0 else 2
        if x + w > s.words * per or y + h > s.h: continue
        # the clock's digits (6 x 7) and the boxes of the top bar (TIME, KPH, RUN #1: 12 high) have soft edges a dot wide: the first pass turns
        # their letters into lumps, they stay as on the disc
        if min(w, h) < 8 or (h == 12 and table in (r.HUD, r.HUD_OWN)): continue
        # a word that stays as on the disc starts just under this drawing: the game samples the row above the word, and the passes darken the drawing's
        # edge there (marks above SOUND and RESTART in the pause menu). The drawing gives its last row back to the disc's.
        if table in (r.HUD, r.HUD_OWN) and any(e[5] == 12 and e[3] == y + h and e[2] < x + w and x < e[2] + e[4] for e in r.HUD + r.HUD_OWN): h -= 1
        pal = struct.unpack_from('<%dH' % (16 if mode == 0 else 256), block, at * 2)
        if mode == 0: px = bytes(s.data[(y + j) * W + i // 2] >> (i & 1) * 4 & 15 for j in range(h) for i in range(x, x + w))
        else: px = b''.join(s.data[(y + j) * W + x:(y + j) * W + x + w] for j in range(h))
        if not any(pal[v] for v in set(px)): continue
        f = int(mode == follow); n = add((w, h, px, pal, f), lambda: d.Art(w, h, px, pal, small=min(w, h) < 12, follow=f))
        if f: sheet.setdefault('index', (mode, {}))[1].setdefault((x, y, w, h), n)
        else: sheet['put'].setdefault((mode, pal), {})[x, y, w, h] = n

def read(source, only, say):
    arts, known, sheets = [], {}, {}; say(.1, 'Reading the disc')
    def add(key, make):
        if key not in known: known[key] = len(arts); arts.append(make())
        return known[key]
    for s in t.textures(t.Disc(source)):
        if only and s.kind not in only.split(','): continue
        crc = zlib.crc32(s.data); W = s.words * 2; full = s.data
        sheet = sheets.setdefault(crc, dict(w=s.words, h=s.h, data=s.data, put={}))
        if s.kind == 'ui': rects(s, sheet, r.UI, s.data, add, 1); continue
        if s.kind == 'hud': rects(s, sheet, r.HUD, s.block, add, 0); rects(s, sheet, r.HUD_OWN, s.data, add, 0); continue
        if s.kind == 'tiles': rects(s, sheet, r.TILES, s.data, add, 0)
        if s.kind == 'rider':
            # an opponent wears 192 colours of its own at the head of a palette whose rest is what was there before: the picture follows any palette
            pal = s.palettes[0]; places = sheet.setdefault('index', (1, {}))[1]
            for y, h in ((0, 64), (64, s.h - 64)):                  # the game sends the top 64 rows once more, over the whole picture
                px, around = piece(full, W, s.h, pal, 0, y, W, h, False)
                places[0, y, W, h] = add((W, h, px, pal, tuple(around)), lambda: d.Art(W, h, px, pal, around, d.PAD, follow=1))
            top = s.data[:W * 64]; sheets.setdefault(zlib.crc32(top), dict(w=s.words, h=64, data=top, put={}, index=(1, {(0, 0, W, 64): places[0, 0, W, 64]})))
            continue
        for pal in s.palettes:
            if (1, pal) in sheet['put']: continue
            put = sheet['put'][1, pal] = {}
            def whole(x, y, w, h, across=False):
                px, around = piece(full, W, s.h, pal, x, y, w, h, across)
                if any(pal[v] for v in set(px)): put[x, y, w, h] = add((w, h, px, pal, tuple(around)), lambda: d.Art(w, h, px, pal, around, d.PAD))
            if s.kind == 'tiles':
                for y in range(0, 160, 32):
                    for x in range(0, W // 2, 32):
                        px = b''.join(full[(y + j) * W + x:(y + j) * W + x + 32] for j in range(32))
                        if any(pal[v] for v in set(px)): put[x, y, 32, 32] = add((32, 32, px, pal), lambda: tile(px, pal, 32, 32))
                for x in range(W // 2, W, PIECE): whole(x, 0, PIECE, 160)
            else:
                for x in range(0, W, PIECE): whole(x, 0, min(PIECE, W - x), s.h, s.kind == 'panorama')
            if not put: del sheet['put'][1, pal]
    return arts, {crc: s for crc, s in sheets.items() if s['put'] or s.get('index')}

if __name__ == '__main__':
    d.run(d.Tool('Cool Boarders 4', 'cb4_hdpack.py', VERSION, 'cb4-texture-replacements', read, __doc__, few=300,
                 only=('--only', 'only these kinds of picture, for a test: rider,background,tiles,panorama,ui,hud')))
