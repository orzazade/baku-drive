"""Government House in Baku, laid out from four photographs of the front and west and one of the back (README.md, "How the sizes were found").
x to the right along the avenue front, y to the back, z up from the paving; metres; zero in the middle of the plan, like the old model."""
import numpy as np
from math import sin, cos, pi, tau, sqrt
import mason as m
from mason import (wall, window, around, moulding, boxes, box, turned, column, solid, slab, flat, rib, tube, at, rect, arch, point, hexagon, disc, grow, lin, trim, rng)

TX, TF, TB = 40.1, -21.5, 24.2          # middles of the towers: left and right, front, back
S = 8.45                                 # half a tower shaft
IRON, WHITE, BLACK = lin('2a2725'), lin('c9c8c2'), lin('17181a')
PLASTIC = [lin(c) for c in ('d4d2ca', 'c6c2b6', 'b9b8b4')]
ROOF = 42.1


# --- small parts ----------------------------------------------------------------------------------------------------------------------------
def dentils(u0, u1, d, z0, z1, pitch=.36, w=.20, out=.17):
    n = max(1, int((u1 - u0)/pitch)); u = u0 + (np.arange(n) + .5)*(u1 - u0)/n
    boxes(np.stack([u, np.full(n, d + out/2), np.full(n, (z0 + z1)/2)], 1), (w, out, z1 - z0), bevel=.02)

def corbels(u0, u1, d, z0=21.50, z1=21.97, out=.21):
    frieze(u0 - out, u1 + out, z0, z1, d + out, .50, out - .01, True)
    for s, u in ((-1, u0), (1, u1)): pass

def balusters(u0, u1, d, z0, z1, pitch=.24):
    """A row of small turned posts between two rails."""
    n = max(1, int((u1 - u0)/pitch)); u = u0 + (np.arange(n) + .5)*(u1 - u0)/n; h = z1 - z0 - .26; z = z0 + .12
    box(u0, u1, d - .13, d + .13, z0, z + .02, bevel=.015); box(u0, u1, d - .15, d + .15, z1 - .15, z1, bevel=.02)
    turned(u, np.full(n, d), [(.080, z), (.088, z + h*.36), (.046, z + h*.76), (.080, z + h)], 6 if z < 20 else 5, False)

def hexwindow(u, z, d, r=.70, proud=.09, deep=.34):
    h = hexagon(u, z, r); around(h, [(0, -deep), (0, 0)], d, skip_foot=False, clean=.86); around(h, [(0, 0), (0, proud*.6), (.09, proud*.6), (.12, proud), (.25, proud), (.28, 0)], d, skip_foot=False)
    window(h, d - .2, cols=(.5,), bars=(), frame=.07, foot=True)
    return h

def frieze(u0, u1, z0, z1, d, pitch=.30, deep=.07, round_=False):
    """A band of small pointed niches, like a row of teeth."""
    n = max(1, round((u1 - u0)/pitch)); p = (u1 - u0)/n; keep = [i for i in range(n) if not round_ or deep < (i + .5 - .29)*p < (n - .58)*p - deep]          # solid where the next side comes round the corner
    H = [arch(u0 + (i + .5)*p, p*.29, z0 - .05, z1 - .08 - p*.29, 4) if round_ else point(u0 + (i + .5)*p, p*.74, z0 - .05, z1 - (z1 - z0)*.18, 3) for i in keep]
    wall(u0, u1, z0, z1, d, H, bevel=None, course=z1 - z0, length=(p*4, p*6), joint=False)
    for h in H: around([(x, max(z, z0)) for x, z in h], [(0, -deep), (0, 0)], d, stone=9, clean=.8)
    e = [u0] + [x for h in H for x in (min(q[0] for q in h), max(q[0] for q in h))] + [u1]
    if round_: e[-1] = u1 - deep; m.under([(u1 - deep, u1)], d - deep, d, z0 + .002)           # a hair higher: the next side may cover this corner too
    m.under([(a, b) for a, b in zip(e[::2], e[1::2])], d - deep, d, z0); m.under([(u0, u1)], d - deep, d, z1, True)
    for u, q in ((u0 + .012, 3), (u1 - .012, 1)):                                              # behind the face of the next side, where there is one
        with at(u, 0, q): flat(rect(-(d - deep/2) if q == 1 else d - deep/2, deep, z0, z1), 0, tone=m.TRIM*.8)
    flat(rect((u0 + u1)/2, u1 - u0, z0, z1), d - deep, tone=m.TRIM*(.8 if round_ else .62))

def lampbox(u, d, z, s=.16): box(u - s, u + s, d, d + .16, z, z + .10, mat='HeroPaint', tone=PLASTIC[0]*.8, bevel=.01)
def spot(u, d, z, r=.15):
    """A round floodlight on its bracket, as they stand in rows on the ledges: a dark can with fins, a bright rim, glass set back, tipped up a little."""
    lift = .16; q = lambda t: (u, d + t, z + .24 + t*lift); m.tube([q(-.20), q(-.19), q(-.02), q(.0), q(.10)], [r*.45, r*.72, r*.80, r, r], 12, tone=BLACK*1.4)
    m.tube([q(.095), q(.112)], [r*1.07, r*1.07], 12, tone=lin('6b6c6c')); m.tube([q(.108), q(.114)], r*.90, 12, tone=lin('34393d'))
    for s in (-1, 1): box(u + s*(r + .022) - .008, u + s*(r + .022) + .008, d - .03, d + .03, z, z + .27, mat='HeroPaint', tone=BLACK*2, bevel=0)
    box(u - r - .03, u + r + .03, d - .035, d + .035, z - .01, z + .012, mat='HeroPaint', tone=BLACK*2, bevel=0)

def strip(u, d, z, w=1.3): box(u - w/2, u + w/2, d, d + .07, z + .02, z + .08, mat='HeroPaint', tone=PLASTIC[1]*.8, bevel=0)

def cooler(u, d, z, w=.86, h=.62, dp=.32, stand=True, turn=0):
    """The outside half of an air conditioner."""
    t = PLASTIC[rng.integers(3)]*rng.uniform(.75, 1); box(u - w/2, u + w/2, d - dp/2, d + dp/2, z + .08, z + .08 + h, mat='HeroPaint', tone=t, bevel=.025)
    f = d + dp/2; c = (u - w*.14, z + .08 + h/2); R = h*.40
    put_disc(c, R, f + .002, BLACK*1.5)
    for q in (.35, .62, .9): rib(disc(*c, R*q, 14), .014, f + .004, .012, 'HeroPaint', t*.8, True)
    for a in range(4): rib([(c[0] - R*cos(a*pi/4), c[1] - R*sin(a*pi/4)), (c[0] + R*cos(a*pi/4), c[1] + R*sin(a*pi/4))], .012, f + .004, .010, 'HeroPaint', t*.8)
    for s in (-1, 1): box(u + s*w*.36 - .03, u + s*w*.36 + .03, d - dp/2, d + dp/2, z, z + .08, mat='HeroPaint', tone=BLACK*2, bevel=.005)

def put_disc(c, r, d, tone, n=20, mat='HeroPaint'): flat(disc(*c, r, n), d, mat, tone)

def rosette(u, z, r, d):
    """Carved disc in the terrace wall: a rope ring, and a net of eight rays."""
    t = trim(1)[0]*1.06; put_disc((u, z), r, d + .012, t*.97, 32, 'HeroStone')
    a = np.linspace(0, tau, 41)
    m.around(disc(u, z, r*.80, 32), [(0, .012), (.02, .035), (r*.10, .05), (r*.16, .032), (r*.22, .04), (r*.28, 0)], d, skip_foot=False, tone=t)
    for k in range(8):
        w = k*tau/8; p = lambda q, s: (u + r*q*cos(w + s), z + r*q*sin(w + s))
        rib([p(.12, 0), p(.44, .30), p(.76, 0)], .05, d + .01, .018, tone=t); rib([p(.12, 0), p(.44, -.30), p(.76, 0)], .05, d + .01, .021, tone=t); rib([p(.44, .30), p(.70, .39)], .045, d + .01, .015, tone=t)
    rib(disc(u, z, r*.13, 10), .05, d + .01, .06, tone=t, closed=True)

def emblem(u, z, r, d):
    """The arms on the tribune: an eight-pointed star in a shield ring, a flame in the middle, ears and oak leaves below."""
    t = m.TRIM*1.04
    m.around(disc(u, z, r*.86, 40), [(0, .03), (.03, .12), (r*.12, .13), (r*.15, .02)], d, skip_foot=False, tone=t); put_disc((u, z), r*.88, d + .03, t*.93, 40, 'HeroStone')
    for k in range(8):
        w = pi/2 + k*tau/8; tip = (u + r*.84*cos(w), z + r*.84*sin(w)); a, b = [(u + r*.44*cos(w + s*tau/16), z + r*.44*sin(w + s*tau/16)) for s in (1, -1)]
        solid([(u, z), b, tip, a], d + .03, d + .09, tone=t); rib([a, tip, b], .05, d + .085, .04, tone=t); put_disc((u + r*.66*cos(w + tau/16), z + r*.66*sin(w + tau/16)), r*.06, d + .055, t, 10, 'HeroStone')
    put_disc((u, z), r*.36, d + .10, t*.95, 24, 'HeroStone'); m.around(disc(u, z, r*.34, 24), [(0, .09), (.02, .15), (r*.07, .15), (r*.09, .09)], d, skip_foot=False, tone=t)
    f = [(0, -.26), (.13, -.18), (.17, -.04), (.10, .06), (.09, .16), (.03, .09), (0, .30), (-.05, .12), (-.10, .18), (-.12, .04), (-.17, -.05), (-.12, -.19)]; solid([(u + r*x, z + r*y) for x, y in f], d + .10, d + .17, tone=t)
    for s in (-1, 1):
        for k in range(9):
            w = -pi/2 + s*(.12 + k*.135); c = (u + r*1.02*cos(w), z + r*1.02*sin(w)); v = w + s*pi/2*.75
            solid([(c[0] - .05*r*cos(v), c[1] - .05*r*sin(v)), (c[0] + .05*r*sin(v)*s, c[1] - .05*r*cos(v)*s), (c[0] + .15*r*cos(v), c[1] + .15*r*sin(v)), (c[0] - .05*r*sin(v)*s, c[1] + .05*r*cos(v)*s)], d, d + .10, tone=t)

def grille(poly, d, step=.42):
    """An iron gate: upright bars, cross bars, rings and lozenges, cut to the arch."""
    p = grow(poly, -.04); lo, hi = p.min(0), p.max(0); q = [tuple(x) for x in p]
    def span(ax, v):
        c = [a[1 - ax] + (v - a[ax])/(b[ax] - a[ax])*(b[1 - ax] - a[1 - ax]) for a, b in zip(q, q[1:] + q[:1]) if (a[ax] - v)*(b[ax] - v) <= 0 and a[ax] != b[ax]]
        return (min(c), max(c)) if len(c) > 1 else (0, 0)
    m.around(p, [(-.07, 0), (-.07, .05), (0, .05), (0, 0)], d, 'HeroPaint', skip_foot=False, tone=IRON)
    n = round((hi[0] - lo[0])/step); us = np.linspace(lo[0], hi[0], n + 1)[1:-1]; k = round((hi[1] - lo[1])/step); zs = np.linspace(lo[1], hi[1], k + 1)[1:-1]
    for i, u in enumerate(us): a, b = span(0, u); box(u - .018, u + .018, d, d + .04, a, b, mat='HeroPaint', tone=IRON, bevel=.004)
    for z in zs: a, b = span(1, z); box(a, b, d + .005, d + .035, z - .016, z + .016, mat='HeroPaint', tone=IRON, bevel=.004)
    c = (lo[0] + hi[0])/2; box(c - .06, c + .06, d - .01, d + .06, lo[1], span(0, c)[1], mat='HeroPaint', tone=IRON, bevel=.01)
    for i in range(len(us) + 1):
        for j in range(len(zs) + 1):
            u, z = lo[0] + (i + .5)*(hi[0] - lo[0])/n, lo[1] + (j + .5)*(hi[1] - lo[1])/k; a, b = span(0, u); s = step*.36
            if z + s > b: continue
            rib(disc(u, z, s, 6) if (i + j) % 2 else [(u - s, z), (u, z - s), (u + s, z), (u, z + s)], .024, d + .01, .02, 'HeroPaint', IRON, True)

def rail(u0, u1, d, z, h=.85):
    n = max(2, round((u1 - u0)/.13)); us = np.linspace(u0, u1, n + 1)
    boxes(np.stack([us, np.full(n + 1, d), np.full(n + 1, z + h/2)], 1), (.018, .018, h), 'HeroPaint', IRON, .003)
    for q in (.08, h - .16, h): box(u0, u1, d - .02, d + .02, z + q - .015, z + q + .015, mat='HeroPaint', tone=IRON, bevel=.004)

def steps(u0, u1, d0, z0, z1, n, tread=.32, mat='HeroStep', close=True):
    """A flight that comes down towards the viewer from (d0, z1)."""
    h = (z1 - z0)/n
    for i in range(n): box(u0, u1, d0 + (i - (0 if close else .3))*tread, d0 + (i + 1)*tread, z0 if close else z1 - (i + 1.2)*h, z1 - i*h - h*0, mat=mat, tone=m.tones(1, .2)[0]*.98, bevel=.02)


# --- a tower ----------------------------------------------------------------------------------------------------------------------------------
Z0, Z1, Z2, Z3 = 11.05, 23.0, 34.7, 46.5     # floors: arcade, second, third; cornice under the parapet

def spire(u, d, z):
    q = sqrt(2); turned(u, d, [(.0, z), (.80*q, z + .001), (.80*q, z + 1.12), (.62*q, z + 1.26), (.44*q, z + 1.50), (.24*q, z + 1.56)], 4); t = trim(1)[0]*1.02
    turned(u, d, [(.24, z + 1.50)] + [(.56*cos(a), z + 2.10 + .56*sin(a)) for a in np.linspace(-1.1, 1.05, 8)] + [(.27, z + 2.64), (.31, z + 2.70), (.31, z + 2.78)], 18, False, tone=t)
    turned(u, d, [(.20, z + 2.765), (.355, z + 2.77), (.175, z + 5.38), (.10, z + 5.55), (.0, z + 5.62)], 8, tone=t*.98)

def merlons(u0, u1, d, z, n, thick=.34, tall=1.15, ball=.13):
    """The wave of small horns with a ball on each."""
    p = (u1 - u0)/n; x = lambda f: u0 + f*p
    line = [(u1, z), (u0, z)][::-1]
    top = []
    for i in range(n):
        c = i + .5
        for f, h in ((-.5, .20), (-.40, .215), (-.30, .27), (-.22, .36), (-.15, .50), (-.105, .68), (-.10, .80), (.10, .80), (.105, .68), (.15, .50), (.22, .36), (.30, .27), (.40, .215)): top.append((x(c + f), z + h*tall/1.05))
    top.append((u1, z + .20*tall/1.05))
    for i in range(n):          # each horn its own stone
        solid([(x(i), z), (x(i + 1), z)] + top[i*13:i*13 + 14][::-1], d - thick/2, d + thick/2)
    us = np.array([x(i + .5) for i in range(n)]); zz = z + .80*tall/1.05 + ball*.75
    turned(us, np.full(n, d), [(ball*cos(a), zz + ball*sin(a)) for a in np.linspace(-1.2, 1.5, 5)], 8, False)

def screen(poly_holes, u0, u1, z0, z1, d, thick=.95, drips=(), inside=True, **k):
    wall(u0, u1, z0, z1, d, poly_holes, drips=drips, **k)
    if inside: wall(u0, u1, z0, z1 + .05, d - thick, poly_holes, bevel=None, back=True, tint=.93, course=1.0, length=(1.2, 2.4))

def big_window(uc, d, z0, z1, kind, lunette=None, w=2.65):
    """The tall window in the inner wall: a flat frame with a carved band, and a half-round light above."""
    if kind == 'arch': p = point(uc, w, z0, z1, 8, 58, .92)
    else: p = rect(uc, w, z0, z1)
    H = [p]
    around(p, [(0, -.30), (0, 0)], d, skip_foot=True, clean=.9); window(p, d - .16, cols=(.26, .5, .74) if kind == 'arch' else (.33, .67), bars=(.24, .50, .76) if kind == 'arch' else (.52,), frame=.09, sash=.06, wood=m.WOOD*1.25)
    top = z1 + (.95 if kind == 'arch' else 1.75); q = rect(uc, w + 1.0, z0, top)
    around(q, [(0, 0), (0, .06), (.08, .10), (.22, .10), (.24, .16), (.34, .16), (.36, 0)], d, stone=1.4)
    frieze(uc - w/2 - .30, uc + w/2 + .30, top - .48, top - .20, d + .035, .27, .05)
    if lunette:
        zc, r = lunette; h = arch(uc, r, zc, zc + .02, 18); around(h, [(0, -.30), (0, 0)], d, skip_foot=False, clean=.9); window(h, d - .16, cols=(.33, .67), bars=(), frame=.08, sash=.05, wood=m.WOOD*1.25); H.append(h)
    return H

def tower(x, y, open_, sx, back):
    """open_: quarter turns that stand free. sx: +1 when the outer side is to the right. back: the quarter turn that leans on the house."""
    F = -1 if y < 0 else 1; court = 3 if sx > 0 else 1                                       # the quarter turn that looks into the court
    for q in range(4):
        with at(x, y, q):
            free = q in open_; before = (q - 1) % 4 in open_; after = (q + 1) % 4 in open_
            if free: arcade_face(before, after); shaft_face(1, before, after); shaft_face(2, before, after)
            else:                                                                             # leans on a wing: only the head shows over the roof
                end_wall(before, after, [e for e in (-1, 1) if F < 0 or (q, e) not in ((0, -sx), (court, sx))])
                for e in (-1, 1): wall(*sorted((e*6.7, e*S)), Z1 - .5, ROOF - .3, S, bevel=None, joint=False, course=1.2, length=(1.2, 2.)); box(*sorted((e*6.9, e*8.78)), 7.5, S - .02, Z1 - .1, Z1 + .080 + .004*q)
                wall(-S, S, ROOF - .3, Z3, S, [hexwindow(u, 44.6, S) for u in (-5.25, 5.25)], drips=[(-S, S, Z3, .4, .8)])
            crown_face()
    with at(x, y):
        loop = lambda h: [(-h, h), (h, h), (h, -h), (-h, -h)]
        moulding(loop(S), [(0, Z3 - .22), (.10, Z3 - .20), (.10, Z3 - .02), (.22, Z3 + .06), (.42, Z3 + .28), (.46, Z3 + .30), (.46, Z3 + .44), (.38, Z3 + .50), (0, Z3 + .56), (-.4, Z3 + .57)], True, wet=.35)
        moulding(loop(S), [(0, 34.28), (.08, 34.30), (.12, 34.44), (.30, 34.52), (.34, 34.54), (.34, 34.68), (-.5, 34.74)], True, wet=.35)
        moulding(loop(8.35), [(0, 49.72), (.07, 49.75), (.09, 49.90), (.02, 49.95), (-.5, 49.95)], True, wet=.2)
        for u in (-7.63, 7.63):
            for d in (-7.63, 7.63): spire(u, d, 49.95)
        slab(-7.9, 7.9, -7.9, 7.9, 47.0, mat='HeroRoof', size=4)
        for z, h in ((22.0, 9.0), (33.9, 7.92), (Z3 - .5, 7.92)): slab(-h, h, -h, h, z, up=False, size=2.6, tint=.8)      # ceilings
        slab(-9.3, 9.3, -9.3, 9.3 if F < 0 else 8.95, Z0, mat='HeroStep', size=1.5, tint=.85); slab(-8.8, 8.8, -8.8, 8.8, Z1, mat='HeroStep', size=1.8, tint=.8); slab(-8.6, 8.6, -8.6, 8.6, Z2, mat='HeroStep', size=1.8, tint=.8)
        if any(q in open_ for q in (0, 2)):
            h = 9.95; L = loop(h) if F < 0 else [(h - 2, h), (h, h), (h, -h), (-h, -h), (-h, -8.4)] if sx > 0 else [(h, -8.4), (h, -h), (-h, -h), (-h, h), (2 - h, h)]; moulding(L, [(-.97, 21.35), (0, 21.35), (.05, 21.38), (.05, 21.50), (0, 21.52)], F < 0)
            moulding(L, [(0, 21.92), (.20, 21.95), (.26, 22.02), (.30, 22.10), (.52, 22.30), (.58, 22.32), (.58, 22.52), (.50, 22.58), (-1.2, 23.02)], F < 0, wet=.45)
    if y > 0:                                                                                   # glass pyramids on the two back towers
        with at(x + 1.2*sx, y):
            turned(0, 0, [(3.3, 47.0), (3.3, 48.9), (3.45, 49.0), (3.45, 49.2), (2.7, 49.23)], 20); turned(0, 0, [(2.9, 49.2), (.12, 52.4)], 10, mat='HeroPaint', tone=lin('1d5a4d'))
            for i in range(10): w = pi/10 + i*tau/10; tube([(2.92*cos(w), 2.92*sin(w), 49.22), (.13*cos(w), .13*sin(w), 52.43)], .055, 5, tone=lin('d9d8cc'))
    core(x, y, sx, F)

def core(x, y, sx, F):
    """The rooms inside the galleries. The gallery is deep on the outer side, so one looks through the corner at the sky."""
    out, inn = 3.3, 6.05
    def side(q, u0, u1, d, d1, windows, plain=False, arc=None, bay=None):
        with at(x, y, q):
            for lvl, (z0, z1) in enumerate(((Z0, 22.0), (Z1, 33.9), (Z2, 46.0))):
                e0, e1 = arc if lvl == 0 and arc else (u0, u1); D = d1 if lvl == 0 else d; runs = [(e0, e1, D, windows[lvl])]
                if bay and lvl:                                                               # the middle stands further out than the open corner
                    e, out_, g = bay; runs = [(*sorted((e, u1 if g < 0 else u0)), out_, windows[lvl][::2]), (*sorted((e, u0 if g < 0 else u1)), d, windows[lvl][1:2])]
                    with at(e, 0, g): wall(*((-out_, -d) if g > 0 else (d, out_)), z0, z1, 0, bevel=None, tint=.95, grey=.12, course=.62, length=(1., 2.), joint=False)
                zc = (17.4, 30.7, 43.1)[lvl]
                for e0, e1, D, some in runs:
                    H = []
                    for u, big in some:
                        if lvl == 0: H += big_window(u, D, z0, 15.45, 'door', (17.95, 1.38), 2.1)
                        elif big: H += big_window(u, D, z0, 29.25 if lvl == 1 else 41.5, 'arch', (31.15, 1.42) if lvl == 1 else (43.55, 1.42))
                        else:
                            hx = hexagon(u, z0 + 5.6, .55); around(hx, [(0, -.3), (0, 0)], D, skip_foot=False); around(hx, [(0, 0), (0, .07), (.2, .07), (.22, 0)], D, skip_foot=False); window(hx, D - .2, bars=()); H.append(hx)
                            r = rect(u, 1.05, z0 + .02, z0 + 2.2); around(r, [(0, -.3), (0, 0), (0, .06), (.14, .06), (.16, 0)], D, skip_foot=False); window(r, D - .18, cols=(.5,), bars=(.7,)); H.append(r)
                    wall(e0, e1, z0, z1, D, H, bevel=None, tint=.95, grey=.12, salt=q, course=.62, length=(1., 2.), joint=False)
                    moulding([(e0 + .02, D), (e1 - .02, D)], [(0, zc - .28), (.06, zc - .26), (.10, zc - .06), (.17, zc), (.17, zc + .14), (0, zc + .2)], tint=.95)
                if lvl == 0 and not plain:                                                          # half-columns on the inner wall and the ribs to the outer pairs
                    for u in (-7.3 + 4.35, 2.95) if True else ():
                        if e0 + .5 < u < e1 - .5: column([u], [D + .12], z0, 16.7, .30); box(u - .5, u + .5, D - .1, D + .62, 16.7, 17.45)
        return
    f = 0 if F < 0 else 2; s_out = 1 if sx > 0 else 3; s_in = 3 if sx > 0 else 1
    # the free end (front of a front tower, back of a back tower): u runs to the right seen from outside
    k = sx if F < 0 else -sx; u0, u1 = (-inn, 4.9) if k > 0 else (-4.9, inn); arc = (-7.05, out) if k > 0 else (-out, 7.05)
    if F < 0: side(f, u0, u1, 6.05, 7.05, [[(-4.75*k + (.1*k), 1), (-.35*k, 1)], [(0, 1), (-4.0*k, 0)], [(0, 1), (-4.0*k, 0)]], arc=arc)
    else: side(f, u0, u1, 6.05, 7.05, [[(-.35*k, 1)], [(0, 1), (-4.0*k, 0)], [(0, 1), (-4.0*k, 0)]], arc=arc)
    # outer side and court side: from the free end back to the wing
    for q, D, D1 in ((s_out, 4.9, out), (s_in, inn, 7.05)):
        g = 1 if (q == 1) == (F > 0) else -1                                                      # which way the free end lies along u
        a, b = sorted((g*6.05, -g*S)); a1, b1 = sorted((g*7.05, -g*S)); 
        if F > 0 and q == s_in: continue
        side(q, a, b, D, D1, [[(0, 1), (-5.9*g, 1)] if q == s_in else [(-3.2*g, 1)]] + [[(0, 1), (3.95*g, 0)] if q == s_in else [(0, 1), (3.75*g + g, 0), (-5.35*g, 0)]]*2, plain=q == s_out, arc=(a1, b1), bay=(2.6*g, 6.7, g) if q == s_out else None)
    # the pair of columns that carries the open corner, and beams above it
    with at(x, y, 0 if F < 0 else 2):
        c = 6.0*k
        for u, d in ((3.0*k, 6.9), (6.6*k, 2.9)): column([u - .42, u + .42], [d, d], Z0, 17.0, .33, half=.41); box(u - 1.0, u + 1.0, d - .5, d + .5, 17.0, 18.0)
        box(3.0*k - .45, 3.0*k + .45, 6.4, 9.1, 18.0, 22.0); box(*sorted((6.0*k, 9.1*k)), 2.5, 3.4, 18.0, 22.0)

ARC = [(-5.88, 1.80), (0., 1.80), (5.88, 1.80)]
def candles(u, d):
    """Two round-headed staves side by side on the wall between the arches."""
    turned([u - .17, u + .17], [d - .02]*2, [(.15, 18.04), (.15, 19.12), (.125, 19.25), (.07, 19.32), (.0, 19.35)], 10, False)

def arcade_face(before, after, arcs=ARC, half=9.95, cols=(-9.6, -8.8, -8.0, -3.36, -2.52, 2.52, 3.36, 8.0, 8.8, 9.6), piers=((-10.02, -7.66), (-4.10, -1.78), (1.78, 4.10), (7.66, 10.02)), ledge=True):
    d = half; spring = 18.72; H = [arch(u, r, 17.9, spring, 22) for u, r in arcs]
    drips = [(-half, half, 21.95, .42, 1.0)]
    screen(H, -half, half, 18.05, 21.95, d, .95, drips, grey=.05)
    for h in H:
        around(h, [(0, -.95), (0, 0)], d, clean=.95); around(h, [(0, 0), (0, .07), (.05, .10), (.30, .10), (.33, .15), (.42, .15), (.45, 0)], d)
    for (a, b) in piers:                                                                          # the little candle pairs between the arches
        candles((a + b)/2 if abs(a + b) < 12 else np.sign(a + b)*8.8, d)
    cs = [c for c in cols if not (c > half - .6 and after)]
    column(cs, [half - .35]*len(cs), Z0, 16.95, .345, half=.40)
    for a, b in piers:
        first = a
        a, b = (-half + 1.0 if before else -half - .07) if a < -half else a, min(b, half + .07); inside = [c for c in cs if first - .1 < c < b + .1]
        for c in inside:
            boxes([(c, half - .35, 17.25), (c, half - .35, 17.10)], [(.76, .92, .50), (.785, .80 if c < .6 - half else 1.0, .14)])
        near = lambda p: -half + p if a < 1.01 - half and before else a
        far = lambda p: half + p if b > half and after else b
        box(min(inside) - .33, max(inside) + .33, half - .80, half + .02, 16.96, 17.52); box(near(.98) + .06*(a > 1.01 - half or not before), far(.16) - .06*(b < half or not after), half - .98, half + .16, 17.50, 17.68); box(near(1.02), far(.24), half - 1.02, half + .24, 17.68, 17.92); box(near(.98), far(.16), half - .98, half + .16, 17.92, 18.06)
    if ledge:
        for u in np.arange(-half + .4, half, .36): pass
        corbels(-half, half, d)

def end_wall(before, after, ends):
    """A side of a tower that leans on a wing: the galleries stop at a wall, and the arcade is closed where it stops."""
    k = dict(bevel=None, tint=.9, joint=False, course=1.2, length=(1.8, 3.2))
    for d, b in ((8.9, True), (8.98, False)): wall(-9.3 if before else -d, 9.3 if after else d, Z0, 22.05, d, back=b, **k)
    for z0, z1 in ((Z1, 33.95), (Z2, 46.05)): wall(-7.95, 7.95, z0, z1, 7.9, back=True, **k)
    for e in ends: wall(*sorted((e*8.95, e*9.95)), 18.0, 21.97, 9.95, bevel=None)

def shaft_face(level, before, after):
    """Second or third storey of a tower: columns, side openings, the great arch, upper wall with two six-sided windows."""
    z0 = Z1 + .05 if level == 1 else Z2 + .02; lo = 8.18; ent0, ent1 = (29.62, 30.70) if level == 1 else (41.86, 43.02); top = 34.42 if level == 1 else Z3 - .15
    R = 2.05; sp = ent1 + .02
    if level == 1:
        op = [point(u, 2.62, z0 - .1, 28.80, 7, 62, .74) for u in (-5.33, 5.33)]; cols = [-8.25, -7.28, -3.40, -2.46, 2.46, 3.40, 7.28, 8.25]; foot = z0 + .02; r = .375
        blocks = [(-8.8, -6.75), (-3.9, -2.02), (2.02, 3.9), (6.75, 8.8)]
    else:
        op = [point(u, 1.34, z0 - .1, 40.72, 7, 60, .80) for u in (-6.74, -3.86, 3.86, 6.74)]; cols = [-8.25, -5.32, -2.46, 2.46, 5.32, 8.25]; foot = z0 + .92; r = .375
    zf = foot if level == 2 else z0
    for a, b in ((-lo, -R), (R, lo)):
        H = [h for h in op if a < sum(p[0] for p in h)/len(h) < b]
        screen(H, a, b, z0, ent0, lo, .35, [(a, b, ent0, .35, .7)])
        for h in H: around(h, [(0, -.35), (0, 0)], lo, clean=.93)
    for s in (-1, 1):                                                                              # the cheeks of the great arch, back to the inner wall
        with at(s*R, 0, 1 if s < 0 else 3): pass
        q = [(s*R, z0), (s*R, ent0)]; u = s*R
        for za, zb in zip(m.rows(z0, ent0)[:-1], m.rows(z0, ent0)[1:]):
            m.put('HeroStone', [(u, lo - .35, za), (u, lo, za), (u, lo, zb), (u, lo - .35, zb)], [(-s, 0, 0)]*4, [[0, 1, 2], [0, 2, 3]], np.array([(0, za), (.35, za), (.35, zb), (0, zb)])/m.TILE, m.tones(1)[0]*.95)
    cs = [c for c in cols if not (c > 8 and after)]; column(cs, [8.27]*len(cs), foot, ent0, r, half=.468 if level == 1 else None)
    if level == 2:
        for i, c in enumerate(cols):
            if c > 8 and after: continue
            box(c - .50, c + .50, 7.72, 8.80, z0, z0 + .80); box(c - .55, c + .55, 7.68, 8.86, z0 + .80, z0 + .92); 
        for a, b in zip(cols[:-1], cols[1:]): balusters(a + .52, b - .52, 8.36, z0, z0 + .86)
    else:
        for a, b in blocks: box((-7.8 if before else -8.8) if a < -8 else a, min(b, 8.8), 7.8, 8.80, z0 - .06, z0 + .10)
        for u in (-5.33, 5.33): balusters(u - 1.35, u + 1.35, 8.0, z0, z0 + .72)
        balusters(-R, R, 8.0, z0, z0 + .72)
    # the beam, which breaks back at the great arch
    P = [(0, ent0), (.10, ent0 + .01), (.10, ent0 + .30), (.15, ent0 + .32), (.15, ent0 + .62), (.21, ent0 + .66), (.30, ent0 + .86), (.33, ent0 + .88), (.33, ent0 + 1.0), (.0, ent1 + .04)]
    J = R + .02; ways = [[(J, 7.46), (J, 8.42), (8.42 if after else 8.46, 8.42)] + ([(8.42, J), (7.46, J)] if after else [])]       # round the corner to the next face in one piece
    if not before: ways.append([(-8.46, 8.42), (-J, 8.42), (-J, 7.46)])
    for w in ways: moulding(w, P, wet=.25)
    for a, b in ((-8.42, -J), (J, 8.42)):
        slab(a, min(b, 7.3) if after else b, 7.3, 8.5, ent0 + .005, up=False, size=.9, tint=.9)
        wall(a, b, ent0, ent1, 7.45, bevel=None, back=True)
    e = 4.8; m.under([(-7.95 if not before else -7.55, -R), (R, e if after else 7.95)], e, 7.55, ent1, tone=m.TRIM*.72)
    # upper wall
    hz = 32.40 if level == 1 else 44.62
    H = [arch(0, R, ent1 - .12, sp, 24)] + [hexagon(u, hz, .70) for u in (-5.33, 5.33)]
    wall(-S, S, ent1, top, S, H, [(-S, S, top, .45, .8), (-6.2, -4.4, hz - .75, .25, .8), (4.4, 6.2, hz - .75, .25, .8)], salt=level)
    wall(-S + .9, S - .9, ent1, top - .1, S - .95, H, bevel=None, back=True, course=.9, length=(1, 2))
    for u in (-5.33, 5.33): hexwindow(u, hz, S, deep=.95)
    around(H[0], [(0, -3.6), (0, 0)], S, clean=.95); around(H[0], [(0, 0), (0, .08), (.06, .13), (.38, .13), (.42, .19), (.54, .19), (.57, 0)], S)
    for u in (-7.4, -3.6, 3.6, 7.4): lampbox(u, 8.6, ent1 + .02)

def crown_face():
    d = 8.35; n = 13; p = 1.005; H = [point((i - 6)*p, .57, 47.28, 49.02, 4, 48, .95) for i in range(n)]; mid = (5, 6, 7)
    wall(-d, d, 47.0, 49.75, d, H, [(-d, d, 49.75, .45, .9)], salt=5, course=.54, length=(.6, 1.4))
    for i, h in enumerate(H):
        through = i in mid; around(h, [(0, -.5 if through else -.15), (0, 0)], d, skip_foot=False, clean=.95)
        if through: rail((i - 6)*p - .27, (i - 6)*p + .27, d - .25, 47.3, .65)
        else: flat(h, d - .15, tone=m.tones(1)[0])
    wall(-d + .5, d - .5, 47.0, 49.96, d - .5, [H[i] for i in mid], bevel=None, back=True, course=.9, length=(1, 2))
    merlons(-6.86, 6.86, 8.12, 49.95, 13); [flat(rect((i - 5.5)*1.12, .62, 48.05, 49.15), d - .512, tone=m.TRIM*.10, back=True) for i in range(12) if abs(i - 5.5) > 1.6]
    for u in (-5.2, -2.6, 0, 2.6, 5.2): strip(u, 8.33, 49.95)


# --- the long wings ---------------------------------------------------------------------------------------------------------------------------
ROWS = [36.18, 32.12, 28.06, 24.0]
def range_window(u, z, d, w=1.24, h=2.05):
    r = rect(u, w, z - h/2, z + h/2); around(r, [(0, -.30), (0, .05), (.12, .05), (.13, .08), (.20, .08), (.21, 0)], d, skip_foot=False, clean=.95, stone=1.5)
    box(u - w/2 - .2, u + w/2 + .2, d - .02, d + .13, z - h/2 - .13, z - h/2 - .02, tone=m.TRIM*.9)
    window(r, d - .19, cols=(.5,) if rng.random() < .8 else (.36,), bars=(.70,), frame=.075, foot=True)
    return r

def range_face(n, pitch, d, grid=False, skip=(), low=True, spikes=True, ends=(.6, .6), grey=.12):
    """The upper four storeys of a wing: n windows a storey, six-sided windows over every pair, crest of thin horns."""
    half = n*pitch/2; H, drips = [], [(-half, half, 42.0, .45, .9), (-half, half, 38.0, .3, .5)]
    for r, z in enumerate(ROWS):
        for i in range(n):
            if (r, i) in skip: continue
            u = (i - (n - 1)/2)*pitch; H.append(range_window(u, z, d))
            for s in (-1, 1): drips.append((u + s*.80 - .16, u + s*.80 + .16, z - 1.1, .38, rng.uniform(.5, 1.5)))
            drips.append((u - .7, u + .7, z - 1.12, .20, .45))
    for i in range(n//2): u = (2*i + 1 - n/2)*pitch; H.append(hexwindow(u, 39.88, d)); drips.append((u - .5, u + .5, 39.2, .2, .7))
    if skip: H.append(loggia_hole(d)); 
    wall(-half - ends[0], half + ends[1], 22.05, 42.2, d, H, drips, grey=grey, salt=int(abs(d*10)))
    for z in (38.08, 34.02, 29.96, 25.9) if grid else (38.08,):
        for a, b in ([(-half - ends[0], -1.72), (1.72, half + ends[1])] if skip and z < 29 else [(-half - ends[0], half + ends[1])]):
            moulding([(a, d), (b, d)], [(0, z), (.05, z + .02), (.09, z + .10), (.09, z + .20), (0, z + .24)], caps=bool(skip), wet=.25)
    if grid:
        for i in range(n + 1):
            u = -half + i*pitch; u = min(max(u, -half + .16), half - .16)
            for z0, z1 in zip((22.6, 26.14, 30.2, 34.26), (25.9, 29.96, 34.02, 38.08)):
                if skip and abs(u) < 2.4 and z1 < 31: continue
                box(u - .17, u + .17, d - .02, d + .08, z0, z1)
    L = [(-half - ends[0], d), (half + ends[1], d)]
    moulding(L, [(0, 41.8), (.08, 41.84), (.12, 42.0), (.30, 42.14), (.34, 42.16), (.34, 42.32), (.24, 42.38), (-.5, 42.40)], wet=.4)
    if spikes:
        k = round(2*half/1.45); crest(-half, half, d - .1, 42.38, k)
    if low:
        moulding(L, [(0, 21.3), (.10, 21.33), (.14, 21.5), (.36, 21.76), (.42, 21.78), (.42, 21.98), (0, 22.12)], wet=.45)

def crest(u0, u1, d, z, n):
    p = (u1 - u0)/n; us = u0 + (np.arange(n) + .5)*p
    for i in range(n):
        a = u0 + i*p; prof = [(0, 0), (1, 0), (1, .12), (.86, .14), (.72, .24), (.62, .42), (.575, .62), (.425, .62), (.38, .42), (.28, .24), (.14, .14), (0, .12)]
        solid([(a + x*p, z + y*1.05) for x, y in prof], d - .16, d + .16)
    turned(us, np.full(n, d), [(.10, z + .64), (.15, z + .72), (.15, z + .82), (.09, z + .92), (.115, z + .98), (.07, z + 2.55), (.01, z + 2.66)], 6, False)

LOG = (0., 1.28)
def loggia_hole(d): return arch(LOG[0], LOG[1], 22.95, 27.55, 20)
def loggia(d):
    h = loggia_hole(d); around(h, [(0, -2.0), (0, 0)], d, skip_foot=False, clean=.85); around(h, [(0, 0), (0, .08), (.3, .08), (.33, .14), (.42, .14), (.44, 0)], d)
    r = rect(-.2, 1.4, 22.96, 25.4); wall(-1.7, 1.7, 22.6, 29.2, d - 1.99, [r], bevel=None, tint=.85); around(r, [(0, -.25), (0, 0)], d - 1.99, skip_foot=False); window(r, d - 2.12, cols=(.5,), bars=(.7,)); balusters(-1.28, 1.28, d - .2, 22.95, 23.8)

def court_low(n, pitch, d, z0=8.05, more=(.05, .05)):
    """Under the cornice in the court: three rows of wide windows between flat piers, the top one round."""
    half = n*pitch/2; H, drips = [], [(-half, half, 21.5, .5, 1.1)]
    for i in range(n):
        u = (i - (n - 1)/2)*pitch; w = 1.68
        a = arch(u, w/2, 19.62, 20.06, 16); b = rect(u, w, 16.45, 18.9); c = rect(u, w, 11.7, 14.2)
        for p in (a, b, c): around(p, [(0, -.42), (0, 0)], d, skip_foot=False, clean=.85)
        window(a, d - .3, cols=(.33, .67), bars=(), foot=True); window(b, d - .3, cols=(.33, .67), bars=(.62,)); window(c, d - .3, cols=(.33, .67), bars=(.62,)); H += [a, b, c]
        lampbox(u, d, 15.2, .14)
    wall(-half - more[0], half + more[1], z0, 22.05, d, H, drips, grey=.22, salt=int(d*7) % 97)
    for i in range(n + 1):
        u = min(max(-half + i*pitch, -half + .3), half - .3)
        for a, b in zip(m.rows(z0, 19.35, 1.5)[:-1], m.rows(z0, 19.35, 1.5)[1:]): box(u - .33, u + .33, d - .02, d + .17, a, b, tone=m.tones(1, .3)[0], bevel=.01)
        box(u - .40, u + .40, d - .02, d + .23, 19.35, 19.55)

def side_arcade(n, pitch, d, z0=0., base_out=1.3, portal=False, wings=2.82, more=0.):
    """The gallery of great arches on the outer long sides and at the back, on its high foot."""
    half = n*pitch/2 + wings; arcs = [((i - (n - 1)/2)*pitch, 1.80) for i in range(n)]; H = [arch(u, r, 17.9, 18.72, 20) for u, r in arcs]; sm = [arch(s*(half - wings/2 + .45), .62, 18.5, 19.05, 12) for s in (-1, 1)]
    wall(-half, half, 18.05, 21.95, d, H + sm, [(-half, half, 21.95, .42, 1.)], salt=3); wall(-half, half, 18.05, 21.95, d - .95, H + sm, bevel=None, back=True, course=.9, length=(1, 2))
    for h in H: around(h, [(0, -.95), (0, 0)], d, clean=.95); around(h, [(0, 0), (0, .07), (.05, .10), (.30, .10), (.33, .15), (.42, .15), (.45, 0)], d)
    for h in sm: around(h, [(0, -.95), (0, 0), (0, .06), (.16, .06), (.18, 0)], d, skip_foot=False)
    cs = []
    for i in range(n + 1):
        u = (i - n/2)*pitch; cs += [u - .42, u + .42]; box(u - 1.0, u + 1.0, d - .98, d + .16, 17.50, 17.68); box(u - 1.09, u + 1.09, d - 1.02, d + .24, 17.68, 17.92); box(u - 1.08, u + 1.08, d - .97, d + .16, 17.92, 18.06)
        for c in (u - .42, u + .42): box(c - .39, c + .39, d - .81, d + .11, 17.02, 17.50)
        candles(u, d); box(u - .75, u + .75, d - .80, d - .02, 16.96, 17.52)
    column(cs, [d - .35]*len(cs), Z0, 16.95, .345, half=.42); e = .42 if more else 0; corbels(-half + e, half - e, d)
    for s in (-1, 1): box(*sorted((s*(half - .75), s*half)), d - .95, d, Z0, 18.05); box(*sorted((s*(half - wings + .9), s*(half - .01))), d - .94, d + .05, 17.49, 18.055); box(*sorted((s*(half - wings/2 + .45 - .62 - .5), s*(half - wings/2 + .45 - .62))), d - .8, d - .1, Z0, 17.5)
    moulding([(-half, d), (half, d)], [(0, 21.92), (.20, 21.95), (.26, 22.02), (.30, 22.10), (.52, 22.30), (.58, 22.32), (.58, 22.52), (.50, 22.58), (-2.0, 23.02)], caps=False, wet=.45, mitre=True)
    # inner wall
    c = d - 3.4; H = []
    for u, _ in arcs:
        a = arch(u, .72, 17.3, 19.0, 12); H.append(a); around(a, [(0, -.3), (0, 0), (0, .06), (.16, .06), (.18, 0)], c, skip_foot=False); window(a, c - .18, bars=(.55,)); balusters(u - 1.05, u + 1.05, c + .45, 16.3, 17.05); box(u - 1.1, u + 1.1, c, c + .62, 16.12, 16.3)
        for s in (-1, 1): r = rect(u + s*1.0, 1.15, 11.1, 14.3); H.append(r); around(r, [(0, -.3), (0, 0), (0, .05), (.13, .05), (.15, 0)], c, skip_foot=False); window(r, c - .18, cols=(.5,), bars=(.72,))
    wall(-half - 1.1, half + 1.1, Z0, 21.95, c, H, bevel=None, tint=.93); slab(-half - 1.1, half + 1.1, c, d, 21.9, up=False, size=2.4, tint=.8); slab(-half - 1.1, half + 1.1, c, d + .4, Z0 - .003, mat='HeroStep', size=1.2, tint=.85)
    # foot
    b = d + base_out; H, drips = [], [(-half, half, 10.85, .4, 1.)]
    for i in range(n):
        u = (i - (n - 1)/2)*pitch
        if portal and abs(u) < 6: continue                                                        # under the three outer arches on each side, none beside the door
        for z in (6.65, 2.65): H += twin(u, z, b, drips)
    if portal: H.append(rect(0, 8.4, -.01, 8.5)); 
    wall(-half - more, half + more, z0, 10.9, b, H, drips, salt=8)
    ledge_top([(-half - more, b), (half + more, b)], 10.9); slab(-half, half, d, b, Z0 - .06, mat='HeroStep', tint=.8)
    if portal:
        portal_(b); box(-5.95, -5.05, b - .01, b + .04, 3.3, 3.9, mat='HeroPaint', tone=lin('2b2a28'), bevel=.01)
        for u in (-17.16, -11.44, 11.44, 17.16): box(u - 1.15, u + 1.15, b - .01, b + .03, .78, 1.02, mat='HeroPaint', tone=IRON, bevel=0)

def ledge_top(L, z, closed=False): moulding(L, [(0, z - .16), (.06, z - .13), (.10, z), (.20, z + .06), (.22, z + .08), (.22, z + .20), (-.6, z + .23), (-.6, z + .02)], closed, wet=.35)

def twin(u, z, d, drips, w=.86, h=2.06, gap=.42):
    """Two narrow windows under one hood, with the keel-shaped head."""
    out = []; W = 2*w + gap
    for s in (-1, 1):
        c = u + s*(w + gap)/2; p = point(c, w, z - h/2, z + h/2, 2, 25, .25); around(p, [(0, -.34), (0, 0)], d, skip_foot=False, clean=.88); window(p, d - .22, cols=(), bars=(.66,), frame=.07, foot=True); out.append(p)
        around(p, [(0, 0), (0, .03), (.05, .06), (.07, 0)], d, skip_foot=False)
    around(rect(u, W + .22, z - h/2 - .02, z + h/2 + .12), [(0, 0), (0, .09), (.07, .09), (.09, .13), (.15, .13), (.17, 0)], d); box(u - W/2 - .30, u + W/2 + .30, d - .02, d + .15, z - h/2 - .16, z - h/2 - .005)
    drips.append((u - W/2 - .25, u + W/2 + .25, z - h/2 - .16, .26, .8)); return out

def portal_(d):
    f = d + .25
    around(rect(0, 4.5, 1.7, 7.3), [(0, -1.27), (0, .10), (.10, .16), (.42, .16), (.46, .10), (.60, .10)], d); around(rect(0, 5.7, 1.7, 7.9), [(0, .08), (0, .12), (.9, .12), (.95, .22), (1.2, .30), (1.35, .34), (1.35, 0)], d)
    for k in range(11): u = -2.5 + k*.5; rib(hexagon(u, 8.35, .17), .05, d + .12, .05, closed=True)
    for s in (-1, 1):
        for k in range(12): rib(hexagon(s*3.3, 2.3 + k*.5, .19), .05, d + .12, .05, closed=True); rib([(s*3.3 - .3, 2.05 + k*.5), (s*3.3 + .3, 2.55 + k*.5)], .04, d + .12, .035)
    r = rect(0, 4.5, 1.7, 7.3); flat(r, d - 1.25, 'HeroPaint', IRON*1.4); grille(r, d - 1.18, .55)
    flat(rect(0, 8.4, -.01, 1.7), d - .02)


# --- foot of the front, terrace and steps -----------------------------------------------------------------------------------------------------------
def front_block(sx):
    """Under a front tower: the high foot with its three twin windows, the step in front of it, and the stand of stone seats."""
    x0, x1 = 29.7, 52.3; c = 41.0; w = (x1 - x0)/2; yf, yb = -33.75, -12.6
    with at(sx*c, 0):
        H, drips = [], [(-w, w, 10.8, .4, 1.2)]
        for u in (-6.65*1., -.95, 4.75): H += twin(u*sx, 7.65, -yf, drips)
        wall(-w, w, 5.3, 10.85, -yf, H, drips, salt=11)
    # sides
    for s in (1, -1):
        X = sx*x1 if s > 0 else sx*x0; q = 1 if (s*sx) > 0 else 3
        with at(0, 0, q):
            d = abs(X) if (q == 1) == (X > 0) else -abs(X); a, b = (yf, yb) if q == 1 else (-yb, -yf); H, dr = [], [(a, b, 10.8, .4, 1.2)]
            if s > 0:
                for k in (-28.6, -22.9, -17.2): H += twin(k if q == 1 else -k, 7.65, d, dr); 
                for k in (-28.6, -17.2): H += twin(k if q == 1 else -k, 2.65, d, dr)
            if s < 0: a, b = (a, -11.45) if q == 1 else (11.45, b)
            wall(a, b, -.6, 10.88, d, H, dr, salt=12)
    with at(sx*c, 0):
        L = [(-w, 11.45 if sx > 0 else -yb + .012), (-w, -yf), (w, -yf), (w, -yb + .012 if sx > 0 else 11.45)]; ledge_top(L, 10.85); slab(-w, w, -yb, -yf, 10.9, mat='HeroStep', size=1.3, tint=.75)
        with at(0, 0, 2):                                                                     # to the court it reaches as far as the tower above it
            i0, i1 = sorted((sx*w, sx*(w - 2.4))); o0, o1 = sorted((-sx*w, sx*(w - 2.4))); wall(o0, o1, -.6, 10.9, yb, bevel=None); wall(i0, i1, -.6, 10.9, -11.45, bevel=None)
        with at(0, 0, 1 if sx > 0 else 3): wall(*((yb, -11.45) if sx > 0 else (11.45, -yb)), -.6, 10.9, 2.4 - w, bevel=None)
        slab(*sorted((-sx*w, -sx*(w - 2.4))), 11.45, -yb, 10.9, mat='HeroStep', size=1.3, tint=.75)
    # the lower step: from 28.45 to 45, out to -37.2, 5.6 high
    a, b, f = 28.45, 45.2, 37.15; lo, hi = sorted((sx*a, sx*b)); 
    with at(0, 0):
        wall(lo, hi, -.6, 5.6, f, (), [(lo, hi, 5.55, .42, 1.3)], salt=21, hide=[(*sorted((sx*33.1, sx*46)), -1, 2.7)]); slab(lo, hi, 33.7, f, 5.72, mat='HeroStep', size=1.3, tint=.8); slab(*sorted((sx*a, sx*29.75)), 31.75, 33.7, 5.72, mat='HeroStep', size=1.3, tint=.8)
        moulding([(lo, 31.8), (lo, f), (hi, f)] if sx > 0 else [(lo, f), (hi, f), (hi, 31.8)], [(0, 5.36), (.05, 5.40), (.09, 5.52), (.17, 5.58), (.18, 5.60), (.18, 5.72), (-.5, 5.76), (-.5, 5.68)], wet=.35)
        for u in np.arange(29.6, 45, 1.9): spot(sx*u, 36.75, 5.76)
    with at(0, 0, 3 if sx > 0 else 1):
        u0, u1 = (31.75, f) if sx > 0 else (-f, -31.75); d = -a; hx = hexagon((u0 + u1)/2 + (.6 if sx > 0 else -.6), 3.9, .33); wall(u0, u1, -.6, 5.6, d, [hx], [(u0, u1, 5.55, .42, 1.2)], salt=22)
        around(hx, [(0, -.25), (0, 0), (0, .05), (.12, .05), (.14, 0)], d, skip_foot=False); flat(hx, d - .2, 'HeroPaint', IRON)
    stand(sx, 33.0, 45.0, 31.4, f)
    pavilion(sx)

def stand(sx, a, b, cheek, f, n=6, top=2.78, tread=.80, stair=1.35, both=False):
    """Six rows of stone seats with a narrow stair at the side and a sloping cheek."""
    h = top/n; W = n*tread
    for i in range(n):
        lo, hi = sorted((sx*a, sx*b)); z = top - i*h; d0, d1 = f + i*tread, f + (i + 1)*tread; k = max(1, round((hi - lo)/1.25)); us = np.linspace(lo, hi, k + 1) + np.concatenate([[0], rng.uniform(-.2, .2, k - 1), [0]])
        boxes(np.stack([(us[:-1] + us[1:])/2, np.full(k, (d0 - .3 + d1)/2), np.full(k, z - h/2 - .1)], 1), np.stack([np.diff(us), np.full(k, d1 - d0 + .3), np.full(k, h + .2)], 1), 'HeroStep', m.tones(k, .1)*.98, .022)
        if cheek is not None:                                                                     # three small steps to each seat
            for j in range(2):
                g = 1 if a > cheek else -1; lo2, hi2 = sorted((sx*(cheek + g*(.21 + .01*j)), sx*((a if a > cheek else b) + g*(.01 + .01*j)))); box(lo2, hi2, d0 - .1, d0 + (j + 1)*tread/2, z - h*(j + 2)/2 + h/2 - .35, z - j*h/2, mat='HeroStep', tone=m.tones(1, .2)[0]*.94, bevel=.015)
    if cheek is not None:
        cheek_wall(sx*cheek, f, W, top)

def cheek_wall(x, f, W, top, s=.24, foot=.72):
    """The sloping wall beside a stair: laid stones on both sides, capping slabs on the slope."""
    y0, y1, y2, zt = f - .02, f + .35, f + W + .1, top + .55                                       # distance to the front: wall, end of the level part, foot
    for q in (1, 3):
        g = -1 if q == 1 else 1; H = [[(g*y1, zt), (g*y2, foot), (g*(y2 + .5), foot), (g*(y2 + .5), zt + .5), (g*y1, zt + .5)]]
        H = [H[0] if m.area(H[0]) > 0 else H[0][::-1]]
        with at(0, 0, q): wall(*sorted((g*y0, g*y2)), -.3, zt, (x if q == 1 else -x) + s, H, salt=71)
    with at(x, 0): wall(-s, s, -.3, foot, y2, length=(.4, .6))
    n = 6; ys = np.linspace(y1, y2, n + 1); zs = np.linspace(zt, foot, n + 1); L = [(y0, zt)] + list(zip(ys, zs))
    with at(x, 0, 1):
        for (ya, za), (yb, zb) in zip(L[:-1], L[1:]):
            e = .012; solid([(-yb + e, zb - .005), (-ya - e, za - .005), (-ya - e, za + .10), (-yb + e, zb + .10)], -s - .05, s + .05)

def pavilion(sx):
    """The low wing beside the stand, with a stair inside behind three pointed arches."""
    a, b, f, k = 45.0, 58.0, 41.6, 33.75; top = 5.75; lo, hi = sorted((sx*a, sx*b))
    with at(0, 0):
        h = point(sx*47.9, 1.75, -.3, 3.55, 7); wall(lo, hi, -.6, top, f, [h], [(lo, hi, top - .5, .4, 1.2)], salt=31); around(h, [(0, -3.0), (0, 0)], f); around(h, [(0, 0), (0, .05), (.14, .05), (.16, 0)], f)
        P = [(0, top - .72), (.05, top - .70), (.05, top - .60), (0, top - .58)]; Q = [(0, top - .16), (.10, top - .10), (.18, top), (.20, top + .02), (.20, top + .16), (-.5, top + .2), (-.5, top + .1)]
        L = [(lo, k + .01), (lo, f), (hi, f), (hi, k + .01)]; moulding(L, P); moulding(L, Q, wet=.35); slab(lo, hi, k, f, top + .14, mat='HeroStep', size=1.3, tint=.8)
        box(lo - .06, hi + .06, k + .02, f + .10, -.6, .38, tone=m.TRIM*.85)
        steps(sx*47.9 - .9, sx*47.9 + .9, f - 3.2, 0, 2.6, 9, .33); 
        for i in range(4): spot(sx*(47 + i*3.1), f - .4, top + .2)
        flat(rect(sx*47.9, 1.8, 0, 4), f - 3.05, tone=m.TRIM*.35)
        with at(0, 0, 2): wall(-hi, -lo, -.6, top + .14, -k, bevel=None)
    for s in (1, -1):
        X = sx*(b if s > 0 else a); q = 1 if s*sx > 0 else 3
        with at(0, 0, q):
            d = X if q == 1 else -X; u0, u1 = (-f, -k) if q == 1 else (k, f); g = 1 if q == 1 else -1
            H = [] if s > 0 else [point(-g*39.9, 1.35, 1.0, 3.5, 6), point(-g*37.9, 1.35, 1.9, 4.5, 6)]
            wall(u0, u1, -.6, top, d, H, [(u0, u1, top - .5, .4, 1.2)], salt=32)
            for h in H: around(h, [(0, -.6), (0, 0)], d, skip_foot=False); flat(h, d - .6, tone=m.TRIM*.30)

def block_side(x, a, b, z0, z1):
    with at(x, 0): flat(rect(0, .028, z0, z1), b); m.under([(-.014, .014)], a, b, z1 - .003, True)
    for q in (1, 3):
        with at(0, 0, q): wall(*((-b, -a) if q == 1 else (a, b)), z0, z1, (x if q == 1 else -x) + .014, salt=72)

def terrace():
    """The wall between the towers with its band of small arches, eight carved discs and two gates; the tribune before it; the seats."""
    f, w, top = 31.8, 29.75, 9.0
    G = [point(s*25.25, 3.72, -.3, 4.62, 9, 66, .72) for s in (-1, 1)]; N = [point(s*7.72, .82, 4.15, 5.25, 6) for s in (-1, 1)]
    wall(-w, w, -.6, 7.86, f, G + N, [(-w, w, 7.9, .30, 1.0)] + [(s*25.25 - 2.7, s*25.25 + 2.7, 5.3, .2, .6) for s in (-1, 1)], salt=41, hide=[(*sorted((s*9.7, s*22.5)), -1, 2.75) for s in (-1, 1)] + [(-9.6, 9.6, -1, 3.8)])
    frieze(-w, w, 7.86, 8.18, f + .02, .335, .09); m.under([(-w, w)], f, f + .05, 8.18); wall(-w, w, 8.18, 8.92, f + .05, drips=[(-w, w, 8.9, .3, .5)]); moulding([(-w, f + .05), (w, f + .05)], [(0, 8.84), (.05, 8.88), (.09, 8.94), (.09, 9.05), (-.75, 9.08)], caps=False, wet=.3)
    with at(0, 0, 2): wall(-w, w, 8.05, 9.05, -f + .65, bevel=None)
    for x in (7.8, 13.6, 19.45, 25.25):
        for s in (-1, 1): rosette(s*x, 7.0, .56, f)
    for g in G:
        c = sum(p[0] for p in g)/len(g); around(g, [(0, -1.1), (0, 0)], f); grille(g, f - .24, .34); flat(grow(g, .3), f - 1.1, tone=m.TRIM*.95)
        around(rect(c, 4.75, -.3, 5.35), [(0, 0), (0, .05), (.10, .05), (.13, .10), (.24, .10), (.27, 0)], f); around(g, [(0, 0), (0, .05), (.20, .05), (.23, 0)], f)
        moulding([(c - 2.75, f), (c + 2.75, f)], [(0, 5.62), (.06, 5.64), (.06, 5.80), (.18, 5.92), (.20, 5.94), (.20, 6.04), (0, 6.08)]); frieze(c - 2.6, c + 2.6, 5.44, 5.64, f + .03, .25, .05)
    for g in N: around(g, [(0, -.5), (0, 0), (0, .05), (.09, .05), (.11, 0)], f, skip_foot=False); flat(g, f - .5, 'HeroPaint', IRON); grille(g, f - .35, .22)
    slab(-32.0, 32.0, -15.4, f - .6, 8.1, mat='HeroStep', size=1.5, tint=.85)
    for sx in (-1, 1): stand(sx, 10.6, 21.4, 22.3, 37.3, tread=.80); lo, hi = sorted((sx*9.6, sx*22.6)); slab(lo, hi, 31.7, 37.4, 2.79, mat='HeroStep'); [block_side(x, 31.75, 37.4, -.4, 2.79) for x in (lo, hi)]; flat(rect((lo + hi)/2, hi - lo, -.4, 2.79), 37.28); [spot(sx*u, 37.0, 2.8) for u in (12.6, 17.5)]
    for sx in (-1, 1):                                                                              # the flight between the podium and the seats, up to the little door
        for i in range(12):
            z, d1 = 2.785 - i*2.785/12, 37.35 + (i + 1)*.40; x = max(6.45 + (41.5 - d1)/5.1*3.25, 6.45) - .3; x = 6.62 if d1 > 41.45 else x
            box(*sorted((sx*x, sx*10.62)), d1 - .6, d1, z - .45, z, mat='HeroStep', tone=m.tones(1, .2)[0]*.95, bevel=.015)
    # paving strip and kerb along the road
    slab(-59, 59, 31.0, 43.3, .10, mat='HeroStep', size=1.1, tint=.95, grey=.6); box(-59, 59, 43.25, 43.55, -.6, .12, mat='HeroStep')
    tribune()

def tribune():
    # podium: a blunt wedge with leaning sides
    f, w0, w1, bk, top = 41.5, 6.45, 9.7, 36.4, 3.87
    P = [(-w1, bk), (-w0, f), (w0, f), (w1, bk)]
    for i in range(3):
        a, b = np.array(P[i]), np.array(P[i + 1]); t = b - a; L = np.linalg.norm(t); t /= L; ang = np.arctan2(-t[1], t[0]); mid = (a + b)/2
        with at(mid[0], -mid[1], ang/(pi/2)):
            H = [arch(u, .63, .55, 2.05, 12) for u in (-2.97, 0, 2.97)] if i == 1 else []
            wall(-L/2, L/2, -.6, 2.75, 0, H, [(-L/2, L/2, 2.7, .3, .8)], salt=51)
            for h in H: around(h, [(0, -.5), (0, 0)], 0, skip_foot=False); flat(h, -.5, tone=m.TRIM*.93)
            n = round(L/.62); us = -L/2 + (np.arange(n) + .5)*L/n; box(-L/2, L/2, -.4, .10, 2.90, 3.45); boxes(np.stack([us, np.full(n, .10), np.full(n, 3.17)], 1), (L/n - .10, .07, .46), bevel=.02)
            if i != 1: g = 1.0 if i == 0 else -1.0; rib(disc(g, 2.10, .42, 20), .10, 0, .07, closed=True); [rib(disc(g + .2*cos(q*tau/6), 2.10 + .2*sin(q*tau/6), .13, 8), .045, 0, .045 + .005*(q % 3), closed=True) for q in range(6)]
    moulding(P, [(0, 2.70), (.08, 2.74), (.10, 2.90), (0, 2.92)]); moulding(P, [(.02, 3.43), (.11, 3.43), (.18, 3.50), (.18, 3.80), (.10, 3.87), (-.6, 3.9), (-.6, 3.83)], wet=.25)
    n = 18; pts = np.array(P)
    m.put('HeroStep', [(p[0], p[1], top - .02) for p in P], [(0, 0, 1)]*4, [[0, 1, 2], [0, 2, 3]], pts/m.TILE, m.tones(1, .2)[0]*.85); slab(-9.7, 9.7, 31.7, bk, top - .02, mat='HeroStep')
    for s in (-1, 1): box(*sorted((s*9.7, s*9.4)), 31.7, 36.4, 2.5, top + .02)
    box(-6.6, 6.6, f, f + .75, -.4, .30, mat='HeroStep'); box(-6.9, 6.9, f + .7, f + 1.4, -.4, .16, mat='HeroStep')
    for s in (-1, 1):
        box(s*5.6 - 1.05, s*5.6 + 1.05, f + .35, f + 1.15, 0, .68, bevel=.03)
        for i in range(60): c = (s*5.6 + rng.uniform(-.85, .85), f + .75 + rng.uniform(-.22, .22), .74 + rng.uniform(0, .20)); boxes([c], (.2, .2, .17), 'HeroPaint', lin('3c4a26')*rng.uniform(.5, 1.3), .06, turn=rng.uniform(0, 3))
    # tower of the tribune
    z0 = top
    def block(u0, u1, d1, za, zb, H=(), d0=30.6, **k):
        wall(u0, u1, za, zb, d1, H, salt=61, **k)
        for q, d, a, b in ((1, u1, -d1, -d0), (3, -u0, d0, d1)):
            with at(0, 0, q): wall(a, b, za, zb, d, bevel=.011, salt=62)
        slab(u0, u1, d0, d1, zb, mat='HeroStep', size=1.1, tint=.85)
        with at(0, 0, 2): wall(-u1, -u0, max(za, 8.), zb, -d0, bevel=None)
    corn = lambda a, b, d, z, s=1.: moulding([(a, 31.0), (a, d), (b, d), (b, 31.0)], [(0, z), (.05*s, z + .02), (.08*s, z + .14*s), (.24*s, z + .30*s), (.28*s, z + .32*s), (.28*s, z + .46*s), (0, z + .52*s), (-.5, z + .53*s), (-.5, z + .1)], caps=False, wet=.25)
    box(-5.2, 5.2, 31, 34.0, z0 - .02, z0 + .28, mat='HeroStep'); box(-5.0, 5.0, 31, 33.85, z0 + .26, z0 + .48, mat='HeroStep'); zb = z0 + .46
    M = [point(-1.52 + i*.76, .46, 9.55, 10.36, 5) for i in range(5)]
    block(-2.12, 2.12, 33.45, zb, 9.55); wall(-2.22, 2.22, 9.55, 11.45, 33.75, M, bevel=.011)                 # the middle, with five small niches on brackets
    m.under([(-2.22, 2.22)], 33.4, 33.75, 9.55)
    for h in M: around(h, [(0, -.3), (0, 0)], 33.75); flat(h, 33.47, tone=m.TRIM*.72)
    for i in range(6): u = -1.9 + i*.76; box(u - .14, u + .14, 33.40, 33.77, 9.30, 9.57, bevel=.04)
    for q, d, a, b in ((1, 2.22, -33.75, -31), (3, 2.22, 31, 33.75)):
        with at(0, 0, q): wall(a, b, 9.55, 11.45, d)
    corn(-2.22, 2.22, 33.75, 11.4, 1.2); emblem(0, 7.65, .95, 33.45)
    block(-2.05, 2.05, 33.3, 11.9, 15.05); around(rect(0, 2.8, 12.7, 14.4), [(-.10, 0), (0, .06), (.12, .06), (.16, .11), (.26, .11), (.28, 0)], 33.3, skip_foot=False); frieze(-2.05, 2.05, 14.78, 14.98, 33.33, .24, .05); corn(-2.05, 2.05, 33.3, 14.98, .55)
    turned(0, 31.9, [(1.2, 15.24), (2.75, 15.25), (1.55, 15.95), (.0, 15.97)], 4)
    for s in (-1, 1):
        lo, hi = sorted((s*2.1, s*4.95)); u = s*3.35
        block(lo, hi, 32.75, zb, 11.5); box(u - .72, u + .72, 32.7, 33.12, zb, 11.1, bevel=.02)
        for i in range(13): box(u - .50, u + .50, 33.10, 33.16, 5.55 + i*.31, 5.64 + i*.31, tone=m.TRIM*.42, bevel=.004); box(u - .52, u + .52, 33.10, 33.19, 5.64 + i*.31, 5.70 + i*.31, bevel=.01)
        column([s*4.55], [33.15], zb, 11.0, .27); box(s*4.55 - .42, s*4.55 + .42, 32.7, 33.6, 11.0, 11.42)
        corn(lo, hi, 33.35, 11.4, 1.1); box(lo + .01, hi - .01, 31, 33.35, 11.38, 11.46); block(lo, hi, 32.5, 11.9, 13.75); frieze(lo + .02, hi - .02, 13.5, 13.7, 32.52, .24, .05); corn(lo, hi, 32.5, 13.7, .5)
        lo, hi = sorted((s*4.9, s*8.55)); block(lo, hi, 31.95, 9.0, 12.0); corn(lo, hi, 31.95, 11.95, .5); c = s*6.85
        for i in range(8): box(c - 1.25 + i*.33, c - 1.10 + i*.33, 31.93, 32.05, 9.75, 11.25, bevel=.03)
        box(c - 1.4, c + 1.4, 31.93, 32.07, 11.25, 11.38); box(c - 1.4, c + 1.4, 31.93, 32.07, 9.62, 9.75); spot(s*1.2, 33.7, zb); spot(s*3.4, 33.6, zb)
    flag(0, 31.9, 15.9, 34.2)

def flag(x, d, z0, z1):
    turned(x, d, [(.20, z0), (.20, z0 + .4), (.115, z0 + .5), (.07, z1), (.02, z1 + .06)], 14, False, mat='HeroPaint', tone=lin('b9bdc2')); turned(x, d, [(.12*cos(a), z1 + .14 + .12*sin(a)) for a in np.linspace(-1.5, 1.5, 7)], 12, False, mat='HeroPaint', tone=lin('c9a24a'))
    # cloth: hangs from the pole to the right, blown and sagging
    L, H, nu, nv = 6.3, 3.3, 64, 30; s, t = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1))
    droop = .55; u = x + .1 + L*(s*.60 - .03*np.sin(s*7 + t*2)); z = z1 - .25 - H*(1 - t)*(1 - .10*s) - L*droop*s**1.2*1.05; w = .42*np.sin(s*12 + t*2.6)*s**.5 + .20*np.sin(s*25 + t*5 + 1)*s; dd = d + w + s*1.4
    P = np.stack([u, dd, z], 2); a, b = np.gradient(P, axis=1), np.gradient(P, axis=0); N = np.cross(a, b); N = np.where(N[..., 1:2] < 0, -N, N); N /= np.linalg.norm(N, axis=2)[..., None]
    blue, red, green, white = lin('0d86b8'), lin('d11f33'), lin('1f8a45'), lin('e9e7e2'); S_, T_ = s*L, t*H
    cx, cy = L*.5, H*.5; moon = (np.hypot(S_ - cx + .10, T_ - cy) < .48) & (np.hypot(S_ - cx - .04, T_ - cy) > .40)
    f = m.grid_faces(nu + 1, nv + 1); q = np.concatenate([f.reshape(2, -1, 3)[k] for k in (0, 1)])
    for side in (1, -1):
        for k, (lo, hi, c) in enumerate(((0, 10, green), (10, 20, red), (20, 30, blue))):
            r = slice(lo, hi + 1); V = P[r] + N[r]*.006*side; n = (hi - lo + 1); C = np.tile(c, (n*(nu + 1), 1)); m.put('HeroPaint', V.reshape(-1, 3), (N[r]*side).reshape(-1, 3), m.grid_faces(nu + 1, n), np.zeros((n*(nu + 1), 2)), C)
        def on(poly):      # white shapes laid on the cloth
            pts = []
            for (px, py) in poly:
                i, j = px/L*nu, py/H*nv; i0, j0 = min(int(i), nu - 1), min(int(j), nv - 1); fu, fv = i - i0, j - j0
                g = lambda A: (A[j0, i0]*(1 - fu) + A[j0, i0 + 1]*fu)*(1 - fv) + (A[j0 + 1, i0]*(1 - fu) + A[j0 + 1, i0 + 1]*fu)*fv
                pts.append((g(P) + g(N)*.016*side, g(N)*side))
            return pts
        ang = np.linspace(.62, tau - .62, 25); out = [(cx - .12 + .50*cos(a), cy + .50*sin(a)) for a in ang]; inn = [(cx - .02 + .40*cos(a), cy + .40*sin(a)) for a in np.linspace(.78, tau - .78, 25)]
        A, B = on(out), on(inn); m.put('HeroPaint', [p[0] for p in A + B], [p[1] for p in A + B], m.grid_faces(25, 2), np.zeros((50, 2)), white)
        star = [(cx + .34 + (.21 if k % 2 == 0 else .10)*cos(k*tau/16), cy + (.21 if k % 2 == 0 else .10)*sin(k*tau/16)) for k in range(16)]; A = on([(cx + .34, cy)] + star); m.put('HeroPaint', [p[0] for p in A], [p[1] for p in A], [[0, 1 + k, 1 + (k + 1) % 16] for k in range(16)], np.zeros((17, 2)), white)


# --- back and roofs -------------------------------------------------------------------------------------------------------------------------------
def back_low(sx):
    """The low building before each back tower. The stair comes down along the wall to its roof, turns, and goes down sideways to the forecourt."""
    k = -sx; f, top, end = 44.2, 4.36, 26.4
    span = lambda a, b: tuple(sorted((k*a, k*b)))
    with at(0, 0, 2):                                                                             # u = -x, d = y
        lo, hi = span(end, 53.0); H, dr = [], [(lo, hi, 4.2, .4, 1.)]
        for x in (28.6, 34.7, 46.1, 51.2):
            r = rect(k*x, 1.3, 1.3, 2.9); H.append(r); around(r, [(0, -.3), (0, 0), (0, .06), (.3, .06), (.34, .12), (.5, .12), (.52, 0)], f, skip_foot=False); window(r, f - .2, cols=(.5,), bars=())
        r = rect(k*40.4, 3.4, -.3, 3.1); H.append(r); around(r, [(0, -1.0), (0, 0), (0, .08), (.4, .08), (.42, 0)], f); flat(r, f - 1., 'HeroPaint', lin('3a2418'))
        for i in range(4):                                                                        # the wooden door in panels
            for j in range(4): box(k*40.4 - 1.25 + i*.84 - .30, k*40.4 - 1.25 + i*.84 + .30, f - 1.02, f - .95, .15 + j*.72, .72 + j*.72, mat='HeroPaint', tone=lin('4a2f20'), bevel=.02)
        for x in (31.7, 37.5, 43.3, 48.7): box(k*x - .22, k*x + .22, f - .02, f + .10, -.6, 3.76, bevel=.015)
        wall(lo, hi, -.6, top, f, H, dr); P = [(0, 3.75), (.06, 3.8), (.06, 3.95), (.2, 4.2), (.24, 4.22), (.24, 4.36), (-.5, 4.42)]
        L = [(lo, 35), (lo, f), (hi, f), (hi, 35)]; moulding(L[1:] if k > 0 else L[:3], P, wet=.35)
        slab(lo, hi, 34.0, f - .02, 4.36, mat='HeroRoof', size=5)
        for q, d, a, b in ((1, hi, -f, -34.), (3, -lo, 34., f)):
            with at(0, 0, q): wall(a, b, -.6, top, d)
        for n, x in ((5, 35.6), (3, 31.4)):
            for i in range(n): cooler(k*x + rng.uniform(-.05, .05), 37.2 + i*.75, 4.4, 1.0, 1.35, .42)
        turned(k*39.5, 38.5, [(1.9, 4.3), (1.9, 4.62), (.0, 5.7)], 4, mat='HeroPaint', tone=lin('8f9a98')); [tube([(k*39.5 + 1.34*a, 38.5 + 1.34*b, 4.62), (k*39.5, 38.5, 5.72)], .04, 4, tone=WHITE) for a in (-1, 1) for b in (-1, 1)]
        box(*span(44.6, 47.6), 37.4, 39.4, 4.3, 4.75, mat='HeroRoof', bevel=0)
        # tower foot behind it
        a, b = span(29.3, 52.6); H = []; dr = [(a, b, 10.8, .4, 1.1)]
        for x in (34.7, 40.5, 46.3): H += twin(k*x, 7.0, 35.6, dr)
        wall(a, b, 4.3, 10.9, 35.6, H, dr); ledge_top([(a, 14.48), (a, 35.6), (b, 35.6), (b, 14.48)], 10.85); slab(a, b, 14.5, 35.6, 10.9, mat='HeroStep', tint=.75)
        for q, d, a1, b1 in ((1, b, -35.6, -14.5), (3, -a, 14.5, 35.6)):
            with at(0, 0, q): wall(max(a1, -34.02), min(b1, 34.02), -.6, 10.9, d); wall(*((a1, -34.02) if q == 1 else (34.02, b1)), 4.2, 10.9, d)
        # first flight: eight steps, a landing, eighteen steps
        c, w = k*27.9, 1.16; z, d = 10.95, 34.25
        for i in range(27):
            t = .95 if i == 8 else .285; h = (10.95 - 4.40)/27; box(c - w - .005*(i % 2), c + w + .005*(i % 2), d - .1, d + t, z - h - .5, z - h, mat='HeroStep', tone=m.tones(1, .2)[0], bevel=.015); z -= h; d += t
        up, foot = 11.85, d
        for s in (-1, 1):
            with at(c + s*(w + .18), 0, 1):                                                       # u = the way back to the house
                line = [(-34.1, 4.3), (-34.1, up), (-35.0, up), (-foot - .1, 5.45), (-foot - .55, 5.45), (-foot - .55, 4.3)]; solid(line, -.17, .17)
                for (p, q), (r, t) in zip(line[1:4], line[2:5]): solid([(p, q), (r, t), (r, t + .12), (p, q + .12)], -.23, .23)
        # second flight, sideways to the middle, between two balustrades
        n, x1 = 24, 17.9; run = (end - x1)/n; h = (4.40 - .765)/n; d0, d1 = 42.1, f
        for i in range(n): box(*span(end - i*run + .05, end - (i + 1)*run), d0, d1 - .05, max(4.40 - (i + 1)*h - .9, -.3), 4.40 - (i + 1)*h, mat='HeroStep', tone=m.tones(1, .2)[0], bevel=.012)
        zt = lambda x: .75 + (x - x1)/(end - x1)*(4.40 - .75) + .12
        for q, d, flip in ((0, d1, 1), (2, -d0, -1)):
            with at(0, 0, q):
                g = k*flip; a, b = sorted((g*x1, g*end)); cut = [(g*(x1 - .1), zt(x1)), (g*end, zt(end)), (g*end, 6.), (g*(x1 - .1), 6.)]; cut = cut if m.area(cut) > 0 else cut[::-1]
                wall(a, b, -.6, zt(end), d, [cut], [(a, b, 3.9, .25, .8)], salt=73)
        for d in (d1 - .10, d0 + .10):
            for lift, thick, wide in ((-.42, .58, .30), (.80, .14, .28)): solid([(k*x1, zt(x1) + lift), (k*end, zt(end) + lift), (k*end, zt(end) + lift + thick), (k*x1, zt(x1) + lift + thick)], d - wide/2, d + wide/2)
            us = np.arange(x1 + .45, end - .3, .30)
            for x in us:
                if abs((x - x1) % 4.0 - 3.9) > .1: turned(k*x, d, [(.075, zt(x) + .10), (.05, zt(x) + .24), (.085, zt(x) + .44), (.045, zt(x) + .70), (.07, zt(x) + .82)], 6, False)
            for x, up in ((x1 + .1, 1.12), ((x1 + end)/2, 1.12), (end - .05, 1.12)): box(k*x - .2, k*x + .2, d - .2, d + .2, zt(x) - .3, zt(x) + up)
        box(*span(21.0, end + .1), 34.2, d0 + .1, -.3, .75, mat='HeroStep')                        # the forecourt goes on to the stair
    with at(0, 0): wall(*sorted((sx*52.5, sx*53.0)), -.6, top, -34.0, bevel=None)
    with at(0, 0): lo, hi = sorted((sx*29.3, sx*52.6)); wall(lo, hi, -.6, 10.9, -14.5, bevel=None, hide=[(*sorted((sx*29, sx*50)), -1, 11)])

def roofs():
    slab(-32.2, 32.2, -30.7, -15.4, ROOF, mat='HeroRoof', size=5); [slab(*sorted((s*31.9, s*47.9)), -15.8, 13.5, ROOF, mat='HeroRoof', size=5) for s in (-1, 1)]
    for q, y, half, d in ((0, 0, 32.33, -15.7), (2, 0, 32.33, 30.5), (1, 1.3, 15, 47.65), (3, 1.3, 15, 47.65), (1, 1.3, 15, -32.3), (3, 1.3, 15, -32.3)):
        with at(0, y, q): wall(-half, half, ROOF - .05, 42.41, d, bevel=None, back=True)
    for s in (-1, 1):
        slab(*sorted((s*31.9, s*32.4)), -15.8, -15.1, 42.408)                                          # the inner corner of the parapets
        for i in range(7): 
            with at(s*(22 + i*1.35), 27.5, 2): cooler(0, 0, ROOF, 1.1, 1.5, .5)
    with at(-3, 23): box(-3.2, 3.2, -2, 2, ROOF, ROOF + 2.6); box(-3.5, 3.5, -2.3, 2.3, ROOF + 2.6, ROOF + 2.75, mat='HeroRoof')
    for x, y in ((-40, 2), (40, -3), (12, 24)):
        with at(x, y): box(-1.6, 1.6, -1.1, 1.1, ROOF, ROOF + 1.5, mat='HeroPaint', tone=PLASTIC[2]*.7, bevel=.03); tube([(2.4, 0, ROOF), (2.4, 0, ROOF + 1.6), (2.4, .5, ROOF + 1.9)], .22, 10, tone=PLASTIC[2]*.6)
    # aerials on the right front tower
    with at(TX, TF):
        for q in range(3): w = q*tau/3; tube([(.1 + .55*cos(w), .55*sin(w), 47), (.1 + .10*cos(w), .10*sin(w), 53.6)], .03, 5, tone=lin('a7aaae'))
        for i in range(11): z = 47.4 + i*.55; r = .55 - .45*(z - 47)/6.6; tube([(.1 + r*cos(w), r*sin(w), z + (.25 if j % 2 else 0)) for j, w in enumerate(np.linspace(0, tau, 7))], .018, 4, tone=lin('a7aaae'))
        for u, d, z, r in ((-6.6, 6.2, 53.2, .16), (-6.0, 6.2, 53.4, .14), (6.2, 6.6, 52.9, .18), (4.5, 5, 52.4, .03), (5.0, 5.5, 53.2, .025), (-1.5, 4, 51.9, .025)): tube([(u, d, 47), (u, d, z)], r if r > .1 else r, 8, tone=PLASTIC[0]*.9)
        tube([(-1.6, 3, 47), (.1, 0, 52.6)], .025, 5, tone=lin('a7aaae')); tube([(2.2, 2, 47), (.1, 0, 52.6)], .025, 5, tone=lin('a7aaae'))

def added():
    """What people hung on the house later. Places as in the photographs where they show; the rest by feel."""
    with at(-TX, 0): cooler(-6.2, 36.7, 5.76, .85, .6, .32)
    with at(0, 0, 3):                                                                             # court side of the right front tower (looks to -x): u = -y
        d = -TX + 9.95
        cooler(15.8, d - .55, Z0, .8, 1.25, .34); rail(13.4, 17.6, d - .15, Z0); rail(19.6, 23.4, d - .15, Z0); rail(25.4, 29.2, d - .15, Z0); cooler(16.0, -TX + 7.7, Z1 + .02, .95, .85, .35)
    with at(TX - 9.95, -14.9, 3): dish(1.0, -.3, Z0 + .75, .55)
    with at(0, 0, 1):
        d = -TX + 9.95; rail(-17.6, -13.4, d - .15, Z0); rail(-23.4, -19.6, d - .15, Z0); rail(-29.2, -25.4, d - .15, Z0)
    for x, y, q, u, d, z in ((TX, TF, 0, -4.9, 7.0, Z1), (TX, TF, 0, 5.6, 6.9, Z1), (TX, TF, 1, -5.0, 7.0, Z1), (-TX, TF, 0, 5.9, 6.8, Z1), (-TX, TB, 2, 5.3, 7.0, Z1), (TX, TB, 2, 5.0, 7.0, Z1), (TX, TB, 2, 6.0, 7.0, Z1), (-TX, TF, 3, 5.2, 7.0, Z1)):
        with at(x, y, q): cooler(u, d, z + .02)
    for sx in (-1, 1):                                                                            # rain pipes beside the great windows
        with at(sx*TX, TF): tube([(sx*1.95, 7.2, Z0), (sx*1.95, 7.2, 21.8)], .055, 7, tone=m.TRIM*.8); tube([(-sx*2.6, 6.2, Z1), (-sx*2.6, 6.2, 30.4)], .05, 7, tone=m.TRIM*.8)
        for i in range(2):
            with at(sx*TX, TF): tube([(sx*9.9, 10.05, 21.2 + i*.1), (sx*9.9, 10.45, 21.3 + i*.1)], .05, 6, tone=WHITE)

def dish(u, d, z, r):
    n = 24; k = 6; q = np.linspace(0, 1, k); a = np.linspace(0, tau, n + 1); tilt = .5
    P = np.array([[(r*s*cos(w), .35*r*s*s, r*s*sin(w)) for w in a] for s in q]); R = np.array([[1, 0, 0], [0, cos(tilt), -sin(tilt)], [0, sin(tilt), cos(tilt)]]); N = np.array([[(-.7*s*cos(w), 1, -.7*s*sin(w)) for w in a] for s in q])
    P, N = P@R.T + np.array([u, d, z]), N@R.T
    for s in (1, -1): m.put('HeroPaint', P.reshape(-1, 3) + N.reshape(-1, 3)*.004*s, N.reshape(-1, 3)*s, m.grid_faces(n + 1, k), np.zeros((k*(n + 1), 2)), PLASTIC[0])
    tube([(u, d - .1, z - .75), (u, d - .1, z)], .035, 6, tone=BLACK*3); tube([(u, d + .05, z - r*.8), (u, d + .75, z + .35)], .015, 5, tone=BLACK*3); box(u - .05, u + .05, d + .70, d + .82, z + .30, z + .42, mat='HeroPaint', tone=PLASTIC[2])


# --- everything --------------------------------------------------------------------------------------------------------------------------------------
def build(part=None):
    parts = {}
    def do(name, f, *a):
        if part and name not in part: return
        f(*a)
    for sx in (1, -1):
        do('tower', tower, sx*TX, TF, (0, 1, 3), sx, 2)
        do('back', tower, sx*TX, TB, (2, 1 if sx > 0 else 3), sx, 0)
        do('foot', front_block, sx); do('back', back_low, sx)
    def court():
        with at(0, 0): range_face(22, 2.86, -15.2); court_low(22, 2.86, -15.2)
        for sx in (1, -1):
            q = 3 if sx > 0 else 1
            with at(0, 1.15, q): range_face(10, 2.815, -31.8); court_low(10, 2.815, -31.8, more=(.05, -.35) if q == 3 else (-.35, .05))
    def outer():
        for sx in (1, -1):
            with at(0, 1.15, 1 if sx > 0 else 3):
                sk = {(r, i) for r in (2, 3) for i in (4, 5)}; range_face(10, 2.815, 48.15, True, sk); loggia(48.15)
            with at(0, 1.35, 1 if sx > 0 else 3): side_arcade(3, 5.72, 50.05, wings=4.32, more=1.2)
    def rear():
        with at(0, 0, 2): range_face(22, 2.86, 31.0, True); side_arcade(9, 5.72, 32.9, portal=True, wings=4.41, more=0)
        with at(0, 0, 2):
            box(-21, 21, 34.2, 44.6, -.3, .75, mat='HeroStep')
            for i in range(5): box(-21.02 - i*.35, 21.02 + i*.35, 34.2, 45.0 + i*.35, -.3, .60 - i*.15, mat='HeroStep')
            steps(-4.6, 4.6, 34.2, .7, 1.7, 5, .33)
    do('court', court); do('outer', outer); do('rear', rear); do('foot', terrace); do('roof', roofs); do('roof', added)
    # the old model went down to -5: so does this one, out of sight
    def under():
        for u0, u1, d0, d1 in ((-52.3, -29.7, -35.6, 33.75), (29.7, 52.3, -35.6, 33.75), (-29.8, 29.8, -34.2, -15.0), (-58, 58, 31.6, 41.6)): box(u0, u1, d0, d1, -5., -.4, bevel=.01)
    do('foot', under)


def hull():
    """What a car bumps into: x, y (to the back), z. Stairs are ramps; galleries, columns and everything under half a metre are left out."""
    B, R = m.hull_box, m.hull_ramp
    B(-59, 59, -43.55, -31, -.6, .12)                                                                # paving along the road
    B(-32, 32, 15.2, 31.0, -.6, 42.4); B(-31.9, 31.9, -31.8, 15.2, -.6, 8.1); B(-29.75, 29.75, -31.85, -31.15, 8.0, 9.05)     # house, terrace in the court, its parapet
    B(-30.15, 30.15, 31.0, 34.2, -.6, 11.05); B(-30.15, 30.15, 31.0, 32.9, 11.05, 23.0)               # rear, its gallery
    B(-21, 21, 34.2, 44.6, -.6, .75); R(-22.4, 22.4, 44.6, 46.4, -.6, .75, .0, 'y'); R(21, 22.4, 34.2, 44.6, -.6, .75, .0, 'x'); R(-22.4, -21, 34.2, 44.6, -.6, .0, .75, 'x'); R(-4.6, 4.6, 34.2, 35.8, -.6, 1.7, .7, 'y')
    m.hull_prism([(-9.7, -36.4), (-6.45, -41.5), (6.45, -41.5), (9.7, -36.4)], -.6, 3.87); B(-9.7, 9.7, -36.4, -31.7, -.6, 3.87); R(-6.9, 6.9, -42.9, -41.5, -.6, .0, .30, 'y')       # podium
    B(-8.55, 8.55, -31.95, -30.6, 9.0, 12.2); B(-4.95, 4.95, -33.0, -30.6, 3.87, 13.9); B(-2.2, 2.2, -33.6, -30.6, 3.87, 15.3)
    for s in (-1, 1):
        X = lambda a, b: sorted((s*a, s*b)); up = lambda a, b: (a, b) if s > 0 else (b, a)            # heights at the low and the high x
        B(*X(4.55, 6.65), -42.65, -41.85, -.1, .68)                                                    # flower box
        R(*X(6.6, 10.6), -42.15, -37.4, -.6, .0, 2.79, 'y'); B(*X(9.6, 22.6), -37.4, -31.8, -.6, 2.79); R(*X(10.6, 22.54), -42.1, -37.4, -.6, .0, 2.79, 'y')
        B(*X(28.45, 45.2), -37.15, -31.8, -.6, 5.74); R(*X(31.16, 45), -41.95, -37.15, -.6, .0, 2.78, 'y'); B(*X(45, 58), -41.6, -33.75, -.6, 5.92)
        B(*X(29.7, 52.3), -33.75, -11.45, -.6, 11.05); B(*X(31.8, 48.15), -13.1, 15.5, -.6, 42.4); B(*X(48.15, 51.35), -12.75, 15.45, -.6, 11.05); B(*X(48.15, 50.05), -12, 15, 11.05, 23.0)
        B(*X(29.3, 52.6), 14.5, 35.6, -.6, 11.05); B(*X(26.4, 53), 34.0, 44.2, -.6, 4.4); R(*X(26.7, 29.1), 34.2, 42.6, 4.0, 10.95, 4.4, 'y'); R(*X(17.9, 26.4), 42.0, 44.3, -.6, *up(.77, 4.4), 'x')
        for y in (TF, TB):
            x = s*TX; B(x - 10, x + 10, y - 10, y + 10, 11.05, 23.0); B(x - 8.5, x + 8.5, y - 8.5, y + 8.5, 23.0, 50.0)
