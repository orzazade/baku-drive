"""What the cars of the years 1955 to 1990 share, on a cage: round lamps in bright rings, bumpers that are blades of chrome, quarter-lights
behind a thin bar, a gutter over the doors, rubber round the glass. Each car gives its net and its drawing D, as in saloon.py."""
import numpy as np
from cage import Opening, Sheet, flow, soften
from fittings import Fittings
from skin import resample, rounded, smooth, unit
from shapes import basis_from


def ease(t):
    t = np.clip(t, 0, 1); return t * t * (3 - 2 * t)


def longer(ya, yb, front, rear):
    """Nose and tail moved as they are, `front` and `rear` metres away from the axles: only the plain metal over the wheels is stretched."""
    def f(y):
        y = np.asarray(y, float)
        return y - front * ease((ya + .25 - y) / .66) + rear * ease((y - yb - .05) / .46)
    return f


FLAT = [(-1, -.004), (1, -.004), (.80, 1.), (-.80, 1.)]


class Period(Fittings):
    def draw_line(self, pts, r=0., closed=True, runs=()):
        """As in cage.py, but true to the drawing where the columns of the net lean: a straight side gets points of its own on the way,
        and a curve that lies in one view is bent in that view, before it goes onto the body."""
        pts, n = list(pts), len(pts); r = [r] * n if np.isscalar(r) else list(r); runs = list(runs)
        over = [a for a, b in runs if b >= n]
        if closed and over:                                                      # a curve past the end of the list: let it begin there
            s = over[0]; pts, r = pts[s:] + pts[:s], r[s:] + r[:s]; runs = [((a - s) % n, (a - s) % n + b - a) for a, b in runs]
        flat = {a: b for a, b in runs if len({pts[k % n][0] for k in range(a, b + 1)}) == 1}
        left = [(a, b) for a, b in runs if a not in flat]
        curved = {k for a, b in left for k in range(a, b)}
        P, R, at, i = [], [], {}, 0
        while i < n:
            at[i] = len(P); p = pts[i]
            if i in flat:
                m = flat[i] - i; d = flow(np.array([pts[k % n][1:] for k in range(i, i + m + 1)], float), 6)[:-1]
                P += [(p[0], float(u), float(v)) for u, v in d]; R += [r[i]] + [0] * (len(d) - 1); i += m; continue
            P.append(p); R.append(r[i]); q = pts[(i + 1) % n]
            if (closed or i + 1 < n) and i not in curved and p[0] == q[0] and n > 1:
                m = int(np.hypot(p[1] - q[1], p[2] - q[2]) / .025)
                for k in range(1, m): P.append((p[0], p[1] + (q[1] - p[1]) * k / m, p[2] + (q[2] - p[2]) * k / m)); R.append(0)
            i += 1
        at[n] = len(P)
        if not left and len({p[0] for p in P}) == 1 and any(R):                   # the corners are rounded in the view as well
            q = soften(np.array([p[1:] for p in P], float), {k: v for k, v in enumerate(R) if v > 0 and (closed or 0 < k < len(P) - 1)}, closed)
            P, R = [(P[0][0], float(u), float(v)) for u, v in q], 0
        return super().draw_line(P, R, closed, [(at[a], at[b]) for a, b in left])

    def line(self, p, r=0., closed=False, runs=None):
        return self.draw_line(p, r, closed, [(0, len(p) - 1)] if runs is None and not closed and len(p) > 2 else runs or ())

    def bright(self, q, half, high, tile='chrome', step=.03, closed=False, both=True):
        """A bright moulding, flat with sloping sides, along a line on the skin."""
        self.rim_bar(q, tile, [(-half, -.004), (half, -.004), (half * .92, high * .55), (half * .5, high), (-half * .5, high), (-half * .92, high * .55)], step=step, closed=closed, both=both)

    def on_top(self, x0, x1, y0, y1):
        """Bonnet and boot with the map of the roof; where the metal turns down at the end the map runs on along it instead of being drawn out."""
        z0 = float(self.low.at(*self.q([('t', .1, (y0 + y1) / 2)]).T)[0, 2]) - .05
        uv = lambda P, N, q: np.stack([.5 + P[:, 0] / 2.2, .5 + (P[:, 1] + np.sign(P[:, 1]) * np.clip(z0 - P[:, 2], 0, 1)) / self.Len / 1.22], -1)
        self.area(self.draw_line([('t', x0, y0), ('t', x1, y0), ('t', x1, y1), ('t', x0, y1)]), tile='roof', uv=uv)

    # --- cuts ------------------------------------------------------------------------------------------------------------
    def draw_face(self):
        D = self.D
        for q, r, runs, tile, sink, at in D.get('masks', ()):                    # bright or black panels across the nose
            self.piece(q, r, 'edge', closed=False, runs=runs); self.region(self.spot_at(at), tile=tile, sink=sink)
        for x, z, r in D.get('round', ()): self.piece(self.hole(x, z, r, 36), kind='edge', tile='gap', drop=True)
        for l in D.get('square', ()): self.piece(self.box_at(l['x'], l['z'], l['w'], l['h'], l.get('r', .02)), kind='edge', tile='gap', drop=True)
        self.grille = self.hole_of('grille', 'edge', closed=False) if 'grille' in D else None
        for p in D.get('slots', ()): self.piece(p, .008, 'edge', tile='gap', sink=.020)

    def draw_bonnet(self):
        p, r, runs = self.D['bonnet']
        self.bonnet = self.cut('gap', self.draw_line(p, r, False, runs), False)
        self.on_top(0, .2, *self.D['bonnet_at'])
        for p, r, runs in self.D.get('seams', ()): self.cut('gap', self.draw_line(p, r, False, runs), False)

    def draw_doors(self):
        """And doors that are a closed outline of their own."""
        super().draw_doors()
        for p, r, runs in self.D.get('doors', ()): self.cut('gap', self.draw_line(p, r, True, runs), True)

    def draw_screens(self):
        """Both screens stand in a thick rubber; no printed border in those years."""
        for name, view, k in (('screen', 'f', 0), ('rear', 'r', 1)):
            p, r = self.D['screen' if not k else 'rear_screen']
            shut = bool(k and self.D.get('rear_shut'))                                # a window in each hind door, not one across the middle
            q = self.draw_line(p, r, shut); self.cut('seal', q, shut); setattr(self, name, q)
            self.region(self.spot_at((view, .4 if shut else .2, self.D.get('clear', (1.15, 1.15))[k])), tile=('windscreen', 'oldglass')[k], sink=.004, rim='glassrim')

    def draw_roof(self):
        """The roof in one piece. Guide lines beside the rail, where the metal turns from the gutter into the flat, so that it mirrors cleanly."""
        super().draw_roof()
        c, S = self.low.crown, self.low.S
        for d in (-.012, .0, .012, .026, .042, .060, .085, .12): self.lines.append(('crease', np.stack([np.linspace(.004, S - .004, 160), np.full(160, c + d)], -1), False))

    def draw_tail(self):
        D, L = self.D, self.draw_line
        p, r, runs = D['lid']
        self.gate = self.cut('gap', L(p, r, False, runs), False)
        if 'lid_at' in D: self.on_top(0, .2, *D['lid_at'])                       # a tailgate stands upright and has no map from above
        for p, r, runs in D.get('tail_seams', ()): self.cut('gap', L(p, r, False, runs), False)
        for p in D.get('vents', ()): self.piece(p, .008, 'edge', tile='gap', sink=.014)
        if 'flap' in D: self.k['only'] = {1: [('fine', L(D['flap'], .022), True)]}

    def arches(self):
        """The wheel houses are open below, and from the front one sees their outside under the apron: that gets a skin too."""
        n0 = len(self.bag.items); super().arches()
        z0 = self.k['tyre'][0]; R = self.arch + .012; half, deep = self.k.get('wings', (self.w, .38))          # a lorry is wider behind than over its front wheels
        for i, (y, low) in enumerate(list(zip((self.ya, self.yb), self.k.get('arch_low', (0, 0))))[:self.k.get('arches', 2)]):
            if isinstance(low, Opening): w = self.over_edge(low.ring(.012, 300, z0 - .10) + [y, 0], 120); w = [w[:46:5], w[-46::5]]
            else:
                w = []
                for a in ((-14, 40), (140, 194)):
                    t = np.radians(np.linspace(*a, 9)); w.append(np.stack([y - R * np.cos(t), z0 + R * np.sin(t) * np.where(np.sin(t) > 0, max(1., low / self.arch), 1)], -1))
            for p in w:
                rows = np.stack([np.column_stack([np.full(len(p), x), p]) for x in (half - .085, half - deep)])
                n = len(self.bag.items); self.shell('under', rows, np.array([half - .2, y, z0])); self.bag.mirror(n)

    # --- lamps -----------------------------------------------------------------------------------------------------------
    def fluted(self, r, z0, bulge, tile='reflector', flutes=17, dip=.62, wave=.42):
        """The face of an old head lamp: a glass dome with upright ribs, that mirrors as the silver bowl behind it does."""
        m, n = flutes * 4 + 1, 15
        x = r * .992 * np.linspace(-1, 1, m); v = np.linspace(-1, 1, n)
        X, V = np.meshgrid(x, v, indexing='ij'); Y = V * np.sqrt(r * r - X * X)
        P = np.stack([X, Y, z0 + bulge * (1 - (X * X + Y * Y) / r / r)], -1).reshape(-1, 3)
        N = unit(np.stack([-dip * X / r + wave * np.sin(np.arange(m) * np.pi / 2)[:, None], -dip * Y / r, np.ones(X.shape)], -1).reshape(-1, 3))
        i = np.arange((m - 1) * n).reshape(m - 1, n)[:, :-1].ravel()
        F = np.vstack([np.stack([i, i + n, i + n + 1], -1), np.stack([i, i + n + 1, i + 1], -1)])
        self.bag.add(P, N, F, tile)

    def beam(self, x, z, r, ring=.013, proud=.014, ahead=(.05, -1, 0), tile='chrome'):
        """A head lamp: ring, bright or black, and ribbed glass."""
        b, R = self.bag, r + ring
        P = self.low.at(*self.hole(x, z, R, 36).T); a = unit(np.array(ahead, float)); c = P.mean(0); d = (P - c) @ a
        t = np.percentile(d, 80) + proud
        b.put(c, basis_from(a))
        b.turned(tile, [(R, d.min() - .014), (R, t - .010), (R - .0025, t - .0035), (R - .0070, t), (R - .0115, t - .0030), (r - .0035, t - .0120), (r - .006, t - .020)], 44, crease=1.)
        self.fluted(r, t - .016, .016)
        b.put()

    def block(self, x, z, w, h, r=.02, ring=.007, proud=.006, ahead=(.03, -1, .02), tile='chrome', flutes=26, sunk=.012, back=.05):
        """A head lamp with corners: a frame, bright or black, and a ribbed glass behind its edge."""
        b = self.bag; a = unit(np.array(ahead, float)); up = unit(np.cross(a, [1, 0, 0])); up = up if up[2] > 0 else -up; M = np.stack([np.cross(up, a), up, a], -1)
        P = self.low.at(*self.box_at(x, z, w, h, r).T); c = P.mean(0); t = np.percentile((P - c) @ a, 80) + proud
        b.put(c, M)
        o = rounded(np.array([(-w, -h), (w, -h), (w, h), (-w, h)], float), r)
        b.sweep(tile, np.column_stack([o, np.full(len(o), t)]), [(-ring * .2, -back), (ring, -back), (ring, -.004), (ring * .7, 0), (0, 0), (-ring * .2, -.003)], (0, 0, 1), closed=True, crease=.9)
        m, n = flutes * 4 + 1, 15; u = w * .995 * np.linspace(-1, 1, m); v = np.linspace(-1, 1, n); q = max(r, .004)
        lim = (h - q + np.sqrt(np.maximum(q * q - np.maximum(np.abs(u) - (w - q), 0) ** 2, 0)))[:, None]
        Y = v * lim; X = np.broadcast_to(u[:, None], Y.shape)
        G = np.stack([X, Y, t - sunk + .010 * (1 - (X / w) ** 4) * (1 - (Y / h) ** 4)], -1).reshape(-1, 3)
        N = unit(np.stack([-.50 * X / w + .42 * np.sin(np.arange(m) * np.pi / 2)[:, None], -.55 * Y / h, np.ones(X.shape)], -1).reshape(-1, 3))
        i = np.arange((m - 1) * n).reshape(m - 1, n)[:, :-1].ravel()
        b.add(G, N, np.vstack([np.stack([i, i + n, i + n + 1], -1), np.stack([i, i + n + 1, i + 1], -1)]), 'reflector'); b.put()

    def proud(self, line, tile, high=.013, cuts=(), parts=(), frame='chrome', half=.0058):
        """A lens that stands on the panel in a bright frame."""
        q = self.shrink(resample(line, .007, True), .0004)
        self.patch(q, tile, -high, .020, cuts, parts, rim=(0, .0035, high + .006), side=(1,))
        if frame: self.rim_bar(q, frame, [(-half, -.004), (half, -.004), (half, high * .40), (half * .3, high * .62), (-half, high * .62)], step=.02, closed=True, both=False)

    def headlamp(self):
        n0, D = len(self.bag.items), self.D
        for l in D.get('round', ()): self.beam(*l, **D.get('beam', {}))
        for l in D.get('square', ()): self.block(**l)
        for p, r, tile, *frame in D.get('winkers', ()): self.proud(self.draw_line(p, r), tile, frame=frame[0] if frame else 'chrome')
        for y, z, r in D.get('repeaters', ()):
            q = self.flank([(y, z)]); P, N = self.low.at(*q.T)[0], self.low.normal(*q.T)[0]
            self.bag.put(P, basis_from(N)); self.bag.turned('chrome', [(r * 1.25, -.004), (r * 1.22, .003), (r, .005)], 20); self.bag.turned('amber', [(r * 1.02, .002), (r * .96, .009), (r * .6, .014), (0, .016)], 20, crease=1.2); self.bag.put()
        self.bag.mirror(n0)

    def rearlamp(self):
        n0 = len(self.bag.items)
        for p, r, runs, tile, cuts, parts, *frame in self.D['tails']:
            lines = [('print', self.line(c), False) for c in cuts]
            self.proud(self.draw_line(p, r, True, runs), tile, .020, lines, [(self.spot_at(a), dict(tile=t)) for a, t in parts], frame=frame[0] if frame else 'chrome')
        self.bag.mirror(n0)

    # --- grille, bumpers -------------------------------------------------------------------------------------------------
    def mouths(self):
        D, b = self.D, self.bag
        if self.grille is None: return
        self.pit(self.grille, .055, 'gap')
        bars, h = D['grille_bars']
        for x in D.get('grille_posts', ()):
            for s in (1, -1):
                q = self.low.seen([(x, z) for z in np.linspace(D['grille_z'][0], D['grille_z'][1], 5)], 'f'); P, N = self.low.at(*q.T), self.low.normal(*q.T)
                b.sweep('steel', (P - N * .022) * [s, 1, 1], [(-.0018, -.010), (.0018, -.010), (.0018, .006), (-.0018, .006)], N * [s, 1, 1], caps=False)
        if 'uprights' in D: self.uprights(*D['uprights'])
        self.slats(self.grille, bars, [(-h, -.022), (h, -.022), (h, -.002), (h * .5, .003), (-h * .5, .003), (-h, -.002)], D.get('bar_tile', 'chrome'), .006, .001, 17)
        self.rim_bar(self.grille, D.get('grille_rim', 'chrome'), D.get('grille_frame', [(.0085, -.012), (.0085, .002), (.0050, .0070), (-.0035, .0070), (-.0070, .002), (-.0075, -.014)]), step=.04, closed=False)

    def uprights(self, xs, z0, z1, half, depth, tile='chrome'):
        """Upright bars of a grille, bowed forward at half height. depth: how far the ends lie behind the skin."""
        b = self.bag; z = np.linspace(z0, z1, 7); u = np.linspace(-1, 1, 7)
        for x in xs:
            q = self.low.seen(np.stack([np.full(7, max(x, 1e-4)), z], -1), 'f'); P, N = self.low.at(*q.T), self.low.normal(*q.T).mean(0)
            P = P + N * (-depth + (depth + .004) * (1 - u ** 4))[:, None]
            for s in ((1, -1) if x > 1e-3 else (1,)): b.sweep(tile, P * [s, 1, 1], [(-half, -.012), (half, -.012), (half, -.001), (half * .45, .0035), (-half * .45, .0035), (-half, -.001)], N * [s, 1, 1], caps=False)

    def blade(self, z, path, high=.044, rubber=.016, horns=(), horn=(.026, .060, .021), stays=(.42,), tile='chrome', deep=.024, ends=0, strip='rubber', strip_at=0, strip_up=0, horn_tile=None):
        """A bumper: one pressed blade of chrome that stands off the body and runs round its corners, a rubber strip on it, horns, stays. ends: length of the black corners; strip, strip_at: what the strip is made of and how high it lies; strip_up: how far it turns to the sky."""
        b = self.bag
        p = np.array(path, float); p[:, 1] = self.real(p[:, 1]); way = np.sign(p[0, 1])
        half = resample(np.array(smooth_path(p)), .03); q = np.vstack([half[:0:-1] * [-1, 1], half])
        t = unit(np.gradient(q, axis=0)); N = np.stack([-t[:, 1], t[:, 0], 0 * t[:, 0]], -1) * -way * -1
        N *= np.sign((N[len(N) // 2] * [0, way, 0]).sum())
        X = np.column_stack([q, np.full(len(q), z)])
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]); e = np.minimum(d, d[-1] - d)
        k = .35 + .65 * np.sqrt(1 - (1 - np.clip(e / .05, 0, 1)) ** 2)
        h = high
        b.sweep(tile, X, [(-h * .94, -deep), (-h, -deep * .55), (-h * .93, -.002), (-h * .62, .0085), (-h * .30, .0115), (h * .30, .0115), (h * .62, .0085), (h * .93, -.002), (h, -deep * .55), (h * .94, -deep)], N, scale=k, crease=.9)
        if rubber:
            m = e > .06
            b.sweep(strip, X[m] + [0, 0, strip_at], [(-rubber, .006), (rubber, .006), (rubber * .85, .0185), (-rubber * .85, .0185)], unit(N[m] + [0, 0, strip_up]), crease=.9)
        if ends:
            m = np.nonzero(e < ends)[0]; g = high * 1.10
            for i in (m[m < len(q) // 2], m[m > len(q) // 2]):
                b.sweep('trim', X[i], [(-g, -deep - .004), (-g, .006), (-g * .72, .021), (g * .72, .021), (g, .006), (g, -deep - .004)], N[i], scale=.80 + .20 * np.sqrt(1 - (1 - np.clip(e[i] / .04, 0, 1)) ** 2), crease=.9)
        for x in horns:
            for s in (1, -1):
                i = np.argmin(np.abs(q[:, 0] - s * x)); w, g, f = horn
                b.blob(horn_tile or tile, X[i] + N[i] * .004, (w, f, g), (2.6, 3.4), (18, 12))
                b.box('rubber', X[i] + N[i] * (f + .001), (w * .80, .012, g * 1.36), .005, 2)
        for x in stays:
            for s in (1, -1):
                i = np.argmin(np.abs(q[:, 0] - s * x)); b.box('under', X[i] - N[i] * .065, (.05, .10, .038), .004)

    # --- small parts -------------------------------------------------------------------------------------------------------
    def gate_mark(self, z):
        """The lock of the boot in a bright plate."""
        y = self.tail_y(z); b = self.bag
        b.put((0, y, z), basis_from((0, 1, .05)))
        b.turned('chrome', [(.019, -.006), (.019, .004), (.015, .009), (.010, .010), (.009, .006), (0, .006)], 22); b.box('gap', (0, 0, .007), (.0025, .011, .002), .0005); b.put()

    def pull(self, y, z, long=.086, high=.0205):
        """A door handle of the time: a bright frame let into the door, a flap in it that leaves a dark gap for the fingers."""
        b = self.bag; n0 = len(b.items)
        q = self.flank([(y, z)]); P, N, t, up = self.spot(self.low, q); up = np.cross(N, t); up = up if up[2] > 0 else -up
        b.put(P, np.stack([t, up, N], -1))
        o = rounded(np.array([(-long, -high), (long, -high), (long, high), (-long, high)], float), .010)
        b.sweep('chrome', np.column_stack([o, np.zeros(len(o))]), [(-.0055, -.004), (.0055, -.004), (.0045, .0045), (0, .0065), (-.0045, .0045)], (0, 0, 1), closed=True)
        b.slab('housing', o * .97, .001, .0004, .05, None, z=.0008)
        u = np.linspace(-1, 1, 9)[:, None]; w = np.linspace(-1, 1, 6)
        A = np.stack([np.stack([u[:, 0] * long * .90, np.full(9, high * (.05 + .72 * v)), .0055 + .0125 * (1 - np.abs(u[:, 0]) ** 5) * (1 - .55 * np.clip(v, 0, 1) ** 2)], -1) for v in w], 1)
        b.grid('chrome', A, flip=bool(np.cross(A[1, 0] - A[0, 0], A[0, 1] - A[0, 0])[2] < 0))
        L = A[:, 0]; b.grid('chrome', np.stack([L, L - [0, -.002, .009]], 1), flip=bool(np.cross(L[1] - L[0], [0, .002, -.009])[1] > 0))
        b.put(); b.mirror(n0)

    def lever(self, y, z, long=.150):
        """A door handle of the time: a slim bright grip on two feet, with a push button at its hind end."""
        b = self.bag; n0 = len(b.items)
        u = np.linspace(-1, 1, 15); q = self.flank(np.stack([y + u * long / 2, z + .002 * (1 - u * u)], -1)); P, N = self.low.at(*q.T), self.low.normal(*q.T)
        t = np.linspace(0, 2 * np.pi, 12, endpoint=False)
        prof = np.stack([.0085 * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** .8, .0052 * np.sign(np.sin(t)) * np.abs(np.sin(t)) ** .8], -1)
        b.sweep('chrome', P + N * (.004 + .028 * (1 - np.abs(u) ** 4.5))[:, None], prof, N, scale=1 - .25 * np.abs(u) ** 5, crease=1.2)
        for i, w in ((0, 1.), (14, 1.25)):
            b.put(P[i], basis_from(N[i], (0, 1, 0))); b.blob('chrome', (0, 0, .002), (.0105 * w, .021 * w, .0075), (2.4, 2.2), (16, 8)); b.put()
        b.put(P[14] + N[14] * .008, basis_from(N[14])); b.turned('chrome', [(.0085, -.004), (.0085, .007), (.0065, .010), (0, .0105)], 18); b.put()
        b.mirror(n0)

    def outside_mirrors(self):
        """A flat chrome mirror on a bent stalk, or the black box of the eighties on the corner of the window."""
        b, D = self.bag, self.D; n0 = len(b.items)
        if D.get('mirror_box'):
            a, d, h = D['mirror_box']; C = np.array(D['mirror'], float)
            def shape(p):
                p = p.copy(); k = p[:, 1] > d * .30; p[k, 1] = d * .30 + (p[k, 1] - d * .30) * .10; p[:, 1] += .16 * np.clip(p[:, 0], 0, 1); return p
            b.blob('trim', C, (a, d, h), (4.2, 3.4), (30, 16), warp=shape)
            o = resample(rounded(np.array([(-a, -h), (a, -h), (a, h), (-a, h)], float) * .86, h * .30), .010, True); t = unit(np.array([.16, -1, 0.])) * -1
            b.put(C + [0, d * .37 + .003, 0], np.stack([np.cross([0, 0, 1.], t), [0, 0, 1.], t], -1)); b.slab('mirror', o, .003, .001, .02, 'net', fill=.05); b.put()
            foot = self.low.at(*self.flank([D['mirror_foot']]).T)[0]
            b.sweep('trim', [foot + [-.015, 0, 0], foot + [.012, 0, 0], C + [-a * .80, .004, -h * .25]], [(-.030, -.016), (.030, -.016), (.026, .016), (-.026, .016)], (0, 0, 1), crease=1.2)
            b.mirror(n0); return
        C = np.array(D['mirror'], float); a, h = D.get('mirror_size', (.066, .042))
        o = resample(rounded(np.array([(-a, -h), (a, -h), (a, h), (-a, h)], float), min(a, h) * .62), .010, True)
        T = unit(np.array([-.16, 1., -.04])); M = basis_from(T)                                                       # the glass looks back and a little in
        b.put(C, M); s = np.sign(M[0, 0]); o = o * [s, 1]
        rows = []
        for k, y in ((1.05, .006), (1.09, .002), (1.09, -.006), (.98, -.017), (.75, -.025), (.4, -.029), (0., -.030)): rows.append(np.column_stack([o * k, np.full(len(o), y)]))
        g = np.stack(rows); i = len(b.items); b.grid('chrome', g, closed_v=True)
        P, N, _, F, *_ = b.items[i]; c = P[F]; w = np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0]); mid = P.mean(0)
        if (w * (c.mean(1) - mid)).sum() < 0: del b.items[i:]; b.grid('chrome', g, closed_v=True, flip=True)
        b.slab('mirror', o * 1.03, .003, .001, .02, 'net', z=.0035, fill=.05); b.put()
        foot = self.low.at(*self.flank([D['mirror_foot']]).T)[0]
        A = np.array([foot + [-.012, 0, 0], foot + [.030, -.004, .004], C + [-.030, -.030, -.030], C + [-.012, -.022, -.004]])
        w = np.linspace(0, 1, 4); t = np.linspace(0, 1, 9); A = np.stack([smooth(np.stack([w, A[:, k]], -1).tolist())(t) for k in range(3)], -1)
        b.tube('chrome', A, .0062, 10)
        N = self.low.normal(*self.flank([D['mirror_foot']]).T)[0]
        b.put(foot, basis_from(N)); b.turned('chrome', [(.017, -.004), (.017, .003), (.012, .007), (0, .008)], 18); b.put()
        b.mirror(n0)

    def flaps(self, y, wide=.19, high=(.13, .36), x=None):
        """A mud flap behind a wheel."""
        n0 = len(self.bag.items); x = (x or self.w - .115)
        self.bag.box('rubber', (x, y, sum(high) / 2), (wide, .007, high[1] - high[0]), .003); self.bag.mirror(n0)

    def trims(self):
        D, b = self.D, self.bag
        for q, half, high, *tile in D.get('mouldings', ()): self.bright(self.line(q), half, high, *tile)
        for (q, r, runs), tile in zip(D.get('frames', ()), D.get('frame_tiles', ('chrome',) * 9)): self.bright(self.draw_line(q, r, True, runs), D.get('frame_half', .0050), .0045, tile, closed=True)
        for q, r, half, high, tile in D.get('edges', ()): self.bright(self.draw_line(q, r, False), half, high, tile)
        for q, r in D.get('loops', ()): self.bright(self.draw_line(q, r), .0050, .006, closed=True)
        for q, shut in ((self.screen, False), (self.rear, bool(D.get('rear_shut')))): self.rim_bar(q, 'rubber', [(-.012, -.004), (.013, -.004), (.011, .0045), (.003, .0075), (-.008, .0055)], step=.022, closed=shut)
        if D.get('bright_screens'):
            for q in (self.screen, self.rear): self.rim_bar(q, 'chrome', [(-.0045, .003), (.0055, .003), (.0045, .0100), (-.0030, .0095)], step=.022)
        for q in D.get('bars', ()): self.bright(self.line(q), .0065, .009)
        for k in ('blade_front', 'blade_rear'):
            if k in D: self.blade(**D[k])
        number, (yf, zf, tf), (yr, zr, tr, *xr) = D['plate']
        self.plate(number, float(self.real(yf)), zf, tf); self.plate(number, self.tail_y(zr) + .004 if yr is None else float(self.real(yr)), zr, tr, front=False, x=xr[0] if xr else 0.)
        n0 = len(b.items)
        for p in D.get('pads', ()): self.proud(self.draw_line(p, .009), 'trim', .008, frame=None)            # black covers of the air inlets on the bonnet
        b.mirror(n0)
        if 'lock' in D: self.gate_mark(D['lock'])
        for y, z in D['handles']: getattr(self, D.get('grip', 'pull'))(y, z)
        for y, z in D.get('locks', ()):
            q = self.flank([(y, z)]); P, N = self.low.at(*q.T)[0], self.low.normal(*q.T)[0]
            for s in (1, -1): b.put(P * [s, 1, 1], basis_from(N * [s, 1, 1])); b.turned('chrome', [(.0105, -.003), (.0105, .003), (.008, .0045), (0, .0045)], 16); b.put()
        if 'pipe' in D: self.pipe(*D['pipe'])
        for f in D.get('flaps', ()): self.flaps(*f)
        for q in D.get('beams', ()): self.beam_axle(*q)
        for q in D.get('leaves', ()): self.leaves(*q)

    def beam_axle(self, y, z, r=.034, x=0., ball=.125):
        """The stiff axle of a high car, seen under it: a tube from wheel to wheel and the round case of its gears."""
        b = self.bag; e = self.w - .24
        b.tube('steel', [(-e, y, z), (0, y, z), (e, y, z)], r, 12)
        t = np.linspace(0, np.pi, 9)
        b.put((x, y, z), basis_from((0, -1, 0))); b.turned('steel', [(ball * np.sin(a) + 1e-4, -ball * .92 * np.cos(a)) for a in t], 20); b.put()

    def leaves(self, y, z, half, x, sag=.07, wide=.055, n=3):
        """A pack of leaf springs over an axle, the longest on top."""
        n0 = len(self.bag.items)
        for k in range(n):
            h = half * (1 - .24 * k); t = np.linspace(-1, 1, 13); mid = z + sag * (t * h / half) ** 2 - .011 * k
            ring = [(-1, -1), (1, -1), (1, 0), (-1, 0)]
            self.bag.grid('steel', np.stack([np.stack([np.full(13, x + a * wide / 2), y + t * h, mid + c * .010], -1) for a, c in ring], 1), closed_v=True, sharp=.6)
        self.bag.mirror(n0)


def smooth_path(p):
    """A smooth curve through a few points of a plan (x, y), from the middle outwards."""
    from cage import flow
    return flow(np.asarray(p, float), 14)
