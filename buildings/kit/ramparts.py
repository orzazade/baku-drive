"""What town walls need, on top of relief.py: teeth, loopholes one can look through, ends that grip into the next piece of wall."""
import numpy as np
import mason, relief
from relief import noise2


# --- reaching what was just laid ------------------------------------------------------------------------------------------------------------------
class Since:
    """Remembers how much lies in the store, so that what is laid afterwards can be bent, moved or opened."""
    def __init__(self): self.at = {k: (len(s['V']), len(s['F']), s['n']) for k, s in mason.store.items()}
    def parts(self):
        for k, s in mason.store.items():
            v0, f0, n0 = self.at.get(k, (0, 0, 0))
            if len(s['V']) <= v0 and len(s['F']) <= f0: continue
            for c in ('V', 'N', 'UV', 'C', 'J'):
                if len(s[c]) > v0: s[c][v0:] = [np.concatenate(s[c][v0:])]
            for c in ('F', 'W'):
                if len(s[c]) > f0: s[c][f0:] = [np.concatenate(s[c][f0:])]
            yield k, s, v0, f0, n0
    def move(self, f):
        """f(points) -> points, for all corners laid since."""
        for k, s, v0, f0, n0 in self.parts():
            if len(s['V']) > v0: s['V'][v0] = np.asarray(f(s['V'][v0].astype(float)), np.float32)


VOID = np.array([.012, .011, .010], np.float32)                 # relief.lay paints the back of a hole like this
def tunnel(mark, tone, reach=.35):
    """Opens the holes that were laid from both sides of a wall, half way each: takes away their backs and joins the two halves.
    A hole with no partner within `reach` stays a dark niche."""
    parts = [(s, v0, f0, n0, np.nonzero(np.abs(s['C'][v0] - VOID).max(1) < 1e-6)[0]) for _, s, v0, f0, n0 in mark.parts()]; count = [len(p[4]) for p in parts]
    if not sum(count): return
    P = np.concatenate([s['V'][v0][i] for s, v0, _, _, i in parts]).astype(float); N = np.concatenate([s['N'][v0][i] for s, v0, _, _, i in parts]); new = P.copy(); met = np.zeros(len(P), bool)
    for a in range(len(P)):                     # each corner goes half way to the nearest one that looks the other way
        o = np.nonzero((N@N[a]) < -.3)[0]
        if not len(o): continue
        r = np.linalg.norm(P[o] - P[a], axis=1); b = o[np.argmin(r)]
        if r.min() < reach: new[a] = (P[a] + P[b])/2; met[a] = True
    spot = {tuple(np.round(p*2000).astype(int)): q for p, q in zip(P[met], new[met])}; lo, hi = P.min(0) - .01, P.max(0) + .01
    for (s, v0, f0, n0, i), end in zip(parts, np.cumsum(count)):
        V, C, F = s['V'][v0], s['C'][v0], s['F'][f0]; open_ = np.zeros(len(V), bool); open_[i] = met[end - len(i):end]; gone = open_.copy()
        for a in np.nonzero(((V >= lo) & (V <= hi)).all(1))[0]:          # corners of mortar that lie on them go along
            t = spot.get(tuple(np.round(V[a].astype(float)*2000).astype(int)))
            if t is not None: V[a] = t; gone[a] = True
        inn = F - n0; ok = (inn >= 0).all(1); q = np.zeros(len(F), bool); q[ok] = gone[inn[ok]].all(1)          # the backs, and the mortar between them
        for k in range(0, len(P) - 3, 4):       # edges of stones that reach past the middle stay before it, or they would lie on those of the other half
            if not met[k:k + 4].all(): continue
            w = new[k:k + 4]; c = w.mean(0); n = N[k:k + 4].mean(0); n = n/np.linalg.norm(n); far = max(np.linalg.norm(w - c, axis=1).max(), np.linalg.norm(P[k:k + 4] - P[k:k + 4].mean(0), axis=1).max()) + .03; r = V - c; d = r@n; m = np.nonzero((d < -.0004) & (d > -.045) & ((r*r).sum(1) < far*far))[0]; V[m] -= (1.3*d[m, None]*n).astype(np.float32)
        C[open_] = np.asarray(tone, np.float32); s['F'][f0] = F[~q]; s['W'][f0] = s['W'][f0][~q]


def grip(zs, offs, x0, x1, reach=.8):
    """For Since.move: the ends of a wall from x0 to x1 are not cut off straight. Each course reaches offs[k] metres over the line or stays as much
    behind it, on both ends alike, so the next piece fits in between. zs: the heights of the courses."""
    zs, offs = np.asarray(zs), np.asarray(offs, float)
    def f(P):
        o = offs[np.clip(np.searchsorted(zs, P[:, 2]) - 1, 0, len(offs) - 1)]; w = np.zeros(len(P))
        if x0 is not None: w = np.maximum(w, np.clip((x0 + reach - P[:, 0])/(reach - .1), 0, 1))
        if x1 is not None: w = np.maximum(w, np.clip((P[:, 0] - x1 + reach)/(reach - .1), 0, 1))
        P[:, 0] += o*w; return P
    return f


def tooth(x, y0, y1, z, w=.72, h=.82, straight=.36, turn=None, look=None, seed=1, half=0, size=(8, 5), courses=3, mortar=(.3, .26, .2), mat='HeroStone', who='teeth', tone=(.4, .36, .28), point=.05):
    """One tooth of a wall: upright sides, then two bows that meet in a blunt point. y0..y1: front and back. half: -1 or 1 leaves only the half on that
    side. turn: a function that carries points (x, y, z) somewhere else, for round towers."""
    r = w/2; k = np.linspace(0, 1, 40); t = lambda q: np.clip((q - straight)/(1.02 - straight), 0, 1); wide = lambda q: .5*np.sqrt(1 - t(q)**2.1) + .5*(1 - t(q)**1.9)          # q: 0 at the foot, 1 at the point
    a, b = (-r, r) if not half else (-r, 0.) if half > 0 else (0., r); e = point*r; lo = [(a, y0), (b, y0), (b, y1), (a, y1)]; A, B = (-e, e) if not half else (-e, 0.) if half > 0 else (0., e); hi = [(A, y0), (B, y0), (B, y1), (A, y1)]
    path = relief.Path([(np.linspace(lo[i], lo[(i + 1) % 4], 5), np.linspace(hi[i], hi[(i + 1) % 4], 5)) for i in range(4)], lambda q: np.clip((1 - wide(np.clip((q - z)/h, 0, 1)))/(1 - point), 0, 1))
    mark = Since(); zs = z + h*np.linspace(0, .996, courses + 1); relief.lay(path, zs, lambda i, q, u: (.26, .52), look, (), seed, lambda q: size, wave=0., who=who, mortar=mortar, mortar_mat=mat); relief.lid(relief.lay.top, z + h, tone, mat, who=who)
    mark.move((lambda P: turn(P + [x, 0, 0])) if turn else (lambda P: P + [x, 0, 0]))
    if turn:                                       # the shading turns with it
        for k_, s, v0, f0, n0 in mark.parts(): V = s['V'][v0].astype(float); F = s['F'][f0] - n0; s['N'][v0] = relief.face_normals(V, F[(F >= 0).all(1)]).astype(np.float32)


def sag(P, x0, x1, amount=.05, salt=0):
    """Old walls are not flat: a slow swell in and out, nothing at the two ends."""
    w = np.clip(np.minimum(P[:, 0] - x0, x1 - P[:, 0])/1.5, 0, 1); return amount*w*2*(noise2(P[:, 0], P[:, 2], 3.1, 71 + salt) - .5)
