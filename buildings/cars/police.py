"""Cars of the road police of Baku: two of our own bodies with the blue band, the writing and a light bar on the roof."""
import numpy as np
from models import Modern, A, fittings, big_modern, crossover, basis_from, rounded, unit
from skin import smooth
from shapes import ribbon
import atlas, letters

BLUE = (36, 54, 172)


# --- pictures ---------------------------------------------------------------------------------------------------------
def optic(rgb, dark):
    """Lens of the light bar, switched off: six light points deep behind ribbed coloured plastic."""
    def f(rng, u, v):
        a = (u * 6) % 1 - .5
        r = np.hypot(a * 1.0, (v - .5) * 1.25)
        k = .50 + .30 * np.cos(u * 36 * 6.283) * (r > .20) + .16 * np.clip(v - .5, -.5, .5)
        c = np.array(dark, float) * (1 - k[..., None]) + np.array(rgb, float) * k[..., None]
        cup = np.clip((.40 - r) / .03, 0, 1)[..., None]
        c = c * (1 - cup) + cup * np.array(rgb, float) * (.45 + 1.5 * np.clip(r, 0, .4))[..., None]
        eye = np.clip((.13 - r) / .03, 0, 1)[..., None]
        c = c * (1 - eye) + eye * (np.array(rgb, float) * .5 + [46, 44, 38])
        edge = np.clip(np.minimum(np.minimum(u, 1 - u) * 3, np.minimum(v, 1 - v)) * 14, .35, 1)[..., None]
        return c * edge, 255, 20, 30
    return f


atlas.BASIC.update({
    'beaconred': (256, 96, optic((128, 10, 14), (46, 3, 6))), 'beaconblue': (256, 96, optic((16, 36, 134), (4, 8, 48))),
    'capred': (64, 64, atlas.flat((92, 8, 13), 24, 0, .5)), 'capblue': (64, 64, atlas.flat((11, 20, 88), 24, 0, .5)),
    'domered': (64, 64, atlas.flat((176, 14, 20), 26, 0, .5)), 'domeblue': (64, 64, atlas.flat((18, 48, 188), 26, 0, .5)),
    'cupred': (64, 64, atlas.flat((150, 58, 60), 34, 225, .5)), 'cupblue': (64, 64, atlas.flat((62, 76, 158), 34, 225, .5)),
})


class Ground:
    """The paint as it is on the car at a place, so that writing lies in the same dust as the sheet round it."""
    sheets = {}

    def __init__(self, tile):
        if tile not in self.sheets:
            atlas.known(tile)
            self.sheets[tile] = [q.astype(np.float32) for q in atlas.paint(tile)]
        self.c, self.o = self.sheets[tile]

    def __call__(self, u, v):
        h, w = self.c.shape[:2]
        x = atlas.PAD + np.clip(u, 0, 1) * (w - 2 * atlas.PAD) - .5; y = atlas.PAD + (1 - np.clip(v, 0, 1)) * (h - 2 * atlas.PAD) - .5
        i, j = np.clip(x.astype(int), 0, w - 2), np.clip(y.astype(int), 0, h - 2)
        a, b = np.clip(x - i, 0, 1)[..., None], np.clip(y - j, 0, 1)[..., None]
        return [(1 - b) * ((1 - a) * q[j, i] + a * q[j, i + 1]) + b * ((1 - a) * q[j + 1, i] + a * q[j + 1, i + 1]) for q in (self.c, self.o)]


def stain(c, blue, k):
    """Colour laid over the paint by the share k; dust stays on top of it, light on the dark blue as in life."""
    dust = np.clip((252 - c.mean(-1)) / 83, 0, 1)[..., None]
    over = np.array(blue, float) * (1 - .62 * dust) + np.array([150, 141, 126.]) * .62 * dust
    return c * (1 - k[..., None]) + over * k[..., None]


class Police(Modern):
    """k['police']: band, writing and light bar, in metres on the car."""

    def draw(self):
        super().draw()
        L = self.k['police']
        self.frames = {}                                    # outlines of the pictures on the flank
        for side in (1, -1): self.band(side, L)
        self.lid(L)

    # Band and writing lie as pieces cut out of the paint without a gap, each with a picture of its own.
    def flank_ground(self, y0, y1, z0, z1):
        """Where on the sheet of paint the flank reads its colour: a coarse net of places, drawn out."""
        gy, gz = np.linspace(y0, y1, 60), np.linspace(z0, z1, 9)
        Y, Z = np.meshgrid(gy, gz)
        s = self.flank(np.stack([Y.ravel(), Z.ravel()], -1))[:, 0].reshape(Y.shape)
        g, S = Ground('paint'), self.low.S

        def f(y, z):
            a = np.clip((y - y0) / (y1 - y0) * 59, 0, 58.999); b = np.clip((z - z0) / (z1 - z0) * 8, 0, 7.999)
            i, j = a.astype(int), b.astype(int); a, b = a - i, b - j
            q = (1 - b) * ((1 - a) * s[j, i] + a * s[j, i + 1]) + b * ((1 - a) * s[j + 1, i] + a * s[j + 1, i + 1])
            return g(q / S, z / 1.3)
        return f

    def gaps(self):
        """The joints of doors, wings and flap as lines of (y, z)."""
        out = []
        for kind, q, closed in self.lines:
            if kind not in ('gap', 'fine'): continue
            P = self.low.at(*np.vstack([q, q[:1]] if closed else q).T)
            if (P[:, 0] > self.w * .5).any(): out.append(P)
        return out

    def band(self, side, L):
        y0, y1, z0, z1 = L['box']
        top, foot = smooth(L['top']), smooth(L['foot'])
        ring = L['ring']
        ends = L['front'], L['rear']                      # lines of (y, z), from the foot up, where the band stops
        ground = self.flank_ground(y0, y1, z0, z1)
        joints = self.gaps()
        x_of = lambda y: y * side                          # the way the writing runs: from the nose on the left side, from the tail on the right

        def shape(y, z, grow=0.):
            """Signed distance into the band, about metres."""
            d = np.minimum(top(y) - z, z - foot(y))
            for a in (self.ya, self.yb): d = np.minimum(d, np.hypot(y - a, z - self.R) - ring)
            for (line, s) in zip(ends, (1, -1)):
                p = A(line, float)
                d = np.minimum(d, s * (y - np.interp(z, p[:, 1], p[:, 0])))
            return d + grow

        order = (lambda q: q) if side > 0 else (lambda q: q[:, ::-1])
        tag = 'left' if side > 0 else 'right'

        def painter(a, b, e, f, dot):
            """The band between the lengths a, b and the heights e, f, with points of this size."""
            def paint(rng, u, v):
                y, z = a + (b - a) * u, e + (f - e) * v
                c, o = ground(y, z)
                k = np.clip(shape(y, z) / dot + .5, 0, 1)
                # The foil ends short of every joint: a thin white line along the doors.
                for P in joints:
                    for g, h in zip(P[:-1, 1:], P[1:, 1:]):
                        w = (y > min(g[0], h[0]) - .02) & (y < max(g[0], h[0]) + .02) & (z > min(g[1], h[1]) - .02) & (z < max(g[1], h[1]) + .02)
                        if not w.any(): continue
                        t = h - g; q = np.clip(((y[w] - g[0]) * t[0] + (z[w] - g[1]) * t[1]) / max(t @ t, 1e-12), 0, 1)
                        d = np.hypot(y[w] - g[0] - q * t[0], z[w] - g[1] - q * t[1])
                        k[w] = np.minimum(k[w], np.clip((d - .0065) / dot + .5, 0, 1))
                white = np.zeros(y.shape)
                px, pz = order(x_of(y)), order(z)
                for text, ty, tz, high, wide in L['words']:
                    white = np.maximum(white, order(letters.ink(px, pz, text, x_of(ty), tz, high, 'narrow', wide)))
                blue = k * (1 - white)
                # A plain round badge where the real cars carry the arms of the state: only the letters of the service.
                by, bz, br = L['badge']
                r = np.hypot(y - by, z - bz)
                disc = np.clip((br - r) / dot + .5, 0, 1)
                mark = np.maximum(np.clip((.0055 - np.abs(r - br * .86)) / dot + .5, 0, 1), order(letters.ink(px, pz, 'DYP', x_of(by), bz - br * .27, br * .54, 'broad', .80)))
                blue = blue * (1 - disc) + disc * mark
                return stain(c, BLUE, blue), 255, o[..., 1], o[..., 2]
            return paint

        def lay(name, line, a, b, e, f, dot):
            """One picture on the flank; what was laid first stays on top."""
            size = int(round((b - a) / dot / 8) * 8), int(round((f - e) / dot / 8) * 8)
            name = atlas.reserve(f'livery {self.name} {name} {tag}', *size, painter(a, b, e, f, dot))
            self.prints[side].append((line, dict(tile=name, uv=lambda p, n, q: np.stack([(p[:, 1] - a) / (b - a), (p[:, 2] - e) / (f - e)], -1))))

        def frame(key, a, b, e, f):
            """The outline of a picture, drawn once for both sides."""
            if key not in self.frames:
                self.frames[key] = self.q([('s', a, e), ('s', b, e), ('s', b, f), ('s', a, f)])
                self.lines.append(('print', self.frames[key], True))
            return self.frames[key]
        for i, (text, ty, tz, high, wide) in enumerate(L['words']):
            half = letters.length(text, high, 'narrow', wide) / 2 + .012
            box = ty - half, ty + half, tz - .012 - .26 * high * (text[0] == 'w'), tz + high * (1.22 if 'İ' in text else 1.02) + .010
            lay(f'word {i}', frame(f'word {i}', *box), *box, .0012 if high > .06 else .0008)
        by, bz, br = L['badge']
        box = by - br - .01, by + br + .01, bz - br - .01, bz + br + .01
        lay('badge', frame('badge', *box), *box, .0011)
        # The outline runs a finger wide round the band, on white.
        P = L['outline']
        if side > 0:
            q = self.q([('s', a, b) for a, b in P])
            self.frames['band'] = q
            self.lines.append(('print', q, True))
        lay('band', self.frames['band'], y0, y1, z0, z1, .00205)
        # Blue letters on the white of the doors.
        for i, (text, ty, tz, high, wide) in enumerate(L.get('low', ())):
            half = letters.length(text, high, 'broad', wide) / 2 + .015
            a, b, e, f = ty - half, ty + half, tz - .015, tz + high * (1.33 if 'İ' in text else 1) + .015
            low = self.flank_ground(a, b, e, f)

            def words(rng, u, v, a=a, b=b, e=e, f=f, text=text, ty=ty, tz=tz, high=high, wide=wide, low=low):
                y, z = a + (b - a) * u, e + (f - e) * v
                c, o = low(y, z)
                k = order(letters.ink(order(x_of(y)), order(z), text, x_of(ty), tz, high, 'broad', wide))
                return stain(c, BLUE, k), 255, o[..., 1], o[..., 2]
            name = atlas.reserve(f'livery {self.name} door {i} {tag}', int((b - a) / .0014) // 8 * 8, int((f - e) / .0014) // 8 * 8, words)
            self.prints[side].append((frame(f'door {i}', a, b, e, f), dict(tile=name, uv=lambda p, n, q, a=a, b=b, e=e, f=f: np.stack([(p[:, 1] - a) / (b - a), (p[:, 2] - e) / (f - e)], -1))))

    def lid(self, L):
        """Writing across the middle of bonnet, boot and tail: one picture for both halves of the car."""
        for i, (where, text, at, high, wide, face) in enumerate(L['lids']):
            full = letters.length(text, high, face, wide)
            tall = high * (1.33 if 'İ' in text else 1)
            m = .02
            back = where != 'bonnet'                        # read from behind: to the right is -X
            X = full / 2 + m
            x0 = 0.
            if isinstance(at, tuple): at, x0 = at           # off the middle, on the left half of the car only
            a, b = (at - m, at + tall + m) if where in ('bonnet', 'tail') else (at - tall - m, at + m)
            kind = 'r' if where == 'tail' else 't'
            if x0:
                pts = [(kind, x0 - X, a), (kind, x0 + X, a), (kind, x0 + X, b), (kind, x0 - X, b)]
                closed = True
            else:
                pts = [(kind, 0, a), (kind, X, a), (kind, X, b), (kind, 0, b)]
                closed = False
            line = self.q(pts)
            if where == 'tail':
                s = self.tail(A([[abs(x0) + .001, a], [abs(x0) + X * .9, (a + b) / 2]]))[:, 0]
                g = Ground('paint'); S = self.low.S
                sheet = lambda x, h: g((s[0] + (np.abs(x) - abs(x0)) * (s[1] - s[0]) / (X * .9)) / S, h / 1.3)
            else:
                g = Ground('roof')
                sheet = lambda x, h, g=g: g(.5 + x / 2.2, .5 + h / self.Len / 1.05)

            def words(rng, u, v, a=a, b=b, X=X, x0=x0, sheet=sheet, text=text, at=at, high=high, wide=wide, face=face, back=back, where=where):
                # u: from the left to the right of who reads it, v: from the foot of the letters up.
                r = (2 * u - 1) * X
                x = x0 + (-r if back else r)
                h = a + (b - a) * (1 - v if where == 'boot' else v)
                c, o = sheet(x, h)
                k = letters.ink(r, (b - a) * v, text, 0, .02, high, face, wide)
                return stain(c, BLUE, k), 255, o[..., 1], o[..., 2]
            name = atlas.reserve(f'livery {self.name} {where} {i}', int(2 * X / .0014) // 8 * 8, int((b - a) / .0014) // 8 * 8, words)
            self.lines.append(('print', line, closed))
            for side in (1, -1):
                if x0 and side < 0: continue
                def uv(p, n, q, a=a, b=b, X=X, x0=x0, back=back, where=where):
                    r = p[:, 0] - x0
                    h = p[:, 2] if where == 'tail' else p[:, 1]
                    v = (h - a) / (b - a)
                    return np.stack([.5 + (-r if back else r) / X / 2, 1 - v if where == 'boot' else v], -1)
                self.prints[side].append((line, dict(tile=name, uv=uv)))


# --- light bar --------------------------------------------------------------------------------------------------------
def light_bar(y, width, deep, round_, lens_high, left, right, caps, middle, bulge, lift, feet, module=.135, n=3):
    """Tray, coloured covers, and between them lenses in bright cups, all round. left, right: 'red' or 'blue'.

    Every lens stands clear of the others, so the game finds each one as a piece of its own."""
    def f(c):
        bag = c.bag
        W, D = width / 2, deep / 2
        base = float(c.roof(y)) + lift
        bag.tube('rubber',[(.23,y,base+.004),(.192,y-.054,base-.009),(.125,y-.057,base-lift-.011)],.008,8)
        zt = base + .020                                    # top of the tray
        zb = zt + lens_high + .010                          # foot of the covers
        plan = rounded([(-W, -D), (W, -D), (W, D), (-W, D)], round_, True, 8)
        bag.put((0, y, 0))
        bag.slab('trim', plan * .985, .024, .006, .03, z=zt + .001, fill=.12, back=.0012)
        half = .105                                         # half width of the middle piece
        # Covers.
        for s, colour in ((1, left), (-1, right)):
            q = plan[plan[:, 0] > half + .001]
            q = q[np.argsort(np.arctan2(q[:, 1], q[:, 0] - half))]
            q = np.vstack([[(half + .001, -D)], q, [(half + .001, D)]])
            bag.slab(caps + colour, q * [s, 1], .012 + .002, .005, .02, z=zb + .012, fill=.045, bulge=bulge, back=.0012)
            # Coloured corners between the lenses, and a dark core that nobody can look past.
            bag.box('gap', (s * (half + W - .03) / 2, 0, (zt + zb) / 2), (W - .03 - half, 2 * D - .062, zb - zt + .004), .002)
            for f_ in (-1, 1):
                t = np.linspace(-np.pi / 2, 0, 9)
                arc = np.stack([W - round_ + (round_ - .0012) * np.cos(t), -(D - round_) + (round_ - .0012) * np.sin(t)], -1) * [s, -f_]     # meets the frames of the lenses
                P = np.stack([np.c_[arc, np.full(9, z)] for z in (zt - .001, zb + .001)], 1)
                bag.grid(caps + colour, P, flip=(s * f_) > 0)
            # Lenses: front and back in rows, one at the end.
            x0, x1 = half, W - round_
            pitch = (x1 - x0) / n
            places = [((s * (x0 + pitch * (i + .5)), f_ * D, (zt + zb) / 2), (0, f_, 0), pitch) for f_ in (-1, 1) for i in range(n)]
            places.append(((s * W, 0, (zt + zb) / 2), (s, 0, 0), 2 * (D - round_)))
            for at, out, wide in places:
                M = basis_from(out)
                bag.put(A(at) + [0, y, 0], M)
                a, b = wide / 2, (zb - zt) / 2 + .001
                i, j = a - .010, b - .004                   # opening of the cup
                d = .020
                R = lambda u, v, w: [(-u, -v, w), (u, -v, w), (u, v, w), (-u, v, w), (-u, -v, w)]
                rows = np.array([R(a, b, -.0012), R(i, j, -.0012)])
                bag.grid('piano', rows, flip=True)
                for k in range(4):                          # the cup, four bright walls
                    p0, p1 = R(i, j, -.0012)[k:k + 2], R(i - .009, j - .0055, -d)[k:k + 2]
                    bag.grid('cup' + colour, np.array([p0, p1]), flip=True)
                bag.grid('cup' + colour, np.array([R(i - .009, j - .0055, -d)[:2], R(i - .009, j - .0055, -d)[3:1:-1]]), flip=True)
                p = rounded([(-i + .012, -j + .0075), (i - .012, -j + .0075), (i - .012, j - .0075), (-i + .012, j - .0075)], .008)
                bag.slab('beacon' + colour, p, .012, .003, .02, 'net', z=-.007, fill=.02, bulge=.0045)
                bag.put((0, y, 0))
        # The middle: loudspeaker behind bars in front, a camera eye over it, a plain back.
        tile, eye = middle
        bag.box(tile, (0, 0, (zt + zb) / 2 + .006), (2 * half + .009, 2 * D + .001, zb - zt + .012 + bulge * .4), .004, 2)
        z = (zt + zb) / 2 + .003
        for s in (-1, 1):
            bag.put((0, y + s * (D + .0005), z), basis_from((0, s, 0)))
            bag.slab('piano', rounded([(-.082, -lens_high * .42), (.082, -lens_high * .42), (.082, lens_high * .42), (-.082, lens_high * .42)], .010), .003, .001, .02, z=.0025)
            if eye:
                for x in ((0,) if s < 0 else (-.03,)):
                    bag.put((x * -s, y + s * (D + .003), z), basis_from((0, s, 0)))
                    r = lens_high * .27
                    bag.turned('satin', [(r * 1.25, 0), (r * 1.25, .004), (r * 1.02, .005), (r, .001)], 24)
                    bag.turned('eye', [(r, .001), (r * .7, r * .28), (r * .35, r * .40), (0, r * .44)], 24, crease=2.)
            else:
                for i in range(5):
                    bag.box('satin', (0, -lens_high * .30 + i * lens_high * .15, .004), (.145, .004, .006), .001)
            bag.put((0, y, 0))
        bag.put()
        # Feet: a rubber pad on the roof, a post, and a steel strap over the edge into the joint of the door.
        n0 = len(bag.items)
        for dy in feet:
            q = c.above(A([[c.k['police']['foot_x'], y + dy]]), c.cab)
            P, N, along, up = c.spot(c.cab, q)
            bag.box('rubber', P + [0, 0, .004], (.085, .05, .016), .004)
            bag.box('satin', (P[0], P[1], (P[2] + .010 + base + .002) / 2), (.050, .030, base - P[2] - .006), .003)
            v = np.linspace(q[0, 1], c.v1 + .035, 14)
            s = c.side(np.full(14, y + dy), v)
            s[0, 0] = s[1, 0]
            ribbon(bag, c.cab, s, 'satin', .024, .0035, lift=.0015)
        bag.mirror(n0)
    return f


def middles(P, F):
    """The middle of every lens: pieces that hang together, each by its box. In the order front to back, left to right."""
    from skin import join
    _, w = np.unique(np.round(P.astype(float), 5), axis=0, return_inverse=True)
    w = w.reshape(-1)
    G = w[F]
    lab = join(np.arange(w.max() + 1), np.concatenate([G[:, 0], G[:, 1]]), np.concatenate([G[:, 1], G[:, 2]]))[w]
    P = P.astype(float)
    out = [((P[lab == l].min(0) + P[lab == l].max(0)) / 2).round(3).tolist() for l in np.unique(lab)]
    return sorted((q for q in out), key=lambda q: (round(q[1], 2), -q[0]))


# --- the two cars -----------------------------------------------------------------------------------------------------
def patrol_saloon():
    k = big_modern()
    number = '207'
    y = .10
    k.update(rims='seven', police=dict(
        box=(-1.92, 2.24, .50, .985), ring=.372 + .040, foot_x=.50,
        top=[(-1.95, .84), (-1.735, .868), (-1.43, .888), (-1.0, .872), (-.5, .868), (.4, .888), (1.34, .925), (1.95, .950), (2.25, .955)],
        foot=[(-1.95, .53), (-1.0, .532), (.4, .54), (1.2, .548), (1.62, .585), (1.90, .668), (2.12, .716), (2.25, .74)],
        front=[(-1.735, .50), (-1.735, .60), (-1.835, .69), (-1.875, .74), (-1.875, .772), (-1.75, .840), (-1.735, .90)],
        rear=[(2.20, .60), (2.20, .755), (2.055, .862), (1.945, .953), (1.94, .99)],
        outline=[(-1.018, .518), (-.4, .518), (.4, .526), (.96, .532), (1.05, .60), (1.30, .7253), (1.60, .64), (1.655, .586), (1.80, .628), (1.92, .660), (2.10, .699), (2.17, .712),
                 (2.195, .752), (2.045, .860), (1.94, .958), (1.90, .962), (1.34, .938), (.4, .901), (-.5, .881), (-1.0, .885), (-1.43, .901), (-1.72, .882), (-1.735, .846), (-1.872, .777), (-1.888, .745),
                 (-1.845, .695), (-1.752, .612), (-1.70, .625), (-1.43, .7255), (-1.10, .575)],
        badge=(-.545, .705, .092), words=[('YOL PATRUL XİDMƏTİ', .285, .640, .092, 1.12), (number, -.895, .655, .092, 1.08), ('www.dyp.gov.az', 1.90, .742, .042, 1.)],
        low=[('POLİS', .16, .405, .092, .82)],
        lids=[('bonnet', 'YPX', -1.89, .22, 1.10, 'broad'), ('boot', 'YPX', 2.19, .115, 1.05, 'broad'), ('tail', number, (.920, .285), .060, 1.05, 'narrow')]))
    k['fit'] = [fittings('10-YW-' + number, .475, .82, [(.23, .845), (1.17, .88)], (-.64, 1.03), bars=[([('f', .506, .621), ('f', .69, .651), ('s', -2.05, .725)], 'drl', .010, .007, .011)], sill=.25, belt='chrome',
                         lamps=[('projector', 'f', .70, .715, .038, .022, (.14, -1, .02)), ('bowl', 'f', .575, .685, .038, .022, (.12, -1, .02)), ('fog', 'f', .705, .345, .036, .012, (.12, -1, 0))],
                         slats=[(.605, .725, .338, 3, 'chrome', .022, .012), (.255, .355, .43, 4, 'trim', .03, .010)],
                         chrome=[([('f', 0, .764), ('f', .2, .761), ('f', .41, .752)], 'chrome', .022, .010), ([('r', 0, .885), ('r', .2, .882), ('r', .36, .872)], 'chrome', .022, .010)],
                         pipes=[(-.55, .25, .028, 'chrome'), (.55, .25, .028, 'chrome')]),
                light_bar(y, 1.20, .29, .050, .046, 'red', 'blue', 'cap', ('trim', True), .010, .042, (-.09, .09)), lambda c: c.aerial(1.02, 'whip')]
    return k


def patrol_crossover():
    k = crossover()
    number = '318'
    y = .02
    ring = .475
    k.update(police=dict(
        box=(-1.80, 2.10, .60, 1.075), ring=ring, foot_x=.50,
        top=[(-1.80, .95), (-1.66, .965), (-1.385, .985), (-.9, .972), (-.4, .972), (.4, .985), (1.3, 1.01), (1.75, 1.028), (2.1, 1.03)],
        foot=[(-1.80, .63), (-.9, .632), (.4, .640), (1.2, .650), (1.70, .700), (1.86, .728), (2.1, .738)],
        front=[(-1.735, .60), (-1.735, .68), (-1.722, .80), (-1.672, .948), (-1.66, 1.0)],
        rear=[(2.065, .60), (2.065, .85), (2.045, .892), (1.885, .985), (1.74, 1.045), (1.73, 1.08)],
        outline=[(-.985, .618), (-.4, .618), (.4, .626), (.88, .634), (1.05, .74), (1.285, .8105), (1.55, .75), (1.70, .682), (1.85, .714), (2.02, .722), (2.072, .735),
                 (2.075, .855), (2.05, .894), (1.885, .990), (1.735, 1.043), (1.68, 1.040), (1.3, 1.024), (.4, .999), (-.4, .986), (-.9, .986), (-1.385, .999), (-1.65, .980), (-1.673, .945), (-1.727, .80), (-1.742, .64),
                 (-1.70, .67), (-1.55, .775), (-1.385, .8105), (-1.13, .735)],
        badge=(-.545, .800, .098), words=[('YOL PATRUL XİDMƏTİ', .262, .728, .096, 1.12), (number, -.868, .748, .092, 1.08), ('www.dyp.gov.az', 1.86, .778, .042, 1.)],
        low=[('POLİS', .13, .490, .092, .82)],
        lids=[('bonnet', 'POLİS', -1.83, .17, .95, 'broad'), ('tail', 'YPX', .905, .085, 1.25, 'broad')]))
    k['fit'] = [fittings('10-YW-' + number, .53, .79, [(.19, .935), (1.10, .975)], (-.60, 1.15, dict(size=(.10, .05, .07))), bars=[([('f', .521, .791), ('f', .706, .806), ('s', -1.812, .882)], 'drl', .010, .007, .011)], extra=(lambda c: __import__('compact').lip(1.73, .52)(c),),
                         lamps=[('projector', 'f', .70, .855, .038, .022, (.14, -1, .02)), ('bowl', 'f', .58, .83, .036, .022, (.12, -1, .02)), ('fog', 'f', .69, .55, .038, .012, (.12, -1, 0))],
                         slats=[(.655, .85, .305, 4, 'trim', .03, .016), (.35, .41, .37, 2, 'trim', .03, .012)],
                         chrome=[([('f', 0, .592), ('f', .29, .592), ('f', .44, .81)], 'satin', .018, .008)],
                         pipes=[(-.55, .30, .030, 'chrome')]),
                light_bar(y, 1.16, .30, .075, .060, 'blue', 'red', 'dome', ('satin', False), .020, .040, (-.09, .09)), lambda c: c.aerial(1.45, 'whip'), lambda c: c.rails(-.12, 1.50, .565, .040, 'satin')]
    return k


MODELS = {'PoliceSaloon': (Police, patrol_saloon), 'PoliceCrossover': (Police, patrol_crossover)}
