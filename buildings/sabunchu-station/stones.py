"""The two stones of the Sabunchu station and what is made of them: sawn golden blocks, rough white blocks, windows, rails, mouldings.
Local axes are those of kit/mason.py: u to the right, d out of the wall, z up."""
import numpy as np
from math import pi, tau, sin, cos, hypot
import mason as m, finestone as f, carve as c, mosque as q

SAND, WHITE, PALE = np.array([.450, .341, .226]), np.array([.552, .480, .365]), np.array([.500, .425, .318])          # round 2: less yellow, about a sixth darker; the game's sun makes them 1.3 times lighter
PLASTER = np.array([.455, .398, .315])                            # the ground floor of the wing: pale smooth facing
WARM = np.array([[.450, .341, .226], [.500, .391, .272], [.430, .307, .186], [.368, .312, .234], [.522, .427, .314], [.390, .268, .162], [.436, .358, .238]]); SHARE = np.array([.28, .20, .16, .12, .11, .05, .08])          # base, cream, brown, grey, pale, rust, olive
FRAME, BRONZE, RED, WINE = np.array([.72, .72, .70]), np.array([.285, .262, .200]), np.array([.092, .017, .012]), np.array([.150, .012, .022])
MORTAR = SAND*.42
ROWS = np.round(np.arange(-3.33, 36., .37), 4)                    # one height of rows all round, so that they meet at the corners
f.JOINT = .78                                                     # hair joints filled nearly level with the face
dice = np.random.default_rng(1926)
_n = [500]
def seed(): _n[0] += 1; return _n[0]


def look(kind='sand'):
    def g(n, u, z, rng):
        if kind in ('white', 'plaster'): t = (WHITE if kind == 'white' else PLASTER)*(1 + rng.normal(0, .035 if kind == 'white' else .022, n))[:, None]
        else:
            t = WARM[rng.choice(len(WARM), n, p=SHARE)]*(1 + rng.normal(0, .045, n))[:, None]
            if kind in ('even', 'back'): t = t*.45 + SAND*1.04*.55
        return t*(1 + rng.normal(0, 1, n)[:, None]*np.array([.010, 0, -.020])), rng.normal(0, .0003, n)
    return g


def sand(u0, u1, z0, z1, d=0., holes=(), core=(0., 0.), drips=(), kind='sand', outline=None, length=(.44, .92)):
    """Sawn blocks."""
    if u1 - u0 < .02 or z1 - z0 < .02: return
    near = [h for h in holes if min(p[0] for p in h) < u1 and max(p[0] for p in h) > u0 and min(p[1] for p in h) < z1 and max(p[1] for p in h) > z0]
    if kind == 'plaster': length = (1.2, 2.)
    if kind == 'back': length = (1.1, 1.9)                            # walls of the yard: large blocks, nobody comes near
    f.wall(u0, u1, z0, z1, d, near, outline=outline, zs=ROWS[::2] if kind in ('back', 'plaster') else ROWS, length=length, look=look(kind), seed=seed(), bevel=.0018, sink=.0007, core=core, drips=drips, deep=-.4 if z0 < -1 else None)


def spun(*a, **k): f.spun(*a, bevel=.002, sink=.0009, **k)


def _noise(U, Z, step, salt):
    a, b = U/step + 311.3, Z/step + 97.7; i, j = np.floor(a).astype(int), np.floor(b).astype(int); x, y = a - i, b - j; x, y = x*x*(3 - 2*x), y*y*(3 - 2*y); r = 0
    for p in (0, 1):
        for s in (0, 1): r = r + m.SALT[((i + p)*73856093 ^ (j + s)*19349663 ^ salt*83492791) % 4096]*np.where(p, x, 1 - x)*np.where(s, y, 1 - y)
    return r


COURSE = 2.2/12
def white(u0, u1, z0, z1, d=0., cut=None, step=.15, high=.009):
    """Blocks with a rough, broken face, as they stand between the sawn ones: the breaks are a picture (textures.py), the skin itself swells a little. Its rim lies at d. cut(U, Z) -> True where there is stone."""
    if u1 - u0 < .05 or z1 - z0 < .05: return
    k = seed(); rng = np.random.default_rng(k); nu, nz = max(3, round((u1 - u0)/step)), max(3, round((z1 - z0)/step)); a, b = np.linspace(u0, u1, nu + 1), np.linspace(z0, z1, nz + 1)
    if nu > 4: a[1], a[-2] = u0 + .035, u1 - .035
    if nz > 4: b[1], b[-2] = z0 + .035, z1 - .035
    U, Z = np.meshgrid(a, b); rim = np.minimum(np.minimum(U - u0, u1 - U), np.minimum(Z - z0, z1 - Z)); H = np.clip(rim/.03, 0, 1)*(.45 + .9*_noise(U, Z, .24, k)); Y = d + H*high; gu, gz = np.gradient(Y, a, axis=1), np.gradient(Y, b, axis=0); N = np.stack([-gu*.6, np.ones_like(gu), -gz*.6], 2); N /= np.linalg.norm(N, axis=2)[..., None]
    F = m.grid_faces(nu + 1, nz + 1)
    if cut is not None: F = F[cut(U, Z).ravel()[F].any(1)]
    C = WHITE*(1 + .16*(_noise(U, Z, .55, k + 3) - .5))[..., None]*(1 + rng.normal(0, .015)); used = np.zeros(H.size, bool); used[F] = True; new = np.cumsum(used) - 1; uv = np.stack([U + rng.random()*2.2, Z + int(rng.integers(12))*COURSE], 2)
    m.put('HeroRough', np.stack([U, Y, Z], 2).reshape(-1, 3)[used], N.reshape(-1, 3)[used], new[F], uv.reshape(-1, 2)[used]/m.TILE, C.reshape(-1, 3)[used])


def mass(u0, u1, d0, d1, z0, z1, tone=None):
    """The plain body behind the skins, so that no look slips through a joint."""
    m.box(u0, u1, d0, d1, z0, z1, bevel=0, tone=MORTAR if tone is None else tone)


def side(u, d0, d1, z0, z1, s, kind='sand', drips=()):
    """The flank of something that stands out from d0 to d1. s: 1 looks to the right, -1 to the left."""
    if d1 - d0 < .015: return
    with m.at(u, -d1, 1 if s > 0 else 3):
        a, b = (0., d1 - d0) if s > 0 else (d0 - d1, 0.)
        if kind == 'white' and d1 - d0 < .9: m.flat(m.rect((a + b)/2, b - a, z0, z1), 0., 'HeroRough', tone=WHITE*dice.uniform(.95, 1.03))
        elif d1 - d0 < .30: m.flat(m.rect((a + b)/2, b - a, z0, z1), 0., tone=SAND*dice.uniform(.93, 1.04))
        elif kind == 'white': white(a, b, z0, z1)
        else: sand(a, b, z0, z1, 0., kind=kind, drips=drips)


def flat_top(u0, u1, d0, d1, z, up=True, tone=None): m.under([(u0, u1)], d0, d1, z, up, tone=SAND*.80 if tone is None else tone)


def ledge(path, prof, tone=None, **k):
    """A moulding of sand stone. prof: (out, z)."""
    keep = m.TRIM, m.TONES; m.TRIM = SAND*1.03 if tone is None else tone; m.TONES = np.array([m.TRIM*x for x in (1., 1.05, .95, 1.08, .90)]); k.setdefault('stone', 1.1); m.moulding(path, prof, **k); m.TRIM, m.TONES = keep


def edging(line, prof, d, tone=None, shut=False, **k): k.setdefault('ends', not shut); c.edge(line, prof, d, tone=SAND*1.04*dice.uniform(.97, 1.03) if tone is None else tone, shut=shut, **k)
def roll(r, out=None): out = out or r; return [(-r, -.012), (-r, out*.45), (-r*.55, out*.9), (0., out), (r*.55, out*.9), (r, out*.45), (r, -.012)]          # a raised band for `edging`
def band(w, h): return [(-w/2, -.012), (-w/2, h*.7), (-w/2 + .012, h), (w/2 - .012, h), (w/2, h*.7), (w/2, -.012)]


def reveal(poly, d0, d1, tone=None, foot=False): m.around(m.grow(poly, -.0016), [(0, d0 - d1), (0, 0)], d1, skip_foot=foot, tone=SAND*dice.uniform(.93, 1.03) if tone is None else tone)


def sticks(lines, w, d0, d1, tone=FRAME, mat='HeroWood'):
    """Glazing bars along any line: (points) with their front at d1."""
    V, N, F, b = [], [], [], 0
    for l in lines:
        p = np.asarray(l, float)
        for i in range(len(p) - 1):
            a, e = p[i], p[i + 1]; t = e - a; L = np.linalg.norm(t)
            if L < 1e-4: continue
            t /= L; s = np.array([-t[1], t[0]])*w/2; a, e = a - t*w*.12*(i > 0), e + t*w*.12*(i < len(p) - 2); lift = .0011*(b//12 % 5)
            for k in (1, -1): V += [(a[0] + k*s[0], d0, a[1] + k*s[1]), (e[0] + k*s[0], d0, e[1] + k*s[1]), (e[0] + k*s[0], d1 + lift, e[1] + k*s[1]), (a[0] + k*s[0], d1 + lift, a[1] + k*s[1])]; N += [(k*s[0], 0, k*s[1])]*4
            V += [(a[0] + s[0], d1 + lift, a[1] + s[1]), (e[0] + s[0], d1 + lift, e[1] + s[1]), (e[0] - s[0], d1 + lift, e[1] - s[1]), (a[0] - s[0], d1 + lift, a[1] - s[1])]; N += [(0, 1., 0)]*4; b += 12
    if V: N = np.array(N, float); N /= np.linalg.norm(N, axis=1)[:, None]; m.put(mat, V, N, m.quads(len(V)//4), np.array(V)[:, [0, 2]]/m.TILE, tone)


ROOMS = [i for i in range(32)]
def glass(poly, d, cols=(.5,), bars=(.72,), tone=FRAME, frame=.065, sash=.045, tint=(1., 1., 1.), extra=(), foot=True, kind=None, plain=False):
    """A window: frame, bars, leaning panes; extra: more bars as lines. tint colours the panes (the museum has brown glass)."""
    a = len(m.store.get('HeroPane', dict(C=[]))['C']); m.window([tuple(map(float, p)) for p in poly], d, cols, bars, frame, sash, wood=np.asarray(tone)*dice.uniform(.94, 1.04), kind=kind, foot=foot)
    for i in range(a, len(m.store['HeroPane']['C'])): m.store['HeroPane']['C'][i] = (m.store['HeroPane']['C'][i]*np.asarray(tint)).astype(np.float32)
    if plain:
        for i in range(a, len(m.store['HeroPane']['UV'])): m.store['HeroPane']['UV'][i] = np.tile(np.array(PLAIN, np.float32), (len(m.store['HeroPane']['UV'][i]), 1)); m.store['HeroPane']['C'][i] = np.tile(np.array(BROWN, np.float32)*dice.uniform(.85, 1.15), (len(m.store['HeroPane']['C'][i]), 1))
    if len(extra): sticks(extra, sash*.95, d - .06, d - .004, tone)


BROWN, PLAIN = (.74, .50, .43), (.030, .867)                      # the museum: brown film behind the glass, and a spot of the picture without any drawing
def rail(u0, u1, d, z0, z1, pitch=.27, deep=.26, tone=None):
    """A row of small posts between two stones: square head, round neck with rings, square foot. d: the front of the rail."""
    t = PALE if tone is None else tone; k = max(2, round((u1 - u0)/pitch)); us = u0 + (np.arange(k) + .5)*(u1 - u0)/k; h = z1 - z0; w = min(.17, (u1 - u0)/k*.62); y = d - deep/2
    m.box(u0, u1, d - deep, d, z1 - .15, z1, tone=SAND*1.05); m.box(u0, u1, d - deep - .01, d + .025, z0, z0 + .09, tone=SAND)
    a, b = z0 + .09, z1 - .15; r = w*.40; hh = b - a
    m.boxes(np.stack([us, np.full(k, y), np.full(k, b - .055)], 1), (w, w, .11), tone=t*1.03, bevel=.012); m.boxes(np.stack([us, np.full(k, y), np.full(k, a + .05)], 1), (w, w, .10), tone=t*.95, bevel=.012)
    m.turned(us, y, [(r*1.25, a + .08), (r*1.25, a + .13), (r, a + .15), (r, a + hh*.34), (r*1.2, a + hh*.36), (r*1.2, a + hh*.40), (r*.96, a + hh*.42), (r*.92, b - .20), (r*1.2, b - .18), (r*1.2, b - .135), (r, b - .09)], 10, False, tone=t)


def coping(path, z, out=.06, back=.45, high=.12, tone=None):
    """The top of a wall: a flat stone that sheds the rain. path runs along the front."""
    ledge(path, [(-.02, z - high), (out*.5, z - high + .03), (out, z - high + .05), (out, z - .015), (out - .015, z), (-back, z), (-back, z - high), (-.02, z - high)], tone=tone, caps=True)


_c = (1.155**2 - 1)/2                                              # the arches of the house: two arcs that meet in a soft tip, like the big gate measures
def arc(t): return np.sqrt(np.maximum((1 + _c)**2 - (np.abs(t) + _c)**2, 0))/1.155   # height at t half widths from the middle, 0 to 1
def arched(uc, half, z0, spring, high, n=10):
    t = np.linspace(0, np.arccos(_c/(1 + _c)), n + 1); x, z = (1 + _c)*np.cos(t) - _c, (1 + _c)*np.sin(t)/1.155; r = [(uc + half*a, spring + high*b) for a, b in zip(x, z)]; l = [(uc - half*a, spring + high*b) for a, b in zip(x[:-1], z[:-1])][::-1]
    return [(uc - half, z0), (uc + half, z0)] + (r + l if spring - z0 > 1e-6 else r[1:] + l[:-1])
def under(U, Z, x, half, spring, high): return (np.abs(U - x) < half) & (Z < spring + high*arc((U - x)/half))     # below such an arch?
def semi(uc, half, z0, spring, n=18): return m.arch(uc, half, z0, spring, n)
def crown(line): return np.asarray(line)[1:]                        # an opening without its foot: from the right foot over the top to ...
def over(poly): p = np.asarray(poly, float); return np.concatenate([p[1:], p[:1]])     # the open line of an arch, right foot, tip, left foot
def low_arch(uc, half, z0, spring, rise, n=12):
    """A flat arch: part of a circle."""
    R = (half*half + rise*rise)/(2*rise); a = np.arcsin(min(1., half/R)); t = np.linspace(-a, a, n + 1)[::-1]; return [(uc - half, z0), (uc + half, z0)] + [(uc + R*sin(x), spring + rise - R + R*cos(x)) for x in t]
