"""What the seven places share: everything of `../north/kit.py` and `../places/stone.py`, told that this is the folder, and what mosques and gothic houses need: arches in walls, carving, turned shafts."""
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
    mat = mats[PAINT].copy(); mat.name = 'WideGlass'
    picture(mat, 'WideGlass', (236 + 9*np.sin(tau*u)*np.cos(tau*v) + rng.normal(0, 1.5, (n, n)))/255)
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

CARVE = 5
def carved(k): return (k, CARVE)
def ashlar(k): return (k, STONE)
def carving(mats):
    """A sixth material: stone cut into a net of eight-point stars, 5 m a tile. Drawn here, not from a photo."""
    n = 1024; v, u = np.mgrid[:n, :n]/n; rng = np.random.default_rng(23); x, y = u*8 % 1 - .5, v*8 % 1 - .5; a, b = np.abs(x), np.abs(y)
    star = np.maximum(np.maximum(a, b), (a + b)*.7071); star2 = np.minimum(np.maximum(a, b), (a + b)*.7071)
    line = np.minimum.reduce([np.abs(star - .40), np.abs(star2 - .27), np.abs(star - .12), np.abs(a - b)/1.414 + 9*(star < .27), np.minimum(a, b) + 9*(star < .40)])
    px = np.where(line < .032, 248, 208) - 16*((line > .032) & (line < .055)) + rng.normal(0, 3, (n, n))
    mat = mats[STONE].copy(); mat.name = 'StarCarving'; picture(mat, 'StarCarving', px/255); mats.append(mat)

def bow(a, b, spring, rise, n=12, k=.35):
    """An arch from left to right as (x, z). k = 0 is a half circle, 1 the gothic arch drawn from its two feet."""
    out = []
    for i in range(n + 1):
        c = -cos(pi*i/n); u = abs(c); out.append(((a + b)/2 + (b - a)/2*c, spring + rise*sqrt(max(0, (1 + k)**2 - (u + k)**2)/(1 + 2*k))))
    return out
def wider(arch, d):
    """The same arch `d` further out."""
    a, b, s, top = arch[0][0], arch[-1][0], arch[0][1], max(z for x, z in arch); return [((a + b)/2 + (x - (a + b)/2)*(1 + 2*d/(b - a)), s + (z - s)*(1 + d/(top - s))) for x, z in arch]
def archwall(k, x0, x1, z0, z1, arch, c, deep, soffit=None, back=None, y=0., floor=None):
    """A piece of wall with an arched opening that stands on c and goes `deep` in."""
    a, b, s = arch[0][0], arch[-1][0], arch[0][1]; side = soffit or k; i = y + deep
    for p in ((x0, a, z0, z1), (b, x1, z0, z1), (a, b, z0, c)):
        if p[1] - p[0] > .004 and p[3] - p[2] > .004: quad(k, *p, y)
    for p, q in zip(arch, arch[1:]): m.face(k, (p[0], y, p[1]), (q[0], y, q[1]), (q[0], y, z1), (p[0], y, z1))
    reveal(side, arch, c, y, deep, floor)
    if back: filled(back, arch, c, i)
def reveal(k, arch, c, y, deep, floor=None):
    """The inner sides of an arched opening."""
    a, b, s = arch[0][0], arch[-1][0], arch[0][1]; i = y + deep
    if s - c > .004: m.face(k, (a, y, c), (a, i, c), (a, i, s), (a, y, s)); m.face(k, (b, i, c), (b, y, c), (b, y, s), (b, i, s))
    for p, q in zip(arch, arch[1:]): m.face(k, (p[0], i, p[1]), (q[0], i, q[1]), (q[0], y, q[1]), (p[0], y, p[1]))
    if floor is not False: m.face(floor or k, (a, y, c), (b, y, c), (b, i, c), (a, i, c))
def filled(k, arch, c, y):
    a, b, s = arch[0][0], arch[-1][0], arch[0][1]
    m.face(k, *([(a, y, c), (b, y, c)] if s - c > .004 else []), *[(x, y, z) for x, z in arch[::-1]])
def archivolt(k, arch, c, d, y=0., depth=.15, legs=True):
    """A raised rim round an arched opening."""
    o = wider(arch, d); a, b = arch[0][0], arch[-1][0]
    if legs: strip(k, [(a, c)] + arch + [(b, c)], [(a - d, c)] + o + [(b + d, c)], y, depth)
    else: strip(k, arch, o, y, depth)
def bars(k, x0, x1, z0, z1, y, nx, nz, w=.06):
    """Flat window bars in front of a pane."""
    for i in range(nx + 1): x = x0 + (x1 - x0)*i/nx; quad(k, max(x0, x - w/2), min(x1, x + w/2), z0, z1, y)
    for i in range(nz + 1): z = z0 + (z1 - z0)*i/nz; quad(k, x0, x1, max(z0, z - w/2), min(z1, z + w/2), y - .004)
def archbars(k, arch, c, y, nx, nz, w=.07):
    """Bars inside an arched pane: the upright ones end on the arch."""
    a, b, s = arch[0][0], arch[-1][0], arch[0][1]
    def top(x):
        for p, q in zip(arch, arch[1:]):
            if p[0] <= x <= q[0]: return p[1] + (q[1] - p[1])*(x - p[0])/max(1e-6, q[0] - p[0])
        return s
    for i in range(1, nx): x = a + (b - a)*i/nx; quad(k, x - w/2, x + w/2, c, min(top(x - w/2), top(x + w/2)), y)
    for i in range(1, nz):
        z = c + (max(q[1] for q in arch) - c)*i/nz; e = [x for x in steps_(a, b, 40) if top(x) > z + w] if z > s else [a, b]
        if len(e) > 1: quad(k, min(e), max(e), z - w/2, z + w/2, y - .004)
    archivolt(k, wider(arch, -w*1.6), c, w*1.6, y, .03)
def turned(k, rings, n=24, flute=0., cap=True):
    """A turned shaft round zero from (z, radius) rings; `flute` cuts every second edge in."""
    at = lambda j, z, r: (r*(1 - flute*(j % 2))*cos(tau*j/n), r*(1 - flute*(j % 2))*sin(tau*j/n), z)
    for i, ((z, r), (t, q)) in enumerate(zip(rings, rings[1:])):
        for j in range(n):
            p = [at(j, z, r), at(j + 1, z, r), at(j + 1, t, q), at(j, t, q)]
            if r < .01: p = p[1:]
            elif q < .01: p = p[:3]
            m.face(k(i) if callable(k) else k, *p)
    if cap and rings[-1][1] > .01: m.face(k(len(rings) - 2) if callable(k) else k, *[at(j, *rings[-1]) for j in range(n)])
def crest(k, w, z, pitch=.8, h=.75, y=-.05):
    """A row of stone leaves on a cornice."""
    n = max(1, round(w/pitch)); s = w/n
    for x in row(w, n): both(k, *[(x + a*s, y, z + b*h) for a, b in ((-.3, 0), (.3, 0), (.42, .55), (0, 1), (-.42, .55))])
def ledge(w, z, sizes, y=0., x=0.):
    """A cornice from slabs: (colour, height, how far it comes out)."""
    for k, h, d in sizes: slab(k, x, y, z, w + 2*d, h, d); z += h
    return z
def ball(k, x, y, z, r, n=8):
    with frame(x, y): turned(k, [(z + r - r*cos(pi*i/4), max(.005, r*sin(pi*i/4))) for i in range(5)], n, cap=False)
