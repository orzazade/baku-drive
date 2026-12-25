"""Pieces the cathedral is put together from: windows with their hoods and grilles, piers with sunk panels, cross corbels, hanging colonnettes, round and keel-shaped gables,
chimneys, columns, crosses, onion domes. Local axes of mason.py: u to the right, d out of the wall, z up."""
import numpy as np
from math import pi, tau, sin, cos, radians, hypot
import mason as m, carve, finestone as fs, palazzo as p, painted
from mason import at, moulding, boxes, box, turned, tube, rect, arch, lin

STONE = np.array([.585, .492, .352]); GRANITE = np.array([.34, .290, .245]); GREEN = np.array([.028, .078, .050]); GILT = np.array([.88, .56, .17]); BRASS = np.array([.62, .36, .10])
IRON = np.array([.050, .034, .026]); PIPE = np.array([.20, .215, .225]); DARK = np.array([.012, .012, .014]); BRONZE = np.array([.10, .055, .028])
dice = np.random.default_rng(1909)


def start():
    global dice
    dice = np.random.default_rng(1909); m.rng = np.random.default_rng(1909); p.dress(STONE, wood=lin('4a2a1c'), iron=IRON, seed=1909); p.PANES = (6, 14, 22, 30)


def look(n, u, z, rng):
    """Shade of each block: most alike, now and then one more yellow or more grey, as after the last cleaning."""
    t = STONE*(1 + rng.normal(0, .045, n))[:, None]; k = rng.random(n); t[k < .13] *= (1.05, .98, .84); t[k > .90] *= (.90, .92, .95); return t, rng.normal(0, .0016, n)


def tone(k=1.): return STONE*k*(1 + dice.normal(0, .03))


def wall(u0, u1, z0, z1, d=0., holes=(), seed=1, **k): fs.wall(u0, u1, z0, z1, d, holes, look=look, seed=seed, **{**dict(length=(.45, 1.05), low=.30, high=.46, bevel=.004, sink=.005), **k})


def half(c, r, z, w=None, n=20, foot=0.):
    """A half round from right to left; foot: straight pieces under it."""
    a = carve.arc((c, z), r, 0, 180, n); return np.concatenate([[(c + r, z - foot)], a, [(c - r, z - foot)]]) if foot else a


def keel(c, r, z, tip=.12, n=22, foot=0.):
    """A half round that ends in a small point, as over all windows here."""
    a = carve.arc((c, z), r, 0, 180, n); x = (a[:, 0] - c)/r; a[:, 1] += tip*np.exp(-np.abs(x)/.16) - tip*np.exp(-1/.16); return np.concatenate([[(c + r, z - foot)], a, [(c - r, z - foot)]]) if foot else a


def band(outer, inner, d0, d1, t=None, **k):
    """A flat ring between two arches."""
    carve.plate(np.concatenate([outer, inner[::-1]]), [], d0, d1, **{**dict(bevel=.010, tone=tone() if t is None else t), **k})


def rays(c, z, r0, r1, n, d0, d1, fill=.56, a0=0., a1=180.):
    """The ring of small blocks inside an arch."""
    w = (a1 - a0)/n
    for i in range(n):
        a = radians(a0 + (i + .5)*w); h = radians(w*fill/2); q = [(c + r*cos(b), z + r*sin(b)) for r, b in ((r0, a - h), (r1, a - h), (r1, a + h), (r0, a + h))]; m.solid(q, d0, d1, tone=tone(1.02), back=False)


def strip(line, d0, d1, thick=.03, mat='HeroGold', t=GILT):
    """Sheet metal along the back of an arch or a gable, bent over its front edge."""
    carve.edge(line, [(-.022, d1 - .02), (-.022, d1 + .022), (thick, d1 + .022), (thick, d0), (-.022, d0)], 0., mat, t, shut=False, ends=True)


# --- iron -------------------------------------------------------------------------------------------------------------------------------------------------------
def wire(line, d, r=.011, n=5, t=IRON, mat='HeroPaint'): L = np.asarray(line, float); tube(np.column_stack([L[:, 0], np.full(len(L), d), L[:, 1]]), r, n, mat, t)


def grille(c, w, z0, z1, d):
    """Scrolls in two halves, mirrored, with a small cross in the middle."""
    h = z1 - z0; q = w/2
    wire([(c - q, z0), (c - q, z1)], d, .014); wire([(c + q, z0), (c + q, z1)], d, .014); wire([(c - q, z0), (c + q, z0)], d, .014); wire([(c - q, z1), (c + q, z1)], d, .014)
    curls = ((.20, .10, .19, 200, 1), (.24, .88, .20, 150, -1), (.30, .30, .15, 60, -1), (.30, .69, .15, -60, 1), (.36, .50, .085, 180, 1), (.10, .20, .07, 0, 1), (.10, .80, .07, 0, -1))
    for g in (-1, 1):
        for x, y, r, a, hand in curls: L = carve.curl((x*w, y*h), r*min(w, 1.2)/1.05, a, 1.25, 22, hand); L[:, 0] = c + g*L[:, 0]; L[:, 1] += z0; L[:, 0] = np.clip(L[:, 0], c - q, c + q); L[:, 1] = np.clip(L[:, 1], z0, z1); wire(L, d, .010, 4)
        t = np.linspace(0, 1, 14)
        for z_, s in ((z0, 1), (z1, -1)): wire(np.column_stack([c + g*(.02 + .40*w*np.sin(t*pi*.62)), z_ + s*h*.47*t]), d, .010, 4)
    for a in range(4): b = a*pi/2; wire([(c, z0 + h/2), (c + .085*cos(b), z0 + h/2 + .085*sin(b))], d + .008, .022, 5, IRON*1.6)
    wire([(c, z0), (c, z0 + h*.42)], d, .010, 4); wire([(c, z0 + h*.58), (c, z1)], d, .010, 4)


# --- stone ------------------------------------------------------------------------------------------------------------------------------------------------------
def shaft(u, d, z0, z1, r, cap=.42, ring=None, base=.18, n=16):
    """A round shaft with a cushion capital, a base and, if wanted, a ring where the ledge runs into it."""
    t = tone(); a = z1 - cap; k = [(r*1.35, z0), (r*1.35, z0 + base*.45), (r*1.18, z0 + base*.7), (r*1.02, z0 + base)]
    if ring: k += [(r, ring - .09), (r*1.28, ring - .07), (r*1.34, ring), (r*1.28, ring + .07), (r, ring + .09)]
    k += [(r*.97, a - .06), (r*1.22, a - .04), (r*1.22, a + .01), (r*1.0, a + .03), (r*1.06, a + .06), (r*1.38, a + cap*.42), (r*1.50, a + cap*.70)]; turned(u, d, k, n, False, tone=t)
    s = r*1.62; box(u - s, u + s, d - s, d + s, a + cap*.68, z1, tone=t, bevel=.012)


def dark_window(*a, **k):
    """A window of the kit with panes as dark as in the photographs: rooms without light behind them."""
    put = m.put
    def dim(mat, V, N, F, uv, tone, *r, **q): return put(mat, V, N, F, uv, np.array(tone)*.35 if mat == 'HeroPane' else tone, *r, **q)
    m.put = dim
    try: m.window(*a, **k)
    finally: m.put = put


def window(c, z0=3.56, z1=6.22, w=1.24, drain=True):
    """The large window: sill on stepped brackets, two columns, lintel, blind arch with a ring of blocks, gilt sheet over the arch, scrolled grille."""
    o = rect(c, w, z0, z1); p.reveal(m.grow(o, .0015), 0., .30); dark_window(o, -.20, cols=(.5,), bars=(.70,), frame=.07, sash=.055, wood=p.BROWN, kind=p.PANES); grille(c, w - .10, z0 + .06, z1 - .06, -.07); m.flat(rect(c, w + .02, z0 - .01, z1 + .01), -.279, 'HeroPaint', DARK)
    for g in (-1, 1): shaft(c + g*.92, .03, z0 + .01, 5.90, .125, .40, 4.45); box(c + g*.92 - .19, c + g*.92 + .19, -.02, .19, 5.90, 6.52, tone=tone(), bevel=.01)
    moulding([(c - 1.20, 0.), (c + 1.20, 0.)], [(0, 6.49), (.19, 6.50), (.21, 6.57), (.28, 6.61), (.31, 6.68), (.31, 6.76), (0, 6.785)])
    zc = 6.76; band(keel(c, 1.19, zc), half(c, .99, zc), 0., .19); rays(c, zc + .01, .82, .965, 15, 0., .12); band(half(c, .80, zc), half(c, .68, zc), 0., .07); strip(keel(c, 1.19, zc), -.01, .19, t=BRASS); carve.plate(half(c, .985, zc), [], 0., .012, bevel=0, tone=tone(.97))
    moulding([(c - 1.20, 0.), (c + 1.20, 0.)], [(0, z0 - .28), (.10, z0 - .27), (.13, z0 - .19), (.24, z0 - .14), (.29, z0 - .05), (.29, z0 - .01), (0, z0 + .012)])
    for g in (-1, 1): boxes([(c + g*.92, .10, z0 - .335), (c + g*.92, .065, z0 - .455)], [(.36, .24, .13), (.18, .17, .12)], tone=np.stack([tone(), tone()]), bevel=.008)
    return o


def panels(u0, u1, z0, z1, holes, d=.10, seed=0, corner=0):
    """A pier of smooth blocks that stands d out of the wall, with sunk panels in it. holes: (from, to) heights; the panels leave .17 at each side."""
    e = .17 if u1 - u0 < 1.3 else .24; H = [(u0 + e, u1 - e, a, b) for a, b in holes]; p.ash(u0, u1, z0, z1, d, H, length=2., high=.42)
    for a, b, c, f in H: carve.edge(rect((a + b)/2, b - a, c, f), [(-.045, -.055), (-.035, -.02), (.002, -.012), (.002, 0)], d, tone=tone(.98)); m.flat(rect((a + b)/2, b - a, c, f), d - .055, tone=tone(.98))
    for u, g in ((u0, -1), (u1, 1)):
        if g == corner: continue                # the pier round the corner closes it
        u -= g*.003; b = 0 if 8.7 < abs(u) < 8.9 else -.06; V = [(u, b, z0), (u, d, z0), (u, d, z1), (u, b, z1)]; m.put('HeroStone', V, [(g, 0, 0)]*4, [(0, 1, 2), (0, 2, 3)], np.array([(q[1], q[2]) for q in V])/m.TILE, tone(.95))


def corbels(us, d=0., up=0.):
    """The stepped, cross-shaped blocks under the main cornice."""
    us = np.asarray(us, float); n = len(us)
    if n: T = lambda: STONE*(1 + dice.normal(0, .03, n))[:, None]; o = np.ones(n); boxes(np.column_stack([us, o*(d/2 + .16), o*(9.835 + up)]), (.50, .34 + d, .135), tone=T(), bevel=.008); boxes(np.column_stack([us, o*(d/2 + .115), o*(9.70 + up)]), (.27, .27 + d, .15), tone=T(), bevel=.008)


def hanging(u, d=0., z0=8.12, z1=9.32):
    """A short column in the frieze that stands on a block with a point below."""
    t = tone(); m.solid([(u - .13, z0 + .16), (u, z0), (u + .13, z0 + .16)], d - .01, d + .17, tone=t, back=False); box(u - .17, u + .17, d - .02, d + .22, z0 + .16, z0 + .42, tone=t, bevel=.01); turned(u, d + .09, [(.085, z0 + .40), (.085, z1 - .34), (.108, z1 - .33), (.108, z1 - .29), (.088, z1 - .27), (.10, z1 - .22), (.135, z1 - .10)], 12, False, tone=t); box(u - .145, u + .145, d - .02, d + .215, z1 - .11, z1, tone=t, bevel=.008)


def frieze(u0, u1, n, d=0.):
    """Sunk panels between the ledge and the cornice."""
    if u1 - u0 < .3: return
    w = (u1 - u0)/n; carve.plate(rect((u0 + u1)/2, u1 - u0, 8.53, 9.33), [rect(u0 + w*(i + .5), min(w - .36, 1.0) if w > .7 else w*.55, 8.80, 9.20) for i in range(n)], d - .02, d + .045, bevel=.012, tone=tone())


def round_gable(c, r, d, z=10.47, deep=.55, metal=GREEN, mat='HeroPaint'):
    """A blind half round on the cornice (kokoshnik), three steps deep. Neighbours overlap: each stands a hair further out and lower than the next."""
    k = round(abs(c)*10) % 4; d += .003*k; e = .04 + .0025*k
    band(half(c, r, z, foot=e), half(c, r*.80, z, foot=e), d - .20, d); band(half(c, r*.80, z, foot=e), half(c, r*.60, z, foot=e), d - .28, d - .07); band(half(c, r*.60, z, foot=e), half(c, r*.42, z, foot=e), d - .36, d - .14); carve.plate(half(c, r*.43, z, foot=e), [], d - .5, d - .22, tone=tone(.9)); carve.plate(half(c, r - .012, z, foot=.03), [], d - deep + .006, d - .30, bevel=0, tone=STONE*.6, back=True)
    strip(half(c, r, z, foot=e + .00125), d - deep, d, .022, mat, metal)


def niche_gable(c, d=0.):
    """The keel-shaped gable that breaks the cornice, its ring of blocks and the tall blind niche under it."""
    z = 9.98; k = dict(foot=.34); band(keel(c, 1.17, z, .16, **k), half(c, .95, z, **k), 0., .52); band(half(c, .95, z, **k), half(c, .90, z, **k), 0., .40); rays(c, z, .74, .90, 13, 0., .30, .58); band(half(c, .74, z, **k), half(c, .60, z, **k), 0., .20); carve.plate(half(c, .89, z, foot=.335), [], -.01, .03, bevel=0, tone=tone(.97))
    strip(keel(c, 1.17, z, .16), -.9, .52, .03, 'HeroPaint', GREEN); carve.plate(keel(c, 1.158, z, .16), [], -.894, -.02, bevel=0, tone=STONE*.6, back=True)      # solid behind
    for g in (-1, 1): hanging(c + g*.60, 0., 8.12, 9.36); box(c + g*1.05 - .147, c + g*1.05 + .147, -.02, .396, 9.42, 9.66, tone=tone(), bevel=.02)
    o = arch(c, .40, 8.62, 9.50, 16); carve.edge(o, [(.0015, -.22), (.0015, 0)], 0., tone=tone(.95)); m.flat(m.grow(o, .006), -.215, tone=tone(.96)); return o


def cross_mark(c, z=6.45): boxes([(c, .02, z - .05), (c - .24, .02, z + .10), (c + .24, .02, z + .10)], [(.17, .10, 1.95), (.31, .10, .17), (.31, .10, .17)], tone=np.stack([tone()]*3), bevel=.012)


def chimney(x, y):
    """A square shaft with a small house of four keel-shaped gables on top. Laid in the axes of the whole church."""
    z0, z1 = 10.3, 12.82
    for k in range(4):
        with at(x, y, k): p.ash(-.46, .46, z0, z1, .46, ends=(2, 2), length=.7, high=.5)
    for k in range(4):
        with at(x, y, k):
            moulding([(-.46, .46), (.46, .46)], [(0, z1 - .02), (.05, z1), (.08, z1 + .06), (.17, z1 + .10), (.17, z1 + .17), (0, z1 + .20)], caps=False, mitre=-1); z = z1 + .20
            o = np.concatenate([[(.55, z)], keel(0, .545, z + .20, .20), [(-.55, z)]]); carve.plate(o, [arch(0, .30, z + .06, z + .20, 12)], .30, .55, tone=tone(), rim=False); m.flat(arch(0, .32, z + .02, z + .20, 12), .305, tone=tone(.55)); q = np.array(o, float)
            top = q[1:-1]; carve.edge(top, [(0, 0), (0, -.548)], .55, tone=STONE*.72, shut=False); carve.plate(keel(0, .532 - .003*k, z + .20 + .004*k, .19), [], -.53, .53, bevel=0, tone=STONE*.7) if k < 2 else None
    box(x - .5, x + .5, -y - .5, -y + .5, z1 - .05, z1 + .32, tone=STONE*.6, bevel=0)


# --- metal on top -----------------------------------------------------------------------------------------------------------------------------------------------
def skin(prof, w0, w1):
    """One slice of an onion between two directions (degrees from the front), for painted.scales. prof: (radius over the corners, z), from the foot up; it may swell and shrink."""
    P = np.array(prof, float); l = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; l /= l[-1]; a, b = [np.array([sin(radians(w)), cos(radians(w))]) for w in (w0, w1)]; mid = (a + b)/np.linalg.norm(a + b)
    def S(u, v):
        u, v = np.asarray(u, float), np.asarray(v, float); r, z = np.interp(v, l, P[:, 0]), np.interp(v, l, P[:, 1]); X = (a + (b - a)*u[:, None])*r[:, None]; e = .01; q = [np.interp(np.clip(v + s, 0, 1), l, P[:, i]) for i in (0, 1) for s in (-e, e)]; dr, dz = (q[1] - q[0])*cos(radians((w1 - w0)/2)), q[3] - q[2]
        N = np.column_stack([mid[0]*dz, mid[1]*dz, -dr]); return np.column_stack([X, z]), N/np.linalg.norm(N, axis=1)[:, None]
    return S


def smooth(prof, n=7):
    """More points on a line read off a photograph."""
    P = np.array(prof, float); t = np.arange(len(P)); f = [fs.smooth(np.column_stack([t, P[:, i]])) for i in (0, 1)]; T = np.linspace(0, len(P) - 1, (len(P) - 1)*n + 1); return np.column_stack([[f[0](v) for v in T], [f[1](v) for v in T]])


def scaled(prof, size, rib, start=22.5, t=GILT, n=8):
    """A closed body of n slices under gilt scales, with a double rib on every corner."""
    P = np.asarray(prof, float); g = np.gradient(P, axis=0); g /= np.hypot(*g.T)[:, None]; o = .041 if size[0] > .4 else .016; turned(0, 0, [(P[0, 0] - .06, P[0, 1] - .3)] + [(x - o*b, z + o*a) for (x, z), (a, b) in zip(P, g)], n, True, 'HeroGold', t*.55)
    for k in range(n):
        w = start + 360/n*k; painted.scales(skin(P, w, w + 360/n), size, t, 'HeroGold', even=.09, under=False, blunt=.06, lap=.5)
        for g in (-1, 1): a = radians(w) + g*rib*1.05/np.maximum(P[:, 0], .3); tube(np.column_stack([np.sin(a)*(P[:, 0] + .01), np.cos(a)*(P[:, 0] + .01), P[:, 1]]), rib, 6, 'HeroGold', t)


def cross(z0, z1, arm, r=.03, t=np.array([.42, .24, .10]), wires=()):
    """An iron cross of two thin rods with zigzag between, balls at the ends, a crescent below, rays round the middle. Looks to the front. wires: spots the stays run to."""
    c = z1 - (z1 - z0)*.30; g = lambda P, r_: tube(P, r_, 5, 'HeroGold', t); w = r*1.5
    for s in (-1, 1): g([(s*w, 0, z0), (s*w, 0, z1)], r*.42); g([(-arm, 0, c + s*w), (arm, 0, c + s*w)], r*.42)
    n = int((z1 - z0)/.12); g([(w*(-1)**i, 0, z0 + (z1 - z0)*i/n) for i in range(n + 1)], r*.3); n = int(2*arm/.12); g([(-arm + 2*arm*i/n, 0, c + w*(-1)**i) for i in range(n + 1)], r*.3)
    for u, z, q in ((0, c, 2.6), (-arm, c, 1.9), (arm, c, 1.9), (0, z1, 1.9)): carve.balls([(u, 0, z)], r*q, 8, 'HeroGold', t)
    for u, z, a in ((-arm, c, 180), (arm, c, 0), (0, z1, 90)):
        for b in (-60, 0, 60): q = radians(a + b); g([(u, 0, z), (u + r*4.6*cos(q), 0, z + r*4.6*sin(q))], r*.5)
    for i in range(16):
        if i % 4: q = tau*i/16; g([(0, 0, c), (r*7*cos(q), 0, c + r*7*sin(q))], r*.22)
    L = carve.arc((0, z0 + (z1 - z0)*.30), arm*.36, 200, 340, 12); g(np.column_stack([L[:, 0], 0*L[:, 0], L[:, 1]]), r*.45)
    for x, d, z in wires: tube([(arm*np.sign(x)*.98, 0, c - r*2), (x, d, z)], .009, 3, 'HeroPaint', DARK*2)


def onion(r, z0, z1, neck, t=GILT, n=24):
    """A small plain onion on its neck."""
    h = z1 - z0; turned(0, 0, [(neck, z0 - .02), (neck, z0 + h*.02)], n, False, 'HeroGold', t)
    P = smooth([(neck, 0.), (r*.86, .13), (r, .30), (r*.93, .48), (r*.66, .66), (r*.34, .80), (r*.15, .91), (r*.07, 1.)], 4); turned(0, 0, [(a, z0 + h*b) for a, b in P], 12, False, 'HeroGold', t)
