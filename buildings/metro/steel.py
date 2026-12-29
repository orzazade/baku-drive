"""What the stations renewed in the 2010s share, for their own files (nothing of this is in Metro.glb): the slanting tunnel of polished steel with four or three lanes and lines of light,
the turnstiles of steel, rails of steel tube, the attendant's cell. metro-sahil/ and metro-icherisheher/ use it."""
import numpy as np
from math import cos, sin, tan, tau, pi, sqrt, radians
import escalator as es
from core import Part, lin, turn, shapes
from stations import flat, rail

LOOK = dict(steel='b4b6bd', seam='d8ba80', ring='e2cfa8', led=True, cheek='a3a5ab')          # colours of the tunnel; `tunnel` sets them for one station


def sheets():
    """Picture of steel sheets: smooth, with soft smears. Less than pure metal, so that they also show the light that falls on them and not only what they mirror."""
    from pictures import band, orm
    n = 1024; cloud, brush = band(n, 1, 6, 31), band(n, 30, 420, 32, .06, 1); g = .94 + .010*cloud + .008*brush; return np.stack([g, g, g], 2), orm(np.ones((n, n)), np.clip(.27 + .015*cloud + .012*brush, .1, 1)*.8, .78), None


def speckles():
    """Coarse speckled granite, polished, 1.2 m: hard-edged black, cream and rusty grains of about half a centimetre, no clouds, the shine even. The corner colours of the floor and of the feet tint it."""
    from pictures import band, orm
    from draw import hexa
    n = 2048; a, b, c, d = band(n, 60, 165, 61), band(n, 52, 150, 62), band(n, 260, 800, 63), band(n, 48, 130, 65); step = lambda v, lo, w: np.clip((v - lo)/w, 0, 1); dark = step(a + .25*c, .62, .30); pale = step(b, .55, .35)*(1 - dark); rust = step(d, .75, .35)*(1 - dark)*(1 - pale); g = (.66 + .045*c)[..., None]*hexa('fff6ea')
    for k, tint, m in ((rust, 'a97f58', .75), (pale, 'fffaf0', .85), (dark, '2a241f', .88)): g = g*(1 - k[..., None]*m) + hexa(tint)*k[..., None]*m
    lin = lambda v: np.where(v < .04045, v/12.92, ((v + .055)/1.055)**2.4); g = np.clip(g, .02, 1); g = g*(np.array([.4266, .3921, .3502])/lin(g).mean((0, 1)))**(1/2.4)          # as bright as the first picture of this stone, so that all tints stay right
    return np.clip(g, 0, 1), orm(np.ones((n, n)), np.clip(.085 + .010*c + .025*dark, .05, 1), 0.), None


def vault(p, Z, X, ribs, n=28, lift=None, end=None):
    """Sheets of polished steel, a thin seam at every rib and one along the crown. lift(x): how much higher than usual the vault begins; end: it stops at this x."""
    X = np.asarray(X, float); X = X if end is None else np.unique(np.r_[X[X < end - 1e-6], end]); up = lift or (lambda x: np.zeros_like(np.asarray(x, float))); q = np.linspace(0, pi, n + 1)
    P = lambda x, a, o=0.: np.stack([x, (es.WALL - o)*np.cos(a), Z(x) + up(x) + es.SHELF + (es.VAULT - o)*np.sin(a)], -1); run = np.r_[0, np.cumsum(np.hypot(np.diff(X), np.diff(Z(X))))]
    A, B = np.meshgrid(X, q); T = P(A, B); toward = np.stack([0*A, -np.cos(B), -np.sin(B)], -1); uv = lambda a, b: np.stack([np.interp(a, X, run), b*3], 2)
    p.sheet('Metal', P, A, B, (float(X.mean()), 0, float(Z(X.mean()) + up(X.mean())) + 1.2), LOOK['steel'], uv); w = .016; o = .012
    for x in ribs:
        if end is not None and x > end - .1: continue
        for (a, b), (c, d), look in (((x - w, x + w), (o, o), None), ((x - w, x - w), (0, o), -1), ((x + w, x + w), (0, o), 1)):
            f = (lambda s, t, a=a, b=b, c=c, d=d: P(a + (b - a)*s, t, c + (d - c)*s)); p.sheet('Metal', f, *np.meshgrid([0, 1.], q), (x + (look or 0)*3, 0, float(Z(x) + up(x)) + 1.2), LOOK['seam'], lambda s, t: np.stack([s*.05, t*3], 2))
    crown = lambda x, y, h=.011: np.stack([x, y, Z(x) + up(x) + es.SHELF + es.VAULT - h - .0014], -1); p.sheet('Metal', crown, *np.meshgrid(X, [-.022, .022]), (0, 0, -1, 0), LOOK['seam'], lambda a, b: np.stack([np.interp(a, X, run), b], 2))
    if lift is not None:
        for s in (-1, 1): p.sheet('Metal', lambda x, t, s=s: np.stack([x, 0*x + s*es.WALL, Z(x) + es.SHELF + up(x)*t], -1), *np.meshgrid(X, [0, 1.]), (0, -s, 0, 0), LOOK['cheek'])


def collar(p, x, s, tint=None):
    """The wall at the lower end of the tunnel: a broad ring of pale gold metal round the opening, larger than the hall before it."""
    z0 = float(es.RISE_HEAD) if s > 0 else 0.; q = np.linspace(pi, 0, 37); arch = [(es.WALL*cos(t), z0 + es.SHELF + es.VAULT*sin(t)) for t in q]; W, top = 4.4, z0 + 5.2; c = tint or LOOK['ring']; f = lambda P: flat(p, 'Metal', [(x, *k) for k in P], (s, 0, 0), c)
    for a, b in zip(arch[:-1], arch[1:]): f([a, b, (b[0], top), (a[0], top)])
    for u, v in ((-W, -es.WALL), (es.WALL, W)): f([(u, z0 - .02), (v, z0 - .02), (v, z0 + es.SHELF), (u, z0 + es.SHELF)]); f([(u, z0 + es.SHELF), (v, z0 + es.SHELF), (v, top), (u, top)])
    for a, b in zip(arch[:-1], arch[1:]):          # raised lip on the edge of the opening
        u = lambda k, o: (k[0]*(1 + o/es.WALL), z0 + es.SHELF + (k[1] - z0 - es.SHELF)*(1 + o/es.VAULT)); m = np.array([0, (a[0] + b[0])/2, (a[1] + b[1])/2 - z0 - es.SHELF]); m = m/np.linalg.norm(m); d = x + s*.045
        flat(p, 'Metal', [(d, *u(a, 0)), (d, *u(b, 0)), (d, *u(b, .05)), (d, *u(a, .05))], (s, 0, 0), c); flat(p, 'Metal', [(x, *u(a, 0)), (x, *u(b, 0)), (d, *u(b, 0)), (d, *u(a, 0))], -m, c, axes=(0, 1)); flat(p, 'Metal', [(x, *u(a, .05)), (x, *u(b, .05)), (d, *u(b, .05)), (d, *u(a, .05))], m, c, axes=(0, 1))


def lines(p, Z, X):
    """A line of light along both skirts of every lane."""
    for k in es.LANES:
        for s in (-1, 1):
            y = k*es.SPACE + s*.5475; es.loft(p, 'Lamp', Z, X, [(y, .150), (y, .172)], 'ffffff', s)
            for d, a, b in ((1, .146, .150), (1, .172, .176)): es.loft(p, 'Metal', Z, X, [(y, a), (y, b)], 'c9cbd0', s)


def drums(p, x, s, z0):
    """Round caps of steel between the handrails where the balustrades begin, over the flat plates of escalator.py. x: front of the balustrades, s: the way out (1 or -1), z0: the landing."""
    R = .335; zc = z0 + .945 - R; q = np.linspace(pi/2, -pi/2, 15); w = .664
    for a, b in es.fields(w):
        P = [(x + s*R*.95*cos(t), zc + R*sin(t)) for t in q]
        for (x0, w0), (x1, w1), t in zip(P[:-1], P[1:], (q[:-1] + q[1:])/2): n = (s*cos(t), 0, sin(t)); p.oriented('Metal', [(x0, a, w0), (x0, b, w0), (x1, b, w1), (x1, a, w1)], [n]*4, [(a, t), (b, t), (b, t + .07), (a, t + .07)], [(0, 1, 2), (0, 2, 3)], 'c6c8cb')
        for y, k in ((a, -1), (b, 1)): p.oriented('Metal', [(u, y, h) for u, h in P], [(0, k, 0)]*len(P), [(u, h) for u, h in P], [(0, i, i + 1) for i in range(1, len(P) - 1)], 'b2b4b8')
        e = sorted((x + s*.021, x + s*.16)); p.box('Metal', (e[0], a + .01, z0), (e[1], b - .01, zc - R*.7), 'a9acb0', skip='z')


def panels(p, Z, xs, gaps, lumen=3000, half=.42, warm=5200):
    """Lit panels in the decks between two lanes. gaps: middles of those decks."""
    t = np.array([cos(es.A30), 0, sin(es.A30)])
    for x in xs:
        cut = lambda h: np.linspace(x - h, x + h, 2 if abs(float(Z(x - h) + Z(x + h) - 2*Z(x))) < 1e-6 else 9)          # finer where the slope bends
        for m in gaps:
            f = lambda a, b, o=.005: np.stack([a, b, Z(a) + es.SHELF + o], -1); p.sheet('Lamp', f, *np.meshgrid(cut(half), [m - .055, m + .055]), (0, 0, 1, 0)); p.sheet('Metal', lambda a, b: f(a, b, .0025), *np.meshgrid(cut(half + .02), [m - .075, m + .075]), (0, 0, 1, 0), 'd6d8dc')
            z0, z1 = float(Z(x - half)), float(Z(x + half)); u = np.array([2*half, 0, z1 - z0]); u = u/np.linalg.norm(u); n = np.array([-u[2], 0, u[0]]); p.light((x, m, float(Z(x)) + es.SHELF + .02), (.9, .12), lumen, warm, look=n.round(4).tolist(), along=u.round(4).tolist())


def wall_light(p, Z, xs, lumen=5200, warm=5000):
    """Slim lamps low on both sides of the vault, which throw their light over the steel."""
    a = .16; y = es.WALL*cos(a) - .03; h = es.SHELF + es.VAULT*sin(a)
    for x in xs:
        for s in (1, -1):
            u = np.array([cos(es.A30), 0, sin(es.A30)]) if Z(x + .1) - Z(x - .1) > .05 else np.array([1., 0, 0]); q = np.array([x, s*y, float(Z(x)) + h]); p.bar('Metal', q - u*.62, q + u*.62, .09, .05, (0, -s, .0), 'b9bcc0', caps=True); p.bar('Lamp', q - u*.58 + [0, -s*.004, 0], q + u*.58 + [0, -s*.004, 0], .05, .003, (0, -s, .0), caps=True); p.light(tuple(q + [0, -s*.05, 0]), (1.1, .06), lumen, warm, look=[0., -s*.8, .6], along=u.round(4).tolist())


class tunnel:
    """with tunnel(LANES=..., SPACE=1., DECK=..., PANEL=...): the makers of escalator.py give this tunnel."""
    def __init__(s, open_=False, look=None, **k): s.o = es.other(vault=(lambda *a, **q: None) if open_ else vault, collar=(lambda *a, **q: None) if open_ else collar, OPEN=open_, **k); s.look = look or {}
    def __enter__(s): s.o.__enter__(); s.old = dict(LOOK); LOOK.update(s.look)
    def __exit__(s, *e): s.o.__exit__(*e); LOOK.clear(); LOOK.update(s.old)


def arrive(name, what, end, raise_, seed=27, gaps=(), lumen=3000):
    """The last ten metres of the slope below a floor: two times EscalatorMiddle in length. The vault leaves the slope and rises towards the wall in which it ends, at x = end; from there on the slope lies open."""
    L = 2*es.MIDDLE; p = Part(name, what, seed=seed, limit=30000); p.length = round(L, 4); Z = lambda x: np.asarray(x, float)*tan(es.A30); lift = lambda x: raise_*np.clip(np.asarray(x, float)/end, 0, 1)**2*(3 - 2*np.clip(np.asarray(x, float)/end, 0, 1))
    es.balustrades(p, Z, np.array([0, L])); vault(p, Z, np.linspace(0, end, 9), np.arange(1.08, L, 2.165), lift=lift, end=end)
    if LOOK['led']: lines(p, Z, np.array([0, L]))
    panels(p, Z, (es.MIDDLE*.5, es.MIDDLE*1.5), gaps, lumen); es.slope(p, np.linspace(0, L, 9), Z); p.more.update(rise=5.0, path=es.path(Z, 0, L, 3), lanes=[k*es.SPACE + 0. for k in es.LANES], open_from=round(end, 3)); return p


def shelf_line(x):
    """Height of the decks over the floor above, x from the end of the landing (negative: down the slope). For the walls of the pit."""
    return (float(es.head_line(max(x + es.HEAD, 0.))) if x > -es.HEAD else (x + es.HEAD)*tan(es.A30)) - es.RISE_HEAD + es.SHELF


# ---- things of steel that stand in the halls
def gate(name, uv_reader, side=1, what=''):
    """One post of the row of turnstiles, 1.25 m long, with its three arms; the way in runs along +y (from -y to +y). x = 0 is the middle of the post, the arms reach to +x*side."""
    p = Part(name, what or 'Turnstile of steel: rounded post with a reader, three arms towards the next one', seed=31, limit=900); w, y0, y1, h = .14, -.62, .62, 1.0; steel = 'b7b8ba'
    O = [(-w, y0 + .10)] + [(w*cos(t), y0 + .10 + .10*sin(t)) for t in np.linspace(pi, 2*pi, 9)[1:-1]] + [(w, y0 + .10), (w, -.30), (w, y1 - .05), (w - .05, y1), (-w + .05, y1), (-w, y1 - .05), (-w, -.30)]
    p.prism('Metal', O, 0, h - .13, 'z', steel, (False, False), smooth=False); lid = lambda y: h - .012 - .10*max(0., (-.30 - y)/.32); a = [(x, y, h - .13) for x, y in O]; c = [(x, y, lid(y)) for x, y in O]          # the lid slopes down to the reader
    for i in range(len(O)): j = (i + 1) % len(O); p.poly('Metal', [a[i], a[j], c[j], c[i]], None, 'c9cacc')
    front = [q for q in c if q[1] < -.299]; back = [q for q in c if q[1] > -.301]; front = [front[-1], *front[:-1]]; cut = [front[0], front[-1]]
    p.poly('Metal', front, None, 'd2d3d5'); p.poly('Metal', back, None, 'c4c5c8')
    n = np.array([0, -.10, .32]); n = n/np.linalg.norm(n); g = lambda x, y: np.array([x, y, lid(y)]) + n*.004; u = uv_reader
    p.poly('Print', [g(-.085, -.50), g(.085, -.50), g(.085, -.335), g(-.085, -.335)], [(u[0], u[1]), (u[2], u[1]), (u[2], u[3]), (u[0], u[3])]); p.box('Paint', (-.035, .40, h - .012), (.035, .52, h + .012), 'c8261f', skip='z')
    hub = np.array([side*w, .05, h - .20])
    p.rod('Metal', [tuple(hub), tuple(hub + [side*.05, 0, 0])], .06, 12, '8d8f92')
    for d in ((side*.50, 0., .06), (side*.18, -.30, -.40), (side*.18, .30, -.40)): p.rod('Metal', [tuple(hub + [side*.04, 0, 0]), tuple(hub + [side*.04, 0, 0] + np.array(d))], .017, 8, 'e2e3e5')
    p.box('Paint', (side*(w + .001) - (.0 if side > 0 else .002), -.42, .34), (side*(w + .001) + (.002 if side > 0 else .0), -.12, .74), '26282b', skip='x' if side > 0 else 'X'); p.hits_box((-w, y0, 0), (w, y1, h)); p.hits_box((min(side*w, side*(w + .55)), -.02, .6), (max(side*w, side*(w + .55)), .12, .9)); return p


def fence(name, L=1.55, bars=3, h=1.02, what=''):
    """A length of rail that stands on its own: a frame of steel tube with bars, x from 0 to L."""
    p = Part(name, what or f'Rail of steel tube, {L} m', seed=32, limit=900); c = 'c9cbcd'; r = .024; e = .10
    p.rod('Metal', [(r, 0, 0), (r, 0, h - e), (r + e*.3, 0, h - e*.3), (r + e, 0, h), (L - r - e, 0, h), (L - r - e*.3, 0, h - e*.3), (L - r, 0, h - e), (L - r, 0, 0)], r, 10, c)
    for i in range(1, bars): z = .10 + (h - .10)*i/bars; p.rod('Metal', [(r, 0, z), (L - r, 0, z)], .016, 8, c)
    for x in (r, L - r): p.box('Metal', (x - .05, -.05, 0), (x + .05, .05, .012), 'b0b2b5', skip='z')
    p.hits_box((0, -.04, 0), (L, .04, h)); return p


def cell(name, uv_board, what='', frame='c9cccf', w=.75, d=.65, h=2.35):
    """The attendant's cell: grey frame, glass on all sides, a door with a window at the back, a board on top. It looks to -y."""
    p = Part(name, what or 'Cell of the attendant at the turnstiles, 1.5 by 1.3 m', seed=33, limit=1500); u = uv_board
    p.box('Paint', (-w, -d, 0), (w, d, .95), frame, .008, skip='zZ'); p.box('Paint', (-w - .015, -d - .015, 2.02), (w + .015, d + .015, h), frame, faces={'y': (u, 'Print', None), 'Y': (u, 'Print', None)})
    for x in (-w + .035, w - .035, .10):
        for y in (-d + .035, d - .035): p.box('Paint', (x - .035, y - .035, .95), (x + .035, y + .035, 2.02), frame, skip='zZ')
    for (a, b), (c, e) in (((-w + .07, -d + .02), (.065, -d + .03)), ((.135, -d + .02), (w - .07, -d + .03)), ((-w + .07, d - .03), (.065, d - .02)), ((.135, d - .03), (w - .07, d - .02)), ((-w + .02, -d + .07), (-w + .03, d - .07)), ((w - .03, -d + .07), (w - .02, d - .07))): p.box('Glass', (a, b, .98), (c, e, 2.0), skip='zZ')
    p.box('Paint', (-w + .003, -d + .003, .90), (w - .003, d - .003, .945), '8f9599'); p.box('Paint', (-.45, -.25, .945), (-.05, .02, .99), '2b2e31', skip='z'); p.box('Paint', (-.40, .05, .945), (-.10, .09, 1.30), '1c1e20', skip='z'); p.box('Paint', (.25, -.2, .945), (.6, .1, 1.0), 'b8443a', skip='z')
    p.box('Metal', (.16, d + .001, 1.02), (.19, d + .05, 1.16), 'e0e2e4', skip='y'); p.hits_box((-w, -d, 0), (w, d, h)); return p
