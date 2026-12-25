"""Kufic letters as heights in metres. textures.py turns them into a picture; the minaret and the slab beside the street door wear it."""
import numpy as np
from math import pi, cos, sin, tau
from parts import BANDS, WIDE


def blur(a, s, wrap=True):
    k = [np.fft.fftfreq(m) for m in a.shape]; return np.real(np.fft.ifft2(np.fft.fft2(a)*np.exp(-2*(pi*s)**2*(k[0][:, None]**2 + k[1][None]**2))))


def slope(H, k):
    gx = (np.roll(H, -1, 1) - np.roll(H, 1, 1))*k/2; gy = (np.roll(H, -1, 0) - np.roll(H, 1, 0))*k/2; n = np.stack([-gx, -gy, np.ones_like(H)], 2)*[1., 1., 1.]; return n/np.linalg.norm(n, axis=2)[..., None]*.5 + .5


class Board:
    """A stretch of stone, w by h metres, k points for a metre. Strokes and leaves stand out of it."""
    def __init__(s, w, h, k, wrap=False): s.k, s.w, s.h, s.wrap = k, w, h, wrap; s.H = np.zeros((round(h*k), round(w*k)))
    def window(s, P, r):
        lo = np.floor((P.min(0) - r)*s.k).astype(int); hi = np.ceil((P.max(0) + r)*s.k).astype(int) + 1; lo[1], hi[1] = max(lo[1], 0), min(hi[1], s.H.shape[0])
        if not s.wrap: lo[0], hi[0] = max(lo[0], 0), min(hi[0], s.H.shape[1])
        if (hi <= lo).any(): return None
        i, j = np.arange(lo[1], hi[1]), np.arange(lo[0], hi[0]); return i, j, (j + .5)/s.k, (i + .5)/s.k
    def put(s, i, j, h, mode='max', where=None):
        jj = j % s.H.shape[1]; o = s.H[np.ix_(i, jj)]; s.H[np.ix_(i, jj)] = np.maximum(o, h) if mode == 'max' else np.where(where, h, o)
    def stroke(s, P, wide, high, soft=.4, round_=.25, over=0.):
        """A raised line along P. wide: one width or one for each point; over: it passes over what is there, with a gap this wide beside it."""
        P = np.asarray(P, float); r = np.broadcast_to(np.asarray(wide, float)/2, (len(P),)); f = s.window(P, r.max() + over + 1.5/s.k)
        if f is None: return
        i, j, x, y = f; X, Y = np.meshgrid(x, y); D = np.full(X.shape, 9.)
        for (a, b), ra, rb in zip(zip(P[:-1], P[1:]), r[:-1], r[1:]):
            d = b - a; l = max(d@d, 1e-12); t = np.clip(((X - a[0])*d[0] + (Y - a[1])*d[1])/l, 0, 1); e = np.hypot(X - a[0] - t*d[0], Y - a[1] - t*d[1])/np.maximum(ra + (rb - ra)*t, 1e-5); D = np.minimum(D, e)
        h = high*np.clip((1 - D)/soft, 0, 1)**.8*(1 - round_*np.clip(D, 0, 1)**2)
        if over: s.put(i, j, h, 'set', D < 1 + over/r.max())
        else: s.put(i, j, h)
    def leaf(s, p, a, long, wide, high, bend=0., vein=True):
        """A pointed leaf from p in direction a, hollow along its middle."""
        t = np.linspace(0, 1, 9); g = a + bend*t; q = np.cumsum(np.stack([np.cos(g), np.sin(g)], 1)*long/8, 0) + p - np.array([cos(a), sin(a)])*long/8; w = wide*np.sin(np.pi*np.clip(t*.92 + .06, 0, 1))**.8*(1 - .35*t); s.stroke(q, np.maximum(w, .0012), high, .45, .1)
        if vein and wide > .012: f = s.window(q[1:-1], .003); f and s.groove(q[1:-1], wide*.16, high*.45)
    def groove(s, P, wide, deep):
        f = s.window(P, wide)
        if f is None: return
        i, j, x, y = f; X, Y = np.meshgrid(x, y); D = np.full(X.shape, 9.)
        for a, b in zip(P[:-1], P[1:]): d = b - a; l = max(d@d, 1e-12); t = np.clip(((X - a[0])*d[0] + (Y - a[1])*d[1])/l, 0, 1); D = np.minimum(D, np.hypot(X - a[0] - t*d[0], Y - a[1] - t*d[1])/wide)
        jj = j % s.H.shape[1]; s.H[np.ix_(i, jj)] = np.maximum(0, s.H[np.ix_(i, jj)] - deep*np.clip(1 - D, 0, 1))
    def dot(s, p, r, high): s.stroke(np.array([p, [p[0] + 1e-4, p[1]]]), 2*r, high, .8, .3)
    def flower(s, p, r, high, n=6, turn=0.):
        for i in range(n): a = turn + i*tau/n; s.leaf(np.array(p) + r*.18*np.array([cos(a), sin(a)]), a, r*.82, r*.62, high)
        s.dot(p, r*.24, high*1.1)
    def spiral(s, c, r, a0, way, high, rng, thick=None, turns=1.35, heart=None):
        """A tendril that rolls up round c, with leaves on its outside and a flower or a half leaf in its middle."""
        t = np.linspace(0, 1, 34); a = a0 + way*turns*tau*t; rr = r*(1 - .80*t**.85); w = thick or np.clip(r*.19, .009, .021); q = np.stack([c[0] + rr*np.cos(a), c[1] + rr*np.sin(a)], 1); s.stroke(q, w*(1 - .35*t), high)
        for f in np.arange(.10, .62, .125):
            i = int(f*33); g = a[i] + way*(pi/2 - .95 - .1*rng.random()); s.leaf(q[i], a[i] + way*.55*(-1), r*.52*(1 - .4*f), r*.27, high*.9, bend=way*1.3); i2 = min(i + 2, 32); s.leaf(q[i2], a[i2] + pi + way*.9, r*.42*(1 - .3*f), r*.22, high*.85, bend=way*1.)
        k = heart if heart is not None else rng.integers(0, 3)
        if k < 2: s.flower(q[-1], r*(.40 if k else .36), high, 5 + int(k), a[-1])
        else:
            for u in (-.7, 0., .7): s.leaf(q[-1], a[-1] + way*pi/2 + u, r*.46, r*.24, high, bend=u*.6)
        return q


# --- the letters ------------------------------------------------------------------------------------------------------------------------------
class Pen:
    """Writes Kufic from right to left on the line y; s: the height of a tall letter. Letters are joined along the line, tall ones end in a wedge."""
    def __init__(p, b, x, y, s, high): p.b, p.x, p.y, p.s, p.high, p.last = b, x, y, s, high, x
    def line(p, P, w=.13): p.b.stroke([[p.x + a*p.s, p.y + h*p.s] for a, h in P], w*p.s, p.high, .3, .2)
    def up(p, h, lean=0.):
        """A stroke that stands on the line and grows wider at its head."""
        q = np.linspace(0, 1, 7); p.b.stroke(np.column_stack([p.x + (lean*q)*p.s, p.y + q*h*p.s]), (.11 + .09*q**3)*p.s, p.high, .3, .2)
    def go(p, w, join=True):
        if join: p.line([(0, 0), (-w, 0)])
        p.x -= w*p.s
    def letter(p, c, first, end):
        if c == ' ': p.x -= .16*p.s
        elif c == 'a': p.up(1.); p.line([(0, 0), (.10, .0)]); p.go(.20, False)
        elif c == 'l': p.up(1.); p.go(.24, not end)
        elif c in 'bn' and not end: p.up(.36); p.go(.22)
        elif c == 'n': p.line([(0, 0), (-.12, 0), (-.20, -.08), (-.22, -.2)]); p.line([(0, 0), (.0, .10)]); p.line([(-.12, 0), (-.30, .06), (-.36, .30), (-.28, .62), (-.34, .95)], .11); p.go(.52, False)
        elif c == 's':
            for h in (.36, .33, .30): p.up(h); p.go(.17)
        elif c == 'm': t = np.linspace(0, tau, 17); p.line([(-.16 + .13*cos(a), .10 + .13*sin(a)) for a in t], .10); p.go(.34, not end); p.line([(0, 0), (.14, 0)]) if end else None
        elif c == 'h' and end: p.line([(0, 0), (-.30, 0), (-.30, .10), (-.10, .46), (-.04, .30), (-.10, .0)], .11); p.go(.46, False)
        elif c == 'H': p.line([(.04, .46), (-.10, .36), (-.34, -.14)], .12); p.go(.42)
        elif c == 'r': p.line([(0, 0), (-.13, 0), (-.13, .22), (-.05, .30)], .12); p.go(.24, False)
        elif c == 'y' and not end: p.up(.36); p.go(.22)
    def write(p, words):
        for w in words.split():
            for i, c in enumerate(w): p.letter(c, i == 0, i == len(w) - 1 or c in 'ar')
            p.letter(' ', 0, 0)
        return p.x


BISMILLAH = 'bsm allh alrHmn alrHym'                      # in the name of God, the Merciful, the Compassionate


def width(text, s): b = Board(.01, .01, 10); return -Pen(b, 0., 0., s, 0.).write(text)


def bands():
    """Below the band of the minaret: once round the picture. Above it the slab beside the street door, three lines."""
    W, H = WIDE; A = np.zeros((H, W)); v0, v1 = BANDS['kufic']; k = (v1 - v0)/.66; w = W/k; b = Board(w, (v1 - v0)/k, k, True); s = .40; fit = w/width(BISMILLAH, 1.); s = min(s, fit)
    x = w - .02; gap = w - width(BISMILLAH, s); Pen(b, x, .125, s, .018).write(BISMILLAH)
    r = np.random.default_rng(1079)
    for i in range(9):                                      # a few leaves between the tall letters fill the ground
        c = r.uniform(.05, w - .05); t = np.linspace(0, 1.4*pi, 14); q = .035 + .012*r.random(); p = np.column_stack([c + q*np.cos(t)*(1 - t/7), .50 + r.uniform(-.03, .04) + q*np.sin(t)*(1 - t/7)]); j = (p*k).astype(int)
        if b.H[np.clip(j[:, 1], 0, b.H.shape[0] - 1), j[:, 0] % b.H.shape[1]].max() < .002: b.stroke(p, .016, .012)
    A[v0:v1] = b.H[:v1 - v0]; v0, v1 = BANDS['slab']; k = (v1 - v0)/.63; b = Board(.74, .63, k)
    for y in np.linspace(0, .63, 6): b.stroke([[0, y], [.74, y]], .008, .008)
    for y in np.linspace(0, .63, 6)[:-1]: s = .69/width(BISMILLAH, 1.); Pen(b, .74 - .025, y + .030, s, .018).write(BISMILLAH)
    x = round(.02*W); A[v0:v0 + b.H.shape[0], x:x + b.H.shape[1]] = b.H[:H - v0]
    return A, W/2.64
