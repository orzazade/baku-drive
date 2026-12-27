"""The "Monolit" house of 1941: a middle with six columns over a porch with three arches, two taller blocks with double arched windows, between them a lower part with balconies on Istiglaliyyat Street, a court behind."""
import numpy as np
import curtain as cw, bays, mason
from curtain import lay, unit
from mason import quads
from bays import Way, boxes, panes, rods, holed, sheet, run, head, hoop, fan, balusters, shell, words
from shape import *

STONE, TRIM, FIELD, MAUVE, PURE = np.array([.545, .470, .345]), np.array([.640, .560, .400]), np.array([.100, .084, .062]), np.array([.330, .305, .315]), np.array([.680, .660, .610])
WHITE, WOOD, DARK, LINE, PLINTH, STEP_ = np.array([.70, .70, .68]), np.array([.13, .055, .028]), (.013, .014, .016), (.05, .05, .052), np.array([.085, .090, .105]), np.array([.36, .32, .26])
rooms = [*range(24)]; shopcells = [*range(24, 32)]
SINK = -.24
T = [A, (MID[0], -40.), (MID[0], -40. - MID[2]), (MID[1], -40. - MID[2]), (MID[1], -40.), B, (28.42, -26.5), on(NEAR)]          # the front block
w1 = bays.loop(T + T[:1]); S = w1.s


# ---- small parts --------------------------------------------------------------------------
def win(w, c, z0, z1, wide=1.12, deep=SINK, tone=None, sill=True, door=False, cells=None):
    """A window of two sashes with a pane over them."""
    r = cw.rng; t = WHITE if r.random() < .82 else WOOD; h = wide/2; sheet(w, [c - h, c + (.0 if r.random() < .8 else .12), c + h], [z0, z0 + (z1 - z0)*.70, z1], deep, (1., 1., 1.), cells or rooms, t*r.uniform(.9, 1.04), .065, .05, 'Paint')
    if sill and not door: boxes(w, c - h - .10, c + h + .10, z0 - .09, z0 + .012, deep - .02, .11, 'Stone', TRIM*.98)


def pair(w, c, z0, z1, **k):
    [win(w, c + s*.76, z0, z1, 1.1, **k, sill=False) for s in (-1, 1)]; boxes(w, c - 1.42, c + 1.42, z0 - .10, z0 + .012, SINK - .02, .13, 'Stone', TRIM*.98); boxes(w, c + np.array([-1.2, 1.05]), c + np.array([-1.05, 1.2]), z0 - .24, z0 - .098, -.05, .09, 'Stone', TRIM*.95)


def twin(w, c):
    """Two arched windows side by side with small panels under them; their holes are `twinholes`."""
    z0, zs, r = ARCHED
    for s in (-1, 1):
        x = c + s*.76; head(w, x, r, zs, zs + r + .14, .6, 0., 'Stone', STONE); sheet(w, [x - r, x, x + r], [z0, zs], SINK - .008, (1., 1., 1.), rooms, WHITE, .065, .05, 'Paint'); fan(w, x, r, zs, SINK, cells=rooms, frame=WHITE, framemat='Paint'); hoop(w, x, r + .002, r + .11, zs, -.1, .05, 'Stone', TRIM, foot=z0)
        boxes(w, x - r, x + r, z0 - .62, z0 - .10, -.05, .035, 'Stone', TRIM); boxes(w, x - r + .10, x + r - .10, z0 - .52, z0 - .20, -.05, .055, 'Stone', STONE)
    boxes(w, c - 1.46, c + 1.46, z0 - .09, z0 + .012, SINK - .02, .13, 'Stone', TRIM)
twinholes = lambda c: [(c + s*.76 - ARCHED[2], c + s*.76 + ARCHED[2], ARCHED[0], ARCHED[1] + ARCHED[2] + .14) for s in (-1, 1)]
pairholes = lambda c, rows: [(c + s*.76 - .55, c + s*.76 + .55, a, b) for s in (-1, 1) for a, b in rows]


def rustic(w, u0, u1, z0, z1, holes=(), high=.47, out=.07, tone=None):
    """Smooth lying courses with grooves between them, cut round the holes."""
    n = max(1, round((z1 - z0)/high)); Z = np.linspace(z0, z1, n + 1)
    for a, b in zip(Z[:-1], Z[1:]):
        a, b = a + .028, b - .028; x = u0
        for p, q, lo, hi in sorted(holes):
            if lo < b and hi > a:
                if p - .10 > x: boxes(w, x, p - .10, a, b, -.003, out, 'Stone', STONE if tone is None else tone)
                x = max(x, q + .10)
        if u1 > x: boxes(w, x, u1, a, b, -.003, out, 'Stone', STONE if tone is None else tone)


def diamonds(w, u0, u1, z0, z1, holes=(), wide=1.12, high=.82):
    """Blocks cut to flat points, as on the foot of the middle."""
    m, n = max(1, round((u1 - u0)/wide)), max(1, round((z1 - z0)/high)); U, Z = np.linspace(u0, u1, m + 1), np.linspace(z0, z1, n + 1); q = []
    for k in range(n):
        for i in range(m):
            a, b, lo, hi = U[i] + .03, U[i + 1] - .03, Z[k] + .03, Z[k + 1] - .03
            for p, r, f, h in holes:
                if f < hi and h > lo and p - .12 < b and r + .12 > a:
                    if a < p - .12: b = min(b, p - .12)
                    elif b > r + .12: a = max(a, r + .12)
                    else: b = a
            if b - a > .22: q.append((a, b, lo, hi))
    if not q: return
    a, b, lo, hi = np.array(q).T; boxes(w, a, b, lo, hi, -.05, .06, 'Stone', STONE*.98); e = .05; P = [w.at(u, z, .055) for u, z in ((a + e, lo + e), (b - e, lo + e), (b - e, hi - e), (a + e, hi - e))]; h = .5*np.minimum(b - a, hi - lo); O = w.at((a + b)/2, (lo + hi)/2, .06 + .38*h)
    for i in range(4): Q = np.stack([P[i], P[(i + 1) % 4], O], 1); g = unit(np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0])); lay('Stone', Q.reshape(-1, 3), np.repeat(g, 3, 0), np.arange(3*len(Q)).reshape(-1, 3), np.zeros((3*len(Q), 2)), STONE)
    Q = np.stack(P[::-1], 1); g = unit(np.cross(Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0])); lay('Stone', Q.reshape(-1, 3), np.repeat(g, 4, 0), quads(len(Q)), np.zeros((4*len(Q), 2)), STONE)


def quoins(w, u, z0, z1, sides=(True, True), wide=.92, corner=True):
    n = round((z1 - z0)/.36); Z = np.linspace(z0, z1, n + 1)
    for s, k in zip((-1, 1), sides):
        if k: boxes(w, *sorted((u, u + s*wide)), Z[:-1] + .022, Z[1:] - .022, -.003, .065, 'Stone', TRIM)


def eaves(w, u0, u1, z, top, out=1.25, tone=TRIM, closed=False, step=.78):
    """A broad roof edge on small brackets."""
    h = top - z; prof = [(-.6, z), (.07, z), (.10, z + .10), (.10, z + h*.45), (out - .10, z + h*.52), (out - .10, z + h*.76), (out, z + h*.82), (out, z + h*.95), (-.6, top)]; run(w, prof, 'Stone', tone, None if closed else u0, None if closed else u1)
    k = w.cut(u0, u1, 1e9)
    for a, b in zip(k[:-1], k[1:]):
        L = b - a; n = max(1, round(L/step)); u = a + (np.arange(n) + .5)*L/n; boxes(w, u - .11, u + .11, z + h*.20, z + h*.515, .06, out - .22, 'Stone', tone*1.02); boxes(w, u - .095, u + .095, z + h*.06, z + h*.21, .06, out*.45, 'Stone', tone*1.02)


def balcony(w, c, z, wide=1.95, deep=.92, high=.95, n=2):
    """A stone balcony on brackets with a rail of turned posts."""
    h = wide/2; boxes(w, c - h, c + h, z - .20, z, -.1, deep, 'Stone', TRIM); boxes(w, c - h - .05, c + h + .05, z - .10, z - .03, -.1, deep + .05, 'Stone', TRIM)
    for x in np.linspace(c - h + .25, c + h - .25, n): boxes(w, x - .11, x + .11, z - .42, z - .195, -.1, deep*.72, 'Stone', TRIM); boxes(w, x - .10, x + .10, z - .66, z - .415, -.1, deep*.38, 'Stone', TRIM)
    k = max(1, round(wide/1.6)); balusters(w, c - h + .03, c + h - .03, z - .004, high, deep - .14, .20, .20, 'Stone', TRIM, 6, np.linspace(c - h + .16, c + h - .16, k + 1))
    for s in (-1, 1):                              # the two short sides
        q = Way([w.at(c + s*(h - .13), 0., d)[:2] for d in ((.0, deep - .27) if s > 0 else (deep - .27, .0))]); q = Way(q.p[::-1]); balusters(q, .0, q.long, z - .004, high - .003, 0., .18, .20, 'Stone', TRIM, 6)


def cooler(w, u, z, d=0.): k = cw.rng.uniform(.8, 1.); boxes(w, u - .41, u + .41, z, z + .56, d + .06, d + .36, 'Paint', WHITE*k*.9); boxes(w, u - .30, u + .16, z + .06, z + .50, d + .35, d + .375, 'Paint', WHITE*.12); boxes(w, u + np.array([-.3, .26]), u + np.array([-.26, .3]), z - .06, z + .002, d - .02, d + .34, 'Paint', WHITE*.5)


def urn(x, y, z, s=1.): mason.turned(x, -y, [(.0, z), (.17*s, z), (.17*s, z + .16*s), (.09*s, z + .22*s), (.07*s, z + .30*s), (.18*s, z + .46*s), (.20*s, z + .62*s), (.13*s, z + .78*s), (.14*s, z + .84*s), (.05*s, z + .98*s), (0., z + 1.04*s)], 10, mat='Stone', tone=TRIM, flat_sides=False)


def column(x, y, z0, z1, r, half=False):
    """A column with a leafy head."""
    c = r*2.0; mason.turned(x, -y, [(r*1.32, z0 - .01), (r*1.32, z0 + .10), (r*1.16, z0 + .13), (r*1.22, z0 + .22), (r*1.02, z0 + .28), (r, z0 + 1.6), (r*.86, z1 - c), (r*.98, z1 - c + .03), (r*.98, z1 - c + .09), (r*.86, z1 - c + .10), (r*.92, z1 - c*.6), (r*1.22, z1 - .12)], 20, mat='Stone', tone=TRIM, flat_sides=False)
    w = Way([(x - r*1.32, y - r*1.32), (x + r*1.32, y - r*1.32)]); boxes(w, 0, 2.64*r, z1 - .13, z1, -2.64*r, 0., 'Stone', TRIM); boxes(w, 0, 2.64*r, z0 - .02, z0 + .106, -2.64*r, 0., 'Stone', TRIM)
    for k in range(2):                             # two rows of leaves, a scroll at each corner
        n = 8; a = 2*np.pi*(np.arange(n) + .5*k)/n; zz = z1 - c + .10 + k*c*.30
        for t in a: d = np.array([np.cos(t), np.sin(t)]); p = np.array([x, y]) + d*r*.80; e = np.array([-d[1], d[0]])*r*.27; q = Way([p - e, p + e]) if False else Way([p + e*-1, p + e]); boxes(q, 0, q.long, zz, zz + c*.33, -.02, r*.17, 'Stone', TRIM*.96); boxes(q, q.long*.15, q.long*.85, zz + c*.25, zz + c*.40, .02, r*.32, 'Stone', TRIM)
    for sx in (-1, 1):
        for sy in (-1, 1): mason.turned(x + sx*r*1.02, -(y + sy*r*1.02), [(0., z1 - c*.36), (r*.30, z1 - c*.34), (r*.34, z1 - .14), (0., z1 - .135)], 8, mat='Stone', tone=TRIM, flat_sides=False)


# ---- the front block ----------------------------------------------------------------------
def shop(w, a, b, z0, z1, name=None, tone=WHITE*.85):
    sheet(w, np.linspace(a, b, max(2, round((b - a)/1.3) + 1)), [z0, z1], -.30, (1., 1., 1.), shopcells, tone, .08, .06, 'Paint')
    if name and not 7.6 < z1 < 8.36: boxes(w, a - .1, b + .1, z1 + .06, z1 + .50, -.05, .12, 'Paint', WHITE*.8); words(w, name, (a + b)/2, z1 + .15, .115, .26, .04, np.array([.05, .05, .06]), 'Paint', min(b - a - .4, .24*len(name)))


def front():
    r = cw.rng; c = lambda x, i: S[i] + (x - T[i][0])                    # from x to metres along piece i of the front
    y0 = -40. - MID[2]; bays.core([(-17.5, -38.0), (26.4, -38.0), (26.4, -28.6), (-18.6, -28.6)], 6.2, WALL - .4); bays.core([(-17.5, -38.), (-1.6, -38.), (-1.6, -28.6), (-18.6, -28.6)], -3., 6.19); bays.core([(10.7, -38.), (26.4, -38.), (26.4, -28.6), (10.7, -28.6)], -3., 6.19)
    # the wings
    for i, P in ((0, (-16.3, -11.82)), (4, (19.83, 24.4))):
        P = [c(x, i) for x in P]; a, b = S[i], S[i + 1]; shops = [(x - 1.35, x + 1.35, 1.0, 3.75) for x in P]; H_ = [h for x in P for h in pairholes(x, ROWS) + twinholes(x)] + shops; holed(w1, a, b, -3., WALL + .1, H_, 'Stone', STONE, .6)
        for x in P: [pair(w1, x, *q) for q in ROWS]; twin(w1, x)
        [shop(w1, *q, name) for q, name in zip(shops, (('NAR BANK', None) if i == 0 else (None, 'ƏCZANƏ')))]; e0, e1 = (a, b - .02) if i == 0 else (a + .02, b); rustic(w1, e0, e1, 3.9 + .5, 8.1, [q for q in H_ if q[2] < 8]); diamonds(w1, e0, e1, 1.0, 4.3, [(p - .1, q + .1, lo - .1, hi + .55) for p, q, lo, hi in shops]); boxes(w1, e0, e1, -3., .95, -.3, .12, 'Stone', PLINTH)
        run(w1, [(-.1, 8.1), (.10, 8.1), (.16, 8.2), (.16, 8.32), (.04, 8.40), (-.1, 8.40)], 'Stone', TRIM, e0, e1)
    # the middle
    a, b = S[2], S[3]; X = [c(x, 2) for x in (-8.0, -5.5, 13.95, 16.3)]; W0, W1 = c(-4.2, 2), c(13.35, 2); H_ = [(x - .58, x + .58, *q) for x in X for q in MIDROWS]; doors = [(X[1] - .75, X[1] + .55, .25, 2.75), (X[2] - .55, X[2] + .75, .25, 2.75), (X[0] - .6, X[0] + .6, .94, 2.75), (X[3] - .6, X[3] + .6, .94, 2.75)]
    holed(w1, a, W0, -3., MIDWALL + .1, [q for q in H_ + doors if q[1] < W0], 'Stone', STONE, .6); holed(w1, W1, b, -3., MIDWALL + .1, [q for q in H_ + doors if q[0] > W1], 'Stone', STONE, .6)
    for x in X: [win(w1, x, *q, 1.16) for q in MIDROWS]
    for k, (p, q, lo, hi) in enumerate(doors): shop(w1, p, q, lo, hi, None, WOOD if k < 1 else WHITE*.8)
    for p, q in ((a, W0), (W1, b)):
        h = [z for z in H_ + doors if z[1] > p and z[0] < q]; rustic(w1, p, q, 5.62, 9.35, h); diamonds(w1, p, q, .95, 5.5, h); boxes(w1, p, q, -3., .95, -.3, .12, 'Stone', PLINTH) if False else None
        for u0, u1 in zip([p] + [z[1] for z in sorted(doors) if z[1] > p and z[0] < q and z[2] < .5], [z[0] for z in sorted(doors) if z[1] > p and z[0] < q and z[2] < .5] + [q]): boxes(w1, u0 + (.02 if u0 == W1 else .012), u1 - (.02 if u1 == W0 else .012), -3., .90, -.3, .12, 'Stone', PLINTH)
        run(w1, [(-.1, 9.36), (.10, 9.36), (.18, 9.48), (.18, 9.62), (.04, 9.72), (-.1, 9.72)], 'Stone', TRIM, p, q)
    for i in (1, 3): holed(w1, S[i], S[i + 1], -3., MIDWALL + .1, (), 'Stone', STONE, .6); boxes(w1, S[i] + .02, S[i + 1] - .02, -3., .95, -.3, .10, 'Stone', PLINTH)
    # orange blinds over two doors
    for p, q in ((X[2] - .8, X[2] + .95), (X[3] - .8, X[3] + .8)): t = np.linspace(0, np.pi/2*.97, 7); shell(np.stack([w1.at(np.array([p, (p + q)/2, q]), 2.55 + .62*np.sin(k), .06 + .75*np.cos(k)) for k in t]), .02, 'Paint', np.array([.52, .19, .07]))
    # corners
    quoins(w1, S[2], 9.75, MIDWALL - .02, (False, True)); quoins(w1, S[3], 9.75, MIDWALL - .02, (True, False)); [quoins(w1, S[k], 9.75, MIDWALL - .02, (True, True) if False else (k == 3, k == 2), .92) for k in ()]
    quoins(w1, S[5], 8.45, BELT - .03); quoins(w1, S[5], BELT + .32, WALL - .02); w0 = Way([on(NEAR), A, (MID[0], -40.)]); L = w0.s[1]; quoins(w0, L, 8.45, BELT - .03); quoins(w0, L, BELT + .32, WALL - .02)
    for u0, u1 in ((0., w0.long - .01),): run(w0, [(-.1, BELT), (.10, BELT), (.20, BELT + .12), (.20, BELT + .24), (.04, BELT + .29), (-.1, BELT + .29)], 'Stone', TRIM, u0, u1)
    w2 = Way([(MID[1], -40.), B, (28.42, -26.5)]); run(w2, [(-.1, BELT), (.10, BELT), (.20, BELT + .12), (.20, BELT + .24), (.04, BELT + .29), (-.1, BELT + .29)], 'Stone', TRIM, .01, w2.long - .03)
    # north side of this block, its back to the court
    a, b = S[5], S[6]; P = [a + 3.3, a + 10.1]; H_ = [h for x in P for h in pairholes(x, ROWS) + twinholes(x)]; sh = [(x - 1.35, x + 1.35, 1.0, 3.75) for x in P]; holed(w1, a, b, -3., WALL + .1, H_ + sh, 'Stone', STONE, .6)
    for x in P: [pair(w1, x, *q) for q in ROWS]; twin(w1, x)
    [shop(w1, *q, n) for q, n in zip(sh, ('XALÇA', None))]; rustic(w1, a, b, 4.4, 8.1, H_); diamonds(w1, a, b, 1.0, 4.3, [(p - .1, q + .1, lo - .1, hi + .55) for p, q, lo, hi in sh]); boxes(w1, a, b, -3., .95, -.3, .12, 'Stone', PLINTH); run(w1, [(-.1, 8.1), (.10, 8.1), (.16, 8.2), (.16, 8.32), (.04, 8.40), (-.1, 8.40)], 'Stone', TRIM, a, b)
    a, b = S[6], S[7]; back = lambda x: a + (28.42 - x); g = [(back(4.55) - 5.5, back(4.55) + 5.5, -3., 5.6)]; U = [back(x) for x in (25., 21.5, 18., 1.9 + 11.6, 10.2, 6.9, 3.4, -.1, -3.5, -6.9, -10.4, -14.)]; H_ = [(u - .56, u + .56, *q) for u in U for q in ((8.7, 10.3), (11.8, 13.5), (15., 16.7), (18.2, 19.8), (21.2, 22.7))]; holed(w1, a, b, -3., WALL + .1, H_ + [(p, q, lo, hi) for p, q, lo, hi in g] if False else H_, 'Stone', STONE*.96, .6) if False else None
    for lo, hi, hs in ((-3., 5.6, []), (5.6, WALL + .1, H_)):
        if hs: holed(w1, a, b, lo, hi, hs, 'Stone', STONE*.96, .6)
        else: holed(w1, a, g[0][0], lo, hi, (), 'Stone', STONE*.96, .6); holed(w1, g[0][1], b, lo, hi, (), 'Stone', STONE*.96, .6)
    for h in H_: win(w1, (h[0] + h[1])/2, h[2], h[3], 1.12)
    # south side of this block, to Istiglaliyyat Street
    side(w1, S[7], S[8], True)
    cw.slab([(-19.52, -39.97), (-18.9, -39.97), (-18.9, -39.43), (-19.56, -39.43)], -3., WALL, 'Dark', (.013, .014, .016))   # the corner, solid
    # roofs and roof edges
    for q, (p0, p1) in ((Way([on(NEAR), A, (MID[0] + .3, -40.)]), (0., None)), (Way([(MID[1] - .3, -40.), B, (28.42, -26.5)]), (0., None)), (Way([(28.42, -26.5), on(NEAR)]), (0., .64))): eaves(q, .64*(p1 is not None), q.long - (p1 or 0.), WALL, EAVES, 1.25 if q.long > 0 and q.p[0][1] < -26.6 or len(q.p) > 2 else .5)
    z = on(NEAR + .6, -.6); [cw.top(f, EAVES - .2, 'Pave', (.33, .32, .30), True, 2.4) for f in ([(-19., -39.4), (-9.4, -39.4), (-9.4, -30.3), (-19.9, -30.3)], [(18., -39.4), (27.9, -39.4), (27.87, -30.3), (18., -30.3)], [(-19.9, -30.3), (27.87, -30.3), (27.85, -27.1), z])]; m0, m1, y = MID[0], MID[1], y0; q = bays.loop([(m0, y), (m1, y), (m1, -30.), (m0, -30.), (m0, y)]); eaves(q, 0., q.long, MIDWALL, MIDEAVES, 1.3, closed=True)
    [holed(q, a, b, WALL - .3, MIDWALL + .1, (), 'Stone', STONE*.95, .5) for a, b in ((q.s[1] + 1.1, q.s[2]), (q.s[2], q.s[3]), (q.s[3], q.s[4] - 1.1))]; cw.top([(m0 + .5, y + .5), (m1 - .5, y + .5), (m1 - .5, -30.5), (m0 + .5, -30.5)], MIDEAVES - .15, 'Pave', (.33, .32, .30), True, 2.4)
    v = Way([(m0 - .75, -33.), (m0 - .75, y - .75), (m1 + .75, y - .75), (m1 + .75, -33.)]); pr = [v.s[1] + (x - m0 + .75) for x in (m0 - .45, *[COL + PITCH*k for k in range(6)], m1 + .45)]; balusters(v, v.s[1], v.s[2], MIDEAVES - .02, .95, .0, .24, .26, 'Stone', TRIM, 6, pr)
    for p in pr: x, yy, _ = v.at(p, 0., 0.); urn(float(x), float(yy), MIDEAVES + .95)
    for j, k in ((0, 1), (2, 3)): t = Way([v.p[j], v.p[k]]); balusters(t, .16 if j else .0, t.long if j else t.long - .16, MIDEAVES - .021, .95, 0., .24, .26, 'Stone', TRIM, 6)


def loggia():
    """The six columns with galleries between them, over the dark field and the porch."""
    y = -40. - MID[2]; x0, x1 = -4.2, 13.35; yb = y + 2.0; cx = [COL + PITCH*k for k in range(6)]; mid = [COL + PITCH*(k + .5) for k in range(5)]; yf = y - .5; r = cw.rng
    f = Way([(x0, y), (x0, yf), (x1, yf), (x1, y)]); p = lambda x: f.s[1] + x - x0; gate = (p(4.55 - 5.5), p(4.55 + 5.5))
    # dark field
    W_ = [(p(m) - .62, p(m) + .62, 7.15, 8.65) for m in mid]; L = [(p(m) - .62, p(m) + .62, 3.6, 5.2) for m in (mid[0] - .35, mid[4] + .35)]; dr = [(p(m) - .62, p(m) + .62, .3, 2.75) for m in (mid[0] - .35, mid[4] + .35)]
    holed(f, f.s[1], gate[0], -3., 5.62, [q for q in L + dr if q[1] < gate[0]], 'Stone', FIELD, .5); holed(f, gate[1], f.s[2], -3., 5.62, [q for q in L + dr if q[0] > gate[1]], 'Stone', FIELD, .5); holed(f, f.s[1], f.s[2], 5.62, 9.40, W_, 'Stone', FIELD, .5); [boxes(f, f.s[i], f.s[i + 1], -3., 9.4, -.4, 0., 'Stone', FIELD) for i in (0, 2)]
    for q in W_ + L + dr:
        win(f, (q[0] + q[1])/2, q[2], q[3], 1.24, -.2, sill=False, cells=shopcells if q[2] < 1 else None); lo = q[2] - .22 if q[2] > 1 else .3; a, b = q[0] - .28, q[1] + .28
        boxes(f, [a, q[1] + .012], [q[0] - .012, b], lo, q[3] + .28, -.02, .10, 'Stone', TRIM); boxes(f, q[0] - .012, q[1] + .012, q[3] + .012, q[3] + .28, -.02, .10, 'Stone', TRIM); boxes(f, a - .06, b + .06, q[3] + .28, q[3] + .38, -.02, .17, 'Stone', TRIM)
        if q[2] > 1: boxes(f, q[0] - .012, q[1] + .012, lo, q[2] - .012, -.02, .10, 'Stone', TRIM)
    k = Way([(x0 - .02, y), (x0 - .02, yf), (x1 + .02, yf), (x1 + .02, y)]); run(k, [(-.45, 9.40), (.10, 9.40), (.16, 9.50), (.34, 9.56), (.34, 9.66), (.40, 9.72), (.40, 9.80), (-.45, 9.84)], 'Stone', TRIM, 0., k.long)
    # floors, ceiling and back wall of the galleries
    sl = lambda z0, z1, tone, front=yf + .30: cw.slab([(x0 + .02, front), (x1 - .02, front), (x1 - .02, yb + .3), (x0 + .02, yb + .3)], z0, z1, 'Stone', tone)
    sl(9.3, 9.83, STONE); sl(12.9, 13.15, MAUVE, y + .1); sl(15.95, 16.3, PURE); sl(18.95, 19.2, PURE); sl(24.55, 25.0, PURE)
    w = Way([(x0, yb), (x1, yb)]); q = lambda x: x - x0; Z = ((9.85, 11.4, 1), (13.2, 14.95, 0), (16.32, 17.55, 1), (19.25, 20.7, 0), (21.95, 23.45, 0)); tones = ((9.83, 12.9, MAUVE), (13.15, 15.95, MAUVE), (16.3, 18.95, PURE*[.86, .88, .95]), (19.2, 24.55, PURE))
    for lo, hi, t in tones:
        H_ = [(q(m) - .6, q(m) + .6, a, b + (.6 if c else 0)) for m in mid for a, b, c in Z if lo < a < hi]; holed(w, 0., x1 - x0, lo - .1, hi + .1, H_, 'Stone', t, .5)
        for m in mid:
            for a, b, c in Z:
                if not lo < a < hi: continue
                win(w, q(m), a, b, 1.2, -.2, sill=not c)
                if c: head(w, q(m), .6, b, b + .601, .5, 0., 'Stone', t); fan(w, q(m), .6, b, -.19, cells=rooms, frame=WHITE, framemat='Paint')
        for x, a, b in ((x0, yb, y - .38), (x1, y - .38, yb)): v = Way([(x, a), (x, b)] if x == x1 else [(x, a), (x, b)]); boxes(Way([(x + .06, y - .1), (x + .06, yb)]) if x == x0 else Way([(x - .06, yb), (x - .06, y - .1)]), 0., yb - y + .1, lo - .1, hi + .1, -.2, .0, 'Stone', t)
    # lower gallery: arches under a rail, half columns before the piers
    v = Way([(x0, yf + .22), (x1, yf + .22)]); H_ = [(q(m) - .98, q(m) + .98, 9.83, 12.35) for m in mid]; holed(v, 0., x1 - x0, 9.83, 13.42, H_, 'Stone', MAUVE, .32)
    for m in mid: head(v, q(m), .98, 11.35, 12.351, .32, 0., 'Stone', MAUVE); hoop(v, q(m), .981, 1.13, 11.35, -.1, .06, 'Stone', PURE, foot=9.84); balusters(v, q(m) - .98, q(m) + .98, 9.82, .85, -.16, .20, .21, 'Stone', PURE, 6)
    boxes(v, 0., x1 - x0, 13.42, 13.55, -.34, .08, 'Stone', PURE); [boxes(v, q(x) - .46, q(x) + .46, 13.55, 15.95, -.32, .0, 'Stone', MAUVE) for x in cx]
    for x in cx: column(x, yf + .10, 9.84, 15.52, .40)
    e = Way([(x0 - .02, y), (x0 - .02, yf - .12), (x1 + .02, yf - .12), (x1 + .02, y)]); run(e, [(-.5, 15.52), (.0, 15.52), (.0, 15.98), (.06, 16.02), (.30, 16.08), (.30, 16.18), (.36, 16.24), (-.5, 16.31)], 'Stone', TRIM, 0., e.long); cw.slab([(x0 + .3, yf + .2), (x1 - .3, yf + .2), (x1 - .3, y + .6), (x0 + .3, y + .6)], 15.56, 16.285, 'Stone', TRIM)
    # upper arches
    H_ = [(q(m) - 1.0, q(m) + 1.0, 16.3, 18.52) for m in mid]; holed(v, 0., x1 - x0, 16.3, 18.95, H_, 'Stone', MAUVE*1.15, .32)
    for m in mid: head(v, q(m), 1.0, 17.52, 18.521, .32, 0., 'Stone', MAUVE*1.15); hoop(v, q(m), 1.001, 1.15, 17.52, -.1, .06, 'Stone', PURE, foot=16.31); balusters(v, q(m) - 1.0, q(m) + 1.0, 16.30, .70, -.16, .20, .21, 'Stone', PURE, 6)
    for x in cx: boxes(v, q(x) - .33, q(x) + .33, 16.31, 18.7, -.1, .20, 'Stone', TRIM); boxes(v, q(x) - .40, q(x) + .40, 18.7, 18.951, -.1, .28, 'Stone', TRIM); boxes(v, q(x) - .40, q(x) + .40, 16.311, 16.55, -.1, .26, 'Stone', TRIM)
    e = Way([(x0 - .02, y), (x0 - .02, yf + .06), (x1 + .02, yf + .06), (x1 + .02, y)]); run(e, [(-.42, 18.95), (.10, 18.95), (.16, 19.02), (.30, 19.06), (.30, 19.16), (-.42, 19.22)], 'Stone', TRIM, 0., e.long); cw.slab([(x0 + .3, yf + .3), (x1 - .3, yf + .3), (x1 - .3, y + .6), (x0 + .3, y + .6)], 18.99, 19.21, 'Stone', TRIM)
    # top gallery: a rail with vases, slender columns up to the roof
    balusters(v, .05, x1 - x0 - .05, 19.20, .86, .0, .24, .23, 'Stone', PURE, 6, [q(x) for x in cx]); beam = Way([(x0, yf + .12), (x1, yf + .12)]); boxes(beam, 0., x1 - x0, 24.2, 25.22, -.9, .0, 'Stone', TRIM); boxes(beam, .012, x1 - x0 - .012, 24.62, 24.74, -.1, .08, 'Stone', TRIM)
    for x in cx: urn(x, yf + .22, 20.05, .80); column(x, yf + .62, 19.21, 24.21, .33)
    cw.slab([(x0 + .012, yf + .13), (x1 - .012, yf + .13), (x1 - .012, y + .6), (x0 + .012, y + .6)], 25.0, 25.23, 'Stone', TRIM)
    for m in mid:
        for z in (13.95, 19.4, 21.3):
            if r.random() < .55: cooler(w, q(m) + r.uniform(-1., 1.), z + .1, 0.)


def porch():
    """Three arches with a passage through the house to the court."""
    c = 4.55; h = 5.5; yf = -43.2; long = -26.75 - yf; w = Way([(c - h, yf), (c + h, yf)]); X = [h - 3.2, h, h + 3.2]; r = 1.1; z0 = 1.15; zs = 3.72; tone = TRIM*.97
    holed(w, 0., 2*h, -3., 5.62, [(x - r, x + r, -3., zs + r + .02) for x in X], 'Stone', tone, long, 0., 20.); [head(w, x, r, zs, zs + r + .021, long, 0., 'Stone', tone) for x in X]; [hoop(w, x, r + .002, r + .15, zs, -.1, .05, 'Stone', TRIM, foot=z0 + .35) for x in X]
    e = Way([(c + h, yf), (c + h, -41.62)]); e2 = Way([(c - h, -41.62), (c - h, yf)])
    for x in (.42, *[(a + b)/2 for a, b in zip(X[:-1], X[1:])], 2*h - .42):
        boxes(w, x - .36, x + .36, z0, 5.0, -.1, .16, 'Stone', TRIM); [boxes(w, x - .37, x + .37, z, z + .03, -.1, .165, 'Stone', TRIM*.55) for z in np.arange(1.7, 4.9, .52)]; boxes(w, max(.012, x - .47), min(w.long - .012, x + .47), -3., z0 - .02, -.1, .30, 'Stone', PLINTH); boxes(w, max(.012, x - .43), min(w.long - .012, x + .43), z0 - .02, z0 + .22, -.1, .24, 'Stone', TRIM); boxes(w, x - .46, x + .46, 5.30, 5.45, -.1, .28, 'Stone', TRIM); boxes(w, x - .34, x + .34, 5.0, 5.30, -.1, .19, 'Stone', TRIM*.93)
        for s in (-1, 1):                          # the scrolls of the heads
            t = np.linspace(0, 2*np.pi, 13)[:-1]; u = x + s*.36
            for rr, d in ((.17, .26), (.09, .30)): Q = w.at(u + rr*np.cos(t), 5.16 + rr*np.sin(t), d); R = w.at(u + rr*np.cos(t), 5.16 + rr*np.sin(t), .0); n = len(t); m = w.at(u, 5.16, d); mb = w.at(u, 5.16, 0.); q1 = np.stack([R, np.roll(R, -1, 0), np.roll(Q, -1, 0), Q], 1)[:, ::-1]; q1 = q1[:, ::-1]; g = unit(np.cross(q1[:, 2] - q1[:, 0], q1[:, 3] - q1[:, 1])); f = ((q1.mean(1) - (m + mb)/2)*g).sum(1) < 0; q1[f] = q1[f][:, ::-1]; g[f] = -g[f]; lay('Stone', q1.reshape(-1, 3), np.repeat(g, 4, 0), quads(n), np.zeros((4*n, 2)), TRIM); V = np.concatenate([Q, m[None]]); lay('Stone', V, np.tile([0, -1., 0], (n + 1, 1)), np.array([(n, k, (k + 1) % n) for k in range(n)]), np.zeros((n + 1, 2)), TRIM); V = np.concatenate([R, mb[None]]); lay('Stone', V, np.tile([0, 1., 0], (n + 1, 1)), np.array([(n, (k + 1) % n, k) for k in range(n)]), np.zeros((n + 1, 2)), TRIM)
    for x in X: boxes(w, x - .17, x + .17, zs + r - .02, zs + r + .42, -.1, .16, 'Stone', TRIM); [boxes(w, x - r, x + r, -3., z0*(k + 1)/7, -14.2 if k == 6 else -.75 - .34*(k + 1), -.40 - .34*k, 'Stone', STEP_) for k in range(7)]
    f = Way([(c - h - .02, -41.62), (c - h - .02, yf - .02), (c + h + .02, yf - .02), (c + h + .02, -41.62)]); run(f, [(-1., 5.62), (.16, 5.62), (.16, 5.80), (.20, 5.84), (.20, 6.12), (.30, 6.20), (.46, 6.26), (.46, 6.40), (.52, 6.48), (-1., 6.52)], 'Stone', TRIM, 0., f.long); boxes(w, .012, 2*h - .012, 5.45, 5.634, -.3, .17, 'Stone', TRIM)
    cw.top([(c - h + .5, yf + .5), (c + h - .5, yf + .5), (c + h - .5, -41.6), (c - h + .5, -41.6)], 6.50, 'Pave', (.36, .34, .30), True, 2.4); g = Way([(c - h + .1, -41.62), (c - h + .1, yf + .1), (c + h - .1, yf + .1), (c + h - .1, -41.62)])
    for i in range(3):
        L = g.s[i + 1] - g.s[i]; n = 4 if i == 1 else 1; U = np.linspace(g.s[i], g.s[i + 1], n + 1); boxes(g, g.s[i], g.s[i + 1], 6.50, 7.14, -.09, .07, 'Stone', TRIM*.9); boxes(g, g.s[i], g.s[i + 1], 7.14, 7.27, -.14, .13, 'Stone', TRIM)
    U = g.s[1] + np.array([.24, .36*0 + 3.8, 7.2, 10.8 - .24]); boxes(g, U - .22, U + .22, 6.495, 7.143, -.11, .14, 'Stone', TRIM)


# ---- Istiglaliyyat Street ----------------------------------------------------------------
def side(w, u0, u1, near):
    """A taller block on the street: at the front corner (13.5 m) or at the back end (29.8 m)."""
    r = cw.rng; L = u1 - u0; q = lambda u: u0 + u; tw = [q(3.1), q(12.0)] if near else [q(2.4), q(12.2), q(17.6), q(27.4)]; bl = [q(7.45)] if near else [q(7.3), q(22.5)]; dx = 1.28; wd = [(b + s*dx - .56, b + s*dx + .56, lo - (.55 if k > 1 else 0.), hi) for b in bl for s in (-1, 1) for k, (lo, hi) in enumerate(ROWS)] + [(b + s*dx - .56, b + s*dx + .56, 20.95, 22.85) for b in bl for s in (-1, 1)]
    g = lambda u: land(u if not near else NEAR + u - u0); cs = tw + bl; sh = [(x - 1.3, x + 1.3, g(x) + .45, g(x) + 3.35) for x in cs]; rows = [z for z in ROWS if near or z[0] > 7.5]; H_ = [h for x in tw for h in pairholes(x, rows) + twinholes(x)] + [h for h in wd if near or h[2] > 7.5]; H_ = [h for h in H_ if all(not (h[0] < s[1] and h[1] > s[0] and h[2] < s[3] + .7) for s in sh)]
    holed(w, u0, u1, -3., WALL + .1, H_ + sh, 'Stone', STONE, .6)
    for x in tw: [pair(w, x, *z) for z in rows if any(abs(h[0] - (x - 1.31)) < .02 and h[2] == z[0] for h in H_)]; twin(w, x)
    for h in H_:
        if h in wd: win(w, (h[0] + h[1])/2, h[2], h[3], 1.12, door=h[2] > 11 and h[2] != ROWS[2][0], sill=True)
    for b in bl: [balcony(w, b, z, 4.6, 1.0, .95, 4) for z in (14.35, 17.55, 20.92)]
    names = ['ULDUZ', 'MİRVARİ', 'LALƏ', 'NƏRGİZ', None, 'ZƏFƏR']
    for k, s in enumerate(sh): shop(w, *s, names[k] if near else names[-1 - k] if k < 6 else None)
    lo = [(p - .1, z + .1, a - .1, b + .6) for p, z, a, b in sh]; rustic(w, u0, u1, 5.4 if near else 6.6, 8.1, H_ + lo); diamonds(w, u0, u1, (.9 if near else 2.8), 5.3 if near else 6.5, H_ + lo); run(w, [(-.1, 8.1), (.10, 8.1), (.16, 8.2), (.16, 8.32), (.04, 8.40), (-.1, 8.40)], 'Stone', TRIM, u0, u1)
    for x in tw:
        for z in (12.4, 15.6, 18.8):
            if r.random() < .5: cooler(w, min(x + r.choice([-1.9, 1.9]), u1 - .5), z, 0.)


def street():
    r = cw.rng
    # the low part
    p, q = on(FAR, -STEP), on(NEAR, -STEP); w = Way([p, q]); U = [a - FAR for a in AXES][::-1]; bal = [11 - k for k in BALCONY]; zs, rr = 18.35, .74; L = w.long
    H_ = [(u - .56, u + .56, lo - (.75 if i in bal and k > 0 else 0.), hi) for i, u in enumerate(U) for k, (lo, hi) in enumerate(LOWROWS)] + [(u - rr, u + rr, 17.05 if i in bal else 17.45, zs + rr + .06) for i, u in enumerate(U)]; base = [land(u + FAR) for u in U]; sh = [(u - 1.22, min(u + 1.22, L - .1), b + .35, 4.95) if b < 3.0 else (u - 1.0, min(u + 1.0, L - .1), b + .35, 5.35) for u, b in zip(U, base)]; ar = [(u - 1.05, u + 1.05, 5.45, 6.60) for u in U]
    holed(w, 0., L, -3., LOWWALL + .1, H_ + sh + ar, 'Stone', STONE, .6)
    for i, u in enumerate(U):
        for k, (lo, hi) in enumerate(LOWROWS): win(w, u, lo - (.75 if i in bal and k > 0 else 0.), hi, 1.12, door=i in bal and k > 0)
        z0 = 17.05 if i in bal else 17.45; head(w, u, rr, zs, zs + rr + .061, .6, 0., 'Stone', STONE); sheet(w, [u - rr, u - rr*.33, u + rr*.33, u + rr], [z0, zs], SINK - .008, (1., 1., 1.), rooms, WHITE, .065, .05, 'Paint'); fan(w, u, rr, zs, SINK, cells=rooms, frame=WHITE, framemat='Paint', bars=(.33, .67)); hoop(w, u, rr + .16, rr + .36, zs, -.1, .10, 'Stone', PURE, foot=17.25); hoop(w, u, rr + .002, rr + .161, zs, -.1, .05, 'Stone', PURE*.95, foot=17.25)
        if i in bal: [balcony(w, u, z, 2.0, .92, .92, 2) for z in (10.70, 13.76, 17.0)]
        head(w, u, 1.05, 5.45, 6.601, .6, 0., 'Stone', STONE, rise=1.05); fan(w, u, 1.05, 5.45, -.3, cells=shopcells + rooms, frame=LINE, framemat='Paint', bars=(.5,)); hoop(w, u, 1.052, 1.32, 5.45, -.1, .12, 'Stone', TRIM); boxes(w, u - .16, u + .16, 6.45, 7.05, -.1, .20, 'Stone', TRIM)
    names = ['', 'ÇİNAR', '', 'SƏDƏF', 'KİTAB EVİ', '', 'QIZIL GÜL', 'XƏZRİ', '', 'GÜNƏŞ', 'NOVRUZ', '']
    for s, n in zip(sh, names): sheet(w, np.linspace(s[0], s[1], 3), [s[2], s[3]], -.34, (1., 1., 1.), shopcells, LINE if r.random() < .5 else WHITE*.8, .08, .06, 'Paint'); boxes(w, s[0] - .1, s[1] + .1, s[3] - .015, 5.449, -.3, .13, 'Paint', WHITE*.8); [words(w, n, (s[0] + s[1])/2, 5.07, .125, .24, .04, np.array([.05, .05, .06]), 'Paint', min(2.1, .22*len(n)))] if n and s[3] < 5 else None
    rustic(w, 0., L, 5.5, 8.0, [(a - 1.4 + 1.05, b + 1.4 - 1.05, lo, hi + .22) for a, b, lo, hi in ar], .50); rustic(w, 0., L, 1.2, 5.45, [(a - .06, b + .06, -3., 5.6) for a, b, _, _ in sh], .52, .10)
    run(w, [(-.1, 8.0), (.10, 8.0), (.16, 8.1), (.16, 8.24), (.04, 8.32), (-.1, 8.32)], 'Stone', TRIM, 0., L); C_ = [0.] + [(a + b)/2 for a, b in zip(U[:-1], U[1:])] + [L]
    for i, (a, b) in enumerate(zip([U[k] - rr - .36 for k in range(12)], [U[k] + rr + .36 for k in range(12)])):          # the band under the arches stops at each window
        lo = 0. if i == 0 else U[i - 1] + rr + .36; run(w, [(-.1, 16.75), (.08, 16.75), (.14, 16.86), (.14, 17.0), (.04, 17.06), (-.1, 17.06)], 'Stone', TRIM, lo + .003, a - .003) if a - lo > .05 else None
    for m in C_[1:-1]: boxes(w, m - .20, m + .20, 8.4, 16.75, -.1, .05, 'Stone', STONE*1.05); boxes(w, m - .20, m + .20, 17.06, 19.9, -.1, .05, 'Stone', STONE*1.05)
    run(w, [(-.6, LOWWALL - .12), (.06, LOWWALL - .12), (.10, LOWWALL), (.34, LOWWALL + .12), (.34, LOWWALL + .24), (.40, LOWWALL + .30), (-.6, LOWWALL + .32)], 'Stone', TRIM, 0., L); boxes(w, 0., L, LOWWALL + .30, LOWTOP, -.35, -.02, 'Stone', STONE*1.03); boxes(w, 0., L, LOWTOP, LOWTOP + .12, -.42, .05, 'Stone', TRIM)
    for k, m in enumerate(C_[1:-1:2]): boxes(w, m - .3, m + .3, LOWWALL + .30, LOWTOP + .16, -.44, .08, 'Stone', TRIM); x, y, _ = w.at(m, 0., -.18); (urn(float(x), float(y), LOWTOP + .15, .75) if k % 2 else mason.turned(float(x), -float(y), [(0., LOWTOP + .1), (.10, LOWTOP + .1), (.12, LOWTOP + .24), (.27, LOWTOP + .42), (.27, LOWTOP + .56), (.16, LOWTOP + .74), (0., LOWTOP + .78)], 12, mat='Stone', tone=TRIM, flat_sides=False))
    for i, u in enumerate(U):
        for z in (9.3, 12.3, 15.4, 18.0):
            if r.random() < .42: cooler(w, u + r.choice([-1.12, 1.12]), z, .0)
    # the taller block at the back end
    n = np.array(on(0., -13.4)); P = [on(0.), on(FAR), on(FAR, -13.4), tuple(n)]; v = bays.loop(P + P[:1]); s = v.s; side(v, s[0], s[1], False); bays.core([on(1.6, -1.6), on(FAR - 1.6, -1.6), on(FAR - 1.6, -11.8), on(1.6, -11.8)], -3., WALL - .4); quoins(v, s[1], 8.45, BELT - .03); quoins(v, s[1], BELT + .32, WALL - .02); quoins(v, s[0], 8.45, BELT - .03, (False, True)); quoins(v, s[0], BELT + .32, WALL - .02, (False, True))
    run(v, [(-.1, BELT), (.10, BELT), (.20, BELT + .12), (.20, BELT + .24), (.04, BELT + .29), (-.1, BELT + .29)], 'Stone', TRIM, s[0], s[1])
    for i in (1, 2, 3):
        a, b = s[i], s[i + 1]; U2 = np.arange(a + 2.2, b - 1.5, 3.4); lo = 20.9 if i == 1 else 0.; H2 = [(u - .56, u + .56, z0, z1) for u in U2 for z0, z1 in ((8.7, 10.3), (11.8, 13.5), (15., 16.7), (18.2, 19.8), (21.2, 22.7)) if z0 > lo]; holed(v, a, b, -3., WALL + .1, H2, 'Stone', STONE*.96, .6); [win(v, (h[0] + h[1])/2, h[2], h[3]) for h in H2]
    eaves(v, 0., v.long, WALL, EAVES, 1.2, closed=True); cw.top([on(.6, -.6), on(FAR - .6, -.6), on(FAR - .6, -12.8), on(.6, -12.8)], EAVES - .2, 'Pave', (.33, .32, .30), True, 2.4)
    # the back of the low part and the north wing, plain walls to the court
    b0, b1 = on(NEAR, -13.2), on(FAR, -13.2); v2 = Way([b0, b1]); plain(v2, LOWWALL + .3, False, .02, v2.long - .02); edge(v2, LOWWALL + .3, .06); bays.core([on(FAR + .1, -2.2), on(NEAR - .1, -2.2), on(NEAR - .1, -11.8), on(FAR + .1, -11.8)], -3., LOWWALL - .4); cw.top([on(FAR, -STEP - .3), on(NEAR, -STEP - .3), on(NEAR, -13.0), on(FAR, -13.0)], LOWWALL + .12, 'Pave', (.33, .32, .30), True, 2.4)
    N = [(28.42, -26.5), C, D, (14.7, -26.5)]; w = Way(N); [plain(w, LOWWALL + .3, k == 0, w.s[k] + .12*(k == 0), w.s[k + 1]) for k in range(3)]; edge(w, LOWWALL + .3, .25); bays.core([(26.6, -26.3), (26.3, 36.), (15.9, 36.1), (16.4, -26.3)], -3., LOWWALL - .4); cw.top([(28.1, -26.5), (27.75, 37.3), (14.4, 37.5), (15., -26.5)], LOWWALL + .12, 'Pave', (.33, .32, .30), True, 2.4)
    for x, y, a, b, h in ((20., -10., 2.4, 1.8, 2.), (21., 8., 2.4, 1.8, 2.), (20.5, 26., 2., 2., 1.8), (-17.5, -16., 2., 2., 1.8), (-19.5, 2., 2., 2., 1.8)): cw.slab([(x, y), (x + a, y), (x + a, y + b), (x, y + b)], LOWWALL + .1, LOWWALL + h, 'Stone', STONE*.8)
    for x, y, a, b, h in ((0., -37., 4., 5., 2.6), (10., -36., 3., 3., 2.1)): cw.slab([(x, y), (x + a, y), (x + a, y + b), (x, y + b)], MIDEAVES - .16, MIDEAVES + h, 'Stone', STONE*.8)
    for x, y in ((3., -34.), (3.6, -34.3), (14., -33.), (22., -31.)): mason.turned(x, -y, [(.04, EAVES - .3), (.025, 30.), (0., 30.)], 6, mat='Paint', tone=WHITE*.6, flat_sides=False)


def edge(w, top, e=0.): run(w, [(-.5, top - .2), (.06, top - .2), (.30, top - .02), (.30, top + .10), (-.5, top + .12)], 'Stone', TRIM, e, w.long - e)


def plain(w, top, shops, a, b):
    """A plain wall with single windows from a to b; to Ahmed Javad Street with a rusticated foot."""
    L = b - a; n = int((L - 1.6)/3.15); U = a + L/2 + 3.15*(np.arange(n) - (n - 1)/2); H_ = [(u - .56, u + .56, *z) for u in U for z in ((5.3, 6.8), *LOWROWS, (17.6, 19.2))] + ([(u - .56, u + .56, 1.5, 3.4) for u in U] if shops else [])
    holed(w, a, b, -3., top, H_, 'Stone', STONE*(1. if shops else .95), .6); [win(w, (h[0] + h[1])/2, h[2], h[3]) for h in H_]
    if shops: rustic(w, a + .02, b, 1.2, 8.0, H_); run(w, [(-.1, 8.0), (.10, 8.0), (.16, 8.1), (.16, 8.24), (.04, 8.32), (-.1, 8.32)], 'Stone', TRIM, a + .02, b); boxes(w, a + .02, b, -3., 1.18, -.003, .12, 'Stone', PLINTH*2.2)
    for u in U:
        for z in (9.2, 12.2, 15.3):
            if cw.rng.random() < .3: cooler(w, u + 1.1, z)
