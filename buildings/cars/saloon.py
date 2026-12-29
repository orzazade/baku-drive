"""A four-door saloon on a cage: the cuts, lamps and fittings that such cars share. Each car (small.py, modern.py) gives its net and its drawing D.

D holds outlines as (points, radii of the corners, curved runs), each point as (view, a, b): 's' from the side (y, z), 'f' front and 'r' rear
(x, z), 't' from above (x, y). See CageCar.draw_line.
"""
import numpy as np
from cage import CageCar, Lining, Sheet, flow
from skin import smooth, carve, resample, unit, oval
from shapes import basis_from


class Net:
    """The rows of a cage from the underside to the roof, each from the middle of the nose round the corner, along the flank, to the middle of the tail.

    low, high, top: places of the flank columns on the low rows, at the belt and at the roof. ends: how far the flank draws in towards both ends."""
    def __init__(self, low, high, top, ends, nx, nbow, tx, tbow, fx, bx):
        self.low, self.high, self.top, self.ends = low, np.array(high), np.array(top), smooth(ends, True)
        self.nx, self.nbow, self.tx, self.tbow, self.fx, self.bx = nx, nbow, tx, tbow, fx, bx
        self.rows = []

    def nose(self, y, z, dz=(0, 0, 0, 0, 0), bow=None, x=None):
        return [(a, y + b, z + c) for a, b, c in zip(x or self.nx, bow or self.nbow, dz)]

    def tail(self, y, z, dz=(0, 0, 0, 0), bow=None, x=None):
        return [(a, y - b, z + c) for a, b, c in zip(x or self.tx, bow or self.tbow, dz)]

    def row(self, front, X, z, rear, ys=None, taper=1.):
        z = smooth(z)
        y = np.array(self.low if ys is None else ys, float)
        x = X(y) if callable(X) else np.full(len(y), float(X))
        self.rows.append(np.vstack([front, np.stack([x - taper * self.ends(y), y, z(y)], -1), rear]))

    def screen(self, y, z, w=1., f=1.):
        return [(x * w, y + b * f, z + c) for x, b, c in zip(self.fx, (0, .010, .035, .074, .120), (0, -.001, -.004, -.010, -.018))]

    def back(self, y, z, w=1., f=1.):
        return [(x * w, y - b * f, z + c) for x, b, c in zip(self.bx, (.100, .038, .010, 0), (-.018, -.008, -.002, 0))]

    def glass(self, k, z, x, front, rear, draw=(0,) * 11):
        """A row of the glass house: k runs from the belt (0) to the rail (1). draw: how much further in the flank columns stand."""
        y = self.high * (1 - k) + self.top * k
        e = np.array([-.046, -.022, -.006, 0, 0, 0, 0, 0, -.003, -.014, -.036]) * (1 - .62 * k)
        side = np.stack([x + e - draw, y, z + np.linspace(-.012, .022, len(y)) * (1 - k)], -1)
        self.rows.append(np.vstack([np.array(front, float), side, np.array(rear, float)]))

    def lid(self, roof, x, front, rear, mid, draw=(0,) * 11, wide=(.82, .83), bow=(.75, .6)):
        """The roof: the outline of the last glass row drawn together towards the middle line."""
        for k, w in ((.955, .90), (.62, .60), (0., 0.)):
            a = np.array(self.screen(front, 0, wide[0], bow[0])); b = np.array(self.back(rear, 0, wide[1], bow[1])); y = self.top
            side = np.full(len(y), x) + np.array([-.030, -.014, -.004, 0, 0, 0, 0, 0, -.002, -.010, -.024]) - draw
            p = np.vstack([a[:, :2], np.stack([side, y], -1), b[:, :2]])
            p[:, 0] *= w
            p[:, 1] = mid + (p[:, 1] - mid) * (.55 + .45 * k)
            self.rows.append(np.column_stack([p, roof(p[:, 0], p[:, 1]) - (.006 if k > .9 else 0)]))


def dome(ridge, front, back, foot, high=.0085):
    """The middle of the bonnet stands a little higher; its two edges run from the lamps to the pillars.

    front, back: (y, length) over which it rises behind the grille and fades at the screen; foot: (z, height) of its lower end."""
    def f(P):
        P = P.copy()
        x = smooth(ridge)(P[:, 1])
        t = np.clip((x + .022 - P[:, 0]) / .044, 0, 1)
        a = np.clip((P[:, 1] - front[0]) / front[1], 0, 1) * np.clip((back[0] - P[:, 1]) / back[1], 0, 1) * np.clip((P[:, 2] - foot[0]) / foot[1], 0, 1)
        P[:, 2] += high * a * a * (3 - 2 * a) * t * t * (3 - 2 * t)
        return P
    return f


def pockets(at, long=.088, high=.027, deep=.013, soft=.62):
    """Hollows behind the door handles; soft: how much of the half width the slope takes."""
    def f(P):
        P = P.copy()
        for y, z in at:
            d = np.sqrt(((P[:, 1] - y) / long) ** 2 + ((P[:, 2] - z) / high) ** 2)
            k = np.clip((1.12 - d) / soft, 0, 1)
            P[:, 0] -= deep * k * k * (3 - 2 * k) * (P[:, 0] > .7)
        return P
    f.rings = [(y, z, long * d, high * d) for y, z in at for d in (1.12, 1.12 - soft * .33, 1.12 - soft * .67, 1.12 - soft)] if soft < .6 else []
    return f


class Saloon(CageCar):
    D = {}

    @staticmethod
    def real(y): return np.asarray(y, float)

    def q(self, pts, *a, **k):
        real = self.real
        return super().q([(v, float(real(m)) if v == 's' else m, float(real(n)) if v == 't' else n) for v, m, n in pts], *a, **k)

    def at_arch(self, z, rear=False):
        """The point of the wheel opening at this height, on the side of the bumper."""
        a, h = self.arch - .001, z - self.k['tyre'][0]
        return ('s', (self.yb if rear else self.ya) + (1 if rear else -1) * np.sqrt(a * a - h * h), z)

    def near(self, line, p):
        return line[np.argmin(np.linalg.norm(self.low.at(*line.T) - p, axis=1))]

    # --- cuts ----------------------------------------------------------------------------------------------------------------
    def hole_of(self, k, kind, **o):
        """An opening that is filled by parts of its own in fit()."""
        return self.piece(self.D[k][0], self.D[k][1], kind, runs=self.D[k][2], tile='gap', drop=True, **o)

    def spot_at(self, p): return self.q([p])[0]

    def on_top(self, x0, x1, y0, y1):
        self.area(self.draw_line([('t', x0, y0), ('t', x1, y0), ('t', x1, y1), ('t', x0, y1)]), tile='roof', uv=self.roof_uv())

    def draw(self):
        self.draw_face(); self.draw_bonnet(); self.draw_doors(); self.draw_screens(); self.draw_roof(); self.draw_tail()

    def draw_face(self):
        self.lamp = self.hole_of('lamp', 'lamp')
        self.taillamp = self.hole_of('tail', 'lamp')
        if 'tail_lid' in self.D: self.lidlamp = self.hole_of('tail_lid', 'lamp')
        self.grille = self.hole_of('grille', 'edge', closed=False)
        self.mouth = self.hole_of('mouth', 'edge', closed=False)
        self.fog = self.hole_of('fog', 'edge')

    def draw_bonnet(self):
        """From the grille over the lamps along the wings to the screen; the bumper up to the wing, a black lip below."""
        L, D = self.draw_line, self.D
        p, r, runs = D['bonnet']
        self.bonnet = self.cut('gap', L(p, r, False, runs), False)
        if 'bonnet_lip' in D: self.cut('gap', L(D['bonnet_lip'], 0, False, [(0, len(D['bonnet_lip']) - 1)]), False)       # from grille to lamp, whose own edge goes on from there
        self.on_top(0, .2, *D['bonnet_at'])
        if 'ridge' in D:
            y = np.linspace(*D['ridge_y'], 40)
            for d in (-.022, -.010, 0, .010, .022): self.lines.append(('crease', self.above(np.stack([smooth(D['ridge'])(y) + d, y], -1)), False))
        if 'lip' in D:
            p, z = D['lip']
            self.cut('fine', L([*p, self.at_arch(z)], [0, 0, .05, 0, 0], False))
            self.region(self.spot_at(('f', .2, p[0][2] - .024)), tile='clad')
        for spot in D.get('bumpers', ()): self.region(self.spot_at(spot), tile='clad')                   # bumpers of bare black plastic
        p, z = D['wing']
        self.cut('gap', L([*p, self.at_arch(z)], 0, False, [(0, len(p))]), False)

    def draw_doors(self):
        """Doors, cut from sill to roof rail through the window frames; side glass in a black frame, split where the doors meet."""
        P, L, D = self.piece, self.draw_line, self.D
        p, r, runs = D['front_door']
        self.cut('gap', L(p, r, True, runs), True)
        if 'rear_door' in D:
            top, foot = D['rear_door']
            self.cut('gap', np.vstack([L(top, 0, False, [(0, len(top) - 1)]), L([top[-1], foot], 0, False)[1:]]), False)
        for p, r, runs in D.get('frames') or [D['frame']]: P(L(p, r, True, runs), kind='fine')          # one frame over both doors, or one in each door
        self.panes = [P(p, r, 'seal', runs=runs, tile=D.get('glass_tile', 'doorglass'), sink=.005, rim='glassrim') for p, r, runs in D['panes']]
        for y, z in D.get('posts', ()): self.region(self.spot_at(('s', y, z)), tile=D.get('post_tile', 'piano'), sink=.0015)
        if 'sail' in D: self.region(self.spot_at(('s', *D['sail'])), tile=D.get('sail_tile', 'trim'), sink=.0015)

    def draw_screens(self):
        """Windscreen with its black printed border, the scuttle below, the rear screen."""
        L, D, seed = self.draw_line, self.D, self.spot_at
        p, r = D['screen']
        self.screen = L(p, r, False); self.cut('seal', self.screen)
        ends = np.array([self.near(l, p) for l, p in zip((self.bonnet, self.screen), D['scuttle'])])
        self.cut('gap', ends + (ends - ends[::-1]) * .06)
        self.cut('print', L(*D['screen_in'], False))
        z0, y1, z2 = D['prints']
        self.region(seed(('f', .3, D.get('clear', (1.2, 1.25))[0])), tile='windscreen', sink=.004, rim='glassrim')
        self.region(seed(('f', .3, z0)), tile='piano', sink=.004, rim='glassrim')
        self.region(seed(('t', .3, y1)), tile='trim', sink=.010)
        self.rear = L(*D['rear_screen'], False); self.cut('seal', self.rear)
        self.cut('print', L(*D['rear_in'], False))
        self.region(seed(('r', .3, D.get('clear', (1.2, 1.25))[1])), tile='doorglass', sink=.004, rim='glassrim')
        self.region(seed(('r', .3, z2)), tile='piano', sink=.004, rim='glassrim')

    def draw_roof(self):
        """Roof with its two pressed channels: a bow from the corner of the windscreen to the corner of the rear screen."""
        if 'ditch' not in self.D: return                                        # low cars have a roof without seams
        (a, b), x0, y0, (da, la), (db, lb) = self.D['ditch']
        m, n = self.near(self.screen, a), self.near(self.rear, b)
        # Drawn as seen from above from corner to corner; near both ends it bends over to the corner itself.
        A, B = self.low.at(*np.stack([m, n]).T)
        y = np.linspace(A[1], B[1], 44)
        x = lambda y: x0 - np.where(y < y0, da * ((y0 - y) / la) ** 2, db * ((y - y0) / lb) ** 2)
        near = lambda d: np.clip(1 - np.abs(d) / .30, 0, 1) ** 2
        bow = self.above(np.stack([x(y) + (A[0] - x(A[1])) * near(y - A[1]) + (B[0] - x(B[1])) * near(y - B[1]), y], -1))
        bow[0], bow[-1] = m, n
        self.ditch = bow[1:-1]
        self.cut('fine', np.vstack([[m + (m - bow[1]) * .3], bow, [n + (n - bow[-2]) * .3]]))
        y0, y1 = self.D['roof_at']
        if 'roof_tile' in self.D: self.region(self.spot_at(('t', .1, (y0 + y1) / 2)), tile=self.D['roof_tile'])         # a roof of another colour
        else: self.on_top(0, .2, y0, y1)

    def draw_tail(self):
        """Boot lid, plate recess, bumper."""
        P, L, D = self.piece, self.draw_line, self.D
        self.gate = self.cut('gap', L(*D['lid'], False))
        if 'lid' in D.get('tail_rooms', ()): self.region(self.spot_at(D['tail_spot']), tile='gap', drop=True)                 # the half of the lamp on the lid
        for p in D['links']: self.cut('gap', L(p, 0, False))
        self.on_top(0, .2, *D['lid_at'])
        self.plate_bay = P(*D['bay'], 'edge', sink=.022, closed=False, **(dict(tile='clad') if 'bumpers' in D or 'bay_tile' in D else dict(tile=self.paint, uv=self.skin_uv())))
        p, z = D['hip']
        hip = L([*p, self.at_arch(z, True)], 0, False, [(0, len(p))])
        if 'bumpers' in D: g = self.near(resample(self.gate, .002), self.low.at(*hip[:1].T)[0]); hip = np.vstack([[g + (g - hip[1]) * .05], hip[1:]])       # it has to meet the lid, or the black plastic runs out into the wing
        self.cut('gap', hip)
        P(*D['valance'], 'edge', closed=False, **({} if 'panel' in D else dict(tile='clad', sink=.013)))
        if 'panel' in D: self.region(self.spot_at(D['panel']), tile='clad', sink=.013)          # a place on it that is free of openings
        self.reflex = P(*D['reflex'], 'fine', tile='redribs', sink=.002)
        self.k['only'] = {1: [('fine', L(D['flap'], .025), True)]}

    # --- everything that is put on or in ---------------------------------------------------------------------------------
    def fit(self):
        self.headlamp(); self.rearlamp(); self.mouths(); self.trims(); self.furniture()

    def tubular(self, c, ahead, r, deep, collar=.02, facets=(5, 14), bulb='bulb', tile='reflector'):
        """A round chamber: collar, bowl of small mirrors each tilted its own way, bulb with its cap."""
        b = self.bag
        b.put(c, basis_from(ahead))
        b.turned('housing', [(r * 1.02, collar), (r * .97, collar), (r * .96, 0.)], 24)
        m, n = facets
        rng = np.random.default_rng(int(r * 1e4))
        fall = lambda q: (r * .97 * np.cos(q * 1.30), -deep * np.sin(q * 1.30) / np.sin(1.30))
        P, N, F = [], [], []
        for i in range(m):
            for j in range(n):
                t = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]
                p = np.array([(fall(k / m)[0] * np.cos((l + .5 * (i % 2)) * 2 * np.pi / n), fall(k / m)[0] * np.sin((l + .5 * (i % 2)) * 2 * np.pi / n), fall(k / m)[1]) for k, l in t])
                f = np.cross(p[1] - p[0], p[3] - p[0]); f = f / np.linalg.norm(f); f = -f if f[2] < 0 else f
                k = len(P) * 4
                P.append(p); N.append(unit(f + rng.normal(size=3) * .10))
                q = [(0, 1, 2), (0, 2, 3)] if np.cross(p[1] - p[0], p[2] - p[0])[2] > 0 else [(0, 2, 1), (0, 3, 2)]
                F += [(k + x, k + y, k + z) for x, y, z in q]
        b.add(np.vstack(P), np.repeat(N, 4, 0), F, tile)
        b.turned(tile, [(fall(1.)[0] * 1.02, -deep * .999), (0, -deep * 1.01)], n)
        b.turned('chrome', [(r * .27, -deep * .97), (r * .26, -deep * .50), (r * .20, -deep * .40), (0, -deep * .38)], 12)
        b.turned(bulb, [(r * .15, -deep * .5), (r * .15, -deep * .22), (0, -deep * .12)], 8)
        b.put()

    def headlamp(self):
        n0, e = len(self.bag.items), self.D['eye']
        q = self.shrink(resample(self.lamp, .012, True), .0022)
        tip, main = self.split(q, self.draw_line(e['split'], 0, False)) if 'split' in e else (None, q)
        foot, floor = self.chamber(main, .036, 'lampsilver', .013, rounds=e['rounds'])
        if tip is not None: self.chamber(tip, .026, 'amberbowl', .010)
        # The light guide lies on the floor along the lower edge.
        g = self.shrink(foot, .0065, .97); P = self.low.at(*g.T)
        a, z = (int(np.argmin(np.linalg.norm(P - self.low.at(*self.q([k]).T), axis=1))) for k in e['guide'])
        g = np.roll(g, -a, 0); z = (z - a) % len(g)
        g = min(g[:z + 1], g[z:][::-1], key=lambda h: self.low.at(*h.T)[:, 2].mean())
        self.loop(g, 'drl', floor, .009, .0048, closed=False)
        self.patch(q, 'lens', 0., .030, side=(1,))
        self.bag.mirror(n0)

    def rearlamp(self):
        """One lens over three rooms: red above, amber and white below, each with a reflector of its own. A second lens may stand on the lid."""
        n0, C = len(self.bag.items), self.chamber
        def lens(line, e):
            q = self.shrink(resample(line, .012, True), .0020)
            low = self.draw_line(e['low'], 0, False, [(0, len(e['low']) - 1)])
            red, rest = self.split(q, low)
            cuts, post = [('print', low, False)], e.get('post')
            if post:
                post = self.draw_line(post, 0, False); cuts.append(('print', post, False))
                white, amber = sorted(self.split(rest, post), key=lambda p: self.low.at(*p.T)[:, 0].mean())
            else: white, amber = (None, rest) if e.get('amber') else (rest, None)
            foot, floor = C(self.shrink(red, .0006), .044, 'redbowl', .012, rounds=e['red'])
            self.loop(self.shrink(foot, .010, .97), 'redtube', floor, .012, .005, .026)
            seeds = []
            if white is not None:
                C(self.shrink(white, .0006), .040, 'lampsilver', .010, rounds=e['white']); seeds.append((white.mean(0), dict(tile='clearrib')))
            if amber is not None:
                C(self.shrink(amber, .0006), .036, 'amberbowl', .010, rounds=e['amber']); seeds.append((amber.mean(0), dict(tile='amberlens')))
            self.patch(q, 'redlens', 0., .026, cuts, seeds, side=(1,))
        lens(self.taillamp, self.D['tail_eye'])
        if 'lid_eye' in self.D: lens(self.lidlamp, self.D['lid_eye'])
        self.bag.mirror(n0)

    def pit(self, poly, floor=.050, tile='gap', wall=.010, uv=None):
        """The hole behind an opening that crosses the middle line: steep walls, a floor `floor` metres below the skin."""
        q = np.vstack([poly, (poly * [-1, 1])[::-1]])
        q = resample(q, .02, True); q = q[np.concatenate([[True], np.linalg.norm(np.diff(q, axis=0), axis=1) > 1e-6])]
        d = self.edge_distance(q)
        sk = Sheet(self.low, lambda s, v, P: .018 + (floor - .018) * np.clip(d(P) / wall, 0, 1)); sk.aspect = self.low.aspect
        pts = self.dots(poly, .055)
        carve(sk, [], [((0.01, float(poly[:, 1].mean())), dict(tile=tile, uv=uv))], self.bag, 1, step=.05, levels=np.vstack([pts, pts * [-1, 1]]), border=q, own_kinds={'rim': (0, .001, .003)}, default=dict(tile=tile, uv=uv))

    def slats(self, poly, bars, prof, tile, below=.020, room=.004, n=13):
        """Slats that follow the bow of the nose and end at the side walls of an opening."""
        for z in bars:
            xs = np.linspace(0, .7, 141); p = self.low.seen(np.stack([xs, np.full(141, z)], -1), 'f')
            w = xs[inside_poly(p, poly)].max() - room
            x = np.linspace(-w, w, n); p = self.low.seen(np.stack([np.abs(x), np.full(n, z)], -1), 'f')
            X, N = self.low.at(*p.T), self.low.normal(*p.T); X[:, 0] = x; N[:, 0] *= np.sign(x)
            self.bag.sweep(tile, X - N * below, prof, N, caps=False)

    def mouths(self):
        b = self.bag
        for poly, floor, tile, bars, wide in ((self.grille, .050, 'piano', *self.D['grille_bars']), (self.mouth, .060, 'trim', *self.D['mouth_bars'])):
            self.pit(poly, floor)
            self.slats(poly, bars, [(-wide, -.018), (wide * .8, -.018), (wide, .002), (wide * .3, .008), (-wide * .6, .004)], tile)
        # Bright frame round the upper grille.
        P, N = self.line3(self.grille, .030)
        for s in (1, -1):
            b.sweep('chrome', P * [s, 1, 1] + N * [s, 1, 1] * -.001, [(-.0075, -.010), (.0075, -.010), (.0070, .002), (.004, .0045), (-.004, .0045), (-.0070, .002)], N * [s, 1, 1], caps=False)
        # Fog lamps in black corners.
        n0 = len(b.items)
        x, z, r = self.D['fog_eye']
        q = self.shrink(resample(self.fog, .02, True), .001)
        h = self.hole(x, z, r)
        self.patch(q, 'trim', self.bowl_depth(q, .030, .03, .002), .02, [('hole', h, True)], [(h.mean(0), dict(tile='gap', drop=True))], side=(1,))
        P = Sheet(self.low, .030).at(*h.T); y = P[:, 1].max()
        self.tubular((x, y, z), (0, -1, 0), r, .035, collar=(y - P[:, 1].min()) * .8)
        y0 = P[:, 1].min() - .001
        b.put((x, y0, z), basis_from((0, -1, 0))); b.turned('lens', [(r - .001, -.004), (r - .003, .003), (r * .56, .007), (0, .008)], 28, crease=1.); b.put()
        b.mirror(n0)

    def strip3(self, q, tile, prof, lift=0., step=.03, both=True, taper=(0, 0), uv=None):
        """taper: over how many metres the strip grows from nothing at its first and at its last end."""
        P, N = self.line3(q, step)
        n0 = len(self.bag.items)
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); k = np.ones(len(P))
        for t, e in zip(taper, (d, d[-1] - d)):
            if t: k *= np.clip(e / t, .12, 1) ** .6
        self.bag.sweep(tile, P + N * lift, prof, N, scale=k, uv=uv)
        if both: self.bag.mirror(n0)

    def trims(self):
        L, b, d = self.draw_line, self.bag, self.D
        number, front, rear = d['plate']
        # Rubber at the foot of the side glass, one piece on each door.
        prof = [(-.008, -.004), (.008, -.004), (.007, .005), (.002, .008), (-.006, .005)]
        for q, t in zip(d['belts'], d.get('belt_ends', [(0, 0)] * 9)): self.strip3(L(q, 0, False, [(0, len(q) - 1)] if len(q) > 3 else ()), d.get('belt_tile', 'trim'), d.get('belt_prof', prof), step=.055 if len(q) < 4 else .03, taper=t)
        # A bright line over the windows.
        for q in d.get('brows', ()): self.strip3(L(q, 0, False, [(0, len(q) - 1)]), 'chrome', [(-.0055, -.003), (.0055, -.003), (.0045, .003), (-.0045, .003)], step=.045)
        if 'rails' not in d and 'ditch' in d: self.strip3(self.ditch, 'trim', [(-.007, -.004), (.007, -.004), (.006, .002), (-.006, .002)], step=.05)
        # Sill, plates, handles.
        self.plate(number, self.nose_y(front) - .009, front, 0.0)
        if 'lock' in d:
            b.put((0, self.tail_y(d['lock']), d['lock']), basis_from((0, 1, .10))); b.turned('trim', [(.017, -.006), (.017, .003), (.014, .006), (.0095, .006), (.0085, .003), (0, .003)], 20); b.put()
        t = self.tail_y(rear + .006)
        self.plate(number, t - .022 + .010, rear, .02, front=False)
        self.grips()
        z, w = d['bar']
        x = np.linspace(-w, w, 21); g = self.low.seen(np.stack([np.abs(x) + 1e-4, np.full(21, z)], -1), 'r')
        X, N = self.low.at(*g.T), self.low.normal(*g.T); X[:, 0] = x; N[:, 0] *= np.sign(x)
        b.sweep(d.get('bar_tile', 'chrome'), X, [(-.011, -.004), (.011, -.004), (.0095, .006), (.003, .010), (-.0095, .007)], N)
        for x in (-.16, .16): b.box('white', (x, t - .004, z - .030), (.05, .02, .008), .002)
        b.box('trim', (0, t - .006, z - .0285), (.24, .026, .012), .004)
        # Third brake light, aerial, exhaust.
        if 'pipe' in d: self.pipe(*d['pipe'])
        self.fin()

    def grips(self):
        b = self.bag; n0 = len(b.items)
        for y, z in self.D['handles']:
            # Bow over the pocket: feet on the skin at both ends, a thicker middle that stands 3 cm out.
            u = np.linspace(-1, 1, 13)
            yy = y + .012 + u * .108
            zz = z + .003 + .0035 * (1 - u * u) + .012 * u
            Q = self.low.at(*self.low.seen(np.stack([np.where(u < 0, y - .125, y + .150), zz], -1), 's').T)
            x = Q[:, 0] + .030 * (1 - np.abs(u) ** 3.6) ** .8 - .004
            path = np.stack([x, yy, zz], -1)
            t = np.linspace(0, 2 * np.pi, 12, endpoint=False)
            prof = np.stack([.0145 * np.sign(np.sin(t)) * np.abs(np.sin(t)) ** .75, .0065 * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** .8], -1)
            b.sweep(self.D.get('handle_tile', self.paint), path, prof, (1, 0, 0), scale=1 - .18 * np.abs(u) ** 4, uv=None if 'handle_tile' in self.D else self.plain_uv, crease=1.3)
        b.mirror(n0)

    def tail_y(self, z):
        q = self.low.seen([(.001, z)], 'r'); return float(self.low.at(*q.T)[0, 1])

    def nose_y(self, z):
        q = self.low.seen([(.001, z)], 'f'); return float(self.low.at(*q.T)[0, 1])

    def fin(self):
        y = self.D['fin']; z = float(self.roofline(0., y))
        def f(p):
            p = p.copy(); k = np.clip(p[:, 2] / .044, 0, 1); p[:, 0] *= 1 - .72 * k; p[:, 1] = p[:, 1] * (1 - .62 * k) + .030 * k; return p
        self.bag.blob(self.paint, (0, y, z), (.024, .070, .0495), (2, 2), (20, 12), warp=f, uv=self.plain_uv)

    def furniture(self):
        self.outside_mirrors()
        self.wipers(**self.D['wipers'])
        self.liner()

    def outside_mirrors(self):
        b = self.bag; n0 = len(b.items)
        a, d, h = .108, .062, .066
        C = np.array(self.D['mirror'])
        def shell(low):
            def f(p):
                p = p.copy()
                k = p[:, 1] > d * .35
                p[k, 1] = d * .35 + (p[k, 1] - d * .35) * .12
                x = p[:, 0] / a
                p[:, 2] *= 1 - .16 * np.clip(x, 0, 1) ** 2 - .10 * np.clip(-x, 0, 1)
                p[:, 2] += .010 * x
                p[:, 1] += .030 * np.clip(x, 0, 1) ** 2 + .008 * x
                if low is not None: p[:, 2] = np.minimum(p[:, 2], low) if low < 0 else np.maximum(p[:, 2], low)
                return p
            return f
        b.blob(self.paint, C, (a, d, h), (3.0, 3.0), (30, 16), warp=shell(None), uv=self.plain_uv)
        # Black foot of the shell; what of it would lie inside the painted part is left out.
        b.blob('trim', C + [0, .001, -.004], (a * 1.004, d * 1.01, h * 1.0), (3.0, 3.0), (28, 12), warp=lambda p, f=shell(None): np.where((f(p)[:, 2] < -h * .52)[:, None], f(p), f(p) * [.97, .97, .97]))
        P, N, t, F, p, k = b.items[-1]
        b.items[-1] = (P, N, t, F[(P[F][:, :, 2] < C[2] - .004 - h * .50).any(1)], p, k)
        M = np.stack([(-1, 0, 0), (0, 0, 1), (0, 1, 0)], -1).astype(float)
        o = oval((0, 0), a * .885, h * .84, 40, 0, 3.6); o[:, 1] *= 1 - .14 * np.clip(-o[:, 0] / a, 0, 1) ** 2; o[:, 1] -= .010 * o[:, 0] / a
        y = d * .35 + d * .65 * .12
        b.put(C + [.004, y + .012, 0], M); b.slab('trim', o * 1.045, .010, .003, .02, None, fill=.05)
        b.put(C + [.004, y + .0135, 0], M); b.slab('mirror', o * .97, .004, .001, .02, 'net', fill=.05); b.put()
        # Blinker in the shell and the foot on the sail of the door.
        u = np.linspace(.25, .93, 10)
        p = np.stack([a * u, -d * (1 - u ** 3) ** (1 / 3) + .030 * u ** 2 + .008 * u, .010 * u - .002], -1)
        b.sweep('amber', C + p * [1.006, 1.03, 1], [(-.0045, -.003), (.0045, -.003), (.004, .0022), (-.004, .0022)], np.stack([p[:, 0] * .5, p[:, 1] * 2, 0 * u], -1))
        foot = self.low.at(*self.flank([(C[1], C[2] - .038)]).T)[0]
        b.sweep('trim', [foot + [-.02, .004, .004], foot + [.02, .006, .002], C + [-.060, .008, -.040], C + [-.02, .008, -.045]], [(-.034, -.012), (.034, -.012), (.030, .010), (-.030, .010)], (0, 0, 1), crease=1.2)
        b.mirror(n0)

    def liner(self):
        """Headlining and pillar covers behind the glass, so that the roof has an inside."""
        sk = Lining(self.low, .020, *self.k['lining']) if 'lining' in self.k else Sheet(self.low, .020); sk.aspect = self.low.aspect
        va = float(self.low.row_v[self.k['cabin_rows'][0]])
        S = self.low.S
        border = np.array([(0, va), (S, va), (S, 1), (0, 1)])
        lines = [('print', np.clip(self.shrink(resample(p, .02, True), .004), [.001, 0], [S - .001, 1]), True) for p in self.panes]
        seeds = [(p.mean(0), dict(tile='gap', drop=True)) for p in self.panes]
        for q in (self.screen, self.rear):
            shut = q is self.rear and bool(self.D.get('rear_shut'))
            lines.append(('print', q, shut)); seeds.append((q.mean(0) if shut else q[len(q) // 2] * .3 + q.mean(0) * .7, dict(tile='gap', drop=True)))
        g = np.stack(np.meshgrid(np.linspace(.05, S - .05, 60), np.linspace(va, .97, 9)[1:], indexing='ij'), -1).reshape(-1, 2)
        n0 = len(self.bag.items)
        for side in (1, -1):
            carve(sk, lines, seeds, self.bag, side, step=.05, levels=g, border=border, own_kinds={'rim': (0, 0, .001), 'hole': (0, .001, .016)}, default=dict(tile='cloth'))
        for i in range(n0, len(self.bag.items)):
            # Below both screens lie the dashboard and the shelf, not the lining.
            P, N, t, F, p, k = self.bag.items[i]
            m = P[F].mean(1)
            z, a, b, x = self.D.get('shelf', (1.11, -.68, 1.18, .55))
            self.bag.items[i] = (P, N, t, F[~((m[:, 2] < z) & ((m[:, 1] < a) | (m[:, 1] > b) | (np.abs(m[:, 0]) < x)))], p, k)


def inside_poly(p, poly):
    from shapes import inside
    return inside(p, np.vstack([poly, [[-1e-3, poly[-1, 1]], [-1e-3, poly[0, 1]]]]))
