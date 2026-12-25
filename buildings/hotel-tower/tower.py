"""The tower: two sails that meet at the north corner, the balconies on their edges, the glass core between them."""
import numpy as np
import curtain as cw, lattice, mason, cladding, shape
from curtain import unit
from parts import P, D, box, hexa, lean, face_a, face_b, rail, ribbon
from shape import F, W, T, K, CORE, S, U0, M, Z0
STONE, METAL, BRONZE, LINE, BLACK, PANEL, LOUVRE = (.275, .226, .166), (.240, .210, .176), (.185, .152, .120), (.030, .032, .034), (.012, .014, .016), (.050, .040, .036), (.076, .078, .070)
FIN, PALE = (.25, .21, .165), (.47, .47, .45)
r_ = lambda: cw.rng
panes = lambda f, A, *a, **k: lattice.panes(f, np.asarray(A, float), *a, **k)
uprights = lambda f, A, *a, **k: lattice.uprights(f, np.asarray(A, float), *a, **k)
ledges = lambda f, A, *a, **k: lattice.ledges(f, np.asarray(A, float), *a, **k)
NONE = lambda a, z: np.zeros(np.shape(a), bool)


def frames(f, A, z0, z1, bar=.76, line=.055, out=.05, tone=LINE, skip=None):
    """The dark lines of a row of panes: uprights at the marks A, below, above, and the bar for the upper pane."""
    A = np.asarray(A, float); uprights(f, A, [z0], [z1], line, out, .05, tone=tone); ledges(f, A, [z0 + .04, z1 - .04] + ([z0 + bar*(z1 - z0)] if bar else []), line*1.3, out + .012, .05, tone=tone, skip=skip)


def runs(row):
    """(letter, first, last + 1) for each run of equal letters."""
    i = 0
    while i < len(row):
        j = i
        while j < len(row) and row[j] == row[i]: j += 1
        yield row[i], i, j; i = j


def wall(w):
    """The outer wall of a wing: bands of stone, piers, windows, open loggias, the broad stone rim along its edge."""
    f, g = face_b(w, .34), face_b(w, 1.62); r = r_()
    for i in range(28):                         # bands, in stones of three windows
        lo, hi = F[i] - .72, F[i] + .20; end = float(W((lo + hi)/2)) - 2.4; s = np.append(np.arange(U0 + (i % 3)*M, end - 1., 3*M), end); s = np.concatenate([[4.95], s]); box(w, s[:-1] + .005, s[1:] - .005, -.0, .50, lo, hi, 'Stone', STONE, .045); box(w, 4.95, end, .02, .52, lo + .01, hi - .01, 'Dark', np.array(STONE)*.35)
    for k, row in enumerate(shape.ROWS[w]):
        i = 26 - k; z0, z1 = F[i] + .20, F[i + 1] - .72; inner = max(float(W(z0)), float(W(z1))) - 3.6; at = lambda j: U0 + M*j
        for c, j0, j1 in runs(row):
            if at(j0) > inner: break
            while at(j1 - 1) > inner + .2: j1 -= 1
            a0, a1 = at(j0), at(j1); A = a0 + M*np.arange(j1 - j0 + 1)
            if c == 'P': box(w, a0, a1, .012, .49, z0 - .1, z1 + .1, 'Stone', np.array(STONE)*(1 + r.normal(0, .035))); continue
            if c == 'D': box(w, a0, a1, .27, .50, z0 - .05, z1 + .05, 'Frame', np.array(PANEL)*(1 + r.normal(0, .1))); continue
            if c == 'X': box(w, a0, a1, .36, .50, z0 - .05, z1 + .05, 'Dark', (.02, .02, .022)); z = np.arange(z0 + .1, z1, .19); box(w, a0, a1, .24, .37, z, z + .035, 'Frame', PANEL); box(w, A[1:-1] - .03, A[1:-1] + .03, .22, .37, z0 - .04, z1 + .04, 'Frame', PANEL); continue
            face, deep = (g, 1.62) if c == 'L' else (f, .34); panes(face, A, [z0], [z1], tone=(.94, .97, 1.) if c == 'G' else (.62, .66, .68), tilt=.0022, bow=.003, even=.07); frames(face, A, z0, z1)
            if c == 'L':                        # floor, ceiling and cheeks of the loggia, its glass rail
                for q0, q1 in ((a0 - .02, a0 + .006), (a1 - .006, a1 + .02)): box(w, q0, q1, .45, 1.7, z0 - .05, z1 + .05, 'Frame', np.array(PANEL)*1.3)
                box(w, a0, a1, .45, 1.7, z0 - .25, z0 + .01, 'Stone', np.array(STONE)*.62); box(w, a0, a1, .45, 1.7, z1 - .02, z1 + .3, 'Stone', np.array(STONE)*.5); s = np.linspace(a0, a1, max(1, round((a1 - a0)/1.65)) + 1); box(w, s[:-1] + .02, s[1:] - .02, .20, .235, z0 + .03, z0 + .92, 'Rail', (.085, .125, .118), .10); box(w, a0 + .004, a1 - .004, .186, .247, z0 + .92, z0 + .965, 'Frame', (.20, .20, .20))
                if r.random() < .5: q = r.uniform(a0 + .4, a1 - .4); box(w, q - .25, q + .25, .75, 1.25, z0, z0 + r.uniform(.45, .8), 'Frame', (.10, .09, .08))          # a chair, a table
    # the two high rows under the roof, all glass; a dark louvred triangle above them
    inner = lambda a, z: W(z) - 3.3 - a
    e = lattice.Face(lambda a, z: P(w, a, .30, z), D(w, b=-1.), inner); A = 5.2 + 1.1*np.arange(20)
    for lo, hi, kind in ((F[27] + .20, F[28] - .12, 'room'), (F[28] + .16, F[29] - .12, 'room'), (F[29] + .16, F[30] - .1, 'bare')):
        panes(e, A, [lo], [hi], kind=kind, tone=(.94, .97, 1.) if kind == 'room' else (.25, .25, .27), tilt=.0018, even=.05); uprights(e, A, [lo], [hi], .06, .05, .06, tone=LINE)
        if kind == 'room': ledges(e, A, [lo + .78*(hi - lo)], .06, .06, .06, tone=LINE)
    for z in (F[28], F[29], F[30]): a = float(W(z)) - 2.6; box(w, 4.95, a, .05, .5, z - .13, z + .17, 'Frame', np.array(METAL)*.9)
    box(w, 4.70, U0, .022, .48, Z0 - .72, F[27] + .19, 'Stone', STONE); box(w, 4.98, 5.10, -.08, .02, Z0 - .4, F[30], 'Frame', PALE)          # pier beside the corner, and the line of light on it
    # solid head
    z = np.linspace(126.2, 133.9, 14); na, nz = shape.out(z); q = np.stack([W(z) - .5*na, z - .5*nz], 1); q = q[q[:, 0] > .25]; low = 9.6; line = [(.0, F[30] + .3), (low, F[30] + .3), *q[q[:, 0] < low], (.0, float(q[-1, 1]) + .15)]
    prism(w, line, -.10, .55, 'Stone', METAL)
    # the rim: an inner and an outer strip, between them small windows, a dark groove, a thin edge that stands out
    z = np.concatenate([np.arange(13.45, 112., .9), np.arange(112., 133.3, .45)]); na, nz = shape.out(z); C = P(w, W(z), 0., z); e_, n_ = -D(w, a=na, z=nz), np.tile(D(w, b=-1.), (len(z), 1))
    strip = lambda d0, d1, b0, b1, step=None, mat='Stone', tone=STONE, keep=slice(None): lattice.band(C[keep], e_[keep], n_[keep], [(d0, b0), (d1, b0), (d1, b1), (d0, b1)], step, .012, mat, tone, .035 if step else 0., 4.4)
    strip(3.0, 4.25, -.62, .15, 2.4); strip(1.0, 2.0, -.62, .15, 2.4); strip(1.02, 4.23, -.575, -.42, None, 'Dark', np.array(STONE)*.3, slice(1, None)); strip(1.02, 1.98, -.5, .12, None, 'Dark', np.array(STONE)*.3, slice(1, None)); strip(3.02, 4.23, -.5, .12, None, 'Dark', np.array(STONE)*.3, slice(1, None)); strip(.55, 1.05, -.62, .02, None, 'Dark', BLACK); strip(-.05, .60, -.62, .19, 3.0, 'Stone', METAL); strip(.0, .58, -.6, .15, None, 'Dark', np.array(METAL)*.3, slice(1, None))
    zc = np.array([F[i] + 1.55 for i in range(27)]); zs = np.concatenate([[13.45], np.sort(np.concatenate([zc - .78, zc + .78])), [133.3]])
    for a, b in zip(zs[::2], zs[1::2]):
        n = max(2, int((b - a)/.6)); q = np.linspace(a, b, n + 1); na, nz = shape.out(q); lattice.band(P(w, W(q), 0., q), -D(w, a=na, z=nz), np.tile(D(w, b=-1.), (n + 1, 1)), [(1.95, -.59), (3.05, -.59), (3.05, .135), (1.95, .135)], None, .012, 'Stone', np.array(STONE)*(1 + r.normal(0, .03)), 0., 4.4)
    for a, b in zip(zs[1:-1:2], zs[2:-1:2]):
        h = lattice.Face(lambda d, z: P(w, W(z) - d*shape.out(z)[0], .22, z - d*shape.out(z)[1]), D(w, b=-1.)); panes(h, [1.98, 3.02], [a - .02], [b + .02], tone=(.94, .97, 1.), tilt=.002); uprights(h, [2.03, 2.97], [a], [b], .07, .042, .05, tone=LINE); ledges(h, [1.98, 3.02], [a + .03, b - .03], .07, .03, .05, tone=LINE)


def prism(w, line, b0, b1, mat, tone):
    """A closed plate with the outline `line` (a, z), from b0 to b1."""
    p = np.asarray(line, float); t = cladding.ears(p); n = len(p); size = 4.4
    if .5*sum(p[i - 1][0]*p[i][1] - p[i][0]*p[i - 1][1] for i in range(n)) < 0: p = p[::-1]; t = cladding.ears(p)
    for b, s in ((b0, -1.), (b1, 1.)): cw.lay(mat, P(w, p[:, 0], b, p[:, 1]), np.tile(D(w, b=s), (n, 1)), t, p/size, tone)
    q = np.roll(p, -1, 0); d = unit(q - p); g = np.stack([d[:, 1], -d[:, 0]], 1); V = np.stack([P(w, p[:, 0], b0, p[:, 1]), P(w, q[:, 0], b0, q[:, 1]), P(w, q[:, 0], b1, q[:, 1]), P(w, p[:, 0], b1, p[:, 1])], 1); L = np.concatenate([[0], np.cumsum(np.linalg.norm(q - p, axis=1))])
    uv = np.stack([np.stack([L[:-1], np.full(n, b0)], 1), np.stack([L[1:], np.full(n, b0)], 1), np.stack([L[1:], np.full(n, b1)], 1), np.stack([L[:-1], np.full(n, b1)], 1)], 1)/size; cw.lay(mat, V.reshape(-1, 3), np.repeat(D(w, a=g[:, 0], z=g[:, 1]), 4, 0), mason.quads(n), uv.reshape(-1, 2), tone)


def body(w):
    """The dark mass behind everything, so that no look goes through."""
    z = np.linspace(13.2, 110., 40); a = np.minimum(W(z), W(np.minimum(z + 3.9, 134.))) - 2.6; prism(w, [(1.7, 13.2), *zip(a, z), (1.7, 110.)], 1.95, T - .45, 'Dark', BLACK)


def head_body():
    for z in np.arange(110., 131., 1.5): h = float(W(z + 1.55)) - 3.2; h = min(h, T - .5) if z < 119. else h; e = 1.2 + .015*(round(z*2/3) % 2); box(0, e, h, e, h, z - .02, z + 1.5, 'Dark', BLACK) if h > 1.6 else None


def slab(poly, *a):
    """The plan of the tower is a mirror image of the map, so an outline drawn against the clock here runs with it there: turn it, or the body is inside out."""
    p = np.asarray(poly, float); q = np.roll(p, -1, 0); cw.slab(p if (p[:, 0]*q[:, 1] - q[:, 0]*p[:, 1]).sum() > 0 else p[::-1], *a)


def corner():
    """The north corner: a bay of dark louvres with a stone ledge at each floor, on both sides at once."""
    p = lambda o, e, i=.1: [(-o, -o), (e, -o), (e, i), (i, i), (i, e), (-o, e)]; X = lambda q: P(0, *np.array(q).T, 0.)[:, :2]
    for i, z in enumerate(F):
        lo, hi = (z - .70, z + .19) if i < 28 else (z - .16, z + .16)
        if i == 30: lo, hi = z - .12, z + .30
        slab(X(p(1.20, 4.93)), lo, hi, 'Stone' if i < 28 else 'Frame', np.array(STONE)*(1 + r_().normal(0, .03)) if i < 28 else METAL, 4.4)
    slab(X(p(.90, 4.78, .07)), Z0 - .3, F[30], 'Dark', (.05, .052, .048))
    for i in range(30):
        lo, hi = F[i] + (.19 if i < 28 else .16), F[i + 1] - (.70 if i < 27 else .16); m = 5; s = np.linspace(-1.0, 4.85, m + 1)
        for w in (0, 1):
            box(w, s[:-1] + .05, s[1:] - .05, -1.00, -.88, lo + .06, hi - .06, 'Frame', LOUVRE, .10); box(w, s[1:] - .05, s[1:] + .05, -1.08, -.88, lo - .02, hi + .02, 'Frame', np.array(LOUVRE)*.45); q = np.arange(lo + .22, hi - .1, .30); a, b = np.meshgrid(q, s[:-1]); box(w, b.ravel() + .06, b.ravel() + (s[1] - s[0]) - .06, -1.035, -.95, a.ravel(), a.ravel() + .05, 'Frame', np.array(LOUVRE)*.78)
            box(w, 4.72, 4.84, -.95, .05, lo - .02, hi + .02, 'Frame', np.array(LOUVRE)*.7)
        box(0, -1.09, -.93, -1.09, -.93, lo - .02, hi + .02, 'Frame', np.array(LOUVRE)*.4)


def ends(w):
    """The edge of a sail, a curved strip as deep as the wing: two ladders of windows, between them balconies that step back with the curve."""
    r = r_(); z = np.concatenate([np.arange(13.45, 112., 1.1), [112.]]); ladders = ((-.14, 1.05, 2.25, 3.05, 1), (T - 3.1, T - 2.35, T - 1.05, T + .16, 0))
    for b0, b1, b2, b3, first in ladders:
        for x0, x1 in ((b0, b1), (b2, b3)): ribbon(w, z, x0, x1, -.06, .85, step=2.6, tone=STONE); ribbon(w, z, x0 + .02, x1 - .02, .0, .83, 'Dark', np.array(STONE)*.3)
        marks = [13.45] + [F[i] + .1 for i in range(1, 26, 2)] + [112.]
        for m in marks: q = np.linspace(max(13.45, m - .55), min(m + .55, 112.), 3); ribbon(w, q, b1 - .05, b2 + .05, -.045, .80, tone=np.array(STONE)*(1 + r.normal(0, .03)))
        h = lattice.Face(lambda b, z: P(w, W(z) - .42, b, z), D(w, a=1.)); Q = np.array([[lo + (hi - lo)*t for t in (0, .28, .5, .78, 1.)] for lo, hi in zip(np.array(marks[:-1]) + .5, np.array(marks[1:]) - .5)])
        panes(h, [b1 - .02, b2 + .02], Q[:, :-1].ravel(), Q[:, 1:].ravel(), tone=(.94, .97, 1.), tilt=.003, even=.06); ledges(h, [b1 - .02, b2 + .02], Q.ravel(), .07, .05, .06, tone=LINE); uprights(h, [b1 + .05, b2 - .05], Q[:, :-1].ravel(), Q[:, 1:].ravel(), .08, .062, .06, tone=LINE)
    b0, b1 = 3.05, T - 3.1
    ZB = F + [130.]
    for i in range(12, 27):                    # balconies above the lower box
        z0, z1 = F[i], F[i + 1]; e0, e1 = float(W(z0)) - .06, float(W(z1)) - .06; g = e1 - 1.35; box(w, g - .5, e0, b0 - .4, b1 + .4, z0 - .42, z0, 'Stone', np.array(STONE)*(1.06 + r.normal(0, .03))); f = face_a(w, g); A = np.linspace(b0, b1, 17); panes(f, A, [z0], [z1 - .42], tone=(.80, .85, .88), tilt=.002, even=.08); frames(f, A, z0, z1 - .42)
        rail(w, e0 - .07, b0, b1, z0)
        for x0, x1, t in ((b0 - .3, b0 + .02, STONE), (b0 + 5.6, b0 + 6.1, FIN), (b0 + 11.2, b0 + 11.7, FIN), (b1 - .02, b1 + .3, STONE)): q = lambda b: [(g - .1, b, z0 - .02), (e0 - .14, b, z0 - .02), (e1 - .10, b, z1 - .40), (g - .1, b, z1 - .40)]; hexa(w, [q(x0)], [q(x1)], 'Stone', np.array(t)*(1 + r.normal(0, .04)))
        if r.random() < .6: q = r.uniform(b0 + .6, b1 - .9); box(w, g + .3, g + .8, q, q + .5, z0, z0 + r.uniform(.4, .8), 'Frame', (.12, .10, .09))
    # above the last ladder: closed edges, sloping glass, the dark triangle, and the hip where the two sails meet
    z = np.linspace(112., 134.55, 40); ribbon(w, z[W(z) > 3.3], -.14, 3.05, -.032, .80, step=2.6, tone=METAL); ribbon(w, z[W(z) > 3.3], -.12, 3.03, .0, .78, 'Dark', np.array(METAL)*.3); y = np.linspace(112., 118.4, 9); ribbon(w, y, T - 3.1, T + .16, -.032, .80, step=2.6, tone=METAL); ribbon(w, y, T - 3.08, T + .14, .0, .78, 'Dark', np.array(METAL)*.3)
    z = np.linspace(117.3, 134.6, 24)
    for lo, hi in zip(z[:-1], z[1:]):
        c = lambda z: (float(W(z)), shape.out(z)); (a0, n0), (a1, n1) = c(lo), c(hi); m0, m1 = [max(a - 3.4, -.0) for a in (a0, a1)]; low = [(a0 + .02, m0, lo), (a0 + .02, a0 + .02, lo), (a1 + .02, a1 + .02, hi), (a1 + .02, m1, hi)]; k = .7; back = [(a0 - k, m0, lo - k), (a0 - k, max(a0 - k, m0), lo - k), (a1 - k, max(a1 - k, m1), hi - k), (a1 - k, m1, hi - k)]; hexa(w, [low], [back], 'Stone', np.array(METAL)*(1 + r.normal(0, .02)))
    s = lattice.Face(lambda b, z: P(w, W(z) - .25, b, z), D(w, a=1., z=.6), lambda b, z: W(z) - 3.2 - b); A = np.linspace(b0 - .1, b1 + .1, 17)
    for lo, hi, kind in ((F[27] + .05, F[28], 'room'), (F[28], F[29], 'room'), (F[29], 131., 'bare')):
        q = np.linspace(lo, hi, 4 if kind == 'room' else 13); panes(s, A, q[:-1], q[1:], kind=kind, tone=(.85, .92, .95) if kind == 'room' else (.22, .20, .20), tilt=.002); uprights(s, A, q[:-1], q[1:], .07, .06, .08, tone=LINE); ledges(s, A, q if lo < F[28] - 1. else q[1:], .08 if kind == 'room' else .16, .07, .08, tone=LINE if kind == 'room' else PANEL)
    for i in (27, 28, 29): e = float(W(F[i])); m = min(b1 + .2, e - 3.2); box(w, e - 1.2, e + .35, b0 - .2, m, F[i] - .22, F[i] + .06, 'Stone', STONE); rail(w, e + .30, b0, m, F[i]) if i < 29 else None


def low_box(w):
    """The upright part under the balconies, twelve storeys: a stone frame, in it three rooms side by side on each floor."""
    r = r_(); e, b0, b1 = 53.35, 2.45, 20.95; zt = F[12] - .42; z = Z0 - .75
    for x0, x1 in ((b0, b0 + .9), (b1 - .9, b1)): box(w, 40., e, x0, x1, z, zt + .37, 'Stone', METAL if x0 == b0 else np.array(METAL)*.96)
    box(w, 46., e - .01, b0 + .8, b1 - .8, zt - .75, zt + .36, 'Stone', np.array(STONE)*1.1); c0, c1 = b0 + .9, b1 - .9; box(w, e - .02, e + .05, b0 - .03, b1 + .03, zt - .76, zt + .39, 'Stone', np.array(STONE)*1.1); [box(w, e - .02, e + .05, x0, x1, z, zt - .70, 'Stone', np.array(STONE)*1.1) for x0, x1 in ((b0 - .03, b0 + .91), (b1 - .91, b1 + .03))]
    g = 51.15; f = face_a(w, g); bays = ((4.55, 9.45), (11.05, 13.85), (15.55, c1))
    for i in range(12):
        z0, z1 = F[i], F[i + 1] - .35 if i < 11 else zt - .7
        box(w, 45., 52.7, c0 - .05, c1 + .05, z0 - .35, z0, 'Stone', np.array(STONE)*.85)
        for x0, x1 in bays: A = np.linspace(x0, x1, 5 if x1 - x0 > 3.5 else 4); panes(f, A, [z0], [z1], tone=(.80, .85, .88), tilt=.002, even=.08); frames(f, A, z0, z1); box(w, g - .02, g + .06, x0 + (A[1] - A[0])*2 - .04, x0 + (A[1] - A[0])*2 + .04, z0, z0 + 2.2, 'Frame', BLACK)
        for x0, x1, t in ((c0 - .02, 4.55, PALE), (9.45, 10.2, PALE), (10.2, 11.05, PANEL), (13.85, 14.7, PALE), (14.7, 15.55, PANEL)): box(w, 50.2, 52.4, x0, x1, z0 - .02, z1 + .02, 'Frame', np.array(t)*(.92 + r.normal(0, .03)))
        if i % 2: box(w, 52.55, e + .45, c0 + .25, c1 - .12, z0 - .50, z0 + .62, 'Stone', np.array(STONE)*(1.1 + r.normal(0, .03))); rail(w, e + .30, c0 + .27, c1 - .14, z0 + .55, .5)
        elif i: rail(w, e - .12, c0 + .02, c1 - .02, z0); box(w, 52.6, e, c0 + .02, c1 - .02, z0 - .24, z0 - .02, 'Stone', np.array(STONE)*1.1)
        if r.random() < .5: q = r.choice([5.6, 7.6, 12., 16.6, 18.]); box(w, 51.6, 52.1, q, q + .5, z0, z0 + r.uniform(.4, .8), 'Frame', (.12, .10, .09))


def inside(w):
    """The wall towards the core: folded bronze sheet, cut by the curve."""
    r = r_(); z = np.linspace(13.2, 117.6, 60); line = [(T - 1., 13.2), *zip(W(z) - .5, z), (T - 1., 117.6)]; prism(w, line, T - .5, T, 'Metal', BRONZE); a = T - .2; A, B, L, H, C, O = [], [], [], [], [], []; y = np.linspace(13.2, 118., 1500); e = W(y) - .75
    joints = lambda a: 13.4 + 26.08*np.arange(5) + 1.3*np.sin(a*.35)
    while a < 53.:
        d = r.choice([.28, .42, .62], p=[.35, .4, .25]); q = y[e > a + d]
        if len(q) > 3:
            cut = [q[0], *[j for j in joints(a) if q[0] + .5 < j < q[-1] - .5], q[-1]]
            for lo, hi in zip(cut[:-1], cut[1:]): A.append(a); B.append(a + d - .05); L.append(lo + .02); H.append(hi - .03); C.append(np.array(BRONZE)*np.clip(r.choice([.80, 1.05, 1.35], p=[.3, .45, .25]) + r.normal(0, .08), .6, 1.6)); O.append(r.choice([.05, .085, .12]))
        a += d + r.choice([.05, .16])
    A, B, L, H, O = map(np.array, (A, B, L, H, O)); box(w, A, B, T - .1, T + O, L, H, 'Metal', np.array(C))


def core():
    """The glass core in the corner between the wings. Its faces lean outwards to the foot, stepped bays fill the corner between them."""
    r = r_(); top = F[21]; k0, k1 = float(K(13.2)), float(K(top)); q = lambda k, z: [(T - .6, T - .6, z), (k, T - .6, z), (k, k, z), (T - .6, k, z)]; c = CORE
    for w in (0, 1): n = lambda z: [(T - .6, T - .6, z), (float(K(z)) - 1.0, T - .6, z), (float(K(z)) - 1.0, c - .8, z), (T - .6, c - .8, z)]; hexa(w, [n(13.2)], [n(top)], 'Dark', BLACK)
    kt = c + .75; box(0, T - .7, kt - .5, T - .7, kt - .5, top - .05, 100.6, 'Dark', BLACK); GOLD = np.array(STONE)*1.12
    for w in (0, 1):
        b0, b1 = T + .1, 29.2; A = np.linspace(b0, b1, 6); glass, win = face_a(w, lambda z: K(z) - .85), face_a(w, lambda z: K(z) - .38)
        piers = ((29.2, 30.15), (33.1, 34.05), (37.0, c))
        for x0, x1 in piers: lean(w, K, -1.1 if x1 < c else -9., 0. if x1 < c else .0, x0, x1, 13.2, top - .3, 'Stone', GOLD*(1 + r.normal(0, .02))) if x1 < c else hexa(w, [[(36.8, x0, 13.2), (float(K(13.2)), x0, 13.2), (float(K(13.2)), x1, 13.2), (36.8, x1, 13.2)]], [[(36.8, x0, top - .3), (float(K(top - .3)), x0, top - .3), (float(K(top - .3)), x1, top - .3), (36.8, x1, top - .3)]], 'Stone', GOLD)
        for i in range(21):
            z0, z1 = F[i] + (.35 if i % 3 else .55), F[i + 1] - .35; panes(glass, A, [z0], [z1], tone=(.72, .78, .82), tilt=.002, even=.08); frames(glass, A, z0, z1, line=.09, out=.09)
            for x0, x1 in ((30.15, 33.1), (34.05, 37.0)):
                n = np.array([x0, x0 + .42*(x1 - x0), x1]) if r.random() < .3 else np.array([x0, x1]); panes(win, n, [z0], [z1], tone=(.94, .97, 1.), tilt=.002, even=.07); frames(win, n, z0, z1, line=.09); big = i % 3 == 0; lean(w, K, -.9, .06 if big else -.12, x0 - .02, x1 + .02, F[i] - .35, F[i] + (.55 if big else .35), 'Stone', GOLD*(1 + r.normal(0, .03)))
            big = i % 3 == 0; lean(w, K, -1.2, -.35 if big else -.62, b0 - .15, b1 + .02, F[i] - .35, F[i] + (.55 if big else .35), 'Stone' if big else 'Metal', np.array(BRONZE)*(1.5 if big else 1.))
        # the glazed box on top: two storeys
        A = np.append(np.arange(b0, kt - .3, 1.12), kt); h = face_a(w, kt)
        for lo, hi in ((top + .55, F[22] + .05), (F[22] + .40, 100.25)): panes(h, A, [lo], [hi], tone=(.90, .95, 1.), tilt=.002); frames(h, A, lo, hi, line=.07)
        # eave with slats under the sky
        o = kt + 1.5; x = np.arange(T + .9, o - .3, 1.5); box(w, kt - .15, o, x, x + .10, 101.02, 101.28, 'Frame', METAL)
    X = lambda k: P(0, *np.array([(T - .3, T - .3), (k, T - .3), (k, k), (T - .3, k)]).T, 0.)[:, :2]
    for lo, hi, k, t in ((top - .35, top + .55, kt + .10, GOLD), (F[22] + .05, F[22] + .40, kt + .08, METAL), (100.25, 101.0, kt + .12, GOLD)): slab(X(k), lo, hi, 'Stone', t, 4.4)
    o = kt + 1.5
    for w in (0, 1): box(w, o, o + .28, T + .2, o + (.28 if w == 0 else 0.), 100.95, 101.38, 'Frame', METAL); box(w, kt - .16, kt - .04, T + .1, kt - (.04 if w == 0 else .16), 101.0, 101.4, 'Frame', METAL); rail(w, kt - .45, T + .1, kt - .47, 101.02)
    # the frame of the lift for the window cleaners on the terrace
    for a, b in ((27., 36.6), (36.6, 27.), (36.6, 36.6)): box(0, a - .07, a + .07, b - .07, b + .07, 101., 104.6, 'Frame', (.45, .44, .42))
    for z in (102.6, 104.5): box(0, 27., 36.7, 36.55, 36.65, z, z + .1, 'Frame', (.45, .44, .42)); box(0, 36.55, 36.65, 27., 36.54, z, z + .1, 'Frame', (.45, .44, .42))
    # the bays
    for j in range(6):
        lo, hi = F[3*j] - .3, F[3*j + 3] - .3; q = float(K(hi)) + .12; s = min(1.25, (q - c)*.55); L = lambda o, x=0.: [(c - .5, q + o), (c + s + o*.41, q + o), (q + o, c + s + o*.41), (q + o, c - .5)]; line = np.array(L(0.)); X = lambda l: P(0, *np.array(l).T, 0.)[:, :2]; slab(X(L(-.30) + [(T, c - .5), (T, T), (c - .5, T)][1:2]), lo - .02, hi - .02, 'Dark', BLACK)
        slab(X(L(.22) + [(c - 1., c - 1.)]), hi - .50, hi, 'Stone', np.array(METAL)*1.05, 4.4)
        for i in range(3):
            z0, z1 = F[3*j + i] + .12, F[3*j + i + 1] - .22 - (.55 if i == 2 else 0)
            for n in range(3):
                a, b = line[n], line[n + 1]; p = P(0, *np.array([(*a, z0), (*b, z0), (*b, z1), (*a, z1)]).T); d = np.linalg.norm(b - a); m = max(1, round(d/1.6)); out = unit(np.cross([*(p[1] - p[0])[:2], 0], [0, 0, 1.])); out = out if out@(D(0, a=1., b=1.)) > 0 else -out; wl = cw.flat_wall(p, out); cw.panes(wl, d/m, z0, z1, tone=(.85, .92, .95), tilt=.002); cw.uprights(wl, d/m, z0, z1, .10, .06, .10, tone=LINE); [cw.ledges(wl, d/m, y, .10, .07, .10, tone=LINE) for y in (z0 + .04, z0 + .27*(z1 - z0), z1 - .04)]
            if i: slab(X(L(.088) + [(c - 1., c - 1.)]), F[3*j + i] - .24, F[3*j + i] + .14, 'Metal', np.array(BRONZE)*1.2)


def mast():
    x, y, _ = P(0, 2.5, 2.5, 0.); mason.turned(x, -y, [(.55, 129.), (.55, 131.9), (.17, 132.0), (.15, 138.2), (.10, 138.3), (.08, 143.), (.02, 145.2), (0, 145.21)], 12, mat='Frame', tone=(.24, .24, .25)); slab([(x - .22, y - .18), (x + .22, y - .18), (x + .22, y + .18), (x - .22, y + .18)], 137.2, 138.0, 'Frame', (.24, .24, .25))


def build():
    corner(); head_body(); core(); mast()
    for w in (0, 1): body(w); wall(w); ends(w); low_box(w); inside(w)


def hull():
    X = lambda l: P(0, *np.array(l, float).T, 0.)[:, :2]
    for w in (0, 1):
        g = lambda l: P(w, *np.array(l, float).T, 0.)[:, :2]; z = [13.5, 40., 58.3, 78., 95., 108., 118.]
        for lo, hi in zip(z[:-1], z[1:]): e = max(float(W(lo)), float(W(hi)), 53.4 if lo < 58 else 0); mason.hull_prism(g([(-1.1, -.15), (e, -.15), (e, T), (-1.1, T)]), lo, hi)
    for lo, hi in ((118., 126.), (126., 131.)): e = float(W(lo)); mason.hull_prism(X([(-1.1, -1.1), (e, -1.1), (e, e), (-1.1, e)]), lo, hi)
    k = float(K(13.5)); m = float(K(60.)); mason.hull_prism(X([(20., 20.), (k, 20.), (k, 39.), (39., k), (20., k)]), 13.5, 60.); mason.hull_prism(X([(20., 20.), (m, 20.), (m, m), (20., m)]), 60., 101.)
