"""What the places of the east share: everything of `../north/kit.py` and `../places/stone.py`, told that this is the folder, and what glass towers need."""
import sys
from pathlib import Path
here = Path(__file__).resolve().parent
sys.path.insert(0, str(here))
import sites                                          # ours, before the ones beside the other kits
sites.centre = lambda p: tuple((min(q) + max(q))/2 for q in zip(*p))
sys.path += [str(here.parent/f) for f in ('north', 'places')]
import kit
from kit import *
here = Path(__file__).resolve().parent                # the star above brought the other folder's
sys.path.insert(0, str(here))                         # and our files first: other folders have files of the same name
kit.here = kit.workshop.root = here
FOOT = -3.
def paint(k): return (k, PAINT)
def pane_(k): return (k, PANE)
def mix(a, b, t): return ''.join('%02x' % round(int(a[i:i + 2], 16)*(1 - t) + int(b[i:i + 2], 16)*t) for i in (0, 2, 4))

GLAZE = 4
def glaze(k): return (k, GLAZE)
def big_glass(mats):
    """A fifth material for glass walls: smooth, without the curtains of the window pane. A model may still use only four."""
    n = 256; v, u = np.mgrid[:n, :n]/n; rng = np.random.default_rng(11)
    mat = mats[PAINT].copy(); mat.name = 'EastGlass'
    picture(mat, 'EastGlass', (236 + 9*np.sin(tau*u)*np.cos(tau*v) + rng.normal(0, 1.5, (n, n)))/255)
    b = mat.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .12; b.inputs['Metallic'].default_value = .25; mats.append(mat)

def grid(k, f, us, vs, flip=False):
    """A surface f(u, v) over two lists of steps; it looks to du x dv. `k` is a colour or k(i, j)."""
    p = [[f(u, v) for v in vs] for u in us]
    for i in range(len(us) - 1):
        for j in range(len(vs) - 1):
            q = [p[i][j], p[i + 1][j], p[i + 1][j + 1], p[i][j + 1]]
            m.face(k(i, j) if callable(k) else k, *(q[::-1] if flip else q))
def steps_(a, b, n): return [a + (b - a)*i/n for i in range(n + 1)]
def ring_(k, r0, z0, r1, z1, n, flip=False):
    """Band all round between two rings; r is a number or r(t). It looks outward when z rises, up when r shrinks."""
    f0, f1 = [(r if callable(r) else (lambda t, r=r: r)) for r in (r0, r1)]
    grid(k, lambda t, v: ((f1(t) if v else f0(t))*cos(t), (f1(t) if v else f0(t))*sin(t), z1 if v else z0), steps_(0, tau, n), (0, 1), flip)

def fit(k, p, out):
    """A face that looks the way of `out`, whatever way round its points came."""
    n = (Vector(p[1]) - Vector(p[0])).cross(Vector(p[2]) - Vector(p[0]))
    if n.length < 1e-6 and len(p) > 3: n = (Vector(p[2]) - Vector(p[0])).cross(Vector(p[3]) - Vector(p[0]))
    if n.length < 1e-6: return
    m.face(k, *(p if n.dot(Vector(out)) > 0 else p[::-1]))
