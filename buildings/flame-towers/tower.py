"""One Flame Tower: rows of panes on three walls (two bulging sides, one hollow inner face), thin lines between them, the dark double line below the
crown, openings, LED bars, the fins along the edges and the tip. Local axes: x to the tip, y to the left, z up, zero at the foot (first-outlines.json)."""
import numpy as np
import mason, shape
import curtain as cw
from curtain import Wall, unit

STRIP = 1.05                   # height of the closed strip between two floors
CORE = 8                       # the cell of the picture of the panes that has its middle colour, for the closed skin behind them
LINE, LED = (.030, .036, .040), (.13, .125, .12)
# floor to floor; foot of the glass; `band` the dark double line below the crown (low, high); `mid`: which side has a second dark line half way up, and where;
# doors: openings in the band: wall, from, to (metres from the tip on a side, from the middle on the inner face); slits: small ones: wall, a0, a1, z0, z1
# floor: floor to floor; wide: width of a pane; both measured in photographs (README.md)
TOWERS = {
    'FlameSouth': dict(floor=4.55, wide=1.45, foot=-8., band=(144.4, 148.9), mid=('right', 81.), doors=(('left', 2.95, 5.75), ('left', 8.75, 11.55), ('left', 18.9, 21.7), ('inner', .05, 2.85)), slits=(('left', 1.6, 2.6, 108.6, 109.8),), seed=182),
    'FlameNorth': dict(floor=3.72, wide=1.60, foot=-16., band=(127.4, 131.8), mid=('left', 74.), doors=(('inner', -12.75, -9.65),), slits=(), seed=161),
    'FlameWest': dict(floor=3.78, wide=1.38, foot=-8., band=(124.0, 128.4), mid=('left', 71.), doors=(('inner', -13.75, -11.1), ('left', 24.9, 27.5)), slits=(('inner', -2.2, 2.4, 97.2, 97.8), ('inner', -3.4, -2.0, 156.2, 156.8), ('inner', 1.6, 3.0, 156.2, 156.8)), seed=165)}


def walls(name):
    H, foot = shape.HIGH[name], TOWERS[name]['foot']; Z = np.concatenate([np.arange(foot - .5, .88*H, .75), H - np.geomspace(.12*H, .02, 90)]); s = np.linspace(0, 1, 160)
    def side(k): return lambda z: np.stack([*shape.side(z/H, s[::-1], k), np.full(len(s), z)], 1)
    def inner(z): v = np.linspace(-1, 1, 80); return np.stack([*shape.inner(z/H, v), np.full(80, z)], 1)
    return dict(left=Wall(side(1.), Z, (.3, 1., .15)), right=Wall(side(-1.), Z, (.3, -1., .15)), inner=Wall(inner, Z, (-1., 0, .6), start='middle'))


def lines(name, W):
    """The heights of all lines, foot to tip, as rows (z0, z1, what)."""
    T = TOWERS[name]; H, F = shape.HIGH[name], T['floor']; lo, hi = T['band']; R = []; z = lo
    while z - F > T['foot'] + .3: z -= F
    if z > T['foot']: R.append((T['foot'], z, 'room'))
    while z < lo - .01: R += [(z, z + F - STRIP, 'room'), (z + F - STRIP, z + F, 'strip')]; z += F
    R += [(lo, lo + .95, 'dark'), (lo + .95, hi - .95, 'band'), (hi - .95, hi, 'dark')]; z = hi
    def along(a, b): q = np.linspace(a, b, 40); p = W['inner'].at(0., q); return q, np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    while z < H - .3:                         # near the tip the inner face lies down like a roof: more lines, so that its panes stay as tall as elsewhere
        top = min(z + F, H - .03); q, s = along(z, top); n = max(1, int(np.ceil((s[-1] - STRIP)/(3.6 if z < .95*H else 1.4)))); c = np.interp(np.linspace(0, max(s[-1] - STRIP, .6*s[-1]), n + 1), s, q); R += [(a, b, 'room') for a, b in zip(c[:-1], c[1:])]
        if top - c[-1] > .03: R.append((c[-1], top, 'strip'))
        z = top
    m = T['mid'][1]; return [(a, b, 'mid' if k == 'strip' and a < m + 2.6 and b > m - 2.6 else k) for a, b, k in R]


def build(name):
    T = TOWERS[name]; WIDE = T['wide']; H = shape.HIGH[name]; mason.rng = cw.rng = np.random.default_rng(T['seed']); rng = cw.rng; W = walls(name); R = lines(name, W); lo, hi = T['band']
    for k, w in W.items():
        doors = [(a, b) for q, a, b in T['doors'] if q == k]; slits = [q[1:] for q in T['slits'] if q[0] == k]; mid = T['mid'][1] if T['mid'][0] == k else None; tone = np.array([1., 1., 1.])
        for z0, z1, what in R:
            row = {'mid': 'dark' if mid else 'strip'}.get(what, what); what = 'strip' if what == 'mid' else what
            if row == 'dark': cw.slot(w, WIDE, z0, z1, .45); cw.uprights(w, WIDE, z0, z1, .06, .02, .40, tone=LINE)
            else:
                skip = [(np.floor(a/WIDE)*WIDE, np.ceil(b/WIDE)*WIDE) for a, b in doors] if row == 'band' else []
                for a, b in skip: cw.niche(w, a, b, z0, z1, 1.6); cw.uprights(w, WIDE, z0, z1, .10, .04, .3, tone=LINE, skip=[(-1e3, a + .3), (b - .3, 1e3)])
                open_ = []
                if row == 'room' and 2 < z0 < lo and z1 - z0 > 2:          # now and then a pane stands open
                    l, h = max(w.ends(z0)[0], w.ends(z1)[0]), min(w.ends(z0)[1], w.ends(z1)[1])
                    for _ in range(rng.random() < .10): i = np.floor(rng.uniform(l + 2, h - 4)/WIDE)*WIDE; open_.append((i, i + WIDE)); cw.vent(w, i, i + WIDE, z0, z1, rng.uniform(.03, .08))
                here = [q for q in slits if q[2] < z1 and q[3] > z0]
                cw.panes(w, WIDE, z0, z1, kind='strip' if row == 'strip' else 'room', skip=skip + open_, tone=tone, tilt=.0010, bow=.0045 if row == 'strip' else .0022, even=.018)
                for a, b, s0, s1 in here: patch(w, a, b, max(s0, z0 + .1), min(s1, z1 - .1))
                cw.uprights(w, WIDE, z0, z1, .065, .035, .10 if z1 < .92*H else .28, tone=LINE, skip=skip)
            cw.ledges(w, WIDE, z0, .085, .055, .10, tone=LINE)
            if what == 'strip' and z0 > 6: cw.ledges(w, WIDE, z0, .03, .070, mat='Led', tone=LED, back=.04)          # the LED bars: by day a thin grey line on the dark one
    edges(name, W, R); core(name)


def core(name):
    """A closed skin 70 cm behind the glass, of one piece. Nobody near ever sees it. From over the bay each pane is smaller than a dot, the game leaves them out one by
    one, and without this skin the tower had holes or was gone (26 Dec 2026)."""
    H, foot = shape.HIGH[name], TOWERS[name]['foot']; lo, hi = TOWERS[name]['band']; s, v = np.linspace(0, 1, 15), np.linspace(-1, 1, 9)[1:-1]
    deep = {lo - .05: .68, lo + .9: 1.75, hi - .9: 1.75, hi + .05: .68}              # behind the openings in the band
    Z = np.unique(np.concatenate([np.arange(foot + .5, lo - 1, 4.), list(deep), np.arange(hi + 1.5, .975*H, 2.), [.98*H]])); V, N = [], []
    for z in Z:
        x, y = shape.side(z/H, s, 1.); a = np.stack([x, y], 1); xi, yi = shape.inner(z/H, v); ring = np.concatenate([a, a[::-1][1:]*[1, -1], np.stack([xi, yi], 1)])   # left side to the tip, right side back, inner face
        e = np.roll(ring, -1, 0) - ring; e = np.stack([e[:, 1], -e[:, 0]], 1)/np.maximum(np.linalg.norm(e, axis=1), 1e-9)[:, None]; n = e + np.roll(e, 1, 0); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
        area = .5*(ring[:, 0]*np.roll(ring[:, 1], -1) - ring[:, 1]*np.roll(ring[:, 0], -1)).sum(); n = n if area > 0 else -n
        d = min(deep.get(z, .68), .12*np.ptp(ring[:, 0]), .12*np.ptp(ring[:, 1])); V.append(np.column_stack([ring - n*d, np.full(len(ring), z)])); N.append(np.column_stack([n, np.full(len(ring), .05)]))
    m, F = len(V[0]), []
    for i in range(len(Z) - 1):
        for j in range(m): k = (j + 1) % m; F += [(i*m + j, i*m + k, (i + 1)*m + k), (i*m + j, (i + 1)*m + k, (i + 1)*m + j)]
    t = (len(Z) - 1)*m; top = np.concatenate([V[-1].mean(0)[None], V[-1]]); V, N = np.concatenate(V), np.concatenate(N)
    uv = lambda n: np.tile([(CORE % cw.CELLS[0] + .5)/cw.CELLS[0], (CORE//cw.CELLS[0] + .5)/cw.CELLS[1]], (n, 1))
    cw.lay('Glass', V, N, F, uv(len(V)), (.86, .86, .86)); cw.lay('Glass', top, np.tile([0, 0, 1.], (len(top), 1)), [(0, 1 + j, 1 + (j + 1) % m) for j in range(m)], uv(len(top)), (.86, .86, .86))


def patch(w, a, b, z0, z1):
    """A small dark opening set on the panes: a flat frame with a black middle."""
    q = np.array([(a, z0), (b, z0), (b, z1), (a, z1)]); p = w.at(q[:, 0], q[:, 1]); m = unit(w.normal(q[:, 0], q[:, 1]).mean(0)); e = unit(p[1] - p[0]); u = unit(p[3] - p[0]); c = p.mean(0); wide, high = np.linalg.norm(p[1] - p[0]), np.linalg.norm(p[3] - p[0])
    cw.strip(np.stack([c - e*wide/2, c + e*wide/2]), np.tile(u, (2, 1)), np.tile(m, (2, 1)), ((-high/2, high/2), (-.2, .07)), mat='Dark', tone=(.012, .013, .015))


def edges(name, W, R):
    """Fins where the sides run past the inner face, the line down the tip, the small cap with its rod."""
    H = shape.HIGH[name]; z = np.unique([q for r in R for q in r[:2]]); z = np.concatenate([z, (z[1:] + z[:-1])/2, H - np.geomspace(.06*H, .13, 24)]); z = np.unique(np.round(z[z < H - .12], 2))
    for k, s in (('left', 1.), ('right', -1.)):
        w = W[k]; P = w.at(w.ends(z)[1], z); n = w.normal(w.ends(z)[1] - .5, z); t = np.gradient(P, axis=0); e = unit(np.cross(t, n)); e = np.where((e@np.array([-1., 0, .6]))[:, None] < 0, -e, e); n = unit(np.cross(e, unit(t))); n = np.where((n@w.out)[:, None] < 0, -n, n); cw.strip(P, e, n, ((-.30, .42), (-.24, .13)), tone=(.16, .175, .185))
        for a, b, what in R:                  # the dark lines end on a black block at each corner
            if what == 'dark' or what == 'mid': q = np.array([a + .02, b - .02]); P = w.at(w.ends(q)[1], q); n = w.normal(w.ends(q)[1] - .5, q); t = np.repeat((P[1] - P[0])[None], 2, 0); e = unit(np.cross(t, n)); e = np.where((e@np.array([-1., 0, .6]))[:, None] < 0, -e, e); cw.strip(P, e, n, ((-.95, .10), (-.95, .03)), mat='Dark', tone=(.02, .022, .024))
    P = W['left'].at(0., z); t = unit(np.gradient(P, axis=0)); y = np.tile([0, 1., 0], (len(z), 1)); cw.strip(P, y, unit(np.cross(y, t)), ((-.13, .13), (-.45, .10)), tone=(.10, .11, .115))
    for a, b, what in R:
        if what in ('dark', 'mid'): q = np.array([a + .02, b - .02]); P = W['left'].at(0., q); cw.strip(P, [(0, 1., 0)]*2, [(1., 0, 0)]*2, ((-.75, .75), (-1.2, -.42)), mat='Dark', tone=(.02, .022, .024))
    x = shape.XT[-1]; b = lambda x0, x1, wy, z0, z1, tone=(.30, .32, .33): cw.strip([(x0, 0, (z0 + z1)/2), (x1, 0, (z0 + z1)/2)], [(0, 1., 0)]*2, [(0, 0, 1.)]*2, ((-wy, wy), ((z0 - z1)/2, (z1 - z0)/2)), tone=tone)
    b(x - 1.6, x + .2, .55, H - .75, H); mason.turned(x - .5, 0, [(.045, H - .1), (.045, H + 1.5), (.0, H + 1.52)], 6, mat='Frame', tone=(.2, .2, .2)); mason.turned(x - .5, 0, [(0., H + .55), (.22, H + .62), (.22, H + .95), (0., H + 1.02)], 8, mat='Frame', tone=(.12, .12, .12))


def hull(name, n=11):
    """Closed prisms up to 30 m, one leaning body above: enough for cars and for things that fall."""
    H, foot = shape.HIGH[name], TOWERS[name]['foot']; s = np.linspace(0, 1, n)
    def ring(z): x, y = shape.side(z/H, s, 1.); a = np.stack([x, y], 1); b = a[::-1][1:]*[1, -1]; return np.concatenate([a, b])
    Z = [foot, 0., *np.linspace(0, .9*H, 14)[1:], .94*H, .97*H, .99*H]; P = [np.column_stack([ring(z), np.full(2*n - 1, z)]) for z in Z]; m = 2*n - 1; V = np.concatenate(P); F = []
    for i in range(len(Z) - 1):
        for j in range(m): k = (j + 1) % m; a, b, c, d = i*m + j, i*m + k, (i + 1)*m + k, (i + 1)*m + j; F += [(a, c, b), (a, d, c)]
    F += [(0, j, j + 1) for j in range(1, m - 1)] + [(len(V) - m, len(V) - m + j + 1, len(V) - m + j) for j in range(1, m - 1)]; mason.hull.clear(); mason.hull.append((V, np.array(F)))
