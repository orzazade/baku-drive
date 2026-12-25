"""The two halls: rough limestone walls with arches, dressed corners, foot and copings, four gables with a raised middle, roofs of white sheet with a glass strip along the ridge, the metal stair between the halls."""
import numpy as np
import mason as m, bodies as b, plaster
from curtain import lay, unit
from lites import rect, rim, flat
import shape as S

STONE, ASH, TRIM, IRON, WHITE, GREY, RUST = [np.array(c, float) for c in ((.95, .86, .70), (.95, .82, .625), (.88, .78, .585), (.022, .025, .030), (.70, .70, .69), (.50, .51, .51), (.225, .062, .034))]
b.SIZE.update(Rubble=4.6, Ashlar=3.2, Trim=3., Mesh=1., Roof=3.)
dice = np.random.default_rng(2015)
tone = lambda t, s=.04: t*dice.normal(1, s)*(1 + dice.normal(0, .012, 3))


def sheet(L, holes, d, t, step, mat, **k):
    """`plaster.sheet` with the right size of the picture."""
    was, plaster.TILE = plaster.TILE, b.SIZE[mat]; plaster.sheet(L, holes, d, t, step, mat, **k); plaster.TILE = was


def boxes(*k):
    """`bodies.box` for lists across lists."""
    q = [v.ravel() for v in np.broadcast_arrays(*[np.asarray(v, float) for v in k[:6]])]; b.box(*q, *k[6:])


def arch(c, h, z0, z1, n=16):
    """Outline of an opening with a round head."""
    a = np.linspace(0, np.pi, n + 1); return [(c - h, z0), (c + h, z0)] + [(c + h*np.cos(q), z1 - h + h*np.sin(q)) for q in a]


def point(h, rise, a):
    """Upper edge of the border: two arcs that meet in a blunt point. a: 0 at the right springing, 1 at the point, 2 at the left springing."""
    R = (rise*rise + h*h)/(2*h); q = np.arcsin(min(1., rise/R)); s = np.minimum(a, 2 - a)*q; x = h - R + R*np.cos(s); return np.where(a <= 1, x, -x), R*np.sin(s)


def glass(L, y, cell, joints=(), cross=(), shine=1.):
    """Panes in one flat face with the outline L, held by small clamps where they meet: joints are the heights, cross the lines between them."""
    L = np.asarray(L, float); lo, hi = L.min(0), L.max(0); flat_ = b.tessellate_polygon([[(*q, 0.) for q in L]]); V = np.column_stack([L[:, 0], np.full(len(L), y), L[:, 1]]); g = dice.normal(0, .010, 2); N = np.tile(unit(np.array([g[0], -1., g[1]])), (len(L), 1))
    q = .012 + .976*(L - lo)/(hi - lo); T = np.column_stack([(cell % 4 + q[:, 0])/4, (cell//4 + q[:, 1])/4]); lay('Pane', V, N, np.array(flat_), T, np.full((len(L), 3), shine))
    for z in joints:
        w = [p for p in _cut(L, z)]; b.box(w[0], w[1], y - .006, y + .01, z - .008, z + .008, 'Frame', GREY*.7); k = [w[0] + .10, .5*(w[0] + w[1]), w[1] - .10]; b.box(np.array(k) - .035, np.array(k) + .035, y - .05, y + .008, z - .035, z + .035, 'Frame', GREY)
    for x, z0, z1 in cross: b.box(x - .008, x + .008, y - .007, y + .009, z0, z1, 'Frame', GREY*.7)


def _cut(L, z):
    z = z + .0013
    p, q = L, np.roll(L, -1, 0); on = (p[:, 1] - z)*(q[:, 1] - z) < 0; x = p[on, 0] + (z - p[on, 1])/(q[on, 1] - p[on, 1])*(q[on, 0] - p[on, 0]); return x.min(), x.max()


def border(c, h, z0, z1, w, top, out=.07, course=.39, voussoirs=9, apron=1.08):
    """Dressed stone round an arched opening: blocks at the sides with open joints, wedges over the head up to a blunt point, under the sill a sunk panel."""
    n = max(2, round((z1 - h - z0)/course)); Z = np.linspace(z0, z1 - h, n + 1); g = .008
    for s in (-1, 1):
        for i in range(n): b.box(*sorted((c + s*(h + .003), c + s*(h + w - (.03 if i % 2 else 0)))), -out, .03, Z[i] + (g if i else 0), Z[i + 1] - g, 'Trim', tone(TRIM, .05))
    k = 3; a = np.linspace(0, 2, voussoirs + 1); rise = top - (z1 - h)
    for i in range(voussoirs):
        q = np.linspace(a[i] + .006, a[i + 1] - .006, 2*k + 1); q = np.sort(np.r_[q, 1.]) if q[0] < 1 < q[-1] and not np.any(np.isclose(q, 1)) else q; X, Zt = point(h + w, rise, q); r = np.linspace(a[i] + .009, a[i + 1] - .009, 2*k + 1)*np.pi/2
        L = [(c + x, z1 - h + z + .001) for x, z in zip(X, Zt)] + [(c + (h + .003)*np.cos(t), z1 - h + (h + .003)*np.sin(t)) for t in r[::-1]]; b.upright(L, (0, 0), 0., -out, .03, 'Trim', tone(TRIM, .06), inner=TRIM*.8)
    if apron:
        lo = z0 - apron; t = tone(TRIM); u0, u1 = c - h - w, c + h + w; b.box(u0 - .02, u1 + .02, -out - .04, .03, z0 - .33, z0 - .004, 'Trim', t); b.box([u0, u1 - .42], [u0 + .42, u1], -out, .03, lo + .30, z0 - .335, 'Trim', tone(TRIM)); b.box(u0, u1, -out, .03, lo, lo + .295, 'Trim', tone(TRIM))


def window(c, h, z0, z1, w, top, depth, cell, joints, blank=False, **k):
    """An arched window in a hole that `wall` leaves open. blank: a plain panel instead of the glass."""
    L = arch(c, h, z0, z1); rim(L, 0., depth, 'Trim', TRIM*.94, soft=False); border(c, h, z0, z1, w, top, **k); b.box(c - h + .002, c + h - .002, -.04, depth, z0 - .003, z0 + .05, 'Trim', TRIM)
    if blank: flat(L, depth - .004, 'Trim', np.array([.80, .84, .98]))
    else: glass(L, depth - .004, cell, joints)
    return L


def pair(c, z0, z1, h, gap, cells, w=.30, blind=()):
    """Two square windows side by side under an arch, each in a flat frame. blind: which of them are walled up."""
    H = []
    for i, s in enumerate((-1, 1)):
        x = c + s*gap; L = rect(x - h, x + h, z0, z1); t = tone(TRIM); b.box([x - h - w, x + h + .003], [x - h - .003, x + h + w], -.05, .03, z0, z1, 'Trim', t); b.box(x - h - w, x + h + w, -.055, .03, z1 + .003, z1 + w, 'Trim', t); H.append(L)
        if i in blind: rim(L, 0., .10, 'Trim', TRIM); flat(L, .096, 'Rubble', STONE)
        else: rim(L, 0., .42, 'Trim', TRIM*.94); glass(L, .416, cells[i])
    return H


# --- mouldings, all as (out, height) ---------------------------------------------------------------------------------------------------
CAPITAL = [(-.05, -.02), (.14, -.02), (.16, .05), (.13, .10), (.13, .30), (.20, .36), (.30, .46), (.37, .50), (.37, .60), (-.05, .66)]
EAVES = [(-.05, 0.), (.08, 0.), (.10, .08), (.16, .14), (.30, .24), (.34, .26), (.34, .36), (-.05, .40)]
FEET = [(-.4, S.FOOT), (.42, S.FOOT), (.42, .32), (.36, .38), (-.4, .38)]
CAPSTONE = [(-.4, 2.40), (.30, 2.40), (.34, 2.46), (.40, 2.50), (.40, 2.62), (-.4, S.PLINTH)]
RAKE = [(-.62, -.36), (.03, -.36), (.05, -.30), (.13, -.25), (.24, -.19), (.27, -.18), (.27, -.03), (.25, 0.), (-.62, 0.)]


def corner(x, y, sx, sy, w=1.90, out=.10):
    """A square pier of dressed stone at an outer corner. sx, sy: which way is out."""
    x0, x1 = sorted((x + sx*out, x - sx*w)); y0, y1 = sorted((y + sy*out, y - sy*w)); Z = np.linspace(S.PLINTH - .2, S.CAP[0] + .03, 13); b.box(x0, x1, y0, y1, Z[:-1], Z[1:], 'Ashlar', ASH, skip=(0, 1))
    v = w + .012; P = [(x - sx*v, y + sy*out, 0), (x + sx*out, y + sy*out, 0), (x + sx*out, y - sy*v, 0)]
    for prof, z in ((CAPITAL, S.CAP[0]), ([(-.05, 0), (.05, 0), (.08, .04), (.08, .10), (-.05, .14)], S.LEDGE - .06), ([(-.05, 0), (.03, 0), (.05, .03), (.05, .07), (-.05, .09)], S.LEDGE - .48)): b.along([(p[0], p[1], z) for p in _left(P, x, y)], prof, 'Trim', TRIM)


def _left(P, x, y):
    """Turns a line round a corner so that the outside lies to its left."""
    a, c, e = [np.array(p[:2]) for p in P]; mid = (a + e)/2; d = c - a; n = np.array([-d[1], d[0]]); return P if n@(c - mid) > 0 else P[::-1]


def oculus(z):
    """The round window of a gable, ring of twelve stones."""
    k = 12; a = np.linspace(0, 2*np.pi, k + 1) + np.pi/k; R, r = S.EYE[1], S.EYE[2]
    for i in range(k):
        q = np.linspace(a[i] + .008, a[i + 1] - .008, 5); L = [(R*np.cos(t), z + R*np.sin(t)) for t in q] + [((r + .003)*np.cos(t), z + (r + .003)*np.sin(t)) for t in q[::-1]]; b.upright(L, (0, 0), 0., -.07, .03, 'Trim', tone(TRIM, .05), inner=TRIM*.85)
    L = [(r*np.cos(t), z + r*np.sin(t)) for t in np.linspace(0, 2*np.pi, 28, endpoint=False)]; rim(L, 0., .40, 'Trim', TRIM*.94); glass(L, .396, 12); b.box([-.02, -.6], [.02, .6], .34, .39, [z - .66, z - .02], [z + .66, z + .02], 'Frame', IRON); return L


def head(u0, u1, cut0=False, cut1=False):
    """Upper half of a gable in its own frame (middle at u = 0): copings, raised middle with two short pilasters and a round window. u0, u1: ends of the wall. cut: the coping ends there against another wall."""
    h, z0 = S.HALF, S.rake(S.HALF)
    for s, e, cut in ((-1, u0, cut0), (1, u1, cut1)):
        far = e + s*(0 if cut else .30); P = [(s*(h - .02), 0, S.rake(h - .02)), (far, 0, S.rake(far))]; P = P if s > 0 else P[::-1]; b.along(P[::-1], RAKE, 'Trim', TRIM)
    # raised middle: a thick slab of masonry with a coping on both sides
    top, ridge = S.TOP; e = 3.87; sl = (ridge - top)/e; under = lambda u: ridge - .70 - sl*abs(u)
    with m.at(0, S.DEEP, 2): sheet([(-h, z0 - .7), (h, z0 - .7), (h, under(h)), (0, under(0)), (-h, under(h))], [], 0., STONE, .6, 'Rubble')
    for s, t in ((-1, 3), (1, 1)):
        with m.at(s*h, 0, t): u = (0, S.DEEP) if s > 0 else (-S.DEEP, 0); sheet([(u[0], z0 - .7), (u[1], z0 - .7), (u[1], under(h)), (u[0], under(h))], [], 0., STONE, .6, 'Rubble')
        x = sorted((s*(h + .06), s*2.24)); b.box(*x, -.12, .10, z0 - .02, 22.32, 'Ashlar', ASH)                               # pilaster
        x0, x1 = sorted((s*(h + .06), s*2.24)); line = lambda z: [(x1, .10, z), (x1, -.12, z), (x0, -.12, z), (x0, .10, z)]; b.along(line(22.32), [(-.04, 0), (.04, 0), (.06, .06), (.14, .16), (.20, .20), (.20, .28), (-.04, .32)], 'Trim', TRIM); b.along(line(z0 - .16), [(-.04, -.14), (.02, -.14), (.10, -.03), (.16, .02), (.16, .12), (-.04, .17)], 'Trim', TRIM)
        c = s*2.83; q = np.linspace(0, np.pi, 9); b.upright([(c - .50, z0 - .31), (c + .50, z0 - .31), (c + .50, z0 - .62)] + [(c + .36*np.cos(t), z0 - .72 - .36*np.sin(t)) for t in q] + [(c - .50, z0 - .62)], (0, 0), 0., -.12, .03, 'Trim', TRIM)
    prof = [(-S.DEEP - .05, -.72), (.02, -.72), (.05, -.62), (.14, -.55), (.17, -.54), (.17, -.30), (.26, -.22), (.33, -.18), (.33, -.03), (.31, 0.)]; back = [(-S.DEEP - o, z) for o, z in prof[:0:-1]]; b.along([(e, 0, top), (0, 0, ridge), (-e, 0, top)], prof[1:] + back, 'Trim', TRIM)
    return oculus(S.EYE[0])


def face(u0, u1, holes, low=S.PLINTH - .1, cut0=False, cut1=False, more=(), drips=()):
    """The masonry of a gable wall and its head."""
    h = S.HALF; eye = head(u0, u1, cut0, cut1); lift = lambda u: S.rake(u) - .20; under = lambda u: S.TOP[1] - .70 - (S.TOP[1] - S.TOP[0])/3.87*abs(u)
    L = [(u0, low), (u1, low), (u1, lift(u1)), (h, lift(h)), (h, under(h)), (0, under(0)), (-h, under(h)), (-h, lift(h)), (u0, lift(u0))]; sheet(L, list(holes) + [eye] + list(more), 0., STONE, .75, 'Rubble', drips=drips)


def drips(*W): return [(c - h, c + h, z - .35, .22, 1.3) for c, h, z in W]


def foot(u0, u1, holes=(), doors=(), ends=(1, 1)):
    """The smooth foot of one side. u0, u1: ends of the wall behind it. doors: (from, to, full) where the base stops, or everything if full. ends: 1 turns an outer corner, 2 leaves that to the other side, 0 runs against a wall."""
    a, e = u0 - (S.STAND if ends[0] else 0), u1 + (S.STAND if ends[1] else 0)
    def cut(D, g): return [a] + [q for d in sorted(D) for q in (d[0] - g, d[1] + g)] + [e]
    X = cut([d for d in doors if d[2]], 0.)
    for p, q in zip(X[::2], X[1::2]): sheet(rect(p, q, -.4, 2.45), [h for h in holes if p < h[0][0] < q], S.STAND, ASH, .6, 'Ashlar')
    for D, prof, mat, t in ((doors, FEET, 'Ashlar', ASH), ([d for d in doors if d[2]], CAPSTONE, 'Trim', TRIM)):
        X = cut(D, .008)
        for p, q in zip(X[::2], X[1::2]):
            right = [(u1, .4, 0), (u1, 0, 0)] if q == e and ends[1] == 1 else [(u1 - .4 if q == e and ends[1] == 2 else q, 0, 0)]; left = [(u0, 0, 0), (u0, .4, 0)] if p == a and ends[0] == 1 else [(u0 + .4 if p == a and ends[0] == 2 else p, 0, 0)]; b.along(right + left, prof, mat, t)


def small(c, h, z0, z1, d=.55):
    """A plain opening in the foot."""
    L = rect(c - h, c + h, z0, z1); rim(L, -S.STAND, d, 'Trim', TRIM*.94); glass(L, d - .004, int(dice.integers(4, 8))); return L


def pipe(u, z0, z1, out=.16, kink=True):
    """A rain pipe, rust red; at the foot it steps out over the capstone."""
    P = [(u, -out, z1), (u, -out, z0 + .5)] + ([(u, -.56, z0 - .05), (u, -.56, .12)] if kink else [(u, -out, z0)]); n = len(P) - 1; w = np.array([.130, .122, .114])[:n, None]; b.bars(P[:-1], P[1:], w, w, 'Pipe', RUST); b.box(u - .17, u + .17, -out - .13, .0, z1 - .07, z1 + .28, 'Pipe', RUST); Z = np.arange(z0 + 1.2, z1, 2.4); b.box(u - .09, u + .09, -out - .08, .0, Z, Z + .05, 'Pipe', RUST*.7)


def long_side(u0, u1, W, arches, cells, pairs, blind=(), pipes=(), step=5.45):
    """A side wall under the eaves in its own frame."""
    h, z0, z1, w, top = W; H = []; t = S.LEDGE
    for i, c in enumerate(arches):
        H.append(window(c, h, z0, z1, w, top, .36, cells[i], np.linspace(z0, z1 - h + .2, 5)[1:], apron=.95, course=.40)); H += pair(c, 2.80, 4.85, .60, 1.24, dice.integers(4, 8, 2), blind=[k for k in (0, 1) if (i, k) in blind])
    sheet(rect(u0, u1, S.PLINTH - .1, 18.05), H, 0., STONE, .75, 'Rubble', drips=[(c - h, c + h, z0 - .3, .2, 1.2) for c in arches]); i, o = u0 + 1.9, u1 - 1.9
    b.box(i - .05, o + .05, -.06, .03, 17.22, 17.96, 'Trim', TRIM); b.along([(o + .05, 0, 17.95), (i - .05, 0, 17.95)], [(-.05, 0), (.12, 0), (.14, .06), (.24, .16), (.30, .18), (.30, .22), (-.05, .24)], 'Trim', TRIM); b.along([(o + .05, 0, t - .06), (i - .05, 0, t - .06)], [(-.04, 0), (.05, 0), (.08, .04), (.08, .10), (-.04, .14)], 'Trim', TRIM)
    [pipe(p, S.PLINTH, 18.0) for p in pipes]


def gutter(x, s, y0, y1, d):
    """White edge of the roof along a side."""
    z = S.roof(d); a, e = sorted((x - s*.05, x + s*.52)); b.box(a, e, y0, y1, z - .24, z - .01, 'Roof', WHITE)


def cover(c, y0, y1, d0, d1):
    """Roof of one hall. y0, y1: from the back of one raised gable to the other. d0, d1: how far it reaches left and right of the ridge."""
    w, zb, ze, zr = S.LANTERN; g = .62
    for s, d in ((-1, d0), (1, d1)):
        q = np.array([(c + s*(w - .1), y0 + g - S.DEEP, S.roof(w - .1)), (c + s*(w - .1), y1 - g + S.DEEP, S.roof(w - .1)), (c + s*d, y1 - g + S.DEEP, S.roof(d)), (c + s*d, y0 + g - S.DEEP, S.roof(d))]); b.hexa([np.concatenate([q - [0, 0, .10], q])], 'Roof', WHITE)
        Y = np.arange(q[0, 1] + .15, q[1, 1] - .1, .30); n = len(Y); b.bars(np.column_stack([np.full(n, q[0, 0] + s*.12), Y, np.full(n, S.roof(w + .02) + .015)]), np.column_stack([np.full(n, q[2, 0] - s*.02), Y, np.full(n, S.roof(d - .02) + .015)]), .07, .05, 'Roof', WHITE)
    # the glass strip: posts, panes, rails
    ya, yb = y0 - .10, y1 + .10; groups = 4 if yb - ya < 22 else 6; G = np.linspace(ya, yb, groups + 1); zm = ze - .72
    for s, turn in ((-1, 3), (1, 1)):
        with m.at(c + s*w, 0, turn):
            k = (lambda y: -y) if turn == 3 else (lambda y: y); lo, hi = sorted((k(ya), k(yb))); b.box(lo + .004, hi - .004, -.05, .08, zb, zb + .28, 'Frame', IRON); b.box(lo + .004, hi - .004, -.05, .08, ze - .16, ze, 'Frame', IRON); b.box(lo + .02, hi - .02, -.035, .06, zm - .035, zm + .035, 'Frame', IRON)
            P = np.array([k(q) for q in G]); b.box(np.clip(P - .10, lo, hi), np.clip(P + .10, lo, hi), -.07, .26, zb + .01, ze - .01, 'Frame', IRON)
            for i in range(groups):
                p, q = sorted((k(G[i]), k(G[i + 1]))); U = np.linspace(p, q, 4); b.box(U[1:3] - .03, U[1:3] + .03, -.04, .07, zb + .02, ze - .02, 'Frame', IRON)
                for j in range(3): glass(rect(U[j], U[j + 1], zb + .2, zm), .03, 12 + (i + j) % 4); glass(rect(U[j], U[j + 1], zm, ze - .1), .03, 12 + (i + j + 1) % 4)
    e = w + .22; f = lambda x: ze + .02 + (zr - ze - .02)*(1 - abs(x)/e)
    for s in (1, -1):
        q = np.array([(c, ya, f(0)), (c, yb, f(0)), (c + s*e, yb, f(e)), (c + s*e, ya, f(e))]); b.hexa([np.concatenate([q - [0, 0, .09], q])], 'Roof', WHITE); Y = np.arange(ya + .12, yb, .30); n = len(Y); b.bars(np.column_stack([np.full(n, c + s*.02), Y, np.full(n, f(.02) + .015)]), np.column_stack([np.full(n, c + s*(e + .01)), Y, np.full(n, f(e + .01) + .015)]), .07, .05, 'Roof', WHITE)
    b.bars([(c, ya, f(0) + .03)], [(c, yb, f(0) + .03)], .34, .07, 'Roof', WHITE)


def duct(c, s, y0, y1, end=None):
    """White air duct behind a gable: up the roof beside the valley and, steeper, to the glass strip. s: side of the ridge."""
    w = S.LANTERN[0] + .30; P = [(w, 22.35), (w + .95, 22.35), (w + 3.3, S.roof(w + 3.3) + .82), (10.6, S.roof(10.6) + .82), (10.6, S.roof(10.6) - .06), (w, S.roof(w) - .06)]; L = [(c + s*d, z) for d, z in P]; b.upright(L, (0, y0), 0., 0., y1 - y0, 'Roof', WHITE*.96)
    for d in (w + 1.9, w + 3.3, w + 4.7): z = S.roof(d) + (.82 if d > w + 3.2 else np.interp(d, [w + .95, w + 3.3], [22.35 - S.roof(w + .95), .82])); x = c + s*d; b.box(x - .02, x + .02, y0 - .015, y1 + .015, S.roof(d) - .05, z - .02, 'Roof', WHITE*.8)


def tower(x0, x1, y0, y1, z0, z1):
    """Stair and ducts in stretched sheet metal, storey by storey."""
    b.box(x0 + .05, x1, y0 + .05, y1 - .05, z0 + .03, z1 - .05, 'Frame', GREY*.35); Z = np.linspace(z0, z1, 13); b.box(x0, x1 - .01, y0, y1, Z[:-1] + .012, Z[1:] - .012, 'Mesh', np.array([1., 1., 1.]))


def build():
    # --- fronts towards the square
    with m.at(S.CL, S.FL, 0):
        a, e = S.X0 - S.CL, S.IN - S.CL + .02; H = [window(c, 1.27, 7.39, 10.51, .47, 11.72, .95, i, [9.24], apron=1.08) for i, c in enumerate((-3.95, 0., 3.95))]; face(a, e, H, cut1=True, drips=drips(*[(c, 1.3, 6.6) for c in (-3.95, 0., 3.95)])); foot(a, e, ends=(1, 0))
        for (p, z), (q, w) in (((-9.63, 12.70), (10.8, 18.63)), ((-7.85, 12.55), (10.8, 15.98))): sheet([(p, z - .20), (q, w - .20), (q, w + .20), (p + .5, z + .33)], [], .02, np.array([.86, .79, .66]), .5, 'Trim')          # scars of roofs that once leaned here
    with m.at(S.CR, S.FR, 0):
        a, e = S.IN - S.CR, S.X1 - S.CR; c1, c2 = 6.07, -6.25; H = [window(0., 1.42, 10.70, 16.58, .56, 17.76, .95, 0, [], blank=True, apron=1.47), window(c1, 1.36, 6.97, 14.28, .50, 15.44, .95, 0, [8.6, 10.7, 12.85], apron=1.47), window(c2, 1.52, S.PLINTH + .02, 8.86, .42, 10.08, .95, 1, [3.9, 5.5, 7.1], apron=0, out=.13)]
        d0, d1 = -1.70, 1.70; dz = 8.57; door = [(d0, 2.2), (d1, 2.2), (d1, dz), (d0, dz)]; face(a, e, H + [door], low=2.2, drips=drips((c1, 1.4, 5.8), (0, 1.5, 9.5))); s0, s1 = (4.73, 5.86), (7.18, 8.18)
        foot(a, e, [small((p + q)/2, (q - p)/2, .65, 1.68) for p, q in (s0, s1)], [(d0, d1, True)]); L = rect(d0, d1, -.4, dz); rim(L, 0., .80, 'Trim', TRIM*.94, skip=(0,)); b.box([d0 - .42, d1 + .003], [d0 - .003, d1 + .42], -.33, -.001, -.5, 2.39, 'Ashlar', ASH)
        w0, w1 = -.95, 1.05; flat([(d0, -.4), (w0, -.4), (w0, 2.12), (w1, 2.12), (w1, -.4), (d1, -.4), (d1, dz), (d0, dz)], .796, 'Trim', np.array([.80, .84, .98])); g = rect(w0, w1, -.4, 2.12); rim(g, .796, 1.2, 'Frame', IRON); glass(rect(w0, w1, .0, 2.12), 1.19, 5); b.box([w0, .03, w1 - .06], [w0 + .06, .09, w1], 1.10, 1.21, -.1, 2.12, 'Frame', IRON); b.box(w0 + .004, w1 - .004, 1.105, 1.205, 2.06, 2.118, 'Frame', IRON)
        b.box(d0 - .1, d1 + .1, -.1, 1.25, S.FOOT, .0, 'Trim', TRIM*.8); Z = np.r_[np.arange(2.82, dz - .2, .42), dz]
        for s in (-1, 1): b.box(*sorted((s*1.703, s*2.13)), -.08, .03, Z[:-1] + .006, Z[1:] - .006, 'Trim', TRIM*(1.03, 1., .90))
        b.box(-2.13, 2.13, -.085, .03, dz + .004, dz + .36, 'Trim', TRIM*(1.03, 1., .90))
        # what is left of the lower house that once stood against this wall: its gable line, its end pier
        x = a; X, Z = point(1.90, 2.72, np.linspace(0, 2, 17)); low = S.PLINTH - .05; sheet([(x, low), (c2 - 1.90, low)] + [(c2 + p, 7.34 + q) for p, q in zip(X[::-1], Z[::-1])] + [(c2 + 1.90, low), (-2.83, low), (-2.83, 11.45), (-3.40, 11.58), (-10.95, 14.62), (x, 14.45)], [], .09, STONE*(.97, .97, .98), .6, 'Rubble')
        b.bars([(-2.81, -.05, 8.95), (-3.40, -.05, 11.60), (-10.95, -.05, 14.64)], [(-2.81, -.05, 11.47), (-2.80, -.05, 11.44), (-3.38, -.05, 11.59)], np.array([[.16], [.152], [.144]]), .10, 'Trim', TRIM*.9); b.bars([(-10.95, -.05, 14.64)], [(x, -.05, 14.47)], .16, .10, 'Trim', TRIM*.9); b.box(-3.82, -2.50, -.13, .03, S.PLINTH - .05, 8.98, 'Rubble', STONE*(.98, .98, .97))
        for u in (4.32, 5.70, 8.05): b.box(u - .02, u + .02, -.012, .03, 2.8, 5.05, 'Trim', TRIM*.72)                                                                                  # joints of two walled-up windows
    # --- back towards the sea
    with m.at(S.CL, S.BACK, 2):
        a, e = -(S.VALLEY - S.CL), -(S.X0 - S.CL); H = [window(0., 1.35, 9.45, 16.65, .47, 17.85, .95, 9, [11.3, 13.2, 15.2], apron=1.2)] + [window(c, 1.32, 7.10, 14.40, .47, 15.6, .95, 8 + i, [9.0, 11.0, 13.0], apron=1.2) for i, c in enumerate((-6.05, 6.05))]
        low = [rect(-7.95, -5.75, 2.86, 5.05), rect(6.65, 8.85, 2.86, 5.05)]; [(rim(q, 0., .95, 'Trim', TRIM*.94), glass(q, .946, 6 + i, [], [((q[0][0] + q[1][0])/2, 2.86, 5.05)])) for i, q in enumerate(low)]; face(a, e, H + low, cut0=True, drips=drips((0, 1.3, 8.6), (-6.05, 1.3, 6.2), (6.05, 1.3, 6.2)))
        q = rect(4.35, 5.55, 0., 2.12); foot(a, e, [q], [(4.35, 5.55, False)], ends=(0, 1)); rim(q, -S.STAND, .0, 'Trim', TRIM*.94, skip=(0,)); wood = np.array([.115, .042, .022]); b.box(4.35, 5.55, -.05, .02, -.1, 2.12, 'Pipe', wood); boxes([4.43, 4.99], [4.91, 5.47], -.075, -.04, [[.12], [.80], [1.48]], [[.72], [1.40], [2.02]], 'Pipe', wood*1.25); b.box(4.944, 4.956, -.056, -.04, 0, 2.1, 'Frame', IRON); b.box(4.3, 5.6, -.42, .3, S.FOOT, .03, 'Ashlar', ASH)
    with m.at(S.CR, S.BACK, 2):
        a, e = -(S.X1 - S.CR), -(S.VALLEY - S.CR); H = [window(0., 1.35, 10.80, 16.65, .47, 17.85, .95, 9, [12.3, 13.8, 15.3], apron=1.3)] + [window(c, 1.32, 6.95, 14.25, .47, 15.45, .95, 10 + i, [8.8, 10.7, 12.6], apron=1.3) for i, c in enumerate((-6.05, 6.05))]
        q = rect(-1.90, 1.90, 2.90, 8.73); rim(q, 0., .95, 'Trim', TRIM*.94); glass(q, .946, 8, [4.4, 5.9, 7.4]); b.box(-.17, .17, .70, .92, 2.9, 8.73, 'Frame', GREY*.8); b.box([-2.32, 1.903], [-1.903, 2.32], -.07, .03, 2.8, 8.73, 'Trim', tone(TRIM)); b.box(-2.32, 2.32, -.075, .03, 8.735, 9.12, 'Trim', tone(TRIM)); face(a, e, H + [q], cut1=True, drips=drips((0, 1.3, 9.8), (-6.05, 1.3, 6.0), (6.05, 1.3, 6.0)))
        D = [(-2.25, -1.10), (.45, 1.60)]; foot(a, e, [small(c, .46, .82, 1.62) for c in (-7.30, -5.6, 4.35, 7.1)] + [rect(*d, .0, 1.62) for d in D], [(*d, False) for d in D], ends=(1, 0)); [(rim(rect(*d, .0, 1.62), -S.STAND, .55, 'Trim', TRIM*.94), glass(rect(*d, 0., 1.62), .546, 5), b.box(d[0], d[1], -.42, -.29, S.FOOT, .02, 'Ashlar', ASH)) for d in D]
    Z = np.linspace(S.PLINTH - .2, S.rake(11.45) - .30, 14); b.box(S.VALLEY - 1.25, S.VALLEY + 1.25, S.BACK - .1, S.BACK + .10, Z[:-1], Z[1:], 'Ashlar', ASH, skip=(0, 1)); [b.along([(S.VALLEY - 1.262, S.BACK - .05, z), (S.VALLEY - 1.262, S.BACK + .10, z), (S.VALLEY + 1.262, S.BACK + .10, z), (S.VALLEY + 1.262, S.BACK - .05, z)], p, 'Trim', TRIM) for p, z in ((CAPITAL, S.CAP[0] - .1), ([(-.05, 0), (.05, 0), (.08, .04), (.08, .10), (-.05, .14)], S.LEDGE - .06))]
    # --- long sides
    ne = S.SIDE; mid = -(S.FL + S.BACK)/2
    with m.at(S.X0, 0, 3): long_side(-S.BACK, -S.FL, ne, [mid - 5.45, mid, mid + 5.45], [9, 10, 8], 3, pipes=(-14.02, 3.0 - .15)); foot(-S.BACK, -S.FL, ends=(2, 2))
    mid = (S.FR + S.BACK)/2
    with m.at(S.X1, 0, 1): long_side(S.FR, S.BACK, S.SIDER, [mid + 5.50*k for k in range(-2, 3)], [8, 10, 9, 11, 8], 5, blind=[(i, k) for i in range(5) for k in (0, 1) if (i, k) != (1, 0)], pipes=(S.FR + 2.12, S.BACK - 2.12)); foot(S.FR, S.BACK, ends=(2, 2))
    with m.at(S.IN, 0, 3):
        a, e = -S.FL, -S.FR; sheet(rect(a, e, 15.15, 18.05), [], 0., STONE, .7, 'Rubble'); sheet(rect(a, e, 11.2, 15.2), [], .13, STONE*.98, .7, 'Rubble'); sheet(rect(a, e, 6.85, 11.25), [], .23, STONE*.97, .7, 'Rubble'); sheet(rect(a, e, S.PLINTH - .1, 6.9), [], .33, STONE*.98, .7, 'Rubble')
        for z0, z1, o in ((11.2, 15.2, .13), (6.85, 11.25, .23), (S.PLINTH - .1, 6.9, .33)): b.box(e - .5, e - .004 - .02*(.33 - o), -o + .004, .1, z0, z1, 'Rubble', STONE*.98)
        for z, o in ((15.2, 0.), (11.25, .13), (6.9, .23)): b.along([(e, -o, z), (a, -o, z)], [(-.05, -.12), (.18, -.12), (.18, -.02), (-.05, .06)], 'Trim', TRIM*.95)
        b.box(a, e - 1.9, -.06, .03, 17.22, 17.96, 'Trim', TRIM); b.along([(e - 1.85, 0, 17.95), (a, 0, 17.95)], [(-.05, 0), (.12, 0), (.14, .06), (.24, .16), (.30, .18), (.30, .22), (-.05, .24)], 'Trim', TRIM); foot(a, e, ends=(0, 2)); pipe(-S.FR - 2.12, S.PLINTH, 18., out=.42)
    for x, y, sx, sy in ((S.X0, S.FL, -1, -1), (S.X0, S.BACK, -1, 1), (S.X1, S.FR, 1, -1), (S.X1, S.BACK, 1, 1), (S.IN, S.FR, -1, -1)): corner(x, y, sx, sy)
    # --- roofs
    cover(S.CL, S.FL + S.DEEP, S.BACK - S.DEEP, S.CL - S.X0, S.VALLEY - S.CL); cover(S.CR, S.FR + S.DEEP, S.BACK - S.DEEP, S.CR - S.VALLEY, S.X1 - S.CR)
    gutter(S.X0, -1, S.FL + .02, S.BACK - .02, S.CL - S.X0); gutter(S.X1, 1, S.FR + .02, S.BACK - .02, S.X1 - S.CR)
    x = S.IN; b.box(x - .42, x + .75, S.FR + .64, S.FL, 18.02, 19.20, 'Roof', WHITE*.96); b.box(S.VALLEY - .42, S.VALLEY + .42, S.FL + .64, S.BACK - .64, 18.0, 18.62, 'Roof', WHITE*.96)
    for c, s, y in ((S.CL, 1, S.FL), (S.CR, -1, S.FR)): duct(c, s, y + .66, y + 1.80); duct(c, s, S.BACK - 1.80, S.BACK - .66)
    # --- the metal stair in the corner between the halls
    tower(-2.50, S.IN + .02, -10.55, -8.25, 5.68, 19.72); tower(-2.50, S.IN + .02, -6.70, S.FL + .02, 5.68, 19.65); b.box([-2.35, -1.78], [-2.27, -1.70], -7.55, -7.47, 5.7, 19.6, 'Pipe', RUST*1.3); Z = np.arange(6., 19.5, .35); b.box(-2.3, -1.74, -7.53, -7.49, Z, Z + .03, 'Pipe', RUST*1.3)
