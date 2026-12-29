"""The World Business Center on Səməd Vurğun street, Baku: a cream stone tower whose walls swell out like a wave on every floor, a round balcony at each corner, a round glass storey with a pale green dome on the roof.
x runs along the front (to the park), y to the back, z from the pavement of the street. Sizes from five street photographs solved together (SOURCES.md)."""
import numpy as np
from math import pi, tau, sin, cos
import mason, bodies as b, stately as t
from faced import lin, Side

FOOT = -3.2
W, D = 27.97, 26.21                                          # the wall: width, depth
X, Y = W/2, D/2
H, TOP, N = 3.16, 68.7, 19                                   # one floor, the highest line, how many lines
LINE = [TOP - k*H for k in range(N)]                         # the under side of the stone band of each floor
BAND, R, SWELL = 1.5, .85, 2.                                # height of the band, round corner of the wall, how far the wave comes out
PX, PZ = X + 3.9, 8.4                                        # the glass shop at the street: its front and its height
STONE, BANDT, LIP, ROUND, SHADE = lin('c9bba4'), lin('cfc2ad'), lin('b1a38e'), lin('d2c8b8'), lin('a59884')
FRAME, IRON, ROOF, DARK = lin('8c8072'), lin('6d675e'), lin('8d8a83'), np.array([.022, .024, .027])
VIOLET, RUST, GREEN, RIB, MILK, AC = lin('6f5058'), lin('a98a78'), lin('a9c6c1'), lin('d5dcd8'), lin('d9dad4'), lin('c9cbc8')
BROWN, AWN = lin('4a332a'), lin('d3cdbf')
GLASS = np.array([(.230, .215, .185), (.150, .145, .130), (.300, .275, .235), (.105, .105, .100)]); SKY = np.array([(.30, .36, .37), (.24, .30, .32), (.38, .43, .43)]); SHOP = np.array([(.050, .045, .042), (.085, .080, .075), (.035, .033, .032)])
rnd = np.random.default_rng(383798228); t.STONE = STONE; t.dice = rnd


# ---- the line of the wall
def wave(s):
    q = np.clip((8.3 - abs(s))/5.2, 0, 1); return SWELL*q*q*(3 - 2*q) + (.12*(1 - (s/3.1)**2) if abs(s) < 3.1 else 0.)

class Face:
    """One side of the tower. s: metres from its middle, to the right seen from outside."""
    def __init__(f, a, c, holes, deep=None, swell=1.): f.w = Side(a, c); f.h = f.w.L/2; f.holes = holes; f.deep = deep; f.swell = swell
    def o(f, s): return f.swell*wave(s)
    def at(f, s, o=0.): return f.w.at(f.h + s, f.o(s) + o)
    def run(f, s0, s1): return [s0] + [s for s in (() if f.swell == 0 else (-8.3, -7.3, -6.4, -5.5, -4.6, -3.8, -3.1, -1.5, 0., 1.5, 3.1, 3.8, 4.6, 5.5, 6.4, 7.3, 8.3)) if s0 + .05 < s < s1 - .05] + [s1]

NARROW = [(-8.8, .85), (-5.3, 1.75), (4.8, .95), (8.65, .75)]; WIDE = [(-9.8, 1.4), (-5.9, .8), (4.65, 2.0), (8.3, 1.35)]
A = 2.95                                                     # half the loggia
FACES = [Face((-X, -Y), (X, -Y), NARROW, A), Face((X, -Y), (X, Y), NARROW, A), Face((X, Y), (-X, Y), [(-9.8, 1.4), (-5.3, 1.9), (-1.9, 1.4), (10.4, 1.35)], None, 0.), Face((-X, Y), (-X, -Y), WIDE, A)]
DOOR = 1.5                                                   # the door on a corner balcony

def corner(f, g, o=0.):
    """The round corner between face f and the next one."""
    p = f.w.at(2*f.h, 0.); c = p - f.w.n*R - f.w.d*R; return [c + (R + o)*(f.w.n*cos(a) + f.w.d*sin(a)) for a in np.linspace(0, pi/2, 5)[1:-1]]

def plan(o=0.):
    L = []
    for i, f in enumerate(FACES): L += [f.at(s, o) for s in f.run(-f.h + R, f.h - R)] + corner(f, None, o)
    return np.array(L)


# ---- small parts
def pane(p, q, z0, z1, n, tone, mat='Glazing'): b.quads(np.array([[(*p, z0), (*q, z0), (*q, z1), (*p, z1)]]), np.array([[*n, 0.]]), mat, tone)

def window(f, m, w, z0, z1, o=-.24):
    p, q = f.at(m - w/2, o), f.at(m + w/2, o); d = q - p; n = np.array([d[1], -d[0]]); n /= np.linalg.norm(n); pane(p, q, z0, z1, n, GLASS[rnd.integers(4)]); r = lambda u, z: (*(p + d*u + n*.03), z); e = .035/w
    P, Q = [r(e, z0), r(1 - e, z0), r(0, z1 - .04)], [r(e, z1), r(1 - e, z1), r(1, z1 - .04)]
    if w > 1.2: P.append(r(.5, z0)); Q.append(r(.5, z1))
    b.bars(P, Q, .07, .07, 'HeroPaint', FRAME)

def loggia(f, z, k):
    """The open room in the middle of a wave; z: the top of the band under it."""
    z1 = z + H - BAND; back = -1.75; s = np.array([-A, A]); w = f.w; u0, u1 = f.h - A, f.h + A; o = SWELL + back
    w.box(u0 - .05, u1 + .05, o - .2, o, z - .02, z1 + .02, 'HeroStone', SHADE)
    w.box([u0 - .3, u1], [u0, u1 + .3], o - .02, SWELL - .47, z - .015, z1 + .015, 'HeroStone', SHADE)
    for a, c in ((-2.5, -1.2), (.2, 2.4)): pane(w.at(f.h + a, o + .02), w.at(f.h + c, o + .02), z, z1 - .12, w.n, GLASS[3]); 
    b.bars([(*w.at(f.h + a, o + .04), z) for a in (-2.5, -1.2, .2, 1.3, 2.4)], [(*w.at(f.h + a, o + .04), z1 - .12) for a in (-2.5, -1.2, .2, 1.3, 2.4)], .07, .07, 'HeroPaint', FRAME)
    g = [-A, -1.5, 0., 1.5, A]; p = [np.array(f.at(q, -.16)) for q in g]
    for h, r in ((.72, .06), (.12, .035)): b.bars([(*q, z + h) for q in p[:-1]], [(*q, z + h) for q in p[1:]], r, r, 'HeroPaint', IRON)
    q = [f.at(v, -.16) for v in np.arange(-A + .3, A - .1, .33)]; b.bars([(*v, z) for v in q], [(*v, z + .72) for v in q], .03, .03, 'HeroPaint', IRON)
    if rnd.random() < .6: a = f.h + rnd.choice([-2.2, 1.5, 2.0]); w.box(a - .4, a + .4, o + .5, o + .8, z1 - .75, z1 - .15, 'HeroPaint', AC)

ARC = [(-.6, 1.75), (-1.25, 1.2), (-1.5, .4), (-1.5, -.6), (-1.3, -1.3), (-.8, -1.85), (0., -2.15), (3.7, -2.15), (4.1, -1.98), (4.2, -1.6)]
def balcony(sx, sy, z, leg=1.5, swap=False):
    """The round balcony at a corner: (from the corner inwards along one wall, inwards along the other). leg: how far it comes round the corner. swap: its long side lies along y."""
    e = 3. if leg > 2 else 1.9; L = [(.3, e)] + [(x*leg/1.5 if x < 0 else x, y*e/1.9 if y > 0 else y) for x, y in ARC] if leg else [(.02, -.05), (.02, -1.0), (.3, -1.7), (.85, -2.1), (1.4, -2.15)] + ARC[7:]
    if swap: L = L[:-3] + [(2.4, -2.15), (3.3, -1.92), (3.9, -1.35), (4.2, -.6)]
    L = np.array(L); L = np.concatenate([L[:1], np.stack([.75*L[:-1] + .25*L[1:], .25*L[:-1] + .75*L[1:]], 1).reshape(-1, 2), L[-1:]])          # the corners cut once more: rounder
    out = np.concatenate([L, [(4.2, .25)]]); to = lambda P: [(sx*(X - p[1]), sy*(Y - p[0])) if swap else (sx*(X - p[0]), sy*(Y - p[1])) for p in P]
    d = np.gradient(out, axis=0); n = np.stack([d[:, 1], -d[:, 0]], 1); n /= np.linalg.norm(n, axis=1)[:, None]; n = -n if n[len(L)//2]@(out[len(L)//2] - np.array([1.5, 1.])) < 0 else n
    ins = [(.6, .25)] if not leg else [(.45, .25), (.45, e)]
    b.prism(to(list(out) + ins), z - .02, z + .2, 'HeroStone', ROUND*.9, below=True)
    b.prism(to(list(out - n*.02) + list((out - n*.17)[::-1])), z + .1, z + 1.12, 'HeroStone', ROUND, below=True)
    b.prism(to(list(out + n*.05) + list((out - n*.1)[::-1])), z - .06, z + .07, 'HeroStone', LIP, below=True)
    q = np.array(to(out - n*.09)); b.bars([(*p, z + 1.25) for p in q[1:-2:2]], [(*p, z + 1.25) for p in q[3::2]], .045, .045, 'HeroPaint', IRON)
    if leg == 1.5: x = sorted((sx*(X + .1), sx*(X + .65))); y = sorted((sy*(Y - .2), sy*(Y - .8))); b.box(*x, *y, z - .72, z - .05, 'HeroPaint', AC*.55)


# ---- the parts of the house
def floors():
    P, Q = plan(), plan(.11)
    for k, z in enumerate(LINE):
        b.prism(P, z + .02, z + BAND + (.1 if k == 0 else 0), 'HeroStone', BANDT, top=('HeroRoof', ROOF) if k == 0 else None, below=True); b.prism(Q, z, z + .17, 'HeroStone', LIP, below=True)
        if k == 0: continue
        z0, z1 = z + BAND, z + H; cut = []
        for i, f in enumerate(FACES):
            hs = list(f.holes) + ([(-f.h + 2.6, DOOR), (f.h - 2.6, DOOR)] if i in (0, 2) else []); hs = [h for h in hs if not (i == 2 and h[0] == 10.4)] if i == 2 else hs
            for m, w in hs: cut.append((i, m - w/2, m + w/2)); window(f, m, w, z0 - .01, z1 + .01)
            if f.deep: cut.append((i, -A, A)); loggia(f, z0, k)
        cut.sort()
        for j, (i, _, s0) in enumerate(cut):
            i1, s1, _ = cut[(j + 1) % len(cut)]; o = lambda e: ([FACES[i].at(s, e) for s in FACES[i].run(s0, s1)] if i == i1 else [FACES[i].at(s, e) for s in FACES[i].run(s0, FACES[i].h - R)] + corner(FACES[i], None, e) + [FACES[i1].at(s, e) for s in FACES[i1].run(-FACES[i1].h + R, s1)])
            b.prism(np.array(o(0.) + o(-.45)[::-1]), z0, z1 + .01, 'HeroStone', STONE, below=True)
    for z in LINE:
        for q in ((-1, -1, z), (1, -1, z, 2.2), (1, 1, z, 1.3, True), (-1, 1, z, 0)): (z < TOP or q[:2] != (1, 1)) and balcony(*q)          # the corner at the back to the street has one less

def roof():
    z = TOP + BAND + .08; c = (0., .9)
    # the block at the west side, one floor higher, with one window
    w = FACES[3].w; u0, u1 = .12, 5.5; t.wall(w, u0, u1, z - .02, 73.5, [(3.3, 1.4, z + .15, z + 1.75, None)], -3.1, -.03); p = [w.at(3.3 + q, -.3) for q in (-.7, .7)]; pane(*p, z + .1, z + 1.8, w.n, GLASS[1])
    w.box(u0 - .08, u1 + .08, -3.2, .06, 72.25, 72.45, 'HeroStone', LIP); w.box(u0 - .05, u1 + .05, -3.15, .03, 73.5, 73.62, 'HeroStone', BANDT)
    # the wall behind it
    b.box(-X + 3., -X + 8.6, Y - 11.0, Y - .15, z - .01, 76.2, 'HeroStone', STONE); b.box(-X + 2.88, -X + 8.7, Y - 11.12, Y - .05, 75.2, 75.4, 'HeroStone', LIP); b.box(-X + 2.92, -X + 8.66, Y - 11.08, Y - .1, 76.2, 76.32, 'HeroStone', BANDT)
    # the shaft at the back, violet above
    x0, x1, y1 = -X + 5.5, -X + 13.5, Y + 4.9; b.box(x0, x1, Y - .2, y1, FOOT, 75.9, 'HeroStone', STONE*.97, skip=(0,)); b.box(x0 - .04, x1 + .04, Y + .3, y1 + .04, 75.9, 80.2, 'HeroMetal', VIOLET); b.box(x0 - .12, x1 + .12, Y + .22, y1 + .12, 80.2, 80.36, 'HeroMetal', VIOLET*.7)
    b.box(x0 + 2.4, x0 + 5.6, y1 + .001, y1 + .04, [8. + H*k for k in range(20)], [9.7 + H*k for k in range(20)], 'Glazing', GLASS[1], skip=(4,))
    # the round storey
    n = 56; t.turn(c, [(0, z - .03), (9.1, z - .03), (9.1, 72.9), (9.25, 72.95), (9.25, 73.2), (8.9, 73.25), (0, 73.25)], 'HeroStone', BANDT, n)
    t.turn(c, [(0, 73.2), (7.62, 73.2), (7.62, 73.9), (7.7, 73.95), (7.7, 74.1), (0, 74.1)], 'HeroPaint', MILK, n)
    a = np.arange(n)*tau/n; q = np.stack([c[0] + 7.5*np.cos(a), c[1] + 7.5*np.sin(a)], 1); r = np.roll(q, -1, 0); m = np.stack([np.cos(a + pi/n), np.sin(a + pi/n), 0*a], 1); v = lambda p, z: np.column_stack([p, np.full(n, z)])
    b.quads(np.stack([v(q, 74.05), v(r, 74.05), v(r, 76.8), v(q, 76.8)], 1), m, 'Glazing', SKY[rnd.integers(3, size=n)]); b.bars(v(q, 74.05)[::2], v(q, 76.8)[::2], .1, .1, 'HeroPaint', MILK); b.bars(v(q, 75.9), v(r, 75.9), .07, .07, 'HeroPaint', MILK)
    t.turn(c, [(0, 76.7), (7.7, 76.7), (8.2, 76.85), (8.27, 77.0), (8.27, 77.5), (8.1, 77.62), (0, 77.62)], 'HeroStone', RUST, n); t.turn(c, [(0, 77.6), (8.17, 77.6), (8.17, 78.0), (7.9, 78.15), (4.3, 79.5), (0, 79.5)], 'HeroStone', ROUND, n)
    d = [(4.2*cos(e), 79.45 + 2.45*sin(e)) for e in np.linspace(0, pi/2, 8)[:-1]] + [(.0, 81.9)]; t.turn(c, [(0, 79.45)] + d, 'HeroPaint', GREEN, 32)
    for e in np.arange(12)*tau/12: g = [(c[0] + (r + .02)*cos(e), c[1] + (r + .02)*sin(e), h + .02) for r, h in d[:-1]]; b.bars(g[:-1], g[1:], .09, .09, 'HeroPaint', RIB)
    t.turn(c, [(0, 81.7), (.3, 81.7), (.22, 82.1), (.05, 82.3), (.035, 85.0), (0, 85.0)], 'HeroPaint', MILK, 8)

def foot():
    z1 = LINE[-1] + .05; w = [f.w for f in FACES]; rows = [(0.9, 3.1), (4.9, 7.1), (8.6, 10.6)]
    for i, f in enumerate(FACES):
        a, c = (.0, f.w.L) if i in (0, 2) else (.46, f.w.L - .46); hs = [] if i == 1 else [(u, 1.7, lo, hi, None) for u in np.linspace(3.2, f.w.L - 3.2, 6) for lo, hi in rows if not (i == 2 and 13. < u < 24.)]
        t.wall(f.w, a, c, FOOT, z1, hs, -.45, -.02, tone=STONE*.96)
        for u, v, lo, hi, _ in hs: p, q = f.w.at(u - v/2, -.28), f.w.at(u + v/2, -.28); pane(p, q, lo, hi, f.w.n, GLASS[rnd.integers(4)]); b.bars([(*f.w.at(u, -.25), lo)], [(*f.w.at(u, -.25), hi)], .07, .07, 'HeroPaint', FRAME)
    # the glass shop along the street
    s = Side((PX, -Y + .3), (PX, Y - .3)); L = s.L; b.box(X - .3, PX - .35, -Y + .35, Y - .35, FOOT, PZ + .3, 'HeroStone', SHADE*.5, skip=(0,)); n = 10; step = L/n; door = (4, 5)
    s.box(0, L, -.6, .12, FOOT, .35, 'HeroStep', lin('7b7069'), skip=(0,)); s.box(.012, L - .012, -.5, .1, 4.1, 4.75, 'HeroMetal', BROWN); s.box(.012, L - .012, -.5, .1, PZ - .35, PZ + .1, 'HeroMetal', BROWN)
    for i in range(n + 1): u = min(max(i*step, .16), L - .16); s.box(u - .16, u + .16, -.45, .16, .3, PZ, 'HeroMetal', BROWN)
    for i in range(n):
        u0, u1 = i*step + .1, (i + 1)*step - .1; m = (u0 + u1)/2; pane(s.at(u0, -.2), s.at(u1, -.2), .3, 4.2, s.n, SHOP[rnd.integers(3)]); pane(s.at(u0, -.2), s.at(u1, -.2), 4.7, PZ - .3, s.n, SHOP[rnd.integers(3)]*2.6)
        b.bars([(*s.at(m, -.17), .35), (*s.at(m, -.17), 4.7), (*s.at(u0, -.17), 2.7)], [(*s.at(m, -.17), 4.15), (*s.at(m, -.17), PZ - .3), (*s.at(u1, -.17), 2.7)], .08, .08, 'HeroPaint', BROWN)
        if i in door: s.box(u0 + .1, u1 - .1, .12, .9, FOOT, .17, 'HeroStep', lin('9a9187'), skip=(0,))
    for sy, q in ((-1, Side((X, -Y + .33), (PX - .1, -Y + .33))), (1, Side((PX - .1, Y - .33), (X, Y - .33)))): q.box(0, q.L, -.3, .02, FOOT, PZ, 'HeroStone', STONE*.96, skip=(0,))
    s.box(L - .02, L + .5, -.5, .3, FOOT, PZ + .15, 'HeroPaint', MILK, skip=(0,))
    # its sloping roof with a pale edge
    y0, y1 = -Y - .1, Y + .3; C = lambda y: [(X - .2, y, PZ + 2.6), (PX + .7, y, PZ + .95)]; a, c = C(y0), C(y1); b.hexa(np.array([[(a[0][0], y0, PZ + .1), (a[1][0], y0, PZ + .1), (c[1][0], y1, PZ + .1), (c[0][0], y1, PZ + .1), a[0], a[1], c[1], c[0]]]), 'HeroMetal', AWN)


def lay(): floors(); roof(); foot()


def hull():
    mason.hull.clear(); r = lambda x0, x1, y0, y1, z0, z1: mason.hull_prism([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1); top = TOP + BAND + .1
    r(-X, X, -Y, Y, FOOT, top); zl = LINE[-1]
    for f in FACES:
        if f.swell: mason.hull_prism([tuple(f.w.at(f.h + s, o)) for s, o in ((-7.2, -.4), (7.2, -.4), (7.2, .4), (3.4, 2.05), (-3.4, 2.05), (-7.2, .4))], zl, top)
    for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        g = {(1, -1): 1.47, (1, 1): .87}.get((sx, sy), 1.); P = [(4.2, .3), (3.9, -1.4), (2.5, -2.1), (0., -2.1), (-1.2*g, -1.3), (-1.45*g, 0.), (-.7*g, 1.7), (.3, 1.8)] if (sx, sy) != (-1, 1) else [(4.2, .3), (4.2, -2.0), (1., -2.1), (.05, -1.), (.05, .3)]; P = [q[::-1] for q in P][::-1] if sx == sy == 1 else P; mason.hull_prism([(sx*(X - p), sy*(Y - q)) for p, q in P], zl, TOP + 1.3 - (H if sx == sy == 1 else 0))
    r(-X, -X + 3.1, Y - 5.5, Y - .1, top - .1, 73.6); r(-X + 3., -X + 8.6, Y - 11., Y - .1, top - .1, 76.3); r(-X + 5.5, -X + 13.5, Y - .3, Y + 4.9, FOOT, 80.3); oct = lambda a: [(a*cos(e), .9 + a*sin(e)) for e in np.arange(12)*tau/12]
    for a, z0, z1 in ((9.2, top - .1, 73.25), (7.7, 73.2, 76.8), (8.3, 76.7, 78.1), (6., 78., 79.), (4.2, 78.9, 80.6), (2.8, 80.5, 81.7)): mason.hull_prism(oct(a), z0, z1)
    r(X - .1, PX + .1, -Y + .3, Y - .3, FOOT, PZ + .1); mason.hull_prism([(X - .1, -Y - .1), (PX + .7, -Y - .1), (PX + .7, Y + .3), (X - .1, Y + .3)], PZ, PZ + 1.0); r(X - .1, X + 1.6, -Y - .1, Y + .3, PZ + .9, PZ + 2.0)


def outline(): x0, x1 = -X, X; return [(x0, -Y), (x1, -Y), (x1, -Y + .3), (PX, -Y + .3), (PX, Y - .3), (x1, Y - .3), (x1, Y), (-X + 13.5, Y), (-X + 13.5, Y + 4.9), (-X + 5.5, Y + 4.9), (-X + 5.5, Y), (x0, Y)]
