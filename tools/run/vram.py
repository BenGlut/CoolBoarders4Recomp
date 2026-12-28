#!/usr/bin/env python3
"""vram.py: the video memory of the menus and of a down hill -> logs/ram/vram-<edition>-<place>.bin (1024 x 512 words, little-endian), with the
memory of the machine beside it (ram-<edition>-<place>.bin), to find where the pictures of the disc go. Never commit these files."""
import struct, json
from cb4 import *
def uploads(name):
    """With HD textures on (GAME_HD), the engine remembers what was sent to the video memory: asked on a grid of 8 words, each upload once."""
    seen = {}
    for y in range(0, 512, 8):
        for x in range(0, 1024, 8):
            for u in call('hd_uploads', x=x, y=y).get('uploads', []): seen.setdefault(u['serial'], u)
    with open(f'{W}/logs/ram/uploads-{DISC}-{name}.json', 'w') as f: json.dump(list(seen.values()), f)
    say(len(seen), 'uploads in', name)
def drawn(name):
    """A measure build only: the drawing orders of the last two pictures (which palette and page each part of a mountain takes)."""
    s = call('gpu_ring_stats')
    if 'newest_frame' not in s: return
    out = []
    for f in range(max(0, s['newest_frame'] - 4), s['newest_frame']): out += call('gpu_frame_dump', frame=f, count=8000).get('entries', [])
    with open(f'{W}/logs/ram/drawn-{DISC}-{name}.json', 'w') as f: json.dump(out, f)
    say(len(out), 'drawing orders in', name)
def vram(name):
    b = bytearray(1024 * 512 * 2)
    for y in range(0, 512, 128):
        for x in range(0, 1024, 128):
            h = call('vram_peek', x=x, y=y, w=128, h=128)['hex']                          # each word is written with its high digit first
            v = [int(h[i:i + 4], 16) for i in range(0, 128 * 128 * 4, 4)]
            for r in range(128): struct.pack_into('<128H', b, ((y + r) * 1024 + x) * 2, *v[r * 128:r * 128 + 128])
    os.makedirs(f'{W}/logs/ram', exist_ok=True); open(f'{W}/logs/ram/vram-{DISC}-{name}.bin', 'wb').write(b); shot('vram-' + name); say('video memory of', name); uploads(name); drawn(name)
    with open(f'{W}/logs/ram/ram-{DISC}-{name}.bin', 'wb') as f:
        for a in range(0, 0x200000, 0x1000): f.write(bytes.fromhex(call('read_ram', addr=hex(0x80000000 + a), len=0x1000)['hex']))
to_main(); vram('main')
reach('name', at('name'), keys='CROSS', patience=120)
reach('event', at('event'), keys='CROSS', patience=120); vram('event')
for k in range(3): press('CROSS', after=300)
vram('board')
reach('race', racing, keys='CROSS', patience=150, limit=240); frames(100); vram('start')
put(1, 'UP'); frames(900); vram('slope'); put(1)
press('START', after=100); vram('pause')
report()
