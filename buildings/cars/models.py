"""The vehicles, each a table of measures and its own drawing of doors, lamps and grille."""
import numpy as np
from car import Car, fitted, oval, rounded, ribbon, basis_from, unit, centre_in, resample
import atlas

A = np.array


class Modern(Car):
    """Saloons, hatchbacks and crossovers with bodies pressed in one piece."""

    def draw(self):
        k = self.k
        L, q = self.low, self.q
        ruv, suv = self.roof_uv(), self.skin_uv()
        # Bonnet, black cowl under the windscreen.
        if 'bonnet' in k:
            vc = k.get('cowl', .98)
            bonnet = q(k['bonnet'], True)
            end = bonnet[-1]
            edge = A([(0, vc), (end[0], vc)])
            bonnet = np.vstack([bonnet[:-1], [(end[0], vc)]])
            self.cut('gap', bonnet)
            cow = np.vstack([edge, [(end[0] * 1.03, 1)]])
            self.cut('gap', cow)
            self.region((.02, (vc + bonnet[0, 1]) / 2), tile='roof', uv=ruv)
            self.region((.02, (1 + vc) / 2), **(dict(tile='trim') if k.get('cowl_tile', 'trim') == 'trim' else dict(tile='roof', uv=ruv)))
        # Doors.
        for line in k['doors']: self.cut('gap', q(line, True))
        # Lamps and grilles.
        for item in k['cuts']:
            kind, pts, sp = item[:3]
            o = item[3] if len(item) > 3 else {}
            if 'oval' in o:
                x, z, a, b = o['oval']
                pts = [('f' if o.get('face', 'f') == 'f' else 'r', *u) for u in oval((x, z), a, b, 40, 0, 2.2)]
            p = q(pts, o.get('bend', False))
            shut = o.get('closed', True)
            if 'round' in o: p = rounded(p, o['round'], shut)
            self.cut(kind, p, shut)
            if sp:
                sp = dict(sp)
                if sp.get('uv') == 'fit': sp['uv'] = fitted('q', (p.min(0), p.max(0)))
                self.region(q([o['at']])[0] if 'at' in o else centre_in(p if shut else np.vstack([p, p[:1]])), **sp)
        for at, sp in k.get('areas', ()): self.region(q([at])[0], **{**sp, 'uv': ruv if sp.get('uv') == 'roof' else sp.get('uv', suv)})
        self.roofline()

    def roofline(self):
        """Black surround of the side glass, door frames, joint of the roof."""
        k, c = self.k, self.cab
        g = k['glass']
        m = float(np.linalg.norm(c.at(c.L[0] + c.L[1] * .5, self.v1) - c.at(c.L[0] + c.L[1] * .5, self.v0)) / (self.v1 - self.v0))
        o = A(g['outline'], float)
        o = self.side(o[:, 0], self.v0 + (self.v1 - self.v0) * o[:, 1])
        mask = rounded(self.grow(o, g.get('mask', .014), m), g.get('mask_round', .04))
        self.cut2('fine', mask, True)
        # The posts between the panes, on both sides of the joint of the doors.
        tile = g.get('post_tile', 'piano')
        look = dict(tile=self.paint, uv=self.cab_uv()) if tile == 'paint' else dict(tile=tile)
        def ends(p):
            q = []
            for (y0, a), (y1, b) in zip(p, p[1:] + p[:1]):
                if (a - .5) * (b - .5) < 0: q.append(y0 + (y1 - y0) * (.5 - a) / (b - a))
            return min(q), max(q)
        cross = [ends(p) for p in g['side'] if min(e[1] for e in p) < .5 < max(e[1] for e in p)]
        cross.sort()
        for (_, a), (b, _) in zip(cross, cross[1:]):
            for y in (a + (b - a) * .3, a + (b - a) * .7): self.glass_regions.append((tuple(self.side(y, (self.v0 + self.v1) / 2)[0]), look))
        if len(cross) < 2: self.glass_regions.append((tuple(self.side(g['post'], (self.v0 + self.v1) / 2)[0] + [.004, 0]), look))
        self.mask = mask
        fr = self.grow(o, g.get('frame', .052), m)
        # The frame runs down into the belt at both ends.
        lo = fr[:, 1].min()
        a, b = fr[np.argmin(fr[:, 0])], fr[np.argmax(fr[:, 0])]
        fr = rounded(np.vstack([[(q[0], 0.)] if q[1] <= lo + 1e-6 else [q] for q in fr]), .05)
        self.cut2('gap', fr, True)
        y = g['split']
        if y is None:
            self.region_cab(self.side(g['post'], fr[:, 1].max() - .012 / m)[0])
        else:
            self.cut2('gap', A([self.side(y, 0)[0], self.side(y - .006, fr[:, 1].max())[0]]))
            self.region_cab(self.side(y - .06, fr[:, 1].max() - .012 / m)[0])
            self.region_cab(self.side(y + .06, fr[:, 1].max() - .012 / m)[0])
        for kind, pts, closed, r in k.get('cab_cuts', ()):
            P = self.q(pts, skin=self.cab)
            self.cut2(kind, rounded(P, r, closed) if r else P, closed)
        # Roof panel.
        r = k['roof_edge']
        line = A([(0, r[0]), (c.L[0] * .93, r[0]), (c.L[0] * 1.02, r[1]), (c.S - c.L[2] * 1.02, r[1]), (c.S - c.L[2] * .93, r[2]), (c.S, r[2])])
        self.cut2(k.get('roof_joint', 'gap'), rounded(line, [0, .08, .08, .08, .08, 0], False))
        self.glass_regions.append(((c.S * .5, .97), dict(tile='roof', uv=self.roof_uv())))

    def region_cab(self, p):
        self.glass_regions.append((tuple(p), dict(tile=self.paint, uv=self.cab_uv())))

    def belt(self, tile='trim', high=.010, wide=.020, dv=-.012, y=None):
        """Rubber or chrome under the side windows."""
        a, b = y or (self.k['glass']['outline'][0][0] - .03, self.k['glass']['outline'][-1][0] + .02)
        t = np.linspace(a, b, 40)
        n0 = len(self.bag.items)
        ribbon(self.bag, self.cab, self.side(t, self.v0 + dv), tile, wide, high)
        self.bag.mirror(n0)

    def slats(self, y0, z0, z1, x1, n, tile='trim', depth=.03, thick=.007, bow=0., skin=True):
        """Bars across an opening in the nose, following its bend."""
        for z in np.linspace(z0, z1, n):
            x = np.linspace(-x1, x1, 21)
            q = self.face(np.stack([np.abs(x) + 1e-4, np.full(21, z)], -1))
            P, N = self.low.at(q[:, 0], q[:, 1]), self.low.normal(q[:, 0], q[:, 1])
            P[:, 0] = x; N[x < 0, 0] *= -1
            up = np.tile([0, 0, 1.], (21, 1))
            self.bag.sweep(tile, P - N * .5 * depth, [(-depth / 2, -thick / 2), (depth / 2, -thick / 2 * .5), (depth / 2, thick / 2 * .5), (-depth / 2, thick / 2)], up)

    def sill(self, z, tile='trim'):
        """Dark ledge under the doors."""
        a = self.arch + .012
        self.strip([('s', self.ya + a, z), ('s', 0, z - .003), ('s', self.yb - a, z)], tile, .05, .006)

    def strip(self, pts, tile, wide, high, bend=True, both=True, **k):
        n0 = len(self.bag.items)
        if tile == 'TINT': tile, k = self.paint, {**k, 'uv': self.skin_flat}
        ribbon(self.bag, self.low, self.q(pts, bend), tile, wide, high, **k)
        if both: self.bag.mirror(n0)

    def bumper(self, z, high, deep, tile='chrome', front=True, back=.25, inlay=None, out=.045, ends=None, posts=None, drop=0.):
        """A separate bar round the nose or tail. back: how far it runs along the flank, out: gap to the body."""
        L = self.low
        yy = self.y0 + back if front else self.y1 - back
        q = self.flank([(yy, z)])[0]
        t = np.linspace(0 if front else L.S, q[0], 400)
        v = np.full(400, self.high(z, L))
        P = L.at(t, v); N = L.normal(t, v); N[:, 2] = 0; N = unit(N)
        P = P + N * (out + deep / 2); P[:, 2] = z
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        k = resample(P, .035, False, .2)
        full = np.vstack([k[::-1] * [-1, 1, 1], k[1:]])
        if not front: full = full[::-1]
        h, w = high / 2, deep / 2
        r = min(h, w) * .5
        prof = [(-w, -h + r), (-w + r * .3, -h + r * .3), (-w + r, -h), (w - r, -h), (w - r * .3, -h + r * .3), (w, -h + r), (w, h - r), (w - r * .3, h - r * .3), (w - r, h), (-w + r, h), (-w + r * .3, h - r * .3), (-w, h - r)]
        self.bag.sweep(tile, full, prof, (0, 0, 1), uv=self.skin_flat if tile == self.paint else None)
        if inlay:
            m = full + 0
            c = np.cross(np.gradient(full, axis=0), [0, 0, 1.]); c = unit(c) * (1 if front else 1)
            sgn = np.sign((c[len(c) // 2] * [0, -1 if front else 1, 0]).sum())
            self.bag.sweep(inlay, m + c * sgn * w, [(-.010, -h * .42), (.010, -h * .42), (.010, h * .42), (-.010, h * .42)], (0, 0, 1))
        if ends:
            n0 = len(self.bag.items)
            j = max(2, int(.13 / .035))
            self.bag.sweep(ends, k[-j - 1:] + [0, 0, 0], [(a * 1.18, b * 1.12) for a, b in prof], (0, 0, 1))
            self.bag.mirror(n0)
        if posts:
            n0 = len(self.bag.items)
            i = np.argmin(np.abs(k[:, 0] - posts))
            self.bag.box('trim', k[i] + [0, 0, -.005], (.05, deep + .035, high * 1.35), .012)
            self.bag.mirror(n0)

    @staticmethod
    def skin_flat(P, N, q):
        return np.stack([np.clip(.3 + P[:, 0] * .1, 0, 1), np.clip(P[:, 2] / 1.3, 0, 1)], -1)

    def uprights(self, z0, z1, xs, tile='chrome', thick=.006, depth=.012, inn=.006):
        for x in xs:
            z = np.linspace(z0, z1, 6)
            q = self.face(np.stack([np.full(6, abs(x) + 1e-4), z], -1))
            P, N = self.low.at(*q.T), self.low.normal(*q.T)
            P[:, 0] = x
            self.bag.sweep(tile, P - N * inn, [(-thick / 2, -depth), (thick / 2, -depth), (thick / 2, 0), (-thick / 2, 0)], N)

    def drip(self, tile='chrome', dv=.030, wide=.012, high=.010, y=None):
        """Rain gutter above the side windows."""
        o = self.k['glass']['outline']
        a, b = y or (min(p[0] for p in o if p[1] > .9) + .06, max(p[0] for p in o if p[1] > .9) + .14)
        t = np.linspace(a, b, 40)
        n0 = len(self.bag.items)
        ribbon(self.bag, self.cab, self.side(t, self.v1 + dv), tile, wide, high)
        self.bag.mirror(n0)

    def rails(self, y0, y1, x, lift=.045, tile='satin', r=.013):
        """Roof bars on short feet."""
        n0 = len(self.bag.items)
        y = np.linspace(y0, y1, 24)
        q = self.above(np.stack([np.full(24, x), y], -1), self.cab)
        P = self.cab.at(*q.T)
        e = np.clip(np.minimum(np.arange(24), 23 - np.arange(24)) / 3, 0, 1) ** .5
        P[:, 2] += lift * e - .004
        self.bag.tube(tile, P, r, 8, (1, 0, 0))
        for j in (8, 16):
            self.bag.box(tile, P[j] - [0, 0, lift / 2], (.022, .07, lift), .006)
        self.bag.mirror(n0)

    def flaps(self, tile='rubber'):
        n0 = len(self.bag.items)
        for y in (self.ya, self.yb):
            self.bag.box(tile, (self.w - .11, y + self.arch + .012, self.R * .80), (.20, .008, .22), .003)
        self.bag.mirror(n0)

    def on(self, k, a, b):
        """Point, outward direction of the lower skin at a drawing point."""
        P, N, _, _ = self.spot(self.low, self.q([(k, a, b)]))
        return P, N

    def fit(self):
        k = self.k
        for f in k['fit']: f(self)


def shape(size, axles, cowl, head, back, base, belt, rail, top, roof, sill=.18, nose=None, tail=None, tuck=None, flank=(.008, .004),
          under=(.19, .24), screen=(.13, .17), rear=(.20, .10), roof_in=(.050, .125), edge=(.035, .04), plan=None, bonnet=(.035, .03),
          fr=(0, .02, .16, .41, .65, .79, .90, .96, 1), fm=(0, .014, .10, .31, .51, .69, .84, .945, 1), fb=(0, .03, .16, .34, .5, .66, .80, .92, 1),
          barrel=.012, lead=None, last=None, **more):
    """Rows of the two skins from the chief measures.

    cowl: foot of the windscreen in the middle, head: its upper edge, back: upper edge of the rear screen, base: its foot (all y);
    belt, rail: half width of the glass house at its foot and under the roof; top, roof: heights over y.
    nose, tail, tuck: how far every row lies in from the front, the rear and the widest place."""
    from skin import smooth
    L, W, H = size
    h = L / 2
    T, R = smooth(top), smooth(roof)
    nose = nose or [.14, .04, .008, 0, .015, .045, .085, .12, .16]
    tail = tail or [.16, .05, .01, 0, .012, .03, .04, .055, .075]
    tuck = tuck or [.14, .05, .03, .012, .0, .004, .012, .020, .035]
    ya, yb = axles
    zf, zr = float(T(-h)) + edge[0] if lead is None else lead, float(T(h)) - .01 if last is None else last
    low = []
    for i in range(9):
        b = [float(T(y)) - .05 for y in (ya, 0, yb)]
        z = [under[0] + (zf - under[0]) * fr[i]] + [sill + .012 * (y != 0) * (i < 3) + (q - sill) * fm[i] for y, q in zip((ya, 0, yb), b)] + [under[1] + (zr - under[1]) * fb[i]]
        low.append(dict(z=z, w=[tuck[i] + flank[0] * (i > 1), tuck[i], tuck[i] + flank[1] * (i > 1)], f=nose[i], b=tail[i]))
    w0 = W / 2 - tuck[-1]
    p = dict(cf=.5, bf=.08, nf=2.6, cr=.42, br=.06, nr=2.8)
    p.update(plan or {})
    y0, y1 = -h + nose[-1] + .06, h - tail[-1] - .025
    a0, a1 = -h + p['cf'] + p['bf'] + .07, h - p['cr'] - p['br'] - .04
    corner = cowl - .01 + sum(screen), base - .02 - sum(rear)
    deck = []
    for t, dz, cr in ((0, .022, .75), (.14, .006, 1), (.46, 0, .9), (.78, 0, .65), (1, .006, .3)):
        yf, yr = y0 + (cowl - y0) * t, y1 + (base - y1) * t
        cf, cb = a0 + (corner[0] - a0) * t - yf, a1 + (corner[1] - a1) * t
        cb = yr - cb
        bf, bb = p['bf'] + (screen[1] - p['bf']) * t, p['br'] + (rear[1] - p['br']) * t
        deck.append(dict(y=(yf, yr), w=w0 - edge[1] * .3 + (belt - .013 - w0 + edge[1] * .3) * t ** .7, dz=dz, cf=max(cf - bf, .04), bf=bf, cr=max(cb - bb, .04), br=bb,
                         nf=p['nf'] + (3 - p['nf']) * t, nr=p['nr'] + (3 - p['nr']) * t, crown=bonnet[0] * cr, back=bonnet[1] * cr))
    zb, zh = float(T(cowl)) - .05, float(R(head))
    zd, zk = float(T(base)) - .05, float(R(back))
    cab = []
    zz = zh - roof_in[0]
    for t in (0, .2, .55, .86):
        z = ('top', -.05) if t == 0 else (zb + zd) / 2 + (zz - (zb + zd) / 2) * t
        u, v = t * (zz - zb) / (zh - zb), t * (zz - zd) / (zk - zd)
        k = 1 - .35 * t
        cab.append(dict(y=(cowl - .02 + (head - cowl) * u, base + .02 + (back - base) * v), w=belt + (rail - belt) * t + barrel * np.sin(t * 3.14),
                        z=z, cf=screen[0] * k, bf=screen[1] * k, cr=rear[0] * k, br=rear[1] * k))
    q = head, back
    m = (head + back) / 2
    cab += [dict(y=q, w=rail - roof_in[0], z=('roof', -.022), cf=screen[0] * .75, bf=screen[1] * .62, cr=rear[0] * .6, br=rear[1] * .5),
            dict(y=(head + .13, back - .13), w=rail - roof_in[1], z=('roof', -.002), cf=.12, bf=screen[1] * .45, cr=.12, br=.03),
            dict(y=(head + (m - head) * .55, back - (back - m) * .55), w=(rail - roof_in[1]) * .66, z=('roof', 0), cf=.1, bf=.04, cr=.1, br=.02),
            dict(y=(m - .06, m + .06), w=.004, z=('roof', 0), cf=.03, bf=0, cr=.03, br=0)]
    return dict(size=size, axles=axles, top=top, roof=roof, low=low, deck=deck, cab=cab, plan=p, house=dict(corner=corner, cowl=cowl, head=head, back=back, base=base, belt=belt, rail=rail), **more)


def doors(a, b, c, sill, R, yb, lean=.0, top_c=None, bz=None):
    """Front and rear door: a front edge, b joint, c rear edge at the belt; the rear door goes round the wheel arch."""
    r = R + .055
    q = np.radians(np.linspace(180 + np.degrees(np.arcsin(np.clip((R - sill) / r, -1, 1))), 138, 6))
    arc = [('s', yb + r * np.cos(t), R + r * np.sin(t)) for t in q][::-1]
    e = arc[0]
    up = c if top_c is None else top_c
    return [[('b', a, 1), ('s', a - .008, .78), ('s', a - .012, .5), ('s', a, .32), ('s', a + .045, sill)],
            [('b', b, 1), ('s', b + .006, .75), ('s', b + .015, .45), ('s', b + .02, sill)],
            [('b', up, 1), ('s', up - .012, .84), ('s', (up + e[1]) / 2 + .01, (.84 + e[2]) / 2 - .015)] + arc,
            [('s', a + .045, sill), ('s', b, sill - .003), ('s', arc[-1][1], sill)]]


def lens(tile, sink=0., **k): return dict(tile=tile, sink=sink, uv='fit', **k)
def deep(tile, sink): return dict(tile=tile, sink=sink, uv='fit')




# --- fittings ---------------------------------------------------------------------------------------------------------
def fittings(plate, zf, zr, handles=(), mirror=None, lamps=(), slats=(), chrome=(), pipes=(), sill=None, belt='trim', aerial=None, rear_tilt=.1,
             front_tilt=.05, yf=None, yr=None, handle='bar', handle_tile=None, wipers=True, extra=(), bars=()):
    def f(c):
        if sill: c.sill(sill)
        n0 = len(c.bag.items)
        for kind, face, a, b, r, inn, look in lamps:
            P, N = c.on(face, a, b)
            P = P - N * inn
            d = unit(A(look, float))
            if kind == 'projector': c.projector(P, r, d)
            elif kind == 'glass': c.bowl(P, r, d, lens='ribbed', bulb=False)
            elif kind == 'fog': c.bowl(P, r, d, lens='white', bulb=False)
            else: c.bowl(P, r, d)
        c.bag.mirror(n0)
        for pts, tile, wide, high, inn in bars: c.strip(pts, tile, wide, high, lift=-inn)
        for s in slats: c.slats(0, *s)
        for pts, tile, wide, high in chrome: c.strip(pts, tile, wide, high, bend=len(pts) < 9)
        if zf: c.plate(plate, float(c.on('f', .001, zf)[0][1]) - .012 if yf is None else c.y0 - yf, zf, front_tilt)
        if zr: c.plate(plate, float(c.on('r', .001, zr)[0][1]) + .012 if yr is None else c.y1 + yr, zr, rear_tilt, False)
        for y, z in handles: c.handle(y, z, kind=handle, tile=handle_tile)
        if mirror: c.mirrors(*mirror[:2], **(mirror[2] if len(mirror) > 2 else {}))
        if belt: c.belt(belt)
        if wipers: c.wipers()
        for x, z, r, *t in pipes: c.pipe(x, z, r, tile=t[0] if t else 'steel')
        if aerial: c.aerial(aerial)
        for e in extra: e(c)
    return f


# --- the vehicles -----------------------------------------------------------------------------------------------------
def budget_saloon():
    k = shape((4.40, 1.70, 1.47), (-1.345, 1.225), -1.06, -.36, 1.02, 1.68, .735, .59,
              [(-2.2, .715), (-2.02, .772), (-1.7, .852), (-1.3, .915), (-.95, .955), (-.5, .952), (0, .955), (.9, .985), (1.4, 1.02), (1.75, 1.042), (2.05, 1.038), (2.2, 1.01)],
              [(-.5, 1.375), (-.1, 1.437), (.3, 1.466), (.7, 1.46), (1.05, 1.42), (1.35, 1.35)])
    k.update(
        tyre=(.305, .185, .203), rims='trimmed', arch=.350, roof_edge=(.70, .66, .70),
        creases=[([(-1.75, .80), (-.8, .815), (.4, .835), (1.3, .875), (2.05, .915)], .010, .05, .030)],
        glass=dict(z=(.985, 1.325), side=[[(-.66, 0), (-.13, 1), (.255, 1), (.275, 0)], [(.375, 0), (.355, 1), (.86, 1), (1.13, .22), (1.10, 0)]],
                   outline=[(-.66, 0), (-.13, 1), (.86, 1), (1.13, .22), (1.10, 0)], post=.31, split=.318, open=[(-.70, -.15, .85, 1.12)],
                   front=(.672, .545, .085, .615, .05), rear=(.61, .51, .15, .61, .06)),
        papers=[(.50, 1.0, .10, .06, (214, 214, 206)), (-.52, 1.33, .07, .05, (190, 60, 60))],
        bonnet=[('t', 0, -2.02), ('t', .3, -1.99), ('t', .56, -1.86), ('t', .70, -1.62), ('t', .735, -1.3), ('t', .74, -1.0), ('b', -.86, .98)],
        doors=doors(-.705, .325, 1.20, .245, .35, 1.225),
        cuts=[
            ('lamp', [('f', .37, .655), ('f', .41, .60), ('f', .60, .605), ('s', -1.96, .665), ('s', -1.90, .765), ('f', .64, .735), ('f', .50, .705)], deep('housing', .055), dict(round=.018)),
            ('fine', [('s', -1.955, .675), ('s', -1.80, .735), ('s', -1.67, .795), ('s', -1.80, .79), ('s', -1.895, .77)], lens('white'), dict(round=.012)),
            ('lamp', [('f', 0, .60), ('f', .30, .60), ('f', .345, .625), ('f', .345, .675), ('f', .20, .695), ('f', 0, .70)], deep('honeycomb', .045), dict(closed=False, round=.012)),
            ('lamp', [('f', 0, .24), ('f', .42, .24), ('f', .48, .28), ('f', .44, .385), ('f', 0, .395)], deep('honeycomb', .05), dict(closed=False, round=.02)),
            ('lamp', [('f', .56, .285), ('f', .69, .30), ('f', .71, .37), ('f', .58, .385)], deep('trim', .03), dict(round=.02)),
            ('lamp', [('r', .56, .79), ('s', 2.05, .775), ('s', 1.90, .86), ('s', 1.80, .945), ('s', 1.95, .955), ('r', .575, .95)], lens('tail'), dict(round=.02)),
            ('lamp', [('r', .33, .80), ('r', .53, .79), ('r', .54, .945), ('r', .36, .925)], lens('red'), dict(round=.018)),
            ('gap', [('s', -1.70, .775), ('s', -1.665, .66), ('s', -1.63, .53)], None, dict(closed=False)),
            ('gap', [('s', 1.53, .53), ('s', 1.75, .60), ('s', 1.97, .655), ('r', .62, .675), ('r', .545, .675)], None, dict(closed=False, round=.05)),
            ('gap', [('r', 0, .60), ('r', .50, .60), ('r', .545, .675), ('r', .552, .95), ('t', .62, 2.00), ('t', .645, 1.80), ('t', .655, 1.66), ('b', 1.40, 1)], None, dict(closed=False, round=.05)),
            ('fine', [('s', 1.60, .80), ('s', 1.75, .80), ('s', 1.75, .93), ('s', 1.60, .93)], None, dict(round=.03)),
        ],
        areas=[(('t', 0, 1.85), dict(tile='roof', uv='roof'))],
        fit=[fittings('10-QB-318', .475, .80, [(.17, .815), (1.02, .845)], (-.60, .985), sill=.235, aerial=.86,
                      lamps=[('projector', 'f', .60, .665, .036, .03, (.12, -1, .02)), ('bowl', 'f', .485, .650, .037, .03, (.12, -1, .02)), ('fog', 'f', .635, .335, .036, .01, (.1, -1, 0))],
                      slats=[(.615, .66, .33, 3, 'trim', .03, .008), (.255, .37, .44, 5, 'trim', .03, .010)],
                      chrome=[([('f', 0, .688), ('f', .2, .686), ('f', .345, .678)], 'chrome', .012, .006)], pipes=[(-.48, .235, .024)])])
    return k


def small_saloon():
    """Saloon of the years after 2010: high belt, a wedge from lamp to lamp, a wide lower mouth."""
    k = shape((4.38, 1.72, 1.46), (-1.35, 1.24), -1.17, -.33, 1.03, 1.74, .735, .575,
              [(-2.19, .775), (-2.0, .835), (-1.75, .885), (-1.4, .938), (-1.1, .985), (-.6, .985), (0, .995), (.8, 1.03), (1.4, 1.07), (1.8, 1.092), (2.05, 1.10), (2.19, 1.085)],
              [(-.45, 1.375), (-.1, 1.432), (.3, 1.457), (.7, 1.448), (1.05, 1.41), (1.4, 1.33)],
              nose=[.13, .05, .02, 0, .008, .022, .05, .09, .135], tail=[.17, .07, .02, 0, .012, .035, .05, .062, .075],
              tuck=[.14, .045, .025, .010, .004, .010, .0, .012, .034], plan=dict(cf=.56, bf=.10, nf=2.7, cr=.40, br=.07, nr=2.9), bonnet=(.045, .03))
    k.update(
        tyre=(.312, .195, .218), rims='turbine', arch=.355, roof_edge=(.70, .66, .70),
        creases=[([(-1.70, .845), (-.8, .835), (.3, .865), (1.2, .915), (2.0, .965)], .015, .05, .038), ([(-.95, .40), (0, .37), (.86, .43)], .012, .10, .035)],
        glass=dict(z=(1.03, 1.325), side=[[(-.64, 0), (-.08, 1), (.265, 1), (.285, 0)], [(.375, 0), (.355, 1), (.80, 1), (1.16, .30), (1.15, .08), (1.02, 0)]],
                   outline=[(-.64, 0), (-.08, 1), (.80, 1), (1.16, .30), (1.15, .08), (1.02, 0)], post=.32, split=.325, open=[(-.66, -.10, .82, 1.12)],
                   front=(.675, .525, .07, .615, .05), rear=(.60, .49, .13, .61, .06), band=True),
        papers=[(.48, 1.05, .11, .06, (214, 214, 206)), (-.50, 1.33, .06, .05, (60, 90, 170))],
        bonnet=[('t', 0, -2.05), ('t', .30, -2.02), ('t', .53, -1.92), ('t', .68, -1.72), ('t', .735, -1.4), ('t', .74, -1.1), ('b', -.93, .98)],
        doors=doors(-.72, .335, 1.23, .25, .355, 1.24),
        cuts=[
            ('lamp', [('f', .40, .665), ('f', .50, .628), ('f', .66, .66), ('s', -1.88, .715), ('s', -1.70, .80), ('s', -1.56, .868), ('s', -1.72, .85), ('s', -1.88, .815), ('f', .60, .765), ('f', .46, .71)], deep('housing', .040), dict(round=.012)),
            ('lamp', [('f', 0, .625), ('f', .32, .632), ('f', .395, .675), ('f', .36, .728), ('f', 0, .742)], deep('honeycomb', .045), dict(closed=False, round=.014)),
            ('lamp', [('f', 0, .245), ('f', .36, .245), ('f', .50, .29), ('f', .40, .425), ('f', 0, .435)], deep('honeycomb', .05), dict(closed=False, round=.03)),
            ('lamp', [('f', .555, .30), ('f', .70, .335), ('f', .745, .455), ('f', .60, .40)], deep('trim', .035), dict(round=.018)),
            ('lamp', [('r', .575, .855), ('s', 2.03, .83), ('s', 1.86, .90), ('s', 1.66, .985), ('s', 1.85, 1.005), ('r', .575, 1.005)], lens('tail'), dict(round=.018)),
            ('lamp', [('r', .30, .905), ('r', .545, .855), ('r', .545, 1.0), ('r', .36, .985)], lens('redled'), dict(round=.018)),
            ('gap', [('s', -1.72, .79), ('s', -1.70, .70), ('s', -1.685, .60)], None, dict(closed=False)),
            ('gap', [('s', 1.575, .56), ('s', 1.75, .63), ('s', 1.95, .70), ('r', .64, .73), ('r', .56, .735)], None, dict(closed=False, round=.05)),
            ('gap', [('r', 0, .655), ('r', .48, .655), ('r', .56, .735), ('r', .562, 1.0), ('t', .60, 2.03), ('t', .635, 1.84), ('t', .645, 1.72), ('b', 1.44, 1)], None, dict(closed=False, round=.05)),
            ('fine', [('s', 1.60, .83), ('s', 1.75, .83), ('s', 1.75, .95), ('s', 1.60, .95)], None, dict(round=.03)),
            ('soft', [('r', 0, .345), ('r', .50, .345), ('r', .58, .15)], dict(tile='trim'), dict(closed=False, round=.03, at=('r', .001, .30))),
        ],
        areas=[(('t', 0, 1.9), dict(tile='roof', uv='roof'))],
        fit=[fittings('10-HW-702', .53, .82, bars=[([('f', .455, .660), ('f', .66, .682), ('s', -1.86, .735)], 'satin', .020, .008, .034)], handles=[(.18, .86), (1.05, .90)], mirror=(-.60, 1.03), sill=.245, aerial=.86,
                      lamps=[('projector', 'f', .645, .715, .037, .022, (.14, -1, .02)), ('bowl', 'f', .525, .685, .036, .022, (.12, -1, .02)), ('fog', 'f', .655, .375, .036, .012, (.12, -1, 0))],
                      slats=[(.655, .715, .37, 3, 'piano', .03, .010), (.26, .41, .46, 4, 'trim', .03, .012)],
                      chrome=[([('f', 0, .748), ('f', .2, .744), ('f', .37, .732)], 'chrome', .014, .007)], pipes=[(-.50, .25, .024)])])
    return k


def big_modern():
    """Large saloon of about 2012: long roof, wide chromed grille, lamps drawn far back."""
    k = shape((4.84, 1.83, 1.47), (-1.43, 1.345), -1.20, -.36, 1.12, 1.88, .775, .60,
              [(-2.42, .755), (-2.2, .83), (-1.9, .885), (-1.5, .94), (-1.15, .985), (-.6, .985), (0, .99), (.9, 1.02), (1.5, 1.055), (1.9, 1.085), (2.25, 1.095), (2.42, 1.07)],
              [(-.5, 1.38), (-.1, 1.445), (.35, 1.468), (.8, 1.455), (1.15, 1.415), (1.5, 1.33)],
              nose=[.13, .05, .015, 0, .012, .03, .062, .10, .15], tail=[.17, .06, .015, 0, .012, .035, .05, .065, .085],
              tuck=[.15, .05, .03, .012, .003, .010, .0, .012, .036], plan=dict(cf=.60, bf=.10, nf=2.7, cr=.46, br=.08, nr=2.8), bonnet=(.045, .03))
    k.update(
        tyre=(.327, .215, .228), rims='ten', arch=.372, roof_edge=(.70, .66, .70),
        creases=[([(-1.9, .82), (-.8, .835), (.4, .855), (1.4, .895), (2.25, .945)], .014, .06, .040), ([(-1.0, .40), (0, .365), (.95, .43)], .012, .11, .035)],
        glass=dict(z=(1.025, 1.33), side=[[(-.66, 0), (-.08, 1), (.315, 1), (.335, 0)], [(.425, 0), (.405, 1), (.90, 1), (1.115, .47), (1.09, 0)], [(1.145, 0), (1.165, .40), (1.285, .10), (1.27, 0)]],
                   outline=[(-.66, 0), (-.08, 1), (.90, 1), (1.29, .11), (1.27, 0)], post=.37, split=.375, open=[(-.68, -.10, .90, 1.20)],
                   front=(.712, .55, .06, .615, .05), rear=(.63, .51, .12, .61, .06), band=True),
        papers=[(.50, 1.05, .11, .06, (214, 214, 206)), (.36, 1.05, .07, .05, (232, 220, 150))],
        bonnet=[('t', 0, -2.27), ('t', .33, -2.24), ('t', .57, -2.13), ('t', .72, -1.92), ('t', .775, -1.55), ('t', .785, -1.2), ('b', -.98, .98)],
        doors=doors(-.76, .385, 1.34, .255, .372, 1.345),
        cuts=[
            ('lamp', [('f', .43, .635), ('f', .52, .605), ('f', .70, .645), ('s', -2.08, .705), ('s', -1.88, .79), ('s', -1.76, .855), ('s', -1.92, .845), ('s', -2.08, .81), ('f', .64, .765), ('f', .50, .715)], deep('housingdark', .040), dict(round=.012)),
            ('lamp', [('f', 0, .575), ('f', .34, .585), ('f', .425, .69), ('f', .40, .742), ('f', 0, .752)], deep('piano', .040), dict(closed=False, round=.014)),
            ('lamp', [('f', 0, .235), ('f', .40, .235), ('f', .46, .26), ('f', .40, .37), ('f', 0, .378)], deep('honeycomb', .05), dict(closed=False, round=.02)),
            ('lamp', [('f', .60, .285), ('f', .77, .31), ('f', .785, .42), ('f', .63, .375)], deep('trim', .035), dict(round=.018)),
            ('lamp', [('r', .60, .80), ('s', 2.24, .785), ('s', 2.08, .87), ('s', 1.96, .965), ('s', 2.10, .985), ('r', .60, .985)], lens('tail'), dict(round=.018)),
            ('lamp', [('r', .34, .845), ('r', .57, .80), ('r', .57, .98), ('r', .38, .96)], lens('redribs'), dict(round=.018)),
            ('gap', [('s', -1.93, .77), ('s', -1.86, .69), ('s', -1.765, .60)], None, dict(closed=False)),
            ('gap', [('s', 1.69, .58), ('s', 1.90, .645), ('s', 2.14, .69), ('r', .67, .705), ('r', .59, .71)], None, dict(closed=False, round=.05)),
            ('gap', [('r', 0, .64), ('r', .52, .64), ('r', .585, .71), ('r', .587, .985), ('t', .64, 2.24), ('t', .675, 2.02), ('t', .685, 1.88), ('b', 1.56, .99)], None, dict(closed=False, round=.05)),
            ('fine', [('s', 1.76, .80), ('s', 1.91, .80), ('s', 1.91, .92), ('s', 1.76, .92)], None, dict(round=.03)),
            ('soft', [('r', 0, .33), ('r', .55, .33), ('r', .62, .15)], dict(tile='trim'), dict(closed=False, round=.03, at=('r', .001, .29))),
        ],
        areas=[(('t', 0, 2.1), dict(tile='roof', uv='roof'))],
        fit=[fittings('10-GW-461', .475, .82, [(.23, .845), (1.17, .88)], (-.64, 1.03), bars=[([('f', .50, .635), ('f', .69, .668), ('s', -2.05, .725)], 'drl', .014, .010, .034)], sill=.25, aerial=.98, belt='chrome',
                      lamps=[('projector', 'f', .70, .715, .038, .022, (.14, -1, .02)), ('bowl', 'f', .575, .685, .038, .022, (.12, -1, .02)), ('fog', 'f', .705, .345, .036, .012, (.12, -1, 0))],
                      slats=[(.605, .725, .40, 5, 'chrome', .022, .007), (.255, .355, .43, 4, 'trim', .03, .010)],
                      chrome=[([('f', 0, .764), ('f', .2, .761), ('f', .41, .752)], 'chrome', .022, .010), ([('r', 0, .885), ('r', .2, .882), ('r', .36, .872)], 'chrome', .022, .010)],
                      pipes=[(-.55, .25, .028, 'chrome'), (.55, .25, .028, 'chrome')])])
    return k


def crossover():
    """Compact crossover of about 2016: black arches and skirts, a stack of dark bars in the grille."""
    k = shape((4.48, 1.85, 1.66), (-1.385, 1.285), -1.22, -.44, 1.74, 2.08, .785, .625,
              [(-2.24, .90), (-2.05, .965), (-1.8, 1.02), (-1.5, 1.065), (-1.2, 1.105), (-.6, 1.10), (0, 1.11), (.9, 1.15), (1.5, 1.185), (1.9, 1.20), (2.24, 1.20)],
              [(-.6, 1.55), (-.2, 1.612), (.3, 1.636), (.9, 1.62), (1.5, 1.585), (1.8, 1.55), (2.0, 1.52)], sill=.235, under=(.235, .30),
              nose=[.15, .06, .02, 0, .004, .012, .03, .065, .12], tail=[.20, .09, .03, .0, .025, .05, .075, .10, .13],
              tuck=[.12, .03, .012, .005, .010, .016, .0, .012, .040], plan=dict(cf=.56, bf=.09, nf=2.9, cr=.40, br=.09, nr=2.8), bonnet=(.045, .03), rear=(.17, .09), roof_in=(.05, .13))
    y = -1.385
    skirt = dict(tile='clad')
    def band(ya, sgn):
        # Black edge of the arch, 6 cm wide.
        a = np.radians(np.linspace(-14, 194, 40))
        p = np.stack([ya - .455 * np.cos(a), .345 + .455 * np.sin(a)], -1)
        return [('s', float(u), float(v)) for u, v in p if v > .47]
    k.update(
        tyre=(.350, .225, .228), rims='five_split', arch=.395, flare=.022, flare_wide=.05, roof_edge=(.70, .66, .715), floor=.24,
        creases=[([(-1.75, .955), (-.8, .925), (.4, .945), (1.3, .99), (2.0, 1.03)], .015, .06, .045), ([(-.95, .56), (0, .50), (.85, .58)], .014, .10, .04)],
        glass=dict(z=(1.15, 1.475), side=[[(-.63, 0), (-.13, 1), (.28, 1), (.30, 0)], [(.39, 0), (.37, 1), (.93, 1), (1.02, 0)], [(1.10, .08), (1.02, 1), (1.34, .97), (1.60, .42), (1.50, .14)]],
                   outline=[(-.63, 0), (-.13, 1), (1.34, .98), (1.63, .42), (1.52, .10), (1.10, 0)], post=.335, split=.34, open=[(-.65, -.15, 1.2, 1.45)],
                   front=(.715, .57, .06, .625, .05), rear=(.62, .53, .16, .655, .07), band=True, cabin=dict(rows=(-.08, .82), back=1.75, tail=.4, dash=-.72, wheel=(.36, -.50))),
        papers=[(.52, 1.17, .11, .06, (214, 214, 206))],
        bonnet=[('t', 0, -2.08), ('t', .34, -2.05), ('t', .58, -1.95), ('t', .73, -1.75), ('t', .785, -1.5), ('t', .795, -1.2), ('b', -.98, .98)],
        doors=doors(-.75, .345, 1.36, .435, .40, 1.285)[:3],
        cuts=[
            ('fine', [('f', 0, .305), ('f', .3, .305), ('f', .55, .33), ('f', .70, .44), ('s', -1.88, .475)] + band(-1.385, 1) + [('s', -.92, .445), ('s', -.5, .43), ('s', .4, .43), ('s', .82, .445)]
             + band(1.285, 1) + [('s', 1.78, .475), ('s', 1.95, .475), ('r', .70, .485), ('r', .5, .47), ('r', 0, .47)], None, dict(closed=False)),
            ('lamp', [('f', .455, .80), ('f', .60, .775), ('f', .73, .805), ('s', -1.84, .87), ('s', -1.70, .955), ('s', -1.84, .955), ('f', .70, .90), ('f', .50, .86)], deep('housing', .040), dict(round=.012)),
            ('lamp', [('f', 0, .60), ('f', .29, .60), ('f', .43, .81), ('f', .41, .872), ('f', 0, .888)], deep('honeycomb', .045), dict(closed=False, round=.02)),
            ('lamp', [('f', 0, .33), ('f', .33, .335), ('f', .40, .42), ('f', 0, .43)], deep('honeycomb', .05), dict(closed=False, round=.02)),
            ('lamp', [('f', .60, .48), ('f', .76, .50), ('f', .755, .62), ('f', .62, .60)], deep('trim', .035), dict(round=.02)),
            ('lamp', [('r', .56, .93), ('s', 2.06, .915), ('s', 1.90, 1.00), ('s', 1.75, 1.065), ('s', 1.92, 1.075), ('r', .575, 1.065)], lens('ledtail'), dict(round=.018)),
            ('lamp', [('r', .30, .985), ('r', .535, .935), ('r', .55, 1.063), ('r', .33, 1.045)], lens('redled'), dict(round=.016)),
            ('gap', [('s', -1.70, .955), ('s', -1.74, .80), ('s', -1.755, .62)], None, dict(closed=False)),
            ('gap', [('s', 1.71, .66), ('s', 1.86, .70), ('r', .78, .70), ('r', .66, .665)], None, dict(closed=False, round=.05)),
            ('gap', [('r', 0, .60), ('r', .56, .60), ('r', .66, .67), ('r', .56, .935), ('r', .567, 1.066), ('b', 1.86, 1)], None, dict(closed=False, round=.04)),
            ('fine', [('r', .56, .53), ('r', .74, .54), ('r', .74, .575), ('r', .56, .565)], lens('red'), dict(round=.012)),
            ('fine', [('s', 1.60, .84), ('s', 1.75, .84), ('s', 1.75, .97), ('s', 1.60, .97)], None, dict(round=.03)),
        ],
        areas=[(('s', 0, .33), dict(tile='clad')), (('f', .001, .27), dict(tile='clad')), (('r', .001, .36), dict(tile='clad'))],
        fit=[fittings('10-WC-905', .53, .79, [(.19, .935), (1.10, .975)], (-.60, 1.15, dict(size=(.10, .05, .07))), bars=[([('f', .52, .802), ('f', .71, .822), ('s', -1.82, .885)], 'drl', .014, .010, .034)], aerial=1.55, extra=(lambda c: __import__('compact').lip(1.73, .52)(c),),
                      lamps=[('projector', 'f', .70, .855, .038, .022, (.14, -1, .02)), ('bowl', 'f', .58, .83, .036, .022, (.12, -1, .02)), ('fog', 'f', .69, .55, .038, .012, (.12, -1, 0))],
                      slats=[(.655, .85, .40, 4, 'satin', .03, .016), (.35, .41, .37, 2, 'trim', .03, .012)],
                      chrome=[([('f', 0, .592), ('f', .29, .592), ('f', .44, .81)], 'satin', .018, .008)],
                      pipes=[(-.55, .30, .030, 'chrome')])])
    return k


import sys
sys.modules.setdefault('models', sys.modules[__name__])
MODELS = {'ModernSaloon': (Modern, big_modern), 'Crossover': (Modern, crossover), 'SmallSaloon': (Modern, small_saloon), 'BudgetSaloon': (Modern, budget_saloon)}


for part in ('soviet', 'german', 'compact', 'heavy', 'police'):
    MODELS.update(__import__(part).MODELS)


def make(name):
    C, f = MODELS[name]
    return C(name, **f())
