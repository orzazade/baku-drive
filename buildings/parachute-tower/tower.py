"""Builds the Parachute Tower: steel legs and braces, the stair in its frame, galleries, the clock with its bars, the cage and mast, the stone house at the foot."""
import numpy as np
from math import pi
import mason as m, bodies as b, ring
from curtain import unit
import shape as S
b.SIZE.update(Stone=2.4, Plate=3.)
STEEL, BROWN, DARK, PALE, GREY = np.array([.620, .570, .450]), np.array([.500, .400, .285]), np.array([.150, .140, .125]), np.array([.55, .54, .48]), np.array([.46, .47, .47])
OCHRE, MORTAR = np.array([.680, .470, .225]), (.46, .34, .19)
r = lambda lo, hi, n=None: m.rng.uniform(lo, hi, n)
V = lambda *p: np.array(p, float)
SIDES = [(V(1, 0, 0), V(0, -1, 0)), (V(0, 1, 0), V(1, 0, 0)), (V(-1, 0, 0), V(0, 1, 0)), (V(0, -1, 0), V(-1, 0, 0))]          # along, outwards: sea side, right, avenue side, left


SIDE = {n: V(np.cos(np.radians(a)), np.sin(np.radians(a)), 0) for n, a in ((5, 61.7), (6, 17.9), (7, 4.3), (8, 39.6))}          # where the first flat of an upright pipe looks, so that no two pipes that touch share a plane


def bar(p, q, rad, mat='Steel', tone=STEEL, n=6, step=2.1):
    """One round bar. It has a ring of corners every `step` metres, so that weather can be painted on it."""
    p, q = np.asarray(p, float), np.asarray(q, float); l = np.linalg.norm(q - p); k = max(1, int(round(l/step))); d = (q - p)/l
    ring.pipe(p + (q - p)*np.linspace(0, 1, k + 1)[:, None], rad, SIDE.get(n, V(1, .13, 0)) if abs(d[2]) > .8 else V(0, 0, 1), mat, np.asarray(tone)*r(.90, 1.08), n)


def many(P, Q, rad, mat='Steel', tone=STEEL, n=5):
    P = np.atleast_2d(np.asarray(P, float)); ring.tubes(P, Q, rad, mat, np.asarray(tone)*r(.88, 1.10, len(P))[:, None], n=n)


def face(i, z, u, out=0.):
    """A point on side i at height z, u from -1 to 1 along it."""
    a, o = SIDES[i]; h = float(S.half(z)); return a*u*h + o*(h + out) + V(0, 0, z)


def lamp_line(p, q, out, tone=(.62, .63, .62)):
    """A thin white strip of lamps on clips along a bar."""
    p, q = np.asarray(p, float) + out, np.asarray(q, float) + out; l = np.linalg.norm(q - p); k = max(1, int(l/1.05)); t = (np.arange(k) + .5)/k; c = p + (q - p)*t[:, None]
    bar(p, q, .013, 'Line', tone, n=4, step=99); d = (q - p)/l*.045; b.bars(c - d - out*.35, c + d - out*.35, .05, .06, 'Steel', STEEL*1.25)


def legs():
    """Each leg is three pipes side by side, with a collar every two metres and a thick flange at each level."""
    z0, z1 = S.HOUSE - .02, S.LEVELS[-1] + .056
    for x, y in ((1, -1), (1, 1), (-1, 1), (-1, -1)):
        for dx, dy in ((0, 0), (.145, 0), (0, .145)):
            f = lambda z: V(x*(float(S.half(z)) - dx), y*(float(S.half(z)) - dy), z); bar(f(z0), f(z1), .070, n=8, step=1.4)
            z = np.arange(z0 + 1.952 + dx*3.3 + dy*5.7, z1 - .5, 2.1); many([f(k - .05) for k in z], [f(k + .05) for k in z], .088, tone=STEEL*.92, n=8)
        for z in S.LEVELS[:-1]: f = lambda z: V(x*(float(S.half(z)) - .045), y*(float(S.half(z)) - .045), z); bar(f(z - .13), f(z + .13), .175, tone=STEEL*.85, n=10); bar(f(z - .041), f(z + .041), .215, tone=STEEL*.8, n=10)
        f = lambda z: V(x*(float(S.half(z)) - .045), y*(float(S.half(z)) - .045), z); bar(f(z0), f(z0 + .07), .27, tone=STEEL*.8, n=10); bar(f(z0), f(z0 + .22), .19, tone=STEEL*.85, n=10)
        o = unit(V(x, y, 0)); z = np.linspace(z0 + .3, S.LEVELS[4], 6); [lamp_line(V(x*S.half(a), y*S.half(a), a), V(x*S.half(c), y*S.half(c), c), o*.095) for a, c in zip(z[:-1], z[1:])]


def bay(i, z0, z1, foot=.07, cuts=(.22, .46, .72), spread=None):
    """One field of one side: two long bars from the middle of the upper level to the legs below, and small bars between them and the legs."""
    a, o = SIDES[i]; h = z1 - z0
    for s in (-1, 1):
        top = face(i, z1 - .06, s*.07); low = face(i, z0 + .02, s*spread) if spread else face(i, z0 + foot*h, s*.955); bar(top, low, .070, n=7); lamp_line(top + (low - top)*.03, top + (low - top)*.97, o*.085)
        many([top + (low - top)*k for k in (.33, .66)], [top + (low - top)*(k + .012) for k in (.33, .66)], .088, tone=STEEL*.92, n=7)
        long = lambda z: top + (low - top)*np.clip((z1 - .06 - z)/(z1 - .06 - low[2]), 0, 1); leg = lambda z: face(i, z, s*.965); last = leg(z1 - .12)
        for k, c in enumerate(cuts):
            z = z1 - c*h; bar(leg(z), long(z), .042, n=5, step=9); bar(last, long(z + .035*h), .045, n=5, step=9); last = leg(z - .10)
            p = long(z); b.bars(p - V(0, 0, .11), p + V(0, 0, .13), .13, .13, 'Steel', STEEL*.9)
        if spread: bar(last, long(z0 + .13*h), .045, n=5, step=9)
    p = face(i, z1 - .09, 0.); b.bars(p - a*.20, p + a*.20, .05, .26, 'Steel', STEEL*.9)


def lattice():
    L = S.LEVELS; under = S.DECKS[1][0] - .22
    for i in range(4):
        for k, z in enumerate(L): bar(face(i, z, -.97), face(i, z, .97), .055, n=6); (k < 5) and lamp_line(face(i, z, -.9), face(i, z, .9), SIDES[i][1]*.07)
        bay(i, S.HOUSE, L[0], cuts=(.42,), spread=.51); [bay(i, a, c) for a, c in zip(L[:4], L[1:5])]; bay(i, under + .9, L[5], cuts=(.24, .5, .76)); bay(i, L[5], L[6], cuts=(.3, .64)); bay(i, L[6], L[7], cuts=(.34, .70), foot=.10)
        a, o = SIDES[i]                                                  # short forks at the head of each leg, under the beams of the clock
        for t in (-1, 1): bar(face(i, 42.55, t*.955), face(i, 43.42, t*.80), .050)
    for z in L[:-1]:                                                     # ties from each level to the frame of the stair
        h, c = float(S.half(z)), S.CORE; many([(s*c, t*h, z - .02) if k else (s*h, t*c, z + .07) for s in (-1, 1) for t in (-1, 1) for k in (0, 1)], [(s*c, t*c, z - .02) if k else (s*c, t*c, z + .07) for s in (-1, 1) for t in (-1, 1) for k in (0, 1)], .040)


def core():
    """The slim frame that holds the stair, and the black cables beside it."""
    c, z0, z1 = S.CORE, S.HOUSE - .02, S.LEVELS[-1] + .03; W = [(x*c, y*c) for x, y in ((1, 1), (1, -1), (-1, -1), (-1, 1))] + [(.28, c), (-.28, -c), (c, .24), (-c, -.24), (c, -.70 + .30), (-c, .70 - .30)]
    for x, y in W: bar((x, y, z0), (x, y, z1), .045, n=6, step=1.5)
    Z = np.arange(z0 + 1.2, z1, 1.52); k = 0
    for za, zb in zip(Z[:-1], Z[1:]):
        for (x0, y0), (x1, y1) in ((W[0], W[3]), (W[2], W[1])): bar((x0, y0, za), (x1, y1, za), .026, n=5, step=9); bar((x0, y0, za), (x1, y1, zb), .024, n=5, step=9) if k % 2 else bar((x1, y1, za), (x0, y0, zb), .024, n=5, step=9)
        k += 1
    for x, y, w in ((-.50, c + .10, .055), (-.38, c + .12, .045), (-.62, c + .08, .040), (.48, -c - .10, .055), (.60, -c - .09, .038), (c + .10, .42, .042)): bar((x, y, z0), (x, y, 50. if w > .04 else 60.), w, 'Dark', (.018, .018, .020), n=6)


def stair():
    """Straight flights to and fro through the frame, a small landing outside it at each turn. Flights to +x lie on the sea side, those to -x behind."""
    for run in S.RUNS:
        for (z0, s0), (z1, s1) in zip(run[:-1], run[1:]):
            y0, y1 = (-.66, -.05) if s1 > 0 else (.05, .66); x0, x1 = s0*1.56, s1*1.56; n = max(4, int(round((z1 - z0)/.19))); X = np.linspace(x0, x1, n + 1); Z = z0 + (z1 - z0)*np.arange(1, n)/n; w = abs(X[1] - X[0]); c = (X[1:-1] + X[:-2])/2
            b.box(c - w*.62, c + w*.62, y0 + .02, y1 - .02, Z - .035, Z, 'Plate', DARK[None]*1.5*r(.8, 1.2, n - 1)[:, None])
            for y in (y0, y1): b.bars([(x0, y, z0 - .05)], [(x1, y, z1 - .05)], .035, .19, 'Steel', GREY*.72*r(.9, 1.1))
            y = y0 if s1 > 0 else y1; g = np.linspace(.04, .96, 7); P = np.column_stack([x0 + (x1 - x0)*g, np.full(7, y), z0 + (z1 - z0)*g]); many(P, P + V(0, 0, .95), .014, tone=GREY*.7); [bar((x0, y, z0 + h), (x1, y, z1 + h), .017, tone=GREY*.7, n=5, step=9) for h in (.50, .95)]
        for z, s in run:
            if z in (S.HOUSE, S.GALLERY) or 43. < z < 48. or z > S.LOOKOUT: continue
            x0, x1 = s*1.50, s*2.42; b.box(min(x0, x1), max(x0, x1), -.70, .70, z - .06, z, 'Plate', DARK*1.3); [b.bars([(s*.74, y, z - .72)], [(s*2.30, y, z - .09)], .05, .09, 'Steel', GREY*.7) for y in (-.62, .62)]
            q = [(x0, -.68), (s*2.18, -.68), (s*2.36, -.60), (s*2.41, -.44), (s*2.41, .44), (s*2.36, .60), (s*2.18, .68), (x0, .68)]
            for h in (.52, 1.0): [bar((*u, z + h + .002*(j % 2)), (*v, z + h + .002*(j % 2)), .017, tone=GREY*.7, n=5, step=9) for j, (u, v) in enumerate(zip(q[:-1], q[1:]))]
            t = np.array([(x0, -.68), (s*1.85, -.68), (s*2.18, -.68), (s*2.41, -.44), (s*2.41, -.15), (s*2.41, .15), (s*2.41, .44), (s*2.18, .68), (s*1.85, .68), (x0, .68)]); P = np.column_stack([t, np.full(len(t), z - .03)]); many(P, P + V(0, 0, 1.03), .015, tone=GREY*.7)
            flood(V(s*2.46, .30*s, z + .02), V(-s, 0, .35), z)


def flood(p, way, z):
    """A small floodlight that shines on the stair: green below the gallery, red up to the clock, blue above it, as in the photographs of the evening."""
    w = unit(way); mat = 'Green' if z < S.GALLERY else 'Red' if z < 46. else 'Blue'; b.bars([p - w*.10], [p + w*.08], .20, .16, 'Dark', (.035, .035, .038)); b.bars([p + w*.07], [p + w*.092], .165, .125, mat, (.42, .43, .43)); bar(p - V(0, 0, .16), p, .018, 'Dark', (.04, .04, .04), n=4)


FENCE = [0]


def fence(p, q, z, high, posts=1.3, mat='Steel', tone=STEEL, net=.10):
    """A rail of square bars with a woven wire net in it."""
    p, q = np.asarray(p, float), np.asarray(q, float); l = np.hypot(*(q - p)); n = max(1, int(round(l/posts))); at = lambda u, h: np.column_stack([p + (q - p)*(np.atleast_1d(u)/l)[:, None], np.broadcast_to(z + np.asarray(h, float), np.size(u))])
    FENCE[0] += 1; lift = (FENCE[0]*5 % 19)*.001; u = np.linspace(0, l, n + 1); u[0], u[-1] = .027, l - .027; b.bars(at(u, -.060 - lift), at(u, high + lift + .034), .05, .05, mat, tone*r(.85, 1.1, n + 1)[:, None])
    for h in (.06 + lift, high*.5 + lift, high - .012 + lift): b.bars(at(0, h), at(l, h), .040 + lift*.3, .040, mat, tone*r(.85, 1.1))
    if net:
        c = np.arange(-high, l, net); a0, a1 = np.clip(c, 0, l), np.clip(c + high, 0, l); keep = a1 - a0 > .05; c, a0, a1 = c[keep], a0[keep], a1[keep]
        many(at(a0, a0 - c), at(a1, a1 - c), .0042, tone=GREY*.8, n=3); side = np.array([-(q - p)[1], (q - p)[0], 0.])/l*.0055; many(at(a0, high - (a0 - c)) + side, at(a1, high - (a1 - c)) + side, .0042, tone=GREY*.8, n=3)


def floor(x0, x1, y0, y1, z, tone=BROWN*.62, planks=.62, hole=None):
    """A floor of steel plates on ribs, open in the middle where the stair goes through."""
    for i, x in enumerate(np.arange(x0, x1 - .01, planks)):
        a, c = x + .006, min(x + planks, x1) - .006; bits = [(y0, y1)] if hole is None or c < hole[0] or a > hole[1] else [(y0, hole[2]), (hole[3], y1)]
        for lo, hi in bits: b.box(a, c, lo, hi, z - .05 - .002*(i % 3), z - .002*(i % 4), 'Plate', tone*r(.75, 1.2))


def galleries():
    z = S.GALLERY + .07; h = float(S.half(z)) - .20; floor(-h, h, -h, h, z + .06, tone=STEEL*.60, hole=(-1.65, 1.65, -.72, .72)); g = h + .05
    for x in (-h + .3, -.9, .9, h - .3): b.bars([(x, -h, z - .06)], [(x, h, z - .06)], .08, .13, 'Steel', STEEL*.7)
    x0, x1, y = -.55, 1.10, -5.05; floor(x0, x1, y, -h - .01, z + .06, tone=STEEL*.60); [b.bars([(x, y, z - .05)], [(x, -h + .4, z - .05)], .104, .12, 'Steel', STEEL*.8) for x in (x0 + .05, x1 - .05)]; b.bars([(x0, y + .05, z - .05)], [(x1, y + .05, z - .05)], .102, .136, 'Steel', STEEL*.8)
    [bar((x, y + .1, z - .12), (x, -float(S.half(z - 2.)), z - 2.0), .045, n=5) for x in (x0 + .05, x1 - .05)]
    Q = [(x1, -g), (g, -g), (g, g), (-g, g), (-g, -g), (x0, -g), (x0, y + .03), (x1, y + .03), (x1, -g)]; [fence(p, q, z + .06, 1.25) for p, q in zip(Q[:-1], Q[1:])]
    # the small balcony under the clock, towards the avenue
    z = 40.85; h = float(S.half(z)); floor(-1.3, 2.35, h - .1, 3.5, z, tone=STEEL*.55); [b.bars([(x, h - .3, z - .11)], [(x, 3.5, z - .11)], .08, .11, 'Steel', STEEL*.7) for x in (-1.2, 2.25)]; Q = [(-1.3, h + .1), (-1.3, 3.5), (2.35, 3.5), (2.35, h + .1)]; [fence(p, q, z, 1.15) for p, q in zip(Q[:-1], Q[1:])]
    # things that hang there: boxes, aerials, dishes, cameras
    z = S.GALLERY + .11
    for x, y, w, d, hh in ((-2.15, -1.9, .7, .4, .75), (-.85, -2.1, .75, .35, .95), (2.05, 1.2, .4, .75, .7), (1.7, -1.95, .55, .35, .55)): b.box(x - w/2, x + w/2, y - d/2, y + d/2, z - .02, z + hh, 'Plate', PALE*r(.8, 1.))
    for x, y, zz, hh in ((1.02, .80, 11.3, 2.3), (1.02, .62, 21.32, 2.1), (-1.02, .75, 28.6, 2.2), (1.0, .55, 35.2, 2.1), (.9, 1.05, 31.0, 1.4), (-1.0, -.55, 48.5, 1.8)): b.box(x - .10, x + .10, y - .16, y + .16, zz, zz + hh, 'Plate', PALE*r(.92, 1.05)); bar((x*.80, y, zz + .1), (x*.80, y, zz + hh - .1), .03, n=5); [bar((x*.7, y, zz + k), (x, y, zz + k), .02, n=4) for k in (.3, hh - .3)]
    for x, y, zz, a, w in ((1.35, -1.0, 29.4, -.7, .36), (-1.3, .9, 21.9, 2.4, .28), (1.35, .9, 55.3, .5, .34), (-1.2, -1.05, 56.4, -2.3, .26)): dish(V(x, y, zz), a, w)
    for x, y, z in ((-1, -1, 17.1), (1, 1, 9.8), (1, -1, 26.9), (-1, 1, 41.2)): q = V(x*(float(S.half(z)) + .10), y*(float(S.half(z)) + .10), z); o = unit(V(x, y, -.25)); bar(q - o*.12, q + o*.26, .055, 'Plate', PALE, n=8); bar(q - V(0, 0, .02) - o*.10, q - V(0, 0, .30), .02, n=4)


def dish(p, a, w):
    o = V(np.cos(a), np.sin(a), 0.); bar(V(np.sign(p[0])*S.CORE, np.sign(p[1])*S.CORE, p[2] - .05), p - o*.10, .03, n=5); bar(p - o*.24, p, .05, n=5); k = np.array([(0., -.10), (.35, -.085), (.72, -.03), (1., .05)]); n = 18; t = 2*pi*np.arange(n)/n; e = V(-np.sin(a), np.cos(a), 0.); G = lambda q, d: p + o*d + e*(q*w*np.cos(t))[:, None] + V(0, 0, 1)*(q*w*np.sin(t))[:, None]
    ring.loft(np.stack([G(.05, -.12), G(.55, -.08), G(1., .03), G(1., .07), G(.55, -.02), G(.05, -.06)]), 'Plate', PALE*.95)


FONT = {'0': '01110 10001 10001 10001 10001 10001 01110', '1': '00100 01100 00100 00100 00100 00100 01110', '2': '01110 10001 00001 00110 01000 10000 11111', '3': '01110 10001 00001 00110 00001 10001 01110', '4': '00010 00110 01010 10010 11111 00010 00010',
        '5': '11111 10000 11110 00001 00001 10001 01110', '6': '01110 10000 11110 10001 10001 10001 01110', '7': '11111 00001 00010 00100 00100 00100 00100', '8': '01110 10001 10001 01110 10001 10001 01110', '9': '01110 10001 10001 01111 00001 00001 01110',
        ':': '0 0 1 0 1 0 0', '°': '010 101 010 000 000 000 000', 'C': '01111 10000 10000 10000 10000 10000 01111'}


def lit(text, wide, z0, high):
    """Which stretches of the bar at u are part of the writing: a function u -> [(low, high)]."""
    cell = high/7; gap = (wide - sum(len(FONT[c].split()[0]) for c in text)*cell*.86)/(len(text) + 1); at = -wide/2 + gap; cols = []
    for c in text:
        rows = FONT[c].split(); k = len(rows[0])
        for j in range(k): cols.append((at + j*cell*.86, at + (j + 1)*cell*.86, [z0 + (6 - i)*cell for i in range(7) if rows[i][j] == '1']))
        at += k*cell*.86 + gap
    def of(u):
        out = []
        for a, c, Z in cols:
            if a <= u < c:
                for z in sorted(Z):
                    if out and abs(out[-1][1] - z) < 1e-6: out[-1] = (out[-1][0], z + cell)
                    else: out.append((z, z + cell))
        return out
    return of


def clock():
    """Two square decks, one above the other. Upright bars all round carry lamps: those of the figures are `Clock`, the white frame of each panel is `Frame`."""
    H = S.CLOCK; pitch = .0905
    for k, (z0, z1) in enumerate(S.DECKS):
        q = np.array([(-H, -H), (H, -H), (H, H), (-H, H)]); deep = 1.62; inner = H - deep; rim = [[(*(q[(i + e) % 4]*f), z) for e in (0, 1)] for i in range(4) for f, z in ((1, 0),)]
        for i in range(4):
            a, o = SIDES[i]; P = lambda u, d, z: a*u + o*(H + d) + V(0, 0, z)
            b.along([P(-H, 0, z0), P(H, 0, z0)], [(.0, .0), (.0, .10), (.03, .13), (.03, .25), (.0, .28), (.0, .34), (.10, .34), (.10, .06), (.16, 0.)], 'Plate', BROWN*r(1., 1.15)) if i % 2 else b.along([P(-H + .16, 0, z0 + .003), P(H - .16, 0, z0 + .003)], [(.0, .0), (.0, .10), (.03, .13), (.03, .25), (.0, .28), (.0, .334), (.10, .334), (.10, .06), (.16, 0.)], 'Plate', BROWN*r(1., 1.15), past=.0)
            n = 15; w = 2*H/n; u = -H + w*np.arange(n)                         # the floor: a frame 2.35 m wide; its plates, some of them gone in the inner row of the lower deck
            for j in range(n):
                if i % 2 == 0: b.box(*sorted(((a*u[j])[0] + .012*a[0], (a*(u[j] + w))[0] - .012*a[0])), *sorted((o[1]*(H - .17), o[1]*inner)), z0 + .10 + .0013*(j % 2), z0 + .15 + .002*(j % 3), 'Plate', DARK*r(.75, 1.35))
                elif abs(u[j] + w/2) < inner - .15: b.box(*sorted((o[0]*(H - .17), o[0]*inner)), *sorted(((a*u[j])[1] + .012*a[1], (a*(u[j] + w))[1] - .012*a[1])), z0 + .10 + .0013*(j % 2), z0 + .15 + .002*(j % 3), 'Plate', DARK*r(.75, 1.35))
            for j in range(n):                                       # what is left of the inner rows: single plates, gaps between them
                p, c = u[j], u[j] + w; g = (j*7 + i*3 + k*5) % 10
                if p < -inner + .02 + 1.05*(i % 2) or c > inner - .02 - 1.05*(i % 2) or g < (5 if k == 0 else 2): continue
                d0, d1 = deep + .03, deep + (.62 if g % 2 else 1.02); C = [P(p + .012, -d1, z0 + .10), P(c - .012, -d0, z0 + .10)]; b.box(min(C[0][0], C[1][0]), max(C[0][0], C[1][0]), min(C[0][1], C[1][1]), max(C[0][1], C[1][1]), z0 + .10 + .0013*(j % 2), z0 + .15 + .002*(j % 3), 'Plate', DARK*r(.75, 1.35))
            for t in (-3.4, -2.3, -1.2, 0., 1.2, 2.3, 3.4): b.bars([P(t, -.14, z0 + .04 + .005*(i % 2))], [P(t, -deep, z0 + .04 + .005*(i % 2))], .06, .11, 'Plate', DARK*1.25)
            b.bars([P(-H + .1, -deep, z0 + .03)], [P(H - .1, -deep, z0 + .03)], .10, .16, 'Plate', BROWN*.8) if i % 2 == 0 else b.bars([P(-inner, -deep, z0 + .03)], [P(inner, -deep, z0 + .03)], .10, .172, 'Plate', BROWN*.8)
            # panel: posts, rails behind, bars in front
            for t in np.linspace(-H + .05, H - .05, 5)[:-1] + (0.,): b.bars([P(t + (.0 if t > -H + .1 else .0), -.05, z0 + .32)], [P(t, -.05, z1)], .075, .075, 'Plate', BROWN*r(.85, 1.05))
            for h in (.55, 1.02, 1.55): h += .0045*i; b.bars([P(-H + .1, -.12, z0 + h)], [P(H - .1, -.12, z0 + h)], .045 + .0012*i, .045, 'Plate', BROWN*r(.75, 1.))
            b.bars([P(-H + .02, -.05, z1 + .003*i)], [P(H - .10, -.05, z1 + .003*i)], .07, .06, 'Plate', BROWN*1.1)
            for t, c in ((-H + .1, -2.3), (2.3, H - .1)): b.bars([P(t, -.128, z0 + .40)], [P(c, -.128, z1 - .15)], .037, .04, 'Plate', BROWN*.85)
            low, top = z0 + .36, z1 - .06; of = lit(S.TIME if k else S.WARMTH, 7.9 if k else 6.6, low + .24, 1.62); U = np.arange(-H + .16, H - .12, pitch); A, B, T, La, Lb = [], [], [], [], []
            for v in U:
                z = low
                for lo, hi in of(v): A.append(P(v, .015, z)); B.append(P(v, .015, lo)); La.append(P(v, .015, lo)); Lb.append(P(v, .015, hi)); z = hi
                A.append(P(v, .015, z)); B.append(P(v, .015, top))
            A, B = np.array(A), np.array(B); keep = (B - A)[:, 2] > .02; b.bars(A[keep], B[keep], .030, .026, 'Plate', BROWN*1.18*r(.82, 1.12, keep.sum())[:, None]); b.bars(La, Lb, .034, .030, 'Clock', np.array([.500, .397, .283])*r(.9, 1.1, len(La))[:, None])
            for p, c in ((P(-H + .11, .045, low), P(-H + .11, .045, top)), (P(H - .13, .045, low), P(H - .13, .045, top)), (P(-H + .11, .045, top + .02), P(H - .13, .045, top + .02)) if k else (P(-H + .11, .045, low - .02), P(H - .13, .045, low - .02))): b.bars([p], [c], .045, .035, 'Frame', (.50, .50, .48))
        for x, y in q*(1 - .03/H): b.box(x - .06, x + .06, y - .06, y + .06, z0 + .30, z1 + .035, 'Plate', GREY*.9)
    # main beams under and between the decks, on the lines of the legs
    for z in (S.DECKS[0][0] + .02, S.DECKS[1][0] - .02):
        h = float(S.half(z)) - .02
        for s in (-1, 1): ibeam((s*h, -H + .25, z - .16), (s*h, H - .25, z - .16), .20, .24, GREY*.80); ibeam((-H + .25, s*h, z - .19), (H - .25, s*h, z - .168), .20, .23, GREY*.75)
    h = 1.55; z = S.DECKS[0][0] + .13; [b.box(x0, x1, y0, y1, z - .042, z + .032, 'Plate', DARK*1.2) for x0, x1, y0, y1 in ((-2.2, -1.62, -.75, .75), (1.62, 2.2, -.75, .75))]; z = S.DECKS[1][0] + .13; [b.box(x0, x1, y0, y1, z - .042, z + .032, 'Plate', DARK*1.2) for x0, x1, y0, y1 in ((-2.2, -1.62, -.75, .75), (1.62, 2.2, -.75, .75))]


def ibeam(p, q, wide, high, tone):
    p, q = V(*p), V(*q); up = V(0, 0, high/2 - .012); b.bars([p + up], [q + up], wide, .024, 'Steel', tone); b.bars([p - up], [q - up], wide, .024, 'Steel', tone*.9); b.bars([p], [q], .022, high - .05, 'Steel', tone*.95)


def top():
    """The upper lookout with a balcony on the left and on the right, where the parachutes once hung; the cage, the mast and its red lamp."""
    z, h = S.LOOKOUT, S.LOOK_HALF; floor(-h, h, -h, h, z + .12, tone=BROWN*.55, planks=.56, hole=(-1.65, 1.65, -.72, .72)); e = float(S.half(z)) - .05
    for s in (-1, 1): b.bars([(s*e, -h, z - .01)], [(s*e, h, z - .01)], .10, .15, 'Steel', STEEL*.7); b.bars([(-h, s*(h - .05), z - .01)], [(h, s*(h - .05), z - .01)], .09, .14, 'Steel', STEEL*.75); b.bars([(-h, s*.8, z - .02)], [(h, s*.8, z - .02)], .08, .12, 'Steel', STEEL*.7)
    for s in (-1, 1):
        floor(*sorted((s*(h + .01), s*3.52)), -.92, .92, z + .12, tone=BROWN*.55, planks=.5); [b.bars([(s*(h - .8), y, z - .02)], [(s*3.52, y, z - .02)], .09, .13, 'Steel', STEEL*.7) for y in (-.86, .86)]; [bar((s*3.4, y, z - .08), (s*float(S.half(z - 1.7)), y, z - 1.7), .045, n=5) for y in (-.86, .86)]
        Q = [(s*h, -h), (s*h, -.92), (s*3.52, -.92), (s*3.52, .92), (s*h, .92), (s*h, h)]; [fence(p, q, z + .12, 1.25, net=.085) for p, q in zip(Q[:-1], Q[1:])]; fence((-h, s*h), (h, s*h), z + .12, 1.25, net=.085)
    c = S.CAGE_HALF; T = S.CAGE; C = [(c, -c), (c, c), (-c, c), (-c, -c)]; L = [z + .1, 66.4, 68.1, T]
    for i, (x, y) in enumerate(C):
        u, v = C[(i + 1) % 4]; bar((x, y, z + .05), (x, y, T), .050, n=7); bar((x*1.02, y*1.02, 66.5), (x*2.35, y*2.35, z + .14), .045, n=6); [bar((x, y, k + .003*(i % 2)), (u, v, k + .003*(i % 2)), .030, n=5) for k in L[1:]]
        bar(((x + u)/2, (y + v)/2, T - .05), (x, y, 66.45), .032, n=5); bar(((x + u)/2, (y + v)/2, T - .05), (u, v, 66.45), .035, n=5); bar(((x + u)/2, (y + v)/2, 66.4), (x, y, z + .2), .028, n=5); bar(((x + u)/2, (y + v)/2, 66.4), (u, v, z + .2), .031, n=5)
        bar((x*.98, y*.98, T + .02), (x*.20, y*.20, S.RING), .040, n=6); q = V(x*1.05, y*1.05, T + .12); o = unit(V(x, y, .3)); bar(q - o*.04, q + o*.16, .10, 'Dark', (.05, .05, .05), n=9); bar(q + o*.155, q + o*.175, .085, 'Blue', (.42, .43, .43), n=9)
    b.box(-c - .12, c + .12, -c - .12, c + .12, T - .10, T + .02, 'Plate', BROWN*.6); many([(.42, -.45, k) for k in np.arange(z + .3, T, .32)], [(.42, -.05, k) for k in np.arange(z + .3, T, .32)], .014); [bar((.42, y, z + .1), (.42, y, T), .02, n=5) for y in (-.45, -.05)]
    bar((0, 0, T - .02), (0, 0, S.RING + .1), .125, n=12, tone=GREY*.95); bar((0, 0, S.RING - .10), (0, 0, S.RING + .06), .24, n=12, tone=STEEL*.7); bar((0, 0, S.RING), (0, 0, 73.55), .085, n=10, tone=GREY*1.05); bar((0, 0, 73.4), (0, 0, S.TIP - .30), .10, n=10, tone=GREY*1.1); bar((0, 0, S.TIP - .34), (0, 0, S.TIP - .24), .13, n=10, tone=GREY*.5); bar((0, 0, S.TIP - .25), (0, 0, S.TIP), .075, 'Red', (.42, .10, .07), n=10, step=.12)
    bar((-1.9, -2.2, z + .1), (-1.9, -2.2, z + 2.6), .022, 'Dark', (.05, .05, .05), n=5); bar((.35, -1.2, z + .1), (.35, -1.2, z + 1.9), .03, n=5)


def rock(P, tone, rough=.05, nu=6, nv=4, mat='Stone', edge=.018):
    """One stone with a hewn face. P: function (u, v, d) -> point with u, v from 0 to 1; its rim lies at depth 0, the face stands out."""
    u, v = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1), indexing='ij'); d = np.minimum(np.minimum(u, 1 - u)*4, np.minimum(v, 1 - v)*3).clip(0, 1)**.6*rough*(1 + r(-.45, .45, u.shape)) + edge*((u > 0) & (u < 1) & (v > 0) & (v < 1)); G = P(u, v, d)
    b.surface(G, mat, np.asarray(tone)*(1 + .10*(d/rough - .8))[..., None], P(.5, .5, 1.) - P(.5, .5, 0.))
    q = np.concatenate([G[:, 0], G[1:, -1], G[-2::-1, -1], G[0, -2:0:-1]]) if False else np.array([P(0, 0, 0), P(1, 0, 0), P(1, 1, 0), P(0, 1, 0)]); back = np.array([P(0, 0, -.05), P(1, 0, -.05), P(1, 1, -.05), P(0, 1, -.05)]); j = [1, 2, 3, 0]; Q = np.stack([q, q[j], back[j], back], 1); N = Q.mean(1) - (q.mean(0) + back.mean(0))/2; o = unit(P(.5, .5, 1.) - P(.5, .5, 0.)); N = unit(N - (N@o)[:, None]*o); b.quads(Q, N, mat, np.asarray(tone)*.8)


def stone_wall(a, o, x0, x1, d, rows, seed, rough, long=(.45, .80), holes=(), tone=OCHRE, cut=.0):
    """Rows of stones on one side. a, o: along and outwards; d: how far out the joints lie; rows: heights of the bed joints. Joints 6 mm, mortar behind them."""
    g = np.random.default_rng(seed); before = []; way = .0018*(int(round(np.degrees(np.arctan2(a[1], a[0]))/45)) % 4)          # the beds of two walls that meet differ by 2 mm
    for z0, z1 in zip(rows[:-1], rows[1:]):
        u = [x0]
        while x1 - u[-1] > long[1]*1.25:
            w = g.uniform(*long); w = min(w, x1 - u[-1] - long[0]*.8)
            if any(abs(u[-1] + w - q) < .10 for q in before): w += .13
            u.append(u[-1] + w)
        u = np.array(u + [x1]); before = u[1:-1]
        for lo, hi in holes and [h[:2] for h in holes if h[2] < z1 - .01 and h[3] > z0 + .01]:
            u = np.unique(np.concatenate([u[(u < lo - .15) | (u > hi + .15)], [lo, hi]]))
        for p, q in zip(u[:-1], u[1:]):
            c = (p + q)/2; H = [h for h in holes if h[0] < c < h[1] and h[2] < z1 - .01 and h[3] > z0 + .01]; lo, hi = z0, z1
            if H:
                if H[0][3] < z1 - .03: lo = H[0][3]
                elif H[0][2] > z0 + .03: hi = H[0][2]
                else: continue
            t = tone*g.lognormal(0, .13)*np.array([1, 1 + g.normal(0, .025), 1 + g.normal(0, .07)]); P = lambda s, v, k, p=p, q=q, lo=lo, hi=hi: a*(p + .004 + (q - p - .008)*np.asarray(s))[..., None] + o*(d + np.asarray(k))[..., None] + V(0, 0, 1)*(lo + .002 + way + (hi - lo - .008)*np.asarray(v))[..., None]
            rock(lambda s, v, k, P=P: P(*np.broadcast_arrays(np.asarray(s, float), np.asarray(v, float), np.asarray(k, float))), t, rough, *((7, 5) if rough > .02 else (3, 2)), edge=.012 if rough > .02 else .006)


def house():
    """The stone house the tower stands on: smooth rows between hewn corners, a crown, a high plinth, the door with its steps, flower stands at the two corners towards the sea."""
    H, d = S.HALF, .0; rows = np.linspace(S.WALL, 4.42, 9); b.box(-H + .03, H - .03, -H + .03, H - .03, S.Z0, 4.60, 'Stone', MORTAR); q = np.array([(-1, -1), (1, -1), (1, 1), (-1, 1)], float)
    door = (-1.23, -.12, S.FLOOR, 3.55)
    for i, (a, o) in enumerate(SIDES):
        hole = [door, (.75, 1.55, 2.55, 2.93)] if i == 1 else []
        stone_wall(a, o, -H + 1.006, H - 1.006, H, rows, 11 + i, .004, holes=hole); [stone_wall(a, o, *x, H + .055, rows, 21 + i*2 + k, .055, long=(.38, .62), tone=OCHRE*.93) for k, x in enumerate(((-H - .055, -H + 1.0), (H - 1.0, H + .055)))]
        for x in (-H + 1.0, H - 1.0): p = a*(x - np.sign(x)*.02) + o*(H + .02); b.bars([p + V(0, 0, S.WALL)], [p + V(0, 0, 4.42)], .05, .06, 'Stone', OCHRE*.75)
    ring.loft(np.stack([np.column_stack([q*h, np.full(4, z)]) for z, h in ((4.40, H - .02), (4.42, H + .07), (4.50, H + .08), (4.56, H + .11), (4.66, S.CROWN - .02), (4.67, S.CROWN), (S.HOUSE - .01, S.CROWN), (S.HOUSE, S.CROWN - .02))]), 'Stone', OCHRE*.98, size=2.4)
    for z0, z1, w in ((S.Z0, .78, .26), (.76, S.WALL + .015, .14)):                # plinth: two high smooth rows
        ring.loft(np.stack([np.column_stack([q*(H + e), np.full(4, z)]) for z, e in ((z0, w), (z1 - .03, w), (z1, w - .03))]), 'Stone', OCHRE*1.02, size=2.4)
        for i, (a, o) in enumerate(SIDES):
            if z1 > 0: [b.bars([a*x + o*(H + w + .0005) + V(0, 0, max(z0, 0) + .02)], [a*x + o*(H + w + .0005) + V(0, 0, z1 - .035)], .008, .004, 'Dark', (.10, .08, .055)) for x in np.arange(-H + .5 + .3*(z0 < 0), H, 1.12)]
    # door on the right side
    x, (y0, y1, z0, z1) = H, door; b.box(x - .10, x - .02, y0 - .02, y1 + .02, z0 - .02, z1 + .02, 'Plate', GREY*.92)
    for y, w in ((y0, .09), (y1, .09)): b.box(x - .06, x + .045, y - w/2, y + w/2, z0 - .01, z1 + .05, 'Stone', OCHRE*1.05)
    b.box(x - .06, x + .05, y0 - .10, y1 + .10, z1, z1 + .16, 'Stone', OCHRE*1.05); mid = (y0 + y1)/2
    for a, c in ((y0 + .05, mid - .005), (mid + .005, y1 - .05)):
        b.box(x - .03, x + .0, a, c, z0 + .03, z1 - .01, 'Plate', GREY); [b.box(x - .01, x + .012, a + .07, c - .07, u, v, 'Plate', GREY*1.06) for u, v in ((z0 + .14, z0 + .80), (z0 + .92, z1 - .14))]
    bar((x + .03, mid + .06, z0 + .98), (x + .03, mid + .06, z0 + 1.16), .012, 'Dark', (.05, .05, .05), n=5); b.box(x - .06, x - .02, .74, 1.56, 2.54, 2.94, 'Dark', (.03, .028, .025)); [b.box(x - .03, x + .012, y - .035, y + .035, 2.55, 2.93, 'Stone', OCHRE) for y in (.79, 1.02, 1.28, 1.51)]
    n = 8; h = S.FLOOR/n
    for k in range(n): z = S.FLOOR - k*h; b.box(H + .27, H + 1.05 + k*.30, -1.42, .10, S.Z0 if k == n - 1 else z - h - .02, z, 'Stone', OCHRE*r(.92, 1.04)) if k == n - 1 else b.box(H + .262 + .0015*k, H + 1.05 + k*.30, -1.42 + .006*k, .10 - .006*k, z - h - .02, z, 'Stone', OCHRE*r(.92, 1.04))
    b.box(H + .1, H + .28, -1.432, .112, S.WALL - .3, S.FLOOR + .003, 'Stone', OCHRE)
    [stand(s, t) for s in (1, -1) for t in (1, -1)]
    for i, (a, o) in enumerate(SIDES):                                               # white tubes of light and pale blocks on the crown, a low rail behind them
        for u, v in ((-2.9, -1.9), (.5, 1.5)): bar(a*u + o*(S.CROWN - .02) + V(0, 0, S.HOUSE + .045), a*v + o*(S.CROWN - .02) + V(0, 0, S.HOUSE + .03), .024, 'Line', (.50, .51, .50), n=6)
        for u in (-2.05, -.15, 1.7): p = a*u + o*(S.CROWN - .16) + V(0, 0, S.HOUSE); b.bars([p - V(0, 0, .02)], [p + V(0, 0, .13)], .24, .24, 'Stone', PALE*1.05)
        z = S.HOUSE + .26; bar(a*-2.55 + o*3. + V(0, 0, z), a*2.55 + o*3. + V(0, 0, z), .022, tone=GREY, n=5); many([a*u + o*3. + V(0, 0, S.HOUSE - .02) for u in (-2.5, -.9, .9, 2.5)], [a*u + o*3. + V(0, 0, z) for u in (-2.5, -.9, .9, 2.5)], .02, tone=GREY)
    b.box(.95, 1.55, -1.75, -1.35, S.HOUSE - .02, S.HOUSE + .85, 'Plate', PALE); b.box(-1.9, -1.2, 1.2, 1.7, S.HOUSE - .02, S.HOUSE + .62, 'Plate', PALE*.95); b.box(1.2, 1.75, .9, 1.5, S.HOUSE - .02, S.HOUSE + 1.7, 'Plate', PALE*.9)


def stand(s, t=1):
    """A flower stand laid round one corner (s: left or right, t: sea or avenue): hewn stone, a smooth lid, two dark pots with sago palms."""
    H = S.HALF; e = H + .27; f = H + .98; L = np.array([(s*1.75, -e + .1), (s*1.75, -f), (s*(f - .55), -f), (s*f, -(f - .55)), (s*f, -1.75), (s*(e - .1), -1.75), (s*(e - .1), -e + .1)]); L = L*[1, t]
    b.prism(L, S.Z0, 1.56, 'Stone', MORTAR); k = np.array([(s*1.69, -e + .107), (s*1.69, -f - .06), (s*(f - .52), -f - .06), (s*(f + .06), -(f - .52)), (s*(f + .06), -1.69), (s*(e - .107), -1.69), (s*(e - .107), -e + .107)]); k = k*[1, t]; b.prism(k, 1.55, 1.70, 'Stone', OCHRE*1.03, below=True)
    up = V(0, 0, 1); rows = [-.42, .0, .40, .80, 1.18, 1.552]
    for i, (p, q) in enumerate((((s*1.75, -f), (s*(f - .55), -f)), ((s*(f - .55), -f), (s*f, -(f - .55))), ((s*f, -(f - .55)), (s*f, -1.75)), ((s*1.75, -e), (s*1.75, -f)), ((s*f, -1.75), (s*e, -1.75)))):
        p, q = V(p[0], p[1]*t, 0), V(q[0], q[1]*t, 0); w = q - p; l = np.linalg.norm(w); a = w/l; o = V(a[1], -a[0], 0)*(1 if s > 0 else -1); o = -o if o@(((p + q)/2) - V(s*2.6, -2.6*t, 0)) < 0 else o
        stone_wall_at(p, a, o, l, rows, 60 + i + 10*(s > 0) + 20*(t < 0))
    for x, y in ((s*2.35, -(f - .33)), (s*(f - .33), -2.35)): pot(V(x, y*t, 1.70), 40 + s + int(x*3) + 50*(t < 0))


def stone_wall_at(p, a, o, l, rows, seed):
    g = np.random.default_rng(seed)
    for k, (z0, z1) in enumerate(zip(rows[:-1], rows[1:])):
        n = max(1, int(round(l/.62))); u = np.linspace(0, l, n + 1); u[1:-1] += g.uniform(-.09, .09, n - 1) + (.16 if k % 2 else -.0)*(n > 1)
        for c, e in zip(u[:-1], u[1:]):
            t = OCHRE*.95*g.lognormal(0, .12); P = lambda s, v, d, c=c, e=e, z0=z0, z1=z1: p + a*(c + .005 + (e - c - .010)*s)[..., None] + o*(.01 + d)[..., None] + V(0, 0, 1)*(z0 + .001 + .0018*(seed % 10) + (z1 - z0 - .010)*v)[..., None]
            rock(lambda s, v, d, P=P: P(*np.broadcast_arrays(np.asarray(s, float), np.asarray(v, float), np.asarray(d, float))), t, .045, 6, 4, edge=.010)


def pot(p, seed):
    """A dark round pot with a sago palm: arched leaves, each with narrow leaflets on both sides."""
    g = np.random.default_rng(seed); t = 2*pi*np.arange(20)/20; ringed = lambda rad, z: np.column_stack([p[0] + rad*np.cos(t), p[1] + rad*np.sin(t), np.full(20, p[2] + z)])
    ring.loft(np.stack([ringed(*k) for k in ((.17, -.02), (.19, .02), (.27, .20), (.30, .38), (.315, .39), (.315, .44), (.27, .44), (.26, .36), (.02, .37))]), 'Dark', (.035, .030, .028)); green = np.array([.045, .085, .025]); leaves = []; ring.loft(np.stack([ringed(*k) for k in ((.10, .34), (.13, .44), (.10, .56), (.02, .62))]), 'Dark', (.10, .075, .045))
    for i in range(30):
        a = 2*pi*i/30*7 + g.uniform(-.2, .2); el = 1.25 - 1.15*(i/30) + g.uniform(-.1, .1); l = g.uniform(.62, .80); s = np.linspace(0, 1, 15); h = V(np.cos(a), np.sin(a), 0); e = el - s*g.uniform(.9, 1.25); c = np.cumsum(np.column_stack([np.cos(e), np.sin(e)])*l/14, 0); Q = p + V(0, 0, .55) + h*c[:, :1] + V(0, 0, 1)*c[:, 1:]; side = np.cross(h, V(0, 0, 1)); tone = green*g.uniform(.7, 1.35)
        ring.pipe(Q[::2], .006, side, 'Dark', tone*1.3, n=3); d = np.gradient(Q, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]; w = .15*np.sin(np.pi*np.clip(s*.92 + .08, 0, 1))**.7
        j = np.arange(1.5, 13.9, .62); k = j.astype(int); f = (j - k)[:, None]; o = Q[k]*(1 - f) + Q[np.minimum(k + 1, 14)]*f; W = np.interp(j, np.arange(15), w)[:, None]
        for y in (-1, 1): leaves.append((o, o + side*y*W + d[k]*W*.55 - V(0, 0, .25)*W, np.tile(tone, (len(j), 1))))
    o, tip, tone = (np.concatenate(x) for x in zip(*leaves)); mid = o + (tip - o)*.4; b.bars(o, mid, .011, .003, 'Dark', tone); ring.tubes(mid, tip, .0055, 'Dark', tone*1.1, n=3, r2=.0012)


def build(): legs(); lattice(); core(); stair(); galleries(); clock(); top(); house()


def hull():
    """Plain closed bodies for cars: outline, low, high."""
    sq = lambda h: [(-h, -h), (h, -h), (h, h), (-h, h)]; H = S.HALF
    return [(sq(H + .26), S.Z0, S.HOUSE), ([(H + .2, -1.42), (H + 3.15, -1.42), (H + 3.15, .10), (H + .2, .10)], S.Z0, S.FLOOR*.6), *[([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], S.Z0, 1.7) for s in (-1, 1) for t in (-1, 1) for x0, x1, y0, y1 in (sorted((s*1.75, s*(H + .98))) + sorted((t*H, t*(H + .98))), sorted((s*H, s*(H + .98))) + sorted((t*1.75, t*(H + .1))))],
            (sq(2.9), S.HOUSE - .1, 26.), (sq(2.3), 25.9, 43.6), (sq(S.CLOCK + .06), 43.5, S.DECKS[1][1]), ([(-.55, -5.05), (1.10, -5.05), (1.10, -2.4), (-.55, -2.4)], 26., 27.35), ([(-1.3, 1.9), (2.35, 1.9), (2.35, 3.5), (-1.3, 3.5)], 40.8, 42.), ([(-3.52, -.92), (3.52, -.92), (3.52, .92), (-3.52, .92)], 63.6, S.LOOK_RAIL), (sq(1.8), 49.2, 63.7), (sq(S.LOOK_HALF), 63.6, S.LOOK_RAIL), (sq(.75), 65., S.TIP)]
