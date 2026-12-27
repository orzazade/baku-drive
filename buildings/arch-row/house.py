"""Long house of the 1950s on Nizami street: tall round shop arches with stone frames in three steps, a glazed bay with a dark tin dome in one of them, four floors of rough brown stone above with small stone balconies, a toothed ledge under the top floor, a wide cornice.
x along the street as seen from it (to the east), y to the back (north), z up from the pavement."""
import numpy as np
from math import pi, cos, sin, tau
import mason, bodies as b, stately as t, classic as c, highflats as h
from faced import Side, lin

FOOT, X0, X1, Y0, Y1 = -3.4, -20.95, 63.65, -8.15, 4.0                                     # the long house
WX, WY0, WY1 = -35.55, -5.98, 12.8                                                        # the wing at the west end, set back
F1, F2, F3, F4, EAVE = 6.35, 9.95, 13.4, 16.85, 20.1; TOP = 20.8; RIDGE = 23.4
L = X1 - X0
LIME, BROWN, LIGHT, FRAME, GLASS, TIN, WHITE = lin('b9a581')*.82, lin('9f8c6c')*.80, lin('cdbf9f')*.84, np.array([.045, .062, .068]), (.026, .042, .046), np.array([.050, .052, .055]), np.array([.68, .68, .66])
# the foot from the left: (middle, kind, width, top, rise). r small window, a arch, A tall arch, D arch with a door, B arch with the bay
EAST = ((81.7, 'r', 1.15, 3.25, 0.), (78.1, 'a', 2.2, 4.75, 1.65), (74.7, 'r', 1.15, 3.25, 0.), (70.2, 'A', 3.0, 5.35, 2.1), (64.1, 'B', 4.3, 5.75, 2.35), (57.9, 'A', 3.7, 5.75, 2.3))
MIDDLE = ((51.8, 'A', 3.0, 5.35, 2.1), (47.2, 'd', 1.35, 3.1, 0.), (42.3, 'A', 3.7, 5.75, 2.3), (37.4, 'd', 1.35, 3.1, 0.), (32.8, 'A', 3.0, 5.35, 2.1))
WEST = tuple((L - m, 'D' if i == 5 else 'A' if k == 'B' else k, 3.7 if k == 'B' else w, e, r) for i, (m, k, w, e, r) in enumerate(EAST))
OPEN = tuple(sorted(EAST + MIDDLE + WEST)); RING = .20                                     # every arch has three rings, each this wide
NW = 28; MX = 1.35 + (L - 2.7)*np.arange(NW)/(NW - 1)                                      # the windows above
BALC = {F1: ((1, 1), (2, 1), (12, 2), (25, 1), (26, 1)), F2: ((3, 2), (8, 2), (18, 2), (23, 2)), F3: ((1, 2), (6, 1), (12, 2), (20, 2), (25, 2)), F4: ((3, 2), (9, 2), (17, 2), (23, 2))}
PANE = ((.040, .046, .052), (.030, .036, .042), (.062, .068, .072))
BAY = np.array([[-2.2, .0], [-2.2, .75], [-1.45, 1.5], [1.45, 1.5], [2.2, .75], [2.2, .0]])


def rings(s, m, w, e, r, f):
    """Three stone steps that lead into the arch; w, e, r belong to the glass."""
    for k in range(3):
        g0, g1, o = RING*k, RING*(k + 1), -.36 + .16*k; p, q = t.arch(m, w, e, r, n=18, grow=g1), t.arch(m, w, e, r, n=18, grow=g0); tone = LIME*(1.02 + .02*k)
        s.plate(p + q[::-1], -.62, o, 'HeroStone', tone); s.box([m - w/2 - g1, m + w/2 + g0], [m - w/2 - g0, m + w/2 + g1], -.62, o - .002, f, e - r, 'HeroStone', tone)
    p, q = t.arch(m, w, e, r, n=18, grow=RING*3 + .16), t.arch(m, w, e, r, n=18, grow=RING*3 - .035); s.plate(p + q[::-1], -.02, .075, 'HeroStone', LIME*1.08); s.box([m - w/2 - RING*3 - .16, m + w/2 + RING*3 - .035], [m - w/2 - RING*3 + .035, m + w/2 + RING*3 + .16], -.02, .073, f, e - r, 'HeroStone', LIME*1.08)
    s.box([m - w/2 - RING*3 - .24, m + w/2 + RING*3 - .10], [m - w/2 - RING*3 + .10, m + w/2 + RING*3 + .24], -.03, .13, f - .005, f + .32, 'HeroStone', LIME*.95)


def shopglass(s, m, w, e, r, f, door=False):
    """Dark glass with a metal frame in an arch, the red and green line at the height of a counter."""
    o = -.50; p = t.arch(m, w, e, r, n=18, grow=.02); s.plate([(m - w/2 - .02, f), (m + w/2 + .02, f)] + p[::-1], o - .05, o, 'Glass', GLASS); a, d = m - w/2, m + w/2; q, i = t.arch(m, w, e, r, n=18, grow=.02), t.arch(m, w, e, r, n=18, grow=-.09); s.plate(q + i[::-1], o - .03, o + .07, 'HeroMetal', FRAME); s.box([a - .02, d - .09], [a + .09, d + .02], o - .03, o + .068, f, e - r, 'HeroMetal', FRAME)
    n = 4; x = a + w*np.arange(1, n)/n; top = np.array([e - r + r*max(0., 1 - ((v - m)/(w/2))**2)**.5 for v in x]) - .04; s.box(x - .035, x + .035, o - .02, o + .055, f, top, 'HeroMetal', FRAME); s.box(a, d, o - .02, o + .050, [f, f + .92, e - r - .04], [f + .10, f + 1.0, e - r + .04], 'HeroMetal', FRAME)
    if not door:
        s.box(a + .09, d - .09, o - .01, o + .03, f + .10, f + .92, 'HeroMetal', FRAME*1.25); s.box(a + .02, d - .02, o + .03, o + .085, [f + 1.02, f + 1.075], [f + 1.05, f + 1.105], 'HeroPaint', np.array([(.30, .03, .03), (.03, .16, .06)]))
    else:
        s.box([m - .92, m + .04], [m - .04, m + .92], o - .01, o + .075, f + .02, f + 2.25, 'HeroWood', (.10, .055, .032)); s.box([m - .78, m + .18], [m - .18, m + .78], o + .07, o + .088, f + .25, f + 1.0, 'HeroWood', (.14, .08, .045)); s.box([m - .78, m + .18], [m - .18, m + .78], o + .07, o + .088, f + 1.15, f + 2.1, 'HeroWood', (.14, .08, .045)); s.box([m - .11, m + .08], [m - .08, m + .11], o + .085, o + .13, f + 1.0, f + 1.25, 'HeroMetal', (.5, .45, .3))


def bay(s, m):
    """The glazed bay with its tin dome and the three steps round it."""
    P = [s.at(m + u, o) for u, o in BAY]; z0, z1, crown = .50, 3.55, 5.55; k = lambda g: [s.at(m + u*(1 + g/2.2), max(o, 0)*(1 + g/1.5) - .02) for u, o in BAY]
    for j, (g, z) in enumerate(((1.0, .16), (.66, .32), (.32, .48))): b.prism(k(g), FOOT, z, 'HeroStep', LIME*(.86 + .03*j))
    b.prism([tuple(p) for p in k(.05)], FOOT, z0 + .02, 'HeroStone', LIME*.95)
    for i in range(5):
        q = Side(P[i], P[i + 1]); W = q.L; n = 3 if i == 2 else 1; q.box(.03, W - .03, -.10, -.04, z0, z1, 'Glass', GLASS, skip=(4,)); x = np.linspace(0, W, n + 1); q.box(np.maximum(x - .045, 0.), np.minimum(x + .045, W), -.12, .03, z0, z1, 'HeroMetal', FRAME); q.box(.0, W, -.11, .022, [z0, z0 + .85, z1 - .62], [z0 + .10, z0 + .93, z1 - .55], 'HeroMetal', FRAME); q.box(.05, W - .05, -.05, -.01, z0 + .1, z0 + .85, 'HeroMetal', FRAME*1.25); q.box(.0, W, .0, .042, [z0 + .95, z0 + 1.005], [z0 + .98, z0 + 1.035], 'HeroPaint', np.array([(.30, .03, .03), (.03, .16, .06)]))
        q.box(-.04, W + .04, -.14, .12, z1, z1 + .10, 'HeroMetal', TIN*1.2); q.box(.0, W, -.5, -.42, z0, z1, 'HeroPaint', (.02, .025, .027), skip=(4,)) if i in (1, 2, 3) else None
    # the dome: curved tin plates between ribs, open side to the wall
    v = np.linspace(0, 1, 8)*pi/2; A = np.array([s.at(m + u*1.03, o*1.04) for u, o in BAY]); c0 = s.at(m, 0.); R = [[np.array([*(c0 + (p - c0)*max(cos(a)**.8, .02)), z1 + .10 + (crown - z1)*sin(a)]) for p in A] for a in v]
    for lo, hi in zip(R, R[1:]):
        for i in range(5):
            n = np.cross(lo[i + 1] - lo[i], hi[i] - lo[i]); n /= max(np.linalg.norm(n), 1e-9); b.quads([[lo[i], lo[i + 1], hi[i + 1], hi[i]]], [n], 'HeroMetal', TIN*(1 + .05*(i % 2)))
        b.bars(lo[1:5], hi[1:5], .05, .05, 'HeroMetal', TIN*1.5)
        x = [(lo[2] + (lo[3] - lo[2])*f, hi[2] + (hi[3] - hi[2])*f) for f in (1/3, 2/3)]; b.bars([a for a, d in x], [d for a, d in x], .04, .04, 'HeroMetal', TIN*1.4)
    s.box(m - .30, m + .30, .0, .10, crown + .02, crown + .16, 'HeroMetal', TIN*1.3)


def street():
    s = Side((X0, Y0), (X1, Y0)); H, G = [], []
    for m, k, w, e, r in OPEN:
        f = .55 if k in 'aAB' else .16 if k in 'Dd' else 1.05; G.append((m, w + (RING*6 if k in 'aADB' else 0.), f, e + (RING*3 if k in 'aADB' else 0.), r + RING*3 if k in 'aADB' else 0.))
    c.wall(s, 0., L, FOOT, F1 - .16, G, tone=LIME, joints=.82, o=.014, gap=.008, back=.97, thick=.62)
    for (m, k, w, e, r), g in zip(OPEN, G):
        f = g[2]
        if k in 'aAD': rings(s, m, w, e, r, f); shopglass(s, m, w, e, r, f, k == 'D'); s.box(m - w/2 - RING*3, m + w/2 + RING*3, -.62, .02, f - .06, f + .004, 'HeroStone', LIME*.9)
        elif k == 'B': rings(s, m, w, e, r, f); s.box(m - w/2 - RING*3, m + w/2 + RING*3, -.75, -.60, f, e + RING*3, 'HeroPaint', (.018, .022, .024)); bay(s, m)
        elif k == 'r': h.plain_panes((GLASS,), 'Glass'); t.window(s, g, split=(1, 3), o=-.30, tone=FRAME, bar=.07); h.plain_panes(PANE); s.box(m - w/2 - .14, m + w/2 + .14, -.1, .10, f - .15, f - .004, 'HeroStone', LIME*.93); s.box(m - w/2, m + w/2, -.27, -.20, [f + .55, f + .605], [f + .58, f + .635], 'HeroPaint', np.array([(.30, .03, .03), (.03, .16, .06)]))
        else: s.box(m - w/2, m + w/2, -.36, -.28, f, e - .5, 'HeroWood', (.13, .075, .042)); s.box([m - w/2 + .12, m + .07], [m - .07, m + w/2 - .12], -.281, -.26, f + .2, e - .7, 'HeroWood', (.17, .10, .055)); s.box(m - w/2, m + w/2, -.36, -.26, e - .5, e - .43, 'HeroWood', (.13, .075, .042)); s.box(m - w/2, m + w/2, -.36, -.30, e - .43, e, 'Glass', GLASS); c.frame(s, g, wide=.20, out=.07, tone=LIME*1.06); s.box(m - w/2 - .3, m + w/2 + .3, .0, .8, FOOT, .15, 'HeroStep', LIME*.85)
    # the foot between the openings
    A = [(m - w/2 - .85, m + w/2 + .85) if k in 'aAB' else (m - w/2 - .84, m + w/2 + .84) if k == 'D' else (m - w/2 - .2, m + w/2 + .2) for m, k, w, e, r in OPEN if k != 'r']; e = np.r_[.008, np.array(A).ravel(), L - .008]; k = e[1::2] - e[::2] > .1; s.box(e[::2][k], e[1::2][k], .0, .13, FOOT, .50, 'HeroStone', LIME*.88); s.box(e[::2][k], e[1::2][k], .0, .17, .50, .60, 'HeroStone', LIME*.98)
    for m, kk, w, e_, r in OPEN:
        if kk in 'aA': s.box(m - w/2 - .85, m + w/2 + .85, -.02, .11, FOOT, .49, 'HeroStone', LIME*.90)
    # the upper floors
    door = {z: {i for a, n in v for i in range(a, a + n)} for z, v in BALC.items()}
    for z in (F1, F2, F3, F4):
        for i, m in enumerate(MX): d = i in door[z]; H.append((m, 1.30, z + (.06 if d else .75), z + 2.62, 0.))
    c.wall(s, 0., L, F1 - .16, EAVE + .1, H, tone=BROWN, joints=.48, o=.018, gap=.014, back=.90)
    s.box(.004, L - .004, .0, .07, F1 - .18, F1 - .03, 'HeroStone', LIME*1.03)
    for j, q in enumerate(H):
        i, z = j % NW, (F1, F2, F3, F4)[j//NW]; d = i in door[z]; c.sash(s, q, split=(2, 2), tone=WHITE, sill=False, o=-.20, bar=.07)
        if not d:
            s.box(q[0] - .85, q[0] + .85, -.05, .17, q[2] - .15, q[2] - .004, 'HeroStone', LIGHT*.93)
            if z == F1 and i % 3 != 2: x = q[0] + np.linspace(-.66, .66, 5); s.box(x - .085, x + .085, .0, .15, q[2] - .40, q[2] - .148, 'HeroStone', LIGHT*.80); s.box(q[0] - .80, q[0] + .80, .0, .052, q[2] - .46, q[2] - .39, 'HeroStone', LIGHT*.8)
    # the toothed ledge under the top floor, corner stones
    x = np.arange(.25, L - .1, .42); s.box(x - .11, x + .11, .0, .17, F4 - .62, F4 - .34, 'HeroStone', LIGHT*.78); s.box(.012, L - .012, .0, .22, F4 - .342, F4 - .20, 'HeroStone', LIGHT*.90); s.box(.012, L - .012, .0, .055, F4 - .74, F4 - .62, 'HeroStone', LIGHT*.85)
    for u in (0., L - .7): k = np.arange(24); z = F1 + k*.56; k = z < EAVE - .6; s.box(u if u else -.004, u + (.704 if u else .7), .0, .06 + .0*k[k], z[k] + .02, z[k] + .54, 'HeroStone', LIGHT*.82)
    # balconies: small ones of stone, some with iron
    for z, v in BALC.items():
        for a, n in v:
            m0, m1 = MX[a] - 1.0, MX[a + n - 1] + 1.0; stone = z == F1 or (a + n) % 2 == 0; c.balcony(s, m0, m1, z, out=1.0, high=.95, tone=LIGHT*(1.12 if a in (2, 25, 12) else .84), rail='stone' if stone else 'iron')
            if (a*7 + n + int(z)) % 4 == 0: s.box(m0, m1, .0, 1.15, z + 2.82, z + 2.88, 'HeroMetal', TIN*1.4); s.box([m0 + .02, m1 - .07], [m0 + .07, m1 - .02], .02, 1.1, z + 2.70, z + 2.821, 'HeroMetal', TIN)
    # rain pipes, coolers
    q = np.arange(10)*tau/10
    for u in (61.0, 54.9, 29.8, 24.0):
        i = int(np.argmin(abs(MX[:-1] + (MX[1] - MX[0])/2 - u))); u = MX[i] + (MX[1] - MX[0])/2; p = s.at(u, .30); b.prism([(p[0] + .08*cos(v), p[1] + .08*sin(v)) for v in q], .62, EAVE + .1, 'HeroMetal', (.13, .15, .17)); s.box(u - .06, u + .06, .0, .30, [2.6, 5.6, 9.2, 12.6, 19.4], [2.64, 5.64, 9.24, 12.64, 19.44], 'HeroMetal', (.10, .11, .12))
    for i, z in ((22, F1), (24, F1), (19, F1), (9, F1), (5, F2), (11, F2), (15, F2), (21, F2), (26, F2), (3, F3), (9, F3), (16, F3), (23, F3), (6, F4), (13, F4), (21, F4)): h.cooler(s, MX[i] + (MX[1] - MX[0])/2, z + 1.05)


def plain(p, q, n, holes=(), lo=.0, hi=.0, tone=BROWN, foot=True, joints=0., skip=()):
    s = Side(p, q); W = s.L; X = W*(np.arange(n) + .5)/n if n else []; H = [(m, 1.30, z + .75, z + 2.62, 0.) for z in (F1, F2, F3, F4) for m in X]; G = list(holes) + ([(m, 1.3, 1.3, 3.6, 0.) for i, m in enumerate(X) if i not in skip] if foot else []); c.wall(s, lo, W - hi, FOOT, EAVE + .1, H + G, tone=tone, joints=joints)
    for u in H + [g for g in G if g[4] == 0. and g[2] > 1.]: c.sash(s, u, split=(2, 2), tone=WHITE, stone=LIGHT*.85, o=-.20, bar=.07)
    s.box(lo, W, .0, .10, FOOT, .55, 'HeroStone', LIME*.86) if not holes else None; return s


def others():
    W = WEST[0]; s = plain((WX, WY0), (X0 + .3, WY0), 5, holes=[(7.45, 3.2, .16, 5.0, 1.6)], foot=False, tone=BROWN, joints=.48); g = (7.45, 3.2, .16, 5.0, 1.6); t.surround(s, g, .35, .10, tone=LIME*1.05, key=False); s.box(5.85, 9.05, -.36, -.28, .16, 3.4, 'HeroMetal', (.07, .075, .08)); x = np.arange(6.0, 9.0, .32); s.box(x - .03, x + .03, -.285, -.25, .2, 3.35, 'HeroMetal', (.10, .105, .11)); p = t.arch(7.45, 3.2, 5.0, 1.6); s.plate([(5.85, 3.4), (9.05, 3.4)] + p[::-1], -.36, -.30, 'Glass', GLASS); s.box([.008, 9.41], [5.49, s.L], .0, .10, FOOT, .55, 'HeroStone', LIME*.86); s.box(.008, s.L, .0, .06, F1 - .18, F1 - .03, 'HeroStone', LIME)
    plain((X1, Y0), (X1, Y1), 0, lo=.61, tone=BROWN); s = Side((X1, Y0), (X1, Y1)); s.box(.44, .615, -.45, -.001, F1 - .17, EAVE + .1, 'HeroStone', BROWN); plain((X1, Y1), (X0, Y1), 28, lo=.46, tone=BROWN, skip=(4, 13, 22)); s = Side((X1, Y1), (X0, Y1))
    for i in (4, 13, 22): m = L*(i + .5)/28; s.box(m - .65, m + .65, .0, .06, .15, 2.5, 'HeroWood', (.12, .07, .04)); s.box(m - 1., m + 1., .0, 1.2, 2.8, 2.92, 'HeroMetal', TIN*2); s.box(m - 1., m + 1., .1, 1.3, FOOT, .15, 'HeroStep', LIME*.8)
    plain((X0, Y1), (X0, WY1), 0, tone=BROWN); plain((X0, WY1), (WX, WY1), 5, lo=.46, tone=BROWN); plain((WX, WY1), (WX, WY0), 0, lo=.46, hi=.46, tone=BROWN); Side((X0, Y0), (X1, Y0)); s = Side((X0, WY0 + .4), (X0, Y0)); s.box(.0, s.L - .625, -.45, .0, FOOT, EAVE + .1, 'HeroStone', BROWN); s.box(s.L - .63, s.L - .44, -.45, -.001, F1 - .17, EAVE + .1, 'HeroStone', BROWN)
    # the cornice and the tin roofs
    R = [(X0, WY0), (X0, Y0), (X1, Y0), (X1, Y1), (X0, Y1), (X0, WY1), (WX, WY1), (WX, WY0), (X0, WY0)]; t.ledge(R, EAVE, prof=[(0, 0), (.12, .02), (.12, .16), (.30, .22), (.95, .34), (.95, .52), (1.05, .58), (1.05, .70), (0, .72)], high=1., tone=LIGHT*.80)
    for p, q in ((R[1], R[2]), (R[7], (X0 - .9, WY0)), (R[3], R[4])): s = Side(p, q); x = np.arange(.5, s.L - .3, .84); s.box(x - .10, x + .10, .10, .86, EAVE + .10, EAVE + .335, 'HeroStone', LIGHT*.72)
    k = .8; O = [(X0 - .1, Y0 - k), (X1 + k, Y0 - k), (X1 + k, Y1 + k), (X0 - .1, Y1 + k)]; c.curved(O, [(0., TOP - .05), (0., TOP + .05), ((Y1 - Y0)/2 + k - .22, RIDGE)], (.20, .19, .185), seams=.95); O = [(WX - k, WY0 - k), (X0 + k, WY0 - k), (X0 + k, WY1 + k), (WX - k, WY1 + k)]; c.curved(O, [(0., TOP - .065), (0., TOP + .035), (8.0, RIDGE - .1)], (.20, .19, .185), seams=.95)
    for x, y in ((-28., 5.), (-10., -.4), (6., -3.6), (22., -.4), (38., -3.6), (54., -.4)): b.box(x - .8, x + .8, y - .45, y + .45, TOP, RIDGE + .8, 'HeroStone', BROWN*.9); b.box(x - .9, x + .9, y - .55, y + .55, RIDGE + .8, RIDGE + .92, 'HeroStone', LIGHT*.7)


def lay(): t.dice = np.random.default_rng(83); t.STONE = BROWN; t.FRAME = WHITE; h.plain_panes(PANE); street(); others()


def hull():
    mason.hull.clear(); mason.hull_box(X0, X1, Y0, Y1, FOOT, TOP); mason.hull_box(WX, X0, WY0, WY1, FOOT, TOP); mason.hull_box(X0, X1, Y0 + 3.2, Y1 - 3.2, TOP, RIDGE - .3); m = X0 + 64.1; mason.hull_prism([(m + u, Y0 - o) for u, o in BAY[[0, 1, 2, 3, 4, 5]]*[1.15, 1.2]], FOOT, 5.2)
    for z, v in BALC.items():
        for a, n in v: mason.hull_box(X0 + MX[a] - 1., X0 + MX[a + n - 1] + 1., Y0 - 1., Y0 + .2, z - .5, z + .95)
