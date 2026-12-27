"""Draws every picture of the tunnel pieces with numpy: no photo, no file from outside. build.py calls make(folder).
Tiling pictures are 1024 px for TILE metres. `Fittings` and `Carving` are sheets of single things, SPOTS says where each one lies."""
import os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from pictures import band, normal, orm, save

N = 1024
TILE = 2.5          # metres; a length of 5 m holds two, so the pattern runs on into the next length
rgb = lambda *c: np.array(c, float)/255
mix = lambda a, b, t: a + (b - a)*t[..., None]
clip = lambda a: np.clip(a, 0, 1)
step = lambda a, b, x: (lambda t: t*t*(3 - 2*t))(clip((x - a)/(b - a)))
Y, X = np.mgrid[0:N, 0:N] + .5


def out(folder, name, colour, height, rough, bump, metal=0., ao=None):
    save(folder, name + '_color', colour); save(folder, name + '_normal', normal(height, bump)); save(folder, name + '_orm', orm(np.ones((N, N)) if ao is None else ao, clip(rough), metal))


def concrete(folder):
    """Cast between boards of 12.5 cm that stood upright, pale and dusty."""
    a, b, c = band(N, 1.5, 6, 1), band(N, 14, 60, 2), band(N, 90, 330, 3); s = band(N, 8, 60, 4, 1, 18); pits = step(2.6, 3.2, band(N, 70, 190, 5)); w = N/20; r = np.random.default_rng(6)
    n = (X//w).astype(int) % 20; shade, lift = r.normal(0, .022, 20)[n], r.normal(0, .5, 20)[n]; d = np.minimum(X % w, w - X % w); seam = (1 - step(.6, 2., d))*np.clip(.55 + .3*band(N, 3, 20, 7, 1, 1), 0, 1)
    tone = 1 + .02*a + .012*b + .022*c + shade - .03*np.maximum(s, 0) - .16*pits - .13*seam
    out(folder, 'concrete', mix(rgb(182, 176, 163)*np.ones((N, N, 3)), rgb(188, 174, 148), step(-.4, 2.4, a + .5*s)*.4)*tone[..., None], .2*b + .3*c - 1.8*pits + lift - 1.2*seam, .86 + .02*b, .5)


def stone(folder):
    """Sawn shell limestone in four courses, thin joints."""
    r = np.random.default_rng(11); h, tone, warm = np.zeros((N, N)), np.ones((N, N)), np.zeros((N, N)); joint = np.zeros((N, N))
    for i in range(4):
        cuts = np.array([[0, 333, 690], [170, 512, 860], [60, 420, 742], [230, 600, 930]][i]); rows = slice(i*256, (i + 1)*256); y, x = Y[rows] - i*256, X[rows]
        d = np.minimum(np.abs(y), np.abs(256 - y))
        for k, c in enumerate(cuts):
            e = cuts[(k + 1) % len(cuts)]; m = ((x - c) % N) < ((e - c) % N); tone[rows][m] = 1 + r.normal(0, .028); warm[rows][m] = r.random(); d = np.minimum(d, np.abs((x - c + N/2) % N - N/2))
        joint[rows] = 1 - step(1.2, 2.6, d)
    a, b, c = band(N, 2, 9, 12), band(N, 30, 90, 13, 1, 2.2), band(N, 120, 380, 14); pits = step(2.1, 2.9, band(N, 70, 190, 15, 1, 2))
    col = mix(rgb(208, 194, 163)*np.ones((N, N, 3)), rgb(197, 180, 145), warm*.8)*(tone*(1 + .03*a + .025*b + .025*c - .17*pits))[..., None]
    out(folder, 'stone', mix(col, rgb(122, 110, 90), joint*.7), .25*b + .25*c - 1.6*pits - 5*joint, .84 + .03*a + .06*joint, .5)


def ribbed(folder):
    """The walls of the ramps: panels with rough broken ribs that lie one on the other."""
    ribs = 34; wob = 5.*band(N, 3, 12, 21) + 2.2*band(N, 20, 60, 22); p = ((Y + wob*.6)*ribs/N) % 1; b, c = band(N, 40, 130, 23, 1, 1.5), band(N, 130, 400, 24)
    top = step(.05, .3, p)*(1 - step(.72, .98, p)); h = 7*top*(1 + .16*b) + .9*b*top + .5*c; a, s = band(N, 2, 7, 25), band(N, 8, 50, 26, 1, 20)
    tone = .87 + .13*top + .03*a + .035*b + .03*c - .045*np.maximum(s, 0)
    out(folder, 'ribbed', mix(rgb(214, 198, 160)*np.ones((N, N, 3)), rgb(200, 184, 148), step(-1, 2, a + s*.5)*.6)*tone[..., None], h, .92 + .02*b, .5, ao=clip(.55 + .5*top))


def corrugated(folder):
    """Painted sheet metal with ribs along the road. Nearly white: the corner colours give the paint."""
    ribs = 32; p = (Y*ribs/N) % 1; h = step(.08, .24, p)*(1 - step(.56, .72, p)); seam = np.minimum(X % 512, 512 - X % 512); s, a, c = band(N, 6, 60, 31, 1, 10), band(N, 2, 8, 32), band(N, 60, 200, 33)
    lap = 1 - step(1, 3, seam); screw = (1 - step(2, 3.5, np.hypot(((X + 12) % 512) - 24, (Y % 128) - 112)))
    tone = .90 + .08*h + .02*a - .03*np.maximum(s, 0) - .06*step(.7, .95, p) + .012*c - .35*lap - .3*screw
    out(folder, 'corrugated', rgb(214, 212, 204)*tone[..., None], 9*h - 3*lap + 3*screw, .46 + .05*a + .08*np.maximum(s, 0), .5, ao=clip(.75 + .3*h))


def enamel(folder):
    """Light enamel cassettes, two by two in a tile, with an open joint between them and a film of soot."""
    d = np.minimum(np.minimum(X % 512, 512 - X % 512), np.minimum(Y % 512, 512 - Y % 512)); joint = 1 - step(2.4, 3.6, d); edge = step(3, 9, d)
    a, s, c = band(N, 1.5, 5, 41), band(N, 6, 45, 42, 1, 16), band(N, 50, 200, 43); lift = np.zeros((N, N)); r = np.random.default_rng(44)
    for i in range(2):
        for j in range(2): lift[i*512:(i + 1)*512, j*512:(j + 1)*512] = r.normal(0, .012)
    drip = np.maximum(s, 0)*step(0, 300, 512 - Y % 512 + 60)
    col = rgb(222, 220, 209)*(1 + lift + .010*a - .018*drip + .006*c)[..., None]
    out(folder, 'enamel', mix(col, rgb(52, 50, 47), joint), 4*edge + .16*band(N, 2, 6, 45), .28 + .03*a + .04*drip + .5*joint, .5)


def tile(folder):
    """Small glazed wall tiles, 16 by 16 in a tile of the picture."""
    q = N//16; r = np.random.default_rng(51); d = np.minimum(np.minimum(X % q, q - X % q), np.minimum(Y % q, q - Y % q)); joint = 1 - step(1.1, 2.4, d); t = np.kron(r.normal(0, .028, (16, 16)), np.ones((q, q))); lean = np.kron(r.normal(0, .05, (16, 16)), np.ones((q, q)))*(X % q) + np.kron(r.normal(0, .05, (16, 16)), np.ones((q, q)))*(Y % q)
    a, s, c = band(N, 1.5, 6, 52), band(N, 6, 40, 53, 1, 14), band(N, 60, 220, 54); col = rgb(213, 206, 186)*(1 + t + .02*a - .035*np.maximum(s, 0) + .01*c)[..., None]
    out(folder, 'tile', mix(col, rgb(128, 121, 108), joint*.85), 3.2*step(1, 6, d) + lean, .2 + .05*a + .6*joint, .5)


def granite(folder):
    """Grey stone with grains. Nearly white, the corner colours make it dark or light."""
    a, b = band(N, 90, 260, 61), band(N, 160, 480, 62); w = band(N, 2, 8, 63); tone = .84 + .05*np.clip(a, -1.6, 1.8) + .035*np.clip(b, -2, 2) + .015*w - .16*step(1.3, 1.9, a)
    out(folder, 'granite', rgb(226, 222, 214)*tone[..., None], .12*b, .38 + .05*w + .03*a, .3)


def relief(folder):
    """Cast panels of the ramps and tunnels since 2014: upright bars, and between them fields of small pyramids, four in a row."""
    w = N/4; x = X % w; y = Y % (N/20); a, b, c = band(N, 1.5, 6, 91), band(N, 20, 80, 92), band(N, 100, 330, 93); s = band(N, 8, 60, 94, 1, 18)
    bar = step(4, 9, x)*(1 - step(50, 55, x)); line = step(70, 74, x)*(1 - step(84, 88, x)); field = (x > 98)*(x < 246); row = (Y % (N/8))/(N/8)*3.4; u, v = np.abs(((x - 98) % 37)/37 - .5)*2, np.abs(row % 1 - .5)*2; loz = np.clip(1 - np.maximum(u, v), 0, 1)*field*(row < 3)
    h = 6*bar + 4*line + 13*loz; dark = 1 - .20*(1 - np.clip(bar + line + .35*field + loz*.9, 0, 1)); tone = dark*(1 + .02*a + .015*b + .02*c - .035*np.maximum(s, 0))
    out(folder, 'relief', mix(rgb(206, 203, 192)*np.ones((N, N, 3)), rgb(192, 184, 164), step(-.4, 2.4, a + .5*s)*.4)*tone[..., None], h + .25*c, .88 + .02*b, .5, ao=clip(.35 + .65*dark**2))


def roughcast(folder):
    """Rough cream plaster in panels of 2.5 m with a smooth strip between them."""
    a, b, c = band(N, 1.5, 6, 101), band(N, 45, 120, 102), band(N, 130, 380, 103); d = np.minimum(X, N - X); smooth = 1 - step(52, 60, d); joint = 1 - step(1.5, 3., d); s = band(N, 8, 50, 104, 1, 20); lump = (np.clip(b, -1, 2) + .5*c)*(1 - smooth)
    tone = 1 + .02*a + .045*lump + .012*c - .035*np.maximum(s, 0) - .4*joint
    out(folder, 'roughcast', mix(rgb(226, 199, 164)*np.ones((N, N, 3)), rgb(210, 180, 144), step(-.5, 2.4, a + .4*s)*.4)*tone[..., None], 2.6*lump + 3*smooth - 4*joint, .93 + .01*b, .5)


def marble(folder):
    """Tall slabs of 62 cm with light joints and soft veins. Nearly white, the corner colours make it warm or green."""
    q = N//4; r = np.random.default_rng(111); d = np.minimum(X % q, q - X % q); joint = 1 - step(1.2, 2.6, d); a = band(N, 4, 22, 112); v = np.exp(-(a/.16)**2)*np.clip(band(N, 2, 9, 113), 0, 1.5); c = band(N, 60, 240, 114); t = r.normal(0, .035, 4)[(X//q).astype(int) % 4]; m = band(N, 12, 60, 115)
    out(folder, 'marble', mix(rgb(216, 211, 202)*(1 + t + .04*m + .02*c - .10*v)[..., None], rgb(250, 248, 244), joint), -2.5*joint + .1*c, .34 + .04*m + .4*joint, .5)


# ------------------------------------------------------------------ sheets of single things
class Sheet:
    """A canvas in pixels from the lower left corner."""
    def __init__(s, base): s.c, s.h, s.r, s.m = np.ones((N, N, 3))*base, np.zeros((N, N)), np.full((N, N), .5), np.zeros((N, N))
    def put(s, t, colour=None, h=None, rough=None, metal=None):
        if colour is not None: s.c = mix(s.c, np.asarray(colour, float), t)
        if h is not None: s.h = s.h + h*t
        if rough is not None: s.r = s.r + (rough - s.r)*t
        if metal is not None: s.m = s.m + (metal - s.m)*t
    @staticmethod
    def rect(x0, y0, x1, y1, r=0., soft=1.):
        dx, dy = np.abs(X - (x0 + x1)/2) - (x1 - x0)/2 + r, np.abs(Y - (y0 + y1)/2) - (y1 - y0)/2 + r; d = np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) + np.minimum(np.maximum(dx, dy), 0) - r; return clip(.5 - d/soft)
    @staticmethod
    def disc(x, y, r, soft=1.): return clip(.5 - (np.hypot(X - x, Y - y) - r)/soft)
    @staticmethod
    def line(p, w, soft=1.):
        d = np.full((N, N), 1e9)
        for (ax, ay), (bx, by) in zip(p, p[1:]):
            t = clip(((X - ax)*(bx - ax) + (Y - ay)*(by - ay))/max((bx - ax)**2 + (by - ay)**2, 1e-9)); d = np.minimum(d, np.hypot(X - ax - t*(bx - ax), Y - ay - t*(by - ay)))
        return clip(.5 - (d - w/2)/soft)
    @staticmethod
    def poly(p):
        inside = np.zeros((N, N), bool)
        for (ax, ay), (bx, by) in zip(p, p[1:] + p[:1]):
            if ay != by: inside ^= ((ay > Y) != (by > Y)) & (X < (bx - ax)*(Y - ay)/(by - ay) + ax)
        return inside.astype(float)


STROKES = {'0': [[(0, .2), (0, .8), (.2, 1), (.4, 1), (.6, .8), (.6, .2), (.4, 0), (.2, 0), (0, .2)]], '1': [[(.1, .8), (.35, 1), (.35, 0)]], '2': [[(0, .8), (.2, 1), (.4, 1), (.6, .8), (.6, .6), (0, 0), (.6, 0)]],
           '4': [[(.45, 0), (.45, 1), (0, .3), (.6, .3)]], '5': [[(.6, 1), (.05, 1), (0, .55), (.35, .62), (.6, .42), (.6, .2), (.4, 0), (.15, 0), (0, .15)]], '6': [[(.55, .9), (.4, 1), (.2, 1), (0, .8), (0, .2), (.2, 0), (.4, 0), (.6, .2), (.6, .4), (.4, .57), (.2, .57), (0, .4)]],
           '7': [[(0, 1), (.6, 1), (.2, 0)]], '8': [[(.3, .54), (.08, .7), (.08, .87), (.22, 1), (.38, 1), (.52, .87), (.52, .7), (.3, .54), (.03, .35), (.03, .15), (.2, 0), (.4, 0), (.57, .15), (.57, .35), (.3, .54)]],
           'S': [[(.6, .85), (.42, 1), (.2, 1), (0, .84), (0, .64), (.6, .36), (.6, .16), (.4, 0), (.18, 0), (0, .15)]], 'O': [[(0, .2), (0, .8), (.2, 1), (.4, 1), (.6, .8), (.6, .2), (.4, 0), (.2, 0), (0, .2)]], 'm': [[(0, 0), (0, .6)], [(0, .45), (.15, .6), (.3, .45), (.3, 0)], [(.3, .45), (.45, .6), (.6, .45), (.6, 0)]], ',': [[(.1, .08), (.02, -.14)]],
           'E': [[(.6, 1), (0, 1), (0, 0), (.6, 0)], [(0, .52), (.5, .52)]], 'X': [[(0, 0), (.6, 1)], [(0, 1), (.6, 0)]], 'I': [[(.3, 0), (.3, 1)]], 'Ç': [[(.6, .84), (.42, 1), (.2, 1), (0, .8), (0, .2), (.2, 0), (.42, 0), (.6, .16)], [(.3, 0), (.36, -.14), (.24, -.22)]], 'Ş': [[(.6, .85), (.42, 1), (.2, 1), (0, .84), (0, .64), (.6, .36), (.6, .16), (.4, 0), (.18, 0), (0, .15)], [(.3, 0), (.36, -.14), (.24, -.22)]], 'T': [[(0, 1), (.6, 1)], [(.3, 1), (.3, 0)]], 'Y': [[(0, 1), (.3, .5), (.6, 1)], [(.3, .5), (.3, 0)]], 'A': [[(0, 0), (.3, 1), (.6, 0)], [(.1, .34), (.5, .34)]], 'N': [[(0, 0), (0, 1), (.6, 0), (.6, 1)]], 'V': [[(0, 1), (.3, 0), (.6, 1)]], 'M': [[(0, 0), (0, 1), (.3, .45), (.6, 1), (.6, 0)]], 'L': [[(0, 1), (0, 0), (.55, 0)]], 'K': [[(0, 0), (0, 1)], [(.58, 1), (0, .45), (.6, 0)]], 'U': [[(0, 1), (0, .2), (.2, 0), (.4, 0), (.6, .2), (.6, 1)]], 'D': [[(0, 0), (0, 1), (.35, 1), (.6, .75), (.6, .25), (.35, 0), (0, 0)]],
           'R': [[(0, 0), (0, 1), (.42, 1), (.6, .85), (.6, .65), (.42, .5), (0, .5)], [(.3, .5), (.6, 0)]], 'B': [[(0, .52), (.4, .52), (.58, .7), (.58, .85), (.42, 1), (0, 1), (0, 0), (.44, 0), (.6, .16), (.6, .36), (.4, .52)]], 'C': [[(.6, .84), (.42, 1), (.2, 1), (0, .8), (0, .2), (.2, 0), (.42, 0), (.6, .16)]], 'Q': [[(0, .2), (0, .8), (.2, 1), (.4, 1), (.6, .8), (.6, .2), (.4, 0), (.2, 0), (0, .2)], [(.36, .28), (.64, -.06)]], 'İ': [[(.3, 0), (.3, .82)], [(.3, 1.06), (.3, 1.1)]], 'Ə': [[(.02, .84), (.2, 1), (.4, 1), (.6, .8), (.6, .2), (.4, 0), (.2, 0), (0, .2), (0, .48), (.58, .48)]], ' ': []}


def write(s, text, x, y, size, w, **k):
    t = np.zeros((N, N))
    for ch in text:
        for q in STROKES[ch]: t = np.maximum(t, s.line([(x + a*size, y + b*size) for a, b in q], w))
        x += size*(.35 if ch == ',' else .86)
    s.put(t, **k)


# name -> (x0, y0, x1, y1) in pixels from the lower left corner
SPOTS = dict(door=(0, 0, 300, 620), sos=(310, 0, 510, 320), fire=(520, 0, 680, 320), fan=(700, 0, 860, 160), height=(870, 0, 1024, 154), under=(870, 170, 1024, 324), exit=(310, 340, 566, 468), away=(580, 340, 836, 468),
             bar=(0, 640, 1024, 700), cables=(0, 710, 1024, 790), lamp=(310, 480, 566, 560), louvre=(580, 480, 836, 560),
             steel=(860, 340, 930, 410), dark=(940, 340, 1010, 410), red=(860, 420, 930, 490), orange=(940, 420, 1010, 490), white=(860, 500, 930, 570), zinc=(940, 500, 1010, 570), bronze=(700, 170, 770, 240), board=(0, 804, 1024, 894), roof=(0, 904, 1024, 1024))
# the sheet of carved stone
CARVED = dict(fruit=(0, 0, 1024, 128), crest=(0, 150, 1024, 340), pier=(0, 360, 1024, 540), years=(0, 560, 1024, 730))


def fittings(folder):
    s = Sheet(rgb(120, 122, 122)); S = SPOTS; dust = band(N, 3, 14, 71); fine = band(N, 60, 220, 72)
    whole = lambda k, c, rough, metal=0., pad=6: s.put(s.rect(S[k][0] - pad, S[k][1] - pad, S[k][2] + pad, S[k][3] + pad), c, rough=rough, metal=metal)
    for k, c, r, m in (('steel', (186, 188, 188), .3, 1), ('dark', (44, 45, 47), .5, 0), ('red', (176, 32, 26), .4, 0), ('orange', (222, 106, 28), .4, 0), ('white', (214, 213, 206), .42, 0), ('zinc', (142, 146, 148), .5, .8), ('bronze', (112, 84, 48), .42, .8), ('lamp', (150, 153, 154), .42, .5)): whole(k, rgb(*c), r, m, 4)
    # emergency door: two leaves of grey-green steel, push bar, window with wire
    whole('door', rgb(120, 134, 124), .42); x0, y0, x1, y1 = S['door']; frame = s.rect(x0, y0 - 9, x1, y1) - s.rect(x0 + 14, y0 - 9, x1 - 14, y1 - 14); s.put(frame, rgb(74, 80, 76), 3)
    s.put(s.line([(150, 0), (150, 606)], 4), rgb(34, 36, 35), -4)
    for x in (30, 166): s.put(s.rect(x, 300, x + 104, 318, 6), rgb(190, 192, 190), 5, .25, 1); s.put(s.rect(x + 30, 430, x + 74, 540, 4), rgb(26, 34, 38), -2, .1); s.put(s.rect(x + 4, 14, x + 100, 84), rgb(150, 152, 150), 1, .35, .9)
    s.put(s.rect(14, 560, 286, 592), rgb(226, 226, 218), 0); write(s, 'ÇIXIŞ', 104, 568, 20, 4.2, colour=rgb(14, 120, 66))
    # telephone: orange box with a handset and SOS
    whole('sos', rgb(226, 112, 30), .4); s.put(s.rect(316, 8, 504, 312, 8) - s.rect(326, 18, 494, 302, 6), rgb(170, 76, 18), 2); s.put(s.rect(330, 206, 490, 294, 6), rgb(238, 238, 232), 1); write(s, 'SOS', 344, 222, 54, 11, colour=rgb(196, 30, 26))
    s.put(s.rect(340, 40, 480, 186, 8), rgb(34, 36, 40), -4, .35); s.put(np.maximum(s.line([(378, 70), (378, 156)], 15), np.maximum(s.rect(364, 56, 402, 84, 8), s.rect(364, 142, 402, 170, 8))), rgb(232, 232, 226), 6)
    for i in range(3):
        for j in range(3): s.put(s.rect(422 + i*16, 84 + j*16, 433 + i*16, 95 + j*16, 2), rgb(180, 182, 184), 2)
    # box of the fire extinguisher
    whole('fire', rgb(182, 30, 26), .4); s.put(s.rect(526, 8, 674, 312, 6) - s.rect(536, 18, 664, 302, 5), rgb(120, 16, 14), 2); s.put(s.rect(548, 110, 652, 288, 6), rgb(40, 14, 14), -4, .12); s.put(s.rect(580, 122, 620, 240, 14), rgb(206, 44, 34), 3); s.put(s.rect(590, 236, 610, 262, 3), rgb(30, 30, 32), 3); s.put(s.line([(606, 256), (634, 240), (632, 160)], 7), rgb(24, 24, 26), 2)
    s.put(s.rect(560, 36, 640, 92, 3), rgb(236, 236, 230), 0); s.put(s.line([(600, 44), (584, 62), (600, 84), (614, 62), (600, 44)], 8), rgb(196, 30, 26))
    # fan from the front: ring, hub, guard
    whole('fan', rgb(150, 153, 154), .45, .6); cx, cy = 780, 80; r = np.hypot(X - cx, Y - cy); an = np.arctan2(Y - cy, X - cx); s.put(s.disc(cx, cy, 74), rgb(16, 17, 18), -6, .6, 0.); s.put(s.disc(cx, cy, 70)*clip(np.sin(9*an + r*.05)*3), rgb(70, 73, 76), 2, .5, .5); s.put(s.disc(cx, cy, 20, 2), rgb(120, 123, 124), 5)
    for q in (34, 48, 62): s.put(clip(1.6 - np.abs(r - q)), rgb(168, 170, 170), 4)
    # round sign with the height, 4,5 m
    whole('height', rgb(120, 122, 122), .5); s.put(s.disc(947, 77, 76), rgb(196, 28, 28), 2, .35); s.put(s.disc(947, 77, 60), rgb(240, 240, 236), 0, .35); write(s, '4,5m', 900, 60, 36, 7, colour=rgb(20, 20, 22))
    s.put(np.maximum(s.poly([(935, 112), (959, 112), (947, 127)]), s.poly([(935, 42), (959, 42), (947, 27)])), rgb(20, 20, 22))
    # blue sign: a person who walks down the stairs
    whole('under', rgb(24, 84, 168), .35); s.put(s.rect(874, 174, 1020, 320, 8) - s.rect(879, 179, 1015, 315, 6), rgb(238, 240, 240)); W = rgb(238, 240, 240)
    s.put(np.maximum(s.line([(890, 262), (912, 262), (912, 246), (934, 246), (934, 230), (956, 230), (956, 214), (978, 214), (978, 198), (1004, 198)], 7), s.disc(940, 298, 9)), W); s.put(np.maximum(s.line([(938, 284), (944, 260)], 13), np.maximum(s.line([(944, 260), (930, 248), (924, 252)], 7), s.line([(946, 260), (962, 246), (962, 236)], 7))), W); s.put(np.maximum(s.line([(938, 282), (922, 270)], 5), s.line([(940, 280), (958, 268)], 5)), W)
    # green sign with a running figure, a door and an arrow; the same again with distances
    for k in ('exit', 'away'):
        whole(k, rgb(10, 132, 74), .35); x, y = S[k][0], S[k][1]; q = lambda *p: [(x + a, y + b) for a, b in p]
        s.put(np.maximum(s.disc(x + 74, y + 104, 10), np.maximum(s.line(q((70, 90), (60, 58)), 15), np.maximum(s.line(q((60, 58), (80, 44), (72, 20)), 9), s.line(q((60, 58), (44, 36), (22, 34)), 9)))), W); s.put(np.maximum(s.line(q((68, 86), (90, 74), (100, 84)), 7), s.line(q((68, 86), (46, 80), (42, 62)), 7)), W)
        s.put(s.line(q((106, 14), (106, 114), (146, 114), (146, 14)), 7), W)
        if k == 'exit': s.put(np.maximum(s.line(q((172, 64), (224, 64)), 13), s.poly(q((214, 88), (246, 64), (214, 40)))), W)
        else: write(s, '125m', x + 160, y + 74, 24, 5, colour=W); write(s, '175m', x + 160, y + 26, 24, 5, colour=W); s.put(np.maximum(s.poly(q((248, 86), (236, 98), (236, 74))), s.poly(q((248, 38), (236, 50), (236, 26)))), W)
    # striped bar, runs on at its ends (16 stripes)
    y0, y1 = S['bar'][1] - 5, S['bar'][3] + 5; m = s.rect(-9, y0, N + 9, y1); s.put(m, rgb(236, 234, 226), rough=.45); s.put(m*clip(((np.sin((X - (Y - y0))*2*np.pi*8/N))*24 + .5)), rgb(200, 34, 28))
    # cables in their tray, runs on at its ends
    y0, y1 = S['cables'][1] - 4, S['cables'][3] + 4; m = s.rect(-9, y0, N + 9, y1); s.put(m, rgb(30, 31, 33), 0, .6)
    for i, (y, w, c) in enumerate(((722, 11, (22, 22, 24)), (735, 9, (52, 50, 46)), (748, 12, (18, 19, 22)), (762, 10, (110, 70, 34)), (776, 12, (26, 26, 29)))): t = clip(1 - np.abs(Y - y - 1.5*np.sin(X*2*np.pi*(i + 2)/N + i))/(w/2))**.5; s.put(clip(t*2), rgb(*c)); s.h += 6*t*m
    # lamp: louvres
    whole('louvre', rgb(60, 62, 64), .4, .6); t = s.rect(*S['louvre']); s.put(t*clip(np.sin(X*2*np.pi/16)*4), rgb(168, 170, 170), 3)
    # sheet roof with standing seams, runs on
    x0, y0, x1, y1 = S['board']; s.put(s.rect(-9, y0 - 5, N + 9, y1 + 5), rgb(12, 13, 15), rough=.3); W, G, A, R = rgb(236, 238, 232), rgb(40, 210, 90), rgb(240, 200, 60), rgb(204, 34, 30)
    def round_sign(x, text, size=21): s.put(s.disc(x, 849, 33), R); s.put(s.disc(x, 849, 25), W); write(s, text, x - size*.74, 849 - size/2, size, 4, colour=rgb(16, 16, 18))
    for x, t in ((42, '5,5'), (330, '60'), (744, '60'), (984, '5,5')): round_sign(x, t, 17 if ',' in t else 22)
    for x, c in ((98, A), (400, A), (550, A), (792, A)): s.put(np.maximum(s.line([(x, 818), (x, 862)], 8), s.poly([(x - 15, 858), (x + 15, 858), (x, 884)])), c)
    for x, u, v in ((128, '20 YANVAR', 'METRO'), (424, 'QƏLƏBƏ', 'MEYDANI'), (572, 'BİLƏCƏRİ', ''), (812, 'SUMQAYIT', 'BAKI')): write(s, u, x, 857 if v else 842, 20, 3.6, colour=W); write(s, v, x, 822, 20, 3.6, colour=W)
    for x in (290, 372): s.put(np.maximum(s.line([(x, 838), (x, 862)], 5), s.poly([(x - 9, 840), (x + 9, 840), (x, 824)])), G)
    y0 = S['roof'][1] - 5; m = s.rect(-9, y0, N + 9, N + 9); seam = clip(1.5 - np.abs(X % 128 - 64)/4); s.put(m, rgb(116, 124, 120), rough=.5, metal=.5); s.h += 7*seam*m; s.c *= (1 - .15*(m*clip(1 - np.abs(X % 128 - 76)/8)))[..., None]
    dirty = 1 - .03*np.maximum(dust, 0) + .008*fine; s.c *= dirty[..., None]
    out(folder, 'fittings', s.c, s.h, s.r + .04*dust, .5, clip(s.m))


def carving(folder):
    """Carved limestone: a row of pomegranates, the crest of scrolls and leaves, the flowers of the pier, a row of waves."""
    h = np.zeros((N, N)); lump = lambda x, y, rx, ry, t=0.: np.maximum(0, 1 - (((X - x)*np.cos(t) + (Y - y)*np.sin(t))/rx)**2 - ((-(X - x)*np.sin(t) + (Y - y)*np.cos(t))/ry)**2)**.5
    up = lambda q, k=1.: np.maximum(h, q*k)
    def coil(x, y, r, turn, way, k=1., w=.26):
        """A scroll that rolls in."""
        d = np.hypot(X - x, Y - y); a = (way*np.arctan2(Y - y, X - x) - turn)/(2*np.pi) % 1; v = 9 - 0*d
        for n in range(3): q = r*(1 - (a + n)*.36); v = np.minimum(v, np.where(q > r*.1, np.abs(d - q)/np.maximum(r*w*(1 - (a + n)*.3), 1.5), 9))
        return np.maximum(0, 1 - v**2)**.5*k*(d < r*1.4)
    # pomegranates, eight in a row
    for i in range(8):
        x = 64 + 128*i; h = up(lump(x, 58, 27, 29)); h = up(lump(x, 90, 6, 13)*.9); h = up(lump(x - 9, 98, 4, 11, .5)*.8); h = up(lump(x + 9, 98, 4, 11, -.5)*.8); h = up(lump(x, 26, 5, 14)*.7)
        for s in (-1, 1): h = up(lump(x + s*41, 48, 19, 8, s*.75)*.72); h = up(lump(x + s*48, 82, 15, 6, -s*.6)*.6)
        h = np.where(lump(x, 58, 10, 16) > .2, h*.72, h)
        for a in range(3): h = up(lump(x - 4 + 4*a, 50 + 8*(a % 2), 3.4, 3.6)*.86)
    # crest: a shield in a wreath, scrolls that get smaller to both sides
    cx, cy = 512, 240
    for s in (-1, 1):
        for j, (dx, dy, r) in enumerate(((92, 6, 42), (170, -8, 36), (238, 4, 31), (300, -8, 26), (354, 2, 21), (400, -7, 17), (438, 0, 12), (466, -4, 8))):
            way = s*(1 if j % 2 else -1); h = up(coil(cx + s*dx, cy + dy, r, (0 if s < 0 else np.pi)*way, way)); h = up(lump(cx + s*(dx + r*.95), cy + dy + (r*.75 if j % 2 else -r*.75), r*.72, r*.27, s*(.6 if j % 2 else -.6))*.85); h = up(lump(cx + s*(dx + r*.3), cy + dy - (r*1.1 if j % 2 else -r*1.1), r*.55, r*.2, s*(-.3 if j % 2 else .3))*.7)
            for k in range(3): h = up(lump(cx + s*(dx + (k - 1)*r*.28), cy + dy, r*.17, r*.17)*.8)
    d = np.hypot(X - cx, (Y - cy)*.86); h = np.where(d < 58, 0, h); a = np.arctan2(Y - cy, X - cx); h = up(np.maximum(0, 1 - ((d - 47)/11)**2)**.5*(.78 + .22*np.sin(a*18))); h = up(lump(cx, cy, 33, 38)*.8)
    # pier: eight flowers in a row, this strip stands upright on the stone
    for i in range(6):
        x = 100 + 165*i; d = np.hypot(X - x, Y - 450); a = np.arctan2(Y - 450, X - x); box = Sheet.rect(x - 70, 380, x + 70, 520, 6, 3); h = np.where(box > .5, h*0 - .55, h) if i % 1 == 0 else h; h = up((np.maximum(0, 1 - (d/(52*(.72 + .28*np.abs(np.cos(3*a)))))**2)**.5)*.95 - .1*(box > .5)); h = up(lump(x, 450, 15, 15)*1.2)
    # the years 2006 and 2007, half a strip each
    ink = np.zeros((N, N))
    for word, x in (('2006', 78), ('2007', 590)):
        for ch in word:
            for q in STROKES[ch]: ink = np.maximum(ink, 1 - np.clip((np.min([np.hypot(X - a - t*(c - a), Y - b - t*(d - b)) for (a, b), (c, d) in zip([(x + u*92, 598 + v*92) for u, v in q], [(x + u*92, 598 + v*92) for u, v in q][1:]) for t in [clip(((X - a)*(c - a) + (Y - b)*(d - b))/max((c - a)**2 + (d - b)**2, 1e-9))]], 0) - 8)/4, 0, 1))
            x += 98
    h = up(ink*1.1)
    fine, soft, grain = band(N, 120, 380, 81), band(N, 3, 12, 82), band(N, 30, 90, 83); H = 26*h + .3*fine + .25*grain
    from numpy.fft import fft2, ifft2, fftfreq
    k = fftfreq(N)*N; R2 = np.hypot(k[None], k[:, None]); soften = lambda a, w: np.real(ifft2(fft2(a)*np.exp(-(R2/w)**2))); shade = clip(.92 + 1.1*(h - soften(h, 40)) + .8*(h - soften(h, 110)))
    col = mix(rgb(212, 198, 167)*np.ones((N, N, 3)), rgb(104, 90, 68), clip((.97 - shade)*2.3))*(.55 + .45*shade[..., None]**.7)*(1 + .03*soft + .02*grain + .02*fine)[..., None]
    out(folder, 'carving', col, H, .85 + .03*soft, .5, ao=clip(shade))


ALL = dict(concrete=concrete, stone=stone, ribbed=ribbed, corrugated=corrugated, enamel=enamel, tile=tile, granite=granite, relief=relief, roughcast=roughcast, marble=marble, fittings=fittings, carving=carving)


def make(folder, only=None):
    for k, f in ALL.items():
        if not only or k in only: f(folder)
