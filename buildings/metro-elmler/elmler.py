"""Elmlər Akademiyası (1985): a white vaulted hall between pylons of beige marble with red niches; round openings cut into the vault, dark carved frames go over it from side to side, chandeliers of glass drops hang in them; escalators in steel at both ends. x along the track, z = 0 the platform. Sizes: README.md."""
import numpy as np
from math import cos, sin, pi, sqrt, tau, tan
import core, stones, steel, shallow as sh, columns as c, pylons as py, stations as st, escalator as es
from core import Part, lin, shapes, turn
from stations import flat
from pictures import band, orm, normal
from draw import hexa
from pylons import run, curve, oval, M, pick, Cut, round_top, pointed
from stones import uv

ARTIST = 1


def carved():
    """Dark wood with carved vines: four friezes over each other, each a quarter of the picture high; one picture is 1 m long."""
    n = 1024; u, v = np.meshgrid(np.arange(n)/n, (np.arange(n)/n*4) % 1*2 - 1); h = np.zeros((n, n)); d = lambda y, w: np.exp(-(y/w)**2)
    for s in (1, -1): h = np.maximum(h, d(v - s*.48*np.sin(4*pi*u), .085)); h = np.maximum(h, .8*d(v - s*.30*np.sin(8*pi*u + .6), .06))
    for i in range(8):
        for a, w in ((.5, .22), (-.5, .22)): x = (u - (i + .5)/8 + .5) % 1 - .5; r = np.hypot(x*4.4, v - a*(1 if i % 2 else -1)); h = np.maximum(h, .9*np.clip(1 - (r/w)**2, 0, 1)**.5*(1 - .5*d(r, .06)))
    h = np.maximum(h, .9*(np.abs(v) > .86)); g = band(n, 2, 30, 71, 1, 6)*.05 + .5 + .5*h; c_ = hexa('2a1a1b')*(1 - g[..., None]) + hexa('6b4a42')*g[..., None]; return np.clip(c_, 0, 1), orm(.45 + .55*h, np.full((n, n), .34), 0.), normal(h*9, 1.)


stones.use({'Beige': (stones.slabs(3., (.5,), (.6, .8), ('dccdb0', 'd2c1a2', 'e4d8c0', 'c9b795'), (.35, .3, .2, .15), 'a08a68', .38, (2, 14), (2.4, 1.), .06, .04, seed=12), 3.),
            'Red': (stones.slabs(2., (.4,), (.4, .5), ('8e3f39', '7b322f', 'a14c44', '6b2c2c'), (.35, .3, .2, .15), 'd19a8c', .4, (3, 24), (1., 3.), .14, .09, seed=15, pale='b5665a', whiten=.3), 2.), 'Carved': (carved, 1.)},
           stones.sheet('Elmlər Akademiyası', 'green', ((('Hüseyn Cavid prospekti', 'Huseyn Javid avenue'), ('Elmlər Akademiyası', 'Academy of Sciences'), ('Bakı Dövlət Universiteti', 'Baku State University')), (('Hüseyn Cavid prospekti', 'Huseyn Javid avenue'), ('İnşaatçılar prospekti', 'Inshaatchilar avenue'), ('Texniki Universitet', 'Technical University')))), steel.speckles)
core.ART['metal'] = steel.sheets
A, SPR, B = 3.90, 2.45, 2.75                               # vault of the hall: half width, foot, height
O, WALL, BP = 6.30, 12.40, 2.20                            # pylon towards the platform, wall behind the track, height of the vault there
YP, AP = (O + WALL)/2, (WALL - O)/2
PASS, PYL, LONG, STUB, LEN, NICHE = 2.4, 4.2, 6.6, 1.6, 52.6/11, .56
WARM = 4200
WHITE, BASE = 'f3f2f0', '2b2a2b'
hally = lambda z: A*np.sqrt(np.clip(1 - ((np.asarray(z, float) - SPR)/B)**2, 0, 1))
sidey = lambda z: YP - AP*np.sqrt(np.clip(1 - ((np.asarray(z, float) - SPR)/BP)**2, 0, 1))


def both(p, f):
    for y in (1, -1):
        with p.at(M(1, y)): f()


# ---- pylons: blocks of beige marble, a red niche in the middle
def block(p, x0, x1, y, k, d=0., ends=()):
    """Stone from the floor to the foot of the vault on the face y, which looks to k; d: how far it stands out."""
    for z0, z1, m, t, o in ((0, .34, 'Granite', BASE, .02), (.34, 2.08, 'Beige', ('ffffff', 'f3ede2'), 0.), (2.08, SPR, 'Beige', ('f8f2e6', 'ece4d6'), .05)):
        e = y + k*(d + o); flat(p, m, [(x0, e, z0 - .01*(z0 == 0)), (x1, e, z0 - .01*(z0 == 0)), (x1, e, z1), (x0, e, z1)], (0, k, 0), pick(p, t))
        for x, g in ends: flat(p, m, [(x, y - k*.2, z0), (x, e, z0), (x, e, z1), (x, y - k*.2, z1)], (g, 0, 0), pick(p, t))
        if o: q = sorted((y, e)); flat(p, m, [(x0, q[0], z1 if z0 == 0 else z0), (x1, q[0], z1 if z0 == 0 else z0), (x1, q[1], z1 if z0 == 0 else z0), (x0, q[1], z1 if z0 == 0 else z0)], (0, 0, 1 if z0 == 0 else -1), t if isinstance(t, str) else t[1])
    q = sorted((y - k*.02, y + k*(d + .05))); flat(p, 'Beige', [(x0, q[0], SPR), (x1, q[0], SPR), (x1, q[1], SPR), (x0, q[1], SPR)], (0, 0, 1), 'f1eadc')


def niche(p, m, y, k, vault, h, half=NICHE, deep=.16):
    """The red niche: a back of red slabs, a frame of red stone that follows the point into the vault."""
    C = Cut(m, half, h); X = C.grid(); Z = SPR + C.at(X); b = y - k*deep
    for u, v, zu, zv in zip(X[:-1], X[1:], Z[:-1], Z[1:]):
        flat(p, 'Red', [(u, b, .34), (v, b, .34), (v, b, zv), (u, b, zu)], (0, k, 0), 'ffffff'); e = [float(vault(z)) for z in (zu, zv)]; n = (m - (u + v)/2, 0, -(abs(v - u) + .02)*2.) ; q = [(u, b, zu), (v, b, zv), (v, e[1], zv), (u, e[0], zu)]; flat(p, 'Paint', q, n, 'a5503f', axes=(0, 1))
        g = lambda x, z: (m + (x - m)*1.13, SPR + (z - SPR)*1.10 + .02); (u2, zu2), (v2, zv2) = g(u, zu), g(v, zv); o = .025
        P = [(u, float(vault(zu)) + k*o, zu), (v, float(vault(zv)) + k*o, zv), (v2, float(vault(zv2)) + k*o, zv2), (u2, float(vault(zu2)) + k*o, zu2)]; flat(p, 'Paint', P, (0, k, -.3), 'a5503f', axes=(0, 2)); flat(p, 'Paint', [(*P[3][:2], P[3][2]), P[2], (v2, float(vault(zv2)) - k*.01, zv2), (u2, float(vault(zu2)) - k*.01, zu2)], (u2 + v2 - 2*m, 0, abs(v2 - u2)*2 + .02), '8c4335', axes=(0, 1))
    for s in (-1, 1): x = m + s*half; [flat(p, 'Beige', [(x, b, z0), (x, y + k*o, z0), (x, y + k*o, z1), (x, b, z1)], (-s, 0, 0), 'e9e0d0') for z0, z1, o in ((.34, 2.08, 0.), (2.08, SPR, .05))]
    q = sorted((b, y + k*.02)); flat(p, 'Granite', [(m - half, q[0], .34), (m + half, q[0], .34), (m + half, q[1], .34), (m - half, q[1], .34)], (0, 0, 1), '3a3839'); flat(p, 'Granite', [(m - half, y + k*.02, -.01), (m + half, y + k*.02, -.01), (m + half, y + k*.02, .34), (m - half, y + k*.02, .34)], (0, k, 0), BASE)


H1, H2 = pointed(.78), pointed(.62)


def passage(p, x0, x1):
    """A way through: stone sides with a small red panel, over it a white barrel that runs into both vaults."""
    m, r = (x0 + x1)/2, (x1 - x0)/2; C = Cut(m, r, round_top(r)); X = C.grid(); Z = SPR + C.at(X); T = shapes.TILE['Paint']
    for x, g in ((x0, 1), (x1, -1)):
        for z0, z1, mt, t, o in ((0, .34, 'Granite', BASE, .02), (.34, 2.08, 'Beige', ('ffffff', 'f3ede2'), 0.), (2.08, SPR, 'Beige', ('f8f2e6', 'ece4d6'), .05)):
            e = x + g*o; Y = [A - o, (A + O)/2 - .34, (A + O)/2 + .34, O + o]
            for a, b in zip(Y[:-1], Y[1:]): flat(p, mt, [(e, a, z0 - .01*(z0 == 0)), (e, b, z0 - .01*(z0 == 0)), (e, b, z1), (e, a, z1)], (g, 0, 0), pick(p, t))
            if o: zz = z1 if z0 == 0 else z0; q = sorted((x, e)); flat(p, mt, [(q[0], Y[0], zz), (q[1], Y[0], zz), (q[1], Y[-1], zz), (q[0], Y[-1], zz)], (0, 0, 1 if z0 == 0 else -1), t if isinstance(t, str) else t[1]); [flat(p, mt, [(q[0], y, z0), (q[1], y, z0), (q[1], y, z1), (q[0], y, z1)], (0, s, 0), t if isinstance(t, str) else t[1]) for y, s in ((Y[0], -1), (Y[-1], 1))]
        q = sorted((x, x + g*.05)); flat(p, 'Beige', [(q[0], A - .05, SPR), (q[1], A - .05, SPR), (q[1], O + .05, SPR), (q[0], O + .05, SPR)], (0, 0, 1), 'f1eadc')
        c_ = (A + O)/2; P = [(c_ - .26, .55), (c_ + .26, .55), (c_ + .26, 1.50), (c_ + .15, 1.72), (c_, 1.90), (c_ - .15, 1.72), (c_ - .26, 1.50)]; flat(p, 'Red', [(x + g*.006, y, z) for y, z in P], (g, 0, 0), 'ffffff'); L = P + P[:1]; [p.bar('Beige', (x + g*.022, *a), (x + g*.022, *b), .05, .02, (g, 0, 0), 'e9dcc2', caps=True) for a, b in zip(L[:-1], L[1:])]
    p.sheet('Paint', lambda a, b: np.stack([a, hally(np.interp(a, X, Z))*(1 - b) + sidey(np.interp(a, X, Z))*b, np.interp(a, X, Z)], -1), *np.meshgrid(X, [0, .5, 1.]), (m, (A + O)/2, 2.), 'e9e7e6', lambda a, b: np.stack([a/T, b*2/T], 2)); p.light((m, (A + O)/2, SPR + r - .08), (.6, .6), 1500, WARM)


# ---- vaults, frames, floor
def arch_frame(p, m):
    """The dark carved frame over the way through at m: an eye round the lamp, from its corners two bands down to the pylons on each side."""
    k = dict(y0=0., z0=SPR, a=A, b=B); node = .98
    for s in (1, -1): p_ = lambda f: [(m + s*f(t), pi/2 + (t - .5)*2*(pi/2 - node)) for t in np.linspace(0, 1, 19)]; py.strap(p, 'Carved', p_(lambda t: .12 + .74*sin(pi*t)**.8), .50 - .20*np.abs(np.linspace(-1, 1, 19)), .085 if s > 0 else .080, v=(.25*(s > 0), .25*(s > 0) + .25), **k)
    for q in (0, 1):
        g = lambda a: a if q == 0 else pi - a
        for s in (1, -1): py.strap(p, 'Carved', [(m + s*(.06 + (PASS/2 + .12)*(1 - (1 - t)**2.0)), g(node - (node - .02)*t**.92)) for t in np.linspace(0, 1, 15)], np.linspace(.24, .14, 15), .05 if s > 0 else .055, v=(.5, .68), **k)
        ball(p, m, g(node), .27, 'Carved')


def ball(p, x, q, r, mat='Carved', h=.10, n=18):
    """A round carved disc on the vault."""
    y, z = A*cos(q), SPR + B*sin(q); u = np.array([0, -cos(q)/A, -sin(q)/B]); u = u/np.linalg.norm(u); e = np.array([1., 0, 0]); f = np.cross(u, e); c0 = np.array([x, y, z]); ring = [(r, -.03), (r, h*.7), (r*.86, h), (r*.62, h*.72), (r*.40, h*.95), (0., h*1.15)]
    a = np.linspace(0, tau, n + 1)
    for (r0, h0), (r1, h1) in zip(ring[:-1], ring[1:]):
        for i in range(n):
            P = [c0 + e*rr*cos(t) + f*rr*sin(t) + u*hh for rr, hh, t in ((r0, h0, a[i]), (r0, h0, a[i + 1]), (r1, h1, a[i + 1]), (r1, h1, a[i]))]; mid = (a[i] + a[i + 1])/2; nn = (e*cos(mid) + f*sin(mid))*(h1 - h0) + u*(r0 - r1); F = [(0, 1, 2), (0, 2, 3)] if r1 > 0 else [(0, 1, 2)]; p.oriented(mat, P, [nn/np.linalg.norm(nn)]*4, [(rr*cos(t) + .5, .125 + rr*sin(t)*.3) for rr, t in ((r0, a[i]), (r0, a[i + 1]), (r1, a[i + 1]), (r1, a[i]))], F, 'ffffff')


def medal(p, x):
    """The medallion on the crown between two frames: a plate with eight lobes, in it a star of our own; a small disc on each side."""
    z = SPR + B; t = np.linspace(0, tau, 49)[:-1]; R = lambda a, k=1.: k*(.66 + .09*cos(8*a))*np.array([cos(a)*.86, sin(a)*1.12]); k0, k1 = [[R(a, k) for a in t] for k in (1., .80)]
    for i in range(48):
        j = (i + 1) % 48; a0, a1, b0, b1 = k0[i], k0[j], k1[i], k1[j]; q = lambda v, h: (x + v[0], v[1], z - h); n = np.append((a0 + a1)/2, 0)
        flat(p, 'Carved', [q(a0, -.02), q(a1, -.02), q(a1, .10), q(a0, .10)], n, 'c9b9b4'); p.oriented('Carved', [q(a0, .10), q(a1, .10), q(b1, .10), q(b0, .10)], [(0, 0, -1)]*4, [(i/12, 0), ((i + 1)/12, 0), ((i + 1)/12, .25), (i/12, .25)], [(0, 1, 2), (0, 2, 3)], 'ffffff'); flat(p, 'Carved', [q(b0, .10), q(b1, .10), q(b1, .06), q(b0, .06)], -n, '9c8a86'); p.oriented('Carved', [(x, 0, z - .06), q(b0, .06), q(b1, .06)], [(0, 0, -1)]*3, [(.5, .4), (.5 + b0[0]*.3, .4 + b0[1]*.1), (.5 + b1[0]*.3, .4 + b1[1]*.1)], [(0, 1, 2)], '8a7672')
    for w in (0, pi/4): Q = [np.array([cos(w + i*pi/2), sin(w + i*pi/2)])*.40 for i in range(4)]; [p.bar('Carved', (x + a[0], a[1], z - .095 - w*.004), (x + b[0], b[1], z - .095 - w*.004), .05, .04, (0, 0, -1), 'e6d8d4', caps=True) for a, b in zip(Q, Q[1:] + Q[:1])]
    for s in (1, -1): ball(p, x, pi/2 + s*.33, .18)


STRIP, STAR = 'cdb795', 'e9e6e0'
def bar_(a, b, w, t): a, b = np.array(a, float), np.array(b, float); u = (b - a)/np.linalg.norm(b - a); n = np.array([-u[1], u[0]])*w/2; return ([tuple(a - n), tuple(b - n), tuple(b + n), tuple(a + n)], t)


def star(x, r=.98):
    """An eight-pointed star of two pale lines, longer across the hall than along it."""
    P = [np.array([x, 0.]) + np.array([.80*cos(a), 1.25*sin(a)])*(r if i % 2 == 0 else r*.70) for i, a in enumerate(np.arange(16)*pi/8)]; I = [np.array([x, 0.]) + (q - [x, 0.])*.72 for q in P]; return [bar_(a, b, w, STAR) for L, w in ((P, .11), (I, .055)) for a, b in zip(L, L[1:] + L[:1])]


def floor(p, x0, x1, marks=(), cross=()):
    B_ = [([(x0, s*y - w/2), (x1, s*y - w/2), (x1, s*y + w/2), (x0, s*y + w/2)], STRIP) for s in (1, -1) for y, w in ((2.45, .17), (3.20, .14))]
    c.floor(p, x0, x1, ('5d4c4f', '6a5759', '524346', '735f60'), (.9, .6), A, pads=B_ + [bar_((x, -2.36), (x, 2.36), .13, STRIP) for x in cross] + list(marks), lo=.92, hi=1.08); [c.floor(p, x0, x1, ('5d4c4f', '655356', '574749'), (.9, .6), y1, y0=y0, lo=.93, hi=1.06, shift=0) for y0, y1 in ((A, 8.45), (-8.45, -A))]


def vaults(p, x0, x1, cuts, cutsp, inner=True):
    if inner: py.cut_vault(p, 'Paint', x0, x1, 0., SPR, A, B, cuts, (0., 2.), WHITE)
    both(p, lambda: platform(p, x0, x1, cutsp))


def platform(p, x0, x1, cuts):
    py.cut_vault(p, 'Paint', x0, x1, YP, SPR, AP, BP, cuts, (YP, 1.6), WHITE, 22, True, False); z = SPR + BP; n = max(1, round((x1 - x0)/2.3)); d = (x1 - x0)/n; run(p, 'Beige', [x0, x1], [(WALL, 2.30), (WALL - .06, 2.30), (WALL - .06, SPR)], (8., 2.1), 'efe6d6'); run(p, 'Beige', [x0, x1], [(WALL - .06, SPR), (WALL + .02, SPR)], (8., 9.), 'efe6d6')
    p.box('Carved', (x0, YP - .16, z - .06), (x1, YP + .16, z + .02), 'ffffff', skip='ZxX')
    for i in range(n): c.tube(p, x0 + i*d + .10, x0 + (i + 1)*d - .10, YP, z - .14, 14500, WARM, .14)


def block_run(p, a, b):
    [block(p, a, b, y, k) for y, k in ((A, -1), (O, 1))]
    for y, k in ((A, -1), (O, 1)): q = sorted((y + k*.012, y - k*.012)); p.box('Lamp', (a + .02, q[0], SPR), (b - .02, q[1], SPR + .012), skip='z'); p.light(((a + b)/2, y + k*.03, SPR + .03), (b - a - .1, .04), 5200*(b - a), WARM, look=[0., k*.42, .9])
    p.hits_box((a, A - .05, 0), (b, O + .05, SPR))


def bay():
    x0 = .4; p = Part('ElmlerBay', 'One bay, 6.6 m: a pylon of beige marble with a red niche, a way through whose round top cuts into the vaults; carved frame, medallion, star in the floor', seed=1); p.length = LONG; g0, g1 = x0, x0 + PASS; m = (g0 + g1)/2; n = (g1 + LONG + x0)/2; w = Cut(m, PASS/2, round_top(PASS/2))
    vaults(p, 0, LONG, [w, Cut(n, NICHE, H1)], [w, Cut(n, NICHE, H2)]); both(p, lambda: (passage(p, g0, g1), block_run(p, 0, g0), [niche(p, n, y, k, v, h) for y, k, v, h in ((A, -1, hally, H1), (O, 1, sidey, H2))], block_run(p, g1, n - NICHE), block_run(p, n + NICHE, LONG), p.hits_box((n - NICHE, A, 0), (n + NICHE, O, SPR))))
    arch_frame(p, m); medal(p, n); floor(p, 0, LONG, star(m), (n - 1.55, n + 1.55)); both(p, lambda: py.tactile(p, (m, 3.4), (m, 8.45), .15)); return p


W0, SP0, TOP0 = 2.95, 2.55, 3.55


def end(name, what, k, seed):
    p = Part(name, what, seed=seed); p.length = STUB; vaults(p, 0, STUB, [], []); both(p, lambda: block_run(p, 0, STUB)); x = 0. if k > 0 else STUB; py.endwall(p, x, k, A, SPR, B, W0, SP0, TOP0, 'Beige', 'f6efe2'); floor(p, 0, STUB)
    for s in (1, -1): p.hits_box((min(x, x - k*.3), min(s*W0, s*A), 0), (max(x, x - k*.3), max(s*W0, s*A), 3.))
    return p


def side():
    p = Part('ElmlerSide', 'Platform beyond the hall, 4.78 m, for y > 0, a red niche in the wall; turn it by 180 degrees for the other side', seed=5, limit=20000); p.length = LEN; m = LEN/2; platform(p, 0, LEN, [Cut(m, NICHE, H2)]); niche(p, m, O, 1, sidey, H2); [block(p, a, b, O, 1) for a, b in ((0, m - NICHE), (m + NICHE, LEN))]; p.hits_box((0, O - .3, 0), (LEN, O + .05, SPR)); c.floor(p, 0, LEN, ('5d4c4f', '655356', '574749'), (.9, .6), 8.45, y0=O, lo=.93, hi=1.06, shift=0); return p


def chandelier():
    """Rings of glass drops in a basket, one under the other, on a rod; z = 0 is the vault."""
    p = Part('ElmlerLamp', 'Chandelier of glass drops, 1.3 m across, hangs from the vault (z = 0)', seed=9, limit=9000); g = 'fffdf6'; top = -.42; p.rod('Metal', [(0, 0, 0), (0, 0, top)], .018, 8, 'c9b98f'); p.lathe('Metal', [(0, 0), (.13, 0), (.10, -.05), (0, -.06)][::-1], 14, 'c9b98f'); R = [(.64, 0.), (.60, .13), (.53, .26), (.44, .39), (.33, .51), (.21, .62), (.09, .72)]
    p.lathe('Lamp', [(0, top - .80), (.10, top - .70), (.24, top - .54), (.38, top - .34), (.50, top - .12), (.54, top - .02), (0, top - .02)], 20)
    for r, d in R:
        n = max(6, int(tau*r/.062)); z = top - d; p.rod('Metal', [(r*cos(a), r*sin(a), z + .03) for a in np.linspace(0, tau, 25)[:-1]], .008, 5, 'd8c89a', close=True)
        for i in range(n):
            a = tau*i/n; x, y = r*cos(a), r*sin(a); w = .020; h = .17; Q = [(x + w*cos(a + q), y + w*sin(a + q), z - .03) for q in (0, tau/3, 2*tau/3)]; T = (x, y, z + .03); D = (x*.985, y*.985, z - h)
            for u, v in ((0, 1), (1, 2), (2, 0)): p.poly('Paint', [Q[u], Q[v], T], None, g); p.poly('Paint', [Q[v], Q[u], D], None, g)
    p.light((0, 0, top - .90), (.8, .8), 19000, 4000); p.light((0, 0, top + .05), (1.1, 1.1), 17000, 4000, look=[0., 0., 1.]); return p


def trackwall(): return c.trackwall('ElmlerWall', 'Six metres of the wall behind the track: beige marble over dark granite, a band of red stone', [(-.62, .16, -.02, 'Granite', '2f2d2e'), (.16, 1.78, 0., 'Beige', 'fbf5ea'), (1.78, 2.02, -.012, 'Red', 'ffffff'), (2.02, 2.30, 0., 'Beige', 'f3ebdd')])
def edge(): return c.edge('ElmlerEdge', 'Six metres of the platform edge: granite, behind it yellow ribbed plates', [(-.60, -.30, 'Paint', ('d9a53c', 'd4a038', 'dfac45'), True), (-.30, 0, 'Granite', ('a39389', '9a8b82', 'ada096'))])


# ---- the ways down
LANES = (-2.06, 0., 2.06)
def slope(kind):
    k = dict(SPACE=1., LANES=LANES, DECK='a4a6ab', PANEL='4b4e54'); look = dict(steel='aeb2b8', seam='d2d4d8', ring='c9ccd0', led=False); Z = lambda x: np.asarray(x, float)*tan(es.A30); N = 'ElmlerSlope'
    with steel.tunnel(kind == 'open', look=look, **k):
        if kind == 'foot': p = es.foot(N + 'Foot', 'Lower end of the slanting tunnel of polished steel'); steel.wall_light(p, es.foot_line, (4.2,), 14000)
        if kind == 'mid': p = es.middle(N, 'Five metres of the slope, 2.5 m up, under polished steel, lit plates between the lanes'); steel.wall_light(p, Z, (es.MIDDLE/2,), 14000)
        if kind == 'arrive': p = steel.arrive('ElmlerArrive', 'The last ten metres below the round hall: the vault rises and ends at the wall of the niche', 4.66, 1.20, gaps=(-1.03, 1.03))
        if kind == 'open': p = es.head(N + 'Open', 'Upper end of the escalators without a vault: it stands in the round hall')
        if kind == 'shut': p = es.head(N + 'Head', 'Upper end of the slanting tunnel, for the hall under the street')
    if 'Marble' in p.S: p.S['Beige'] = p.S.pop('Marble')
    return p


def low(): return py.low('ElmlerFoot', 'Low hall between the platform and the escalators, 8 m: a flat arch of beige marble, then a vault of polished steel', None, W0, SP0, TOP0, 8., ('Beige', ('ffffff', 'f3ede2')), ('5d4c4f', '655356', '574749'), warm=4600, frame=('Beige', 'f6efe2'))


FOOT, XC, RR = (.34, 'Granite', BASE), 1.65, 8.0
STAIR, NS = 60.4, 5


def round_hall(doors): return py.rotunda('ElmlerTop', 'Round hall upstairs, 16 m across: niche of the escalators, white dome, beige marble with a band of red stone; three ways to the street', dict(XC=XC, RR=RR, BOT=2.80, TOP=3.20, DOME=5.2, doors=doors, wall=('Beige', ('ffffff', 'f4f0e8')), foot=FOOT, band=('Red', 'ffffff', None), floor=('Granite', ('6a5759', '5d4c4f', '735f60', '574749')), warm=4400, cove=5200))


def way(name, L, drop):
    """A way from the round hall to the street: at its outer end five steps down to the pavement."""
    W, H = 1.7, 2.80; n = NS; t = .31 if L > 2.5 else .28; r = drop/n; xs = L - (.55 if L > 2.5 else .42) - (n - 1)*t; p = Part(name, f'Way between the round hall and the street, {L:.1f} m, five steps down at its outer end; open at both ends', seed=22, limit=9000); p.length = L; g = lambda x: 0. if x <= xs else -min(n, 1 + int((x - xs)/t))*r
    for s in (1, -1):
        X = np.unique(np.r_[0, np.linspace(0, xs, max(2, round(xs/1.4) + 1)), xs + np.arange(n)*t, L])
        for a, b in zip(X[:-1], X[1:]): z = g((a + b)/2); flat(p, 'Beige', [(a, s*W, z + .34), (b, s*W, z + .34), (b, s*W, H), (a, s*W, H)], (0, -s, 0), 'f8f3ea'); q = sorted((s*W, s*(W - .02))); p.box('Granite', (a, q[0], z - .01), (b, q[1], z + .34), BASE, skip='z' + ('Y' if s > 0 else 'y'))
        p.hits_box((0, min(s*W, s*(W + .3)), -drop), (L, max(s*W, s*(W + .3)), H)); p.rod('Metal', [(xs - .35, s*(W - .10), .90), (xs, s*(W - .10), .90), (xs + (n - 1)*t, s*(W - .10), .90 - drop + r), (L - .1, s*(W - .10), .90 - drop)], .020, 8, 'c4c7c9'); [p.rod('Metal', [(x, s*(W - .10), z), (x, s*W, z - .06)], .010, 6, '9a9da0') for x, z in ((xs - .2, .90), (L - .25, .93 - drop))]
    flat(p, 'Paint', [(0, -W, H), (L, -W, H), (L, W, H), (0, W, H)], (0, 0, -1), 'f1f2f1'); c.floor(p, 0, xs, ('6a5759', '5d4c4f', '735f60'), (.62, .62), W); Y = np.linspace(-W, W, 4)
    for i in range(n):
        a = xs + i*t; b = a + t if i < n - 1 else L; z = -i*r
        for u, v in zip(Y[:-1], Y[1:]): flat(p, 'Granite', [(a, u, z - r), (a, v, z - r), (a, v, z), (a, u, z)], (1, 0, 0), pick(p, '5d4c4f', .85, 1.)); flat(p, 'Granite', [(a, u, z - r), (b, u, z - r), (b, v, z - r), (a, v, z - r)], (0, 0, 1), pick(p, '7a676a', .9, 1.1))
        p.hits_box((a, -W, z - r - .3), (b, W, z - r))
    p.ramp((xs - .1, 0, 0), (xs + (n - .5)*t, 0, -drop), 2*W); m = max(1, round(L/2.4)); [c.panel(p, (i + .5)*L/m, 0, H - .03, .58, .58, 7000, 4400, d=.03, deep=.03) for i in range(m)]; return p


# ---- the second hall, under the street
HALL = dict(L=22., W=8.5, H=3.1, open=4.4, wall=('Beige', 'f6f1e6'), skirt=(.34, BASE), doors=[(17.9, 1, 2.7, 2.30), (17.9, -1, 2.7, 2.30)], desk=(-2.6, 2.6, .95, 1.95), warm=4300)
ROWS = 3.75
def hall_floor(p): c.floor(p, 0, 22., ('5d4c4f', '6a5759', '524346', '735f60'), (.9, .6), 8.5, pads=[bar_((0, s*2.6), (22., s*2.6), .16, STRIP) for s in (1, -1)] + star(7., 1.3) + [bar_((x, -2.52), (x, 2.52), .13, STRIP) for x in (4.6, 9.4)], lo=.92, hi=1.08, hit=False)
def hall_ceiling(p):
    H = HALL['H']; b0, b1 = ROWS - .32, ROWS + .32; c.sheet(p, np.linspace(0, 22., 9), np.linspace(-b0, b0, 3), H, WHITE); p.box('Paint', (.02, -b0, H - .05), (.32, b0, 3.95), WHITE, skip='Z')
    for s in (1, -1): p.box('Paint', (0, min(s*b0, s*b1), 2.62), (22., max(s*b0, s*b1), H), 'ebe8e4', skip='ZxX'); c.sheet(p, np.linspace(0, 22., 9), np.linspace(*sorted((s*b1, s*8.5)), 3), H - .12, WHITE); [c.tube(p, a, a + 2.6, s*6.1, H - .21, 13000, 4300) for a in np.arange(1.2, 20., 3.4)]
    for x in np.arange(2.2, 21., 3.5): c.panel(p, x, 0, H - .05, 1.2, 1.2, 16000, 4300, 2, 2, d=.05, deep=.05)
def hall_pillars(p): [c.pillar(p, x, s*ROWS, .32, [(-.01, .34, 'Granite', BASE, .02), (.34, 2.30, 'Beige', ('ffffff', 'f2ece2')), (2.30, 2.62, 'Red', 'ffffff', .015)]) for s in (1, -1) for x in (3.5, 8., 16., 20.)]
HALL.update(floor=hall_floor, ceiling=hall_ceiling, pillars=hall_pillars)


def sign():
    p = Part('ElmlerSign', 'Yellow and grey board with the way out, stands on the cornice of a pylon, looks to -y; z = 0 its lower edge', seed=7, limit=60); w, h = 1.20, .40; p.box('Paint', (-w/2 - .01, 0, -.01), (w/2 + .01, .03, h + .01), '9aa0a6'); st.picture(p, uv('exit'), -w/2, w/2, 0, h, -.0015); p.light((0, -.10, h/2), (1.1, .35), 160, 5500, look=[0., -1., 0.]); return p


def screen():
    p = Part('ElmlerScreen', 'Screen on an arm at the side of the hall: next trains; z = 0 is its lower edge, it looks to -y', seed=8, limit=160); w, h = 1.30, .78; p.box('Paint', (-w/2 - .03, 0, -.03), (w/2 + .03, .09, h + .03), '1d1e20'); st.picture(p, uv('screen'), -w/2, w/2, 0, h, -.0015); p.light((0, -.12, h/2), (1.2, .7), 420, 6500, look=[0., -1., 0.]); [p.bar('Metal', (w/2 - .1, .05, z), (w/2 + .62, .05, z + .05), .03, .03, (0, -1, 0), 'b9bcbf', caps=True) for z in (.25, .52)]; return p


import json, os
PLACE = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ways.json')))          # written by elmler_station.py: where the three street doors lie, seen from the round hall
N = 'Elmler'
PIECES = {'ElmlerBay': bay, 'ElmlerEnd': lambda: end('ElmlerEnd', 'End of the hall at x = 0 of the piece, towards the escalators, 1.6 m', 1, 2), 'ElmlerEnd2': lambda: end('ElmlerEnd2', 'The other end of the hall, 1.6 m', -1, 3), 'ElmlerSide': side, 'ElmlerWall': trackwall, 'ElmlerEdge': edge, 'ElmlerLamp': chandelier, 'ElmlerFoot': low, 'ElmlerSlopeFoot': lambda: slope('foot'), 'ElmlerSlope': lambda: slope('mid'), 'ElmlerArrive': lambda: slope('arrive'), 'ElmlerSlopeOpen': lambda: slope('open'), 'ElmlerSlopeHead': lambda: slope('shut'),
          'ElmlerTop': lambda: round_hall([(q['angle'], 1.7) for q in PLACE['ways']]), **{f"ElmlerWay{i + 1}": (lambda i=i, q=q: way(f'ElmlerWay{i + 1}', q['length'], PLACE['drop'])) for i, q in enumerate(PLACE['ways'])}, 'ElmlerHall': lambda: c.hall('ElmlerHall', 'Second hall with turnstiles, under the street, 22 by 17 m, ways in on both sides', HALL),
          'ElmlerName': lambda: c.name('ElmlerName', 'The name in steel letters, 4.4 m wide, and the stations towards Dərnəgül on green plates', 'ELMLƏR AKADEMİYASI', .22, 1.12, [f'p{i}' for i in range(4, 10)], dz=-.36), 'ElmlerName2': lambda: c.name('ElmlerName2', 'The same with the stations towards Şah İsmayıl Xətai', 'ELMLƏR AKADEMİYASI', .22, 1.12, ['p2', 'p1', 'p0'], dz=-.36),
          'ElmlerSeat': lambda: c.seat('ElmlerSeat', 'Three steel seats on one foot each', 3, .52, 'a9aeb1'), 'ElmlerSign': sign, 'ElmlerScreen': screen, **{k: v for k, v in c.signs(N, .22).items() if k in ('ElmlerTrains2', 'ElmlerExit2')}, **c.steel_goods(N), **sh.mouths_of('ElmlerMouth', O - .2 - 10.5, SPR + BP + .15, 'f3ece0', 'Beige')}
