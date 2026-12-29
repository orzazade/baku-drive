"""Lamps, grilles and trim of cars of the years after 2015, all of them solid.

The game cannot draw a see-through lamp cover (only window glass), so no lamp has one. Its face is a dark, glossy plate a hair below the
skin that mirrors the sky as a cover would, and rooms with lenses and light guides of their own are sunk into it: real depth, no picture of it.
"""
import numpy as np
from cage import Sheet
from saloon import Saloon
from skin import resample, rounded, smooth, unit
from shapes import basis_from, centre_in, inside


def cut_by(item, d):
    """A part of the bag cut in two along the line where d, one number for every point, is nought: (where d > 0, where d < 0)."""
    P, N, t, F, kind, tile = item
    out = []
    for s in (1, -1):
        e = d * s; V = [P, N, t]; G = [F[(e[F] >= 0).all(1)]]; extra = [[], [], []]; k = len(P)
        for f in F[(e[F] > 0).any(1) & (e[F] < 0).any(1)]:
            ring = []
            for a, b in zip(f, np.roll(f, -1)):
                if e[a] >= 0: ring.append(a)
                if e[a] * e[b] < 0:
                    w = e[a] / (e[a] - e[b])
                    for x, y in zip(extra, V): x.append(y[a] * (1 - w) + y[b] * w)
                    ring.append(k); k += 1
            G.append(np.array([(ring[0], ring[i], ring[i + 1]) for i in range(1, len(ring) - 1)], int).reshape(-1, 3))
        G = np.vstack(G); A = [np.vstack([x, np.array(y).reshape(-1, x.shape[1])]) for x, y in zip(V, extra)]
        a = A[0][G]; G = G[np.linalg.norm(np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0]), axis=1) > 1e-9]
        u, G = np.unique(G, return_inverse=True)
        out.append((A[0][u], unit(A[1][u]), A[2][u], G.reshape(-1, 3), kind, tile))
    return out


class Fittings(Saloon):
    # --- lines on the car ------------------------------------------------------------------------------------------------
    def shifted(self, q, W, n=3):
        """Points of the plane moved by the vectors W along the skin."""
        r = np.asarray(q, float).copy()
        for _ in range(n):
            a, b, _ = self.low.frame(*r.T)
            A, B, C = (a * a).sum(1), (a * b).sum(1), (b * b).sum(1)
            x, y = (W * a).sum(1) / n, (W * b).sum(1) / n
            D = A * C - B * B
            r = np.clip(r + np.stack([(C * x - B * y) / D, (A * y - B * x) / D], -1), [0, 0], [self.low.S, 1])
        return r

    def band(self, q, half, step=.012):
        """Outline of a strip along a line; half: half its width, one number or one at each end."""
        q = self.even(q, step, False)
        P, N = self.low.at(*q.T), self.low.normal(*q.T)
        W = unit(np.cross(N, np.gradient(P, axis=0))) * np.linspace(*np.broadcast_to(half, 2), len(q))[:, None]
        return np.vstack([self.shifted(q, W), self.shifted(q, -W)[::-1]])

    def box_at(self, x, z, w, h, r=.008, view='f', lean=0.):
        """A rounded box as seen from the front or the back; lean: how far its upper edge stands further out."""
        p = rounded(np.array([(x - w, z - h), (x + w, z - h), (x + w + lean, z + h), (x - w + lean, z + h)], float), r)
        return self.low.seen(p, view)

    def shell(self, tile, rows, inside, uv=None, closed=False):
        """A sheet through rows of points that looks away from a point inside."""
        n = len(self.bag.items)
        self.bag.grid(tile, rows, uv, closed_v=closed)
        P, N, _, F, *_ = self.bag.items[n]
        a = P[F]; w = np.cross(a[:, 1] - a[:, 0], a[:, 2] - a[:, 0])
        if (w * (a.mean(1) - inside)).sum() < 0:
            del self.bag.items[n:]; self.bag.grid(tile, rows, uv, closed_v=closed, flip=True)

    # --- lamps -----------------------------------------------------------------------------------------------------------
    def plate_with(self, line, tile, rooms, gap=.0018, deep=.0015, step=.024, cuts=(), parts=(), rim=(0, .0014, .012), edge=(0, .0010, .007)):
        """The glossy face of a lamp. rooms: (outline, point inside) of what stays open in it; cuts and parts: seams and pieces of other looks."""
        q = self.shrink(resample(line, .010, True), gap)
        self.patch(q, tile, deep, step, [*cuts, *(('hole', o, True) for o, _ in rooms)], [*parts, *((c, dict(tile='gap', drop=True)) for _, c in rooms)],
                   rim=rim, side=(1,), own_kinds={'hole': edge})
        return q

    def lens_unit(self, room, at, r, deep=.040, view='f', tile='lampblack', ring='satin', lean=.12):
        """A room with a glass ball in a barrel: outline of the room, (x, z) of the ball, its radius."""
        foot, floor = self.chamber(room, deep, tile, .004, step=.05, fine=.016)
        w = 1 if view == 'r' else -1
        a = np.linspace(0, 2 * np.pi, 24, endpoint=False)
        P = self.low.at(*self.low.seen(np.stack([at[0] + r * np.cos(a), at[1] + r * np.sin(a)], -1), view).T)
        y = (P[:, 1] * w).min() - .004                                      # the ring lies just under the skin where that is lowest
        b = self.bag
        b.put((at[0], y * w, at[1]), basis_from(unit(np.array([lean, w, .0]))))
        b.turned(tile, [(r * 1.16, -deep * 1.2), (r * 1.10, -.004), (r * 1.06, -.001)], 28)
        b.turned(ring, [(r * 1.07, -.003), (r * 1.05, .0005), (r * .96, .0005), (r * .93, -.005)], 28, crease=.4)
        t = np.linspace(0, np.pi / 2, 6)
        b.turned('optic', [(r * .95 * np.cos(q), -.008 + r * .30 * np.sin(q)) for q in t], 28, crease=1.2)
        b.put()
        return room, centre_in(room)

    def ball(self, at, y, r, ring='chrome', view='f', lean=.12, long=.05, tile='lampblack'):
        """A glass ball in a bright ring on a dark barrel; y: how far back its ring stands."""
        w = 1 if view == 'r' else -1; b = self.bag
        b.put((at[0], y, at[1]), basis_from(unit(np.array([lean, w, .0]))))
        b.turned(tile, [(r * 1.20, -long), (r * 1.17, -.006), (r * 1.10, -.001)], 28)
        b.turned(ring, [(r * 1.11, -.003), (r * 1.08, .0010), (r * 1.00, .0012), (r * .95, -.004)], 28, crease=.4)
        t = np.linspace(0, np.pi / 2, 6)
        b.turned('glassball', [(r * .96 * np.cos(q), -.007 + r * .34 * np.sin(q)) for q in t], 28, crease=1.2)
        b.put()

    def ribs(self, room, floor, tile, step=.010, high=.012, half=.0022, view='f', lean=0.):
        """Upright ribs that fill a room from its lower to its upper edge, as moulded into a lens."""
        P = self.low.at(*room.T); s = self.low.at(*self.even(room, .004).T)
        q = self.even(room, .004); a, z = self.low.at(*q.T)[:, 0], self.low.at(*q.T)[:, 2]
        S = q[:, 0]
        n = max(2, int((P.max(0) - P.min(0))[:2].max() / step))
        for u in np.linspace(S.min(), S.max(), n + 2)[1:-1]:
            v = [q[i, 1] + (q[(i + 1) % len(q), 1] - q[i, 1]) * (u - S[i]) / (S[(i + 1) % len(q)] - S[i]) for i in range(len(q)) if (S[i] - u) * (S[(i + 1) % len(q)] - u) < 0]
            if len(v) < 2 or max(v) - min(v) < .004: continue
            t = np.linspace(min(v), max(v), 4); g = np.stack([np.full(4, u), t], -1)
            X, N = floor.at(*g.T), floor.way(g[:, 0])
            self.bag.sweep(tile, X + N * high, [(-half * 1.6, -high), (half * 1.6, -high), (half, 0), (-half, 0)], N, caps=False)

    def light_bar(self, q, half, tile='drl', high=.0016, step=.016):
        """A strip of light let into the face of a lamp."""
        q = self.even(q, step, False)
        P, N = self.low.at(*q.T), self.low.normal(*q.T)
        h = np.linspace(*np.broadcast_to(half, 2), len(q))
        self.bag.sweep(tile, P + N * (high - .0015), [(-1, -.004), (1, -.004), (1, -.0008), (.72, 0), (-.72, 0), (-1, -.0008)] * np.array([half if np.isscalar(half) else half[0], 1]), N,
                       scale=None if np.isscalar(half) else h / h[0])

    def groove(self, q, half, tile, guide, deep=.012, high=.007):
        """A long narrow room with a light guide at its bottom, as behind the red glass of a tail lamp."""
        o = self.band(q, half)
        foot, floor = self.chamber(o, deep, tile, .0014, step=.04, fine=.014)
        m = self.even(q, .022, False)
        self.loop(m[1:-1] if len(m) > 4 else m, guide, floor, high, half * .60, closed=False)
        return o, m[len(m) // 2]

    # --- faces: lamps, grilles, what hangs below --------------------------------------------------------------------------
    def headlamp(self):
        """An open room behind the outline: silver bowls, glass balls, an amber window, and the light strip along the lower edge."""
        n0, e = len(self.bag.items), self.D['eyes']
        q = self.shrink(resample(self.lamp, .008, True), .0016)
        L = lambda p, c=False: self.draw_line(p, .008 if c else 0, c)
        holes = [self.hole(x, z, r * e.get('loose', 1.24), 28) for x, z, r in e['balls']]
        lines, looks = [('hole', h, True) for h in holes], [(h.mean(0), dict(tile='gap', drop=True)) for h in holes]
        if 'split' in e: lines.append(('print', L(e['split']), False)); looks.append((self.spot_at(e['silver']), dict(tile='bezel')))
        if 'amber' in e: a = L(e['amber'], True); lines.append(('print', a, True)); looks.append((a.mean(0), dict(tile='amberdark')))
        foot, floor = self.chamber(q, e.get('deep', .026), e.get('tile', 'lampblack'), .008, rounds=e['bowls'], step=.04, fine=.012, lines=lines, regions=looks)
        for x, z, r in e['balls']: self.ball((x, z), self.low.at(*self.hole(x, z, r, 16).T)[:, 1].max() + e.get('sunk', .005), r, tile=e.get('tile', 'lampblack'))
        if 'tile' in e:                                                         # a silver lamp: a funnel from the floor down to the ring of the ball
            for h, (x, z, r) in zip(holes, e['balls']):
                P = floor.at(*h.T); a = unit(np.array([.12, -1, 0])); c = np.array([x, self.low.at(*self.hole(x, z, r, 16).T)[:, 1].max() + e.get('sunk', .005) + .003, z])
                Q = P - np.outer((P - c) @ a, a) - c
                self.funnel(P, c + Q * (r * 1.06 / np.linalg.norm(Q, axis=1))[:, None], e['tile'])
        for day in self.D.get('days', [self.D['day']] if 'day' in self.D else []):
            self.loop(self.draw_line(day, 0, False, [(0, len(day) - 1)]), 'dayoff', floor, .0205, .0050, closed=False)
        self.bag.mirror(n0)

    def rearlamp(self):
        """Red glass that stands a little proud, light guides in grooves, rooms with ribs. A lamp that runs over the edge of the lid is cut by it."""
        n0, rooms = len(self.bag.items), self.D['tail_rooms']
        L = lambda p: self.draw_line(p, 0, False, [(0, len(p) - 1)])
        def ribbed(p, tile, rib):
            o = self.draw_line(p, .007); foot, floor = self.chamber(o, .024, tile, .003, step=.05, fine=.014)
            self.ribs(foot, floor, rib, .0105, .013); return o, centre_in(o)
        line = resample(self.taillamp, .008, True)
        for part, k in zip(sorted(self.split(line, self.gate), key=lambda p: -p[:, 0].mean()) if 'lid' in rooms else [line], ('lid', 'side') if 'lid' in rooms else ('side',)):
            guides, ribs = rooms[k]
            self.plate_with(part, 'redglass', [self.groove(L(p), .0062, 'redbowl', 'redtube', .014, .011) for p in guides] + [ribbed(*r) for r in ribs],
                            gap=.0022, deep=-.0055, rim=(0, .0032, .019), edge=(0, .0012, .010), step=.022)
        if 'lid' in rooms:                                                      # behind the gap between the two halves
            g = resample(self.gate, .004)
            self.patch(self.band(g[inside(g, self.taillamp)], .009), 'gap', .012, .03, side=(1,))
        self.bag.mirror(n0)

    def mouths(self):
        """Grille and lower intake: mesh far back, slats before it, a frame; at the corners a framed pocket with a lens and a standing strip of light."""
        b, D = self.bag, self.D
        net = lambda P, N, q: np.stack([P[:, 0] / 1.24 + .5, np.clip((P[:, 2] - .28) / .66, 0, 1)], -1)
        self.pit(self.grille, .045, 'mesh', uv=net)
        bars, h = D['grille_bars']
        self.slats(self.grille, bars, [(-h, -.024), (h * .92, -.020), (h, .0040), (h * .84, .0070), (h * .30, .0052), (-h * .72, .0005), (-h, -.005)], D.get('slat_tile', 'slate'), .013, .002, 17)
        self.pit(self.mouth, .050, 'mesh', uv=net)
        bars, h = D['mouth_bars']
        self.slats(self.mouth, bars, [(-h, -.014), (h, -.014), (h, .002), (-h, .002)], 'trim', .020, .002, 11)
        self.rim_bar(self.grille, D.get('frame_tile', 'satin'), D.get('grille_frame', [(.0105, -.012), (.0105, .0005), (.0070, .0050), (-.0045, .0046), (-.0063, -.003), (-.0120, -.004), (-.0120, -.012)]), step=.05, closed=False)
        n0 = len(b.items)
        q = self.shrink(resample(self.fog, .012, True), .001)
        self.chamber(q, D.get('fog_deep', .040), 'trim', .010, D.get('fog_floor'), step=.05)
        if 'fog_eye' in D: x, z, r = D['fog_eye']; self.lens_in((x, z), r, .012)
        self.rim_bar(self.fog, 'piano', [(-.008, -.010), (.008, -.010), (.007, .002), (.0, .0045), (-.007, .002)], closed=True, both=False)
        if 'fog_strip' in D:
            x0, z0, z1, lean = D['fog_strip']
            z = np.linspace(z0, z1, 11); x = x0 + (z - z0) * lean
            g = self.low.seen(np.stack([x, z], -1), 'f'); P, N = Sheet(self.low, .012).at(*g.T), self.low.normal(*g.T)
            b.sweep('drl', P, [(-.0055, -.020), (.0055, -.020), (.0055, -.001), (.003, .001), (-.003, .001), (-.0055, -.001)], N)
        b.mirror(n0)

    def lens_in(self, at, r, back):
        """A round lamp that stands in a room, its glass `back` metres behind the skin."""
        P = self.low.at(*self.low.seen([(at[0], at[1])], 'f').T)[0]; b = self.bag
        b.put((at[0], P[1] + back, at[1]), basis_from(unit(np.array([.10, -1., 0]))))
        b.turned('trim', [(r * 1.14, -.05), (r * 1.12, .001), (r * 1.02, .002)], 26)
        b.turned('satin', [(r * 1.03, .001), (r * .97, .0015), (r * .92, -.004)], 26)
        t = np.linspace(0, np.pi / 2, 5)
        b.turned('glassball', [(r * .94 * np.cos(q), -.005 + r * .20 * np.sin(q)) for q in t], 26, crease=1.2)
        b.put()

    # --- mouths ----------------------------------------------------------------------------------------------------------
    def rim_bar(self, q, tile, prof, lift=0., step=.022, closed=False, both=True, turn=.12):
        """A frame round an opening, lying on its edge."""
        n0 = len(self.bag.items)
        q = self.follow(q, step, closed, turn)
        P, N = self.low.at(*q.T), self.low.normal(*q.T)
        self.bag.sweep(tile, P + N * lift, prof, N, closed=closed, caps=not closed)
        if both: self.bag.mirror(n0)

    def trims(self):
        """As on every saloon, and strips in the colour of the car that take the knocks, each with a bright line on its upper half."""
        super().trims()
        for q in self.D.get('strips', ()):
            q = self.draw_line(q, 0, False, [(0, len(q) - 1)] if len(q) > 2 else ()); h, t = self.D.get('strip', (.017, .011))
            self.strip3(q, self.paint, [(-h, -.004), (h, -.004), (h * .94, t * .45), (h * .70, t * .85), (0, t), (-h * .70, t * .85), (-h * .94, t * .45)], step=.05, uv=self.plain_uv)
            self.strip3(q, 'chrome', [(h * .20, t - .002), (h * .74, t * .75 - .002), (h * .70, t * .85 + .0018), (h * .26, t + .0018)], step=.05)

    # --- roof, tail, sides ---------------------------------------------------------------------------------------------------
    def rails(self, y0, y1, high=.036, half=.0125, tile='satin'):
        """Rails over the two seams of the roof, standing on their feet at both ends."""
        b = self.bag; n0 = len(b.items)
        q = resample(self.ditch, .004); Y = self.low.at(*q.T)[:, 1]
        y = y0 + (y1 - y0) * (1 - np.cos(np.linspace(0, np.pi, 24))) / 2
        q = np.stack([np.interp(y, Y, q[:, k]) for k in (0, 1)], -1)
        P, N = self.low.at(*q.T), self.low.normal(*q.T)
        u = np.abs(np.linspace(-1, 1, 400)); lift = high * (1 - np.interp((y - y0) / (y1 - y0) * 2 - 1, np.linspace(-1, 1, 400), u ** 7)) - .004
        X = P + np.array([.10, 0, 1.]) * lift[:, None]
        t = np.linspace(0, 2 * np.pi, 10, endpoint=False)
        prof = np.stack([half * np.sign(np.cos(t)) * np.abs(np.cos(t)) ** .7, .0085 * np.sign(np.sin(t)) * np.abs(np.sin(t)) ** .8], -1)[::-1]
        b.sweep(tile, X, prof, unit(N + [0, 0, 1.]), crease=1.2)
        # Rubber in the seam below, and the feet that close the ends.
        self.strip3(self.ditch, 'trim', [(-.007, -.004), (.007, -.004), (.006, .002), (-.006, .002)], step=.06, both=False)
        for i in (2, -3):
            b.blob('trim', P[i] + [.001, .012 * (1 if i > 0 else -1), .004], (.016, .050, .016), (2.6, 2.6), (14, 8))
        b.mirror(n0)

    def spoiler(self, y0, tip, x1, thick=.036, lift=.004, wall=.056, lamp=.15):
        """The roof drawn out over the rear screen: a hollowless wing whose side walls go on from the pillars.

        Every section across the car is one closed line: over the top, round the edge, down the wall, back underneath."""
        top = np.concatenate([np.linspace(0, .80, 9), [.88, .94, .965]]) * x1
        x = np.concatenate([top, x1 * np.array([.982, .994, 1., 1., .996, .975, .92]), x1 * np.linspace(.80, 0, 6)])
        k, n = len(top), len(x)
        base = np.concatenate([top, np.full(n - k - 6, top[-1]), x[-6:]])                # where each point stands on the roof
        slope = (self.roofline(0., y0 + .05) - self.roofline(0., y0)) / .05
        z0 = self.roofline(base, np.full(n, y0)) + lift
        end = tip - .045 * (x / x1) ** 2 - .030 * np.clip((np.abs(x) / x1 - .90) / .10, 0, 1) ** 2.2      # round corners seen from above
        rows = []
        for t in (0, .02, .15, .35, .55, .75, .9, .97, 1.):
            h, w = thick * (1 - .06 * t), wall * (1 - .34 * t) * min(1., .20 + t / .30)
            d = np.concatenate([np.zeros(k), [.0022, .0062, .0125, w * .75, w * .95, max(h, w * .98), max(h, w * .85)], np.full(6, h)])
            z = z0 + slope * (end - y0) * t - d
            m = z0 + slope * (end - y0) * t - h * .5
            if t == 0: z = z - .010
            rows.append(np.stack([x * (1 - .020 * t - .022 * max(0, 1 - t / .15) ** 2), y0 + (end - y0) * t, z + (m - z) * .10 * max(0, (t - .9) / .1) ** 2], -1))
        half = np.stack(rows)
        close = half[-1].copy(); close[:, 1] += .004; m = (z0 + slope * (end - y0)) - thick * .47
        close[:, 2] = m + (close[:, 2] - m) * .72; half = np.concatenate([half, close[None], (close * [1, 1, 0] + np.stack([0 * m, .0008 + 0 * m, m], -1))[None]])
        n0 = len(self.bag.items)
        self.shell(self.paint, half, half.mean((0, 1)) * [.5, 1, 1], self.plain_uv)
        self.bag.mirror(n0)
        # Third brake lamp in the hind face.
        X = np.linspace(-lamp, lamp, 13); y = np.interp(np.abs(X), np.abs(x[:k]), close[:k, 1]); z = np.interp(np.abs(X), np.abs(x[:k]), m[:k]) - .001
        self.bag.sweep('redglass', np.stack([X, y, z], -1), [(-.0075, -.004), (.0075, -.004), (.0068, .0016), (-.0068, .0016)], (0, 1, 0))

    def cheeks(self, line, wide=.085, tile='piano'):
        """Black blades beside the rear screen, from nothing at its foot to the full width under the spoiler."""
        n0 = len(self.bag.items)
        q = self.even(self.draw_line(line, 0, False, [(0, len(line) - 1)]), .03, False)
        P, N = self.low.at(*q.T), self.low.normal(*q.T); t = np.linspace(0, 1, len(q)) ** .8
        out = np.broadcast_to(unit(np.array([-.12, 1., -.10])), P.shape)       # they stand to the back rather than off the skin
        A, B = P + N * -.004, P + out * (wide * t)[:, None]
        side = unit(np.cross(np.gradient(P, axis=0), out)); w = .0055
        side *= np.sign(side[:, :1])
        rows = np.stack([A + side * w * 1.6, A * .4 + B * .6 + side * w * 1.2, B + side * w * .4, B - side * w * .4, A * .4 + B * .6 - side * w, A - side * w], 1)
        self.shell(tile, rows[:, :3], (A + B).mean(0) / 2 - side.mean(0) * .2)
        self.shell(tile, rows[:, 2:4], (A + B).mean(0) / 2)
        self.shell(tile, rows[:, 3:], (A + B).mean(0) / 2 + side.mean(0) * .2)
        self.bag.mirror(n0)

    def fin(self):
        """A small aerial like the back of a fish: steep behind, long before, round on top."""
        if 'rod' in self.D: return self.rod(*self.D['rod'])
        f = self.D['fin']
        y, high = f if np.ndim(f) else (f, .058)
        z = float(self.roofline(0., y))
        a = np.linspace(0, 2 * np.pi, 22, endpoint=False); rows = []
        for h in (-.12, 0, .06, .2, .4, .6, .78, .90, .965, .992, 1.):
            q = max(h, 0)
            lo, hi = -.082 + .092 * q ** .80, .052 - .010 * q + .012 * q ** 3      # front and hind edge at this height
            close = np.sqrt(max(0., 1 - max(0, (q - .72) / .28) ** 2.4)); w = (.021 * (1 - .80 * q ** .9) + .008 * np.exp(-q * 16)) * close
            m, l = (lo + hi) / 2, (hi - lo) / 2 * (.35 + .65 * close)
            rows.append(np.stack([w * np.sin(a) * (1 - .35 * np.cos(a)), y + m - l * np.cos(a) * -1, np.full(22, z + high * h) - .0], -1))
        t = self.D.get('roof_tile', self.paint)
        self.shell(t, np.stack(rows), np.array([0, y, z + high * .3]), self.plain_uv if t == self.paint else None, True)

    def wing_blinker(self, y, z):
        """A small orange window in a black frame on the wing."""
        for tile, k, prof in (('trim', 1.18, [(-.0135, -.003), (.0135, -.003), (.0120, .0030), (-.0120, .0030)]), ('amber', 1., [(-.0095, -.003), (.0095, -.003), (.0070, .0058), (-.0070, .0058)])):
            q = self.flank(np.stack([y + np.linspace(-.024, .024, 7) * k, np.full(7, z)], -1)); P, N = self.low.at(*q.T), self.low.normal(*q.T)
            self.bag.sweep(tile, P, prof, N, crease=.9)

    def rod(self, y, up, back):
        """A short rubber aerial on a round foot, leaning back."""
        z = float(self.roofline(0., y)); d = np.array([0, back, up]); p = np.array([0, y, z])
        self.bag.blob('trim', p + [0, .004, .002], (.017, .026, .013), (2, 2), (16, 8))
        t = np.linspace(0, 1, 7)[:, None]
        self.bag.sweep('trim', p + d * t, [(.0040 * np.cos(a), .0040 * np.sin(a)) for a in np.arange(8) * np.pi / 4], (1, 0, 0), scale=np.array([1.35, 1.1, 1, .95, .9, .85, .8]))

    def outside_mirrors(self):
        """Mirrors drawn by their outline from behind: a painted cap, a black lower half, the glass in its frame, a foot on the door."""
        b = self.bag; n0 = len(b.items)
        C = np.array(self.D['mirror'], float)
        # Outline (x outwards, z up) round C, clockwise as seen from behind the car.
        o = rounded(np.array([(-.112, -.060), (.082, -.068), (.121, -.030), (.114, .056), (.050, .082), (-.086, .074), (-.120, .022)]), [.030, .036, .050, .050, .12, .050, .045])
        o = resample(o, .012, True); m = np.array([.004, .004])
        rows = []
        for s in np.concatenate([1 - np.linspace(0, 1, 8) ** 1.6 * .97, [0.]]):
            p = m + (o - m) * s
            bulge = .092 * (1 - s ** 2.8) ** .60 * (1 - .22 * np.clip(p[:, 0] / .12, -1, 1))
            rows.append(np.stack([C[0] + p[:, 0], C[1] + .036 - bulge + .026 * np.clip(p[:, 0] / .12, 0, 1) ** 2, C[2] + p[:, 1]], -1))
        rows = np.stack(rows)
        # The cap ends at a seam; the lower part is black plastic.
        seam = lambda p: p[..., 2] - (C[2] - .026 + .10 * (p[..., 0] - C[0]))
        t = self.D.get('mirror_tile', self.paint)
        self.shell(t, rows, C + [0, .03, 0], self.plain_uv if t == self.paint else None, True)
        cap = b.items.pop(); b.items.append(cut_by(cap, seam(cap[0]))[0])
        self.shell('trim', rows, C + [0, .03, 0], None, True)
        cap = b.items.pop(); b.items.append(cut_by(cap, seam(cap[0]))[1])
        # Frame and glass on the back.
        R = rows[0]
        inner = lambda s, y: np.stack([C[0] + m[0] + (o[:, 0] - m[0]) * s, np.full(len(o), 0.) + R[:, 1] + y, C[2] + m[1] + (o[:, 1] - m[1]) * s], -1)
        self.shell('trim', np.stack([R, inner(.985, .004), inner(.94, .005), inner(.92, -.0045)]), C - [0, .03, 0], None, True)
        g = np.vstack([inner(.925, -.0035), inner(0, -.0035)[:1]]); k = len(o); i = np.arange(k)
        b.add(g, np.tile([0, 1., 0], (k + 1, 1)), np.stack([i, (i + 1) % k, np.full(k, k)], -1), 'mirror', uv=lambda P, N, q: np.stack([(P[:, 0] - C[0]) / .26 + .5, (P[:, 2] - C[2]) / .18 + .5], -1))
        if (np.cross(g[1] - g[0], g[k] - g[0])[1]) < 0:
            P, N, t, F, q, tile = b.items[-1]; b.items[-1] = (P, N, t, F[:, ::-1], q, tile)
        # Blinker along the seam (or on the wing, as on older cars), and the arm from the corner of the window.
        z0 = C[2] - .015
        x = np.linspace(.006, .100, 9)
        def front(xx, zz):
            """The point of the shell at this place, seen from the front."""
            d = np.linalg.norm(rows[:, :, [0, 2]] - np.array([C[0] + xx, zz]), axis=2); i, j = np.unravel_index(np.argmin(d), d.shape); return rows[i, j, 1]
        y = np.array([front(a, z0 + .10 * (a - .05)) for a in x]); y = np.polyval(np.polyfit(x, y, 3), x)
        X = np.stack([C[0] + x, y - .0015, z0 + .10 * (x - .05)], -1)
        N = unit(np.stack([np.gradient(y, x) * 1., np.full(9, -1.), 0 * x], -1))
        if 'blinker' in self.D: self.wing_blinker(*self.D['blinker'])
        else: b.sweep('amber', X, [(-.0032, -.004), (.0032, -.004), (.0024, .0014), (-.0024, .0014)], N)
        foot = self.low.at(*self.flank([(C[1] + .012, C[2] - .066)]).T)[0]
        A = np.array([foot + [-.03, .0, -.014], foot + [.012, -.002, .002], [(foot[0] + C[0] - .09) / 2, C[1] + .004, C[2] - .062], C + [-.085, .000, -.050], C + [-.045, 0, -.038]])
        t = np.linspace(0, 1, 9); w = np.linspace(0, 1, len(A)); A = np.stack([smooth(np.stack([w, A[:, k]], -1).tolist())(t) for k in range(3)], -1)
        a = np.linspace(0, 2 * np.pi, 14, endpoint=False)
        prof = np.stack([.040 * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .80, .0185 * np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .85], -1)[::-1]
        b.sweep('trim', A, prof, (0, 0, 1), scale=np.interp(t, [0, .3, 1], [1.10, 1., .86]), crease=1.3)
        b.mirror(n0)

    def silencer(self):
        """What hangs under the tail: the silencer across the car with its pipe, seen below the bumper."""
        b = self.bag
        b.blob('steel', (.12, 1.93, .300), (.34, .085, .062), (5, 2.2), (22, 10))
        b.tube('steel', [(.40, 1.94, .300), (.50, 1.97, .300), (.545, 2.01, .290), (.55, 2.045, .262)], .025, 12)
        for x in (-1, 1): b.tube('steel', [(.22 * x, 1.46, .285), (.45 * x, 1.42, .262), (.70 * x, 1.34, .270)], .019, 8)

    def rear_wiper(self, z=1.246):
        """z: height of the blade above the foot of the rear screen."""
        b = self.bag
        at = lambda x, z: (lambda q: (self.low.at(*q.T) * np.where(np.array(x) < 0, -1, 1)[:, None] ** np.array([1, 0, 0]), self.low.normal(*q.T) * np.where(np.array(x) < 0, -1, 1)[:, None] ** np.array([1, 0, 0])))(self.low.seen(np.stack([np.abs(x) + 1e-4, z], -1), 'r'))
        x = np.linspace(-.27, .10, 10); P, N = at(x, z + .012 * (x + .27))
        b.sweep('rubber', P + N * .005, [(-.004, -.004), (.004, -.004), (.002, .005), (-.002, .005)], N)
        b.sweep('trim', P + N * .012, [(-.006, -.004), (.006, -.004), (.004, .004), (-.004, .004)], N)
        x = np.linspace(.055, -.085, 7); P, N = at(x, np.linspace(z - .032, z + .002, 7))
        b.sweep('trim', P + N * np.linspace(.016, .024, 7)[:, None], [(-.008, -.005), (.008, -.005), (.006, .004), (-.006, .004)], N, scale=np.linspace(1.25, .7, 7))
        b.put(P[0], basis_from(N[0])); b.turned('trim', [(.019, -.008), (.018, .010), (.013, .016), (0, .017)], 18); b.put()
