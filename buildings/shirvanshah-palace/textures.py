"""Makes textures/: smooth-dressed Absheron limestone with its brown skin, court paving and old steps, carved leaf work, door wood.
nice blender -b --factory-startup -P textures.py        nothing from outside goes in: all of it is made from noise and drawn lines"""
import sys, os
import numpy as np
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(here), 'kit'))
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=88: pictures.save(os.path.join(here, 'textures'), name, a, q)
half = lambda a: a.reshape(a.shape[0]//2, 2, a.shape[1]//2, 2, *a.shape[2:]).mean((1, 3))
cut = lambda a, lo, hi: np.clip((a - lo)/(hi - lo), 0, 1)
MEAN = .62                                     # how light the pictures are on average; build.py puts the shade of each stone on top
def color(name, g, warm, q=86): g = g/g.mean()*MEAN; save(name + '_color', enc(np.stack([g + warm, g, g - warm*1.7], 2)), q)
want = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ()

def ashlar(n=2048):
    """One picture covers 2.2 m. Fine shell grain, small pores in beds, faint strokes of the comb chisel, a skin that is brown in patches and worn through in others."""
    grain, crumb, lump = band(n, 300, 700, 1), band(n, 80, 220, 2), band(n, 14, 50, 3); beds = band(n, 6, 100, 4, 2.6, .2)
    pore = cut(band(n, 120, 260, 5, 1.2, .8), 1.75, 2.5)*cut(band(n, 3, 12, 6), -.5, .7); hole = cut(band(n, 34, 90, 7, 1.3, .7), 2.3, 2.9)*cut(band(n, 3, 9, 8), 0., .9); v, u = np.mgrid[:n, :n]/n
    way = band(n, 2, 5, 9) > 0; comb = np.where(way, np.sin(2*np.pi*(u*150 + v*90 + .5*band(n, 2, 9, 10)*.6)), np.sin(2*np.pi*(-u*130 + v*110 + .5*band(n, 2, 9, 11)*.6)))*cut(band(n, 3, 10, 12), -.2, 1.3)
    skin = cut(band(n, 3, 40, 13) + .35*crumb + .3*beds, -.3, 1.4); chip = cut(band(n, 20, 70, 14), 2.0, 2.6); pits = np.clip(.7*pore + hole, 0, 1)
    h = .30*grain + .55*crumb + .75*lump + .55*beds + .42*comb - 3.4*pore - 9*hole - 2.4*chip
    g = .80 + .034*grain + .040*crumb + .030*lump + .034*beds + .018*comb - .085*skin + .05*chip - .42*pits + .035*band(n, 2, 6, 15)
    color('ashlar', g, .016*skin + .006*band(n, 2, 9, 16)); save('ashlar_normal', normal(h, .17), 82); save('ashlar_orm', half(orm(1 - .7*pits, np.clip(.84 + .03*crumb - .05*skin + .1*pits, 0, 1))), 80)

def pave(n=1024):
    """Court paving and steps: the same stone walked smooth, with grit and dark spots. One picture covers 2.2 m."""
    grain, crumb, lump = band(n, 200, 420, 21), band(n, 50, 150, 22), band(n, 8, 30, 23); worn = cut(band(n, 3, 16, 24) + .3*lump, -.5, 1.2); spot = cut(band(n, 12, 60, 25), 1.5, 2.4); pit = cut(band(n, 60, 140, 26), 2.0, 2.8)
    g = .80 + .04*grain + .05*crumb + .035*lump + .05*worn - .16*spot - .28*pit; color('pave', g, .008*band(n, 2, 9, 27)); save('pave_normal', normal(.4*grain + .7*crumb + 1.1*lump - 4*pit, .13), 82); save('pave_orm', half(orm(1 - .5*pit, np.clip(.80 - .12*worn + .05*crumb, 0, 1))), 80)

class Lines:
    """Distance to drawn lines, less half their width; wraps round the edges. w, h: size of the tile in units."""
    def __init__(self, nx, ny, w=1., h=1.): self.S = np.full((ny, nx), 9., np.float32); self.w, self.h = w, h; self.y, self.x = np.mgrid[:ny, :nx].astype(np.float32); self.x *= w/nx; self.y *= h/ny; self.k = nx/w
    def soft(self, P, *w):
        """The same through few points, rounded."""
        P = np.asarray(P, float); Q = np.concatenate([[2*P[0] - P[1]], P, [2*P[-1] - P[-2]]]); t = np.linspace(0, 1, 7)[:, None]; out = [.5*(2*b + (c - a)*t + (2*a - 5*b + 4*c - d)*t**2 + (3*b - a - 3*c + d)*t**3)[:-1] for a, b, c, d in zip(Q[:-3], Q[1:-2], Q[2:-1], Q[3:])]; self.draw(np.concatenate([*out, P[-1:]]), *w)
    def draw(self, P, w0, w1=None, mid=None):
        P = np.asarray(P, float); n = len(P) - 1; W = np.linspace(w0, w0 if w1 is None else w1, n) if mid is None else mid*np.sin(np.pi*(np.linspace(0, 1, n)*.88 + .08))**.8 + w0
        for a, b, w in zip(P[:-1], P[1:], W):
            c = (a + b)/2; t = b - a; l = max(np.hypot(*t), 1e-9); t = t/l; r = int((l/2 + w + .012)*self.k) + 2; ny, nx = self.S.shape
            iy, ix = np.arange(int(c[1]*self.k) - r, int(c[1]*self.k) + r + 1) % ny, np.arange(int(c[0]*self.k) - r, int(c[0]*self.k) + r + 1) % nx; g = np.ix_(iy, ix)
            dx, dy = (self.x[g] - c[0] + self.w/2) % self.w - self.w/2, (self.y[g] - c[1] + self.h/2) % self.h - self.h/2; s = np.clip(dx*t[0] + dy*t[1], -l/2, l/2); self.S[g] = np.minimum(self.S[g], np.hypot(dx - s*t[0], dy - s*t[1]) - w)

def cut_in(name, L, deep, k, seed):
    """From drawn lines to flat carving: what is drawn stands, the ground is sunk."""
    S = L.S; ny, nx = S.shape; n = max(nx, ny); f = lambda *a: band(n, *a)[:ny, :nx]; S = S[::-1] if ny < nx else S; up = cut(-S, -.0018, .0040); vein = cut(-S, .0105, .0150); crumb, grain = f(60, 160, seed), f(180, 420, seed + 1)
    h = 22*up - 6*vein + .7*crumb + .4*grain; g = .47 + .43*up - .12*vein + .035*crumb + .03*grain + .03*f(2, 8, seed + 2); color(name, g, .010*(1 - up) + .005*f(2, 9, seed + 3)); save(name + '_normal', normal(h, k), 86); save(name + '_orm', half(orm(np.clip(.42 + .58*up, 0, 1), np.clip(.86 + .03*crumb, 0, 1))), 82)

def carved(n=1024):
    """Leaf work: spirals that turn against each other on a square net, split leaves on both sides of every stem, small flowers in the eyes. Covers 1.0 m."""
    L = Lines(n, n); rng = np.random.default_rng(3); q = .25
    def leaf(p, a, size, side, fat=.26):
        t = np.linspace(0, 1, 11); w = a + side*(t**1.4)*2.3; P = np.array(p) + np.cumsum(np.stack([np.cos(w), np.sin(w)], 1), 0)*size/11; L.draw(P, .002, mid=size*fat)
        w = a - side*(t[:7]**1.3)*1.6; P = np.array(p) + np.cumsum(np.stack([np.cos(w), np.sin(w)], 1), 0)*size*.55/7; L.draw(P, .002, mid=size*fat*.55)
    for i in range(2):
        for j in range(2):
            c = np.array([q + .5*i, q + .5*j]); sg = 1 if (i + j) % 2 else -1; t = np.linspace(0, 1, 60); a = sg*2*np.pi*1.72*t + np.pi*(.5*(i + j) + .25); r = .232*(1 - t)**.80 + .030; P = c + np.stack([r*np.cos(a), r*np.sin(a)], 1); L.draw(P, .0065, .0045)
            for k in range(3, 56, 4):
                d = P[k + 1] - P[k - 1]; g = np.arctan2(d[1], d[0]); s = 1 if (k//4) % 2 else -1; leaf(P[k], g + s*.55, (.142 - .0016*k)*rng.uniform(.92, 1.08), s)
            for k in range(6): b = 2*np.pi*k/6 + .3; L.draw([c + .010*np.array([np.cos(b), np.sin(b)]), c + .026*np.array([np.cos(b), np.sin(b)])], .009)
            e = P[0]; o = np.arctan2(*(e - c)[::-1]); leaf(e, o + .4, .13, 1); leaf(e, o - .4, .13, -1)          # where four fields meet
    for c in ((0, 0), (.5, .5), (.5, 0), (0, .5)):
        for k in range(8): b = np.pi*k/4 + np.pi/8; v = np.array([np.cos(b), np.sin(b)]); L.draw([np.array(c) + .012*v, np.array(c) + .030*v, np.array(c) + .044*v], .006, .012)
    cut_in('carved', L, 22, .11, 31)

def script(nx=2048, ny=512):
    """A line of tall slender letters on a ground of tendrils: a likeness of the writing, it cannot be read. The band is 1 high and 4 long."""
    L = Lines(nx, ny, 4., 1.); r = np.random.default_rng(8); x = .06; T = np.linspace(0, 1, 9)
    def bow(x0, w, deep, up=.12): t = np.linspace(0, np.pi, 14); return np.stack([x0 + w/2 - w/2*np.cos(t), .66 + deep*np.sin(t) - up*(t/np.pi)**3], 1)
    while x < 3.9:
        k = r.integers(0, 6)
        if k == 0: L.soft([(x, .13), (x + .012, .40), (x + .004, .67)], .034, .024); x += .125                                         # a tall stroke
        elif k == 1: L.soft([(x, .13), (x + .01, .66)], .034, .026); L.draw(bow(x + .01, .20, .20), .030, .016); x += .27                 # with a bowl
        elif k == 2: w = r.uniform(.12, .20); L.soft([(x, .60), (x + w/2, .69), (x + w, .62)], .028); L.soft([(x + w/2, .60), (x + w/2 + .01, .48)], .024, .012); L.soft([(x + w/2 - .02, .82), (x + w/2 + .02, .80)], .020); x += w + .05
        elif k == 3: a = np.linspace(0, 2*np.pi, 14); L.draw(np.stack([x + .06 + .055*np.cos(a), .56 + .055*np.sin(a)], 1), .020); L.draw(bow(x + .09, .17, .24), .028, .014); x += .27
        elif k == 4: L.soft([(x, .14), (x + .03, .45), (x + .13, .67)], .032, .024); L.soft([(x + .17, .13), (x + .14, .45), (x + .02, .67)], .032, .022); x += .25              # two strokes that cross
        else: L.soft([(x, .67), (x + .10, .70), (x + .21, .64)], .030, .022); L.soft([(x + .20, .64), (x + .13, .40), (x + .02, .34)], .026, .014); L.soft([(x + .04, .20), (x + .11, .16)], .020); x += .27
    for i in range(22):                             # a second line of small letters above and between the tall ones
        x = .05 + .178*i + r.uniform(-.02, .02); y = r.uniform(.24, .34); w = r.uniform(.09, .15); L.soft([(x, y), (x + w*.5, y + .055), (x + w, y - .01)], .017, .012); L.soft([(x + w*.7, y - .10), (x + w*.72, y + .02)], .016, .012)
        if r.random() < .6: L.draw([(x + w*.3, y - .06), (x + w*.42, y - .075)], .013)
    for i in range(16):                             # tendrils between and behind
        c = np.array([.12 + .25*i, r.uniform(.24, .80)]); sg = r.choice([-1, 1]); t = np.linspace(0, 1, 18); a = sg*2*np.pi*1.2*t + r.uniform(0, 6); q = .10*(1 - .7*t); L.draw(c + np.stack([q*np.cos(a), q*np.sin(a)], 1), .0085)
        for k in (2, 7, 12): d = a[k] + sg*1.6; P = c + np.array([q[k]*np.cos(a[k]), q[k]*np.sin(a[k])]); L.draw([P, P + .05*np.array([np.cos(d + .6), np.sin(d + .6)])], .016, .006)
    cut_in('script', L, 22, .13, 61)

def wood(n=512):
    v, u = np.mgrid[:n, :n]/n; fine, wide = band(n, 40, 200, 50, 1., 14.), band(n, 4, 24, 51, 1., 9.); seam = np.minimum(u*4 % 1, 1 - u*4 % 1) < .012; t = np.array([.62, .75, .55, .68])[(u*4).astype(int) % 4]
    g = np.clip(t + .06*fine + .07*wide, .1, 1)*(1 - .8*seam); save('wood_color', enc(np.stack([g, g*.95, g*.88], 2)), 86); save('wood_normal', normal(.5*fine + .5*wide - 6*seam, .06), 84); save('wood_orm', orm(1 - .6*seam, np.clip(.55 + .06*fine + .06*wide, 0, 1)), 80)

for f in (ashlar, pave, carved, script, wood):
    if not want or f.__name__ in want: f()
