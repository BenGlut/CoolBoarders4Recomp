"""cb4_textures.py: the pictures of Cool Boarders 4 (PS1, European or American disc). Python 3, standard library only; reads only. No game data here.

Everything sits in CD.DAT: a table of u32 offsets (71 members), then the members.
  member 70     its 8th part is one long file, a mountain after the other. Pictures are stored as the video memory takes them: 8 bytes (x, y, width
                in 16 bit words, height), then the words. A mountain has, one after the other: its textures (0, 256, 1024 x 192; 8 bits, one palette,
                in row 160 of the block; rows 0 to 159: 32 x 32 tiles on the left half, signs and people on the right), its panorama (0, 448, 1024 x 64;
                8 bits, 2048 x 64 dots) and the panorama's palette (640, 250, 384 x 1). The front end has its backgrounds (0, 256, 256 x 240; 8 bits,
                512 x 240 dots), each after its palette (0, 511, 256 x 1).
  members 1-69  some are packed (u32 size packed, u32 size unpacked, zlib without its check). Those with two entries whose first is (0, 0, 64, 250)
                are riders: a picture of 128 x 250 dots, then rows of 384 colours, the first 256 of each being a palette for it. The long file of the
                mountains holds riders too, unpacked: the ones each mountain brings."""
import collections, os, re, struct, zlib
u16 = lambda b, o: struct.unpack_from('<H', b, o)[0]
u32 = lambda b, o: struct.unpack_from('<I', b, o)[0]
# data: the bytes the game sends to the video memory in one go; words x h of 16 bits; palettes: tuples of 256 colours, one picture in each
Sheet = collections.namedtuple('Sheet', 'kind words h data palettes')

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

def mountains(big):
    for i in records(big, 0, 256, 1024, 192):
        tex = big[i + 8:i + 8 + 393216]; yield Sheet('tiles', 1024, 192, tex, [colours(tex, 160 * 2048)])
        j = i + 8 + 393216
        if big[j:j + 8] != struct.pack('<4H', 0, 448, 1024, 64): continue
        sky = big[j + 8:j + 8 + 131072]; k = j + 8 + 131072
        if big[k:k + 8] == struct.pack('<4H', 640, 250, 384, 1): yield Sheet('panorama', 1024, 64, sky, [colours(big, k + 8)])

def backgrounds(big):
    palettes = list(records(big, 0, 511, 256, 1))
    for i in records(big, 0, 256, 256, 240):
        before = [p for p in palettes if p < i]
        if before: yield Sheet('background', 256, 240, big[i + 8:i + 8 + 122880], [colours(big, before[-1] + 8)])

def unpack(b):
    if len(b) < 12 or b[8] != 0x78: return None
    try: r = zlib.decompressobj().decompress(b[8:])
    except zlib.error: return None
    return r if len(r) == u32(b, 4) else None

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
    yield from riders(dat, top, big)
    yield from backgrounds(big)
    yield from mountains(big)
