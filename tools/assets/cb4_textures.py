"""cb4_textures.py: the pictures of Cool Boarders 4 (PS1, European or American disc). Python 3, standard library only; reads only. No game data here.

Everything sits in CD.DAT: a table of u32 offsets (71 members), then the members.
  member 70     its 8th part is one long file, a mountain after the other. Pictures are stored as the video memory takes them: 8 bytes (x, y, width
                in 16 bit words, height), then the words. A mountain has, one after the other: its textures (0, 256, 1024 x 192; 8 bits, one palette,
                in row 160 of the block; rows 0 to 159: 32 x 32 tiles on the left half, signs and people on the right), its panorama (0, 448, 1024 x 64;
                8 bits, 2048 x 64 dots) and the panorama's palette (640, 250, 384 x 1). The front end has its backgrounds (0, 256, 256 x 240; 8 bits,
                512 x 240 dots), each after its palette (0, 511, 256 x 1).
  member 1      the pictures of the front end that are unpacked one at a time (182 x 158 event signs, 200 x 100 boards...): see previews().
  members 1-69  some are packed (u32 size packed, u32 size unpacked, zlib without its check). Those with two entries whose first is (0, 0, 64, 250)
                are riders: a picture of 128 x 250 dots, then rows of 384 colours, the first 256 of each being a palette for it. The long file of the
                mountains holds riders too, unpacked: the ones each mountain brings.
The sheets of letters and icons (front end: 753 x 257 words at (256, 256); in a run: (896, 0, 128 x 250) and its palettes (640, 255, 384 x 1)) take a
different palette for each rectangle: see cb4_rects.py."""
import array, collections, operator, os, random, re, struct, sys, zlib
u16 = lambda b, o: struct.unpack_from('<H', b, o)[0]
u32 = lambda b, o: struct.unpack_from('<I', b, o)[0]
# data: the bytes the game sends to the video memory in one go; words x h of 16 bits; palettes: tuples of 256 colours, one picture in each.
# block: the palette block that goes with a sheet of icons (HUD)
Sheet = collections.namedtuple('Sheet', 'kind words h data palettes block', defaults=(None,))

class Disc:
    def __init__(self, path):
        if path.lower().endswith('.cue'):
            m = re.search(r'FILE\s+"([^"]+)"', open(path, encoding='utf-8', errors='replace').read())
            if not m: raise ValueError('no FILE line in ' + path)
            path = os.path.join(os.path.dirname(path), m[1])
        self.f = open(path, 'rb'); r = self.sector(16)
        if r[1:6] != b'CD001': raise ValueError(path + ' is not a raw disc image (2352 bytes a sector)')
        root = self.read(u32(r, 158), u32(r, 166)); self.files = {}; p = 0
        while p < len(root):
            n = root[p]
            if not n: p = (p // 2048 + 1) * 2048; continue
            self.files[root[p + 33:p + 33 + root[p + 32]].decode('latin1').split(';')[0]] = u32(root, p + 2), u32(root, p + 10); p += n
        self.american = any(k.startswith('SCUS') for k in self.files)      # its sheets of letters are laid out differently
    def sector(self, n): self.f.seek(n * 2352); s = self.f.read(2352); return s[24:2072] if len(s) == 2352 and s[15] == 2 else s[16:2064]
    def read(self, lba, size): return b''.join(self.sector(lba + i) for i in range((size + 2047) // 2048))[:size]

def table(b):
    n = u32(b, 0) // 4
    return [u32(b, 4 * i) for i in range(n)]

def records(big, x, y, w, h):
    """offsets of the pictures with this place and size, whole"""
    head = struct.pack('<4H', x, y, w, h); i = big.find(head)
    while i >= 0:
        if not i & 3 and i + 8 + w * h * 2 <= len(big): yield i
        i = big.find(head, i + 1)

def colours(b, o): return struct.unpack_from('<256H', b, o)

def palette(tex):
    """Where the palette of a mountain's textures is: inside the block itself, at a place that differs from mountain to mountain. It is the run of 256
    colours that makes the picture smoothest: neighbouring dots alike, compared with dots far apart. -> offset in 16 bit words"""
    words = array.array('H', tex)
    if sys.byteorder == 'big': words.byteswap()
    lum = [(v & 31) + (v >> 5 & 31) * 2 + (v >> 10 & 31) for v in words]; pick = random.Random(1).sample(range(0, 64 * 2048 - 1), 1500)
    def score(o, n):
        t = lum[o:o + 256].__getitem__; near = sum(map(abs, map(operator.sub, map(t, one[:n]), map(t, two[:n]))))
        return near / (1 + sum(map(abs, map(operator.sub, map(t, one[:n]), map(t, far[:n])))))
    one = [tex[p] for p in pick]; two = [tex[p + 1] for p in pick]; far = [tex[p] for p in reversed(pick)]
    some = [o for y in range(192) for o in range(y * 1024, y * 1024 + 769, 16) if len(set(words[o:o + 256])) >= 150]
    if not some: raise ValueError('no palette found in a block of textures')
    return min(sorted(some, key=lambda o: score(o, 120))[:40], key=lambda o: score(o, 1500))

def mountains(big):
    for i in records(big, 0, 256, 1024, 192):
        tex = big[i + 8:i + 8 + 393216]; yield Sheet('tiles', 1024, 192, tex, [colours(tex, palette(tex) * 2)])
        j = i + 8 + 393216
        if big[j:j + 8] != struct.pack('<4H', 0, 448, 1024, 64): continue
        sky = big[j + 8:j + 8 + 131072]; k = j + 8 + 131072
        if big[k:k + 8] != struct.pack('<4H', 640, 250, 384, 1): continue
        yield Sheet('panorama', 1024, 64, sky, [colours(big, k + 8)])
        h = k + 8 + 768; n = h + 8 + 64000
        if big[h:h + 8] == struct.pack('<4H', 896, 0, 128, 250) and big[n:n + 8] == struct.pack('<4H', 640, 255, 384, 1):
            yield Sheet('hud', 128, 250, big[h + 8:n], [], big[n + 8:n + 8 + 768])

def backgrounds(big):
    palettes = list(records(big, 0, 511, 256, 1))
    for i in records(big, 0, 256, 256, 240):
        before = [p for p in palettes if p < i]
        if before: yield Sheet('background', 256, 240, big[i + 8:i + 8 + 122880], [colours(big, before[-1] + 8)])

def interface(big):
    """the sheet of letters and icons of the front end"""
    for i in records(big, 256, 256, 753, 257): yield Sheet('ui', 753, 257, big[i + 8:i + 8 + 753 * 257 * 2], [])

def unpack(b):
    if len(b) < 12 or b[8] != 0x78: return None
    try: r = zlib.decompressobj().decompress(b[8:])
    except zlib.error: return None
    return r if len(r) == u32(b, 4) else None

def previews(b):
    """member 1: the pictures that the front end unpacks one at a time (event signs, boards and a few small ones). A table of offsets; each entry:
    u16 width, u16 height, u8 1, 3 bytes, a palette of 256 colours, u32 size packed, u32 size unpacked, zlib without its check."""
    offs = table(b)
    for s, e in zip(offs, offs[1:] + [len(b)]):
        if e - s < 528: continue
        w, h, kind = struct.unpack_from('<HHB', b, s); d = unpack(b[s + 520:e])
        if kind == 1 and not w & 1 and d and len(d) == w * h: yield Sheet('preview', w // 2, h, d, [colours(b, s + 8)])

def rider(r, o):
    """the rider whose record starts at o: u32 2, the offsets of its picture and of its palettes, from o"""
    if len(r) < o + 32028 or u32(r, o) != 2: return None
    p, q = o + u32(r, o + 4), o + u32(r, o + 8)
    if r[p:p + 8] != struct.pack('<4H', 0, 0, 64, 250) or q + 8 > len(r) or u16(r, q + 4) != 384: return None
    n = u16(r, q + 6)
    if q + 8 + 768 * n <= len(r): return Sheet('rider', 64, 250, r[p + 8:p + 8 + 32000], [colours(r, q + 8 + 768 * i) for i in range(n)])

def riders(dat, top, big):
    """the riders of the front end, packed one a member, and those that each mountain carries unpacked"""
    for a, e in zip(top[1:70], top[2:71]):
        r = unpack(dat[a:e]); s = r and rider(r, 0)
        if s: yield s
    head = struct.pack('<4H', 0, 0, 64, 250); i = big.find(head)
    while i >= 0:
        s = i >= 12 and rider(big, i - 12)
        if s: yield s
        i = big.find(head, i + 1)

def textures(disc):
    if 'CD.DAT' not in disc.files: raise ValueError('no CD.DAT on this disc: is this Cool Boarders 4?')
    dat = disc.read(*disc.files['CD.DAT']); top = table(dat)
    if len(top) != 71: raise ValueError('CD.DAT is not the one of Cool Boarders 4 (%d members)' % len(top))
    m = dat[top[70]:]; big = m[table(m)[7]:]
    yield from previews(dat[top[1]:top[2]])
    yield from riders(dat, top, big)
    yield from backgrounds(big)
    yield from interface(big)
    yield from mountains(big)
