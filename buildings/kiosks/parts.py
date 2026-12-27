"""Bodies all kiosks are made of: frames, shelves, goods, papers, racks, bulbs, awnings, carved leaves.

Metres, up = +Z, the front looks to -Y, zero lies on the pavement in the middle of the front. Built on the street-life kit (shapes.Piece): closed bodies, everything looks outwards."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'street-life'), os.path.join(HERE, '..', 'kit')]
import numpy as np
from math import cos, sin, pi, tau, hypot, atan2, degrees
import shapes
from shapes import lin, turn, rounded, circle, ears
import art

shapes.TILE.update(KioskMetal=1., KioskWood=1., KioskCloth=1., KioskInside=1., KioskStone=1.)
PICTURED = ('KioskGoods', 'KioskGoodsInside', 'KioskSign', 'KioskPoster', 'KioskPrint', 'KioskCanvas')      # one big picture with many parts: a face without a picture of its own takes a plain colour


class Kiosk(shapes.Piece):
    def poly(s, mat, P, uv=None, tint='ffffff', origin=(0, 0), shade=None):
        if uv is None and mat in PICTURED:
            a = art.spot('plain', mat); P = np.asarray(P, float); uv = [(a[0], a[1]), (a[2], a[1]), (a[2], a[3]), (a[0], a[3])][:len(P)] if len(P) <= 4 else [((a[0] + a[2])/2, (a[1] + a[3])/2)]*len(P)
        if uv is None and mat == 'KioskWood': P = np.asarray(P, float); n = np.cross(P[1] - P[0], P[2] - P[0]); uv = s.grained(P, n/np.linalg.norm(n))
        if uv is None and mat in ('KioskLamp', 'Glass'): uv = [(.5, .5)]*len(P)
        super().poly(mat, P, uv, tint, origin, shade)

    def prism(s, mat, *a, **k):
        if mat in PICTURED or mat == 'KioskLamp': r = art.spot('plain', mat) if mat in PICTURED else (0, 0, 1, 1); shapes.PLAIN[mat] = r; k.setdefault('caps_uv', lambda O: np.tile([(r[0] + r[2])/2, (r[1] + r[3])/2], (len(O), 1)))
        super().prism(mat, *a, **k)

    def lathe(s, mat, *a, **k):
        if mat in PICTURED and k.get('uv') is None: k['uv'] = art.spot('plain', mat)
        super().lathe(mat, *a, **k)

    # ---- frames and mouldings
    def bar(s, mat, a, b, w, t, tint):
        """A flat bar between two points (x, y, z), w wide in the plane of the front, t deep."""
        a, b = np.asarray(a, float), np.asarray(b, float); d = b - a; L = np.linalg.norm(d); d = d/L; y = np.array([0, 1., 0]); n = np.cross(y, d); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = d, y, n, a
        if np.linalg.det(M[:3, :3]) < 0: M[:3, 2] = -n
        with s.at(M): s.box(mat, (0, -t/2, -w/2), (L, t/2, w/2), tint)

    def belt(s, mat, profile, x0, y0, x1, y1, tint):
        """A moulding round a rectangle: profile of (out, z) from the lowest inner to the highest inner corner; both ends lie inside another body."""
        c = lambda o, z: [np.array(q) for q in ((x0 - o, y0 - o, z), (x1 + o, y0 - o, z), (x1 + o, y1 + o, z), (x0 - o, y1 + o, z))]
        for (a, za), (b, zb) in zip(profile[:-1], profile[1:]):
            A, B = c(a, za), c(b, zb)
            for i in range(4): j = (i + 1) % 4; s.poly(mat, [A[i], A[j], B[j], B[i]], None, tint)
        s.poly(mat, c(*profile[0])[::-1], None, tint); s.poly(mat, c(*profile[-1]), None, tint)

    def frame(s, mat, x0, z0, x1, z1, y, w, t, tint):
        """A window frame round an opening, w wide, t deep, its front at y."""
        s.box(mat, (x0, y, z0), (x1, y + t, z0 + w), tint); s.box(mat, (x0, y, z1 - w), (x1, y + t, z1), tint)
        for x in (x0, x1 - w): s.box(mat, (x, y + .005, z0 + w*.97), (x + w, y + t - .002, z1 - w*.97), tint)

    def pane(s, x0, z0, x1, z1, y, t=.006):
        s.glass.append(((x0, y, z0), (x1, y + t, z1)))

    glass = None

    def leaf(s, mat, a, b, w, t, tint, side=(0, 1, 0), at=.62):
        """A petal from a to b: w wide, t thick, widest at `at` of its length. 8 triangles."""
        a, b, y = np.asarray(a, float), np.asarray(b, float), np.asarray(side, float); d = b - a; n = np.cross(d, y); n = n/np.linalg.norm(n); m = a + d*at; V = np.array([a, m + n*w/2, m - y*t/2, m - n*w/2, m + y*t/2, b]); mid = V.mean(0); F = [(0, i, i % 4 + 1) for i in range(1, 5)] + [(5, i, i % 4 + 1) for i in range(1, 5)]
        for f in F: q = V[list(f)]; g = np.cross(q[1] - q[0], q[2] - q[0]); q = q if g@(q.mean(0) - mid) > 0 else q[::-1]; s.poly(mat, q, None, tint)

    def palmette(s, mat, x, y, z, h, tint, petals=7, turned=0., t=.035):
        """The cast leaf on the edge of the roof: a fan of petals over two curls."""
        with s.at(z=turned, at=(x, y, z)):
            for i in range(petals):
                k = (i - (petals - 1)/2)/((petals - 1)/2); a = k*1.15; L = h*(1 - .30*abs(k)**1.6); s.leaf(mat, (k*h*.16, -.005*(i % 2), h*.02), (k*h*.16 + sin(a)*L*.62, 0, h*.04 + cos(a)*L*.92), h*.30, t*(1.15 - .3*(i % 2)), tint, at=.70)
            for q in (-1, 1):
                with s.at(x=90, at=(q*h*.33, .5*t, h*.10)): s.lathe(mat, [(0, 0), (h*.13, 0), (h*.13, t), (h*.06, t*1.35), (0, t*1.35)], 7, tint)
            s.box(mat, (-h*.36, -t*.42, -.02), (h*.36, t*.42, h*.10), tint)

    # ---- goods; u = the picture's corners
    def pack(s, x0, x1, y0, y1, z, h, u, mat='KioskGoodsInside', tint='ffffff', side='d8d4cc'):
        """A box of goods with its picture in front, foot and back left out where nobody looks: they lie on the shelf."""
        s.box(mat, (x0, y0, z), (x1, y1, z + h), side, faces={'y': (u, None, tint)})

    def tilted(s, mat, x, y, z, w, h, t, lean, u, tint='ffffff', back='cfc9bd', spin=0.):
        """A flat thing that leans back by `lean` degrees: paper, bag, card; (x, y, z) is the middle of its lower front edge."""
        with s.at(z=spin, x=-lean, at=(x, y, z)): s.box(mat, (-w/2, 0, 0), (w/2, t, h), back, faces={'y': (u, None, tint)})

    def bag(s, mat, x, y, z, w, h, u, t=.05, spin=0., lean=0.):
        """A blown-up bag of crisps: two flat seams and a belly. 16 triangles."""
        with s.at(z=spin, x=-lean, at=(x, y, z)):
            a, b = .12*h, .88*h; X, Z = (-w/2, w/2), (0, a, b, h); C = np.array([0, -t/2, h/2]); D = np.array([0, t/2, h/2]); U = lambda q: (u[0] + (u[2] - u[0])*(q[0] + w/2)/w, u[1] + (u[3] - u[1])*q[2]/h)
            F = [np.array(q) for q in ((-w/2, 0, 0), (w/2, 0, 0), (w/2, 0, h), (-w/2, 0, h))]; I = [np.array(q) for q in ((-w*.36, -t*.42, a), (w*.36, -t*.42, a), (w*.36, -t*.42, b), (-w*.36, -t*.42, b))]; J = [q*[1, -1, 1] for q in I]
            for i in range(4): j = (i + 1) % 4; q = [F[i], F[j], I[j], I[i]]; s.poly(mat, q, [U(v) for v in q]); q = [F[j], F[i], J[i], J[j]]; s.poly(mat, q, [U(v) for v in q], 'c9c6c0')
            s.poly(mat, I, [U(v) for v in I]); s.poly(mat, J[::-1], [U(v) for v in J[::-1]], 'c9c6c0')

    def bottle(s, mat, x, y, z, r, h, u, n=6):
        """A bottle: label picture round the belly, shoulder and cap from the same strip."""
        with s.at(at=(x, y, z)): s.lathe(mat, [(0, 0), (r*.96, 0), (r, h*.62), (r*.36, h*.86), (r*.36, h), (0, h)], n, 'ffffff', sharp=50, uv=u)

    def can(s, mat, x, y, z, r, h, u, n=6):
        with s.at(at=(x, y, z)): s.lathe(mat, [(0, 0), (r, 0), (r, h*.94), (r*.82, h), (0, h)], n, 'ffffff', sharp=40, uv=u)

    def ballon(s, x, y, z, r, tint, mat='KioskGoods', n=8, m=5, squash=1.):
        with s.at(at=(x, y, z)): a = np.linspace(-pi/2, pi/2, m + 1); s.lathe(mat, [(max(r*cos(q), 0) if 0 < i < m else 0, r*sin(q)*squash) for i, q in enumerate(a)], n, tint, sharp=80)

    def shelf_row(s, x0, x1, y0, y1, z, high, kinds, mat='KioskGoodsInside'):
        """One shelf full of goods, a few gaps. kinds: names of parts of the picture (boxes, packs, bags, drinks, tins)."""
        r = s.r; x = x0
        while x < x1 - .03:
            k = kinds[int(r.integers(len(kinds)))]; u = art.pick(k, r); n = int(r.integers(2, 6))
            if r.random() < .07: x += r.uniform(.03, .08); continue
            if k in ('drinks', 'tins'):
                q = .031 if k == 'drinks' else .033; h = min(high*.94, .215 if k == 'drinks' else .125)
                for _ in range(n):
                    if x + 2*q > x1: x = x1; break
                    (s.bottle if k == 'drinks' else s.can)(mat, x + q, y0 + q + .012, z, q, h, u, 6); x += 2*q + .004
                continue
            w, h = {'boxes': (r.uniform(.10, .19), high*r.uniform(.42, .88)), 'packs': (.062, .098), 'bags': (.13, .17), 'books': (.12, .16)}[k]; h = min(h, high*.92)
            for _ in range(n if k == 'packs' else min(n, 2)):
                if x + w > x1: break
                if k == 'bags': s.bag(mat, x + w/2, y0 + .05, z, w, h, u, .05, r.uniform(-6, 6))
                elif k == 'books': s.tilted(mat, x + w/2, y0 + .02, z, w, h, .012, 9, u)
                else:
                    up = 1 + (h*2 < high*.99)
                    for q in range(up): d = r.uniform(0, .012); s.pack(x + d*q, x + w, y0 + d, y1, z + q*h, h - .001, u, mat)
                x += w + r.uniform(.002, .006)
            else: x += r.uniform(.002, .012); continue
            x += w if x + w > x1 else 0

    def papers(s, x0, x1, y, z0, z1, rows, cols, tint='17181a', mat='KioskGoods', lean=14., sag=.0):
        """A wire rack with newspapers and magazines hanging over each other, against a plate whose front is at y."""
        r = s.r; w = (x1 - x0)/cols; h = (z1 - z0)/rows
        for i in range(cols + 1): x = x0 + i*w; s.box('KioskMetal', (x - .004, y - .055, z0 - .02), (x + .004, y - .047, z1 + .02), tint)
        for j in range(rows):
            z = z0 + j*h; s.box('KioskMetal', (x0 - .004, y - .060, z - .006), (x1 + .004, y - .052, z + .002), tint)
            for q in (x0, x1): s.box('KioskMetal', (q - .004, y - .054, z - .006), (q + .004, y + .006, z + .002), tint)
            for i in range(cols):
                if r.random() < .06: continue
                k = 'covers' if r.random() < .45 else 'news'; W, H = (w*.90, min(h*1.22, .30)) if k == 'news' else (w*.80, min(h*1.15, .27)); s.tilted(mat, x0 + (i + .5)*w + r.uniform(-.008, .008), y - .046 + r.uniform(0, .004), z + .002, W, H, .006, 7 + r.uniform(-1.5, 1.5), art.pick(k, r), spin=r.uniform(-1.5, 1.5))

    def bulbs(s, points, r=.028, tint='fff6e2'):
        """A string of bulbs on a cable: one bulb under each point but the first and the last."""
        s.rod('KioskMetal', points, .006, 4, '15161a')
        for x, y, z in points[1:-1]:
            with s.at(at=(x, y, z)): s.lathe('KioskMetal', [(0, -.045), (.012, -.045), (.012, .004), (0, .006)], 6, '15161a'); s.lathe('KioskLamp', [(0, -.045 - 2.1*r), (r*.72, -.045 - 1.75*r), (r, -.045 - 1.1*r), (r*.8, -.045 - .45*r), (.010, -.040), (0, -.040)], 8, tint, sharp=80)

    def awning(s, x0, x1, y0, z0, y1, z1, drop, tint, under, waves=.006, sag=.02, n=14, mat='KioskCloth', edge=None):
        """An awning on two folding arms: cloth from the wall (y0, z0) out to a rail (y1, z1), a hanging edge below. Closed, 6 mm thick."""
        r = s.r; m = 4; X = np.linspace(x0, x1, n + 1); T = np.linspace(0, 1, m + 1); a = r.uniform(0, tau, 3); Q = np.array([[(x, y0 + (y1 - y0)*t, z0 + (z1 - z0)*t - sag*sin(pi*t) + waves*sin(pi*t)*(sin(x*3.1 + a[0]) + .6*sin(x*7.3 + a[1]))) for x in X] for t in T]); D = np.array([0, 0, .006])
        s.grid(mat, Q[::-1], tint); s.grid(mat, Q - D, under)
        E = np.array([[(x, y1 - .003 + .006*sin(x*9 + a[2])*(1 - k), z1 + .004 - (1 - k)*drop) for x in X] for k in (0., .5, 1.)]); O = np.array([0, .008, 0]); s.grid(mat, E, edge or tint); s.grid(mat, (E + O)[:, ::-1], under)
        s.grid(mat, np.array([E[0] + O, E[0]]), under); s.grid(mat, np.array([E[-1], E[-1] + O]), under); s.grid(mat, np.array([Q[0] - D, Q[0]])[:, ::-1], under); s.grid(mat, np.array([Q[-1] - D, Q[-1]]), under)
        for i, q in ((0, -1), (-1, 1)):
            for A, B in ((Q[:-1, i], Q[1:, i]),):
                for a_, b_ in zip(A, B): P = [a_, b_, b_ - D, a_ - D]; s.oriented(mat, P, [(q, 0, 0)]*4, [(0, 0)]*4, [(0, 1, 2), (0, 2, 3)], tint)
            for a_, b_ in zip(E[:-1, i], E[1:, i]): P = [a_, b_, b_ + O, a_ + O]; s.oriented(mat, P, [(q, 0, 0)]*4, [(0, 0)]*4, [(0, 1, 2), (0, 2, 3)], tint)
        s.box('KioskMetal', (x0 - .01, y1 - .012, z1 - .022), (x1 + .01, y1 + .024, z1 + .014), 'd9dad6'); s.box('KioskMetal', (x0 - .015, y0 - .02, z0 - .05), (x1 + .015, y0 + .07, z0 + .035), 'c9cac5')
        for x in (x0 + .35, x1 - .35): k = 1 if x < (x0 + x1)/2 else -1; mid = (x + k*.42, (y0 + y1)/2, (z0 + z1)/2 - .055); s.rod('KioskMetal', [(x, y0 + .02, z0 - .05), mid, (x, y1 + .01, z1 - .02)], .013, 5, 'd4d5d1')
