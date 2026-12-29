"""What the low two-door cars share: one long door on each side, and round tail lamps that stand each in an opening of its own."""
import numpy as np
from skin import unit, resample
from shapes import basis_from
from fast import Fast


def disc(x, z, r, n=28, v='r'):
    """A round opening as an outline."""
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    return [(v, float(x + r * np.cos(q)), float(z + r * np.sin(q))) for q in a], 0, ()


class Coupe(Fast):
    """D takes these too: tail_rounds, a list of (x, height, radius), the first of them also stands in D as tail; decks, louvres: openings over the engine and the blades across them; blinds: wide blades over the rear screen; outlets: openings in the foot of the tail;
    foot: a place on the edge below the valance that is black too, and a place on the valance under which it ends."""

    def draw_face(self):
        super().draw_face()
        self.rounds = [self.piece(*disc(*t)[:2], 'lamp', tile='gap', drop=True) for t in self.D.get('tail_rounds', ())[1:]]

    def draw_tail(self):
        super().draw_tail()
        if 'foot' in self.D:                                                    # the edge below the valance is black too, as far out as the valance goes
            at, end = self.D['foot']; s, v = self.spot_at(end); self.cut('fine', np.array([(s, v * t) for t in (1, .75, .5, .25, 0)]), False); self.region(self.spot_at(at), tile='clad')
        for p in self.D.get('decks', ()): self.piece(*p, 'edge', tile='gap', sink=.030, closed=False)           # openings over the engine
        self.outs = [self.piece(*p, 'edge', tile='gap', sink=.028) for p in self.D.get('outlets', ())]                      # where the hot air leaves, in the black foot of the tail

    def furniture(self):
        super().furniture()
        for q in self.outs: self.patch(self.inset(resample(q, .012, True), -.014)[0], 'gap', .034, .05)      # a dark sheet behind each outlet: no light comes through its rim
        for v in self.D.get('louvres', ()): self.blade(v, [(-.017, -.018), (.013, -.002), (.012, .003), (-.018, -.012)], 'piano', level=False, flip=True)
        for v in self.D.get('blinds', ()): self.blade(v, [(-.060, -.008), (.050, .008), (.048, .015), (-.062, -.001)], 'piano', level=False, flip=True)      # over the rear screen

    def rearlamp(self):
        if 'tail_rounds' not in self.D: return super().rearlamp()
        n0 = len(self.bag.items)
        for at in self.D['tail_rounds']: self.round_lamp(*at)
        self.bag.mirror(n0)

    def round_lamp(self, x, z, r):
        """From outside to inside: a dark collar, a ring of light under red glass, a second ring, and a domed middle."""
        b = self.bag; a = np.linspace(0, 2 * np.pi, 24, endpoint=False)
        P, N = (f(*self.low.seen(np.stack([x + r * np.cos(a), z + r * np.sin(a)], -1), 'r').T) for f in (self.low.at, self.low.normal))
        n = unit(N.mean(0)); c = P.mean(0); d = ((P - c) @ n).min()                       # it looks the way the skin looks, and its ring lies just under the skin
        b.put(tuple(c + n * d), basis_from(n)); m = 40
        b.turned('piano', [(r * 1.02, -.050), (r * .985, -.004), (r * .965, .0005), (r * .925, .0005), (r * .905, -.006)], m, crease=.4)
        b.turned('redglass', [(r * .910, -.006), (r * .885, .0015), (r * .80, .0040), (r * .70, .0040), (r * .685, .0010)], m, crease=.6)
        b.turned('redtube', [(r * .690, -.001), (r * .665, .0030), (r * .615, .0030), (r * .590, -.001)], m, crease=.8)
        b.turned('redbowl', [(r * .595, -.001), (r * .575, -.010), (r * .47, -.010), (r * .45, -.002)], m, crease=.5)
        t = np.linspace(0, np.pi / 2, 7)
        b.turned('redglass', [(r * .455 * np.cos(q), -.003 + r * .16 * np.sin(q)) for q in t], m, crease=1.2)
        b.put()
