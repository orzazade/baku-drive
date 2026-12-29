"""What the fast cars wear on top of fittings.py: splitter, skirts, diffuser with its pipes, gills in the wing, lip on the boot, upright bars in the grille."""
import numpy as np
from skin import unit
from shapes import inside
from fittings import Fittings


class Fast(Fittings):
    """D takes these too: grille_posts, gills, slits, splitter, skirt, sill_line, lip_tail, pipes, fins, vanes."""

    def draw_face(self):
        super().draw_face()
        for p in self.D.get('gills', ()): self.piece(*p, 'edge', tile='piano', sink=.016)              # where the hot air leaves, behind the wheel
        for p in self.D.get('slits', ()): self.piece(*p, 'edge', tile='gap', sink=.030)               # upright slits at the corners

    def draw_doors(self):
        super().draw_doors()
        if 'sill_line' in self.D:                                               # below it the foot of the car is black, from wheel to wheel
            p = self.D['sill_line']; a = self.arch - .001; reach = lambda z: np.sqrt(a * a - (z - self.k['tyre'][0]) ** 2)
            ends = ('s', self.ya + reach(p[0][2]), p[0][2]), ('s', self.yb - reach(p[-1][2]), p[-1][2])
            self.cut('fine', self.draw_line([ends[0], *p, ends[1]], 0, False, [(0, len(p) + 1)]), False)
            self.region(self.spot_at(('s', 0, p[len(p) // 2][2] - .030)), tile='piano')

    # --- parts ----------------------------------------------------------------------------------------------------------------
    def blade(self, pts, prof, tile='piano', step=.05, level=True, flip=False, taper=0, sink=0.):
        """A blade along a line on the skin. prof: (up, outwards). level: it stands straight out instead of square to the skin."""
        q = self.draw_line(pts, 0, False, [(0, len(pts) - 1)])
        P, N = self.line3(q, step)
        if level: N = unit(N * [1, 1, 0])
        n0 = len(self.bag.items)
        prof = [(-a, b) for a, b in prof][::-1] if flip else prof
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        k = np.clip((d[-1] - d) / taper, .10, 1) ** .7 if taper else None               # it runs out towards its last end
        self.bag.sweep(tile, P - N * sink, prof, N, scale=k)
        self.bag.mirror(n0)

    def posts_in(self, poly, xs, half, tile='piano', below=.012):
        """Upright bars that follow the lean of the nose and end at the walls of the opening."""
        for x in xs:
            z = np.linspace(.15, 1.1, 191); p = self.low.seen(np.stack([np.full(191, max(x, 1e-4)), z], -1), 'f')
            z = z[inside(p, poly)]
            if len(z) < 4: continue
            z = np.linspace(z[0] + .002, z[-1] - .002, 9); p = self.low.seen(np.stack([np.full(9, max(x, 1e-4)), z], -1), 'f')
            X, N = self.low.at(*p.T), self.low.normal(*p.T); X[:, 0] = x; N = unit(N * [0, 1, 1])
            n0 = len(self.bag.items)
            self.bag.sweep(tile, X - N * below, [(-half, -.030), (half, -.030), (half * .75, .004), (0, .008), (-half * .75, .004)], N)
            if x > 0: self.bag.mirror(n0)

    def slats(self, poly, bars, *a, **k):
        if poly is self.grille and 'grille_posts' in self.D: self.posts_in(poly, *self.D['grille_posts'])
        else: super().slats(poly, bars, *a, **k)

    def under_tail(self):
        """Fins of the diffuser and the ends of the exhaust, each a wide tube with a rolled edge."""
        b = self.bag
        for x, z, high, long in self.D.get('fins', ()):
            y = self.tail_at(x, z)
            for s in ((1, -1) if x else (1,)): b.box('piano', (x * s, y - long * .5 + .012, z), (.009, long, high), .003)
        for x, z, r in self.D.get('pipes', ()):
            y = self.tail_at(x, z)
            for s in (1, -1): self.pipe(x * s, z, r, y + .012, 'chrome')

    def tail_at(self, x, z):
        q = self.low.seen([(max(x, .001), z)], 'r'); return float(self.low.at(*q.T)[0, 1])

    def furniture(self):
        super().furniture()
        D = self.D
        if 'splitter' in D: self.blade(D['splitter'], [(-.007, -.030), (.008, -.030), (.006, .034), (-.001, .042), (-.007, .040)])
        if 'skirt' in D: self.blade(D['skirt'], [(-.024, -.030), (.040, -.014), (.030, .010), (.004, .040), (-.010, .044), (-.024, .036)])
        if 'lip_tail' in D: self.blade(D['lip_tail'], [(-.016, -.004), (.018, -.004), (.004, .022), (-.003, .024), (-.007, .020)], level=False, flip=True, taper=.16)
        for v in D.get('vanes', ()): self.blade(v, [(-.0045, -.040), (.0045, -.040), (.0040, .002), (-.0040, .002)], 'trim', sink=.022)
        self.under_tail()
