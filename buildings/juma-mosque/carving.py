"""Carved stone as heights in metres: scrolls with leaves and flowers, plaited bands, letters. textures.py turns them into pictures; the parts lay them on the walls."""
import os
import numpy as np
from math import pi, cos, sin, tau
WIDE = 2.0, 1.0                    # metres one picture of the bands covers (it repeats to the right)
BANDS = dict(wave=(.004, .224), vine=(.236, .516), fret=(.528, .728), plait=(.740, .990))      # from and to, upwards
SIDE = 2.84                        # metres one picture of the panels covers
PANELS = dict(gate=(0., 0., 1.6, 1.6), kufic=(0., 1.62, 2.4, 2.04), door=(1.62, 0., 2.84, .885), naskh=(0., 2.06, 2.6, 2.48), leaf=(1.62, 1., 2.84, 1.5), square=(2.42, 1.62, 2.84, 2.04), fan=(0., 2.50, .34, 2.84), rim=(.36, 2.50, 2.84, 2.84))      # x0, y0, x1, y1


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


def fill(b, inside, rng, big, small, high, edge=.006, tries=5000, first=(), heart=None):
    """Fills a field with tendrils of falling size, side by side, and small leaves in the gaps. inside(x, y) -> how far from the edge of the field."""
    C = []
    for c, r, way in first: C.append((*c, r)); b.spiral(np.array(c), r*.97, rng.uniform(0, tau), way, high, rng, heart=heart)
    for t in range(tries):
        x, y = rng.uniform(0, b.w), rng.uniform(0, b.h); d = float(inside(x, y)) - edge
        if d < small*.55: continue
        for u, v, r in C:
            for o in ((-b.w, 0, b.w) if b.wrap else (0,)): d = min(d, np.hypot(x - u + o, y - v) - r)
            if d < small*.4: break
        cap = big if t < tries*.35 else big*.62 if t < tries*.6 else big*.4
        if d < (small if t < tries*.7 else small*.42): continue
        if t < tries*.35 and d < big*.62: continue
        r = min(d, cap); C.append((x, y, r)); a = rng.uniform(0, tau)
        if r > small*.95: b.spiral(np.array([x, y]), r*1.02, a, 1 if rng.random() < .5 else -1, high, rng, heart=heart)
        elif r > small*.62: b.flower((x, y), r*1.2, high*.9, 5, a)
        else: b.leaf(np.array([x - r*cos(a), y - r*sin(a)]), a, 2.3*r, r*1.35, high*.85, bend=rng.uniform(-.6, .6))
    return C


# --- letters ----------------------------------------------------------------------------------------------------------------------------------
FORMS = {'ب': 'ﺏﺐﺒﺑ', 'س': 'ﺱﺲﺴﺳ', 'م': 'ﻡﻢﻤﻣ', 'ا': 'ﺍﺎ', 'ل': 'ﻝﻞﻠﻟ', 'ه': 'ﻩﻪﻬﻫ', 'ر': 'ﺭﺮ', 'ح': 'ﺡﺢﺤﺣ', 'ن': 'ﻥﻦﻨﻧ', 'ي': 'ﻱﻲﻴﻳ'}      # alone, at the end, in the middle, at the start


def joined(word):
    """The shape each letter takes beside its neighbours; the word comes back from left to right."""
    out = []
    if word[0] in '٠١٢٣٤٥٦٧٨٩': return word
    for i, c in enumerate(word):
        f = FORMS.get(c)
        if not f: out.append(c); continue
        before = i > 0 and len(FORMS.get(word[i - 1], '')) == 4; after = i < len(word) - 1 and word[i + 1] in FORMS and len(f) == 4; out.append(f[(2 if before else 3) if after else (1 if before else 0)])
    return ''.join(out[::-1])


def script(b, text, box, high, bold=.004, font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', fat=0.):
    """Raised letters that fill the box x0, y0, x1, y1 of a board."""
    import bpy
    line = ' '.join(joined(w) for w in text.split()[::-1]); cu = bpy.data.curves.new('t', 'FONT'); cu.body = line; cu.font = bpy.data.fonts.load(font); cu.offset = fat; ob = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(ob); me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); me.calc_loop_triangles()
    P = np.array([v.co[:2] for v in me.vertices]); T = np.array([t.vertices for t in me.loop_triangles]); lo, hi = P.min(0), P.max(0); x0, y0, x1, y1 = box; P = (P - lo)/(hi - lo)*[x1 - x0, y1 - y0] + [x0, y0]; M = np.zeros(b.H.shape, bool)
    for t in T:
        a, u, v = P[t]; w = np.stack([a, u, v]); i0, i1 = max(int(w[:, 1].min()*b.k) - 1, 0), int(w[:, 1].max()*b.k) + 2; j0, j1 = max(int(w[:, 0].min()*b.k) - 1, 0), int(w[:, 0].max()*b.k) + 2; Y, X = np.mgrid[i0:min(i1, M.shape[0]), j0:min(j1, M.shape[1])]; X, Y = (X + .5)/b.k, (Y + .5)/b.k
        e = [(q[0] - p[0])*(Y - p[1]) - (q[1] - p[1])*(X - p[0]) for p, q in ((a, u), (u, v), (v, a))]; M[i0:min(i1, M.shape[0]), j0:min(j1, M.shape[1])] |= ((e[0] >= 0) & (e[1] >= 0) & (e[2] >= 0)) | ((e[0] <= 0) & (e[1] <= 0) & (e[2] <= 0))
    m = blur(M.astype(float), bold*b.k*.5); h = high*np.clip((m - .25)/.5, 0, 1); near = blur(M.astype(float), .012*b.k) > .12; b.H = np.where(near, np.minimum(b.H, high*.25), b.H); b.H = np.maximum(b.H, h); bpy.data.objects.remove(ob)


# --- the bands --------------------------------------------------------------------------------------------------------------------------------
def bands():
    k = 1024; A = np.zeros((round(WIDE[1]*k), round(WIDE[0]*k))); r = np.random.default_rng(1899)
    def room(name): y0, y1 = BANDS[name]; return Board(WIDE[0], y1 - y0, k, True)
    def lay(name, b): i = round(BANDS[name][0]*k); A[i:i + b.H.shape[0]] = b.H
    b = room('wave'); m = 8; h = b.h; t = np.linspace(0, 1, 12*m + 1); f = lambda t: np.stack([t*1.9999, h/2 + .062*np.sin(t*m/2*tau)], -1); b.stroke(f(t), .014, .018)                # a tendril in waves with a curled leaf in each bend
    for i in range(m):
        x = (i + .5)*2./m; up = 1 if i % 2 else -1; c = np.array([x, h/2 + up*.022]); b.spiral(c, .064, -up*pi/2 + .5, up, .018, r, .013, 1.1, 0)
        for u, l in ((-1.2, .10), (-.6, .062), (0, .05), (.6, .062), (1.2, .10)): b.leaf(np.array([x + .012*u, h/2 - up*.066]), -up*pi/2 + up*u, l, .026, .016, bend=u*.5*up)
        b.leaf(np.array([x - .085, h/2 + up*.050]), up*pi/2 + .3*up, .055, .028, .016, bend=-1.1*up); b.leaf(np.array([x + .085, h/2 + up*.050]), up*pi/2 - .3*up, .055, .028, .016, bend=1.1*up)
    for y in (.006, h - .006): b.stroke([[0, y], [1.9995, y]], .010, .014)
    lay('wave', b)
    b = room('vine'); fill(b, lambda x, y: min(y, b.h - y) - .010, r, .068, .030, .020, .002, 5200)
    for y in (.005, b.h - .005): b.stroke([[0, y], [1.9995, y]], .010, .016)
    lay('vine', b)
    b = room('fret'); m = 9; w = 2./m; h = b.h                                                                               # long six-sided rings, one leaning on the next
    for i in range(m):
        for j, o in enumerate((.0, .022, .044)):
            x0, x1 = i*w + .010 + o*.9, (i + 1)*w - .010 - o*.9; y0, y1 = .018 + o, h - .018 - o; s_ = .040*(1 - j*.18); P = [[x0 + s_, y0], [x1 - s_*.2, y0], [x1 + .012, h/2 + .0], [x1 - s_*.9, y1], [x0 + s_*.2, y1], [x0 - .012, h/2], [x0 + s_, y0]] if j < 2 else [[x0 + s_, y0], [x1 - s_*.4, y0], [x1, h/2], [x1 - s_, y1], [x0 + s_*.4, y1], [x0, h/2], [x0 + s_, y0]]
            b.stroke(P, .0135, .017, .35, .1)
    lay('fret', b)
    b = room('plait'); m = 3; w = 2./m; h = b.h; e = .0135; D = .030; Y = (.104, .070)                                       # two straps on each side cross in a knot; between two knots lies a long six-sided ring
    for i in range(m):
        c = (i + .5)*w; L = []
        for y, d in zip(Y, (-D, D)):
            for s in (-1, 1): P = [[c - w/2 - .01, s*y], [c - y + d, s*y], [c + y + d, -s*y], [c + w/2 + .01, -s*y]]; b.stroke(np.array(P) + [0, h/2], e, .016, .35, .1); L.append((s, d))
        x0, x1 = c + .088, c + w - .088; b.stroke(np.array([[x0, 0], [x0 + .034, .034], [x1 - .034, .034], [x1, 0], [x1 - .034, -.034], [x0 + .034, -.034], [x0, 0]]) + [0, h/2], e, .016, .35, .1)
        for a, (s, d) in enumerate(L):
            for q, (s2, d2) in enumerate(L):
                if s < 0 or s2 > 0: continue
                x = (d + d2)/2; y = -(x - d); p = np.array([c + x, h/2 + y]); t = np.array([1, -1.])*.0135 if (d > 0) == (d2 > 0) else np.array([1, 1.])*.0135; b.stroke([p - t, p + t], e, .0195, .3, .1, over=.005)
    lay('plait', b); return A, k


# --- the panels -------------------------------------------------------------------------------------------------------------------------------
def gate_edge(x):
    """Upper edge of the frame round the pointed arch of the gate, over the spot x from its middle (0 is the lower edge of the panel)."""
    return np.interp(x, [0, .365, .73, 1.09, 1.31, 1.42], [1.39, 1.18, .91, .58, .25, .06])


def panels():
    k = 2048/SIDE; A = np.zeros((2048, 2048)); r = np.random.default_rng(1437)
    def room(name): x0, y0, x1, y1 = PANELS[name]; return Board(x1 - x0, y1 - y0, k)
    def lay(name, b): j, i = round(PANELS[name][0]*k), round(PANELS[name][1]*k); h, w = b.H.shape; h, w = min(h, 2048 - i), min(w, 2048 - j); A[i:i + h, j:j + w] = b.H[:h, :w]
    b = room('gate'); xs = np.linspace(0, 1.5, 200); E = np.stack([xs, gate_edge(xs)], 1); fill(b, lambda x, y: min(1.41 - x, 1.56 - y, x + .05, np.hypot(E[:, 0] - x, E[:, 1] - y).min()*(1 if y > gate_edge(x) else -1)), r, .105, .040, .021, .004, 9000); lay('gate', b)
    b = room('kufic'); fill(b, lambda x, y: min(x, b.w - x, y, b.h - y), r, .10, .045, .011, .004, 2600); script(b, 'بسم الله الرحمن الرحيم', (.06, .05, 2.34, .37), .021, .006, '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', .012); lay('kufic', b)
    b = room('door'); R0, S = 1.50*.904, .885; arc = lambda x, y: np.hypot(x, y + .60*.904) - 1.50*.904                             # the field over the round arch, from its middle to the right (scale .904)
    b.H[:] = 0; fill(b, lambda x, y: min(1.19 - x, .865 - y, x + .05, arc(x, y) - .065), r, .085, .032, .020, .003, 6000, first=[((1.03, .70), .145, 1)], heart=1); t = np.linspace(.4, pi/2, 60)
    for q, w in ((1.50*.904 + .004, .016), (1.50*.904 + .062, .010)): b.stroke(np.stack([q*np.cos(t), q*np.sin(t) - .60*.904], 1), w, .020)
    for a in np.arange(.42, pi/2, .042): p = np.array([(R0 + .033)*cos(a), (R0 + .033)*sin(a) - .60*.904]); b.leaf(p - .012*np.array([sin(a), -cos(a)]), a + pi/2 + .5, .034, .016, .017)
    b.stroke(1*np.array([[1.03 + .148*cos(a), .70 + .148*sin(a)] for a in np.linspace(0, tau, 40)]), .014, .021); lay('door', b)
    b = room('naskh'); script(b, 'بسم الله الرحمن الرحيم', (.75, .05, 2.54, .38), .020, .005); script(b, '١٣١٨', (.07, .05, .33, .17), .020, .004); script(b, 'الرحمن الرحيم', (.07, .20, .68, .38), .018, .004); [b.stroke(P, .012, .018) for P in ([[0, .008], [2.6, .008]], [[0, .412], [2.6, .412]])]; lay('naskh', b)
    b = room('leaf'); w, h = b.w, b.h                                                                                         # a door panel lying on its side: a round boss, tendrils on both sides of it
    fill(b, lambda x, y: min(x, w - x, y, h - y, np.hypot(x - w/2, y - h/2) - .135), r, .085, .032, .021, .012, 5000); b.H = np.maximum(b.H, b.H[::-1]) if False else b.H
    for q, u in ((.125, .016), (.095, .012)): b.stroke([[w/2 + q*cos(a), h/2 + q*sin(a)] for a in np.linspace(0, tau, 40)], u, .022)
    b.flower((w/2, h/2), .080, .024, 8); [b.stroke(P, .014, .020) for P in ([[0, .006], [w, .006]], [[0, h - .006], [w, h - .006]], [[.006, 0], [.006, h]], [[w - .006, 0], [w - .006, h]])]; lay('leaf', b)
    b = room('square'); w = b.w; fill(b, lambda x, y: min(x, w - x, y, w - y, np.hypot(x - w/2, y - w/2) - .11), r, .065, .026, .020, .012, 3000); b.flower((w/2, w/2), .085, .024, 8); b.stroke([[w/2 + .10*cos(a), w/2 + .10*sin(a)] for a in np.linspace(0, tau, 40)], .014, .022); lay('square', b)
    b = room('fan'); w = b.w; fill(b, lambda x, y: min(x, y, w - np.hypot(x, y)), r, .070, .024, .020, .012, 3000); lay('fan', b)
    b = room('rim'); fill(b, lambda x, y: min(y, b.h - y), r, .05, .03, .008, .02, 900); script(b, 'بسم الله الرحمن الرحيم', (.03, .045, 2.45, .295), .017, .005); [b.stroke([[0, y], [2.5, y]], .012, .016) for y in (.012, b.h - .012)]; lay('rim', b); return A, k
