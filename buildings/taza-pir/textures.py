"""Makes textures/: limestone, carved bands, carved field, steps, windows, paving of the court. Everything is computed, no source needed.
nice blender -b --factory-startup -P textures.py [-- stone bands field step pane pave]"""
import sys, os
import numpy as np
from math import tau, pi
here = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [here, os.path.join(os.path.dirname(here), 'kit')]
import pictures
from pictures import enc, band, normal, orm
save = lambda name, a, q=90: pictures.save(os.path.join(here, 'textures'), name, a[::-1], q)       # rows from the top here, from the bottom in Blender
want = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['stone', 'bands', 'field', 'step', 'pane', 'pave']
N = 1024


def grain(n, seed=70):
    """Limestone: colour share and height, without joints."""
    fine, mid, soft, beds = band(n, 180, 480, 2 + seed), band(n, 20, 90, 3 + seed), band(n, 2, 8, 4 + seed), band(n, 5, 40, 1 + seed, .2, 1.); pore = np.clip(band(n, 60, 240, 5 + seed) - 1.7, 0, 1.2)
    return .885 + .024*fine + .026*mid + .024*soft + .016*beds - .16*pore, .45*fine + .18*mid + .05*beds - 1.8*pore, pore


def stone():
    g, h, pore = grain(N); w = .010*band(N, 2, 8, 4); save('stone_color', enc(np.stack([g*(1 + w), g*.997, g*(.99 - w)], 2))); save('stone_normal', normal(h, .035), 86); save('stone_orm', orm(1 - .3*pore, np.clip(.86 + .03*band(N, 20, 90, 3), 0, 1)), 80)


class Clay:
    """A picture of heights that wraps round, with strokes drawn into it. Units: the height of the picture is 1."""
    def __init__(s, w, h): s.w, s.h = w, h; s.H = np.zeros((h, w)); s.y, s.x = (np.mgrid[:h, :w] + .5)/h
    def spot(s, x, y, r, f, wrap_y=True):
        """f(dx, dy) -> height, drawn in a box of half width r round (x, y)."""
        n = int(r*s.h) + 2; cx, cy = int(x*s.h), int(y*s.h); J = np.arange(cy - n, cy + n + 1); I = np.arange(cx - n, cx + n + 1)
        if not wrap_y: J = J[(J >= 0) & (J < s.h)]
        v = f((I + .5)/s.h - x, ((J + .5)/s.h - y)[:, None]); g = np.ix_(J % s.h, I % s.w); s.H[g] = np.maximum(s.H[g], v)
    def stroke(s, pts, w, top=1.):
        """A round ridge along points; w: half width (one, or one for each point)."""
        p = np.asarray(pts, float); w = np.broadcast_to(w, len(p)); d = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(p, axis=0).T))]); k = max(2, int(d[-1]*s.h/1.6)); t = np.linspace(0, d[-1], k)
        for x, y, r in zip(np.interp(t, d, p[:, 0]), np.interp(t, d, p[:, 1]), np.interp(t, d, w)): s.spot(x, y, r, lambda a, b, r=r: top*np.sqrt(np.clip(1 - (a*a + b*b)/(r*r), 0, 1)))
    def curl(s, x, y, r, a, hand=1, w=.022, turns=1.35):
        """A spiral that starts at angle a on radius r and winds in; a bud sits in the middle."""
        t = np.linspace(0, 1, 60); q = a + hand*turns*tau*t; R = r*(1 - t)**.85 + r*.16; s.stroke(np.stack([x + R*np.cos(q), y + R*np.sin(q)], 1), w*(1 - .45*t)); s.flower(x, y, r*.30, 5, .8)
    def leaf(s, x, y, l, a, w=.34, top=.9):
        c, k = np.cos(a), np.sin(a)
        def f(dx, dy): u, v = (dx*c + dy*k)/l, (-dx*k + dy*c)/l; half = w*np.sin(np.clip(u, 0, 1)*pi)**.8*(1 - .35*np.clip(u, 0, 1)); e = np.where(half > 1e-3, 1 - (v/np.maximum(half, 1e-3))**2, 0); return top*np.clip(e, 0, 1)**.5*(1 - .45*np.exp(-(v/.035)**2))*((u > 0) & (u < 1))
        s.spot(x, y, l, f)
    def flower(s, x, y, r, n=8, top=1.):
        def f(dx, dy): R, A = np.hypot(dx, dy)/r, np.arctan2(dy, dx); e = .62 + .38*np.abs(np.cos(A*n/2)); return top*np.where(R < e, np.sqrt(np.clip(1 - (R/e)**2, 0, 1))*(.75 + .25*np.abs(np.cos(A*n/2))), 0)*np.where(R < .24, 1.15, 1.)
        s.spot(x, y, r, f)
    def out(s, name, deep, floor=.50, q=88):
        """Light and dark from the heights: hollows are darker, edges are light."""
        n = max(s.w, s.h); g, h, _ = grain(n, 90); g, h = g[:s.h, :s.w], h[:s.h, :s.w]; H = s.H; fy, fx = np.fft.fftfreq(s.h)[:, None], np.fft.rfftfreq(s.w)[None]; blur = lambda r: np.fft.irfft2(np.fft.rfft2(H)*np.exp(-2*(pi*r)**2*(fx*fx + fy*fy)), (s.h, s.w)); low = blur(s.h*.02)
        ao = np.clip(floor + (1 - floor)*np.clip(H*1.25 - low*.35 + .12, 0, 1), 0, 1); c = g*ao; save(name + '_color', enc(np.stack([c, c*(.965 + .035*ao), c*(.92 + .08*ao)], 2)), q); K = H*deep*s.h + h*.35
        dx, dy = (np.roll(K, -1, 1) - np.roll(K, 1, 1))/2, (np.roll(K, -1, 0) - np.roll(K, 1, 0))/2; l = np.sqrt(1 + dx*dx + dy*dy); save(name + '_normal', np.stack([.5 - .5*dx/l, .5 + .5*dy/l, .5 + .5/l], 2), q); save(name + '_orm', orm(ao, np.full_like(H, .88)), 80)


def bands():
    """Four bands above one another, each 1 high and 8 long (2048 x 256 dots), wrapping sideways: 0 winding stem, 1 ovals with leaves, 2 interlaced scrolls, 3 rosettes in squares."""
    A = [Clay(2048, 256) for _ in range(4)]
    for i in range(8):                                              # the stem swings up and down, a curl in each bow
        x = i + .0; t = np.linspace(0, 1, 40); s = 1 if i % 2 == 0 else -1; A[0].stroke(np.stack([x + t, .5 - s*.30*np.cos(t*pi)], 1), .030); A[0].curl(x + .5 - .02, .5 + s*.10, .25, (-.5 if s > 0 else .5)*pi + .3, s, .028)
        for q, l in ((.06, .20), (.94, .20)): A[0].leaf(x + q, .5 - s*(.16 if q < .5 else -.16), l, (.15 if q < .5 else pi - .15), .30)
        A[0].leaf(x + .36, .5 - s*.30, .17, -s*.6, .34); A[0].leaf(x + .66, .5 + s*.40, .15, pi + s*.5, .34)
    for i in range(4):
        x = 2*i + 1.; A[1].spot(x, .5, .75, lambda a, b: np.where((a/.62)**2 + (b/.36)**2 < 1, np.sqrt(np.clip(1.25*(1 - (a/.62)**2 - (b/.36)**2), 0, 1)), 0), False); e = np.linspace(0, tau, 90); A[1].stroke(np.stack([x + .74*np.cos(e), .5 + .45*np.sin(e)], 1), .022, .8)
        for s in (-1, 1): A[1].curl(x + 1 - .02, .5 + s*.24, .16, s*.5*pi, s, .022); A[1].leaf(x + 1, .5, .22, (0 if s > 0 else pi), .30)
    for i in range(8):
        for s in (-1, 1): A[2].curl(i + .5, .5 + s*.235, .19, -s*.5*pi, s*(1 if i % 2 else -1), .028, 1.2)
        t = np.linspace(0, 1, 40); [A[2].stroke(np.stack([i + t, .5 + s*.44*np.abs(np.sin(t*pi))*.98], 1), .022, .9) for s in (-1, 1)]; A[2].flower(i, .5, .15, 8)
    for i in range(8):
        A[3].flower(i + .5, .5, .30, 8); e = np.linspace(0, tau, 60); A[3].stroke(np.stack([i + .5 + .38*np.cos(e), .5 + .38*np.sin(e)], 1), .024, .8)
        for sx in (-1, 1):
            for sy in (-1, 1): A[3].leaf(i + .5 + sx*.47, .5 + sy*.46, .17, np.arctan2(-sy, -sx), .40)
    B = Clay(2048, 1024); B.H = np.concatenate([a.H for a in A]); deep = .055/4; B.out('bands', deep, .46)


def field():
    """Leaves and flowers all over, 1 x 1, wrapping both ways. It covers 3 m."""
    A = Clay(1024, 1024); r = np.random.default_rng(36)
    for i in range(4):
        for j in range(4):
            x, y = (i + .5*(j % 2))/4 + .02, (j + .5)/4; big = (i + j) % 2 == 0; A.flower(x, y, .060 if big else .046, 8 if big else 6)
            for k in range(4):
                a = k*tau/4 + .4 + .8*(j % 2); s = 1 if k % 2 else -1; A.curl(x + .100*np.cos(a), y + .100*np.sin(a), .042, a + pi/2, s, .0085, 1.2); A.leaf(x + .055*np.cos(a + .75), y + .055*np.sin(a + .75), .075, a + .75 + .25*s, .30)
    A.out('field', .012, .50)


def step():
    """Smooth sawn slabs for floors and steps."""
    g, h, pore = grain(N, 110); g = .95*g + .03*band(N, 1, 5, 47); save('step_color', enc(np.stack([g, g*.995, g*.985], 2))); save('step_normal', normal(.35*h, .05), 84); save('step_orm', orm(1 - .2*pore, np.clip(.70 + .04*band(N, 3, 20, 48), 0, 1)), 80)


def pane():
    """What stands behind the glass: eight tall rooms side by side, four rows. Dim halls with lit lamps, pale curtains, a dark lattice. Dots: 1024 x 1024."""
    r = np.random.default_rng(42); C = np.zeros((N, N, 3)); w, h = N//8, N//4; y, x = np.mgrid[:h, :w]; v, u = y/h, x/w
    for j in range(4):
        for i in range(8):
            base = np.array([.055, .060, .066])*r.uniform(.7, 1.4); g = base*(1.25 - .9*v[..., None]) + np.array([.10, .075, .045])*np.exp(-((v - .95)/.12)**2)[..., None]*r.uniform(.2, .8)
            for _ in range(r.integers(2, 6)): a, b, s = r.uniform(.1, .9), r.uniform(.05, .55), r.uniform(.012, .03); g += np.array([1., .74, .42])*np.exp(-(((u - a)*w)**2 + ((v - b)*h)**2)/(s*h)**2)[..., None]*r.uniform(.35, .9)
            if r.random() < .4: c = .5 + .5*np.sin(u*tau*r.integers(4, 7) + r.uniform(0, 6)); m = (np.abs(u - .5) > r.uniform(.22, .36)); g = np.where(m[..., None], np.array([.30, .27, .21])*(.55 + .45*c)[..., None], g)
            C[j*h:(j + 1)*h, i*w:(i + 1)*w] = g
    save('pane_color', enc(np.clip(C, 0, 1)), 88); save('pane_orm', orm(np.ones((N, N)), np.full((N, N), .07)) if 0 else np.stack([np.ones((N, N)), np.full((N, N), .07), np.zeros((N, N))], 2), 80)


def pave():
    """One square of the court, 1.75 m: red-brown granite with pale lines in a star, a dark band round it, a white stone at the crossings."""
    g, h, pore = grain(N, 130); y, x = (np.mgrid[:N, :N] + .5)/N; fleck = band(N, 200, 480, 133)
    def line(a, b): a, b = np.array(a, float), np.array(b, float); e = b - a; t = np.clip(((x - a[0])*e[0] + (y - a[1])*e[1])/(e@e), 0, 1); return np.hypot(x - a[0] - t*e[0], y - a[1] - t*e[1])
    w = .006 + .0015*band(N, 3, 12, 134); L = np.full((N, N), 9.); star = [(.5 + r*np.cos(k*pi/8 + .13), .5 + r*np.sin(k*pi/8 + .13)) for k in range(16) for r in ((.17, .27)[k % 2],)]
    for a, b in zip(star, star[1:] + star[:1]): L = np.minimum(L, line(a, b))
    rim = [(.0, .30), (.30, .0), (.68, .0), (1., .34), (1., .70), (.66, 1.), (.30, 1.), (.0, .66)]
    for k in range(8): p_ = star[2*k + 1]; q_ = min(rim, key=lambda v: np.hypot(v[0] - p_[0], v[1] - p_[1])); L = np.minimum(L, line(p_, q_))
    for a, b in ((rim[0], rim[1]), (rim[2], rim[3]), (rim[4], rim[5]), (rim[6], rim[7])): c = ((a[0] + b[0])/2 + .02, (a[1] + b[1])/2 - .02); L = np.minimum(L, np.minimum(line(a, c), line(c, b)))
    pale = np.clip((w - L)/.0015 + .5, 0, 1); e = np.minimum(np.minimum(x, 1 - x), np.minimum(y, 1 - y)); edge = np.clip((.032 - e)/.0015 + .5, 0, 1); far = np.maximum(np.minimum(x, 1 - x), np.minimum(y, 1 - y)); dot = np.clip((.034 - far)/.0015 + .5, 0, 1); joint = np.clip(1 - np.abs(e - .033)/.0022, 0, 1)
    shade = (1 + .10*fleck + .10*band(N, 1, 6, 135))[..., None]*g[..., None]/.885; mix = lambda a, b, k: a*(1 - k[..., None]) + np.array(b)*k[..., None]
    C = mix(np.array([.150, .106, .080])*np.ones((N, N, 1)), (.30, .27, .22), pale); C = mix(C, (.062, .057, .053), edge); C = mix(C, (.52, .50, .46), dot)*shade; C *= (1 - .55*joint)[..., None]
    save('pave_color', enc(C)); save('pave_normal', normal(.10*h - 2.*joint, .03), 82); save('pave_orm', orm(1 - .35*joint, np.clip(.52 + .05*fleck + .10*pale, 0, 1)), 80)


for k in want: globals()[k](); print('made', k, flush=True)
