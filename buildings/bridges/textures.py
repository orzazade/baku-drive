"""The pictures of the bridge pieces, drawn from formulas and fixed seeds. Nothing from outside, no photo.

Concrete  5 m x 5 m   bare grey concrete: marks of the steel moulds, pores, grey clouds, soft upright streaks. Repeats both ways.
Facing    5 m wide    smooth painted concrete in bands one above the other (BANDS): deck edge, barrier, plain paint, warning stripes. Repeats sideways.
Stone     4 m x 4 m   sawn sandstone slabs, rough plaster panels and the paving of slopes in bands (STONE). Repeats sideways.
Iron      2.5 m wide  cast railings with holes between the bars (IRON), and plain painted metal, glass and roof sheets.

`python -m`: blender -b --factory-startup -P textures.py -- out=<folder>      writes them as files to look at.
"""
import numpy as np

N = 1024
# Bands from the bottom: name -> (lowest, highest) in parts of the picture's height, and how high that is in metres.
BANDS = {'edge': (.02, .38, 1.80), 'wall': (.40, .60, 1.00), 'paint': (.62, .84, 1.10), 'stripes': (.86, .98, .60)}
STONE = {'slabs': (0, .5, 2.), 'plaster': (.5, .75, 1.), 'paving': (.75, 1, 1.)}
# railings: (left, low, right, high) in parts of the picture
IRON = {'lace': (0, .76, 1, .998), 'lily': (0, .46, .6667, .75), 'loops': (0, .13, .60, .44), 'star': (.63, .13, .995, .44), 'plain': (.70, .48, .98, .73),
        'glass': (.02, .015, .30, .115), 'sheet': (.36, .015, .62, .115), 'grate': (.68, .015, .96, .115)}


def wave(lo, hi, seed, ax=1., ay=1., n=N):
    """Smooth noise that repeats, with lo to hi waves in the picture; ax, ay above 1 stretch it along the other way."""
    r = np.random.default_rng(seed)
    f = np.fft.fft2(r.normal(size=(n, n)))
    k = np.fft.fftfreq(n)*n
    q = np.hypot(k[None]*ax, k[:, None]*ay)
    a = np.real(np.fft.ifft2(f*np.exp(-(q/hi)**2)*(1 - np.exp(-(q/lo)**2))))
    return a/a.std()


def normal(h, k):
    """h in metres, k = pixels in a metre. Row 0 is the bottom."""
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1))*k/2
    gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0))*k/2
    n = np.stack([-gx, -gy, np.ones_like(h)], 2)
    return n/np.linalg.norm(n, axis=2)[..., None]*.5 + .5


rgb = lambda *c: np.array(c, float)/255
mix = lambda a, b, t: a + (b - a)*np.clip(t, 0, 1)[..., None]
step = lambda x, a, b: np.clip((x - a)/(b - a), 0, 1)**2*(3 - 2*np.clip((x - a)/(b - a), 0, 1))


def orm(ao, rough, metal=0.):
    return np.stack([np.clip(ao, 0, 1), np.clip(rough, 0, 1), np.broadcast_to(metal, rough.shape)], 2)


def grid():
    y, x = np.mgrid[0:N, 0:N]
    return (x + .5)/N, (y + .5)/N


def concrete():
    x, y = grid()
    soft, mid, fine, dust = wave(1, 5, 11), wave(8, 40, 12), wave(120, 400, 13), wave(3, 14, 14)
    streak = wave(6, 90, 15, 1, 14)*np.clip(.5 + .5*wave(2, 8, 16), 0, 1.4)     # upright, broken off
    # moulds 1.25 m wide, 2.5 m high: a fine raised seam, a little step in shade between neighbours
    px, py = x*4, y*2
    seam = np.exp(-(np.minimum(px % 1, 1 - px % 1)*1.25/.006)**2) + np.exp(-(np.minimum(py % 1, 1 - py % 1)*2.5/.006)**2)
    tone = np.random.default_rng(17).normal(size=(2, 4))[(py.astype(int)) % 2, (px.astype(int)) % 4]
    pores = np.clip(wave(150, 330, 18) - 2.35, 0, 1)*np.clip(.6 + .5*soft, 0, 1)
    c = mix(rgb(158, 154, 146), rgb(178, 173, 163), .5 + .22*soft + .15*mid + .10*tone)
    c = mix(c, rgb(120, 115, 107), .16*np.clip(streak, 0, 3) + .10*np.clip(-dust, 0, 2))
    c = mix(c, rgb(196, 189, 176), .13*np.clip(-streak, 0, 3))
    c = mix(c, rgb(98, 92, 84), pores*.9 + .22*seam)*(1 + .022*fine)[..., None]
    h = .0012*seam - .004*pores + .00035*fine + .0008*mid*.3
    return c, orm(1 - .5*pores, .86 + .03*mid), normal(h, N/5)


def facing():
    """White-grey paint; the pieces give the colour. Rain runs down from the caps, dust lies at the foot."""
    x, y = grid()
    soft, mid, fine = wave(1, 5, 21), wave(8, 50, 22), wave(130, 420, 23)
    c = np.ones((N, N, 3))*rgb(226, 223, 216)
    c = mix(c, rgb(205, 200, 190), .30 + .09*soft + .04*mid)*(1 + .012*fine)[..., None]
    h = .0006*mid + .00018*fine
    rough = .62 + .05*mid
    r = np.random.default_rng(24)

    def runs(v, n, longest, strong, seed):
        """n thin dark runs that begin at the top (v = 1) of a band."""
        a = np.zeros((N, N)); q = np.random.default_rng(seed)
        for _ in range(n):
            u, w, l, s = q.random(), q.uniform(.0012, .006), q.uniform(.12, 1)**1.6*longest, q.uniform(.3, 1)
            d = (x - u - .0016*np.sin(v*9 + u*50) + .5) % 1 - .5
            a = np.maximum(a, s*np.exp(-(d/(w*(1 + .8*(1 - v))))**2)*np.clip(1 - (1 - v)/l, 0, 1)**.7)
        return a*strong
    for name, (lo, hi, tall) in BANDS.items():
        v = np.clip((y - lo)/(hi - lo), 0, 1); on = (y >= lo - .01) & (y <= hi + .01)
        if name == 'edge':
            dirt = runs(v, 34, .95, .42, 25) + .20*np.exp(-(1 - v)*14) + .30*np.exp(-v*tall/.05) + .03*np.clip(mid, 0, 3) + .02*np.clip(soft, 0, 2)
            rust = runs(v, 3, .5, .25, 26)
        elif name == 'wall':
            dirt = runs(v, 40, .6, .24, 27) + .34*np.exp(-v*tall/.09)*(1 + .25*mid) + .10*np.exp(-(1 - v)*30)
            scrape = np.clip(wave(2, 60, 28, 9, 1) - 1.5, 0, 1.2)*np.exp(-((v*tall - .42)/.13)**2)      # where tyres and bumpers touched
            dirt = dirt + .28*scrape; rust = 0*v
        elif name == 'paint':
            dirt = .02*np.clip(mid, 0, 3); rust = 0*v
        else:
            k = ((x*5/.5 + v*tall/.5) % 1 < .5)      # yellow and black, leaning, 0.5 m
            edge_ = np.abs(((x*5/.5 + v*tall/.5) % .5) - .25)
            worn = np.clip(wave(20, 160, 29) - 1.2, 0, 1)
            s = mix(np.where(k[..., None], rgb(214, 164, 30), rgb(38, 37, 36)), rgb(150, 146, 138), worn*.8 + .12)
            c = np.where(on[..., None], s, c); dirt = .35*np.exp(-v*tall/.12) + .06*np.clip(mid, 0, 3); rust = 0*v
        m = np.where(on, dirt, 0); c = mix(c, rgb(104, 97, 88), m); c = mix(c, rgb(140, 92, 58), np.where(on, rust, 0))
        rough = np.where(on, rough + .25*np.clip(dirt, 0, 1), rough)
    return c, orm(np.ones((N, N)), rough), normal(h, N/5)


def stone():
    x, y = grid()
    soft, mid, fine = wave(1, 5, 31), wave(8, 40, 32), wave(120, 420, 33)
    layer = wave(4, 60, 34, 1.5, 9)
    c = np.zeros((N, N, 3)); h = np.zeros((N, N)); rough = np.full((N, N), .85); ao = np.ones((N, N))
    # slabs: rows of 0.4 m, stones 0.8 m, every second row moved by half a stone; the picture is 4 m wide, this band 2 m high
    v = y*4/.4; row = np.floor(v).astype(int); u = x*4/.8 + .5*(row % 2); col = np.floor(u).astype(int) % 5
    d = np.minimum(np.minimum(u % 1, 1 - u % 1)*.8, np.minimum(v % 1, 1 - v % 1)*.4)
    q = np.random.default_rng(35); t1, t2 = q.normal(size=(5, 5)), q.random((5, 5)); tone, warm = t1[row % 5, col], t2[row % 5, col]
    a = mix(rgb(205, 180, 143), rgb(222, 201, 168), .5 + .24*tone + .12*mid + .10*layer)
    a = mix(a, rgb(193, 158, 118), .34*(warm > .74)); a = mix(a, rgb(150, 124, 94), .12*np.clip(layer, 0, 2) + .06*np.clip(soft, 0, 2))
    joint = 1 - step(d, .003, .008)
    a = mix(a, rgb(112, 97, 80), joint*.85); hs = -.005*joint + .0006*layer + .0004*fine + .0012*tone
    # plaster: thrown rough, sand white, between flat upright ribs every metre
    g = np.clip(wave(40, 150, 36), -1.5, 2.2); r = np.minimum((x*4) % 1, 1 - (x*4) % 1); rib = 1 - step(r, .045, .055)
    b = mix(rgb(214, 202, 182), rgb(228, 218, 200), .5 + .3*g*.5 + .15*soft); b = mix(b, rgb(165, 150, 130), .20*np.clip(-g, 0, 1.5)*(1 - rib))
    hb = .007*g*(1 - rib) + .006*rib
    # paving of the slopes: concrete slabs 0.5 x 0.5 m, sunk joints with grass and dirt
    u3, v3 = x*8, (y - .75)*4/.5; d3 = np.minimum(np.minimum(u3 % 1, 1 - u3 % 1), np.minimum(v3 % 1, 1 - v3 % 1))*.5
    t3 = np.random.default_rng(37).normal(size=(2, 8))[np.clip(v3, 0, 1.99).astype(int), np.floor(u3).astype(int) % 8]
    e = mix(rgb(160, 153, 140), rgb(182, 174, 159), .5 + .3*t3 + .2*mid); jo = 1 - step(d3, .006, .016)
    e = mix(e, mix(rgb(96, 86, 68), rgb(88, 98, 56), .5 + .6*wave(6, 30, 38)), jo*.95); he = -.010*jo + .002*t3 + .0008*mid + .0004*fine
    for m, cc, hh in ((y < .5, a, hs), ((y >= .5) & (y < .75), b, hb), (y >= .75, e, he)):
        c = np.where(m[..., None], cc, c); h = np.where(m, hh, h)
    ao = 1 - .5*np.where(y < .5, joint, np.where(y >= .75, jo, 0)); c = c*(1 + .02*fine)[..., None]
    return c, orm(ao, rough), normal(h, N/4)


# ------------------------------------------------------------------ cast iron

class Sheet:
    """A drawing of round bars: colour, height and where there is iron. Places in metres from the lower left corner of a field."""
    def __init__(s):
        s.S = 2      # drawn twice as large, then halved
        n = N*s.S; s.n = n
        s.h = np.full((n, n), -1.); s.c = np.ones((n, n, 3))*rgb(232, 229, 222); s.a = np.zeros((n, n), bool)

    def field(s, box, wide, high, repeat=False):
        s.x0, s.y0, x1, y1 = [b*s.n for b in box]; s.kx = (x1 - s.x0)/wide; s.ky = (y1 - s.y0)/high; s.wide, s.high, s.box = wide, high, box
        return s

    def bar(s, P, w, colour=None, flat=.6, taper=None, lift=0.):
        """A bar w metres thick along the points P. taper = thickness at the end."""
        P = np.asarray(P, float)
        for i in range(len(P) - 1):
            a, b = P[i], P[i + 1]; w0 = w if taper is None else w + (taper - w)*i/(len(P) - 1); w1 = w if taper is None else w + (taper - w)*(i + 1)/(len(P) - 1)
            m = max(w0, w1)/2 + .003
            i0, i1 = int(max((min(a[0], b[0]) - m)*s.kx + s.x0, s.box[0]*s.n)), int(min((max(a[0], b[0]) + m)*s.kx + s.x0 + 2, s.box[2]*s.n))
            j0, j1 = int(max((min(a[1], b[1]) - m)*s.ky + s.y0, s.box[1]*s.n)), int(min((max(a[1], b[1]) + m)*s.ky + s.y0 + 2, s.box[3]*s.n))
            if i1 <= i0 or j1 <= j0: continue
            X = (np.arange(i0, i1) + .5 - s.x0)[None]/s.kx; Y = (np.arange(j0, j1) + .5 - s.y0)[:, None]/s.ky
            d = b - a; L = max(d@d, 1e-12); t = np.clip(((X - a[0])*d[0] + (Y - a[1])*d[1])/L, 0, 1)
            r = np.hypot(X - a[0] - t*d[0], Y - a[1] - t*d[1]); R = (w0 + (w1 - w0)*t)/2
            z = np.where(r < R, np.sqrt(np.maximum(1 - (r/R)**2, 0))*R*flat*2 + lift, -1)
            old = s.h[j0:j1, i0:i1]; up = z > old; s.h[j0:j1, i0:i1] = np.where(up, z, old); s.a[j0:j1, i0:i1] |= r < R
            if colour is not None: s.c[j0:j1, i0:i1] = np.where((up & (r < R))[..., None], colour, s.c[j0:j1, i0:i1])
            elif up.any(): s.c[j0:j1, i0:i1] = np.where((up & (r < R))[..., None], s.base, s.c[j0:j1, i0:i1])

    def mirror(s, P, w, **k):
        P = np.asarray(P, float); s.bar(P, w, **k); Q = P.copy(); Q[:, 0] = s.wide - Q[:, 0]; s.bar(Q, w, **k)

    def fill(s, P, colour, z=.004):
        """A flat plate with corners P (convex, against the clock)."""
        P = np.asarray(P, float); X = (np.arange(s.n) + .5 - s.x0)/s.kx; Y = (np.arange(s.n) + .5 - s.y0)/s.ky
        i = (X > P[:, 0].min()) & (X < P[:, 0].max()); j = (Y > P[:, 1].min()) & (Y < P[:, 1].max()); i0, i1 = np.flatnonzero(i)[[0, -1]]; j0, j1 = np.flatnonzero(j)[[0, -1]]
        X, Y = X[i0:i1 + 1][None], Y[j0:j1 + 1][:, None]; m = np.ones((Y.shape[0], X.shape[1]), bool)
        for a, b in zip(P, np.roll(P, -1, 0)): m &= (b[0] - a[0])*(Y - a[1]) - (b[1] - a[1])*(X - a[0]) >= 0
        q = (slice(j0, j1 + 1), slice(i0, i1 + 1)); up = m & (s.h[q] < z); s.h[q] = np.where(up, z, s.h[q]); s.a[q] |= m; s.c[q] = np.where(up[..., None], colour, s.c[q])

    def done(s):
        k = s.S; f = lambda a: a.reshape(N, k, N, k, *a.shape[2:]).mean((1, 3)); a = f(s.a.astype(float))
        w = s.a.astype(float)[..., None]; c = f(s.c*w)/np.maximum(f(w), 1e-3); h = f(np.where(s.a, s.h, 0)); return c, h, a


def arc(cx, cy, rx, ry, a, b, n=14):
    t = np.radians(np.linspace(a, b, n)); return np.stack([cx + rx*np.cos(t), cy + ry*np.sin(t)], 1)


def curl(cx, cy, r0, r1, a, b, n=22):
    """A bar that winds in from r0 to r1."""
    t = np.linspace(0, 1, n); g = np.radians(a + (b - a)*t); r = r0 + (r1 - r0)*t; return np.stack([cx + r*np.cos(g), cy + r*np.sin(g)], 1)


def bend(P, n=16):
    """A soft line through three or four guide points (Bezier)."""
    P = np.asarray(P, float); t = np.linspace(0, 1, n)[:, None]
    if len(P) == 3: return (1 - t)**2*P[0] + 2*t*(1 - t)*P[1] + t*t*P[2]
    return (1 - t)**3*P[0] + 3*t*(1 - t)**2*P[1] + 3*t*t*(1 - t)*P[2] + t**3*P[3]


def iron():
    s = Sheet(); black, gold, red = rgb(30, 30, 32), rgb(176, 136, 62), rgb(112, 34, 34)
    # lace: 2.5 m x 0.60 m, black with gold leaves, as on the junction at the metro station Koroglu
    s.base = black; s.field(IRON['lace'], 2.5, .60); H = .60
    for y in (.012, H - .012): s.bar([(0, y), (2.5, y)], .024)
    for m in (.625, 1.875):                                    # the same figure twice
        for f in (-1, 1):
            cx, cy, R = m + f*.20, .345, .262
            for d in np.arange(-.60, .61, .058):               # net of gold bars inside the ring, above its lower third
                for k in (-1, 1):
                    t = np.linspace(-.4, .4, 60); X, Y = cx + d + t*.62, cy + k*t; ok = (np.hypot(X - cx, Y - cy) < R) & (np.hypot(X - m + f*.20, Y - cy) > R) & (Y > .25) & (Y < H - .02)
                    if ok.sum() > 1: i = np.flatnonzero(ok); s.bar([(X[i[0]], Y[i[0]]), (X[i[-1]], Y[i[-1]])], .009, colour=gold*.82, flat=.5)
            s.bar(arc(cx, cy, R, R, 0, 360, 44), .020)
            s.fill([(m + f*.32 - .050, .165), (m + f*.32, .065), (m + f*.32 + .050, .165), (m + f*.32, .265)], red)
            for q in (-1, 1): s.bar(bend([(m + f*.32, .275), (m + f*.32 + q*.028, .165), (m + f*.32 + q*.085, .165)], 6), .015); s.bar(bend([(m + f*.32, .055), (m + f*.32 + q*.028, .165), (m + f*.32 + q*.085, .165)], 6), .015)
            s.bar(arc(m + f*.455, .02, .085, .16, 0, 180, 14), .018); s.bar(curl(m + f*.545, .105, .075, .014, 90 if f > 0 else 90, 90 + f*480, 26), .016); s.bar(bend([(m + f*.45, .33), (m + f*.53, .28), (m + f*.60, .40), (m + f*.615, .58)]), .016)
            s.bar(arc(m + f*.17, .02, .075, .085, 0, 180, 10), .016)
        s.bar([(m, .135), (m, .50)], .020)
        for k, L in enumerate((.105, .10, .092, .08, .066, .05)):    # tall gold leaf in the lens between the rings
            y = .19 + .042*k
            for f in (-1, 1): s.bar([(m, y), (m + f*L*.42, y + L*.45), (m + f*L*.50, y + L)], .026, colour=gold, taper=.010, lift=.005)
        s.bar([(m, .19), (m, .52)], .022, colour=gold, taper=.008, lift=.008); s.bar(arc(m, .165, .018, .018, 0, 360, 10), .020, colour=gold, lift=.007)
    for x in (0, 1.25, 2.5): s.bar([(x, 0), (x, H)], .05)
    # lily: 1.667 m x 0.72 m, painted, as on the flyovers of Ziya Bunyadov avenue. White here, the pieces give the colour
    s.base = rgb(232, 229, 222); s.field(IRON['lily'], 5/3, .72); W, H = 5/3, .72; m = W/2
    for y, w in ((.012, .024), (.60, .022), (H - .012, .024)): s.bar([(0, y), (W, y)], w)
    for x in np.linspace(.12, m - .09, 5): s.mirror(arc(x, .705, .058, .085, 200, 340, 10), .015); s.mirror(curl(x + .045, .650, .026, .010, -40, 330, 12), .012)
    for x0, y0, x1, y1, z in ((0, .56, m - .05, .42, .30), (0, .42, m - .05, .29, .15), (0, .27, m - .06, .16, .035)): s.mirror(bend([(x0, y0), (.18, z), (.50, z - .02), (x1, y1)]), .027)
    s.mirror(curl(.14, .10, .090, .02, 90, -300, 20), .020); s.mirror(curl(.41, .085, .062, .02, 160, -240, 16), .018); s.mirror(bend([(.0, .10), (.03, .19), (.14, .19)]), .022); s.mirror(bend([(.36, .03), (.5, .2), (m - .06, .12)]), .020)
    for a, L in ((0, .36), (17, .33), (34, .28), (52, .24), (72, .21), (95, .17)):    # the flower: broad leaves that bend outwards
        t = np.radians(90 + a); P = bend([(m, .22), (m + .35*L*np.cos(t), .22 + .75*L*np.sin(t) + .03), (m + L*np.cos(t)*1.05, .22 + L*np.sin(t))], 9); s.bar(P, .060, taper=.022, lift=.010) if a == 0 else s.mirror(P, .056, taper=.020, lift=.009 - .001*a/20)
    s.bar(arc(m, .12, .075, .075, 0, 360, 24), .026, lift=.006); s.bar(arc(m, .12, .022, .022, 0, 360, 12), .030, lift=.006)
    for a in range(0, 360, 60): s.bar([(m, .12), (m + .07*np.cos(np.radians(a)), .12 + .07*np.sin(np.radians(a)))], .016, lift=.003)
    s.bar([(m, .22), (m, .02)], .030); s.bar([(m - .10, .215), (m + .10, .215)], .030, lift=.012)
    # loops: 2.25 m x 0.80 m, dark steel between posts, as on the flyover of Ayna Sultanova street
    s.base = rgb(52, 56, 62); s.field(IRON['loops'], 2.25, .80); W, H = 2.25, .80; n = 13; p = W/n
    for y, w in ((.03, .034), (.64, .026), (H - .015, .030)): s.bar([(0, y), (W, y)], w)
    for k in range(n):
        x = p*(k + .5); q = p*.30; P = np.concatenate([arc(x, .52, q, .085, 0, 180, 9), arc(x, .15, q, .085, 180, 360, 9), arc(x, .52, q, .085, 0, 1, 2)]); s.bar(P, .016)
        s.bar(arc(x, .713, .046, .046, 0, 360, 16), .014)
    for k in range(n + 1): s.bar([(p*k, .03), (p*k, .64)], .018)
    # star: 1.667 m x 0.85 m, black bars with a gold star in a ring, as on the flyovers at the square of 20 January
    s.base = black; s.field(IRON['star'], 5/3, .85); W, H = 5/3, .85; m = W/2
    for y, w in ((.02, .034), (.655, .026), (H - .018, .034)): s.bar([(0, y), (W, y)], w)
    s.bar(arc(m, .338, .30, .30, 0, 360, 44), .024); s.bar(arc(0, .338, .43, .30, -90, 90, 26), .024); s.bar(arc(W, .338, .43, .30, 90, 270, 26), .024)
    for x in (.43, m, W - .43): s.bar(arc(x, .744, .040, .068, 0, 360, 18), .018)
    for x in (.43, W - .43): s.bar([(x, .02), (x, .66)], .024)
    s.bar([(m, .02), (m, .65)], .016)
    for k in range(8): t = np.radians(k*45 + 90); L = .20 if k % 2 == 0 else .125; s.bar([(m, .338), (m + .5*L*np.cos(t), .338 + .5*L*np.sin(t)), (m + L*np.cos(t), .338 + L*np.sin(t))], .085, colour=gold, taper=.006, lift=.006)
    c, h, a = s.done()
    x, y = grid(); soft, mid, fine = wave(1, 5, 40), wave(8, 60, 41), wave(120, 420, 42); metal = np.zeros((N, N)); rough = .48 + .06*mid
    c = c*(1 + .05*mid + .02*fine)[..., None]
    for name, (x0, y0, x1, y1) in IRON.items():
        if name in ('lace', 'lily', 'loops', 'star'): continue
        g = .012; on = (x > x0 - g) & (x < x1 + g) & (y > y0 - g) & (y < y1 + g); u, v = np.clip((x - x0)/(x1 - x0), 0, 1), np.clip((y - y0)/(y1 - y0), 0, 1)
        if name == 'plain': k = mix(rgb(224, 221, 214), rgb(196, 188, 176), .4 + .10*mid + .12*soft)*(1 + .012*fine)[..., None]; r = .50 + .06*mid; hh = 0*x
        if name == 'glass':
            # what one sees in the pane: sky above, the posts and the hand rail of the far side, metal plates and dusk below
            k = mix(rgb(146, 200, 160), rgb(192, 236, 198), step(v, .15, .9) + .10*wave(1, 5, 43)); far = (np.abs((u*3 + .35) % 1 - .5) < .055)*(v > .2); k = mix(k, rgb(122, 172, 138), far*.55 + .5*(np.abs(v - .30) < .012) + .5*(np.abs(v - .93) < .02))
            k = mix(k, rgb(142, 172, 150), .9*(v < .20)); k = mix(k, rgb(74, 104, 86), .7*(np.abs(v - .20) < .010)); k = mix(k, rgb(186, 194, 178), .12*np.exp(-v*9) + .03*np.clip(mid, 0, 2)); r = .10 + .12*np.exp(-v*6) + .02*np.clip(mid, 0, 2); hh = 0*x
        if name == 'sheet': k = mix(rgb(214, 212, 206), rgb(170, 160, 148), .25 + .10*mid + .3*(np.abs((u*8) % 1 - .5) < .10)); r = .42 + .05*mid; hh = .006*np.clip(1.6*np.cos(u*8*2*np.pi), -1, 1)
        if name == 'grate':
            t = np.minimum((u*28) % 1, 1); k = mix(rgb(64, 64, 64), rgb(128, 126, 120), (t < .55)*.8 + .1*mid); r = .55 + 0*x; hh = .004*(t < .55)
        c = np.where(on[..., None], k, c); a = np.where(on, 1, a); h = np.where(on, hh, h); rough = np.where(on, r, rough)
    return c, orm(np.ones((N, N)), rough), normal(h, N/2.5), a


def spread(c, a, times=5):
    """Lets the colour of the bars run into the holes, so that no light rim shows where the holes begin."""
    w = (a > .02).astype(float); s = c*w[..., None]
    for _ in range(times):
        S, W = s.copy(), w.copy()
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)): S += np.roll(s, (dy, dx), (0, 1)); W += np.roll(w, (dy, dx), (0, 1))
        new = (w == 0) & (W > 0); s[new] = S[new]/W[new][:, None]; w[new] = 1
    return np.where(w[..., None] > 0, s, c[a > .5].mean(0))


def write(folder):
    """Saves all pictures; gives name -> file."""
    import bpy, os
    os.makedirs(folder, exist_ok=True); out = {}

    def save(name, a, q=90, alpha=None):
        a = np.clip(a, 0, 1); p = np.ones((N, N, 4), np.float32); p[..., :3] = a
        if alpha is not None: p[..., 3] = np.clip(alpha, 0, 1)
        im = bpy.data.images.new(name, N, N, alpha=alpha is not None); im.colorspace_settings.name = 'Non-Color'; im.alpha_mode = 'CHANNEL_PACKED'
        im.pixels.foreach_set(p.ravel()); im.file_format = 'PNG' if alpha is not None else 'JPEG'
        im.filepath_raw = out[name] = os.path.join(folder, name + ('.png' if alpha is not None else '.jpg')); im.save(quality=q); bpy.data.images.remove(im)
    for name, make in (('Concrete', concrete), ('Facing', facing), ('Stone', stone)):
        c, o, n = make(); save(name + '_color', c); save(name + '_orm', o); save(name + '_normal', n, 93)
    c, o, n, a = iron(); save('Iron_color', spread(c, a), alpha=a); save('Iron_orm', o); save('Iron_normal', n, 93)
    return out


if __name__ == '__main__':
    import sys
    write(dict(a.split('=', 1) for a in sys.argv[sys.argv.index('--') + 1:])['out'])
