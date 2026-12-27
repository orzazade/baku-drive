"""Colours, small repeating maps, the painted picture of the fairing, the screen and the number plate. All drawn here."""
import sys, zlib, struct
from pathlib import Path
import numpy as np
import photo
sys.path.append(str(Path(__file__).resolve().parent.parent / 'cars'))
import atlas                                                        # the stroke letters and the plate of the cars

# --- side picture: right side in the upper half, left side in the lower ----------------------------------------------
Y0, Y1, Z0, Z1 = -.84, .84, .44, 1.13
SIZE = (4096, 3360)
BLUE, CYAN, SILVER, BLACK = (0, 74, 152), (6, 136, 208), (178, 180, 184), (17, 18, 21)


def side_uv(V, side):
    """Bike's right side: front to the right. Left side: front to the left. So writing is right both times."""
    u = (Y1 - V[:, 1]) / (Y1 - Y0) if side < 0 else (V[:, 1] - Y0) / (Y1 - Y0)
    v = (V[:, 2] - Z0) / (Z1 - Z0)
    return np.stack([np.clip(u, .0005, .9995), np.clip(v, .001, .999) / 2 + (.5 if side < 0 else 0)], -1)


def cover(W, H, poly, sub=4):
    """Share of every pixel inside the outline (pixels, y down)."""
    p = np.asarray(poly, float); y0, y1 = max(0, int(p[:, 1].min()) - 1), min(H, int(p[:, 1].max()) + 2); x0, x1 = max(0, int(p[:, 0].min()) - 1), min(W, int(p[:, 0].max()) + 2)
    if y1 <= y0 or x1 <= x0: return None
    A = np.zeros((y1 - y0, x1 - x0)); a, b = p, np.roll(p, -1, 0); xs = np.arange(x0, x1)
    for r in range((y1 - y0) * sub):
        y = y0 + (r + .5) / sub; c = (a[:, 1] > y) != (b[:, 1] > y)
        if not c.any(): continue
        X = np.sort(a[c, 0] + (y - a[c, 1]) / (b[c, 1] - a[c, 1]) * (b[c, 0] - a[c, 0]))
        for s, e in zip(X[::2], X[1::2]): A[r // sub] += np.clip(np.minimum(e, xs + 1) - np.maximum(s, xs), 0, 1) / sub
    return (slice(y0, y1), slice(x0, x1)), np.clip(A, 0, 1)


class Sheet:
    def __init__(self, w, h, rgb): self.w, self.h = w, h; self.a = np.empty((h, w, 3), np.float32); self.a[:] = rgb
    def lay(self, poly, rgb, k=1.):
        c = cover(self.w, self.h, poly)
        if c is None: return
        s, m = c; m = (m * k)[..., None]; self.a[s] = self.a[s] * (1 - m) + np.asarray(rgb, float) * m
    def line(self, p, width, rgb, k=1.):
        p = np.asarray(p, float)
        for a, b in zip(p[:-1], p[1:]):
            d = b - a; L = np.hypot(*d)
            if L < 1e-9: continue
            n = np.array([-d[1], d[0]]) / L * width / 2; e = d / L * width * .18; self.lay([a - e + n, b + e + n, b + e - n, a - e - n], rgb, k)
    def text(self, s, x, y, high, rgb, wide=.5, thick=.14, gap=.22, slant=0., k=1.):
        """x left edge, y foot, pixels, y down."""
        for ch in s:
            w = wide * high * (.55 if ch in '-1.I' else 1)
            if ch in '.':
                self.lay([(x, y), (x + thick * high, y), (x + thick * high, y - thick * high), (x, y - thick * high)], rgb, k); x += gap * high + thick * high; continue
            if ch == '/': self.line([(x, y), (x + w * .6, y - high)], thick * high, rgb, k); x += w * .6 + gap * high; continue
            if ch == ':':
                for q in (.25, .65): self.lay([(x, y - q * high), (x + thick * high, y - q * high), (x + thick * high, y - (q + .14) * high), (x, y - (q + .14) * high)], rgb, k)
                x += gap * high + thick * high; continue
            for st in atlas.GLYPH.get(ch.upper(), []):
                p = np.array(st, float); px = x + p[:, 0] * w; py = y - p[:, 1] / 2 * high; self.line(np.stack([px + slant * (y - py), py], -1), thick * high, rgb, k)
            x += w + gap * high
        return x


def png(a, grey=False):
    a = np.clip(np.round(a), 0, 255).astype(np.uint8); h, w = a.shape[:2]
    chunk = lambda k, d: struct.pack('>I', len(d)) + k + d + struct.pack('>I', zlib.crc32(k + d))
    up = np.vstack([a[:1], a[1:] - a[:-1]]); rows = np.empty((h, 1 + w * 3), np.uint8); rows[:, 0] = 2; rows[0, 0] = 0; rows[:, 1:] = up.reshape(h, -1)
    return b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>II', w, h) + bytes([8, 2, 0, 0, 0])) + chunk(b'IDAT', zlib.compress(rows.tobytes(), 9)) + chunk(b'IEND', b'')


# Letters of the maker's name as outlines in a box 1 wide, 1 high, y down (heavy, wide, leaning): laid as paint and raised on covers.
WORD = {
    'V': [[(0, 0), (.30, 0), (.52, .62), (.74, 0), (1, 0), (.64, 1), (.36, 1)]],
    'O': [[(.14, 0), (.86, 0), (1, .14), (1, .86), (.86, 1), (.14, 1), (0, .86), (0, .14)], [(.28, .26), (.28, .74), (.72, .74), (.72, .26)]],
    'G': [[(.14, 0), (1, 0), (1, .26), (.28, .26), (.28, .74), (.72, .74), (.72, .62), (.50, .62), (.50, .42), (1, .42), (1, 1), (.14, 1), (0, .86), (0, .14)]],
    'E': [[(0, 0), (1, 0), (1, .24), (.28, .24), (.28, .39), (.90, .39), (.90, .61), (.28, .61), (.28, .76), (1, .76), (1, 1), (0, 1)]],
    'D': [[(0, 0), (.80, 0), (1, .22), (1, .78), (.80, 1), (0, 1)], [(.28, .26), (.28, .74), (.72, .74), (.72, .26)]],
    'S': [[(.12, 0), (1, 0), (1, .25), (.30, .25), (.30, .38), (.88, .38), (1, .50), (1, .88), (.88, 1), (0, 1), (0, .75), (.70, .75), (.70, .62), (.12, .62), (0, .50), (0, .12)]],
    '5': [[(0, 0), (1, 0), (1, .25), (.30, .25), (.30, .38), (.88, .38), (1, .50), (1, .88), (.88, 1), (0, 1), (0, .75), (.70, .75), (.70, .62), (0, .62)]],
    '2': [[(0, 0), (.88, 0), (1, .12), (1, .50), (.88, .62), (.30, .62), (.30, .75), (1, .75), (1, 1), (0, 1), (0, .50), (.12, .38), (.70, .38), (.70, .25), (0, .25)]],
    'X': [[(0, 0), (.33, 0), (.5, .30), (.67, 0), (1, 0), (.67, .5), (1, 1), (.67, 1), (.5, .70), (.33, 1), (0, 1), (.33, .5)]],
}


def word(text, x, y, wide, high, gap=.16, lean=.22):
    """[(outline, holes)] of a word, x along, y down from the top."""
    out = []; w = wide / (len(text) + gap * (len(text) - 1))
    for i, c in enumerate(text):
        f = lambda p: np.array([(x + (i * (1 + gap) + u) * w + lean * (1 - v) * high, y + v * high) for u, v in p])
        g = [f(p) for p in WORD[c]]; out.append((g[0], g[1:]))
    return out


def side_picture(blue_r, blue_l):
    W, H = SIZE; s = Sheet(W, H, SILVER); half = H // 2
    def pix(p, side):
        p = np.asarray(p, float); u = (Y1 - p[:, 0]) / (Y1 - Y0) if side < 0 else (p[:, 0] - Y0) / (Y1 - Y0); v = (p[:, 1] - Z0) / (Z1 - Z0)
        return np.stack([u * W, half * (1 - v) + (0 if side < 0 else half)], -1)
    w = lambda q: np.interp(q[:, 1], [.5, .62, .85, .95], [.17, .215, .25, .25])
    for side, tr, blue in ((-1, photo.R, blue_r), (1, photo.L, blue_l)): s.lay(pix(blue, side), BLUE)
    wedge = photo.R([(934, 383.8), (939.5, 385.2), (993.6, 401.2), (999, 402.8), (984, 440), (944.8, 403.4), (944.8, 394), (934, 390)], .125)
    for side in (-1, 1): s.lay(pix(wedge, side), CYAN)
    for side, tr, S, N in ((-1, photo.R, photo.SIGN_R, photo.NUMBER_R), (1, photo.L, photo.SIGN_L, photo.NUMBER_L)):
        for p in S: s.lay(pix(tr(p, w), side), (214, 216, 219))
        for p in N: s.lay(pix(tr(p, w), side), BLACK)
    # The stripe and the name on the silver.
    a, b = photo.R([(1127.7, 412.3), (1169.5, 422.0)], .25), photo.R([(1171.5, 420.3), (1203.5, 427.9), (1200.5, 434.0), (1169.0, 426.4)], .25)
    for side in (-1, 1):
        t, e = a[0], a[1]; h = .0026; s.lay(pix([(t[0], t[1] + .0002), (e[0], e[1] + h), (e[0], e[1] - h), (t[0] - .012, t[1] - .0042)], side), CYAN)
        tl, tr, br, bl = b if side < 0 else (b[1], b[0], b[3] + [.0024, 0], b[2] + [.0024, 0])
        for o, holes in word('VOGE', 0, 0, 1, 1, .12, 0):
            f = lambda p: photo.in_box(p, tl, tr, br, bl)
            c = cover(W, H, pix(f(o), side)); m = c[1]
            for h_ in holes:
                k = cover(W, H, pix(f(h_), side))
                if k is None: continue
                (r1, c1), n = k; r0, c0 = c[0]; m[r1.start - r0.start:r1.stop - r0.start, c1.start - c0.start:c1.stop - c0.start] -= n
            m = np.clip(m, 0, 1)[..., None]; s.a[c[0]] = s.a[c[0]] * (1 - m) + np.array(BLACK) * m
    a = s.a; LAST['Side'] = a
    # Silver: metal under the clear coat; blue: a pearl, less metal; signs: foil.
    d = np.abs(a - np.array(SILVER, np.float32)).sum(-1) < 6; foil = np.abs(a - np.array([214, 216, 219], np.float32)).sum(-1) < 6; dark = a.sum(-1) < 90
    orm = np.empty_like(a); orm[..., 0] = 255; orm[..., 1] = np.where(d, 104, np.where(foil, 100, np.where(dark, 90, 84))); orm[..., 2] = np.where(d, 215, np.where(foil, 60, np.where(dark, 0, 70)))
    return png(a), png(orm[::2, ::2])


atlas.GLYPH.setdefault('W', [[(0, 2), (.24, 0), (.48, 1.3), (.72, 0), (.96, 2)]])                    # the cars have no W
LAST = {}


def half(a, k):
    """A picture made k times smaller."""
    h, w = a.shape[0] // k * k, a.shape[1] // k * k; return png(a[:h, :w].reshape(h // k, k, w // k, k, 3).mean((1, 3)))


# --- small repeating maps -------------------------------------------------------------------------------------------
def smooth_noise(n, cells, rng):
    g = rng.normal(size=(cells, cells)); t = np.arange(n) * cells / n; i = t.astype(int); f = t - i; f = f * f * (3 - 2 * f); j = (i + 1) % cells
    a = g[i] * (1 - f)[:, None] + g[j] * f[:, None]; return a[:, i] * (1 - f) + a[:, j] * f


def bumps(h, k):
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k
    n = np.stack([-dx, dy, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); return n * 127.5 + 127.5


def grain(seed, cells, k, n=512):
    rng = np.random.default_rng(seed); h = sum(smooth_noise(n, c, rng) * a for c, a in cells); return png(bumps(h, k))


def leather(n=512):
    rng = np.random.default_rng(5); m = 420; p = rng.random((m, 2)); y, x = np.mgrid[0:n, 0:n] / n; d1 = np.full((n, n), 9.); d2 = d1.copy()
    for a, b in p:
        u = np.abs(x - a); v = np.abs(y - b); u = np.minimum(u, 1 - u); v = np.minimum(v, 1 - v); d = np.hypot(u, v); d2 = np.where(d < d1, d1, np.minimum(d2, d)); d1 = np.minimum(d1, d)
    h = np.clip((d2 - d1) * 60, 0, 1) ** .6; return png(bumps(h, .55))


def carbon(n=256):
    y, x = np.mgrid[0:n, 0:n]; c = n // 8; i, j = x // c, y // c; over = ((i + j) % 4) < 2; u, v = (x % c) / c - .5, (y % c) / c - .5
    h = np.where(over, 1 - (2 * u) ** 2, 1 - (2 * v) ** 2); col = np.where(over, 34 + 10 * h, 19 + 7 * h); return png(np.repeat(col[..., None], 3, -1)), png(bumps(h, .5))


def brushed(n=512):
    rng = np.random.default_rng(9); r = rng.normal(size=(n, n)); f = np.fft.rfft(r, axis=1); f *= np.exp(-(np.arange(f.shape[1]) / 7.) ** 2); r = np.fft.irfft(f, n, axis=1); r /= r.std()
    o = np.empty((n, n, 3)); o[..., 0] = 255; o[..., 1] = 84 + 7 * r; o[..., 2] = 255; return png(o)


def heat(n=1024):
    """Along the pipe from the cylinder head: straw, violet, bronze, then plain steel."""
    t = np.linspace(0, 1, n); s = [(0, (120, 104, 118)), (.06, (112, 92, 120)), (.12, (150, 110, 84)), (.30, (168, 132, 96)), (.55, (176, 150, 118)), (.72, (184, 170, 150)), (1, (188, 184, 178))]
    c = np.stack([np.interp(t, [a for a, _ in s], [b[i] for _, b in s]) for i in range(3)], -1); rng = np.random.default_rng(3)
    a = np.repeat(c[None], 64, 0) * (1 + .03 * smooth_noise(1024, 48, rng)[:64, :n, None]); return png(a)


def screen():
    """The instrument: 1280 x 768. Numbers are invented."""
    s = Sheet(1280, 768, (2, 3, 5)); W, B, C = (225, 236, 246), (24, 92, 235), (170, 205, 240)
    s.line([(300, 262), (345, 190), (425, 190)], 6, B); s.line([(560, 190), (905, 190), (965, 262)], 6, B)
    s.line([(300, 262), (345, 190), (760, 190)], 12, (60, 190, 255))
    for t, x, y in (('0', 292, 300), ('2', 385, 232), ('4', 500, 232), ('6', 610, 232), ('8', 722, 232), ('10', 830, 232), ('12', 950, 300)): s.text(t, x, y, 26, W)
    s.text('X1000 R/MIN', 392, 292, 20, C)
    s.text('78', 512, 512, 186, (214, 230, 250), .62, .17, .22); s.text('KM/H', 800, 520, 28, W)
    s.line([(330, 420), (430, 520)], 5, B); s.line([(960, 330), (900, 470)], 5, B)
    s.text('5', 200, 470, 84, (40, 235, 150), thick=.16); s.text('GEAR', 188, 505, 20, C)
    s.text('21', 330, 585, 34, W); s.text('C', 392, 585, 24, W); s.line([(290, 600), (470, 600)], 4, W); s.line([(480, 602), (510, 632)], 5, B)
    s.text('2.4', 300, 655, 34, W); s.text('2.6', 400, 655, 34, W); s.text('BAR', 490, 655, 22, W); s.line([(290, 672), (560, 672)], 4, W); s.line([(568, 674), (610, 714)], 5, B)
    s.text('E', 292, 735, 24, W); s.line([(322, 712), (344, 738), (520, 738), (548, 700)], 5, W)
    for i in range(4): s.lay([(338 + i * 42, 706), (374 + i * 42, 706), (374 + i * 42, 730), (346 + i * 42, 730)], B)
    s.text('F', 560, 735, 24, W)
    s.text('MODE', 860, 540, 26, B); s.text('S', 985, 540, 34, W); s.line([(850, 556), (1040, 556)], 4, W)
    s.text('ODO', 868, 608, 20, C); s.text('05250', 935, 610, 32, W); s.text('KM', 1066, 610, 18, W); s.line([(790, 626), (1100, 626)], 4, W); s.line([(780, 632), (745, 706)], 5, B)
    s.text('C', 838, 726, 24, W); s.text('84', 930, 676, 32, W); s.text('C', 990, 676, 22, W); s.line([(866, 700), (890, 728), (1040, 728), (1066, 690)], 5, W); s.text('H', 1078, 726, 24, W)
    for i in range(3): s.lay([(884 + i * 44, 696), (922 + i * 44, 696), (922 + i * 44, 720), (890 + i * 44, 720)], B)
    s.text('16:42', 1010, 120, 34, W)
    s.lay([(150, 330), (190, 352), (190, 360), (150, 382)], (20, 60, 30)); s.lay([(1130, 330), (1090, 352), (1090, 360), (1130, 382)], (20, 60, 30))
    return png(s.a)


def number_plate(text='10-W-525'):
    """Motorcycle plate of Azerbaijan: two digits, one letter, three digits (a car has two letters), in two lines, flag over AZ at the top left, 245 x 160 mm, only at the back.
    W stands on no real plate, so this number belongs to nobody."""
    k = 4; s = Sheet(245 * k, 160 * k, (232, 233, 230)); a, b, c = text.split('-'); ink = (18, 18, 20); r = lambda x0, y0, x1, y1: [(x0 * k, y0 * k), (x1 * k, y0 * k), (x1 * k, y1 * k), (x0 * k, y1 * k)]
    for x0, y0, x1, y1 in ((3, 3, 242, 4.6), (3, 155.4, 242, 157), (3, 3, 4.6, 157), (240.4, 3, 242, 157)): s.lay(r(x0, y0, x1, y1), ink)
    for i, col in enumerate(((0, 132, 190), (206, 32, 46), (40, 140, 76))): s.lay(r(14, 16 + i * 6, 40, 22 + i * 6), col)
    s.lay([(27 * k + 9 * np.cos(t), 25 * k + 9 * np.sin(t)) for t in np.linspace(0, 6.28, 24)], (240, 240, 240)); s.lay([(27.9 * k + 7.6 * np.cos(t), 25 * k + 7.6 * np.sin(t)) for t in np.linspace(0, 6.28, 24)], (206, 32, 46))
    for w, q in ((.7, ink),): s.line([(13 * k, 42 * k), (41 * k, 42 * k), (41 * k, 64 * k), (13 * k, 64 * k), (13 * k, 42 * k)], w * k, (150, 150, 150))
    s.text('AZ', 15.5 * k, 60 * k, 14 * k, ink, .62, .17, .2)
    s.text(f'{a}-{b}', 56 * k, 70 * k, 52 * k, ink, .52, .155, .2); s.text(c, 62 * k, 144 * k, 58 * k, ink, .60, .155, .26)
    return png(s.a)


def chain_picture(n=512):
    """Two links, side by side along u: for the loop that is shown while the chain runs."""
    y, x = np.mgrid[0:128, 0:n] / 128.; c = np.full((128, n, 3), 12.)
    for i, (a, w) in enumerate(((0., .30), (2., .40))):
        for o in (-4, 0, 4):
            d = np.minimum(np.hypot(x - a - o, (y - .5)), np.hypot(x - a - 2 - o, (y - .5))); bar = (x > a + o) & (x < a + 2 + o) & (np.abs(y - .5) < w * .62); k = (d < w) | bar; c[k] = (108, 104, 96) if i else (84, 81, 76)
    for o in (0, 2, 4): c[np.hypot(x - o, y - .5) < .14] = (150, 146, 138)
    return png(c)


def tyre_side(n=2048):
    """u round the wheel, v from rim to shoulder: raised size marks, invented name."""
    s = Sheet(n, 128, (25, 25, 26)); rng = np.random.default_rng(4); s.a += (rng.normal(size=(128, n)) * 1.3)[..., None]
    for x, t in ((60, 'ABSHERON TOUR'), (1084, 'ABSHERON TOUR')): s.text(t, x, 84, 44, (34, 34, 35), .62, .13, .3)
    for x, t in ((640, 'TUBELESS'), (1664, 'RADIAL')): s.text(t, x, 76, 26, (32, 32, 33), .6, .13, .3)
    for y in (14, 20, 112, 118): s.line([(0, y), (n, y)], 2, (30, 30, 31))
    return png(s.a)


def materials():
    blk = dict(rgb=(20, 21, 23), rough=.56, normal='Grain', bump=.55)
    M = {
        'PaintSide': dict(rgb=(255, 255, 255), map='Side', orm='SideFinish', rough=1, metal=1, coat=.8, coatrough=.10),
        'PaintBlue': dict(rgb=BLUE, rough=.33, metal=.27, coat=.8, coatrough=.10), 'PaintSilver': dict(rgb=SILVER, rough=.34, metal=.84, coat=.8, coatrough=.1),
        'Plastic': blk, 'PlasticGrey': dict(blk, rgb=(38, 39, 42)), 'PlasticGloss': dict(rgb=(10, 10, 12), rough=.12, coat=.6), 'Frame': dict(rgb=(21, 22, 23), rough=.42, normal='Fine', bump=.25),
        'EngineBlack': dict(rgb=(20, 20, 22), rough=.45, normal='Fine', bump=.35), 'EngineGrey': dict(rgb=(36, 36, 39), rough=.42, metal=.2, normal='Fine', bump=.3), 'Carbon': dict(rgb=(255, 255, 255), rough=.32, map='Carbon', normal='CarbonBump', bump=.35, coat=.7),
        'GoldRim': dict(rgb=(214, 152, 10), rough=.30, metal=.72), 'GoldFork': dict(rgb=(206, 160, 78), rough=.24, metal=.95), 'Chrome': dict(rgb=(214, 216, 220), rough=.07, metal=1), 'Zinc': dict(rgb=(150, 152, 154), rough=.28, metal=1),
        'Steel': dict(rgb=(196, 192, 186), rough=1, metal=1, orm='Brushed'), 'HeatSteel': dict(rgb=(255, 255, 255), rough=.30, metal=1, map='Heat'), 'DiscSteel': dict(rgb=(182, 181, 180), rough=1, metal=1, orm='Brushed'), 'CastSilver': dict(rgb=(186, 188, 192), rough=.40, metal=.75, normal='Fine', bump=.25),
        'RackSilver': dict(rgb=(206, 206, 206), rough=.36, metal=.8), 'Bronze': dict(rgb=(112, 98, 84), rough=.42, metal=.8), 'White': dict(rgb=(226, 228, 230), rough=.35), 'Rubber': dict(rgb=(21, 21, 22), rough=.78, normal='Grain', bump=.4), 'Tyre': dict(rgb=(27, 27, 28), rough=.86, normal='Grain', bump=.5),
        'TyreSide': dict(rgb=(255, 255, 255), rough=.8, map='TyreSide'), 'Groove': dict(rgb=(12, 12, 12), rough=.95), 'Seat': dict(rgb=(27, 27, 30), rough=.60, normal='Leather', bump=.6), 'SeatGrip': dict(rgb=(35, 35, 39), rough=.7, normal='Leather', bump=1.), 'Stitch': dict(rgb=(150, 150, 154), rough=.8),
        'Cable': dict(rgb=(16, 16, 17), rough=.5), 'Radiator': dict(rgb=(24, 24, 25), rough=.5, metal=.5), 'Deep': dict(rgb=(6, 6, 7), rough=.9), 'ChainSteel': dict(rgb=(128, 124, 116), rough=.36, metal=.95), 'ChainRun': dict(rgb=(255, 255, 255), rough=.45, metal=.6, map='ChainRun'),
        'ButtonGrey': dict(rgb=(158, 160, 158), rough=.55), 'ButtonRed': dict(rgb=(196, 22, 34), rough=.4), 'Tank': dict(rgb=(214, 214, 204), rough=.35), 'PrintWhite': dict(rgb=(222, 224, 226), rough=.5), 'PrintBlue': dict(rgb=(20, 128, 206), rough=.4), 'PrintGrey': dict(rgb=(150, 152, 156), rough=.4),
        'MirrorGlass': dict(rgb=(228, 232, 236), rough=.03, metal=1), 'NumberPlate': dict(rgb=(255, 255, 255), rough=.35, map='NumberPlate'), 'ReflectorAmber': dict(rgb=(190, 92, 6), rough=.14, normal='CarbonBump', bump=1.), 'ReflectorRed': dict(rgb=(140, 8, 12), rough=.14, normal='CarbonBump', bump=1.),
        'ScreenGlass': dict(rgb=(70, 72, 80), rough=.03, alpha=.26), 'LampGlass': dict(rgb=(12, 20, 36), rough=.03, alpha=.30), 'LampMirror': dict(rgb=(214, 218, 224), rough=.10, metal=1), 'LampInside': dict(rgb=(5, 9, 20), rough=.16), 'LampRib': dict(rgb=(128, 132, 116), rough=.16, metal=1), 'TailGlass': dict(rgb=(104, 4, 8), rough=.06, alpha=.58),
        # What the game lights. Dark in the file; each lamp has its own.
        'LowBeam': dict(rgb=(226, 230, 234), rough=.12), 'HighBeam': dict(rgb=(222, 226, 232), rough=.12), 'DayLight': dict(rgb=(224, 230, 238), rough=.25), 'FogLight': dict(rgb=(96, 100, 106), rough=.12), 'TailLight': dict(rgb=(176, 12, 16), rough=.2), 'BrakeLight': dict(rgb=(196, 14, 18), rough=.2),
        'IndicatorFrontLeft': dict(rgb=(58, 28, 8), rough=.12), 'IndicatorFrontRight': dict(rgb=(58, 28, 8), rough=.12), 'IndicatorRearLeft': dict(rgb=(58, 28, 8), rough=.12), 'IndicatorRearRight': dict(rgb=(58, 28, 8), rough=.12), 'PlateLight': dict(rgb=(226, 228, 226), rough=.3),
        'InstrumentScreen': dict(rgb=(8, 9, 11), rough=.08, glowmap='Instrument', glow=(255, 255, 255)),
    }
    return M


TILES = {'ReflectorAmber': .014, 'ReflectorRed': .014, 'Plastic': .035, 'PlasticGrey': .035, 'Rubber': .03, 'Tyre': .05, 'Frame': .05, 'EngineBlack': .05, 'EngineGrey': .05, 'CastSilver': .05, 'Seat': .09, 'SeatGrip': .05, 'Carbon': .032, 'Steel': .12, 'DiscSteel': .10}


def images(blue_r, blue_l):
    side, finish = side_picture(blue_r, blue_l); cc, cn = carbon()
    return {'Side': side, 'SideFinish': finish, 'Grain': grain(1, ((64, .5), (128, 1.), (200, .6)), .22), 'Fine': grain(2, ((90, .6), (170, 1.)), .16), 'Leather': leather(), 'Carbon': cc, 'CarbonBump': cn, 'Brushed': brushed(), 'Heat': heat(),
            'Instrument': screen(), 'NumberPlate': number_plate(), 'ChainRun': chain_picture(), 'TyreSide': tyre_side()}
