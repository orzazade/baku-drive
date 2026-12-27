"""Small parts all houses of Port Baku are put together from: bodies on an outline, rows of glass, railings, round columns, lofts, trees. Points in the plan metres of shape.py."""
import numpy as np
import mason
import curtain as cw, lattice as lt
from curtain import lay, unit
from lattice import Face
from way import Way, wall as skin
from mason import quads

UP = np.array([0, 0, 1.]); BLACK, LINE, GREY, WHITE = (.035, .038, .042), (.060, .066, .072), (.20, .215, .235), (.70, .69, .66)
HALL, SHOP, PICTURE = 21, np.array([22, 23, 26, 27]), np.array([28, 29, 30, 31]); lt.STRIPS = 2          # cells of the picture of the panes (textures.py)
BEIGE, SAND, STONE = (.565, .470, .365), (.60, .50, .395), (.60, .515, .41)


def boxes(way, u0, u1, z0, z1, d0, d1, mat, tone, even=0., size=2.4, gap=0., own=True, back=None):
    """As way.boxes, but a box that reaches deep into the house (d0 below -1.45) has no back unless asked for: nobody sees it, and the file stays small."""
    u0, u1, z0, z1, d0, d1 = [x.ravel().astype(float) for x in np.broadcast_arrays(*[np.atleast_1d(np.asarray(x, float)) for x in (u0, u1, z0, z1, d0, d1)])]; ok = (u1 - u0 > 2*gap + .004) & (z1 - z0 > 2*gap + .004); tone = np.broadcast_to(np.asarray(tone, float), (len(u0), 3))[ok]; u0, u1, z0, z1, d0, d1 = [x[ok] for x in (u0, u1, z0, z1, d0, d1)]; m = len(u0)
    if not m: return
    u0, u1, z0, z1 = u0 + gap, u1 - gap, z0 + gap, z1 - gap; C = np.stack([way.at(u, z, d) for d in (d0, d1) for u, z in ((u0, z0), (u1, z0), (u1, z1), (u0, z1))], 1); mid = C.mean(1); L = np.stack([np.stack([a, b], 1) for a, b in ((u0, z0), (u1, z0), (u1, z1), (u0, z1))], 1)
    r = cw.rng; off = r.random((m, 1, 2))*7 if own else np.zeros((m, 1, 2)); shade = np.clip(1 + even*r.normal(size=(m, 1)), .5, 1.6); D = (d1 - d0)[:, None]
    for f in ((4, 5, 6, 7), (0, 3, 2, 1), (0, 1, 5, 4), (3, 7, 6, 2), (0, 4, 7, 3), (1, 2, 6, 5)):
        i = np.nonzero((d0 > -1.45) | bool(back))[0] if f[0] == 0 and f[1] == 3 else np.arange(m)
        if not len(i): continue
        Q = C[i][:, f]; g = unit(np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1])); g = np.where(((Q.mean(1) - mid[i])*g).sum(1)[:, None] < 0, -g, g); uv = L[i][:, [x % 4 for x in f]] + np.array([[0. if x < 4 else 1. for x in f]])[..., None]*D[i][:, None]*np.array([.7, .7]); lay(mat, Q.reshape(-1, 3), np.repeat(g, 4, 0), quads(len(i)), ((uv + off[i])/size).reshape(-1, 2), np.repeat(np.clip(tone[i]*shade[i], 0, 1), 4, 0))


def band(way, u0, u1, z0, z1, d0, d1, mat, tone, step=3., even=.03, gap=.004, size=2.4, back=None):
    """A lying band of plates from u0 to u1."""
    k = way.cut(u0, u1, step); boxes(way, k[:-1], k[1:], z0, z1, d0, d1, mat, tone, even, size, gap, True, back)


def sticks(w, u, wide, z0, z1, d0, d1, mat, tone):
    """Thin uprights, open above and below where something covers them."""
    u, z0, z1 = [x.ravel() for x in np.broadcast_arrays(*[np.atleast_1d(np.asarray(x, float)) for x in (u, z0, z1)])]; cw._bar(mat, *[np.stack([w.at(x, z, d) for x, d in ((u - wide/2, d0), (u - wide/2, d1), (u + wide/2, d1), (u + wide/2, d0))], 1) for z in (z0, z1)], tone)


def body(poly, z0, z1, mat, tone, top=None, toptone=None, floor=None, size=2.4):
    """A closed upright body; its top may have another material."""
    p = np.asarray(poly, float); p = p if .5*np.sum(p[:, 0]*np.roll(p[:, 1], -1) - np.roll(p[:, 0], -1)*p[:, 1]) > 0 else p[::-1]; w = Way(np.vstack([p, p[:1]])); skin(w, 0, w.long, z0, z1, 0., mat, tone); cw.top(p, z1, top or mat, tone if toptone is None else toptone, True, size)
    if floor or (floor is None and z0 > -1.): cw.top(p, z0, mat, np.asarray(tone)*.8, False, size)
    return w


def flat(w, back=0., out=None):
    """A face for panes that stands `back` metres behind a way."""
    e = .05; f = lambda a, z: w.at(a, z, -back)
    def o(P): return np.broadcast_to(np.append(w.seg.mean(0), 0.), P.shape) if out is None else np.broadcast_to(np.asarray(out, float), P.shape)
    if w.smooth or len(w.p) > 2:
        c = lambda P: np.concatenate([_side(w, P[..., :2]), 0*P[..., :1]], -1); return Face(f, c, None, step=e)
    return Face(f, o, None, step=e)


def _side(w, p):
    """Direction away from the line at the nearest of its points."""
    s = p.reshape(-1, 2); a, d = w.p[:-1], np.diff(w.p, axis=0); L = (d**2).sum(1)
    def near(q): e = q[:, None] - a; t = np.clip((e*d).sum(2)/L, 0, 1); return np.argmin(((e - t[..., None]*d)**2).sum(2), 1)
    i = np.concatenate([near(q) for q in np.array_split(s, max(1, len(s)//2000))]) if len(s) else np.zeros(0, int); return w.seg[i].reshape(p.shape)


def glass(w, u0, u1, Z, back=0., wide=1.5, kind='room', tone=(.8, .86, .88), line=LINE, bar=.05, out=.05, even=.07, tilt=.0016, sheet=.12, rail=None, cell=None, pick=None):
    """Panes between u0 and u1 in the rows Z, their lines, and a dark skin behind."""
    if cell is None: cell = lambda i, j, c: np.where((c > 20) & (c < 24), c - 12, c)          # no shop in a flat
    Z = np.asarray(Z, float); A = w.cut(u0, u1, wide); f = flat(w, back); lt.panes(f, A, Z[:-1], Z[1:], kind=kind, tone=tone, tilt=tilt, bow=.002, even=even, cell=cell, pick=pick)
    if sheet: skin(w, u0, u1, Z[0] - .03, Z[-1] + .03, -back - sheet)
    b = -back; sticks(w, np.clip(A, u0 + bar/2 + .005, u1 - bar/2 - .005), bar, Z[0], Z[-1], b - .08, b + out, 'Frame', line)
    if len(Z): z = Z if rail is None else np.asarray(rail, float); boxes(w, u0, u1, z - bar/2, z + bar/2, b - .08, b + out + .012, 'Frame', line) if len(A) == 2 else [band(w, u0, u1, q - bar/2, q + bar/2, b - .08, b + out + .012, 'Frame', line, wide if w.smooth else 40., 0., 0.) for q in z]


def bars(w, u0, u1, z0, z1, d0, d1, mat, tone):
    """Like boxes, for glass plates: all of one even shade, open at the ends."""
    u0, u1, z0, z1 = [x.ravel() for x in np.broadcast_arrays(*[np.atleast_1d(np.asarray(x, float)) for x in (u0, u1, z0, z1)])]; R = [np.stack([w.at(u, z, d) for z, d in ((z0, d0), (z0, d1), (z1, d1), (z1, d0))], 1) for u in (u0, u1)]; cw._bar(mat, *R, tone)


def turns(w, A, d):
    """How much shorter a line at the depth d is on each side of a corner, for the marks A."""
    t = np.zeros(len(A))
    if w.smooth: return t
    for i in range(1, len(w.s) - 1):
        a, b = w.seg[i - 1], w.seg[i]; t[np.abs(A - w.s[i]) < .01] = max(0., -d*(a[0]*b[1] - a[1]*b[0])/(1 + a@b))
    return t


def rail(w, u0, u1, z, d=-.06, high=1.05, wide=1.9, tone=(.25, .31, .30), foot=.06, line=(.33, .345, .35), down=.09):
    """Glass plates between thin posts with a handrail. z: one height or many (balconies above each other)."""
    z = np.atleast_1d(np.asarray(z, float)); A = w.cut(u0, u1, wide); turn = turns(w, A, d); a, h = [x.ravel() for x in np.meshgrid(np.arange(len(A) - 1), z)]; bars(w, A[a] + .02 + turn[a], A[a + 1] - .02 - turn[a + 1], h + foot, h + high - .05, d - .012, d + .012, 'Glass', tone)
    a, h = [x.ravel() for x in np.meshgrid(np.where(turn > 0, A - turn - .021, A), z)]; sticks(w, np.clip(a, u0 + .021, u1 - .021), .04, h - down, h + high - .012, d - .03, d + .03, 'Frame', line); k = w.cut(u0, u1, wide if w.smooth else 30.); a, h = [x.ravel() for x in np.meshgrid(np.arange(len(k) - 1), z)]; boxes(w, k[a], k[a + 1], h + high - .045, h + high, d - .035, d + .035, 'Frame', line)


def lit(share, cells=SHOP, seed=None):
    """For glass(cell=): this share of the lowest row of panes shows a lit shop, two or three neighbours the same way."""
    r = cw.rng if seed is None else np.random.default_rng(seed); a = cells[r.integers(0, len(cells), 400)]; b = r.random(400)
    return lambda i, j, c: np.where((j == 0) & (b[i//2 % 400] < share), a[i % 400], c)


def poster(w, u0, u1, z0, z1, d, k, frame=.12, tone=BLACK):
    """A large lit picture in a frame, as in the bays of the shops. k: which of the four."""
    boxes(w, u0 - frame, u1 + frame, z0 - frame, z1 + frame, d - .10, d + .06, 'Frame', tone, back=True); lt.panes(flat(w, -(d + .075)), np.array([u0, u1]), [z0], [z1], tone=(1., 1., 1.), tilt=0., bow=0., even=0., cell=lambda i, j, c: c*0 + PICTURE[k % 4])


def name(w, u, z, text, high, d, tone=(.80, .79, .76), mat='Frame', fat=.11, upright=False):
    """An invented name in plain raised letters, its middle at u, its foot at z. upright: it climbs."""
    from letters import GLYPH, DOTS
    wide = sum(GLYPH[c][0] + .10 if c != ' ' else .5 for c in text) - .10; x = -wide/2; n = 0
    for c in text:
        if c == ' ': x += .5; continue
        for line, _ in GLYPH[c][1] + [([(q - .05, 1.18), (q + .05, 1.18)], 0) for q in DOTS.get(c, [])]:
            q = np.asarray(line, float) + [x, 0]; q = (np.stack([-q[:, 1], q[:, 0]], 1) if upright else q)*high; q = q + [u, z]; t = unit(np.gradient(q, axis=0)); a = w.at(q[:, 0] + .02, 0*q[:, 1], 0.) - w.at(q[:, 0] - .02, 0*q[:, 1], 0.); a = unit(a); o = np.stack([a[:, 1], -a[:, 0], 0*a[:, 0]], 1); o = o*np.sign(((w.at(q[:, :1].mean(0), 0., 1.) - w.at(q[:, :1].mean(0), 0., 0.))[0]*o[0]).sum())
            e = a*(-t[:, 1:]) + UP*t[:, :1]; cw.strip(w.at(q[:, 0], q[:, 1], d), e, o, ((-fat*high/2, fat*high/2), (-.03, .05 + .0011*(n % 9))), mat=mat, tone=tone); n += 1
        x += GLYPH[c][0] + .10


def loft(R, mat, tone, size=2.4, caps=False, closed=False, out=None):
    """A skin over rings of points R (stations, corners, 3) with smooth light; the outside lies to the left of the ring's turn seen along the stations or the other way: `closed` rings are turned outwards by themselves,
    open ones look away from the middle of the ring, or to `out`."""
    R = np.asarray(R, float); Q = np.concatenate([R, R[:, :1]], 1) if closed else R; s, k = Q.shape[:2]; du = np.gradient(Q, axis=0); q = np.concatenate([Q[:, -2:-1], Q, Q[:, 1:2]], 1) if closed else np.concatenate([2*Q[:, :1] - Q[:, 1:2], Q, 2*Q[:, -1:] - Q[:, -2:-1]], 1); dv = q[:, 2:] - q[:, :-2]; n = unit(np.cross(du, dv)); mid = Q[:, :-1].mean(1, keepdims=True) if closed else Q.mean(1, keepdims=True)
    if ((n@np.asarray(out, float)).sum() if out is not None else ((Q - mid)*n).sum()) < 0: n = -n
    u = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=2).max(1))]); v = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=1), axis=2).max(0))]); i = (np.arange(s - 1)[:, None]*k + np.arange(k - 1)).ravel(); F = np.concatenate([np.stack([i, i + 1, i + k + 1], 1), np.stack([i, i + k + 1, i + k], 1)]); uv = np.stack(np.broadcast_arrays(u[:, None], v[None]), 2)/size
    lay(mat, Q.reshape(-1, 3), n.reshape(-1, 3), F, uv.reshape(-1, 2), tone)
    if caps:
        for e, o in ((0, 1), (-1, -2)): c = R[e].mean(0); m = unit(c - R[o].mean(0)); p = np.vstack([c, R[e]]); h = len(R[e]); lay(mat, p, np.tile(m, (h + 1, 1)), [[0, 1 + j, 1 + (j + 1) % h] for j in range(h)], np.zeros((h + 1, 2)), tone)


def tube(P, r, mat, tone, n=14, caps=True):
    """A round bar along points; r: one radius or one per point."""
    P = np.asarray(P, float); r = np.broadcast_to(np.asarray(r, float), (len(P),)); t = unit(np.gradient(P, axis=0)); a = np.where(np.abs(t[:, 2:]) > .9, [[1., 0, 0]], [[0, 0, 1.]]); e = unit(np.cross(a, t)); f = np.cross(t, e); w = np.linspace(0, 2*np.pi, n, endpoint=False)
    loft(P[:, None] + r[:, None, None]*(e[:, None]*np.cos(w)[None, :, None] + f[:, None]*np.sin(w)[None, :, None]), mat, tone, caps=caps, closed=True)


def column(x, y, z0, z1, r, mat='Plate', tone=WHITE, n=18): tube([(x, y, z0), (x, y, z1)], r, mat, tone, n)


def lump(x, y, z, r, high, tone=(.060, .100, .040), n=9, m=6):
    """A round shrub or the head of a tree: a lumpy closed skin."""
    from slats import bush; bush(x, y, z, r, high, 'Roof', tone, n, m)


def tree(x, y, z, high=5., r=1.8, tone=(.055, .10, .035), pot=False):
    """A small tree: trunk, some boughs, a head of many lumps."""
    g = cw.rng
    if pot: tube([(x, y, z), (x, y, z + .15), (x, y, z + .9), (x, y, z + .95)], [.45, .62, .82, .80], 'Plate', (.72, .71, .69), 16); z = z + .6
    s = high*.42; q = np.array([(x, y, z - .05), (x + .08*g.normal(), y + .08*g.normal(), z + s*.6), (x + .15*g.normal(), y + .15*g.normal(), z + s + .5)]); tube(q, [.11, .085, .05], 'Roof', (.12, .095, .075), 7)
    for k in range(14): a, h = 2.4*k + g.uniform(-.4, .4), (k + .5)/14; d = r*np.sin(np.pi*(.18 + .74*h))**.8*g.uniform(.45, .85); lump(x + d*np.cos(a), y + d*np.sin(a), z + s*.86 + (high - s)*(.80*h), r*g.uniform(.30, .48), (high - s)*g.uniform(.25, .40), np.array(tone)*g.uniform(.65, 1.4), 7, 5)


def leafy(x, y, z, high=5., r=1.8, tone=(.050, .085, .030), n=520):
    """A tree near the edge of the roof, seen from the street: dark lumps inside, a coat of small closed leaves turned every way outside, so that its outline is ragged."""
    g = cw.rng; tree(x, y, z, high, r*.80, np.asarray(tone)*.55); s = high*.36; b = g.normal(size=(n, 3)); b = unit(b)*(g.uniform(.62, 1.05, (n, 1))); k = 1 + .22*np.sin(3*np.arctan2(b[:, 1], b[:, 0]) + x) + .15*np.sin(5*b[:, 2] + y); C = np.array([x, y, z + s + (high - s)*.5]) + b*k[:, None]*[r, r, (high - s)*.52]
    a = unit(g.normal(size=(n, 3))); c = unit(np.cross(a, g.normal(size=(n, 3)))); h = np.cross(a, c); q = g.uniform(.20, .42, (n, 1)); V = np.stack([C + a*q, C - a*q*.5 + c*q*.45, C - a*q*.5 - c*q*.45, C + h*q*.22], 1); F = np.array([(0, 2, 1), (0, 1, 3), (1, 2, 3), (2, 0, 3)]); W = V[:, F].reshape(-1, 3, 3); m = np.cross(W[:, 1] - W[:, 0], W[:, 2] - W[:, 0]); f = ((W.mean(1) - np.repeat(V.mean(1), 4, 0))*m).sum(1) < 0; W[f] = W[f][:, ::-1]; m[f] = -m[f]
    N = unit(np.repeat(unit(m), 3, 0) + .8*np.repeat(np.repeat(unit(b), 4, 0), 3, 0)); lay('Roof', W.reshape(-1, 3), N, np.arange(len(W)*3).reshape(-1, 3), np.zeros((len(W)*3, 2)), np.repeat(np.clip(np.asarray(tone)*g.uniform(.6, 1.7, (n, 1)), 0, 1), 12, 0))


def slabs(poly, z0, z1, mat, tone, size=2.4): body(poly, z0, z1, mat, tone, size=size)


def lamp(w, u, z, d, size=.13):
    """Small round lights that lie flush in a ceiling."""
    u = np.atleast_1d(u); boxes(w, u - size/2, u + size/2, z - .035, z + .06, d - size/2, d + size/2, 'Glow', (1., .80, .52))
