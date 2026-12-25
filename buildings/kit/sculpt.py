"""Ornament carved from a height field: masks, scrolls, shells, leaves, lattices, laid flat on a wall or bent round an arch.

A `Relief` is a grid of heights over a wall. Where nothing is carved the grid lies a little behind the wall and is cut away, so only the figure itself
stands out of the plaster and its rim ends inside it: no slab round it, no edge to look past. Local axes as in mason.py: u right, v up, height out of the wall."""
import numpy as np
from math import cos, sin, pi, tau, hypot
import mason as m

SUNK = -.03                                     # where nothing is carved


class Relief:
    def __init__(self, u0, u1, v0, v1, step=.02):
        nu, nv = max(4, round((u1 - u0)/step)) + 1, max(4, round((v1 - v0)/step)) + 1; self.u, self.v = np.linspace(u0, u1, nu), np.linspace(v0, v1, nv)
        self.U, self.V = np.meshgrid(self.u, self.v); self.H = np.full(self.U.shape, SUNK); self.step = step

    def _in(self, a, b, c, d):
        """The part of the grid round a box: slices, or None if it lies outside."""
        i0, i1 = np.searchsorted(self.u, (a, b)); j0, j1 = np.searchsorted(self.v, (c, d)); i0, j0 = max(i0 - 1, 0), max(j0 - 1, 0); s = (slice(j0, j1 + 1), slice(i0, i1 + 1))
        return s if self.H[s].size else None

    def _up(self, s, h, on): self.H[s] = np.where(on, np.maximum(self.H[s], h), self.H[s])

    # --- shapes. `base`: how high above the wall the shape begins, high: how much it rises from there. flat: 0 round like a sausage, 1 a flat band with a soft edge
    def blob(self, u, v, ru, rv, high, base=0., turn=0.):
        r = max(ru, rv); s = self._in(u - r, u + r, v - r, v + r)
        if s is None: return self
        x, y = self.U[s] - u, self.V[s] - v; c, w = cos(turn), sin(turn); q = ((x*c + y*w)/ru)**2 + ((y*c - x*w)/rv)**2; self._up(s, base + high*np.sqrt(np.clip(1 - q, 0, 1)), q < 1); return self

    def limb(self, pts, r, high, base=0., flat=0., closed=False):
        """A thick line through pts. r: one half-width, or one for each point."""
        P = np.array(pts, float); P = np.concatenate([P, P[:1]]) if closed else P; R = np.broadcast_to(np.asarray(r, float), (len(P),)) if np.ndim(r) == 0 or len(r) == len(P) else np.append(r, r[0]); w = R.max()
        s = self._in(P[:, 0].min() - w, P[:, 0].max() + w, P[:, 1].min() - w, P[:, 1].max() + w)
        if s is None: return self
        U, V = self.U[s], self.V[s]; best = np.full(U.shape, 9.)
        for (a, b), (c, d), p, q in zip(P[:-1], P[1:], R[:-1], R[1:]):
            t = np.clip(((U - a)*(c - a) + (V - b)*(d - b))/max((c - a)**2 + (d - b)**2, 1e-12), 0, 1); best = np.minimum(best, np.hypot(U - a - t*(c - a), V - b - t*(d - b))/np.maximum(p + (q - p)*t, 1e-6))
        body = np.sqrt(np.clip(1 - best**2, 0, 1)); band = np.clip((1 - best)/.3, 0, 1); self._up(s, base + high*(body*(1 - flat) + band*flat), best < 1); return self

    def spiral(self, u, v, r, turns=1.6, width=.03, high=.03, base=0., start=0., way=1, shrink=.18, flat=.2, eye=True):
        """A volute that winds in from radius r at the angle `start`. Returns the outer end, so a stem can join it."""
        n = max(8, int(turns*22)); t = np.linspace(0, 1, n); a = start + way*t*turns*tau; q = r*(1 - (1 - shrink)*t); self.limb(np.stack([u + q*np.cos(a), v + q*np.sin(a)], 1), width*(1 - .45*t), high, base, flat)
        if eye: self.blob(u, v, r*shrink*1.25, r*shrink*1.25, high*1.35, base)
        return u + r*cos(start), v + r*sin(start)

    def leaf(self, u, v, long, wide, turn, high, base=0., curl=0., vein=.35):
        """A pointed leaf from its foot (u, v), with a groove along the middle. turn: which way it grows; curl: how much it bends on its way."""
        t = np.linspace(0, 1, 9); a = turn + curl*t; du = long/8; x = u + np.concatenate([[0], np.cumsum(np.cos(a[:-1])*du)]); y = v + np.concatenate([[0], np.cumsum(np.sin(a[:-1])*du)])
        self.limb(np.stack([x, y], 1), wide*np.sin(np.clip(t*.93 + .07, 0, 1)*pi)**.7 + wide*.06, high, base, .25)
        if vein: self.cut(np.stack([x, y], 1)[1:-1], wide*.22, high*vein)
        return self

    def fan(self, u, v, long, n, spread, turn, high, base=0., wide=None, dish=0., vein=.3):
        """Leaves or shell ribs from one foot, the middle one longest."""
        for k in range(n):
            f = (k/(n - 1) - .5)*2 if n > 1 else 0.; L = long*(1 - .22*f*f); self.leaf(u, v, L, wide or long*sin(spread/n)*.62, turn + f*spread/2, high*(1 - dish*(1 - abs(f))), base, 0., vein)
        return self

    def plate(self, poly, high, base=0., edge=.02):
        """A flat piece of any convex outline with a slanted edge."""
        p = np.array(poly, float); p = p if m.area(p) > 0 else p[::-1]; s = self._in(p[:, 0].min(), p[:, 0].max(), p[:, 1].min(), p[:, 1].max())
        if s is None: return self
        q = np.full(self.U[s].shape, 9.)
        for a, b in zip(p, np.roll(p, -1, 0)): t = (b - a)/max(np.linalg.norm(b - a), 1e-9); q = np.minimum(q, t[0]*(self.V[s] - a[1]) - t[1]*(self.U[s] - a[0]))
        self._up(s, base + high*np.clip(q/edge, 0, 1), q > 0); return self

    def ring(self, u, v, r, width, high, base=0., flat=0., n=28, squash=1., a0=0., a1=tau): t = np.linspace(a0, a1, n + 1); return self.limb(np.stack([u + r*np.cos(t), v + r*squash*np.sin(t)], 1), width, high, base, flat)

    def cut(self, pts, r, deep):
        """A soft groove, only where something is carved."""
        P = np.array(pts, float); w = 2.2*r; s = self._in(P[:, 0].min() - w, P[:, 0].max() + w, P[:, 1].min() - w, P[:, 1].max() + w)
        if s is None: return self
        U, V = self.U[s], self.V[s]; best = np.full(U.shape, 9.)
        for (a, b), (c, d) in zip(P[:-1], P[1:]): t = np.clip(((U - a)*(c - a) + (V - b)*(d - b))/max((c - a)**2 + (d - b)**2, 1e-12), 0, 1); best = np.minimum(best, np.hypot(U - a - t*(c - a), V - b - t*(d - b)))
        h = self.H[s]; self.H[s] = np.where(h > .004, np.maximum(h - deep*np.exp(-(best/r)**2), .003), h); return self

    def dent(self, u, v, ru, rv, deep):
        s = self._in(u - 2.2*ru, u + 2.2*ru, v - 2.2*rv, v + 2.2*rv)
        if s is not None: h = self.H[s]; self.H[s] = np.where(h > .004, np.maximum(h - deep*np.exp(-((self.U[s] - u)/ru)**2 - ((self.V[s] - v)/rv)**2), .003), h)
        return self

    def both(self, u=0.):
        """The higher of the two halves on both sides of the line u: carve the right half only, then call this."""
        d = 2*u - self.U; i = np.clip(np.round((d - self.u[0])/(self.u[1] - self.u[0])).astype(int), 0, len(self.u) - 1); ok = (d >= self.u[0] - 1e-6) & (d <= self.u[-1] + 1e-6); self.H = np.maximum(self.H, np.where(ok, self.H[np.arange(len(self.v))[:, None], i], SUNK)); return self

    def face(self, u, v, s, high, base=0., beard=False, fierce=0., crown=0):
        """A mask, s = half its height. It is made of the few big shapes that throw shadows: brow, sockets, nose, cheeks, lips."""
        q = lambda a, b: (u + a*s, v + b*s); B = base + high*.45
        self.blob(u, v, s*.74, s, high*.62, base); self.blob(*q(0, .42), s*.62, s*.46, high*.30, B); self.blob(*q(0, -.62), s*.34, s*.30, high*.40, B)
        for w in (-1, 1):
            self.blob(*q(w*.36, -.20), s*.26, s*.24, high*.34, B); self.dent(*q(w*.30, .10), s*.17, s*.12, high*.45); self.blob(*q(w*.30, .09), s*.12, s*.08, high*.22, base + high*.38)
            self.limb([q(w*.07, .16 + .02*fierce), q(w*.30, .30 + .06*fierce), q(w*.58, .20 + .16*fierce)], [s*.10, s*.10, s*.05], high*.40, B)
        self.limb([q(0, .26), q(0, -.06), q(0, -.17)], [s*.09, s*.11, s*.17], high*.62, B); self.dent(*q(-.09, -.24), s*.05, s*.04, high*.3); self.dent(*q(.09, -.24), s*.05, s*.04, high*.3)
        self.dent(*q(0, -.44), s*.24, s*(.06 + .10*fierce), high*(.35 + .5*fierce)); self.limb([q(-.24, -.38), q(0, -.33), q(.24, -.38)], s*.055, high*.42, B); self.limb([q(-.18, -.52 - .1*fierce), q(0, -.57 - .1*fierce), q(.18, -.52 - .1*fierce)], s*.065, high*.44, B)
        for k in range(crown): a = pi*(k + .5)/crown; self.blob(u + s*.78*cos(a), v + s*(.42 + .62*sin(a)), s*.20, s*.20, high*.62, base + high*.12); self.cut([(u + s*.66*cos(a), v + s*(.36 + .52*sin(a))), (u + s*.92*cos(a), v + s*(.46 + .76*sin(a)))], s*.05, high*.25)
        return self

    def lay(self, d, tone, mat='HeroStone', place=None, dark=.85, light=0., du=0., dv=0., rough=.0015, seed=1):
        """Puts the figure on the wall at depth d, moved by (du, dv). place: (u, v) -> (u, z) bends it, for friezes that follow an arch. dark: dirt in the hollows; light: rubbed edges."""
        H = self.H.copy(); r = np.random.default_rng(seed); H[[0, -1]] = SUNK; H[:, [0, -1]] = SUNK; on = H > SUNK*.5; near = on[:-1, :-1] | on[1:, :-1] | on[:-1, 1:] | on[1:, 1:]; nu = len(self.u)
        if not near.any(): return
        q = H + 0; e = (H > 0) & ((np.roll(H, 1, 0) < 0) | (np.roll(H, -1, 0) < 0) | (np.roll(H, 1, 1) < 0) | (np.roll(H, -1, 1) < 0)); q[e] = np.minimum(H[e], .6*H[e] + .002); H = q          # the rim leans back a little: fewer steps along slanting edges
        if rough: H = H + np.where(on, r.normal(0, rough, H.shape), 0)
        j, i = np.nonzero(near); a = j*nu + i; h = H.ravel(); w = np.abs(h[a] - h[a + nu + 1]) > np.abs(h[a + 1] - h[a + nu]); b, c = a[~w], a[w]          # each cell is folded along its flatter diagonal
        F = np.concatenate([np.stack([b, b + 1, b + nu + 1], 1), np.stack([b, b + nu + 1, b + nu], 1), np.stack([c, c + 1, c + nu], 1), np.stack([c + 1, c + nu + 1, c + nu], 1)]); X, Z = (self.U + du, self.V + dv) if place is None else place(self.U + du, self.V + dv); P = np.stack([X, d + H, Z], 2).reshape(-1, 3)
        g = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]]); g = np.where((g[:, 1] < 0)[:, None], -g, g); N = np.zeros_like(P)
        for k in range(3): np.add.at(N, F[:, k], g)
        N /= np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]; h = np.maximum(H, 0); k = max(1, round(.03/self.step)); wide = sum(np.roll(h, s, (0, 1)) for s in ((k, 0), (-k, 0), (0, k), (0, -k), (2*k, k), (-2*k, k), (k, -2*k), (-k, -2*k)))/8; hollow = np.clip((wide - h)/.016, -1, 1).ravel()
        C = np.asarray(tone, float)*(1 - dark*np.maximum(hollow, 0) + light*np.maximum(-hollow, 0))[:, None]; used, F = np.unique(F, return_inverse=True); F = F.reshape(-1, 3); o = r.random(2)*5
        m.put(mat, P[used], N[used], F, (np.stack([self.U.ravel(), self.V.ravel()], 1)[used] + o)/m.TILE, C[used])
