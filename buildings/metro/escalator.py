"""The slanting tunnel with three escalators, 30 degrees, for all deep stations. x runs up the slope, y = 0 is the middle one, z = 0 the floor at the foot of each piece.

EscalatorFoot, then EscalatorMiddle as often as the depth asks (2.5 m up each), then EscalatorHead. The steps are not in them: EscalatorStep goes along the path in pieces.json (`path`), one every 40.5 cm."""
import numpy as np
from math import cos, sin, tan, tau, pi, sqrt, radians
from core import Part, lin, turn, shapes
from nizami import reveal

A30, SPACE, HALFSTEP, RAILTOP, SHELF, WALL = radians(30), 2.06, .5, .97, .93, 3.30
PITCH, VAULT = .405, 2.80                    # from step to step along the path; height of the vault over the shelf
LANES, OPEN = (-1, 0, 1), False              # places of the lanes, in SPACE; OPEN: no vault, for a pit in the floor of a hall. Both are changed by `other`
BEND = 2.5                                   # radius of the path where it turns
ALU, SLAT, LATH, RUBBER, PANEL, DECK = 'c3c6c8', 'eeede9', 'f8f8f6', '1f1f20', '8e908f', 'b2b3b0'


def foot_line(x, x0=3.0):
    """Height of the steps over x: level, a bend, thirty degrees."""
    x = np.asarray(x, float); a = np.clip(x - x0, 0, BEND*sin(A30)); return BEND - np.sqrt(BEND**2 - a**2) + np.maximum(x - x0 - BEND*sin(A30), 0)*tan(A30)


FOOT, HEAD, COMB = 5.0, 4.4, 2.35
RISE_FOOT, RISE_HEAD = float(foot_line(FOOT)), float(foot_line(HEAD))
MIDDLE = 5*cos(A30)
head_line = lambda x: RISE_HEAD - foot_line(HEAD - np.asarray(x, float))
bend = lambda x0, L: np.unique(np.round(np.r_[0, COMB - .2, x0 - .3, np.linspace(x0, x0 + BEND*sin(A30), 9), L], 5))


class other:
    """with other(SPACE=1.55, LANES=(-1.5, -.5, .5, 1.5)): ... the same makers give another escalator."""
    def __init__(s, **k): s.k = k
    def __enter__(s): s.old = {k: globals()[k] for k in s.k}; globals().update(s.k)
    def __exit__(s, *e): globals().update(s.old)


def between(w): return [(a*SPACE + w, b*SPACE - w) for a, b in zip(LANES[:-1], LANES[1:])]
def fields(w): return [(-WALL, LANES[0]*SPACE - w), *between(w), (LANES[-1]*SPACE + w, WALL)]


def loft(p, mat, Z, X, prof, tint, sg=1, uvk=1.):
    """Draws a line of (y, height over the steps) along the slope. The visible side lies to the left of the line when one looks up the slope (sg = -1: to the right)."""
    X = np.asarray(X, float); run = np.r_[0, np.cumsum(np.hypot(np.diff(X), np.diff(Z(X))))]; T = shapes.TILE[mat]; q = 0.
    for (a, b), (c, d) in zip(prof[:-1], prof[1:]):
        w = np.hypot(c - a, d - b); f = lambda x, t: np.stack([x, a + (c - a)*t, Z(x) + b + (d - b)*t], -1); p.sheet(mat, f, *np.meshgrid(X, [0, 1.]), (0, -(d - b)*sg, (c - a)*sg, 0), tint, lambda x, t, q=q, w=w: np.stack([np.interp(x, X, run)/T*uvk, (q + w*t)/T*uvk], 2)); q += w


def balustrades(p, Z, X, lamps=()):
    """Skirts, panels, handrails and the decks between them. lamps: x of the lit panels in the decks."""
    for k in LANES:
        for s in (-1, 1):
            c = k*SPACE; y = lambda q: c + s*q
            loft(p, 'Metal', Z, X, [(y(.505), -.45), (y(.505), .09), (y(.55), .13)], '9b9da0', s); loft(p, 'Paint', Z, X, [(y(.55), .13), (y(.55), .86)], PANEL, s); loft(p, 'Metal', Z, X, [(y(.55), .86), (y(.535), .90), (y(.655), .90)], ALU, s)
            loft(p, 'Paint', Z, X, [(y(.560), .90), (y(.548), .925), (y(.560), .955), (y(.585), RAILTOP), (y(.625), RAILTOP), (y(.650), .955), (y(.662), .925), (y(.650), .90)], RUBBER, s)
            loft(p, 'Metal', Z, X, [(y(.655), .90), (y(.675), SHELF)], ALU, s)
    for a, b in between(.675):
        if b - a > .5: decks(p, Z, X, a, b, lamps)
        else: loft(p, 'Paint', Z, X, [(a, SHELF), (b, SHELF)], DECK)
    for s in (-1, 1): q = sorted((s*(LANES[-1]*SPACE + .675), s*WALL)); loft(p, 'Paint', Z, X, [(q[0], SHELF), (q[1], SHELF)], DECK)
    loft(p, 'Concrete', Z, X, [(-WALL, -.45), (WALL, -.45)], '1c1b1a')


def decks(p, Z, X, y0, y1, lamps):
    """One deck between two handrails, with holes where the lamps lie."""
    m, w, l = (y0 + y1)/2, .17, .52; cuts = sorted(q for x in lamps for q in (x - l, x + l)); X = np.unique(np.round(np.r_[X, cuts], 5)); inside = lambda x: any(abs(x - q) < l for q in lamps)
    loft(p, 'Paint', Z, X, [(y0, SHELF), (m - w, SHELF)], DECK); loft(p, 'Paint', Z, X, [(m + w, SHELF), (y1, SHELF)], DECK)
    for a, b in zip(X[:-1], X[1:]):
        on = inside((a + b)/2); loft(p, 'Lamp' if on else 'Paint', Z, [a, b], [(m - w, SHELF), (m + w, SHELF)], 'ffffff' if on else DECK)
    for x in lamps:
        for s in (-1, 1): loft(p, 'Metal', Z, [x - l, x + l], [(m + s*w - .008, SHELF + .004), (m + s*w + .008, SHELF + .004)], 'e2e4e6')
        n = np.array([-(Z(x + .01) - Z(x - .01))/.02, 0, 1.]); n = n/np.linalg.norm(n); t = np.array([n[2], 0, -n[0]]); p.light((x, m, float(Z(x)) + SHELF + .02), (1.0, .30), 3600, 3900, look=n.round(4).tolist(), along=t.round(4).tolist())


def vault(p, Z, X, ribs, n=36):
    """White slats lengthwise with dark joints, white laths across."""
    if OPEN: return
    P = lambda x, q, o=0.: np.stack([x, (WALL - o)*np.cos(q), Z(x) + SHELF + (VAULT - o)*np.sin(q)], -1); run = np.r_[0, np.cumsum(np.hypot(np.diff(X), np.diff(Z(X))))]; g = .0010; e = np.linspace(0, pi, n + 1); toward = lambda q: (0, -cos(q), -sin(q), 0); r = p.r
    for i in range(n):
        uv = lambda x, q: np.stack([np.interp(x, X, run), q*3], 2); m = (e[i] + e[i + 1])/2; p.sheet('Paint', P, *np.meshgrid(X, [e[i] + g, m, e[i + 1] - g]), toward(m), lin(SLAT)*r.uniform(.95, 1.03), uv)
        a, b = e[i] - g if i else e[i], e[i] + g; p.sheet('Paint', P, *np.meshgrid(X, [a, b]), toward(m), '8b8c8b', uv)
    p.sheet('Paint', P, *np.meshgrid(X, [e[-1] - g, e[-1]]), toward(pi), '8b8c8b', lambda x, q: np.stack([x, q], 2)); q = np.linspace(0, pi, 31); w = .035
    for x in ribs:
        a, b = np.full(31, x - w), np.full(31, x + w)
        for U, V, t in ((P(a, q, .03), P(b, q, .03), (x, 0, float(Z(x)) + 1)), (P(a, q), P(a, q, .03), (x - 1, 0, float(Z(x)) + 1)), (P(b, q), P(b, q, .03), (x + 1, 0, float(Z(x)) + 1))): reveal(p, 'Paint', np.stack([U, V]), t, LATH)


def collar(p, x, s, tint='f1e9de'):
    """A wall across the end of the tunnel, larger than any hall behind it. s: the way it looks, -1 down, 1 up."""
    if OPEN: return
    z0 = float(RISE_HEAD) if s > 0 else 0.; q = np.linspace(pi, 0, 31); arch = [(WALL*cos(t), z0 + SHELF + VAULT*sin(t)) for t in q]; W, top, T = 4.4, z0 + 5.2, 2.4
    quads = [[a, b, (b[0], top), (a[0], top)] for a, b in zip(arch[:-1], arch[1:])] + [[(u, z0 - .02), (v, z0 - .02), (v, z0 + SHELF), (u, z0 + SHELF)] for u, v in ((-W, -WALL), (WALL, W))] + [[(u, z0 + SHELF), (v, z0 + SHELF), (v, top), (u, top)] for u, v in ((-W, -WALL), (WALL, W))]
    for c in quads: p.oriented('Marble' if s > 0 else 'Paint', [(x, *k) for k in c], [(s, 0, 0)]*4, [(k[0]/T, k[1]/T) for k in c], [(0, 1, 2), (0, 2, 3)], tint if s > 0 else SLAT)
    if s < 0:
        for y in np.arange(-W + .2, W, .2):          # upright slats
            if abs(y) < WALL + .02: b = z0 + SHELF + VAULT*sqrt(1 - min(abs(y)/WALL, 1)**2) + .02
            else: b = z0
            p.oriented('Paint', [(x - .001, y - .0025, b), (x - .001, y + .0025, b), (x - .001, y + .0025, top), (x - .001, y - .0025, top)], [(-1, 0, 0)]*4, [(0, 0)]*4, [(0, 1, 2), (0, 2, 3)], '8b8c8b')
    for i in range(30):          # a pale lath round the opening
        a, b = np.array(arch[i]), np.array(arch[i + 1]); u = lambda k, o: (k[0]*(1 + o/WALL), z0 + SHELF + (k[1] - z0 - SHELF)*(1 + o/VAULT)); c = [u(a, 0), u(b, 0), u(b, .10), u(a, .10)]; p.oriented('Paint', [(x + s*.02, *k) for k in c], [(s, 0, 0)]*4, c, [(0, 1, 2), (0, 2, 3)], LATH)
        for o, sg in ((0, -1), (.10, 1)): m = np.array(u((a + b)/2, 0)) - [0, z0 + SHELF]; m = m/np.linalg.norm(m)*sg; p.oriented('Paint', [(x, *u(a, o)), (x, *u(b, o)), (x + s*.02, *u(b, o)), (x + s*.02, *u(a, o))], [(0, *m)]*4, [(0, 0), (1, 0), (1, .1), (0, .1)], [(0, 1, 2), (0, 2, 3)], LATH)


def ends(p, x, s, z0):
    """Where the balustrades begin: round noses with the handrail running back, plates over the ends of the decks, landing with its comb. s: the way out."""
    for k in LANES:
        for sd in (-1, 1):
            y = k*SPACE + sd*.605; R = .34; zc = z0 + .955 - R; t = np.linspace(pi/2, -pi/2, 13); C = [(x + s*R*cos(q)*.95, zc + R*sin(q)) for q in t]
            q = sorted((y - .05, y + .05)); O = [(x, zc + R - .035)] + [(x + s*(R - .019)*cos(a)*.95, zc + (R - .019)*sin(a)) for a in t[1:-1]] + [(x, zc - R + .035)]; O = O if s < 0 else O[::-1]
            p.prism('Metal', O[::-1] if s < 0 else O[::-1], q[0], q[1], 'y', ALU, (True, True), True, closed=False)
            O = [(k*SPACE + sd*a, z0 + b) for a, b in ((.560, .90), (.548, .925), (.560, .955), (.585, RAILTOP), (.625, RAILTOP), (.650, .955), (.662, .925), (.650, .90))]; p.poly('Paint', [(x, *q) for q in (O if (sd > 0) == (s < 0) else O[::-1])], None, RUBBER)          # the cut of the straight handrail
            for i in range(12):          # the handrail round the nose
                (x0, w0), (x1, w1) = C[i], C[i + 1]
                for u, v, f in (((-.057, 0), (-.045, .015), 1), ((-.045, .015), (.045, .015), 1), ((.045, .015), (.057, 0), 1), ((.057, 0), (-.057, 0), -1)):          # the last one shuts it at the back
                    n0, n1 = np.array([s*cos(t[i]), sin(t[i])]), np.array([s*cos(t[i + 1]), sin(t[i + 1])]); Q = lambda c, n, h: (c[0] + n[0]*(h[1] - .02), y + h[0], c[1] + n[1]*(h[1] - .02)); P = [Q(C[i], n0, u), Q(C[i], n0, v), Q(C[i + 1], n1, v), Q(C[i + 1], n1, u)]; nn = [np.array([f*n0[0], (u[0] + v[0])*6, f*n0[1]])]*2 + [np.array([f*n1[0], (u[0] + v[0])*6, f*n1[1]])]*2; p.oriented('Paint', P, [m/np.linalg.norm(m) for m in nn], [(0, 0), (.1, 0), (.1, .1), (0, .1)], [(0, 1, 2), (0, 2, 3)][::f], RUBBER)
    # plates that close the ends
    for a, b in fields(.505):
        q = sorted((x + s*.004, x - s*.02)); p.box('Paint', (q[0], a - .005, z0 - .02), (q[1], b + .005, z0 + SHELF + .002), 'a9aeb1', skip='z'); q = sorted((x + s*.004, x + s*.022))
        if b - a > .40: p.box('Metal', (q[0], a + .17, z0 + .12), (q[1], b - .17, z0 + .78), 'bfc4c6', skip='X' if s < 0 else 'x')
    q = sorted((x - s*.0, x + s*.75))
    for k in LANES:          # ribbed plate, comb with yellow teeth
        c = k*SPACE; p.box('Metal', (q[0], c - .62, z0), (q[1], c + .62, z0 + .006), '8f9295', skip='z'); [p.box('Metal', (q[0] + .02, c - .60 + .06*i, z0 + .006), (q[1] - .02, c - .582 + .06*i, z0 + .009), 'a9acae', skip='z') for i in range(20)]
        u = sorted((x, x - s*.20)); p.box('Metal', (u[0], c - .505, z0 - .03), (u[1], c + .505, z0 + .006), '9a9da0', skip='z'); u = sorted((x - s*.20, x - s*.235)); [p.box('Paint', (u[0], c - .49 + .049*i, z0 - .02), (u[1], c - .49 + .049*i + .028, z0 + .005), 'd9b520', skip='z') for i in range(20)]


def path(Z, a, b, n):
    x = np.linspace(a, b, n); return [[round(float(q), 4), round(float(Z(q)), 4)] for q in x]


def knots(Z, a, b, off=.03):
    """Places from a to b between which the straight line stays within `off` of the path."""
    x = np.linspace(a, b, 60); z = np.array([float(Z(q)) for q in x]); d = np.abs(z - z[0] - (z[-1] - z[0])*(x - a)/(b - a)); i = int(d.argmax()); return [float(a), float(b)] if d[i] < off else knots(Z, a, float(x[i]), off)[:-1] + knots(Z, float(x[i]), b, off)


def slope(p, X, Z):
    """What one walks on and bumps into, in short boxes that follow the slope."""
    Q = knots(Z, X[0], X[-1])
    for k in LANES: [p.ramp((a, k*SPACE, float(Z(a))), (b, k*SPACE, float(Z(b))), 1.0) for a, b in zip(Q[:-1], Q[1:])]
    for a, b in zip(X[:-1], X[1:]):
        for y0, y1 in fields(.55): p.hits_box((a, y0, float(Z(a)) - .4), (b, y1, float(Z(b)) + .97))


def foot(name='EscalatorFoot', what=''):
    p = Part(name, what or 'Lower end of the slanting tunnel: landing with combs, noses of the balustrades, first bend. Its front wall at x = 0 is larger than the hall', seed=21, limit=30000); p.length = FOOT; L = 2.15; X = bend(3.0, FOOT); X = X[X > .01]; Xb = np.r_[L, X[X > L]]
    balustrades(p, foot_line, Xb, (3.1,)); vault(p, foot_line, np.r_[0, X], (1.2, 3.6)); collar(p, 0., -1); ends(p, L, -1, 0.); p.tiles('Granite', np.linspace(0, L, 5), np.linspace(-WALL, WALL, 12), 0., lambda i, j: lin('9a9690')*p.r.uniform(.85, 1.1))
    for s in (-1, 1): p.poly('Marble', [(0, s*WALL, 0), (L, s*WALL, 0), (L, s*WALL, SHELF), (0, s*WALL, SHELF)][::1 if s > 0 else -1], None, 'e2e2e0')
    slope(p, [3.0, 3.6, FOOT], foot_line); p.hits_box((0, -WALL, -.3), (3., WALL, 0)); [p.hits_box((L, a, 0), (3., b, .97)) for a, b in (fields(.5)[k] for k in ((3, 0, 2, 1) if len(LANES) == 3 else range(len(LANES) + 1)))]; p.more.update(rise=round(RISE_FOOT, 4), path=path(foot_line, L + .1, FOOT, 15), lanes=[k*SPACE + 0. for k in LANES]); return p


def middle(name='EscalatorMiddle', what=''):
    p = Part(name, what or 'Five metres of the slope, 2.5 m up: balustrades, decks with a lit panel each, vault of white slats', seed=22, limit=8000); p.length = round(MIDDLE, 4); Z = lambda x: np.asarray(x, float)*tan(A30); X = np.array([0, MIDDLE]); balustrades(p, Z, X, (MIDDLE*.5,)); vault(p, Z, X, (MIDDLE*.25, MIDDLE*.75)); slope(p, np.linspace(0, MIDDLE, 5), Z); p.ramps = [r for r in p.ramps]; p.more.update(rise=2.5, path=path(Z, 0, MIDDLE, 2), lanes=[k*SPACE + 0. for k in LANES]); return p


def head(name='EscalatorHead', what=''):
    p = Part(name, what or 'Upper end of the slanting tunnel: the bend, combs, landing. z = 0 is where the slope arrives; the floor above lies `rise` higher', seed=23, limit=30000); p.length = HEAD; L = HEAD - 2.15; X = HEAD - bend(3.0, HEAD)[::-1]; X = np.abs(X); Xb = np.r_[X[X < L], L]; z = RISE_HEAD
    balustrades(p, head_line, Xb, (.95,)); vault(p, head_line, np.r_[X[X < HEAD - .01], HEAD], (.8, 3.2)); collar(p, HEAD, 1); ends(p, L, 1, z); p.tiles('Granite', np.linspace(L, HEAD, 5), np.linspace(-WALL, WALL, 12), z, lambda i, j: lin('8f8a84')*p.r.uniform(.85, 1.1))
    for s in (() if OPEN else (-1, 1)): p.poly('Marble', [(L, s*WALL, z), (HEAD, s*WALL, z), (HEAD, s*WALL, z + SHELF), (L, s*WALL, z + SHELF)][::1 if s > 0 else -1], None, 'e2e2e0')
    slope(p, [0, .7, HEAD - 3.0], head_line); p.hits_box((HEAD - 3., -WALL, z - .3), (HEAD, WALL, z)); [p.hits_box((HEAD - 3., a, z), (L, b, z + .97)) for a, b in fields(.5)]; p.more.update(rise=round(RISE_HEAD, 4), path=path(head_line, 0, L - .1, 15), lanes=[k*SPACE + 0. for k in LANES]); return p


def step():
    """One step: x = 0 is its lower edge, the tread runs 40 cm up the way, z = 0 the top of the tread."""
    p = Part('EscalatorStep', 'One step of an escalator: grooved tread, bent riser, yellow edge. The pivot is the middle of its lower edge', seed=24, limit=3000); n = 56; w = .99/n; q = []
    for i in range(n): y = -.495 + i*w; q += [(y, -.010), (y + w*.12, -.010), (y + w*.20, 0), (y + w*.80, 0), (y + w*.88, -.010)]
    q += [(.495, -.010)]
    for (a, za), (b, zb) in zip(q[:-1], q[1:]): t = '8f9193' if za == zb == 0 else '6c6d6e'; p.sheet('Paint', lambda x, k: np.stack([x, a + (b - a)*k, za + (zb - za)*k], -1), *np.meshgrid([.0, .405], [0, 1.]), (0, za - zb, b - a, 0), t); p.sheet('Paint', lambda s, k: np.stack([.012*np.sin(s*pi) + s*.055 + (za + (zb - za)*k)*-.6, a + (b - a)*k, -s*.225], -1), *np.meshgrid([0, .35, .7, 1.], [0, 1.]), (-1, 0, 0, 0), '808285' if za == zb == 0 else '3c3d40')
    for i in range(0, n, 1): y = -.495 + i*w; p.box('Paint', (-.004, y + w*.18, -.012), (.026, y + w*.82, .0012), 'd6ae1c', skip='Xz')
    for s in (-1, 1): p.box('Paint', (.0, s*.49 - .006, -.012), (.40, s*.49 + .006, .0015), 'cfa81f', skip='z')
    p.poly('Metal', [(.405, -.495, 0), (.405, .495, 0), (.405, .495, -.2), (.405, -.495, -.2)], None, '2a2b2d'); return p


def handrail():
    p = Part('Handrail', 'One metre of handrail by itself, for a game that lets it run: black rubber, 11 cm wide', seed=25, limit=200); p.length = 1.; loft(p, 'Paint', lambda x: np.zeros_like(np.asarray(x, float)), [0, 1.], [(-.045, .0), (-.057, .025), (-.045, .055), (-.02, .07), (.02, .07), (.045, .055), (.057, .025), (.045, .0), (-.045, .0)], RUBBER, 1); return p


def torch():
    """The older lamp on the decks, as other stations still have it."""
    p = Part('EscalatorTorch', 'Standing lamp for the deck between two escalators: glass cylinder in a bronze foot and crown', seed=26, limit=1500); p.lathe('Metal', [(.12, 0), (.12, .03), (.07, .06), (.055, .16), (.085, .20), (.085, .24), (.0, .24)], 14, '6b5a42'); p.lathe('Lamp', [(.0, .24), (.072, .24), (.072, .78), (.0, .78)], 14); p.lathe('Metal', [(.0, .78), (.085, .78), (.105, .84), (.075, .86), (.0, .87)], 14, '6b5a42')
    for i in range(6): a = i/6*tau; p.box('Metal', (.078*cos(a) - .006, .078*sin(a) - .006, .24), (.078*cos(a) + .006, .078*sin(a) + .006, .78), '6b5a42', skip='zZ')
    p.light((0, 0, .90), (.14, .14), 900, 3000, look=[0., 0., 1.]); p.hits_box((-.1, -.1, 0), (.1, .1, .87)); return p


PIECES = {'EscalatorFoot': foot, 'EscalatorMiddle': middle, 'EscalatorHead': head, 'EscalatorStep': step, 'Handrail': handrail, 'EscalatorTorch': torch}
