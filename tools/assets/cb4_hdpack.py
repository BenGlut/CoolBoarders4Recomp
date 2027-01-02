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
VERSION = 8      # raise it when the pictures change: the launcher then makes the pack again
PIECE = 256      # a large picture is cut into pieces that the AI's pages can hold; each piece sees what lies around it

def names(at, places): return tuple((0, at, x, y, 62, 12) for x, y in places)
def grid(columns, rows): return [(x, y) for x in columns for y in rows]
# the riders' names on the sheet of a run: a capture only sees the ones of its run, so they are listed here (place read on the disc's sheet)
NAMES = names(11696, [(68, 149), (132, 149), (256, 149), (256, 170), (256, 182)] + grid((64, 128, 192), (170, 182, 194, 206, 218)))
NAMES_US = names(11952, [(256, 104), (68, 159), (132, 159), (256, 159), (192, 180), (192, 192)] + grid((64, 128), (180, 192, 204, 216, 228)))

def piece(full, W, H, pal, x, y, w, h, across):
    """the Art of the rectangle of a picture that goes on around it. across: the picture's left and right edges join (the panorama)"""
    m = d.PAD; col = lambda i, j: pal[full[min(max(j, 0), H - 1) * W + (i % W if across else min(max(i, 0), W - 1))]]
    px = b''.join(full[(y + j) * W + x:(y + j) * W + x + w] for j in range(h))
    return px, [col(i, j) for j in range(y - m, y + h + m) for i in range(x - m, x + w + m)]

def tile(px, pal, w, h):
    """a tile of the snow, the rocks, the huts: where its opposite borders join, both passes go on over the joint"""
    col = [pal[i] for i in px]; ys, xs = d.around(w, h, *d.opposite(col, w, h))
    return d.Art(w, h, px, pal, [col[y * w + x] for y in ys for x in xs], d.PAD, flat=False)

def rects(s, sheet, table, block, add, follow, bar=False):
    """letters and icons: each rectangle with its own palette, taken from the sheet or from the palette block. follow: the mode (0 or 1) whose palettes
    the disc cannot tell (they spill over the sheet, or change with the mountain): those rectangles go into the picture that follows any palette"""
    W = s.words * 2
    for mode, at, x, y, w, h in table:
        per = 4 if mode == 0 else 2
        if x + w > s.words * per or y + h > s.h: continue
        if min(w, h) < 8: continue                       # the clock's digits (6 x 7): too few dots, they stay as on the disc
        pal = struct.unpack_from('<%dH' % (16 if mode == 0 else 256), block, at * 2)
        if mode == 0: px = bytes(s.data[(y + j) * W + i // 2] >> (i & 1) * 4 & 15 for j in range(h) for i in range(x, x + w))
        else: px = b''.join(s.data[(y + j) * W + x:(y + j) * W + x + w] for j in range(h))
        if not any(pal[v] for v in set(px)): continue
        # the boxes of the top bar and the riders' names (12 high) have soft edges a dot wide: the first pass would turn their letters into lumps,
        # so they are "soft" (the AI takes a smooth curve of the disc's dots; without the AI they stay as on the disc)
        f = int(mode == follow); soft = bar and h == 12
        def make():
            a = d.Art(w, h, px, pal, small=min(w, h) < 12, follow=f); a.soft = soft
            # a letter's dot brighter than the disc's grey would take the box's blue: among grey texels, only grey entries
            if soft: a.kinds = [not c & 31 == c >> 5 & 31 == c >> 10 & 31 for c in pal]
            return a
        n = add((w, h, px, pal, f, soft), make)
        if f: sheet.setdefault('index', (mode, {}))[1].setdefault((x, y, w, h), n)
        else: sheet['put'].setdefault((mode, pal), {})[x, y, w, h] = n

def read(source, only, say):
    arts, known, sheets = [], {}, {}; say(.1, 'Reading the disc')
    def add(key, make):
        if key not in known: known[key] = len(arts); arts.append(make())
        return known[key]
    disc = t.Disc(source)
    UI, HUD, OWN, TILES = (r.UI_US, r.HUD_US, r.HUD_OWN_US + NAMES_US, r.TILES_US) if disc.american else (r.UI, r.HUD, r.HUD_OWN + NAMES, r.TILES)
    for s in t.textures(disc):
        if only and s.kind not in only.split(','): continue
        crc = zlib.crc32(s.data); W = s.words * 2; full = s.data
        sheet = sheets.setdefault(crc, dict(w=s.words, h=s.h, data=s.data, put={}))
        if s.kind == 'ui': rects(s, sheet, UI, s.data, add, 1); continue
        if s.kind == 'hud': rects(s, sheet, HUD, s.block, add, 0, True); rects(s, sheet, OWN, s.data, add, 0, True); continue
        if s.kind == 'tiles': rects(s, sheet, TILES, s.data, add, 0)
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
                 only=('--only', 'only these kinds of picture, for a test: preview,rider,background,tiles,panorama,ui,hud')))
