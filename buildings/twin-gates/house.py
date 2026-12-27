"""Long stone house of the 1950s, Azerbaijan avenue: shops between round columns with carved heads, two gates two floors high for the streets that run through it, rows of balconies with carved stone ones on the third floor and round arches on the fourth, a deep cornice on brackets.
x along the avenue (to the north), y to the yard, z up from the pavement. The main house and a short wing at the north end."""
import numpy as np
from math import pi, cos, sin
import mason, bodies as b, stately as t, highflats as h, arcades as k
from faced import Side, lin

W, Y0, Y1, WX, WY = 73.08, -17.68, -.9, 57.7, 17.7                 # half the length, the front, the back of the main house; where the wing starts and ends
FOOT, F2, F3, F4, F5, WALL, EAVE = -3.3, 4.95, 8.35, 11.70, 15.05, 18.25, 19.6
S = lin('d0bc95')*.80; PINK, IRON = lin('c9a58c')*.80, k.IRON; SHOP = (.034, .041, .044); BROWN = np.array([.11, .055, .028])
GATES = (-28.2, 33.5); GW, GH, LOW, LH = 5.2, 7.9, 4.4, 4.5         # a gate: its width and height at the avenue, and at the yard
HALF = 3.4                                                         # half the width of the part with a gate
PARTS = [(-W, 'AWbbWWAWWbbW'), (GATES[0] - HALF, 'G'), (GATES[0] + HALF, 'WbbWAWWbbWWAWbbW'), (GATES[1] - HALF, 'G'), (GATES[1] + HALF, 'WbbWWAWbbWA')]      # W windows, b small balconies, A the carved balcony and the arch over it
EDGE = [(0, 0), (.10, .02), (.10, .24), (.22, .32), (.22, .44), (.80, .60), (.80, .88), (.98, 1.02), (.98, 1.20), (0, 1.36)]


def glass(s, q, hood=True, sill=True):
    m, w, f, e, r = q; t.window(s, q, split=(2, 1), o=-.23, tone=k.WHITE if t.dice.random() < .8 else k.WOOD); s.box(m - w/2, m + w/2, -.27, -.185, e - (r or 0) - (.10 if r else .62), e - (r or 0) - (.04 if r else .56), 'HeroPaint', k.WHITE*.9)
    if r: [s.plate(t.arch(m, w, e, r, 10, g1) + t.arch(m, w, e, r, 10, g0)[::-1], .0, o, 'HeroStone', S*1.05) for g0, g1, o in ((.0, .14, .08), (.24, .36, .10))]
    elif hood: s.box(m - w/2 - .14, m + w/2 + .14, .0, .07, e, e + .16, 'HeroStone', S*1.03); s.box(m - w/2 - .24, m + w/2 + .24, .0, .16, e + .16, e + .26, 'HeroStone', S*1.05)
    if sill: s.box(m - w/2 - .14, m + w/2 + .14, -.05, .14, f - .12, f - .005, 'HeroStone', S*1.03)


def carved(s, m, z, w=3.0, deep=1.05):
    """The stone balcony: a moulded slab on two scroll brackets, a wall of panels with a cross pattern."""
    a, c = m - w/2, m + w/2; s.box(a, c, .0, deep, z - .16, z, 'HeroStone', S*1.05); s.box(a + .08, c - .08, .0, deep - .08, z - .30, z - .158, 'HeroStone', S); s.box(a + .18, c - .18, .0, deep - .18, z - .42, z - .298, 'HeroStone', S*.97)
    for u in (a + .45, c - .45): b.along([(*s.at(u + .13, 0.), 0.), (*s.at(u - .13, 0.), 0.)], [(0., z - 1.25), (.14, z - 1.25), (.24, z - 1.02), (.18, z - .86), (.55*deep, z - .66), (.76*deep, z - .54), (.78*deep, z - .41), (0., z - .41)], 'HeroStone', S*1.03)
    s.box(a + .02, c - .02, deep - .16, deep - .06, z, z + .84, 'HeroStone', S*.90); s.box(a - .02, c + .02, deep - .20, deep - .01, z + .84, z + .97, 'HeroStone', S*1.06); x = np.linspace(a + .12, c - .12, 5); s.box(x - .096, x + .096, deep - .17, deep - .015, z + .001, z + .842, 'HeroStone', S*1.05)
    for p, q in zip(x, x[1:]): u = (p + q)/2; s.box(u - .035, u + .035, deep - .10, deep - .03, z + .12, z + .74, 'HeroStone', S*1.05); s.box(p + .16, q - .16, deep - .10, deep - .034, z + .39, z + .46, 'HeroStone', S*1.05)
    for u in (a + .02, c - .14): s.box(u + .004, u + .116, .0, deep - .16, z, z + .84, 'HeroStone', S*.93); s.box(u - .03, u + .15, .0, deep - .20, z + .84, z + .965, 'HeroStone', S*1.06)


def level(s, plan, U, a, c, ends, shops=True):
    """The four floors over the shops and, if wanted, the shops, for the rows at U."""
    H, G, d = [], [], t.dice
    for m, x in zip(U, plan):
        small = x == 'b'; A = x == 'A'
        H += [(m, 1.3, F2 + (.06 if A or (small and shops) else .75), F2 + 2.55, None), (m, 1.3, F3 + (.06 if A or small else .75), F3 + 2.55, None), (m, 1.3, F4 + (.06 if A or small else .75), F4 + (2.75 if A else 2.55), .65 if A else None), (m, 1.3, F5 + .75, F5 + 2.45, None)]
        G.append((m, 1.6, .15, 3.1, None) if A else (m, 2.35, .45, 3.75, None))
    if shops: t.wall(s, a, c, FOOT, F2 - .35, G, tone=S*.92)
    t.wall(s, a, c, F2 - .35 if shops else F3 - .2, WALL, [q for q in H if shops or q[2] > F3], tone=S)
    for q in H:
        if not shops and q[2] < F3: continue
        door = min(abs(q[2] - f - .06) for f in (F2, F3, F4)) < .01; glass(s, q, hood=q[2] < F5, sill=not door)
        if d.random() < .17 and q[2] < F5: h.cooler(s, q[0] + (1.18 if q[0] + 1.8 < c else -1.18), q[2] + (1.2 if door else .2))
    for m, x in zip(U, plan):
        if x == 'b': [k.balcony(s, m, f, w=2.15, deep=.85) for f in ((F2, F3, F4) if shops else (F3, F4))]
        if x == 'A':
            if shops: k.balcony(s, m, F2, w=2.6, deep=.95)
            carved(s, m, F3); k.balcony(s, m, F4, w=2.5, deep=.95)
    if not shops: return
    for (m, w, f, e, _), x in zip(G, plan):
        if x == 'A': s.box(m - .8, m + .8, -.36, -.29, f, e, 'HeroPaint', BROWN*.6); s.box([m - .72, m + .04], [m - .04, m + .72], -.30, -.26, f + .15, 2.35, 'HeroPaint', BROWN*1.3); s.box(m - .72, m + .72, -.30, -.262, 2.5, 2.98, 'HeroPaint', SHOP); [s.box([m - .8 - g1, m + .8 + g0], [m - .8 - g0, m + .8 + g1], .0, o, FOOT, e, 'HeroStone', S*1.04) or s.box(m - .8 - g1, m + .8 + g1, .0, o, e + g0, e + g1, 'HeroStone', S*1.04) for g0, g1, o in ((.0, .16, .06), (.16, .32, .13))]; s.box(m - 1.1, m + 1.1, .0, .55, FOOT, .13, 'HeroStep', S*.6)
        else: s.box(m - w/2, m + w/2, -.36, -.30, f, e, 'Glass', SHOP); v = np.array([m - w/2 + .04, m + w/2 - .04]); s.box(v - .04, v + .04, -.30, -.21, f, e, 'HeroPaint', BROWN); s.box(m - w/2, m + w/2, -.30, -.215, [f, 2.75, e - .08], [f + .08, 2.83, e], 'HeroPaint', BROWN); s.box(m - w/2 - .15, m + w/2 + .15, .0, .14, e + .02, e + .14, 'HeroStone', S*1.04); s.box(m - w/2 - .05, m + w/2 + .05, -.05, .10, f - .12, f - .005, 'HeroStone', S)
    p = U[1] - U[0]
    for v in [m + p/2 for m in U[:-1]]:                            # round columns with carved heads
        s.box(v - .45, v + .45, .0, .52, FOOT, .42, 'HeroStone', S*.9); t.turn(s.at(v, .10), [(.40, .41), (.40, .50), (.35, .58), (.33, .66), (.31, 3.32), (.35, 3.37), (.31, 3.42), (.40, 3.70), (.36, 3.76), (.46, 3.98)], 'HeroStone', PINK, 14); s.box(v - .48, v + .48, .0, .58, 3.97, 4.10, 'HeroStone', S*1.05)
        z = 3.42; [s.box(v + .36*sin(g) - .06, v + .36*sin(g) + .06, .10 + .36*cos(g) - .05, .10 + .36*cos(g) + .06, z + .06, z + .30, 'HeroStone', PINK*1.08) for g in (-1.0, -.35, .35, 1.0)]


def bands(s, a, c, low=True):
    """The belts and the cornice on brackets."""
    s.box(a, c, .0, .07, FOOT, .40, 'HeroStone', S*.8) if not low else None
    if low: t.moulding(s, a, c, F2 - .62, prof=[(0, 0), (.12, .02), (.12, .20), (.26, .28), (.26, .42), (0, .46)], tone=S*1.05)
    t.moulding(s, a, c, F3 - .34, prof=[(0, 0), (.08, .02), (.08, .14), (.17, .20), (.17, .32), (0, .35)], tone=S*1.05); t.moulding(s, a, c, F5 + .28, prof=[(0, 0), (.07, .02), (.07, .12), (.14, .16), (.14, .24), (0, .27)], tone=S*1.05)
    n = max(2, round((c - a)/1.05)); x = a + (np.arange(n) + .5)*(c - a)/n; [s.box(x - .13, x + .13, .20, o, WALL + z0, WALL + z1, 'HeroStone', S*1.03) for o, z0, z1 in ((.74, .40, .575), (.48, .22, .402))]


def gatepart(s, g):
    """The part with a gate. g: its middle on the side."""
    a, c = g - HALF, g + HALF; hole = (g, GW, FOOT, GH, GW/2); t.wall(s, a, c, FOOT, F3 - .2, [hole], tone=S*.95); D = Y1 - Y0; P = t.arch(g, GW, GH, GW/2, 16)
    s.plate([(g - GW/2, GH + .02)] + P[:9], -D + .45, -.451, 'HeroStone', S*.75); s.plate(P[8:] + [(g + GW/2, GH + .02)], -D + .45, -.451, 'HeroStone', S*.75); s.box([g - GW/2 - .5, g + GW/2 + .002], [g - GW/2 - .002, g + GW/2 + .5], -D + .45, -.451, FOOT, GH + .02, 'HeroStone', S*.75)
    for g0, g1, o in ((.0, .22, .20), (.22, .42, .12)): q, r = t.arch(g, GW, GH, GW/2, 16, g1), t.arch(g, GW, GH, GW/2, 16, g0); s.plate(q + r[::-1], .0, o, 'HeroStone', S*1.06)
    s.box([g - GW/2 - .62, g + GW/2], [g - GW/2, g + GW/2 + .62], .0, .26, FOOT, GH - GW/2 - .012, 'HeroStone', S*1.02); s.box([g - GW/2 - .70, g + GW/2 + .006], [g - GW/2 - .006, g + GW/2 + .70], .0, .34, GH - GW/2 - .30, GH - GW/2, 'HeroStone', S*1.06)
    U = [g - 1.7, g + 1.7]; H = [(m, 1.3, f + u, f + 2.55 - (.1 if f == F5 else 0.), None) for m in U for f, u in ((F3, .06), (F4, .06), (F5, .75))]; t.wall(s, a, c, F3 - .2, WALL, H, tone=S); [glass(s, q, hood=q[2] < F5, sill=q[2] > F5) for q in H]; k.balcony(s, g, F3, w=5.6, deep=1.0); [k.balcony(s, m, F4, w=2.2, deep=.85) for m in U]


def lay():
    t.dice = np.random.default_rng(81); t.STONE, t.FRAME = S, k.WHITE; k.S, k.RED = S, S*.98; h.plain_panes(((.055, .066, .074), (.040, .049, .056), (.080, .094, .104)))
    s = Side((-W, Y0), (W, Y0)); E = [(x + W, plan) for x, plan in PARTS]
    for i, (a, plan) in enumerate(E):
        c = E[i + 1][0] if i + 1 < len(E) else s.L
        if plan == 'G': gatepart(s, (a + c)/2)
        else: p = (c - a)/len(plan); level(s, plan, [a + (j + .5)*p for j in range(len(plan))], a, c, None); bands(s, a, c); [t.turn(s.at(v, .12), [(0., .3), (.055, .3), (.055, WALL), (0., WALL)], 'HeroPaint', S*.8, 6) for v in ((a + 2*p, c - 2*p) if i in (0, 4) else (a + 4*p,))]
    for g in GATES: u = g + W; q = s.part(u - HALF, u + HALF); t.moulding(q, 0., q.L, F5 + .28, prof=[(0, 0), (.07, .02), (.07, .12), (.14, .16), (.14, .24), (0, .27)], tone=S*1.05); x = (np.arange(6) + .5)*q.L/6; [q.box(x - .13, x + .13, .20, o, WALL + z0, WALL + z1, 'HeroStone', S*1.03) for o, z0, z1 in ((.74, .40, .575), (.48, .22, .402))]
    # the two ends
    for a, c, plan in (((-W, Y1), (-W, Y0), 'WWAWW'), ((W, Y0), (W, WY), 'WWAWWWWAWW')):
        r = Side(a, c); n = len(plan); U = [(i + .5)*r.L/n for i in range(n)]; H = []
        for m, x in zip(U, plan): H += [(m, 1.3, f + (.06 if x == 'A' else .75), f + (2.75 if x == 'A' and f == F4 else 2.55), .65 if x == 'A' and f == F4 else None) for f in (F2, F3, F4)] + [(m, 1.3, F5 + .75, F5 + 2.45, None), (m, 1.3, 1.25, 3.4, None) if x == 'W' else (m, 1.5, .95, 3.4, None)]
        t.wall(r, .46, r.L - .46, FOOT, WALL, H, tone=S)
        for q in H:
            if q[1] > 1.4: r.box(q[0] - .75, q[0] + .75, -.33, -.26, q[2], q[3], 'HeroPaint', BROWN); [r.box(q[0] - .9 - .24*j, q[0] + .9 + .24*j, -.3, .6 + .24*j, FOOT if j == 5 else .944 - .16*j - .18, .944 - .16*j, 'HeroStep', S*(.60 + .02*(j % 2))) for j in range(6)]
            else: door = min(abs(q[2] - f - .06) for f in (F2, F3, F4)) < .01; glass(r, q, hood=q[2] < F5, sill=not door)
        for m, x in zip(U, plan):
            if x == 'A': k.balcony(r, m, F2, w=2.6, deep=.95); carved(r, m, F3); k.balcony(r, m, F4, w=2.5, deep=.95)
        bands(r, .004, r.L - .004, False); t.turn(r.at(.6, .12), [(0., .3), (.055, .3), (.055, WALL), (0., WALL)], 'HeroPaint', S*.8, 6)
    # the yard
    for a, c in (((WX, Y1), (-W, Y1)), ((WX, WY), (WX, Y1)), ((W, WY), (WX, WY))):
        r = Side(a, c); n = max(3, round(r.L/3.5)); G = [WX - g for g in GATES] if a[1] == c[1] == Y1 else []; U = [(i + .5)*r.L/n for i in range(n)]; H = [(m, 1.25, f + .75, f + 2.45, None) for m in U for f in (F3, F4, F5)]; L = [(m, 1.25, f + .75, f + 2.45, None) for m in U for f in (.3, F2) if all(abs(m - g) > LOW/2 + .8 for g in G)] + [(g, LOW, FOOT, LH, 1.5) for g in G]
        u0, u1 = (.0 if a == (WX, Y1) else .46 if a == (W, WY) else .46), r.L - (.0 if c == (WX, Y1) else .46 if c == (-W, Y1) else .0); t.wall(r, u0, u1, FOOT, F3 - .2, L, tone=S*.86); t.wall(r, u0, u1, F3 - .2, WALL, H, tone=S*.88); [t.window(r, q, split=(2, 1), o=-.2, tone=k.WHITE if t.dice.random() < .7 else k.WOOD) for q in H + L if q[1] < 2]; [r.box(q[0] - .72, q[0] + .72, -.05, .1, q[2] - .1, q[2] - .004, 'HeroStone', S*.9) for q in H + L if q[1] < 2]
    t.ledge([(0., Y1), (-W, Y1), (-W, Y0), (W, Y0), (W, WY), (WX, WY), (WX, Y1), (0., Y1)], WALL - .02, prof=EDGE, tone=S*1.04)
    g = .9; b.prism([(-W - g, Y0 - g), (W + g, Y0 - g), (W + g, WY + g), (WX - g, WY + g), (WX - g, Y1 + g), (-W - g, Y1 + g)], EAVE - .06, EAVE + .02, 'HeroRoof', (.20, .19, .18), below=True)
    for (x0, x1, y0, y1) in ((-W - .5, W + .5, Y0 - .5, Y1 + .5), (WX - .5, W + .496, Y1 - 6., WY + .5)): t.steep([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], EAVE, EAVE + (1.5 if y1 < 0 else 1.45), 6.6, mat='HeroRoof', tone=(.21, .20, .19))
    for x in np.arange(-62., 66., 15.4): b.box(x - .6, x + .6, -7.4, -6.6, EAVE + .6, EAVE + 2.3, 'HeroStone', S*.95); b.box(x - .7, x + .7, -7.5, -6.5, EAVE + 2.3, EAVE + 2.42, 'HeroStone', S)


def hull():
    mason.hull.clear(); X = [-W] + [v for g in GATES for v in (g - GW/2, g + GW/2)] + [W]
    for a, c in zip(X[::2], X[1::2]): mason.hull_box(a, c, Y0, Y1, FOOT, EAVE)
    for g in GATES: mason.hull_box(g - GW/2, g + GW/2, Y0, Y1, 5.2, EAVE)
    mason.hull_box(WX, W, Y1, WY, FOOT, EAVE)
