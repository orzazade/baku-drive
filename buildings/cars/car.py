"""A car from a table of numbers: skins, cuts, lamps, glass, fittings. One metre per unit, nose along -Y, the driver sits on +X."""
import numpy as np
from skin import Skin, Row, smooth, unit, carve, resample, rounded, oval
from shapes import Bag, ribbon, basis_from, I3, inside, centre_in
from wheels import wheel
import atlas


def fitted(axes, box=None):
    """Picture laid over the bounding box of the piece."""
    def f(P, N, q):
        A = P[:, axes] if axes != 'q' else q
        lo, hi = (A.min(0), A.max(0)) if box is None else (np.array(box[0]), np.array(box[1]))
        return (A - lo) / np.maximum(hi - lo, 1e-6)
    return f


class Car:
    front_kinds = None

    def __init__(self, name, **k):
        self.name, self.k = name, k
        self.colour = k.get('colour', 'TintPaint')
        self.bag = Bag(name)
        self.Len, self.W, self.H = k['size']
        self.y0, self.y1 = -self.Len / 2, self.Len / 2
        self.w = self.W / 2 - k.get('flank', .0)
        self.ya, self.yb = k['axles']
        self.R = k['tyre'][0]
        self.arch = k.get('arch', self.R + .045)
        self.paint = k.get('paint', 'paint')
        self.lines, self.regions, self.glass_lines, self.glass_regions = [], [], [], []
        self.prints = {1: [], -1: []}               # writing and bands on the paint, for the left and the right half
        self.top = smooth(k['top'])                 # height of bonnet, belt and boot over y
        self.roof = smooth(k['roof'])
        self.skins()

    # --- the two skins ---------------------------------------------------------------------------------------------
    def skins(self):
        k = self.k
        h = self.Len / 2
        rows = []
        plan = dict(cf=.5, bf=.08, nf=2.6, cr=.42, br=.06, nr=2.8)
        plan.update(k.get('plan', {}))
        waist = k.get('waist', [(-h, -.0), (0, .0), (h, -.0)])
        for r in k['low']:
            z = r['z']
            ys = [-h, self.ya, .0, self.yb, h] if len(z) == 5 else np.linspace(-h, h, len(z))
            wi = r['w'] if isinstance(r['w'], (list, tuple)) else [r['w']] * 3
            w = smooth([(-h + .5, self.w - wi[0]), (0., self.w - wi[1]), (h - .45, self.w - wi[2])], True)
            f, b = r.get('f', 0), r.get('b', 0)
            d = {**plan, **r.get('plan', {})}
            rows.append(Row(-h + f, h - b, w, list(zip(ys, z)), max(.06, d['cf'] - f * d.get('hold', .55)), max(.06, d['cr'] - b * .55), d['nf'], d['nr'], d['bf'], d['br'], r.get('crown', 0), r.get('back')))
        for r in k['deck']:
            w = r['w']
            w = smooth([(y, q) for y, q in w], True) if isinstance(w, list) else w
            dz = r.get('dz', 0)
            z = (lambda y, dz=dz: self.top(y) - dz)
            rows.append(Row(r['y'][0], r['y'][1], w, z, r.get('cf', .3), r.get('cr', .3), r.get('nf', 3), r.get('nr', 3), r.get('bf', .1), r.get('br', .08), r.get('crown', 0), r.get('back')))
        fl = k.get('flare', .010)
        def flare(P):
            out = P.copy()
            for y in (self.ya, self.yb):
                q = np.hypot(P[:, 1] - y, P[:, 2] - self.R) - self.arch
                a = np.clip((P[:, 0] - self.w * .72) / (self.w * .14), 0, 1)
                a = a * a * (3 - 2 * a)
                out[:, 0] += a * fl * np.exp(-(np.maximum(q, 0) / k.get('flare_wide', .045)) ** 2) * np.clip((P[:, 2] - .16) / .12, 0, 1)
            return out
        self.creases = k.get('creases', [])
        def pressed(P):
            for pts, h, up, down in self.creases:
                f = smooth(pts)
                a, b = pts[0][0], pts[-1][0]
                q = P[:, 2] - f(P[:, 1])
                e = np.clip(np.minimum(P[:, 1] - a, b - P[:, 1]) / .28, 0, 1)
                e = e * e * (3 - 2 * e) * np.clip((P[:, 0] / self.w - .6) / .2, 0, 1)
                # A ridge pressed into the sheet, its tip rounded with 6 mm.
                a = np.where(q > 0, q / up, -q / down)
                P[:, 0] += h * e * (np.exp(-(np.sqrt(a * a + .012) - .11)))
            return P
        mods = [flare, pressed] + k.get('mods', [])
        if self.name in ('ModernSaloon','PoliceSaloon','ExecutiveSaloon','SmallSaloon','BudgetSaloon',
                         'Crossover','PoliceCrossover','SmallCrossover','Hatchback','BigOffroader','WhiteTaxi'):
            from detailing import pressing
            mods.append(pressing(self))
        self.low = Skin(rows, k.get('spans', (1.05, self.Len - 2.0, .95)), mods)
        rows = []
        for r in k['cab']:
            w = r['w']
            w = smooth(w, True) if isinstance(w, list) else w
            base, dz = r['z'] if isinstance(r['z'], tuple) else (None, r['z'])
            z = dz if base is None else (lambda y, f=(self.top if base == 'top' else self.roof), dz=dz: f(y) + dz)
            rows.append(Row(r['y'][0], r['y'][1], w, z, r.get('cf', .12), r.get('cr', .12), r.get('nf', 3), r.get('nr', 3), r.get('bf', .14), r.get('br', .08), r.get('crown', 0), r.get('back')))
        self.cab = Skin(rows, k.get('cab_spans', (.9, 2.0, .8)))

    # --- drawing helpers -------------------------------------------------------------------------------------------
    def flank(self, pts, skin=None):
        sk = skin or self.low
        return sk.find(pts, [1, 2], lambda P: P[:, 0] > self.w * .45, self.brow(sk))

    def face(self, pts, skin=None):
        sk = skin or self.low
        return sk.find(pts, [0, 2], lambda P: P[:, 1] < self.ya + .1, self.brow(sk))

    def tail(self, pts, skin=None):
        sk = skin or self.low
        return sk.find(pts, [0, 2], lambda P: P[:, 1] > self.yb - .1, self.brow(sk))

    def brow(self, sk):
        """Up to here the lower skin stands upright; above it lie bonnet, sill of the windows and boot."""
        return self.k.get('brow', .72) if sk is self.low else 1.

    def above(self, pts, skin=None):
        sk = skin or self.low
        return sk.find(pts, [0, 1], over=.5)

    def side(self, y, v, skin=None):
        """Place in the plane of a skin on its flank: how far back, and how far up (0..1)."""
        sk = skin or self.cab
        return self.seek(sk, 1, y, v, sk.L[0] * .55, sk.S - sk.L[2] * .5)

    @staticmethod
    def seek(sk, axis, want, v, lo, hi, falling=False):
        """Along the skin at height v: the place where one coordinate has the wanted value."""
        want, v = np.broadcast_arrays(np.atleast_1d(np.asarray(want, float)), np.atleast_1d(np.asarray(v, float)))
        k = np.clip(v, 0, 1) * (len(sk.gv) - 1)
        j = np.minimum(k.astype(int), len(sk.gv) - 2)
        f = k - j
        ok = (sk.gs >= lo - 1e-9) & (sk.gs <= hi + 1e-9)
        gs = sk.gs[ok]
        out = np.empty(len(want))
        for i in range(len(want)):
            c = sk.grid[ok, j[i], axis] * (1 - f[i]) + sk.grid[ok, j[i] + 1, axis] * f[i]
            out[i] = np.interp(want[i], c[::-1], gs[::-1]) if falling else np.interp(want[i], c, gs)
        for _ in range(3):
            e = 1e-4
            y0, y1 = sk.at(out, v)[:, axis], sk.at(out + e, v)[:, axis]
            d = (y1 - y0) / e
            step = np.where(np.abs(d) > 1e-3, (want - y0) / np.where(np.abs(d) > 1e-3, d, 1), 0)
            out = np.clip(out + np.clip(step, -.01, .01), lo, hi)
        return np.stack([out, v], -1)

    def high(self, z, skin=None):
        """How far up (0..1) the middle of the flank reaches this height."""
        sk = skin or self.cab
        v = np.linspace(0, 1, 400)
        P = sk.at(np.full(400, sk.L[0] + sk.L[1] * .45), v)[:, 2]
        k = np.argmax(P >= z)
        return float(v[k])

    def q(self, pts, bend=False, n=8, skin=None):
        """Drawing to the plane of the skin. f/r: (x, z) of the face or tail, s: (y, z) of the flank, t: (x, y) from above,
        b: y on the upper edge, a: rim of a wheel opening at a height, v: the plane itself."""
        sk = skin or self.low
        out = [None] * len(pts)
        how = dict(f=self.face, r=self.tail, s=self.flank, t=self.above)
        def edge(which, z):
            # On the rim of a wheel opening: 0, 1 before and behind the front wheel, 2, 3 the rear one.
            y = (self.ya, self.yb)[int(which) // 2]
            return y + (-1, 1)[int(which) % 2] * (np.sqrt(self.arch ** 2 - (z - self.R) ** 2) - .004)
        pts = [('s', edge(a, b), b) if k == 'a' else (k, a, b) for k, a, b in pts]
        for kind in 'frstbv':
            j = [i for i, p in enumerate(pts) if p[0] == kind]
            if not j: continue
            ab = np.array([pts[i][1:] for i in j], float)
            if kind in how: r = how[kind](ab, sk)
            elif kind == 'b': r = self.side(ab[:, 0], ab[:, 1], sk)
            else: r = np.stack([np.where(ab[:, 0] >= 0, ab[:, 0], sk.S + ab[:, 0]), ab[:, 1]], -1)
            for i, p in zip(j, r): out[i] = p
        for i, (k, a, b) in enumerate(pts):
            # The middle line of the car is met exactly.
            if k in 'frt' and a == 0: out[i] = (0. if (k == 'f' or k == 't' and b < 0) else sk.S, out[i][1])
        q = np.array(out)
        return self.curve(q, n) if bend else q

    @staticmethod
    def grow(poly, d, k):
        """Outline moved outwards by d metres; k: metres per unit of v."""
        p = np.asarray(poly, float) * [1, k]
        if (p[:, 0] * np.roll(p[:, 1], -1) - p[:, 1] * np.roll(p[:, 0], -1)).sum() < 0: p = p[::-1]
        e = unit(np.roll(p, -1, 0) - p)
        n = np.stack([e[:, 1], -e[:, 0]], -1)
        m = n + np.roll(n, 1, 0)
        m /= np.maximum((m * n).sum(1), .35)[:, None]
        return (p + m * d) / [1, k]

    def curve(self, q, n=8):
        """Gently bent line through points of the plane."""
        q = np.asarray(q, float)
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))])
        t = np.linspace(0, d[-1], (len(q) - 1) * n + 1)
        return np.stack([smooth(list(zip(d, q[:, i])))(t) for i in range(2)], -1)

    def cut(self, kind, q, closed=False):
        self.lines.append((kind, np.clip(np.asarray(q, float), 0, [self.low.S, 1]), closed)); return q

    def cut2(self, kind, q, closed=False):
        self.glass_lines.append((kind, np.clip(np.asarray(q, float), 0, [self.cab.S, 1]), closed)); return q

    def region(self, q, **sp):
        q = tuple(np.clip(np.asarray(q, float).reshape(-1)[:2], .002, [self.low.S - .002, .998]))
        self.regions.append((q, sp))

    def area(self, poly, **sp):
        self.region(centre_in(np.asarray(poly)), **sp)

    def spot(self, skin, q):
        q = np.atleast_2d(q)
        ds, dv, n = skin.frame(q[:, 0], q[:, 1])
        return skin.at(q[:, 0], q[:, 1])[0], n[0], unit(ds[0]), unit(dv[0])

    def skin_uv(self):
        S = self.low.S
        def f(P, N, q):
            u = np.abs(q[:, 0]) / S
            if self.paint == 'faded':
                # Different strips of the weathered sheet, without UV jumps across a panel.
                u = u*.78 + .22*(sum(map(ord,self.name))%17)/16
            return np.stack([u, np.clip(P[:, 2] / 1.3, 0, 1)], -1)
        return f

    def cab_uv(self):
        S = self.cab.S
        def f(P, N, q): return np.stack([np.abs(q[:, 0]) / S, np.clip(P[:, 2] / 1.3, .8, 1)], -1)
        return f

    def roof_uv(self):
        def f(P, N, q): return np.stack([.5 + P[:, 0] / 2.2, .5 + (P[:, 1]) / self.Len / 1.05], -1)
        return f

    # --- cuts every car has ----------------------------------------------------------------------------------------
    def arches(self):
        for y in (self.ya, self.yb)[:self.k.get('arches', 2)]:
            a = np.radians(np.linspace(-32, 212, 180))
            p = np.stack([y - self.arch * np.cos(a), self.R + self.arch * np.sin(a)], -1)
            foot = self.low.at(*self.side(p[:, 0], np.zeros(len(p)), self.low).T)[:, 2]
            p = p[p[:, 1] > foot + .003]
            q = self.flank(p)
            ends = self.side([p[0, 0], p[-1, 0]], [0, 0], self.low)
            q = np.vstack([ends[:1], q, ends[1:]])
            self.cut('arch', q)
            # Points in rings round the opening, so that its pressed edge comes out even.
            for r in (.014, .03, .05, .075):
                p = np.stack([y - (self.arch + r) * np.cos(a), self.R + (self.arch + r) * np.sin(a)], -1)
                f = self.low.at(*self.side(p[:, 0], np.zeros(len(p)), self.low).T)[:, 2]
                p = p[(p[:, 1] > f + .02)]
                self.lines.append(('crease', self.flank(p[::3]), False))
            self.region((q[len(q) // 2] + ends.mean(0)) / 2, tile='gap', drop=True)
            # The house of the wheel.
            R = self.arch + .004
            low = max(-8., np.degrees(np.arcsin(np.clip((float(self.low.rows[0].z(y)) + .045 - self.R) / R, -1, 1))))
            t = np.radians(np.linspace(low, 180 - low, 40))
            x1 = self.w - .035
            deep = np.array([x1, x1 - .06, x1 - .32])
            P = np.stack([np.stack([np.full(40, x), y - R * np.cos(t), self.R + R * np.sin(t)], -1) for x in deep])
            n0 = len(self.bag.items)
            self.bag.grid('under', P, flip=False)
            C = np.vstack([P[-1], [[deep[-1], y, self.R]]])
            i = np.arange(39)
            self.bag.add(C, np.tile([1., 0, 0], (41, 1)), np.stack([i, np.full(39, 40), i + 1], -1), 'under')
            self.bag.mirror(n0)

    def floor(self):
        """Dark underside between the wheels."""
        z = self.k.get('floor', .19)
        a = self.arch - .008
        # A flat bottom from one lower edge to the other, open at the wheels.
        L = self.low
        for lo, hi in ((0., self.side(self.ya - a, 0, L)[0, 0]), (self.side(self.ya + a, 0, L)[0, 0], self.side(self.yb - a, 0, L)[0, 0]),
                       (self.side(self.yb + a, 0, L)[0, 0], L.S)):
            t = np.linspace(lo, hi, 26)
            P = L.at(t, np.zeros(26))
            P[:, 2] += .001
            up = np.stack([P * [f, 1, 1] + [0, 0, .035 * (1 - abs(f))] for f in (1, .8, 0, -.8, -1)])
            self.bag.grid('under', up)
        for y in (self.ya, self.yb):
            # Meet the wheel tubs and the three pans without punching through a low bonnet.
            bottom = float(L.rows[0].z(y))
            self.bag.box('under', (0, y, bottom + .16), (2 * (self.w - .35), 2 * a + .06, .32), .003)
        # Exhaust under the floor, seen as a dark pipe from the pavement.
        self.bag.tube('steel', [(-.28, self.ya + .42, z), (-.28, 0, z - .005), (-.30, self.yb - .42, z)], .026, 8)

    def wheels(self):
        k = self.k
        R, w, rim = k['tyre']
        x = k.get('track', self.w - .012)
        style = k['rims']
        rear = k.get('rear_rims', style)
        xr = k.get('track_rear', x)
        if 'arch_inset' in k:
            # Measure the finished rolled arch at its crown, after sculpting both wings.
            q = self.flank([(y, R+self.arch) for y in (self.ya, self.yb)])
            x, xr = self.low.at(*q.T)[:,0] - k['arch_inset']
        n0 = len(self.bag.items)
        t = sum(map(ord, self.name))
        wheel(self.bag, self.ya, x, R, w, rim, style, .3 + t % 7 * .2, 0)
        wheel(self.bag, self.yb, xr, R, k.get('rear_width', w), rim, rear, 1.0 + t % 5 * .27, 1)
        n1 = len(self.bag.items)
        self.bag.mirror(n0)
        for i in range(n1, len(self.bag.items)):
            # The writing on the tyres of the other side is turned back, or it would read as in a mirror.
            P, N, t, F, p, k = self.bag.items[i]
            if k == 'tyre': self.bag.items[i] = (P, N, np.stack([1 - t[:, 0], t[:, 1]], -1), F, p, k)

    # --- lamps, plates and other fittings --------------------------------------------------------------------------
    def bowl(self, P, r, ahead, tile='reflector', lens=None, n=28):
        """Round reflector looking along `ahead`, its rim at P."""
        self.bag.put(P, basis_from(ahead))
        d = r * .75
        self.bag.turned('chrome', [(r * 1.08, -.012), (r * 1.08, .001), (r, .002), (r * .97, -.004)], n)
        self.bag.turned(tile, [(r * .97, -.004), (r * .86, -d * .35), (r * .62, -d * .75), (r * .34, -d), (0, -d * 1.02)], n)
        self.bag.turned('bulb', [(r * .15, -d), (r * .15, -d * .35), (r * .09, -d * .22), (0, -d * .2)], 10)
        lens = 'fluted' if lens in ('ribbed', 'white') else (lens or 'clear')
        self.bag.turned(lens, [(r * .95, -.006), (r * .8, r * .07), (r * .5, r * .16), (r * .2, r * .2), (0, r * .205)], n, lambda p, m, q: .5 + p[:, :2] / r / 2.05, 2.)
        self.bag.put()

    def projector(self, P, r, ahead):
        self.bag.put(P, basis_from(ahead))
        self.bag.turned('chrome', [(r * 1.35, -.014), (r * 1.35, .0), (r * 1.22, .004), (r * 1.02, -.008)], 28)
        self.bag.turned('reflector', [(r, -.012), (r * .45, -.036), (0, -.039)], 24)
        self.bag.turned('piano',[(r*1.16,-.006),(r*1.16,.001),(r*.82,.001),(r*.75,-.01)],32)
        self.bag.turned('optic',[(r*.735,-.009),(r*.683,.002),(r*.47,.008),(r*.21,.010),(0,.011)],32,crease=1.1)
        self.bag.turned('drl',[(r*1.21,.003),(r*1.14,.003)],32)
        self.bag.turned('bulb', [(r * .18, -.037), (r * .15, -.016), (0, -.014)], 12)
        self.bag.turned('clear', [(r * 1.03, -.010), (r * .92, r * .18), (r * .66, r * .42), (r * .34, r * .56), (0, r * .6)], 28, crease=2.)
        self.bag.turned('housing', [(r * 1.37, -.05), (r * 1.36, -.014)], 28)
        self.bag.put()

    def plate(self, text, y, z, tilt=0., front=True, x=0., holder='trim'):
        name = atlas.reserve('plate ' + text, 512, 116, atlas.plate(text))
        ez = np.array([0, -np.cos(tilt), np.sin(tilt)]) if front else np.array([0, np.cos(tilt), np.sin(tilt)])
        M = basis_from(ez)
        self.bag.put((x, y, z), M)
        import re
        assert re.fullmatch(r'10-(?:[QW][A-Z]|[A-Z][QW])-\d{3}', text), text
        self.bag.box(holder, (0, 0, -.004), (.535, .128, .014), .004)
        p = rounded([(-.26, -.056), (.26, -.056), (.26, .056), (-.26, .056)], .008)
        for dx in (-.237, .237):
            self.bag.box('steel', (dx, .045, .006), (.008, .008, .004), .001)
        self.bag.slab(name, p, .0025, .0008, .06, 'net', z=.0055, fill=.12)
        self.bag.put()

    def handle(self, y, z, long=.20, tile=None, kind='bar'):
        q = self.flank([(y, z)])
        P, N, t, up = self.spot(self.low, q)
        up = np.cross(N, t) if np.cross(N, t)[2] > 0 else -np.cross(N, t)
        n0 = len(self.bag.items)
        M = np.stack([t, up, N], -1)
        tile = tile or self.paint
        if kind == 'bar':
            # Bowl for the fingers, then the grip over it.
            self.bag.put(P, M)
            self.bag.blob('bolster',(0,0,-.006),(.068,.026,.008),(2.1,2.1),(12,6))
            u = np.linspace(-1, 1, 11)
            path = np.stack([u * long / 2, .002 * (1 - u * u), .003 + .030 * (1 - np.abs(u) ** 3.2)], -1)
            prof = np.stack([np.cos(np.linspace(0, 2 * np.pi, 10, endpoint=False)) * .0125, np.sin(np.linspace(0, 2 * np.pi, 10, endpoint=False)) * .0060], -1)
            self.bag.sweep(tile, path, prof, (0, 0, 1), scale=1 - .25 * np.abs(u) ** 3, uv=self.plain_uv, crease=1.2)
            self.bag.blob(tile, (long / 2 + .012, 0, .008), (.017, .0125, .012), (2.6, 2.4), (14, 8), uv=self.plain_uv)
        else:
            # Pressed frame with a flap, as on old cars.
            self.bag.put(P, M)
            self.bag.box(tile, (0, 0, .004), (long, .030, .014), .005)
            self.bag.box('chrome' if tile == 'chrome' else tile, (-.005, .0, .015), (long * .74, .016, .012), .005)
            self.bag.turned('chrome', [(.008, 0), (.008, .014), (0, .015)], 12)
        self.bag.put()
        self.bag.mirror(n0)

    @staticmethod
    def plain_uv(P, N, q):
        """A clean spot of the paint."""
        return np.stack([.5 + P[:, 0] * .02, .86 + P[:, 1] * .02], -1)

    def mirrors(self, y, z, x=None, size=(.094, .046, .060), tile=None, foot=.022, cap=None):
        """Outside mirrors: a rounded shell, the glass in its back, a foot on the door."""
        tile = tile or self.paint
        q = self.flank([(y, z - .06)])
        if x is None: x = self.w - .03
        a, b, c = size
        n0 = len(self.bag.items)
        C = np.array([x + a + foot * .5 - .018, y, z])
        def shell(p):
            p = p.copy()
            k = p[:, 1] > b * .55
            p[k, 1] = b * .55 + (p[k, 1] - b * .55) * .10
            p[:, 2] *= 1 - .20 * np.clip(p[:, 0] / a, -1, 1) ** 2 - .10 * (p[:, 0] / a)
            p[:, 1] += .10 * np.maximum(p[:, 0], 0) + .02
            return p
        self.bag.blob(tile, C, (a, b, c), (3.6, 3.8), (30, 18), warp=shell, uv=self.plain_uv)
        o = oval((0, 0), a * .86, c * .80, 28, 0, 3.4)
        o[:, 1] *= 1 - .16 * (o[:, 0] / a) ** 2 + .08 * o[:, 0] / a
        M = np.stack([(-1, 0, 0), (0, 0, 1), (0, 1, 0)], -1).astype(float)
        self.bag.put(C + [0, b * .60 + .025, 0], M)
        self.bag.slab('mirror', o, .012, .002, .03, 'net', fill=.05)
        self.bag.put()
        anchor = self.low.at(*q.T)[0]
        self.bag.tube('trim', [anchor - [.012,0,.006], (x+.015,y+.012,z-c*.72), C+[0,0,-c*.3]], .018, 8)
        if self.name in ('ModernSaloon','Crossover','PoliceSaloon','PoliceCrossover','ExecutiveSaloon','SportSaloon','SportUtility','GrandTourer'):
            self.bag.tube('white',[C+[a*u,.019-b*(1-u**3.4)**.29,-.002] for u in np.linspace(0,.975,10)],.005,6)
        self.bag.mirror(n0)

    def wipers(self, x=(.10, .62), v=.10, long=.55, rear=False):
        """Two arms with blades, resting at the foot of the windscreen."""
        for x0, s in ((x[1], 1), (-.02, 1)):
            u = np.linspace(0, 1, 9)
            xx = x0 - u * long
            a = self.front_at(np.abs(xx) + 1e-4, v + .030 * u)
            P, N = self.cab.at(*a.T), self.cab.normal(*a.T)
            m = np.where(xx < 0, -1, 1)
            P[:, 0] *= m; N[:, 0] *= m
            self.bag.sweep('rubber', P + N * .006, [(-.004, -.004), (.004, -.004), (.002, .006), (-.002, .006)], N)
            self.bag.sweep('trim', P + N * .015, [(-.005, -.004), (.005, -.004), (.003, .004), (-.003, .004)], N)
            mount = self.front_at(abs(x0+.024),max(.012,v-.067))
            foot = self.cab.at(*mount.T)[0] + self.cab.normal(*mount.T)[0]*.008
            mid = P[4] + N[4] * .022
            self.bag.sweep('trim', np.array([foot, foot * .5 + mid * .5 + N[2] * .022, mid]), [(-.007, -.004), (.007, -.004), (.005, .004), (-.005, .004)], N[:1])
            self.bag.put(foot + [0, 0, -.004]); self.bag.turned('trim', [(.017, -.01), (.016, .012), (.008, .018), (0, .019)], 14); self.bag.put()

    def front_at(self, x, v, skin=None):
        """Places on the windscreen: x across, v up."""
        sk = skin or self.cab
        return self.seek(sk, 0, x, v, 0, sk.L[0])

    def rear_at(self, x, v, skin=None):
        sk = skin or self.cab
        return self.seek(sk, 0, x, v, sk.S - sk.L[2], sk.S, True)

    def pipe(self, x, z, r=.026, y=None, tile='steel'):
        y = self.y1 - .03 if y is None else y
        self.bag.put((x, y, z), basis_from((0, 1, 0)))
        self.bag.turned(tile, [(r, -.22), (r, 0), (r * .88, .001), (r * .86, -.05)], 20)
        self.bag.turned('gap', [(r * .87, -.05), (0, -.05)], 16)
        self.bag.put()

    def aerial(self, y, kind='fin', x=0.):
        z = float(self.roof(y))
        if kind == 'fin':
            def f(p):
                p = p.copy(); k = np.clip(p[:, 2] / .05, 0, 1); p[:, 0] *= 1 - .7 * k; p[:, 1] = p[:, 1] * (1 - .55 * k) + .028 * k; return p
            self.bag.blob(self.paint, (x, y, z), (.026, .075, .052), (2, 2), (18, 12), warp=f, uv=self.plain_uv)
        else:
            self.bag.put((x, y, z)); self.bag.turned('trim', [(.018, -.01), (.017, .008), (.007, .018), (0, .019)], 14); self.bag.put()
            self.bag.tube('trim', [(x, y, z + .012), (x, y + .11, z + .20)], .0028, 6)

    # --- windows ---------------------------------------------------------------------------------------------------
    def windows(self):
        """Glass of the sides, windscreen and rear screen, with recessed seals."""
        g = self.k['glass']
        c = self.cab
        v0, v1 = (self.high(z) for z in g['z'])      # lower and upper edge of the side glass
        self.v0, self.v1 = v0, v1
        side = g['side']
        for i, q in enumerate(side):
            p = np.array(q, float)
            p = self.side(p[:, 0], v0 + (v1 - v0) * p[:, 1])
            r = g.get('round', .03)                      # one for all, one for each corner, or a row of these for each pane
            p = rounded(p, r if np.isscalar(r) or np.isscalar(r[0]) else r[i])
            self.cut2('seal', p, True)
            self.glass_regions.append((tuple(centre_in(p)), dict(tile='sideglass' if i == 0 else g.get('rear_tile','sideglass'), sink=.004, rim='glassrim')))
        # Windscreen.
        def screen(at, x0, x1, va, vb, r):
            q = np.vstack([at(np.linspace(0, x0, 8), va), at(np.linspace(x1, 0, 8), vb)]); q[0, 0] = q[-1, 0] = 0 if at == self.front_at else c.S
            rr = [0] * 7 + [r, r] + [0] * 7
            return rounded(q, rr, closed=False), q
        self.screens = {}
        for key, at, tag in (('front', self.front_at, 'front'), ('rear', self.rear_at, 'back')):
            if key not in g or g[key] is None: continue
            x0, x1, va, vb, r = g[key]
            va, vb = (self.high(z) if z > 1 else z for z in (va, vb))      # given as a height in metres
            line, q = screen(at, x0, x1, va, vb, r)
            self.cut2('seal', line)
            tile = 'screen' if key == 'front' else g.get('rear_tile', 'sideglass')
            self.glass_regions.append((tuple(line.mean(0)), dict(tile=tile, sink=.004, rim='glassrim')))
            self.screens[key] = (x0, x1, va, vb)
            if key == 'front':
                e = at(np.linspace(0, x0 * 1.015, 8), va - .012)
                e[0, 0] = 0
                self.cut2('fine', np.vstack([e, [[e[-1, 0] + .004, 0]]]))
                self.glass_regions.append(((.02, (va - .012) / 2), dict(tile='trim') if self.k.get('cowl_tile', 'trim') == 'trim' else dict(tile=self.paint, uv=self.cab_uv())))

    def ridges(self):
        for pts, h, *_ in self.creases:
            y = np.linspace(pts[0][0] + .02, pts[-1][0] - .02, 60)
            z = smooth(pts)(y)
            # Not across the wheel openings.
            out = np.ones(60, bool)
            for a in (self.ya, self.yb): out &= np.hypot(y - a, z - self.R) > self.arch + .02
            for r in np.split(np.arange(60), np.nonzero(~out)[0]):
                r = r[out[r]]
                if len(r) < 3: continue
                for d in (-.032, -.014, -.004, .004, .014, .032):
                    self.lines.append(('crease', self.flank(np.stack([y[r], z[r] + d], -1)), False))

    def build(self):
        self.arches()
        self.ridges()
        self.windows()
        self.draw()
        S = self.low.S
        for i, side in enumerate((1, -1)):
            carve(self.low, self.lines + self.k.get('only', {}).get(side, []), self.regions, self.bag, side, default=dict(tile=self.paint, uv=self.skin_uv()), prints=self.prints[side])
        self.frame_start = len(self.bag.items)
        for i, side in enumerate((1, -1)):
            carve(self.cab, self.glass_lines, self.glass_regions, self.bag, side, default=dict(tile=self.paint, uv=self.cab_uv()))
        from cabin import interior
        interior(self)
        self.floor()
        self.wheels()
        self.fit()
        # Everything that is painted and has no place of its own on the sheet of paint.
        return self.bag

    def knock(self, raw):
        """Dents, each on one side only: (side, y, z, how deep, half length, half height)."""
        for side, y, z, deep, a, b in self.k.get('dents', []):
            for g in '10':
                self.finer(raw, g, lambda P: (P[:, 0] * side > self.w * .72) & (((P[:, 1] - y) / a) ** 2 + ((P[:, 2] - z) / b) ** 2 < 7), .022)
                P, N = raw['P' + g], raw['N' + g]
                p, q = (P[:, 1] - y) / a, (P[:, 2] - z) / b
                near = P[:, 0] * side > self.w * .72
                h = np.where(near, deep * np.exp(-p * p - q * q), 0)
                n = N + np.stack([0 * h, side * N[:, 0] * h * -2 * p / a, side * N[:, 0] * h * -2 * q / b], 1)
                P[:, 0] -= side * h
                raw['N' + g] = n / np.linalg.norm(n, axis=1, keepdims=True)

    @staticmethod
    def finer(raw, g, where, longest):
        """Halves every edge that is too long and has its middle in the place; both triangles at an edge decide alike, so no cracks."""
        for _ in range(9):
            P, N, T, F, K = (raw[k + g] for k in 'PNTFK')
            E = np.sort(np.concatenate([F[:, [0, 1]], F[:, [1, 2]], F[:, [2, 0]]]), 1)
            e, back = np.unique(E, axis=0, return_inverse=True)
            mid = (P[e[:, 0]] + P[e[:, 1]]) / 2
            cut = where(mid) & (((P[e[:, 0]] - P[e[:, 1]]) ** 2).sum(1) > longest ** 2)
            if not cut.any(): return
            new = np.full(len(e), -1)
            new[cut] = np.arange(cut.sum()) + len(P)
            c = e[cut]
            n = N[c[:, 0]] + N[c[:, 1]]
            raw['P' + g] = np.vstack([P, mid[cut]])
            raw['N' + g] = np.vstack([N, n / np.linalg.norm(n, axis=1, keepdims=True)])
            raw['T' + g] = np.vstack([T, (T[c[:, 0]] + T[c[:, 1]]) / 2])
            raw['K' + g] = np.concatenate([K, K[c[:, 0]]])
            m = new[back.ravel()].reshape(3, -1).T
            hit = (m >= 0).any(1)
            out = []
            for t, h in zip(F[hit].tolist(), m[hit].tolist()):
                k = sum(x >= 0 for x in h)
                if k == 3:
                    out += [[t[0], h[0], h[2]], [t[1], h[1], h[0]], [t[2], h[2], h[1]], h]
                    continue
                # Turn it so that the first edge is cut, and with two cuts the second as well.
                while h[0] < 0 or (k == 2 and h[1] < 0): t, h = t[1:] + t[:1], h[1:] + h[:1]
                if k == 1: out += [[t[0], h[0], t[2]], [h[0], t[1], t[2]]]
                else: out += [[h[0], t[1], h[1]], [t[0], h[0], h[1]], [t[0], h[1], t[2]]]
            raw['F' + g] = np.vstack([F[~hit], np.array(out, F.dtype)])
