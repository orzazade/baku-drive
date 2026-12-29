"""What the stations with two rows of columns share beyond shallow.py: floors with plates round the columns, columns, the wall behind the track from a list of bands, slatted ceilings, beams, light panels, letters and plates, a hall upstairs from a list of parts, and the well with escalators and stairs side by side.

x runs along the track (away from the platform for wells and halls), y to the left, z = 0 the floor. A station's own file says what it takes and in which stone (stones.py)."""
import numpy as np
from math import cos, sin, tau, pi, sqrt, tan, radians, ceil
import escalator as es, steel, shallow as sh, stations as st, track
from core import Part, lin, turn, shapes
from stations import flat, wall, rail
from stones import uv

BLACK, STEEL = '232426', 'c4c7c9'
EDGE0 = sh.EDGE - .60                    # where the floor of the hall meets PlatformEdge


# ---- floors
def tone(p, tints, lo=.88, hi=1.1, mat='Granite'): return lambda k=None: (mat, lin(tints[int(p.r.integers(len(tints)))])*p.r.uniform(lo, hi))


def floor(p, x0, x1, tints, size=(.9, .6), y=EDGE0, z=0., pads=(), bands=(), lo=.88, hi=1.1, mat='Granite', shift=0., hit=True, y0=None, tight=False):
    """Slabs from side to side. tight: see stations.shape. pads: (outline, tint) laid in, bands: (y0, y1, tint, slab length) along the track on both sides."""
    cuts = sorted({round(v, 4) for v in [-y if y0 is None else y0, y] + [s*b for q in bands for b in q[:2] for s in (1, -1)]})
    for a, b in zip(cuts[:-1], cuts[1:]):
        m = abs(a + b)/2; B = next((q for q in bands if q[0] < m < q[1]), None); t = tone(p, B[2] if isinstance(B[2], (list, tuple)) else (B[2],), lo, hi, mat) if B else tone(p, tints, lo, hi, mat); g = st.grid(x0, x1, a, b, B[3] if B else size[0], (b - a) if B else size[1], 0. if B else shift); looks = {}
        for i, (O, c) in enumerate(pads): g = st.shape(g, O, f'pad{i}', tight); looks[f'pad{i}'] = ('Granite', lambda c=c: lin(c)*p.r.uniform(.92, 1.08))
        st.lay(p, g, z, looks, t)
    if hit: p.hits_box((x0, cuts[0], z - .3), (x1, cuts[-1], z))


def square(x, y, h, k=None): k = h if k is None else k; return [(x - h, y - k), (x + h, y - k), (x + h, y + k), (x - h, y + k)]
def circle(x, y, r, n=24): return [(x + r*cos(a), y + r*sin(a)) for a in np.linspace(0, tau, n + 1)[:-1]]


# ---- columns
def pillar(p, x, y, h, bands, r=0., k=None, hit=None):
    """A square column: bands (z0, z1, material, tint or tints, how far it stands out)."""
    for z0, z1, m, t, *o in bands:
        o = o[0] if o else 0.; a, b = h + o, (k or h) + o; ts = t if isinstance(t, (list, tuple)) else (t,)
        for s in (1, -1):
            for ax in (0, 1):
                P = [(x + s*a, y - b, z0), (x + s*a, y + b, z0), (x + s*a, y + b, z1), (x + s*a, y - b, z1)] if ax == 0 else [(x - a, y + s*b, z0), (x + a, y + s*b, z0), (x + a, y + s*b, z1), (x - a, y + s*b, z1)]; off = p.r.random(2)*3; T = shapes.TILE[m]; q = 1 - ax; c = lin(ts[int(p.r.integers(len(ts)))])*p.r.uniform(.93, 1.05); N = [(s, 0, 0) if ax == 0 else (0, s, 0)]*4
                p.oriented(m, P, N, [(v[q]/T + off[0], v[2]/T + off[1]) for v in P], [(0, 1, 2), (0, 2, 3)], c)
    for (_, z, _, _, *a), (w, _, _, _, *b) in zip(bands[:-1], bands[1:]):          # the step between two bands
        a, b = (a[0] if a else 0.), (b[0] if b else 0.)
        if abs(a - b) > 1e-4 and abs(z - w) < 1e-6: ring(p, x, y, h + min(a, b), h + max(a, b), z, 1 if a > b else -1, bands[0][2] if False else 'Metal', '8d9093', (k or h) - h)
    top = max(q[1] for q in bands); e = max(h, k or h) + .02; p.hits_box((x - h, y - (k or h), 0), (x + h, y + (k or h), hit or top))


def ring(p, x, y, r0, r1, z, up, mat, tint, dk=0.):
    """A level frame between two squares."""
    for a, b, c, d in ((-r1, -r1 - dk, r1, -r0 - dk), (-r1, r0 + dk, r1, r1 + dk), (-r1, -r0 - dk, -r0, r0 + dk), (r0, -r0 - dk, r1, r0 + dk)): flat(p, mat, [(x + a, y + b, z), (x + c, y + b, z), (x + c, y + d, z), (x + a, y + d, z)], (0, 0, up), tint)


def many(p, x, y, n, r, bands, turn_=0., hit=True):
    """A column with n flat faces, r from the middle to a face; bands (z0, z1, material, tint(s), r there or None)."""
    for i in range(n):
        a = turn_ + i/n*tau; u, v = np.array([cos(a), sin(a)]), np.array([-sin(a), cos(a)])
        for z0, z1, m, t, *q in bands:
            q = q[0] if q and q[0] else (r, r); q = q if isinstance(q, tuple) else (q, q); w = [k*tan(pi/n) for k in q]; ts = t if isinstance(t, (list, tuple)) else (t,); P = [np.r_[np.array([x, y]) + u*k + v*e, z] for k, e, z in ((q[0], -w[0], z0), (q[0], w[0], z0), (q[1], w[1], z1), (q[1], -w[1], z1))]; T = shapes.TILE[m]; N = np.r_[u*(z1 - z0), q[0] - q[1]]; o = p.r.random(2)*3
            if np.linalg.norm(np.cross(P[1] - P[0], P[2] - P[0])) < 1e-7: continue
            p.oriented(m, P, [N/np.linalg.norm(N)]*4, [((e + i*.4)/T + o[0], z/T + o[1]) for e, z in ((-w[0], z0), (w[0], z0), (w[1], z1), (-w[1], z1))], [(0, 1, 2), (0, 2, 3)], lin(ts[int(p.r.integers(len(ts)))])*p.r.uniform(.94, 1.05))
    if hit: p.hits_box((x - r, y - r, 0), (x + r, y + r, max(b[1] for b in bands)))


# ---- light over the wall
def cove(p, x0, x1, top, warm=4600, lumen=4000):
    """A ledge along the top of both walls with a line of light in it that shines up at the ceiling."""
    n = max(1, round((x1 - x0)/1.5)); d = (x1 - x0)/n
    for s in (1, -1):
        y = s*(sh.WALL - .12); q = sorted((y - s*.06, y + s*.06)); p.box('Paint', (x0, q[0], top + .02), (x1, q[1], top + .10), 'e8e8e6', skip='xX'); q = sorted((y - s*.04, y + s*.05)); p.box('Lamp', (x0, q[0], top + .10), (x1, q[1], top + .125), skip='xXz')
        for i in range(n): p.light((x0 + (i + .5)*d, y, top + .16), (d*.9, .08), lumen*d, warm, look=[0., -s*.45, .89])


# ---- wall behind the track
def trackwall(name, what, bands, L=6., seed=3, limit=9000, base=-.55, cap=None, back=.10, more=None):
    """bands from below: (z0, z1, y, material, tint): y < 0 stands out towards the train. Below the first one the usual cables. cap: height of the hidden top."""
    p = Part(name, what, seed=seed, limit=limit); p.length = L; X = np.linspace(0, L, 5); low = bands[0][0]
    f = lambda y0, z0, y1, z1, m, t, n: [flat(p, m, [(a, y0, z0), (b, y0, z0), (b, y1, z1), (a, y1, z1)], n, t) for a, b in zip(X[:-1], X[1:])]
    f(back, track.LOW, back, low, 'Concrete', '37332f', (0, -1, 0)); f(back, low, bands[0][2], low, 'Concrete', '2a2725', (0, 0, -1)); n = max(1, int((low + 1.02)/.13)); track.cables(p, L, 1, -1.02, min(n, 5), wall=lambda z: back)
    for i, (z0, z1, y, m, t) in enumerate(bands):
        f(y, z0, y, z1, m, t, (0, -1, 0)); w = bands[i + 1][2] if i + 1 < len(bands) else .3
        if abs(w - y) > 1e-5: f(y, z1, w, z1, m if w > y else bands[i + 1][3], t if w > y else bands[i + 1][4], (0, 0, 1 if w > y else -1))
    p.hits_box((0, 0, track.LOW), (L, .4, bands[-1][1]))
    if more: more(p)
    return p


def edge(piece, what, strips, seed=15, face=('77756f', '3b3733', '35312d'), light=None, long=.6):
    """Six metres of the platform's edge like PlatformEdge, y = 0 its front. strips from -.60 to 0: (y0, y1, material, tint or tints, ribs?). light: (lumen, kelvin) of the strips of `Lamp`."""
    L = 6.; p = Part(piece, what, seed=seed, limit=3000); p.length = L; r = p.r; X = np.linspace(0, L, round(L/long) + 1)
    for y0, y1, m, t, *ribs in strips:
        ts = t if isinstance(t, (list, tuple)) else (t,); p.tiles(m, X, [y0, y1], 0., lambda i, j: lin(ts[int(r.integers(len(ts)))])*(r.uniform(.88, 1.08) if m != 'Lamp' else 1))
        if ribs and ribs[0]: n = max(2, round((y1 - y0)/.055)); [p.box(m, (0, y0 + (k + .5)*(y1 - y0)/n - .012, 0), (L, y0 + (k + .5)*(y1 - y0)/n + .012, .004), lin(ts[0])*1.12, skip='xXz') for k in range(n)]
        if m == 'Lamp' and light: [p.light((x, (y0 + y1)/2, .01), (1.9, y1 - y0), light[0], light[1], look=[0., 0., 1.]) for x in (1., 3., 5.)]
    line = [(0, 0), (0, -.16), (-.32, -.22), (-.32, track.LOW)]
    for (a, b), t in zip(zip(line[:-1], line[1:]), face): p.sheet('Granite' if a[0] == b[0] == 0 else 'Concrete', lambda A, B: np.stack([A, a[0] + (b[0] - a[0])*B, a[1] + (b[1] - a[1])*B], -1), *np.meshgrid(X, [0, 1.]), (0, 1, -.4, 0), None, lambda A, B: np.stack([A/2, (a[1] + (b[1] - a[1])*B)/2], 2), tints=np.array([lin(t)*k for k in r.uniform(.8, 1.1, 2*len(X))]))
    p.box('Paint', (0, .0, -.13), (L, .035, -.05), '1c1c1d', skip='xXy'); p.hits_box((0, -.6, track.LOW), (L, 0, 0)); return p


# ---- ceilings
def sheet(p, X, Y, z, tint='f4f4f3', mat='Paint', up=-1): p.sheet(mat, lambda a, b: np.stack([a, b, np.full_like(a, z)], -1), *np.meshgrid(np.asarray(X, float), np.asarray(Y, float)), (0, 0, up, 0), tint)


def slats(p, x0, x1, y0, y1, z, pitch=.10, w=.06, d=.05, tint='6c6f74', back='1b1c1e', along='x', holes=(), mat='Paint', gap=.10):
    """Slats below a dark back, along x or y; holes: (x0, x1, y0, y1) left free for lamps."""
    n = round(((y1 - y0) if along == 'x' else (x1 - x0))/pitch); step = ((y1 - y0) if along == 'x' else (x1 - x0))/n; sheet(p, np.linspace(x0, x1, 4), np.linspace(y0, y1, 3), z + d + gap, back); [flat(p, 'Paint', [(x0, y, z), (x1, y, z), (x1, y, z + d + gap), (x0, y, z + d + gap)], (0, s_, 0), back) for y, s_ in ((y0 + .001, 1), (y1 - .001, -1))]
    for i in range(n):
        m = (y0 if along == 'x' else x0) + (i + .5)*step; a, b = m - w/2, m + w/2; cuts = [(x0, x1) if along == 'x' else (y0, y1)]
        for h in holes:
            lo, hi, u, v = (h[2], h[3], h[0], h[1]) if along == 'x' else (h[0], h[1], h[2], h[3])
            if b > lo and a < hi: cuts = [q for c in cuts for q in (((c[0], u), (v, c[1])) if c[0] < u and v < c[1] else (c,))]
        for u, v in cuts:
            if along == 'x': p.box(mat, (u, a, z), (v, b, z + d), tint, skip=('x' if u == x0 else '') + ('X' if v == x1 else ''))
            else: p.box(mat, (a, u, z), (b, v, z + d), tint, skip=('y' if u == y0 else '') + ('Y' if v == y1 else ''))


def panel(p, x, y, z, w, l, lumen, warm=4300, nx=1, ny=1, frame='d9dbdc', d=.04, deep=.10):
    """A lamp of nx by ny panes in a frame, w along x, l along y; z = its face."""
    p.box('Paint', (x - w/2 - d, y - l/2 - d, z + .006), (x + w/2 + d, y + l/2 + d, z + deep), frame)
    for i in range(nx):
        for j in range(ny): a, b = x - w/2 + i*w/nx, y - l/2 + j*l/ny; p.box('Lamp', (a + .012, b + .012, z), (a + w/nx - .012, b + l/ny - .012, z + .012), skip='Z')
    p.light((x, y, z - .02), (w*.9, l*.9), lumen, warm)


def tube(p, x0, x1, y, z, lumen, warm=4300, w=.10, look=(0, 0, -1), body='e4e5e6', along='x'):
    if along == 'x': p.box('Paint', (x0, y - w/2, z + .02), (x1, y + w/2, z + .075), body); p.box('Lamp', (x0 + .02, y - w*.35, z - .01), (x1 - .02, y + w*.35, z + .0215), skip='Z'); p.light(((x0 + x1)/2, y, z - .03), (x1 - x0 - .06, w*.7), lumen, warm, look=[float(v) for v in look])
    else: p.box('Paint', (y - w/2, x0, z + .02), (y + w/2, x1, z + .075), body); p.box('Lamp', (y - w*.35, x0 + .02, z - .01), (y + w*.35, x1 - .02, z + .0215), skip='Z'); p.light((y, (x0 + x1)/2, z - .03), (w*.7, x1 - x0 - .06), lumen, warm, look=[float(v) for v in look])


# ---- names and goods
def letters(p, text, z, high, gap=1.0, tint='c9ccce', deep=.04, mat='Metal', x=0.):
    """The name in standing letters far apart: gap = from middle to middle in letter heights."""
    n = len(text); w = high*gap
    for i, c in enumerate(text):
        if c != ' ': p.writing(c, (x + (i - (n - 1)/2)*w, 0, z), high, mat, tint, deep)


def plates(p, keys, z, w=.40, h=.185, step=.452, x=0.):
    for i, k in enumerate(keys): c = x + (i - (len(keys) - 1)/2)*step; p.box('Print', (c - w/2, -.018, z - h/2), (c + w/2, 0, z + h/2), faces={'y': (uv(k), None, None)}, skip='Y'); i and p.box('Paint', (c - step/2 - .025, -.012, z - .04), (c - step/2 + .025, 0, z + .04), '3a4a86', skip='Y')


def name(piece, what, text, high=.27, gap=1.15, keys=(), tint='b9bcbf', z=0., dz=-.45, seed=4, limit=9000, **k):
    p = Part(piece, what + '. x = 0 is its middle, z = 0 the foot of the letters; it hangs on the wall behind the track and looks to -y', seed=seed, limit=limit); letters(p, text, 0, high, gap, tint, **k)
    if keys: plates(p, keys, dz)
    return p


def seat(piece, what, n=1, w=.46, tint='b4b9bb', dark='8d9294'):
    """Steel seats on one foot each, with a bent back, for the side of a column; y = 0 is the column, they look to -y."""
    p = Part(piece, what, seed=5, limit=900); W = n*w + (n - 1)*.06; q = [-W/2 + w/2 + i*(w + .06) for i in range(n)]
    for x in q:
        O = [(-.40, .40), (-.39, .43), (-.10, .425), (-.06, .47), (-.03, .84), (0., .84), (-.02, .44), (-.07, .385), (-.38, .38)]
        p.prism('Metal', O[::-1], x - w/2, x + w/2, 'x', tint); p.box('Metal', (x - .04, -.26, .02), (x + .04, -.18, .39), dark, skip='zZ'); p.box('Metal', (x - .12, -.32, 0), (x + .12, -.12, .02), dark, skip='z')
    p.hits_box((-W/2, -.40, 0), (W/2, 0, .84)); p.more['sit'] = [[round(x, 3) for x in q], -.22, .43]; return p


def screen(piece, rods=2.05, w=1.30, h=.78):
    p = Part(piece, 'Screen on two rods from the ceiling of the platform hall, both sides: next trains, line, this station. z = 0 is its lower edge', seed=6, limit=200)
    for s in (0, 180):
        with p.at(turn(z=s)): p.box('Paint', (-w/2 - .03, -.07, -.03), (w/2 + .03, 0, h + .03), 'e4e5e6', skip='Y'); st.picture(p, uv('screen'), -w/2, w/2, 0, h, -.0715); p.light((0, -.12, .4), (1.2, .7), 350, 7000, look=[0., -1., 0.])
    [p.rod('Metal', [(x, 0, h), (x, 0, rods)], .014, 8, 'c4c7c9') for x in (-.12, .12)]; return p


def board(piece, k, w, h, what, up=.22):
    p = Part(piece, what + '. Hangs from the ceiling, z = 0 is its lower edge', seed=7, limit=60); p.box('Paint', (-w/2, -.10, 0), (w/2, .10, h), 'e6e6e4', faces={'y': (uv(k), 'Print', None), 'Y': (uv(k), 'Print', None)}); p.light((0, -.14, h/2), (w*.9, h*.8), 260, 5500, look=[0., -1., 0.]); [p.box('Metal', (x - .012, -.012, h), (x + .012, .012, h + up), 'b9bbbd', skip='zZ') for x in (-w/3, w/3)]; return p


def signs(N, up=.22): return {N + 'Trains': lambda: board(N + 'Trains', 'trains', 1.5, .50, 'Lit board over the stairs at the end at +x: which side for which stations', up), N + 'Trains2': lambda: board(N + 'Trains2', 'trains2', 1.5, .50, 'The same board for the end at x = 0', up),
                              N + 'Exit': lambda: board(N + 'Exit', 'exit', 1.7, .57, 'Lit board: way out and what lies outside, end at +x', up), N + 'Exit2': lambda: board(N + 'Exit2', 'exit2', 1.7, .57, 'The same for the end at x = 0', up)}


def steel_goods(N): return {N + 'Turnstile': lambda: steel.gate(N + 'Turnstile', uv('reader')), N + 'Fence': lambda: steel.fence(N + 'Fence'), N + 'Cell': lambda: steel.cell(N + 'Cell', uv('guard'))}


# ---- the hall upstairs
def street_door(p, x, y, w, h, s, look, H, D=.30, frame=STEEL, leaf='dfe2e4'):
    """The way in from the passages: a doorway in the long wall at y = s*HW, steel frame, two leaves of glass that stand open. The wall round it is cut by `hall`."""
    a0, a1 = x - w/2, x + w/2; m, t = look; q = sorted((s*(y - .03), s*(y + D))); p.box('Metal', (a0, q[0], h), (a1, q[1], h + .06), frame)
    for k, u in ((1, a0), (-1, a1)): flat(p, m, [(u, s*y, -.02), (u, s*(y + D), -.02), (u, s*(y + D), h), (u, s*y, h)], (k, 0, 0), t); e = sorted((u, u + k*.05)); f = sorted((s*(y + .08), s*(y + .16))); p.box('Metal', (e[0], f[0], 0), (e[1], f[1], h), frame, skip='zZ')
    for k, u in ((1, a0 + .05), (-1, a1 - .05)):
        L = w/2 - .12
        with p.at(turn(z=k*84*s, at=(u + k*.02, s*(y + .10), 0))):
            e = sorted((0, k*L)); [p.box('Metal', (min(v, v + k*.06), -.02, .02), (max(v, v + k*.06), .02, h - .04), leaf) for v in (0, k*(L - .06))]; [p.box('Metal', (e[0] + .06, -.018, z), (e[1] - .06, .018, z + g), leaf, skip='xX') for z, g in ((.03, .22), (1.0, .10), (h - .14, .09))]; p.box('Glass', (e[0] + .06, -.004, .25), (e[1] - .06, .004, h - .14), skip='xXzZ')
    e = sorted((s*y, s*(y + D))); st.lay(p, st.grid(a0, a1, *e, 1.3, .3, 0), 0., {}, lambda k: ('Granite', lin('6c6a66'))); p.hits_box((a0, e[0], h), (a1, e[1], H))


def hall(piece, what, C, seed=50, limit=40000):
    """The hall with the turnstiles: stairs or escalators at x = 0. C: L, W (half), H, `wall` (material, tint), `skirt` (height, tint), `floor`(p), `ceiling`(p), `pillars`(p), `doors` [(x, side, width, height)], `desk` (y0, y1, z0, z1) of the windows in the far wall or None, `art`(p), `open` half width of the way down."""
    p = Part(piece, what, seed=seed, limit=limit); L, W, H = C['L'], C['W'], C['H']; p.length = L; mw, tw = C['wall']; hs, ts = C.get('skirt', (.20, BLACK)); warm = C.get('warm', 4300); O = C.get('open', sh.SIDE)
    for s in (1, -1):
        D = sorted((x - w/2, x + w/2, h) for x, d, w, h in C['doors'] if d == s); X = np.unique(np.round(np.r_[np.linspace(0, L, 8), [q for a, b, _ in D for q in (a, b)]], 4))
        for a, b in zip(X[:-1], X[1:]):
            g = next((h for u, v, h in D if u - 1e-6 < (a + b)/2 < v + 1e-6), None); flat(p, mw, [(a, s*W, g or -.02), (b, s*W, g or -.02), (b, s*W, H), (a, s*W, H)], (0, -s, 0), tw)
            if g is None: ends = [u for u, v, _ in D] + [v for u, v, _ in D]; q = sorted((s*W, s*(W - .015))); p.box('Granite', (a, q[0], -.02), (b, q[1], hs), ts, skip='z' + ('' if any(abs(a - e) < 1e-3 for e in ends) else 'x') + ('' if any(abs(b - e) < 1e-3 for e in ends) else 'X') + ('Y' if s > 0 else 'y')); q = sorted((s*W, s*(W + .35))); p.hits_box((a, q[0], 0), (b, q[1], H))
        if W > O + .01: flat(p, mw, [(0, s*O, -.02), (0, s*W, -.02), (0, s*W, H), (0, s*O, H)], (1, 0, 0), tw); q = sorted((s*O, s*W)); p.box('Granite', (0, q[0], -.02), (.015, q[1], hs), ts, skip='zx'); p.hits_box((-.3, q[0], 0), (0, q[1], H))
    K = C.get('desk'); Y = np.unique(np.r_[np.linspace(-W, W, 5), K[:2]]) if K else np.linspace(-W, W, 5)
    for a, b in zip(Y[:-1], Y[1:]):
        hole = K and K[0] - 1e-6 < (a + b)/2 < K[1] + 1e-6
        for u, v in (((-.02, K[2]), (K[3], H)) if hole else ((-.02, H),)): flat(p, mw, [(L, a, u), (L, b, u), (L, b, v), (L, a, v)], (-1, 0, 0), tw)
    p.box('Granite', (L - .015, -W, -.02), (L, W, hs), ts, skip='zX'); p.hits_box((L, -W, 0), (L + .3, W, H))
    if K: desk(p, L, *K, warm)
    for x, s, w, h in C['doors']: street_door(p, x, W, w, h, s, C['wall'], H)
    [C[k](p) for k in ('floor', 'ceiling', 'pillars', 'art') if C.get(k)]; p.hits_box((0, -W, -.3), (L, W, 0)); return p


def desk(p, L, c0, c1, z0, z1, warm):
    flat(p, 'Paint', [(L + .10, c0, z0), (L + .10, c1, z0), (L + .10, c1, z1), (L + .10, c0, z1)], (-1, 0, 0), '93a9b4')
    for a, b, n in (((c0, z0), (c1, z0), (0, 0, 1)), ((c0, z1), (c1, z1), (0, 0, -1)), ((c0, z0), (c0, z1), (0, 1, 0)), ((c1, z0), (c1, z1), (0, -1, 0))): flat(p, 'Metal', [(L, *a), (L, *b), (L + .10, *b), (L + .10, *a)], n, STEEL)
    q = np.linspace(c0, c1, 5)
    for y in q: y = min(max(y, c0 + .025), c1 - .025); p.box('Metal', (L - .012, y - .025, z0), (L + .099, y + .025, z1), STEEL, skip='X')
    for a, b in zip(q[:-1], q[1:]): [p.box('Paint', (L + .055, a + .05 + i*(b - a - .1)/8, z0), (L + .085 + .01*(i % 2), a + .05 + (i + 1)*(b - a - .1)/8, z1), lin('dfe6ea')*p.r.uniform(.85, 1.05), skip='zZX') for i in range(8)]
    p.box('Granite', (L - .25, c0 - .05, z0 - .05), (L, c1 + .05, z0), '3a3b3d', skip='X'); p.box('Lamp', (L - .10, c0 + .2, z1 + .10), (L - .02, c1 - .2, z1 + .16), skip='X'); p.light((L - .14, (c0 + c1)/2, z1 + .10), (.1, c1 - c0 - .8), 4200, warm, look=[-.4, 0., -.9])


# ---- escalators and stairs side by side
NOSE, SLOPE = 2.15, tan(es.A30); BEND = float(es.foot_line(3. + es.BEND*sin(es.A30)))
def reach(H): return 8.5 + (H - 2*BEND)/SLOPE          # length of an escalator that climbs H, landings and all


def climb(H):
    """The line of the steps for a whole escalator that climbs H."""
    T = reach(H); return lambda x: np.where(np.asarray(x, float) < T/2, es.foot_line(x), H - es.foot_line(T - np.asarray(x, float)))


def well(piece, what, H, C, seed=40, limit=60000):
    """From the platform (x = 0) up to the hall (x = length) with a ceiling that climbs too. C: `open`: it climbs through a hole in the floor above, without walls and ceiling, but with sides down to the floor; `line`: a line of light along the skirts; `esc`: other colours for escalator.py (PANEL, DECK); `groups` [(middle y, (lanes from there), half width)] of escalators, `flights` [(y0, y1)] of stairs beside them, `half` (half width of it all), `lintel`, `wall`, `end` (material, tint), `step` (tint), `over` (height of the ceiling over the hall's floor), `ceiling` (top of the platform hall there), `deck` (material, tint) of the sides of the escalators, `warm`, `lamps` (function(p, X, Zc) or None), `art`(p)."""
    p = Part(piece, what, seed=seed, limit=limit); T = reach(H)
    if C.get('flights'): n = round(H/.158); k = max(1, ceil(n/17)); T = max(T, (n - k)*.31 + (k - 1)*1.5 + 2.0)          # many short flights need more room than the escalators
    T = ceil(round(T, 4)*10)/10; Z = lambda x: climb(H)(np.asarray(x, float) - (T - reach(H))/2); S = C.get('half', sh.SIDE); IN = C.get('inner', sh.IN); LT = C.get('lintel', sh.LINTEL); top = H + C.get('over', sh.HIGH); mw, tw = C['wall']; me, te = C['end']; r = p.r; p.length = T; D = C.get('ceiling', 5.4); warm = C.get('warm', 4300); a0 = (T - reach(H))/2
    # end wall with its opening
    shut = not C.get('open')
    for s in (1, -1) if shut else ():
        if IN > S: flat(p, me, [(0, s*S, -.02), (0, s*IN, -.02), (0, s*IN, LT), (0, s*S, LT)], (-1, 0, 0), te)
    Y = np.linspace(-IN, IN, 5) if shut else (); [flat(p, me, [(0, a, LT), (0, b, LT), (0, b, D), (0, a, D)], (-1, 0, 0), te) for a, b in zip(Y[:-1], Y[1:])]
    if shut: flat(p, 'Paint', [(0, -S, LT), (1, -S, LT), (1, S, LT), (0, S, LT)], (0, 0, -1), 'e6e6e4'); p.hits_box((0, -IN, LT), (.9, IN, D))
    # ceiling: level over the landing, then thirty degrees, then level
    c0 = LT + .30; x1 = 3.2; x2 = x1 + (top - c0)/SLOPE
    if x2 > T - .5: x2 = T - .5; 
    line = [(1., c0), (x1, c0), (x2, top), (T, top)]; Zc = lambda x: float(np.interp(x, [q[0] for q in line], [q[1] for q in line]))
    if shut: flat(p, 'Paint', [(1, -S, LT), (1, S, LT), (1, S, c0), (1, -S, c0)], (1, 0, 0), 'e6e6e4')
    for (a, u), (b, v) in zip(line[:-1], line[1:]) if shut else ():
        for y0, y1 in ((-S, 0.), (0., S)): flat(p, 'Paint', [(a, y0, u), (b, y0, v), (b, y1, v), (a, y1, u)], (v - u, 0, -(b - a)), C.get('sky', 'ececea'), axes=(0, 1))
    X = np.unique(np.round(np.r_[0, 1., x1, x2, T, np.linspace(1., T, 9)], 4)); Zf = lambda x: float(np.clip(Z(x), 0, H))
    for s in (1, -1) if shut else ():
        for a, b in zip(X[:-1], X[1:]): u, v = (LT, LT) if b <= 1 + 1e-9 else (Zc(a) if a > 1 else c0, Zc(b)); lo = [min(Zf(a), Zf(b)) - (1.9 if C.get('flights') else .6) if a > 0 else -.02]*2; flat(p, mw, [(a, s*S, lo[0]), (b, s*S, lo[1]), (b, s*S, v), (a, s*S, u)], (0, -s, 0), tw)
        q = sorted((s*S, s*(S + .35))); p.hits_box((0, q[0], -.3), (T, q[1], top))
        if IN > S: q = sorted((s*S, s*IN)); p.hits_box((0, q[0], 0), (.3, q[1], LT))
    # floors of the landings
    t = lambda k: ('Granite', lin(C['step'])*r.uniform(.86, 1.12)); bottom, upper, noses = [], [], {}
    for y0, y1 in C.get('flights', ()):
        n = round(H/.158); rise = H/n; k = max(1, ceil(n/17)); parts = [n//k + (i < n % k) for i in range(k)]; run = sum((q - 1)*.31 for q in parts) + (k - 1)*1.5; xs = max(1.4, (T - run)/2); x, z = xs, 0.
        for i, q in enumerate(parts):
            x, z = st.stairs(p, x, q, rise, .31, y0, y1, z, C['step']); 
            if i < k - 1: st.lay(p, st.grid(x, x + 1.5, y0, y1, .75, .75, 0), z, {}, t); p.hits_box((x, y0, z - .3), (x + 1.5, y1, z)); x += 1.5
        bottom.append((y0, y1, xs)); upper.append((y0, y1, x))
        for y, s in ((y0, 1), (y1, -1)):          # a rail on each side
            pts = [(xs - .35, y + s*.09, .92), *[(a, y + s*.09, b + .92) for a, b in ((xs, 0.), (x, z))], (x + .35, y + s*.09, H + .92)]
            L_ = None
            if k == 1: rail(p, pts, .021, STEEL); noses[y0, y1] = [(0., 0.), (xs - .31, 0.), (x, z), (T, z)]
            else: L_ = [(xs - .31, 0.)]; u, w = xs - .31, 0.; [L_.extend([(u := u + q*.31, w := w + q*rise), (u := u + 1.19 + 0*i, w)]) if i < k - 1 else L_.append((u + q*.31, w + q*rise)) for i, q in enumerate(parts)]; rail(p, [(a, y + s*.09, b + .92) for a, b in L_], .021, STEEL); noses[y0, y1] = [(0., 0.)] + L_ + [(T, H)]
            [p.rod('Metal', [(c, y, h - .05), (c, y + s*.09, h)] if abs(abs(y) - S) < .02 else [(c, y + s*.09, h - 1.05), (c, y + s*.09, h)], .012, 6, '9a9da0') for c, h in ((xs + .6, .92 + rise*2), (x - .6, H + .92 - rise*2))]
    lanes = []
    for m, L_, w in C['groups']:
        with es.other(SPACE=1., LANES=tuple(L_), WALL=w, OPEN=True, **C.get('esc', {})), p.at(turn(at=(0, m, 0))):
            A, B = a0 + NOSE, T - a0 - NOSE; Xb = np.unique(np.round(np.r_[A, a0 + np.linspace(3., 4.25, 7), T - a0 - np.linspace(3., 4.25, 7), B], 5)); lit = tuple(np.arange(A + 1.6, B - 1.2, 2.6)) if len(L_) > 1 and min(np.diff(L_)) > 1.85 else (); es.balustrades(p, Z, Xb, lit); [es.loft(p, 'Lamp', Z, Xb, [(l + e*.5495, .16), (l + e*.5495, .195)], 'ffffff', e) for l in L_ for e in (1, -1)] if C.get('line') else None; es.ends(p, A, -1, 0.); es.ends(p, B, 1, H); hit = np.r_[a0 + 3., np.linspace(a0 + 3.6, T - a0 - 3.6, max(3, round(T/1.5))), T - a0 - 3.]; es.slope(p, hit, Z); [p.hits_box((A, u, 0), (a0 + 3., v, .97)) for u, v in es.fields(.5)]; [p.hits_box((T - a0 - 3., u, H), (B, v, H + .97)) for u, v in es.fields(.5)]
            for s in (1, -1):          # its sides, where stairs run beside it
                if abs(m + s*w) < S - .02:
                    md, td = C.get('deck', ('Metal', 'b4b7ba'))
                    for a, b in zip(Xb[:-1], Xb[1:]): flat(p, md, [(a, s*w, float(Z(a)) - 1.8), (b, s*w, float(Z(b)) - 1.8), (b, s*w, float(Z(b)) + es.SHELF), (a, s*w, float(Z(a)) + es.SHELF)], (0, s, 0), td)
        for s in (1, -1):          # at both landings the stairs beside it lie lower or higher: a steel panel shuts that side
            ye = m + s*w; F = [(u, v) for (y0, y1, u), (_, _, v) in zip(bottom, upper) if min(abs(y0 - ye), abs(y1 - ye)) < .2]
            for xs, xe in F:
                y = sorted((ye - s*.004, ye + s*.03))
                for q0, q1, z0, z1 in ((xs - .05, a0 + NOSE + .02, -.02, .93), (T - a0 - NOSE - .02, xe + .05, H - 1.6, H + .93)):
                    if q1 > q0 + .05: p.box('Metal', (q0, y[0], z0), (q1, y[1], z1), 'b4b7ba'); p.hits_box((q0, y[0], z0), (q1, y[1], z1))
        lanes += [m + l for l in L_]; bottom.append((m - w, m + w, a0 + NOSE)); upper.append((m - w, m + w, T - a0 - NOSE)); p.hits_box((0, m - w, -.3), (a0 + 3., m + w, 0)); p.hits_box((T - a0 - 3., m - w, H - .3), (T, m + w, H))
    for L_, z, side in ((bottom, 0., 0), (upper, H, 1)):
        for y0, y1, x in L_:
            a, b = (0., x) if side == 0 else (x, T); st.lay(p, st.grid(a, b, y0, y1, .9, .75, 0), z, {}, t)
            p.hits_box((a, y0, z - .3), (b, y1, z))
    if not shut: sides(p, T, S, H, Z, C, noses)
    if shut and C.get('lamps', 1) is not None: (C.get('lamps') or lamps)(p, T, Zc, S, warm, *([C['lumen']] if C.get('lumen') else []))
    p.climb = dict(noses=noses, steps=Z, half=S)
    if C.get('art'): C['art'](p, T, Zc)
    p.more.update(rise=round(H, 4), path=es.path(Z, a0 + NOSE + .1, T - a0 - NOSE - .1, 44), lanes=[round(v, 4) for v in lanes]); return p


def strips_along(p, T, H, tint, heights=((.62, .10), (.86, .10))):
    """For `art` of a well: strips let into both walls that climb with the steps. heights: (over the steps, width)."""
    q = p.climb; S = q['half']; X = np.linspace(0, T, 41)
    for s in (1, -1):
        L = next((v for (a, b), v in q['noses'].items() if abs((b if s > 0 else -a) - S) < .02), None); x_ = np.unique(np.round([u for u, _ in L], 4)) if L else X; f = (lambda x: float(np.interp(x, [u for u, _ in L], [v for _, v in L]))) if L else (lambda x: float(np.clip(q['steps'](x), 0, H)))
        for h, w in heights: [flat(p, 'Paint', [(a, s*(S - .004), f(a) + h), (b, s*(S - .004), f(b) + h), (b, s*(S - .004), f(b) + h + w), (a, s*(S - .004), f(a) + h + w)], (0, -s, 0), tint) for a, b in zip(x_[:-1], x_[1:])]


def divide(p, T, H, y0, y1, mat, tint, cope='c9c8c2', high=.95):
    """For `art` of a well: a wall between the stairs (below y0) and the escalators (above y1), with a pale coping."""
    q = p.climb; L = next(v for (a, b), v in q['noses'].items() if abs(b - y0) < .02); x_ = np.unique(np.round([.9] + [u for u, _ in L if .9 < u < T - .4] + [T - .4] + list(np.linspace(1., T - .5, 40)), 4)); f = lambda x: float(np.interp(x, [u for u, _ in L], [v for _, v in L])); g = lambda x: float(np.clip(q['steps'](x), 0, H)); low = lambda x: min(f(x), g(x)) - (.6 if x > 1. else 0.)
    low = {x: low(x) for x in x_}.get; f = lambda x, f=f: max(f(x), g(x))
    for a, b in zip(x_[:-1], x_[1:]):
        for y, s in ((y0, -1), (y1, 1)): flat(p, mat, [(a, y, low(a)), (b, y, low(b)), (b, y, f(b) + high), (a, y, f(a) + high)], (0, s, 0), tint)
        A, B = f(a) + high, f(b) + high
        for O, n in (([(a, y0 - .02, A + .05), (b, y0 - .02, B + .05), (b, y1 + .02, B + .05), (a, y1 + .02, A + .05)], (A - B, 0, b - a)), ([(a, y0 - .02, A), (b, y0 - .02, B), (b, y0 - .02, B + .05), (a, y0 - .02, A + .05)], (0, -1, 0)), ([(a, y1 + .02, A), (b, y1 + .02, B), (b, y1 + .02, B + .05), (a, y1 + .02, A + .05)], (0, 1, 0)), ([(a, y0 - .02, A), (b, y0 - .02, B), (b, y0, B), (a, y0, A)], (B - A, 0, a - b)), ([(a, y1 + .02, A), (b, y1 + .02, B), (b, y1, B), (a, y1, A)], (B - A, 0, a - b))): flat(p, 'Granite', O, n, cope)
        p.hits_box((a, y0, low(a)), (b, y1, max(A, B)))
    for u, v, z in ((0., x_[0], 0.), (x_[-1], T, H)): flat(p, 'Granite', [(u, y0, z), (v, y0, z), (v, y1, z), (u, y1, z)], (0, 0, 1), cope, axes=(0, 1))
    for x, s in ((x_[0], -1), (x_[-1], 1)): z = f(x); flat(p, 'Granite', [(x, y0 - .02, z - .02), (x, y1 + .02, z - .02), (x, y1 + .02, z + high + .05), (x, y0 - .02, z + high + .05)], (s, 0, 0), cope); [flat(p, 'Granite', [(x, y, z - .02), (x - s*.03, y, z - .02), (x - s*.03, y, z + high), (x, y, z + high)], (0, n, 0), cope) for y, n in ((y0 - .02, -1), (y1 + .02, 1))]


def sides(p, T, S, H, Z, C, noses):
    """The two sides of an open way up, stone from the floor to the steps, and its back under the upper floor."""
    under = C.get('under', H - .9); bend = np.r_[np.linspace(0, T, 25)]
    for s in (1, -1):
        L = next((v for (a, b), v in noses.items() if abs((b if s > 0 else -a) - S) < .02), None)
        m, t = C['wall'] if L else C.get('side', C['wall'])          # `side`: other stuff beside the escalators
        if L: X = [q[0] for q in L]; top = lambda x: float(np.interp(x, X, [q[1] for q in L])) + .10; q = np.unique(np.round(X, 4))
        else: top = lambda x: float(np.clip(Z(x), 0, H)) + (es.SHELF if a0_ - 1e-4 <= x <= T - a0_ + 1e-4 else .0); o_ = (T - reach(H))/2; q = np.unique(np.round(np.r_[a0_, o_ + np.linspace(3., 4.25, 7), T - o_ - np.linspace(3., 4.25, 7), T - a0_], 5)) if (a0_ := float((T - reach(H))/2 + NOSE)) else None
        for a, b in zip(q[:-1], q[1:]):
            flat(p, m, [(a, s*S, -.02), (b, s*S, -.02), (b, s*S, top(b)), (a, s*S, top(a))], (0, s, 0), t)
            if L: y = s*(S - .07); flat(p, m, [(a, y, top(a) - .40), (b, y, top(b) - .40), (b, y, top(b)), (a, y, top(a))], (0, -s, 0), t); flat(p, m, [(a, y, top(a)), (b, y, top(b)), (b, s*S, top(b)), (a, s*S, top(a))], (top(a) - top(b), 0, b - a), t)
        if L: flat(p, m, [(0, s*S, -.02), (0, s*(S - .07), -.02), (0, s*(S - .07), .10), (0, s*S, .10)], (-1, 0, 0), t)
        else: flat(p, m, [(T - a0_, s*S, -.02), (T, s*S, -.02), (T, s*S, H), (T - a0_, s*S, H)], (0, s, 0), t)
        y = sorted((s*(S - .06), s*(S + .02)))
        for a, b in zip(bend[:-1:4], bend[4::4]): p.hits_box((a, y[0], 0), (b, y[1], top(b) + 1.0))
    m, t = C['wall']; flat(p, m, [(T, -S, -.02), (T, S, -.02), (T, S, under), (T, -S, under)], (1, 0, 0), t)


def lamps(p, T, Zc, S, warm, n=5200):
    """Tubes across the climbing ceiling, every 2.4 m."""
    for x in np.arange(1.9, T - .6, 2.4):
        a, b = Zc(x - .05), Zc(x + .05); k = np.array([-(b - a)/.1, 0, 1.]); k = -k/np.linalg.norm(k); z = Zc(x)
        for y in (-S*.5, S*.5): c = np.array([x, y, z]) + k*.055; p.bar('Paint', c - [0, .62, 0], c + [0, .62, 0], .15, .055, k, 'e6e7e8', True); c = c + k*.012; p.bar('Lamp', c - [0, .58, 0], c + [0, .58, 0], .10, .012, k, 'ffffff', True); p.light((c + k*.02).round(4).tolist(), (1.1, .10), n, warm, look=k.round(4).tolist(), along=[0., 1., 0.])


# ---- a hall upstairs from few words, for the stations whose hall no photo shows well
def stock(piece, what, wall, pillar, floor_, ceiling='eeece8', skirt=(.34, BLACK), H=3.1, open_=sh.SIDE, rows=3.75, xs=(3.5, 8., 16., 20.), h=.32, beam='ebe8e4', lamps='tubes', warm=4300, doors=((17.9, 1),), art=None, band=None, seed=50, drop=2.62):
    """hall() with two rows of square pillars under beams. pillar: bands as in `pillar`; floor_(p); lamps: `tubes`, `panels` or `beams` (white beams across with tubes between them, as at İnşaatçılar); doors: (x, side); band: (height, height, tint) of strips let into the walls; open_: half width of the way down."""
    def ceil_(p):
        b0, b1 = rows - .32, rows + .32; X = np.linspace(0, 22., 9); sheet(p, X, np.linspace(-b0, b0, 3), H, ceiling)
        p.box('Paint', (.02, -b0, H - .05 if open_ > 4 else 2.84), (.32, b0, 3.95 if open_ > 4 else H + .02), beam, skip='Z')
        for s in (1, -1):
            p.box('Paint', (0, min(s*b0, s*b1), drop), (22., max(s*b0, s*b1), H), beam, skip='ZxX'); sheet(p, X, np.linspace(*sorted((s*b1, s*8.5)), 3), H - .12, ceiling)
            for a in np.arange(1.2, 20., 3.4): tube(p, a, a + 2.6, s*6.1, H - .21, 13000, warm)
            for z0, z1, t in band or (): q = sorted((s*8.5, s*8.492)); [flat(p, 'Paint', [(a, s*8.493, z0), (b, s*8.493, z0), (b, s*8.493, z1), (a, s*8.493, z1)], (0, -s, 0), t) for a, b in strips(0., 22., [(x - 1.38, x + 1.38) for x, d in doors if d == s])]
        if lamps == 'tubes': [tube(p, a, a + 2.8, y, H - .10, 12000, warm, .14) for a in np.arange(.9, 20., 3.4) for y in (-1.3, 1.3)]
        if lamps == 'panels': [panel(p, x, 0, H - .05, 1.2, 1.2, 17000, warm, 2, 2, d=.05, deep=.05) for x in np.arange(2.2, 21., 3.5)]
        if lamps == 'beams':
            for x in np.arange(1.6, 21.5, 1.6): p.prism('Paint', [(x - .22, H), (x - .15, drop + .08), (x + .15, drop + .08), (x + .22, H)], -b0, b0, 'y', beam, (False, False), closed=False)
            for x in np.arange(2.4, 21., 1.6): tube(p, -2.6, -.2, x, H - .09, 6200, warm, .10, along='y'); tube(p, .2, 2.6, x, H - .09, 6200, warm, .10, along='y')
    def pill(p): [pillar_(p, x, s*rows, h, pillar) for s in (1, -1) for x in xs]
    return hall(piece, what, dict(L=22., W=8.5, H=H, open=open_, wall=wall, skirt=skirt, doors=[(x, s, 2.7, 2.30) for x, s in doors], desk=(-2.6, 2.6, .95, 1.95), warm=warm, floor=floor_, ceiling=ceil_, pillars=pill, art=art), seed)


pillar_ = pillar
def strips(a, b, holes):
    """The pieces of a..b outside the holes."""
    out = []; x = a
    for u, v in sorted(holes): out += [(x, u)] if u > x + 1e-6 else []; x = max(x, v)
    return out + ([(x, b)] if b > x + 1e-6 else [])


def bar(a, b, w, tint): a, b = np.array(a, float), np.array(b, float); u = (b - a)/np.linalg.norm(b - a); n = np.array([-u[1], u[0]])*w/2; return ([tuple(a - n), tuple(b - n), tuple(b + n), tuple(a + n)], tint)
def chain(P, w, tint, close=False):
    """A broken line of pads for `floor`; every piece is longer by half its width, so that the corners are full."""
    P = [np.array(q, float) for q in P]; out = []
    for a, b in zip(P, P[1:] + (P[:1] if close else [])):
        u = (b - a)/np.linalg.norm(b - a)*w/2; out.append(bar(a - u, b + u, w, tint))
    return out
