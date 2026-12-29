"""The stone house on Füzuli street at the Winter Park, Baku: a corner tower with four turrets and a silver dome, and wall to wall beside it a long house with two rows of giant glazed arches, a middle part with four bays and a second dome.
x runs to the east along the street, y to the back, z from the pavement; the long house is mirrored about XC. Sizes from eight street photographs solved together (SOURCES.md)."""
import numpy as np
from math import pi, tau, sin, cos, radians
import mason, bodies as b, stately as t
from faced import lin
import faced


class Side(faced.Side):
    def sheet4(s, P, o, mat, tone): b.quads(np.array([[(*s.at(u, o), z) for u, z in P]]), np.array([[*s.n, 0.]]), mat, tone)      # one flat face with four corners


FOOT = -3.2
XC, HW, DL = -10.54, 48.75, 19.42                            # the long house: middle, half length, depth
XT, HT, YT, DT = 50.56, 8.30, 4.71, 31.90                    # the tower: middle, half width, front, depth
STONE, LEDGE, LIGHT, SHADE = lin('cfbf9b'), lin('c4b48f'), lin('d6c8a8'), lin('a3957a')
TOWER = lin('cfc1a1'); FRAME, WHITE, IRON = lin('5b3a34'), lin('b9bfbf'), lin('7d6f57'); BLACK = lin('1d1b1a')
ZINC, ZLINE, SLOPE = lin('c3c8cb'), lin('dfe3e4'), lin('8e979c'); FLAT = lin('8d8a83')
GLASS = np.array([(.075, .095, .105), (.095, .118, .128), (.062, .080, .092), (.115, .138, .145)]); DEEP = np.array([.022, .024, .027]); CURTAIN = np.array([.21, .225, .23])
F = [11.20 + 3.57*k for k in range(9)]                       # the floors of the tower above the arches
A, U1, U2 = 2.45, 6.85, 1.83                                 # a turret: half its width, its middle from the tower's middle and from its front
P = 2.86                                                     # one floor of the long house
rnd = np.random.default_rng(383798239)
t.STONE = STONE; t.dice = rnd; t.arch.__defaults__ = (8, 0.)   # arches of eight pieces


# ---- small parts
UP, FLATWAY = (0, 1, 4), (3, 4, 5)                             # faces nobody sees: of an upright bar, of a level one


def glass(s, u0, u1, z0, z1, o=-.24, tone=None): s.box(u0, u1, o - .1, o, z0, z1, 'Glazing', GLASS[rnd.integers(0, 4)] if tone is None else tone, (0, 1, 3, 4, 5))


def win(s, h, frame=FRAME, o=-.24, parts=3, curtain=.55, bar=.07):
    """Glass, frame and upright bars in an opening of the wall."""
    m, w, f, e, r = h; a, c = m - w/2, m + w/2; glass(s, a - .02, c + .02, f - .02, e + .02, o)
    if curtain and rnd.random() < curtain: s.box(a + bar, c - bar, o, o + .012, f + .1, e - (r or 0) - .06, 'Glazing', CURTAIN*rnd.uniform(.7, 1.1), (0, 1, 3, 4, 5))
    s.box([a - .02, c - bar], [a + bar, c + .02], o - .05, o + .06, f - .02, e - (r or 0) + .01, 'HeroPaint', frame, UP); s.box(a, c, o - .05, o + .055, [f - .02, e - (r or 0) - bar], [f + bar, e - (r or 0)], 'HeroPaint', frame, FLATWAY)
    if r: p, q = t.arch(m, w, e, r, 6, .02), t.arch(m, w, e, r, 6, -bar); s.plate(p + q[::-1], o - .05, o + .058, 'HeroPaint', frame)
    for i in range(1, parts): x = a + w*i/parts; s.box(x - bar*.45, x + bar*.45, o - .05, o + .05, f, e - (r*.03 if r and parts == 2 else (r or 0)), 'HeroPaint', frame, UP)


def frame(s, h, wide=.2, out=.07, tone=None, key=False):
    m, w, f, e, r = h; tone = LIGHT if tone is None else tone; a, c = m - w/2, m + w/2
    if r: p, q = t.arch(m, w, e, r, 8, wide), t.arch(m, w, e, r, 8); s.plate(p + q[::-1], 0., out, 'HeroStone', tone)
    else: s.box(a - wide, c + wide, 0., out, e, e + wide, 'HeroStone', tone); s.box([a - wide, c], [a, c + wide], 0., out - .003, f, e, 'HeroStone', tone)
    if key: s.plate([(m - .13, e - .04), (m + .13, e - .04), (m + .2, e + wide + .1), (m - .2, e + wide + .1)], -.02, out + .07, 'HeroStone', tone)


def small(s, h, tone=None, feet=True):
    """The plain window of the long house: a frame, a foot on two blocks and a short ledge above."""
    m, w, f, e, r = h; a, c = m - w/2, m + w/2; tone = LIGHT if tone is None else tone; win(s, h, parts=2, bar=.08); s.box(a - .26, c + .26, -.02, .16, f - .14, f - .005, 'HeroStone', tone); s.box([a - .2, c + .04], [a - .04, c + .2], -.02, .10, f - .32, f - .145, 'HeroPaint', tone, (1, 4)) if feet else None
    if not r: s.box(a - .2, c + .2, -.02, .11, e + .12, e + .24, 'HeroStone', tone)


def grille(s, m, w, z, o=.16, rich=True):
    """A low iron front of a window door."""
    a, c = m - w/2 - .16, m + w/2 + .16; s.box(a, c, -.02, o + .06, z - .16, z - .01, 'HeroStone', LEDGE); s.box(a, c, o - .03, o + .03, [z + .74, z + .06], [z + .81, z + .10], 'HeroPaint', IRON, (3, 5)); s.box([a, c - .05], [a + .05, c], -.02, o + .02, z, z + .74, 'HeroPaint', IRON, (0, 1))
    if not rich: u = np.linspace(a, c, 5)[1:-1]; s.box(u - .025, u + .025, o - .02, o + .02, z + .1, z + .74, 'HeroPaint', IRON, UP); return
    for k in range(4):
        x = a + (c - a)*(k + .5)/4; n = (c - a)/9.2; g = np.arange(6)*tau/6; q = [(x + n*cos(h), z + .42 + .29*sin(h)) for h in g]; i = [(x + (n - .05)*cos(h), z + .42 + .24*sin(h)) for h in g]
        for e in range(6): s.sheet4([q[e], q[(e + 1) % 6], i[(e + 1) % 6], i[e]], o, 'HeroPaint', IRON)
    s.box(m - .09, m + .09, o - .015, o + .035, z + .2, z + .66, 'HeroPaint', IRON, UP)


def ribs(at, prof, n, tone, wide=.14, phase=0.):
    for a in np.arange(n)*tau/n + phase: q = np.array([(at[0] + r*cos(a), at[1] + r*sin(a), z) for r, z in prof]); b.bars(q[:-1], q[1:], wide, wide*.6, 'HeroPaint', tone)


def facets(at, prof, n, tone, phase=0.):
    """A dome of flat fields between its ribs."""
    a = np.arange(n + 1)*tau/n + phase; Q, N = [], []
    for (r0, z0), (r1, z1) in zip(prof[:-1], prof[1:]):
        for i in range(n):
            c = [(at[0] + r*cos(g), at[1] + r*sin(g), z) for r, z, g in ((r0, z0, a[i]), (r0, z0, a[i + 1]), (r1, z1, a[i + 1]), (r1, z1, a[i]))]; Q.append(c); d = np.cross(np.subtract(c[1], c[0]), np.subtract(c[3], c[0])); N.append(d/np.linalg.norm(d))
    b.quads(np.array(Q, float), np.array(N), 'HeroPaint', tone)


def finial(at, z, r, high, tone=ZINC, rings=1):
    """Stacked rings, a ball and a needle."""
    q = [(r*1.5, z)]; h = high
    for i in range(rings): k = 1 - .14*i; q += [(r*1.5*k, z + h*.05), (r*.85*k, z + h*.09), (r*1.25*k, z + h*.12)]; z += h*.12
    q += [(r*.45, z + h*.08), (r*.95, z + h*.16), (r*1.0, z + h*.22), (r*.5, z + h*.31), (r*.28, z + h*.36), (.015, z + high - (rings - 1)*h*.12)]; t.turn(at, q, 'HeroPaint', tone, 8)


def oct(cx, cy, a): R = a/cos(pi/8); return [(cx + R*cos(pi/8 + k*pi/4), cy + R*sin(pi/8 + k*pi/4)) for k in range(8)]


# ---- the tower
OPEN, GLAZED = 0, 1
LEVEL = [(12.35, 14.10, None, OPEN), (15.90, 17.95, None, OPEN), (18.65, 20.97, .72, GLAZED), (23.0, 25.25, None, GLAZED), (26.95, 28.80, None, GLAZED), (29.90, 31.75, .72, GLAZED), (34.10, 36.0, None, OPEN), (37.45, 39.25, .72, OPEN)]


def turret(sx, sy):
    """One corner: five fields above the arches, loggias and windows by turns, a drum and a silver dome."""
    cx, cy = XT + sx*U1, YT + (U2 if sy < 0 else DT - U2); Q = oct(cx, cy, A); S = [Side(Q[k], Q[(k + 1) % 8]) for k in range(8)]; seen = [k for k in range(8) if S[k].n @ (sx, sy) > -.1]; near = sy < 0 or sx > 0
    w = 1.44; W = S[0].L
    for k in seen:
        s = S[k]; H = [(W/2, w, f, e, r) for f, e, r, _ in LEVEL]; t.wall(s, 0, W, F[0], 40.0, H, -.30, 0., 'HeroStone', TOWER)
        for h, (f, e, r, g) in zip(H, LEVEL):
            if g: win(s, h, o=-.18, parts=3 if near else 2)
            elif near:
                n = 7; u = W/2 + (np.arange(n) - (n - 1)/2)*.2
                for z in (f - .32, f - .60) if sy < 0 else (): s.box(u - .05, u + .05, -.02, .006, z - .07, z + .07, 'HeroPaint', SHADE*.55, (0, 1, 3, 4, 5))
            s.box(.10, W - .10, -.02, .05, f - .13, f - .01, 'HeroStone', LIGHT)
            if r: frame(s, h, .16, .05)
        if near:
            for z in (F[3] + .30, F[6] + .28): n = 4; u = (np.arange(n) + .5)*W/n; s.box(u - .08, u + .07, .10, .22, z, z + .42, 'HeroStone', LIGHT); s.box(-.05, W + .05, .07, .25, z + .42, z + .52, 'HeroStone', LIGHT)
    pts = [Q[k] for k in seen]; first = [k for k in seen if (k - 1) % 8 not in seen][0]; way = [Q[(first + i) % 8] for i in range(6)]
    for z, d in ((F[3] - .28, .42), (F[6] - .28, .42), (F[8] - .02, .45)): t.ledge(way, z, [(0, 0), (.3, .12), (.3, .2), (.75, .3), (.75, .42), (1., .5), (1., .62), (0, .7)], d, .85, tone=LEDGE)
    for z in (F[1] + .02, F[2] - .1, F[4] + .55, F[5] + .25): t.ledge(way, z, [(0, 0), (1., .06), (1., .16), (0, .2)], .09, 1., tone=LIGHT)
    for z0, z1 in ((F[0] - .02, 11.42), (14.35, 14.95), (18.05, 18.55), (21.1, 22.0), (31.9, 33.1), (36.15, 36.7), (39.35, 40.3)): b.prism(oct(cx, cy, A - .06), z0, z1, 'HeroStone', TOWER*.97, below=True)
    for q in way[:6] if near else []:                                        # small columns at the arched windows
        for f, e in ((18.60, 20.30), (29.85, 31.05), (37.40, 38.55)): t.turn(q, [(0, f), (.24, f), (.24, f + .14), (.17, f + .2), (.155, e - .30), (.29, e), (.29, e + .06), (0, e + .06)], 'HeroStone', LIGHT, 6)
    g = lambda a: oct(cx, cy, a)                             # the foot of the turret: rings that grow outwards
    for z0, z1, a in ((9.72, 10.02, A - .72), (10.0, 10.30, A - .42), (10.28, 10.55, A - .10), (10.53, 10.78, A + .16), (10.95, 11.212, A + .48)): b.prism(g(a), z0, z1, 'HeroStone', TOWER if a < A else LEDGE, below=True)
    b.prism(g(A + .20), 10.76, 10.97, 'HeroStone', TOWER*.93, below=True)
    for k in seen:
        s = S[k]; n = 7 if near else 1; u = (np.arange(n) + .5)*W/n; s.box(u - .08, u + .08, .10, .37, 10.77, 10.96, 'HeroStone', LIGHT)
    D = 2.36; Q = oct(cx, cy, D)                              # the drum and the dome
    b.prism(oct(cx, cy, D - .3), 40.2, 44.6, 'HeroStone', TOWER, below=True)
    for k in range(8):
        s = Side(Q[k], Q[(k + 1) % 8]); h = (s.L/2, .90, 41.35, 42.95, .45); t.wall(s, 0, s.L, 40.25, 44.62, [h], -.28, 0., 'HeroStone', TOWER); win(s, h, parts=2, o=-.16, curtain=0) if k in seen else glass(s, h[0] - .47, h[0] + .47, 41.33, 42.97, -.16); frame(s, h, .13, .05) if k in seen and near else None; s.box(.45, s.L - .45, -.02, .1, 41.16, 41.34, 'HeroStone', LIGHT)
    for z0, z1, a in ((44.6, 44.78, D + .12), (44.76, 44.98, D + .28), (44.96, 45.12, D + .40)): b.prism(oct(cx, cy, a), z0, z1, 'HeroStone', LEDGE, below=True)
    R = (D - .06)/cos(pi/8); prof = [(R, 45.10), (R*.99, 45.9), (R*.92, 46.8), (R*.78, 47.65), (R*.57, 48.4), (R*.32, 48.95), (.2, 49.5)]; facets((cx, cy), prof, 8, ZINC, pi/8); ribs((cx, cy), prof, 8, ZLINE, .16, pi/8); finial((cx, cy), 49.3, .38, 1.9)


def arcade(s, n, pitch, w, door=None):
    """The two lowest floors: tall shop windows, arched windows above, half columns with rich heads between them."""
    L = s.L; mid = [L/2 + (i - (n - 1)/2)*pitch for i in range(n)]; H = []
    for m in mid: H += [(m, w, 1.88, 6.04, None), (m, w, 6.96, 9.02, w/2)]
    t.wall(s, 0, L, 1.82, 10.95, H, -.45, 0., 'HeroStone', TOWER); s.box(-.12, L + .12, -.45, .20, FOOT, 1.50, 'HeroStone', TOWER*.93); s.box(-.2, L + .2, -.45, .30, 1.50, 1.62, 'HeroStone', LEDGE); s.box(-.12, L + .12, -.45, .22, 1.62, 1.83, 'HeroStone', LEDGE)
    for i, m in enumerate(mid):
        lo, up = H[2*i], H[2*i + 1]; win(s, up, parts=3); s.box(m - w/2, m + w/2, -.29, -.16, 8.0, 8.09, 'HeroPaint', FRAME); frame(s, up, .30, .10, key=True); s.box(m - w/2 - .28, m + w/2 + .28, -.02, .14, 6.62, 6.93, 'HeroStone', LIGHT); s.box(m - w/2 - .2, m + w/2 + .2, -.02, .07, 6.10, 6.3, 'HeroStone', LIGHT)
        if i == door: glass(s, m - w/2, m + w/2, 1.86, 6.06, tone=DEEP*1.3); s.box(m - w/2, m + w/2, -.3, -.14, [4.2, 5.95], [4.32, 6.05], 'HeroPaint', FRAME); s.box([m - w/2, m - .05, m + w/2 - .09], [m - w/2 + .09, m + .05, m + w/2], -.3, -.15, 1.86, 5.96, 'HeroPaint', FRAME)
        else: glass(s, m - w/2, m + w/2, 1.86, 6.06, tone=GLASS[i % 4]*.8); s.box(m - w/2, m + w/2, -.3, -.15, [1.87, 5.0, 5.96], [1.95, 5.07, 6.05], 'HeroPaint', FRAME); s.box([m - w/2, m + w/2 - .08], [m - w/2 + .08, m + w/2], -.3, -.16, 1.86, 5.96, 'HeroPaint', FRAME)
    edge = [mid[0] - pitch/2 - .02] + [(p + q)/2 for p, q in zip(mid[:-1], mid[1:])] + [mid[-1] + pitch/2 + .02]
    for u in edge:
        u = min(max(u, .32), L - .32); r = .36; c = s.at(u, .10); s.box(u - .46, u + .46, -.02, .52, 1.80, 2.02, 'HeroStone', LIGHT); t.turn(c, [(0, 2.0), (.44, 2.0), (.46, 2.12), (.39, 2.24), (.42, 2.32), (r, 2.44), (r*.99, 4.5), (r*.92, 7.28), (r*1.04, 7.33), (r*.92, 7.40), (r*1.0, 7.5), (r*1.28, 7.86), (0, 7.86)], 'HeroStone', LIGHT, 10)
        s.box(u - .50, u + .50, -.02, .60, 7.86, 8.04, 'HeroStone', LIGHT)
        for q in (-.42, .42): s.disc(u + q, 7.72, .15, .1, .56, 'HeroStone', LIGHT, 7)
    for i, u in enumerate(edge[1:-1] if door is not None else []):                       # the garland between the arches
        for q, z, r in ((0, 9.35, .20), (-.32, 9.55, .13), (.32, 9.55, .13), (-.6, 9.72, .09), (.6, 9.72, .09), (0, 8.95, .11)): s.disc(u + q, z, r, -.02, .07, 'HeroStone', LIGHT, 6)
    k = int(L/.46); u = (np.arange(k) + .5)*L/k; s.box(u - .09, u + .09, -.02, .16, 10.52, 10.78, 'HeroStone', LIGHT); s.box(0, L, -.02, .08, 10.34, 10.46, 'HeroStone', LIGHT); s.box(.0, L, -.02, .24, 10.80, 10.97, 'HeroStone', LEDGE); s.box(.0, L, -.02, .34, 10.965, 11.16, 'HeroStone', LEDGE)


def attic(s, u0, u1, mid):
    """The low top floor: arched windows, each under its own round gable with a ball."""
    H = [(m, .95, 40.65, 42.12, .475) for m in mid]; t.wall(s, u0 + .006, u1 - .006, 40.3, 41.45, [(m, .95, 40.65, 41.45, None) for m in mid], -.40, .02, 'HeroStone', TOWER)
    s.box(u0, u1, -.42, .10, 41.45, 41.58, 'HeroStone', LEDGE) if not mid else None
    e = [u0] + [x for m in mid for x in (m - .82, m + .82)] + [u1]
    for a, c in zip(e[::2], e[1::2]): s.box(a, c, -.42, .12, 41.45, 41.60, 'HeroStone', LEDGE)
    for h in H:
        m = h[0]; win(s, h, parts=2, o=-.16); q = [(m + .80*cos(g), 41.95 + .80*sin(g)) for g in np.linspace(0, pi, 11)]; p = t.arch(m, .95, 42.12, .475, 10); s.plate([(m + .80, 41.45)] + q + [(m - .80, 41.45), (m - .475, 41.45)] + p + [(m + .475, 41.45)], -.38, .10, 'HeroStone', LIGHT)
        q2 = [(m + .92*cos(g), 41.95 + .92*sin(g)) for g in np.linspace(0, pi, 11)]; s.plate(q2 + q[::-1], -.38, .20, 'HeroStone', LEDGE); t.turn(s.at(m, -.05), [(0, 42.8), (.1, 42.84), (.08, 42.95), (.15, 43.06), (.13, 43.2), (0, 43.28)], 'HeroStone', LIGHT, 8); s.box(m - .7, m + .7, -.02, .14, 40.44, 40.6, 'HeroStone', LIGHT)


def plain(s, e):
    """The side nobody drives past: flat windows in rows."""
    s.box(e, s.L - e, -.44, 0., 10.96, 40.32, 'HeroStone', TOWER); m, f = (v.ravel() for v in np.meshgrid(HT + np.array([-3.06, 0, 3.06]), np.array(F[:8]) + .4)); s.box(m - .95, m + .95, -.02, .05, f - .2, f + 2.25, 'HeroStone', LIGHT, (4,)); s.box(m - .75, m + .75, -.02, .06, f, f + 2.05, 'Glazing', GLASS[0], (0, 1, 3, 4, 5)); s.box(m - .04, m + .04, -.02, .075, f, f + 2.05, 'HeroPaint', FRAME, UP)
    for k in range(1, 9): s.box(e + .01, s.L - e - .01, -.02, .16, F[k] - .30, F[k] - .16, 'HeroStone', LEDGE)
    s.box(e + .01, s.L - e - .01, -.3, .46, 39.98, 40.30, 'HeroStone', LEDGE)


def tower():
    x0, x1, y0, y1 = XT - HT, XT + HT, YT, YT + DT; k = .006; south = Side((x0, y0), (x1, y0)); east = Side((x1 + k, y0 + k), (x1 + k, y1 - k)); north = Side((x1, y1), (x0, y1)); west = Side((x0 - k, y1 - k), (x0 - k, y0 + k)); IN = U1 - A
    b.box(x0 + .44, x1 - .44, y0 + .44, y1 - .44, FOOT, 41.3, 'HeroStone', TOWER*.95)
    for sx in (-1, 1):
        for sy in (-1, 1): turret(sx, sy)
    arcade(south, 5, 3.09, 1.90, door=2); arcade(east, 12, 2.55, 1.50)
    for s in (north, west): t.wall(s, .0, s.L, FOOT, 10.96, [], -.45, .0, 'HeroStone', TOWER); s.box(.0, s.L, -.02, .3, 10.965, 11.17, 'HeroStone', LEDGE); s.box(0, s.L, -.02, .12, 6.7, 6.95, 'HeroStone', LEDGE)
    e = HT - U1 + 2.30                                       # where the turrets begin
    def field(s, cols, front=False):
        H = []
        for k in range(8):
            for m, w, kind in cols:
                r = w/2 if kind == 'arch' and k in (2, 5) else None; H.append((m, w, F[k] + .16, F[k] + 2.46 + (.25 if r else 0), r))
        t.wall(s, e, s.L - e, 10.96, 40.32, H, -.44, 0., 'HeroStone', TOWER)
        for i, h in enumerate(H):
            m, w, f, z, r = h; k = i//len(cols); win(s, h, parts=3 if w > 1.2 else 2); frame(s, h, .2, .07)
            if not r: s.box(m - w/2 - .3, m + w/2 + .3, -.02, .15, z + .2, z + .31, 'HeroStone', LEDGE); s.box(m - .2, m + .2, -.02, .13, z + .31, z + .42, 'HeroStone', LIGHT)
            grille(s, m, w, f, rich=front)
        for k in range(1, 9): s.box(e + .01, s.L - e - .01, -.02, .13 if k % 3 else .24, F[k] - .30, F[k] - .16, 'HeroStone', LEDGE); s.box(e + .01, s.L - e - .01, -.02, .07, F[k] - .52, F[k] - .44, 'HeroStone', LIGHT)
        s.box(e + .01, s.L - e - .01, -.3, .34, 39.98, 40.12, 'HeroStone', LEDGE); s.box(e + .01, s.L - e - .01, -.3, .46, 40.12, 40.30, 'HeroStone', LEDGE)
        if front:
            for m in (HT - 1.53, HT + 1.53): t.turn(s.at(m, .13), [(.055, 1.9), (.055, 40.2)], 'HeroPaint', LIGHT, 6)
    field(south, [(HT + q*3.06, 1.56, '') for q in (-1, 0, 1)], True); plain(north, e)
    field(east, [(5.6, .8, ''), (9.2, 1.7, 'arch'), (12.8, .95, ''), (15.0, .95, ''), (DT - 15.0, .95, ''), (DT - 12.8, .95, ''), (DT - 9.2, 1.7, 'arch'), (DT - 5.6, .8, '')])
    attic(south, e, 2*HT - e, [HT + q*3.06 for q in (-1, 0, 1)]); attic(east, e, DT - e, [6.6, DT - 6.6]); attic(north, e, 2*HT - e, [HT + q*3.06 for q in (-1, 0, 1)])
    # the west side: long balconies on every floor
    for k in range(8):
        for u in (5.6, 8.9, 12.0, 15.95, DT - 12.0, DT - 8.9, DT - 5.6): h = (u, 1.5, F[k] + .16, F[k] + 2.46, None); s = Side((x0 + .44, y1), (x0 + .44, y0)); s.box(u - .83, u + .83, .0, .05, F[k] + .1, F[k] + 2.54, 'HeroPaint', FRAME*1.5); glass(s, u - .75, u + .75, F[k] + .18, F[k] + 2.46, .06); s.box(u - .04, u + .04, .0, .09, F[k] + .18, F[k] + 2.46, 'HeroPaint', FRAME)
    for k in range(9): west.box(e, DT - e, -.46, .55, F[k] - .32, F[k] + .02, 'HeroStone', TOWER); west.box(e, DT - e, .37, .60, F[k] + .02, F[k] + .98, 'HeroStone', TOWER*1.03); west.box(e, DT - e, .33, .68, F[k] + .98, F[k] + 1.10, 'HeroStone', LEDGE)
    for u in (10.4, DT - 10.4): west.box(u - .2, u + .2, -.46, .36, 11.2, 39.9, 'HeroStone', TOWER)
    # roofs: a rounded silver one behind the low top floor, the square block and the great dome
    b.box(x0 + .3, x1 - .3, y0 + .3, y1 - .3, 41.28, 41.40, 'HeroStone', FLAT); a = np.linspace(0, pi/2, 7)
    for s, u0, u1, d in ((south, 3.2, 2*HT - 3.2, 5.), (north, 3.2, 2*HT - 3.2, 5.), (east, 3.6, DT - 3.6, 2.)):
        O, Z = -.45 - d*np.sin(a), 41.4 + 2.3*(1 - np.cos(a))**.5; Z = 41.4 + 2.3*np.sin(a)**.8; O = -.45 - d*(1 - np.cos(a)); q = [(u0, 41.4)]; prof = list(zip(O, Z)) + [(O[-1], 41.35), (-.45, 41.35)]
        A0, A1 = s.at(u0, 0), s.at(u1, 0); C = [[(*s.at(u, o), z) for o, z in prof] for u in (u0, u1)]
        for i in range(len(prof) - 1): c = [C[0][i], C[1][i], C[1][i + 1], C[0][i + 1]]; n = np.cross(np.subtract(c[1], c[0]), np.subtract(c[3], c[0])); b.quads(np.array([c]), (n/np.linalg.norm(n))[None], 'HeroPaint', ZINC)
        for c, way in ((C[0], -1), (C[1], 1)): b.quads(np.array([[c[0], c[i], c[i + 1], c[i + 1]] for i in range(1, len(c) - 1)]), np.tile([*(s.d*way), 0.], (len(c) - 2, 1)), 'HeroPaint', ZINC)
    cy = YT + 16.2; K = 7.5; q = (XT - K, XT + K, cy - K, cy + K); C = [(q[0], q[2]), (q[1], q[2]), (q[1], q[3]), (q[0], q[3])]; b.box(q[0] + .4, q[1] - .4, q[2] + .4, q[3] - .4, 41.35, 47.9, 'HeroStone', TOWER*.95)
    for i in range(4):
        s = Side(C[i], C[(i + 1) % 4]); H = [(K + g, 1.75, 41.55, 44.05, .87) for g in (-4.6, -1.75, 1.75, 4.6)]; t.wall(s, .426*(i % 2), 2*K - .426*(i % 2), 41.36, 47.75, H, -.42, 0., 'HeroStone', TOWER); [(win(s, h, parts=2, o=-.25), frame(s, h, .16, .05)) for h in H]
        for u in (.35, K, 2*K - .35): s.box(u - .28, u + .28, -.02, .12, 41.38, 44.6, 'HeroStone', LIGHT)
    b.box(q[0] - .10, q[1] + .10, q[2] - .10, q[3] + .10, 47.74, 47.92, 'HeroStone', LEDGE); b.box(q[0] - .24, q[1] + .24, q[2] - .24, q[3] + .24, 47.915, 48.10, 'HeroStone', LEDGE)
    dome((XT, cy), 6.45, 48.05, 7.05, 12, True); t.turn((XT, cy), [(1.0, 54.9), (1.0, 55.2), (.72, 55.45), (.95, 55.62), (.6, 55.95), (.82, 56.1), (.5, 56.4), (.62, 56.55), (.35, 56.9), (.16, 57.9), (.012, 61.2)], 'HeroPaint', ZINC, 12)
    # steps to the door, from both sides, with iron rails
    s = south; m = HT; s.box(m - 1.5, m + 1.5, .1, 1.75, FOOT, 1.80, 'HeroStep', LEDGE); n = 9
    for q in (-1, 1):
        for i in range(n): a = m + q*(1.5 + i*.30); c = a + q*.31; s.box(min(a, c), max(a, c), .1, 1.74, FOOT, 1.80 - (i + 1)*.181, 'HeroStep', LEDGE*(1 - .03*(i % 2)))
        top, low = (m + q*1.5, 1.80), (m + q*4.2, .18)
        for z in (.95, .5, .08): s.bars([(top[0], top[1] + z), (low[0], low[1] + z)], .05, .05, 1.68, 'HeroPaint', BLACK); s.bars([(m, top[1] + z), (top[0], top[1] + z)], .05, .05, 1.68, 'HeroPaint', BLACK)
        for g in np.linspace(0, 1, 8): x, z = top[0] + (low[0] - top[0])*g, top[1] + (low[1] - top[1])*g; s.box(x - .02, x + .02, 1.66, 1.70, z, z + .95, 'HeroPaint', BLACK)
        for x in np.linspace(m, top[0], 5)[1:]: s.box(x - .02, x + .02, 1.66, 1.70, 1.8, 2.72, 'HeroPaint', BLACK)
        for x, z in (top, low): s.box(x - .06, x + .06, 1.62, 1.74, z - .1, z + 1.1, 'HeroPaint', BLACK); s.disc(x, z + 1.16, .08, 1.6, 1.76, 'HeroPaint', BLACK, 8)


def dome(at, r, z, high, n, eyes=False):
    a = np.linspace(0, pi/2, 8); prof = [(max(r*cos(g), .3), z + high*sin(g)) for g in a]; t.turn(at, prof, 'HeroPaint', ZINC, 36); ribs(at, prof, n, ZLINE, .15)
    if eyes:
        for g in np.arange(8)*tau/8 + tau/16:
            k = radians(20); c = np.array([cos(g), sin(g)]); m = np.array(at) + c*(r*cos(k) - .35); s = Side(m + np.array([c[1], -c[0]])*1., m - np.array([c[1], -c[0]])*1.); s = s if s.n @ c > 0 else Side(m - np.array([c[1], -c[0]])*1., m + np.array([c[1], -c[0]])*1.)
            zz = z + high*sin(k); s.disc(1., zz, .62, -.4, .62, 'HeroPaint', ZLINE, 14, .85); s.disc(1., zz, .48, -.4, .635, 'HeroPaint', DEEP, 14, .70)


# ---- the long house
ROWS = [26.90 - P*k for k in range(8)]                       # heads of the small windows


def grid(s, m, w, f, e, r, cols, rows, o=-.26, open_=.5):
    """A giant glazed opening: panes in a light frame, some lights open."""
    a, c = m - w/2, m + w/2; g = GLASS[rnd.integers(0, 4)]; Z = np.linspace(f, e, rows + 1)
    for i in range(rows): s.box(a - .02, c + .02, o - .1, o - .0015*(i % 2), Z[i], Z[i + 1], 'Glazing', (GLASS[rnd.integers(0, 4)]*.4 + g*.6)*(1.45 if i % 3 else 1.1), (0, 1, 3, 4, 5))
    s.box(a, c, o - .04, o + .04, Z[1:-1] - .035, Z[1:-1] + .035, 'HeroPaint', WHITE, FLATWAY); top = e - (r*.06 if r else 0)
    for i in range(1, cols): x = a + w*i/cols; y = top if not r else e - r + (r*r - min(r, abs(x - m))**2)**.5; s.box(x - .035, x + .035, o - .04, o + .035, f, y, 'HeroPaint', WHITE, UP)
    s.box([a - .01, c - .07], [a + .07, c + .01], o - .04, o + .045, f, e - (r or 0), 'HeroPaint', WHITE, UP); s.box(a, c, o - .04, o + .05, f - .01, f + .08, 'HeroPaint', WHITE, FLATWAY)
    if r: p, q = t.arch(m, w, e, r, 10, .02), t.arch(m, w, e, r, 10, -.07); s.plate(p + q[::-1], o - .04, o + .047, 'HeroPaint', WHITE)
    if rows > 2 and rnd.random() < open_:
        i, j = rnd.integers(1, cols - 1) if cols > 2 else 0, rnd.integers(1, max(2, rows - 2)); x = a + w*i/cols; z0, z1 = Z[j], Z[j + 1]; n = s.n; h = z1 - z0; p = lambda u, q, z: (*s.at(u, q), z)
        b.hexa(np.array([[p(x, o + .50, z0 + .12), p(x + w/cols, o + .50, z0 + .12), p(x + w/cols, o + .46, z0 + .10), p(x, o + .46, z0 + .10), p(x, o + .06, z1 - .02), p(x + w/cols, o + .06, z1 - .02), p(x + w/cols, o + .02, z1 - .04), p(x, o + .02, z1 - .04)]]), 'HeroPaint', GLASS[2]*1.2); s.box(x + .04, x + w/cols - .04, o, o + .01, z0 + .04, z1 - .04, 'Glazing', DEEP, (0, 1, 3, 4, 5))


def pair(s, us, z, r=.27, o=-.42):
    for u in us: s.box(u - r*1.45, u + r*1.45, o - r*1.45, o + r*1.45, FOOT, .30, 'HeroStone', LEDGE); t.turn(s.at(u, o), [(0, .29), (r*1.3, .29), (r*1.3, .42), (r, .6), (r*.88, z - .42), (r*1.4, z - .06), (r*1.4, z + .02), (0, z + .02)], 'HeroStone', LIGHT, 7)


def urn(s, u, z, o=.16): t.turn(s.at(u, o), [(.2, z), (.1, z + .14), (.29, z + .56), (.16, z + .8), (.19, z + .9), (0, z + 1.16)], 'HeroStone', LIGHT, 6)


def capital(s, u, z, r=.2, o=.07): t.turn(s.at(u, o), [(r*.92, z - .3), (r*1.5, z + .02), (r*1.5, z + .12), (0, z + .12)], 'HeroStone', LIGHT, 6)


def shaft(s, u, z0, z1, r=.18, o=.05): t.turn(s.at(u, o), [(0, z0 - .21), (r*1.35, z0 - .21), (r*1.35, z0 + .16), (r, z0 + .24), (r*.92, z1 - .30)], 'HeroStone', LIGHT, 6); capital(s, u, z1, r, o)


def dormer(s, m, z=29.05):
    h = (m, 1.0, z, z + 1.42, .5); win(s, h, parts=2, o=-.12); p = t.arch(m, 1.0, z + 1.42, .5, 10); g = np.linspace(0, pi, 11); q = [(m + .86*cos(k), z + 1.32 + .86*sin(k)) for k in g]
    s.plate([(m + .86, z - .02)] + q + [(m - .86, z - .02), (m - .5, z - .02)] + p + [(m + .5, z - .02)], -1.0, .09, 'HeroStone', LIGHT); q2 = [(m + 1.02*cos(k), z + 1.34 + 1.02*sin(k)) for k in g]; s.plate(q2 + q[::-1], -1.0, .22, 'HeroStone', LEDGE)
    s.box([m - 1.18, m + .84], [m - .84, m + 1.18], -.4, .215, z + 1.20, z + 1.36, 'HeroStone', LEDGE); s.box(m - .8, m + .8, -.02, .24, z - .2, z - .02, 'HeroStone', LEDGE); s.box([m - .66, m + .46], [m - .46, m + .66], -.02, .16, z - .5, z - .205, 'HeroStone', LEDGE); s.box(m - .55, m + .55, -1.3, -.30, z - .02, z + 1.0, 'HeroStone', SHADE*.4)


def gaps(s, lo, hi, M, up=0.):
    """The ledge under the zinc, open where the round gables stand."""
    e = [lo] + [x for m in sorted(M) for x in (m - .7, m + .7)] + [hi]; s.box(e[::2], e[1::2], -.45, .14, 30.03, 30.17 + up, 'HeroStone', LEDGE)


def wing(s, C, k):
    """One side part of the long front; C: its middle on s, k: which way is out (1 to the right)."""
    V = lambda v: C + k*v; lo, hi = sorted((V(19.0), V(HW))); narrow, big = (29.70, 41.62), ((22.0, 3.4), (26.2, 3.4), (33.9, 3.4), (38.1, 3.4), (45.87, 3.75))
    # upper windows between round columns
    H = [(V(v), 1.05, ROWS[0] - 1.45, ROWS[0], None) for v in narrow] + [(V(g + q), 1.56, 24.82, 27.65, None) for g in (24.1, 36.) for q in (-3.09, -1.03, 1.03, 3.09)] + [(V(45.87), 3.75, 24.82, 27.65, None)]
    t.wall(s, lo, hi, 24.4, 28.0, H, -.45, 0., 'HeroStone', STONE)
    for h in H:
        if h[1] == 1.05: small(s, h)
        else: grid(s, *h, 2 if h[1] < 2 else 4, 3, open_=.25)
    for g in (24.1, 36.):
        for q in (-4.05, -2.06, 0, 2.06, 4.05): shaft(s, V(g + q), 24.84, 27.95, .19)
    for g, w in ((24.1, 8.6), (36., 8.6), (45.87, 4.3)): s.box(V(g) - w/2, V(g) + w/2, -.02, .24, 24.58, 24.80, 'HeroStone', LEDGE)
    # the giant arches
    H = [(V(v), 1.05, z - 1.45, z, None) for v in narrow for z in ROWS[1:]]; n = len(H)
    for v, w in big: H += [(V(v), w, 5.50, 12.70, 1.62 if w < 3.6 else 1.75), (V(v), w, 14.12, 15.62, None), (V(v), w, 16.40, 24.0, 1.7 if w < 3.6 else 1.8)]
    t.wall(s, lo, hi, 4.15, 24.40, H, -.45, 0., 'HeroStone', STONE); [small(s, h) for h in H[:n]]
    for h in H[n:]:
        m, w, f, e, r = h; grid(s, *h, 4, 8 if e > 20 else 7 if e < 13 else 1)
        if r:
            p, q = t.arch(m, w, e, r, 10, .30), t.arch(m, w, e, r, 10); s.plate(p + q[::-1], 0., .10, 'HeroStone', LIGHT); s.plate([(m - .14, e - .05), (m + .14, e - .05), (m + .22, e + .38), (m - .22, e + .38)], -.02, .22, 'HeroStone', LIGHT)
            for x in [x for x in (m - w/2 - .22, m + w/2 + .22) if not any(0 < k*(V(g) - x) < .4 for g in (24.1, 36.))]: shaft(s, x, f + (.0 if f > 10 else .1), e - r, .17)
    for v, w in ((24.1, 8.6), (36., 8.6), (45.87, 4.5)):
        a, c = V(v) - w/2, V(v) + w/2; s.box(a, c, -.02, .16, 15.86, 16.05, 'HeroStone', LEDGE); s.box(a, c, -.02, .26, 16.05, 16.22, 'HeroStone', LEDGE); s.box(a, c, -.02, .16, 13.36, 13.60, 'HeroStone', LEDGE); s.box(a, c, -.02, .27, 13.60, 13.78, 'HeroStone', LEDGE); q = (np.arange(int(w/.42)) + .5)*.42; s.box(a + q - .09, a + q + .09, -.02, .12, 5.0, 5.42, 'HeroStone', LIGHT); s.box(a, c, -.02, .2, 5.40, 5.495, 'HeroStone', LEDGE)
    for v in (19.9, 24.1, 28.35, 31.8, 36., 40.25, 43.5, 48.2): urn(s, V(v), 4.82)
    for v in (20.05, 28.3, 31.7, 40.2, 43.45, 48.3): s.box(V(v) - .16, V(v) + .16, -.02, .05, 5.6, 24.2, 'HeroStone', LIGHT)
    # ledge, low top floor with round gables, sloping zinc
    t.wall(s, lo, hi, 27.99, 30.05, [(V(v), 1.04, 29.05, 30.05, None) for v in (24.09, 30.05, 36.06, 42.11)], -.45, 0., 'HeroStone', STONE); s.box(lo + .012, hi - .012, -.02, .20, 27.98, 28.14, 'HeroStone', LEDGE); s.box(lo + .012, hi - .012, -.02, .42, 28.14, 28.34, 'HeroStone', LEDGE); gaps(s, lo, hi, [V(v) for v in (24.09, 30.05, 36.06, 42.11)])
    for v in (24.09, 30.05, 36.06, 42.11): dormer(s, V(v))
    for v in (33.1, 45.4): t.turn(s.at(V(v), .12), [(.05, 4.8), (.05, 28.0)], 'HeroPaint', LEDGE, 6)
    pair(s, [V(v) for v in (48.35, 47.45, 43.85, 43.05, 41.1, 40.2, 36.65, 35.35, 31.8, 30.9, 28.3, 27.4, 24.75, 23.45, 20.8)], 4.15)


def middle(s, C):
    """The part in the middle, a little forward: four stacks of bow windows, two bays of four lights, a giant arch under the ornament."""
    W = 19.1; bays = [(-12., 2.27, 1.86), (0., 2.05, 1.72), (12., 2.27, 1.86)]
    top = [(C + q*17.75, .95, 28.95, 32.85, .47) for q in (-1, 1)] + [(C + q*5.95, .95, 28.95, 32.85, .47) for q in (-1, 1)] + [(C + q*3.45, .8, 28.95, 31.2, None) for q in (-1, 1)] + [(C, 3.8, 28.75, 33.5, 1.9)]
    lod = [(C + g + (i - 1.5)*p, 1.62, 28.85, 31.35, None) for g, p, _ in (bays[0], bays[2]) for i in range(4)]
    t.wall(s, C - W, C + W, 28.01, 32.04, [h for h in lod] + [(m, w, f, min(e, 32.05), None) for m, w, f, e, r in top], -.45, 0., 'HeroStone', STONE)
    for h in lod: s.box(h[0] - .83, h[0] + .83, -.46, -.42, h[2] - .02, h[3] + .02, 'HeroPaint', DEEP*1.6); s.box(h[0] - .5, h[0] + .5, -.44, -.40, h[2], h[3] - .5, 'Glazing', GLASS[1]*.6); s.box(h[0] - .05, h[0] + .05, -.44, -.36, h[2], h[3] - .4, 'HeroPaint', FRAME)
    for g in (-12., 12.): [shaft(s, C + g + (i - 2)*2.27, 28.86, 31.45, .20, -.05) for i in range(5)]; s.box(C + g - 4.7, C + g + 4.7, -.02, .20, 31.62, 31.80, 'HeroStone', LEDGE); s.box(C + g - 4.7, C + g + 4.7, -.45, .34, 31.80, 32.06, 'HeroStone', LEDGE)
    for q in (-1, 1):                                        # the wavy edge above the four lights
        for i in range(4): m = C + q*12. + (i - 1.5)*2.27; s.plate([(m + 1.0*cos(g), 32.05 + (.30 + .38*(i in (1, 2)))*sin(g)) for g in np.linspace(0, pi, 9)], -.35, .12, 'HeroStone', LEDGE)
        for x in (17.75, 5.95):                              # round gables over the bow windows
            m = C + q*x; s.box(m - 1.62, m + 1.62, -.45, .0, 32.04, 32.45, 'HeroStone', STONE) if 0 else None
            g = np.linspace(0, pi, 13); o = [(m + 1.45*cos(k), 32.55 + 1.35*sin(k)) for k in g]; p = t.arch(m, .95, 32.85, .47, 10); s.plate([(m + 1.45, 32.04)] + o + [(m - 1.45, 32.04), (m - .475, 32.04)] + p + [(m + .475, 32.04)], -.45, .05, 'HeroStone', STONE); o2 = [(m + 1.62*cos(k), 32.55 + 1.52*sin(k)) for k in g]; s.plate(o2 + o[::-1], -.45, .24, 'HeroStone', LEDGE)
            s.box([m - 1.85, m + 1.43], [m - 1.43, m + 1.85], -.45, .235, 32.35, 32.56, 'HeroStone', LEDGE); win(s, (m, .95, 28.95, 32.85, .47), parts=2, bar=.08, o=-.22); s.box(m - .48, m + .48, -.32, -.02, 31.1, 31.5, 'HeroStone', LIGHT)
            s.box([m - .82, m + .54], [m - .54, m + .82], -.02, .12, 28.95, 32.2, 'HeroStone', LIGHT)
    # the raised middle with the giant arch
    r0 = [(C, 3.8, 32.05, 33.5, 1.449)]; Z = 34.35; p = [(C + 1.9*cos(g), 31.6 + 1.9*sin(g)) for g in np.linspace(pi - .2392, .2392, 15)]
    s.plate([(C - 4.45, 32.04), (C - 1.846, 32.04)] + p[1:-1] + [(C + 1.846, 32.04), (C + 4.45, 32.04), (C + 4.45, Z), (C - 4.45, Z)], -.45, 0., 'HeroStone', STONE)
    s.box([C - 7.6, C + 7.35], [C - 7.35, C + 7.6], -4., -.02, 32.04, Z, 'HeroStone', STONE); s.box(C - 7.58, C + 7.58, -4.6, -.46, 32.0, Z - .02, 'HeroStone', STONE*.97); s.box(C - 7.7, C + 7.7, -4.7, .16, Z, Z + .18, 'HeroStone', LEDGE); s.box(C - 7.85, C + 7.85, -4.85, .32, Z + .18, Z + .36, 'HeroStone', LEDGE)
    grid(s, C, 3.8, 28.75, 33.5, 1.9, 6, 7, open_=0.); q0, q1 = t.arch(C, 3.8, 33.5, 1.9, 14, .34), t.arch(C, 3.8, 33.5, 1.9, 14); s.plate(q0 + q1[::-1], 0., .16, 'HeroStone', LIGHT)
    for q in (-1, 1): small(s, (C + q*3.45, .8, 28.95, 31.2, None)); shaft(s, C + q*2.2, 28.8, 31.6, .2)
    # the ornament
    s.box(C - 2.15, C + 2.15, -1.5, .10, Z + .35, 36.6, 'HeroStone', STONE); s.box(C - 2.35, C + 2.35, -1.7, .30, 36.6, 36.82, 'HeroStone', LEDGE); s.plate([(C + 2.0*cos(g), 36.8 + 1.15*sin(g)) for g in np.linspace(0, pi, 13)], -1.2, .12, 'HeroStone', LIGHT); s.disc(C, 35.75, .62, .0, .24, 'HeroStone', LIGHT, 16); s.disc(C, 35.75, .42, .0, .33, 'HeroStone', LEDGE, 14)
    for q in (-1, 1): s.plate([(C + q*x, z) for x, z in ((2.14, Z + .35), (3.3, Z + .35), (3.2, Z + .75), (2.75, Z + .95), (2.45, Z + 1.5), (2.14, Z + 2.1))][::q], -.9, .06, 'HeroStone', LIGHT); urn(s, C + q*2.05, 36.8, -.5)
    t.turn(s.at(C, -.5), [(0, 37.8), (.5, 37.85), (.42, 38.1), (.22, 38.2), (.42, 38.45), (.44, 38.7), (.25, 38.92), (.1, 39.05), (0, 39.1)], 'HeroStone', LIGHT, 10)
    # arched windows, tall lights, plain row, tall lights
    H = []
    for g, p, w in bays:
        for i in range(4): m = C + g + (i - 1.5)*p; H += [(m, w, 5.50, 12.90, w/2), (m, w, 13.95, 15.30, None), (m, w, 16.40, 24.10, w/2), (m, w*.76, 25.30, 27.55, w*.38)]
    for q in (-17.75, -5.95, 5.95, 17.75): H += [(C + q, 1.05, z - 1.35, z, None) for z in (15.2, 12.55, 9.75, 7.0)]
    t.wall(s, C - W, C + W, 4.15, 28.01, H, -.45, 0., 'HeroStone', STONE)
    for h in H:
        m, w, f, e, r = h
        if w == 1.05: small(s, h)
        elif 25 < f < 26: win(s, h, frame=WHITE, parts=2); frame(s, h, .14, .06); s.box(m - w/2 - .2, m + w/2 + .2, -.02, .14, f - .16, f - .01, 'HeroStone', LEDGE)
        else:
            grid(s, *h, 2, 8 if e > 20 else 7 if e < 13 else 1, open_=.3)
            if r: p, q = t.arch(m, w, e, r, 8, .15), t.arch(m, w, e, r, 8); s.plate(p + q[::-1], 0., .09, 'HeroStone', LIGHT); s.plate([(m - .5, e + .18), (m, e + .05), (m + .5, e + .18), (m, e + .62)], -.02, .13, 'HeroStone', LIGHT)
    for g, p, w in bays:
        for i in range(5):
            u = C + g + (i - 2)*p
            for z0, z1 in ((5.5, 12.0), (16.4, 23.2)): shaft(s, u, z0, z1, .15)
        a, c = C + g - 2*p - .3, C + g + 2*p + .3
        for z, d in ((15.95, .26), (13.4, .26), (24.72, .2)): s.box(a, c, -.02, d*.6, z - .16, z, 'HeroStone', LEDGE); s.box(a, c, -.02, d, z, z + .17, 'HeroStone', LEDGE)
        k = int((c - a)/.5); q = a + (np.arange(k) + .5)*(c - a)/k; s.box(q - .09, q + .09, -.02, .12, 5.0, 5.42, 'HeroStone', LIGHT); s.box(a, c, -.02, .2, 5.40, 5.495, 'HeroStone', LEDGE); [urn(s, x, 4.82) for x in (a, C + g, c)]
    s.box(C - W, C + W, -.02, .22, 28.02, 28.2, 'HeroStone', LEDGE); s.box(C - W, C + W, -.02, .40, 28.2, 28.4, 'HeroStone', LEDGE)
    for q in (-17.75, -5.95, 5.95, 17.75): bow(s, C + q)
    pair(s, [C + v for v in (-18.6, -17.0, -14.8, -14.0, -10., -9.2, -6.9, -5.0, -2.5, -1.6, 1.6, 2.5, 5.0, 6.9, 9.2, 10., 14., 14.8, 17., 18.6)], 4.15)
    s.box([C - W + .008, C + W - .45], [C - W + .45, C + W - .008], -.9, -.44, 4.15, 32.05, 'HeroStone', STONE)


def bow(s, m):
    """A stack of four bow windows on a tapering foot: three sides of an eight-cornered body."""
    Q = [(-1.72, 0.), (-.75, 1.02), (.75, 1.02), (1.72, 0.)]; pt = lambda e, k: [s.at(m + x*e + 0., y*k) for x, y in Q]; ring = lambda e, k, z0, z1, tone: b.prism([tuple(p) for p in pt(e, k)] + [tuple(s.at(m + 1.72*e, -.2)), tuple(s.at(m - 1.72*e, -.2))], z0, z1, 'HeroStone', tone, below=True)
    P_ = pt(1., 1.); S = [Side(P_[i], P_[i + 1]) for i in range(3)]; tops = [27.30 - P*i for i in range(4)]
    for s2 in S:
        w = .80; H = [(s2.L/2, w, e - 1.5, e, w/2) for e in tops[::-1]]; t.wall(s2, 0, s2.L, 16.2, 28.2, H, -.26, 0., 'HeroStone', LIGHT)
        for h in H: win(s2, h, parts=2, o=-.16, curtain=0); s2.box(.06, s2.L - .06, -.02, .13, h[2] - .18, h[2] - .02, 'HeroStone', LEDGE); s2.box(.06, s2.L - .06, -.02, .10, h[3] - .46, h[3] - .36, 'HeroStone', LEDGE) if 0 else None
    for e, k, z0, z1, tone in ((.30, .25, 14.62, 14.95, LEDGE), (.55, .5, 14.92, 15.3, LIGHT), (.80, .78, 15.28, 15.72, LIGHT), (1.08, 1.12, 15.70, 15.95, LEDGE), (1.16, 1.22, 15.94, 16.22, LEDGE), (1.08, 1.10, 28.18, 28.42, LEDGE), (1.16, 1.24, 28.40, 28.62, LEDGE), (1.02, 1.04, 28.60, 28.92, LIGHT)): ring(e, k, z0, z1, tone)
    for z in tops[1:]: ring(1.05, 1.07, z + .42, z + .58, LEDGE)


def end(s, near):
    """A narrow end; near: where the street is on s (0 or its length)."""
    V = lambda d: abs(near - d); H = [(V(d), .95, z - 1.55, z, None) for d in (7.1, 9.8, 12.4, 15.2) for z in [26.5 - P*k for k in range(7)]]
    t.wall(s, 0, s.L, FOOT, 27.7, H, -.45, 0., 'HeroStone', STONE); [small(s, h, feet=False) for h in H]
    for z in (24.25, 15.7, 13.2, 8.2): s.box(.012, s.L - .012, -.02, .10, z - .14, z, 'HeroStone', LEDGE); s.box(.012, s.L - .012, -.02, .17, z, z + .12, 'HeroStone', LEDGE)
    s.box(.012, s.L - .012, -.02, .2, 4.35, 4.62, 'HeroStone', LEDGE); t.wall(s, 0, s.L, 27.70, 30.05, [(V(d), 1.04, 28.75, 30.05, None) for d in (7.3, 11.1, 15.0)], -.45, 0., 'HeroStone', STONE); s.box(.012, s.L - .012, -.02, .2, 27.7, 27.86, 'HeroStone', LEDGE); s.box(.012, s.L - .012, -.02, .36, 27.86, 28.05, 'HeroStone', LEDGE); gaps(s, 0, s.L, [V(d) for d in (7.3, 11.1, 15.0)], -.006)
    for d in (3.45, DL - .5):
        z = np.arange(FOOT + 3.5, 27.2, .62); e = np.where(np.arange(len(z)) % 2, .42, .26); s.box(V(d) - e, V(d) + e, -.02, .07, z, z + .5, 'HeroStone', LIGHT)
    for d in (7.3, 11.1, 15.0): dormer(s, V(d), 28.75)
    s.plate([(x + V(5.3), z) for x, z in ((-.5, 25.), (.5, 25.), (.5, 26.6), (0, 27.1), (-.5, 26.6))], -.02, .05, 'HeroStone', LIGHT)


def longhouse():
    x0, x1 = XC - HW, XC + HW; front = Side((x0, 0.), (x1, 0.)); back = Side((x1, DL), (x0, DL)); k = .006; E, WE = Side((x1 + k, k), (x1 + k, DL - k)), Side((x0 - k, DL - k), (x0 - k, k)); mid = Side((x0, -.45), (x1, -.45))
    b.box(x0 + .44, x1 - .44, .44, DL - .44, 4.4, 30.1, 'HeroStone', STONE*.9); b.box(x0 + .44, x1 - .44, 3.4, DL - .44, FOOT, 4.42, 'HeroStone', SHADE*.6); wing(front, HW, 1); wing(front, HW, -1); middle(mid, HW); end(E, 0.); end(WE, DL - 2*k)
    # the walk behind the columns
    s = Side((x0 + .3, 3.4), (x1 - .3, 3.4)); front.box(.01, 2*HW - .01, -3.5, -.01, FOOT, .02, 'HeroStep', LEDGE*.8); front.box(.01, 2*HW - .01, -3.45, .06, 4.12, 4.42, 'HeroStone', LEDGE*.9); front.box(.0, 2*HW, -.02, .30, 4.40, 4.62, 'HeroStone', LEDGE); front.box(.0, 2*HW, -.02, .46, 4.62, 4.84, 'HeroStone', LEDGE); mid.box(HW - 19.08, HW + 19.08, -.3, .10, 4.10, 4.42, 'HeroStone', LEDGE); mid.box(HW - 19.2, HW + 19.2, -.02, .24, 4.42, 4.64, 'HeroStone', LEDGE); mid.box(HW - 19.3, HW + 19.3, -.02, .38, 4.64, 4.83, 'HeroStone', LEDGE)
    n = 24; p = (s.L - .8)/n
    for i in range(n): a = .4 + i*p; glass(s, a + .35, a + p - .35, .25, 3.4, .03, DEEP*2 if i % 3 else GLASS[0]*.6); s.box(a + .3, a + p - .3, -.02, .08, [.1, 2.65, 3.38], [.25, 2.75, 3.5], 'HeroPaint', FRAME); s.box([a + .3, a + p/2 - .05, a + p - .38], [a + .38, a + p/2 + .05, a + p - .3], -.02, .075, .1, 3.5, 'HeroPaint', FRAME)
    for x in ((0., .9), (2*HW - .9, 2*HW)): front.box(*x, -3.45, -.35, FOOT, 4.15, 'HeroStone', STONE) if 0 else None
    # the back: rows of plain windows
    H = [(2.6 + 3.55*i, 1.3, z - 1.55, z, None) for i in range(27) for z in [26.9 - P*k for k in range(9)]]; back.box(0, back.L, -.45, 0., FOOT, 30.05, 'HeroStone', STONE); m = np.array([h[0] for h in H]); f = np.array([h[2] for h in H]); back.box(m - .74, m + .74, -.02, .03, f - .08, f + 1.63, 'HeroPaint', LIGHT, (0, 1, 3, 4, 5)); back.box(m - .65, m + .65, -.02, .04, f, f + 1.55, 'Glazing', GLASS[1]*.8, (0, 1, 3, 4, 5)); back.box(m - .04, m + .04, -.02, .055, f, f + 1.55, 'HeroPaint', WHITE, (0, 1, 3, 4, 5))
    for z in (28.0, 30.03): back.box(0, back.L, -.02, .2, z, z + .15, 'HeroStone', LEDGE)
    # roofs
    for a, c in ((x0, XC - 19.0), (XC + 19.0, x1)): t.steep([(a, 0.), (c, 0.), (c, DL), (a, DL)], 30.10, 32.4, 2.0, 'HeroRoof', SLOPE, FLAT)
    M = (XC - 19.1, XC + 19.1); b.box(M[0] + .02, M[1] - .02, -.02, DL - .012, 30.0, 32.10, 'HeroStone', STONE*.97); b.box(M[0] + .1, M[1] - .1, .1, DL - .1, 32.09, 32.2, 'HeroStone', FLAT)
    c = (XC, 11.0); t.turn(c, [(0, 32.1), (8.05, 32.1), (8.05, 33.0), (8.25, 33.05), (8.25, 33.3), (0, 33.3)], 'HeroStone', LEDGE, 48); dome(c, 7.9, 33.2, 9.1, 12); finial(c, 42.2, .42, 2.1)


def roads():
    """The gap between the two houses is closed by a low wall at the back."""
    b.box(XC + HW - .1, XT - HT + .1, 17., 17.4, FOOT, 5.2, 'HeroStone', SHADE)


def lay(): longhouse(); tower(); roads()


def hull():
    mason.hull.clear(); r = lambda x0, x1, y0, y1, z0, z1: mason.hull_prism([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z0, z1); x0, x1 = XC - HW, XC + HW
    r(x0, x1, 3.4, DL, FOOT, 4.2); r(x0, x1, 0., DL, 4.15, 30.1); r(XC - 19.1, XC + 19.1, -.5, 3., 4.15, 32.2); r(x0 + 1.2, x1 - 1.2, 1.2, DL - 1.2, 30.0, 32.3); r(x0, x1, -.1, 3.5, FOOT, .05); r(XC - 7.6, XC + 7.6, -.45, 4.2, 32.1, 34.6); r(XC - 2.2, XC + 2.2, -.4, 1.1, 34.5, 37.6)
    for v in (48., 43.45, 40.65, 36., 31.4, 27.9, 24.1): [r(XC + q*v - .75, XC + q*v + .75, .1, .85, FOOT, 4.2) for q in (-1, 1)]
    for v in (17.8, 14.4, 9.6, 5.95, 2.05): [r(XC + q*v - .75, XC + q*v + .75, -.4, .4, FOOT, 4.2) for q in (-1, 1)]
    for q in (-17.75, -5.95, 5.95, 17.75): m = XC + q; mason.hull_prism([(m - 1.8, -.4), (m - .8, -1.5), (m + .8, -1.5), (m + 1.8, -.4), (m + 1.8, .3), (m - 1.8, .3)], 15.6, 28.8); r(m - 1.5, m + 1.5, -.45, .3, 32., 33.9)
    for z0, z1, a in ((32.1, 35.6, 8.4), (35.5, 38.6, 7.6), (38.5, 41., 5.4), (40.9, 42.6, 2.6)): mason.hull_prism(oct(XC, 11., a), z0, z1)
    r(XT - HT, XT + HT, YT, YT + DT, FOOT, 41.5)
    for sx in (-1, 1):
        for y in (YT + U2, YT + DT - U2): x = XT + sx*U1; mason.hull_prism(oct(x, y, A + .1), 10.6, 40.4); mason.hull_prism(oct(x, y, A - .05), 40.3, 45.1); mason.hull_prism(oct(x, y, 2.1), 45., 47.6); mason.hull_prism(oct(x, y, 1.0), 47.5, 49.4)
    cy = YT + 16.2; r(XT - 7.5, XT + 7.5, cy - 7.5, cy + 7.5, 41.4, 48.1); r(XT - 7., XT + 7., YT + 1.2, YT + DT - 1.2, 41.4, 43.)
    for z0, z1, a in ((48., 50.6, 6.1), (50.5, 53., 5.), (52.9, 54.6, 3.), (54.5, 57., .8)): mason.hull_prism(oct(XT, cy, a), z0, z1)
    r(XT - 4.2, XT + 4.2, YT - 1.75, YT + .1, FOOT, 1.)
    for i in range(6): u = YT + 1.; r(XT - HT - .1, XT + HT + .1, YT - .4, YT + 1., FOOT, 10.9) if i == 0 else None
    r(XT + HT - .1, XT + HT + .4, YT, YT + DT, FOOT, 10.9); r(XC + HW - .1, XT - HT + .1, 17., 17.6, FOOT, 5.2)


def outline(): x0, x1 = XC - HW, XT + HT; g = XC + HW, XT - HT; return [(x0, 0.), (XC - 19.1, 0.), (XC - 19.1, -.6), (XC + 19.1, -.6), (XC + 19.1, 0.), (g[0], 0.), (g[0], 17.), (g[1], 17.), (g[1], YT), (XT - 4.4, YT), (XT - 4.4, YT - 1.8), (XT + 4.4, YT - 1.8), (XT + 4.4, YT), (x1, YT), (x1, YT + DT), (g[1], YT + DT), (g[1], 17.4), (g[0], 17.4), (g[0], DL), (x0, DL)]
