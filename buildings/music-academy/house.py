"""The Baku Music Academy, yellow and white as repainted, state of 2018. Sizes come from shape.py. Walls are drawn in local axes: u to the right seen from
outside, d out of the wall, z up; `front(y)`, `east(x)`, `back(y)`, `west(x)` set them up so that u is x, y, -x, -y."""
import itertools
import numpy as np
from math import sin, cos, pi, tau
import mason as m, carve as c, finestone as fs, painted as P, gothic as g, hotel, metalroof as mr, strapwork as sw, court
from mason import at, box, boxes, rect, lin, around, moulding, window
from shape import *

WHITE, YELLOW, SMOOTH = np.array([.720, .705, .665]), np.array([.620, .432, .250]), np.array([.600, .396, .208])
fs.JOINT = .68          # smooth plaster, the lines of the blocks are fine and shallow
m.SHARE = np.full(5, .2); m.TONES[:] = np.array([WHITE]*len(m.TONES)); m.TRIM = WHITE; m.MORTAR = YELLOW*.5
GRANITE, CURB, PLASTIC, WOOD, BAKED = np.array([.085, .073, .066]), np.array([.42, .315, .20]), np.array([.60, .61, .61]), np.array([.026, .013, .009]), np.array([.165, .070, .042])
STEEL, LAMP, METAL, DULL, SOIL = np.array([.20, .21, .22]), np.array([.10, .105, .11]), np.array([.22, .215, .205]), np.array([.36, .30, .20]), np.array([.045, .034, .024])
BLINDS, CURTAINS, DARK = list(range(12)), list(range(12, 18)), list(range(18, 32)); DAY = BLINDS[:8] + CURTAINS + DARK*2
dice = np.random.default_rng(1928); seeds = itertools.count(1); STATUES = {}
front, east, back, west = (lambda y: at(0, y, 0)), (lambda x: at(x, 0, 1)), (lambda y: at(0, y, 2)), (lambda x: at(x, 0, 3))
ARCH = lambda u, w, z0, tip, n=8: [tuple(q) for q in c.gothic(u, w, z0, tip - w*.72, w*.72, n)]


def _rows():
    """High and low courses in turn, all round the house, counted down from the band."""
    z, k, R = WL[0], 0, [WL[0]]
    while z > DEEP: z -= (.53, .27)[k % 2]; R.append(z); k += 1
    z, k = WL[0], 1
    while z < 15: z += (.53, .27)[k % 2]; R.append(z); k += 1
    return np.array(sorted(R))
ROWS = _rows()
def blocks(u0, u1, z0, z1, d=0., holes=(), **k):
    """Yellow plaster with the lines of large blocks cut into it."""
    if u1 - u0 > .02: fs.wall(u0, u1, z0, z1, d, holes, zs=ROWS, length=(.53, .56), seed=next(seeds), bevel=.0035, sink=.0028, look=lambda n, u, z, r: (YELLOW*(1 + r.normal(0, .006, n))[:, None], np.zeros(n)), deep=.0 if z0 < -1 else None, **k)


def wider(h, o=.012): return [tuple(q) for q in m.grow(h, o)]
def spread(h, o):
    """Wider at the sides and the top, the foot stays."""
    q = np.array(m.grow(h, o)); z = np.array(h)[:, 1].min(); q[q[:, 1] < z + .002, 1] = z; return [tuple(p) for p in q]
def flip(path): return [(x, -y) for x, y in path]
def ledge(path, prof, tone=None, closed=False, **k): moulding(flip(path), prof, closed=closed, stone=60., tint=(WHITE if tone is None else tone)/WHITE, even=.012, **k)
def sheet(u0, u1, z0, z1, d, holes=(), tone=None): g.sheet([(u0, z0), (u1, z0), (u1, z1), (u0, z1)], holes, d, tone=SMOOTH if tone is None else tone)
def sides(): return ((-1, west), (1, east))


# --- small things ---------------------------------------------------------------------------------------------------------------------------------
def light(u, d, z, w=1.1, up=True):
    """A long floodlight on two arms."""
    s = 1 if up else -1; box(u - w/2, u + w/2, d + .13, d + .25, z, z + .075, mat='HeroPaint', tone=STEEL, bevel=.008); box(u - w/2 + .03, u + w/2 - .03, d + .14, d + .24, z + .075, z + .083, mat='HeroPaint', tone=LAMP, bevel=0)
    for q in (-.38, .38): box(u + q*w - .015, u + q*w + .015, d - .02, d + .15, z - .05, z - .02, mat='HeroPaint', tone=LAMP, bevel=0); box(u + q*w - .015, u + q*w + .015, d + .13, d + .16, z - .05, z + .01, mat='HeroPaint', tone=LAMP, bevel=0)
def spot(us, d, z):
    """Small round lamps at the feet of the slim columns."""
    P.turned(us, d, [(.03, z), (.03, z + .05), (.045, z + .06), (.045, z + .17), (.03, z + .19)], 7, True, 'HeroPaint', LAMP)
def slim(us, d, z0, z1, r=.105):
    """Slim round columns with a ringed head."""
    if len(np.atleast_1d(us)): P.turned(us, d, [(r*1.30, z0), (r*1.30, z0 + .05), (r*1.05, z0 + .09), (r, z0 + .12), (r*.95, z1 - .34), (r*1.12, z1 - .33), (r*1.12, z1 - .30), (r*.98, z1 - .29), (r*1.02, z1 - .17), (r*1.25, z1 - .10), (r*1.40, z1 - .09), (r*1.40, z1)], 12, False, tone=WHITE)
def niche(u, w, z0, tip, glass, d, deep=.30, open_=.86, kind=None):
    """A pointed window at the back of a hollow with slanting sides. Returns the hole in the wall."""
    h = ARCH(u, w, z0, glass); o = min((open_ - w)/2, tip - glass); window(h, d - deep + .05, (), (.70,), .065, .060, PLASTIC*dice.uniform(.95, 1.03), kind or DAY); around(h, [(0, -deep - .06), (0, -deep + .06), (o*.35, -deep + .06), (o, .001), (o + .014, .004), (o + .016, -.012)], d, skip_foot=True, tone=SMOOTH*.98); return spread(h, o)
def light3(u, w, z0, z1, d, deep=.18, bar=.76, cols=(.36, .64), kind=None, foot=True):
    """A white plastic window: three lights under a fanlight."""
    h = rect(u, w, z0, z1); window(h, d - deep + .05, cols, (bar,), .070, .075, PLASTIC*dice.uniform(.95, 1.03), kind or DAY, foot=foot); return h
def beads(h, o, d, pitch=.085, size=(.045, .022, .045), foot=True):
    """A row of beads round a frame, o outside its opening."""
    p = np.array(m.grow(h, o)); z = np.array(h)[:, 1].min(); L = []
    for a, b in zip(p, np.roll(p, -1, 0)):
        if foot and abs(a[1] - b[1]) < .01 and a[1] < z + .01: continue
        a, b = [np.array([q[0], max(q[1], z + .05)]) for q in (a, b)]; n = int(np.linalg.norm(b - a)/pitch); L += [a + (b - a)*(i + .5)/n for i in range(n)]
    L = np.array(L); boxes(np.stack([L[:, 0], np.full(len(L), d), L[:, 1]], 1), size, tone=WHITE*.93, bevel=.007)
def brackets(us, d, z0, z1, wide=.19):
    """Scrolled brackets under a cornice."""
    h = z1 - z0; S = [(-.03, z0), (.035, z0), (.075, z0 + .06*h), (.085, z0 + .24*h), (.065, z0 + .40*h), (.085, z0 + .56*h), (.15, z0 + .70*h), (.205, z0 + .80*h), (.205, z1 - .035), (-.03, z1 - .035)]
    for u in us: hotel.side_view([(d + a, b) for a, b in S], u - wide/2, u + wide/2, WHITE); box(u - wide/2 - .03, u + wide/2 + .03, d - .03, d + .245, z1 - .036, z1 + .012, tone=WHITE, bevel=.008)
def along(a, b, pitch): n = max(1, round((b - a)/pitch)); return a + (b - a)*(np.arange(n) + .5)/n


# --- carved masks -----------------------------------------------------------------------------------------------------------------------------------
def inside(Q, poly):
    p = np.array(poly, float); q = np.roll(p, -1, 0); x, y = Q[..., 0][..., None], Q[..., 1][..., None]; hit = (p[:, 1] > y) != (q[:, 1] > y); s = np.where(hit, (q[:, 0] - p[:, 0])*(y - p[:, 1])/np.where(hit, q[:, 1] - p[:, 1], 1) + p[:, 0], 0); return (hit & (x < s)).sum(-1) % 2 == 1
def soft(Q, poly, e):
    """1 inside a slab, falling to nothing over its rim, so that the edge is round and not made of steps."""
    return np.mean([inside(Q + np.array([a, b])*e, poly) for a in (-1, -.5, 0, .5, 1) for b in (-1, -.5, 0, .5, 1)], axis=0)
def face(Q, h, cx, cz, w, hi, smile, whiskers=False):
    """A theatre mask with half shut eyes: h is the ground it grows from."""
    x, z = (Q[..., 0] - cx)/w, (Q[..., 1] - cz)/hi; A = np.stack([np.abs(x), z], -1); q = np.stack([x, z], -1); r = np.sqrt(np.clip(1 - x**2 - (z*np.where(z < 0, .92, .80))**2, 0, 1)); rim = np.clip(r/.50, 0, 1); k = np.where(r > 0, .50 + .34*r**.7, 0); f = lambda *p: np.array(p, float)
    S = lambda line, wd, hh: c.stroke(A, line, wd, hh, .5)
    k = np.where(r > 0, k - .20*S(f((.22, .32), (.46, .38), (.72, .28)), .17, 1.), 0); k = np.maximum(k, S(f((.10, .56), (.40, .66), (.78, .46)), f(.07, .10, .05), .86)); k = np.maximum(k, .76*c.dome(A, (.47, .30), .25, .11, 1., .5)); k = np.maximum(k, S(f((0, .62), (0, .20), (0, -.02)), f(.07, .09, .15), 1.)); k = np.maximum(k, S(f((.10, -.05), (.17, -.02)), .075, .90))
    k = np.maximum(k, .80*c.dome(A, (.55, -.08), .27, .23, 1., .5))
    if smile: mo = f((0, -.52), (.26, -.46), (.50, -.24), (.60, -.02)); k = np.where(r > 0, k - .42*S(mo, f(.18, .17, .10, .03), 1.), k); k = np.maximum(k, S(mo + f(0, -.17), f(.08, .08, .07, .04), .82)); k = np.maximum(k, S(f((0, -.36), (.24, -.31), (.44, -.14)), f(.06, .06, .04), .84))
    else: k = np.where(r > 0, k - .40*c.dome(A, (0, -.42), .20, .17, 1., .5), k); k = np.maximum(k, .80*(np.abs(np.hypot(x/.27, (z + .42)/.24) - 1) < .22))
    if whiskers: k = np.maximum(k, S(f((0, -.11), (.22, -.15), (.44, -.36), (.66, -.30), (.70, -.12), (.56, -.06), (.50, -.17)), f(.08, .12, .11, .09, .07, .06, .04), 1.))
    return np.where(r > 0, np.maximum(np.maximum(k, .3)*rim, h*(rim < .8)), h)
def carving(u, zc, d, kind, w=3.5, step=.019):
    """One of the baked-clay reliefs: slabs of uneven outline with a mask, instruments, scrolls and pages."""
    s = -1 if kind == 'leaf' else 1; k = w/3.5; R = lambda *p: np.array(p, float)*k + (u, zc); r = np.random.default_rng({'leaf': 1, 'laugh': 2, 'tar': 3, 'drum': 4, 'harp': 5}[kind]); L = lambda *p: np.array(p, float)*k + (u, zc)
    left, right = {'leaf': ([(-1.75, -.42), (-.6, -.36), (-.5, .53), (-1.68, .52)], [(.5, -.44), (1.72, -.46), (1.78, .5), (1.2, .54), (.45, .52)]), 'laugh': ([(-1.62, -.46), (-.15, -.62), (-.2, .56), (-.75, .66), (-1.25, .80), (-1.72, .72)], [(.80, -.60), (1.62, -.58), (1.58, .66), (.76, .62)]),
                   'tar': ([(-1.75, -.62), (-.45, -.60), (-.30, .62), (-1.68, .60)], [(1.02, -.62), (1.72, -.58), (1.72, .56), (1.00, .54)]), 'drum': ([(-1.70, -.60), (-.95, -.62), (-.92, .50), (-1.62, .48)], [(.30, -.40), (1.72, -.34), (1.74, .70), (.36, .66)]), 'harp': ([(-1.72, -.5), (-.5, -.5), (-.5, .55), (-1.70, .60)], [(.55, -.5), (1.68, -.55), (1.72, .55), (.55, .58)])}[kind]
    def f(Q):
        h = np.zeros(Q.shape[:-1]); S = lambda line, wd, hh: c.stroke(Q, line, np.asarray(wd)*k, hh, .5)
        for p, e in ((left, .42), (right, .46)): h = np.maximum(h, e*soft(Q, R(*p), .022)**.6)
        on = h > 0; cut = lambda line, wd, dd: np.where(on, h - dd*S(line, wd, 1.), h)
        if kind == 'leaf':
            for x in (-1.45, -1.20): h = cut(L((x, -.5), (x + .06, .6)), .030, .22)
            for x in (-1.0, -.75): h = np.where(on, np.maximum(h, S(L((x, -.4), (x + .25, .5)), .05, .60)), h)
            h = np.where(on, np.maximum(h, S(c.curl(np.array([.92, -.16])*k + (u, zc), .20*k, 180, 1.3, 24), .050, .70)), h); h = np.where(on, np.maximum(h, S(L((.60, -.40), (.85, .08), (1.2, .30), (1.7, .28)), .06, .64)), h); h = np.where(on, np.maximum(h, S(L((1.2, .55), (1.24, .0), (1.12, -.45)), .055, .66)), h); h = np.where(on, np.maximum(h, S(L((1.42, .20), (1.55, -.45)), .10, .62)), h)
        if kind == 'laugh':
            h = np.where(on, np.maximum(h, S(L((-1.62, .30), (-1.2, .34), (-.70, .26)), .07, .66)), h); h = np.where(on, np.maximum(h, S(L((-1.55, -.32), (-1.10, -.14), (-.85, .12), (-.80, .24)), .075, .68)), h); h = np.where(on, np.maximum(h, S(c.curl(np.array([-1.28, .06])*k + (u, zc), .19*k, 90, 1.2, 22), .052, .70)), h)
            for x in (-.62, -.50): h = cut(L((x, .2), (x, .7)), .026, .2)
            for x in (1.08, 1.18): h = cut(L((x, -.6), (x - .02, .6)), .026, .24)
            h = np.maximum(h, S(L((-.35, .60), (.6, .56), (1.38, .56)), .075, .74)); h = np.maximum(h, .80*c.dome(Q, tuple(np.array([1.48, .62])*k + (u, zc)), .16*k, .20*k, 1., .4))
        if kind == 'tar':
            for z in (.44, .25): h = cut(L((-1.75, z), (-.4, z + .02)), .022, .2)
            for x in (-1.42, -1.27, -1.06): h = np.where(on, np.maximum(h, S(L((x, -.55), (x + .03, .58)), .040, .62)), h)
            h = np.where(on, np.maximum(h, S(c.arc(tuple(np.array([-1.05, .28])*k + (u, zc)), .78*k, -100, 0, 20), .045, .66)), h); h = np.where(inside(Q, R((-.42, .28), (.42, .34), (.40, .72), (-.40, .70))), .74, h)
            for x in (-.22, .02, .24):
                for z in (.42, .58): h = np.maximum(h, S(c.curl(np.array([x, z])*k + (u, zc), .07*k, 0, 1.1, 14), .026, .92))
            h = np.where(on, np.maximum(h, S(L((1.45, -.45), (1.43, .52)), .055, .72)), h); h = np.maximum(h, .78*c.dome(Q, tuple(np.array([1.42, -.34])*k + (u, zc)), .19*k, .19*k, 1., .5)*on)
            for z in (.18, .30, .42): h = np.where(on, np.maximum(h, S(L((1.25, z), (1.66, z + .02)), .030, .70)), h)
        if kind == 'drum':
            h = np.maximum(h, .85*c.dome(Q, tuple(np.array([-1.18, .30])*k + (u, zc)), .15*k, .20*k, 1., .5)); h = np.where(on, np.maximum(h, S(L((-1.30, -.55), (-1.22, .05)), .10, .66)), h); h = np.where(on, np.maximum(h, S(L((-1.08, -.55), (-1.12, .05)), .08, .62)), h)
            for z in (.52, .40): h = np.where(on, np.maximum(h, S(L((.45, z), (1.70, z + .04)), .042, .68)), h)
            for x in (.72, 1.56): h = np.where(on, np.maximum(h, S(L((x, -.36), (x, .40)), .050, .66)), h)
            h = np.where(inside(Q, R((.82, -.28), (1.46, -.26), (1.46, .30), (.82, .28))), .26, h); h = np.where(inside(Q, R((-.36, .40), (.34, .44), (.36, .86), (-.30, .82))), .72, h)
            for z in (.54, .68): h = np.where(inside(Q, R((-.36, .40), (.34, .44), (.36, .86), (-.30, .82))), h - .25*S(L((-.4, z), (.4, z + .03)), .03, 1.), h)
        if kind == 'harp':
            for i in range(6): x = -1.5 + .16*i; h = np.where(on, np.maximum(h, S(L((x, -.45), (x + .05, .15 + .06*i)), .022, .62)), h)
            h = np.where(on, np.maximum(h, S(L((-1.6, -.45), (-1.62, .2), (-1.2, .45), (-.6, .5)), .06, .70)), h)
            for i in range(4): h = cut(L((.6, -.32 + .22*i), (1.7, -.34 + .22*i)), .025, .22)
        h = np.where(h > 0, h + .035*np.sin(Q[..., 0]*23 + 3*np.sin(Q[..., 1]*9))*np.sin(Q[..., 1]*27), h)          # hand-worked clay
        cx, cz, w_, hi = {'leaf': (-.02, -.12, .57, .68), 'laugh': (.28, -.14, .65, .78), 'tar': (.02, -.20, .64, .74), 'drum': (-.26, -.14, .57, .70), 'harp': (0., -.12, .60, .70)}[kind]
        h = face(Q, h, u + cx*k, zc + cz*k, w_*k, hi*k, kind in ('laugh', 'harp'), kind in ('tar', 'drum'))
        if kind == 'leaf':
            for a in range(7): e = np.array([(-.38 + .13*a), .50 + .07*np.sin(a*2.)]); h = np.maximum(h, .92*c.dome(Q, tuple(e*k + (u, zc)), .085*k, .06*k, 1., .5))
        return h
    c.relief(u - 1.95*k, u + 1.95*k, zc - 1.05*k, zc + 1.0*k, f, d, .25, step, tone=BAKED, dark=.80, sink=.03)


# --- the body, ledges and the entablature -----------------------------------------------------------------------------------------------------------
def outline():
    """Top of the walls as a plan, from the back of the left side round the front to the back of the right side."""
    a, b = AX - HW, AX + HW; h, k = AX - HB, AX + HB; p, q = AX - MID, AX + MID
    y = BY + .015; return [(a, y), (a, YE), (a - OUT, YE), (a - OUT, YS), (a, YS), (a, WY), (h, WY), (h, YB), (p, YB), (p, YM), (q, YM), (q, YB), (k, YB), (k, WY), (b, WY), (b, YS), (b + OUT, YS), (b + OUT, YE), (b, YE), (b, y)]
CORNICE = [(-.25, BEAM), (.02, BEAM), (.02, BRACKET[0] - .10), (.06, BRACKET[0] - .08), (.06, BRACKET[0] - .02), (.025, BRACKET[0]), (.025, SOFFIT), (.27, SOFFIT + .02), (.27, SOFFIT + .06), (.31, SOFFIT + .10), (.345, SOFFIT + .155), (.44, LIP + .02), (.46, LIP + .03), (.46, TOP - .02), (0., TOP)]
def lip(z0, z1, out): h = z1 - z0; return [(0, z0), (out*.45, z0), (out*.45, z0 + h*.25), (out*.60, z0 + h*.40), (out, z0 + h*.52), (out, z1 - .012), (0, z1)]
def cornice():
    path = outline(); ledge(path, CORNICE)
    for (x0, y0), (x1, y1) in zip(path[:-1], path[1:]):
        l = np.hypot(x1 - x0, y1 - y0)
        if l < 1.: continue
        with P.side((x0, y0), (x1, y1)): brackets(along(.05, l - .05, .69), .025, *BRACKET)
    i = c.inset(c.closed(path), .03); court = [(COURT[0], COURT[2]), (COURT[1], COURT[2]), (COURT[1], COURT[3]), (COURT[0], COURT[3])]
    n0, n1, ny = NOTCH; L = [tuple(q) for q in i[:len(path)]] + [(n1, BY), (n1, ny), (n0, ny), (n0, BY)]; L[0], L[len(path) - 1] = (L[0][0], BY), (L[len(path) - 1][0], BY); P.deck(L, TOP + .003, METAL*.8, 'HeroRoof', holes=[court])
def plinth(path): ledge(path, [(0, DEEP), (.07, DEEP), (.07, PLINTH - .06), (0, PLINTH)], tone=np.array([.30, .285, .26]))
def corner(x, y, sx, sy, z0, z1, tone=None, e=.03):
    """A post inside a corner of the walls, so that no look slips through the joint."""
    x0, x1 = sorted((x - sx*e, x - sx*(e + .22))); y0, y1 = sorted((y - sy*e, y - sy*(e + .22))); box(x0, x1, -y1, -y0, z0, z1, tone=(YELLOW if tone is None else tone)*.6, bevel=0)


# --- wings ------------------------------------------------------------------------------------------------------------------------------------------
def tall_frame(u):
    """Windows of two storeys in one carved frame, a yellow field between them, balusters under the lower one."""
    h = rect(u, 1.60, 1.95, 8.52); around(h, [(0, -.30), (0, .035), (.045, .035), (.055, .015), (.075, .015), (.085, .030), (.215, .030), (.225, .060), (.275, .075), (.30, .075), (.30, 0)], 0., tone=WHITE); beads(h, .15, .036)
    e = -.20; W1, W0 = (6.52, 8.40), (2.90, 4.70); Y = rect(u, 1.22, 5.22, 6.10); hs = [light3(u, 1.46, a, b, e + .10, kind=DAY, bar=.76) for a, b in (W1, W0)]
    B = rect(u, 1.46, 1.95, 2.80); g.sheet(rect(u, 1.64, 1.94, 8.56), [wider(q, .010) for q in hs] + [Y, B], e + .06, tone=WHITE)
    for q in hs: around(q, [(0, -.20), (0, .0), (.035, .0), (.045, -.03)], e + .10, skip_foot=False, tone=WHITE)
    around(Y, [(0, -.05), (0, .025), (.05, .025), (.06, 0)], e + .06, skip_foot=False, tone=WHITE); g.sheet(wider(Y, .02), [], e + .015, tone=SMOOTH)
    around(B, [(0, -.10), (0, 0)], e + .06, skip_foot=False, tone=WHITE); g.sheet(wider(B, .02), [], e - .035, tone=WHITE*.8); box(u - .80, u + .80, e, e + .16, 2.806, 2.895, tone=WHITE, bevel=.012); box(u - .72, u + .72, e - .03, e + .08, 1.96, 2.06, tone=WHITE, bevel=.01)
    P.balusters(along(u - .73, u + .73, .155), e + .02, 2.055, 2.805, 8, .80, WHITE); box(u - 1.12, u + 1.12, -.32, .095, 1.84, 1.955, tone=WHITE, bevel=.012); return spread(h, .02)
def wing(s):
    X = lambda o: AX + s*o; R = lambda a, b: tuple(sorted((X(a), X(b))))
    with front(WY):
        a, b = R(HB - .3, HW); H = [tall_frame(X(o)) for o in FRAMES]; blocks(a, b, DEEP, WL[0] + .06, 0., H, core=(.3 if s > 0 else .02, .02 if s > 0 else .3))
        sheet(*R(HB - .3, HW - .30), WL[1] - .06, WL[2] + .06, -.02); p, q = R(HB, PIL[0] - .02); sw.band(p, q, (WL[1] + WL[2])/2, -.02, .250, .235, WHITE); p, q = R(PIL[1], END); sw.band(p, q, (WL[1] + WL[2])/2, -.02, .250, .235, WHITE)
        for p, q in (PIL, (END, HW)): u, v = R(p, q); box(u, v - (.0 if s < 0 else .0), -.32, .02, WL[1] - .04, WL[2] + .04, tone=WHITE, bevel=0); box(u, v, -.32, .012, WL[3] - .04, BEAM + .04, tone=WHITE, bevel=0)
        U = [X(FIRST + STEP*i) for i in range(11)]; z = WL[3] - .02; N = [niche(u, .64, z, WNICHE, WGLASS, -.12) for u in U]; p, q = R(HB - .3, PIL[0] + .05); sheet(p, q, z, BEAM + .10, -.12, N); box(p, q, -.62, -.0, z - .15, z + .002, tone=WHITE, bevel=0)
        C = np.array([X(FIRST + STEP*(i + .5)) for i in range(11)]); slim(C, -.085, WL[3] - .012, BEAM + .01); spot(C + .11, .06, WL[3] - .01)
        p, q = R(PIL[1] - .05, END + .05); sheet(p, q, WL[3] - .05, BEAM + .10, -.06); carving((p + q)/2 + .02, 11.52, -.06, 'drum' if s < 0 else 'harp', 3.35); light(X(30.9), -.04, 12.42); light(X(32.8), -.04, 12.42); light(X(30.9), -.04, 10.50); light(X(32.8), -.04, 10.50)
        for o in (16.2, 21.4, 26.0, 31.8): light(X(o), .06, WL[0] + .02, 1.25)
        x = X(PIPE); m.tube([(x, .10, 1.2), (x, .10, BRACKET[0] - .55)], .058, 9, 'HeroPaint', METAL*1.2); P.turned(x, .13, [(.07, BRACKET[0] - .58), (.17, BRACKET[0] - .24), (.17, BRACKET[0] - .14)], 4, True, 'HeroPaint', METAL*1.2)
        for z in (2.6, 5.0, 7.4, 11.2): box(x - .075, x + .075, -.02, .165, z, z + .04, mat='HeroPaint', tone=METAL, bevel=.004)
def side(s, W):
    """The long sides. The left one is seen in a photograph as far as its second column; the rest goes on like that, and the right one is its mirror image."""
    x = AX + s*HW; F = lambda y: s*y; R = lambda a, b: tuple(sorted((F(a), F(b)))); Y = [YS + .425 + SPAN*i for i in range(BAYS + 1)]; M = [(a + b)/2 for a, b in zip(Y[:-1], Y[1:])]; e = (.02, .02)
    with W(x):
        blocks(*R(WY, YS), DEEP, WL[0] + .06, 0., core=e); blocks(*R(YE, BY), DEEP, WL[0] + .06, 0., core=e); H = []
        for u in map(F, M):
            for z0, z1, t in ((5.95, 8.30, .74), (2.10, 4.80, .72)): h = light3(u, 2.30, z0, z1, 0., .26, t, (.335, .665)); around(h, [(0, -.30), (0, .02), (.10, .02), (.11, 0)], 0., skip_foot=False, tone=WHITE); H.append(wider(h)); box(u - 1.30, u + 1.30, -.05, .13, z0 - .16, z0 - .07, tone=WHITE, bevel=.012)
        sheet(*R(YS, YE), DEEP, WL[0] + .06, 0., H); sw.shaft([F(y) for y in Y], .13, PLINTH - .02, WL[0] + .02, .30, WHITE, high=.92, plinth=.25, flare=.32, head=1.46, lace=(0, 1, 3)); [box(F(y) - .47, F(y) + .47, -.05, .62, DEEP, PLINTH - .015, tone=np.array([.30, .285, .26]), bevel=.015) for y in Y]
        for y in (WY + 1.6, *M[::3]): light(F(y), .06 if y < YS else OUT + .06, WL[0] + .02, 1.25)
        for a, b, d in ((WY, YS, 0.), (YS, YE, OUT), (YE, BY, 0.)):          # the plain band and the storey over it
            a_, b_ = (a, b) if d else (a, b + .06) if a == WY else (a - .06, b); sheet(*R(a_, b_), WL[1] - .06, WL[2] + .06, d - .02)
            if d: continue
            u, v = R(a_, b_); sheet(u, v, WL[3] - .05, BEAM + .10, d - .06)
            for p in ((WY, WY + .34),) if a == WY else (): box(*R(*p), -.30, .012, WL[3] - .04, BEAM + .04, tone=WHITE, bevel=0)
            if a == WY: k = F(-20.52); carving(k, 11.52, d - .06, 'tar' if s < 0 else 'leaf', 2.66); [light(k + q, -.04, z, 1.15) for q in (-.72, .72) for z in (12.38, 10.50)]
    with W(x + s*OUT):
        z = WL[3] - .02; N = [niche(F(y) + q*WIN, .62, z, WNICHE + .02, WGLASS, -.12, kind=BLINDS + DARK*2 + CURTAINS) for y in M for q in (-1, 1)]; sheet(*R(YS, YE), z, BEAM + .10, -.12, N); box(*R(YS + .01, YE - .01), -OUT - .1, 0., z - .15, z + .002, tone=WHITE, bevel=0)
        for y in Y: sw.trellis(F(y), .70, WL[3] - .01, BEAM + .01, -.055, 5, WHITE, wide=.060)
        C = np.array([F(y) + q for y in M for q in (-1.18, 0., 1.18)]); slim(C, -.085, WL[3] - .012, BEAM + .01); spot(C[1::3] + .13, .06, WL[3] - .01); spot(np.array([F(y) for y in Y]), .08, WL[3] - .01)
    for y, k in ((YS, 0), (YE, 2)):                       # the short faces where it steps forward
        with at(0, y, k):
            f = 1 if k == 0 else -1; u, v = sorted((f*(x - s*.3), f*(x + s*OUT))); sheet(u, v, WL[1] - .06, WL[2] + .06, -.02); sheet(u, v, WL[3] - .05, BEAM + .10, -.02); u, v = sorted((f*(x + s*(OUT - .07)), f*(x + s*(OUT + .010)))); box(u, v, -.10, .010, WL[3] - .04, BEAM + .04, tone=WHITE, bevel=0)
    a, b = sorted((x - s*.4, x + s*(OUT - .005))); box(a, b, -YE + .01, -YS - .01, WL[0] + .012, WL[1] - .02, tone=WHITE*.97, bevel=0)          # its under side
    for y, k in ((WY, -1), (BY, 1)): corner(x, y, s, k, DEEP, WL[2]); corner(x, y, s, k, WL[2] - .1, TOP - .06, e=.09)
    for y, k in ((YS, -1), (YE, 1)): corner(x + s*OUT, y, s, k, WL[1] - .02, WL[2]); corner(x + s*OUT, y, s, k, WL[2] - .1, BEAM + .3, e=.16)
def ledges():
    """Foot and ledges, each one line round all corners."""
    T = outline(); L, Rr = T[:7], T[13:]; L[0], Rr[-1] = (L[0][0], BY - .01), (Rr[-1][0], BY - .01); L[-1] = (AX - HB + .1, WY); Rr[0] = (AX + HB - .1, WY)
    for q in (L, Rr): ledge(q, lip(WL[0], WL[1], .13)); ledge(q, lip(WL[2], WL[3], .12))
    a, b = AX - HW, AX + HW; plinth([(a, BY - .01), (a, WY), (AX - HB + .1, WY)]); plinth([(AX + HB - .1, WY), (b, WY), (b, BY - .01)])
    p = [(AX - PORCH, YB + .1), (AX - PORCH, WY), (AX + PORCH, WY), (AX + PORCH, YB + .1)]; ledge(p, lip(PL[0], PL[1], .11)); ledge(p, lip(PL[2], PL[3], .11)); ledge(p, [(0, 6.42), (.06, 6.42), (.08, 6.50), (.08, 6.56), (0, 6.58)]); ledge(p, [(0, 12.70), (.05, 12.70), (.06, 12.86), (.13, 12.98), (.16, 13.02), (.16, 13.10), (0, 13.13)])


# --- the middle block -------------------------------------------------------------------------------------------------------------------------------
def block():
    for s, W in sides():
        X = lambda o: AX + s*o; R = lambda a, b: tuple(sorted((X(a), X(b)))); F = lambda y: s*y
        with front(YB): blocks(*R(PORCH, HB), DEEP, BEAM + .10, 0., core=(.02, .02)); light(X(11.9), .02, BEAM - .20, 1.3); light(X(9.6), .02, BEAM - .20, 1.3)
        with W(X(HB)): blocks(*tuple(sorted((F(WY + .3), F(YB)))), DEEP, BEAM + .10, 0., core=(.02, .02))
        with (east if s < 0 else west)(X(PORCH)):            # the cheek of the porch
            f = -s; H = []
            for z0, z1, rows in ((2.80, 9.07, (.25, .50, .755)), (10.58, 12.44, (.70,))): h = rect(f*-24.12, 1.36, z0, z1); window(h, -.10, (.5,), rows, .07, .085, PLASTIC, DARK[4:] + BLINDS[:3]); around(h, [(0, -.24), (0, .03), (.10, .03), (.12, .055), (.17, .055), (.17, 0)], 0., skip_foot=False, tone=WHITE); H.append(wider(h))
            u, v = sorted((f*YB, f*(WY + .3))); sheet(u, v, FLOOR - .3, CEIL + .12, 0., H); u, v = sorted((f*(YB + .06), f*(WY - .04))); sw.band(u, v, (PL[1] + PL[2])/2, 0., .225, .214, WHITE)
        corner(X(HB), YB, s, -1, DEEP, BEAM + .3); corner(X(PORCH), YB, -s, -1, FLOOR - .3, CEIL)
    with front(YCOL): sw.shaft([AX + PITCH*(i - 2.5) for i in range(6)], 0., FLOOR - .004, BEAM + .015, SHAFT, WHITE, high=1.24, fine=(5, 4)); [light(AX + PITCH*(i - 2.5), .38, BEAM + .05, 1.0) for i in range(6)]
    back_wall()
    box(AX - MID + .01, AX + MID - .01, -YB - .20, -YM - .01, BEAM + .006, BEAM + .30, tone=WHITE*.97, bevel=0); box(AX - PORCH + .0, AX + PORCH, -YB - .21, -YB + .02, BEAM + .009, CEIL + .1, tone=WHITE*.97, bevel=0)          # the beam from below and behind
    P.deck([(AX - PORCH - .1, YB + .1), (AX + PORCH + .1, YB + .1), (AX + PORCH + .1, WY + .1), (AX - PORCH - .1, WY + .1)], CEIL, SMOOTH*.95, up=False)
    for i in range(4): x = AX + PITCH*(i - 1.5); box(x - .22, x + .22, -WY - .05, -YB - .10, 12.84, CEIL + .06, tone=WHITE, bevel=.012); [box(x + t*.24 - .05, x + t*.24 + .05, -WY, -YB - .15, 12.98, CEIL + .05, tone=WHITE, bevel=.02) for t in (-1, 1)]
    for i in range(5): x = AX + PITCH*(i - 2); box(x - .26, x + .26, 24.0, 24.16, CEIL - .11, CEIL + .01, mat='HeroPaint', tone=WHITE*.8, bevel=.01)
def double(u, z0, z1, bars):
    """Two tall lights with a white pier between them in one frame."""
    H = []
    for s in (-1, 1): h = rect(u + s*.595, .80, z0, z1); window(h, -.11, (), bars, .055, .06, PLASTIC*dice.uniform(.95, 1.03), DARK[4:]*2 + BLINDS + CURTAINS); H.append(wider(h, .010)); around(h, [(0, -.19), (0, .02), (.035, .02), (.045, .0)], .03, skip_foot=False, tone=WHITE)
    return H
def back_wall():
    with front(WY):
        a, b = AX - PORCH, AX + PORCH; H = []
        for i in range(5):
            u = AX + PITCH*(i - 2); door_ = 0 < i < 4; hi = rect(u, 2.32, PL[3] - .02, 12.66); lo = rect(u, 2.28, 6.55, PL[0] + .03)
            for h, (z0, z1), bars in ((hi, (10.58, 12.42), ()), (lo, (6.62, 9.17), (.60,))):
                g.sheet(h, double(u, z0, z1, bars), .03, tone=WHITE); around(rect(u, 2.10, h[0][1], h[2][1] - (.10 if h is hi else .0)), [(0, .0), (0, .055), (.05, .055), (.06, .075), (.11, .075), (.11, 0)] if h is hi else [(0, 0), (0, .057), (.09, .057), (.09, 0)], .0, tone=WHITE); box(u - .13, u + .13, .02, .085, h[0][1], h[2][1] - .035, tone=WHITE, bevel=.02); H.append(h)
                if h is lo: box(u - .19, u + .19, .02, .115, h[2][1] - .30, h[2][1] - .02, tone=WHITE, bevel=.03)
            if door_: H.append(door(u))
            else:
                h = light3(u, 1.48, 2.90, 4.92, 0., .20, .74, (.31, .69), DARK); around(h, [(0, -.24), (0, .02), (.05, .02), (.06, 0)], 0., skip_foot=False, tone=WHITE); H.append(wider(h)); box(u - .87, u + .87, -.02, .20, 2.72, 2.83, tone=WHITE, bevel=.015); box(u - .87, u + .87, -.02, .17, FLOOR + .25, FLOOR + .36, tone=WHITE, bevel=.015); sheet(u - .85, u + .85, FLOOR + .3, 2.76, .012, tone=WHITE*.85); P.balusters(along(u - .86, u + .86, .165), .09, FLOOR + .355, 2.725, 8, .85, WHITE)
        rects = [h for h in H]; sheet(a - .1, b + .1, FLOOR - .3, CEIL + .12, 0., rects)
        sw.band(a, b, (PL[1] + PL[2])/2, 0., .225, .214, WHITE)
        for i in range(4):                                # thin white lines round the yellow fields between the windows
            u = AX + PITCH*(i - 1.5); w = PITCH - 2.28
            for s in (-1, 1): box(u + s*(w/2 - .045) - .02, u + s*(w/2 - .045) + .02, -.01, .022, 6.57, PL[0] + .01, tone=WHITE, bevel=.004)
            box(u - w/2 + .06, u + w/2 - .06, -.01, .020, PL[0] - .10, PL[0] - .06, tone=WHITE, bevel=.004)
        for i in (1, 2): u = AX + PITCH*(i - 1.5); box(u - .30, u + .30, 0., .05, 3.42, 3.88, mat='HeroWood', tone=WOOD*1.5, bevel=.012); box(u - .25, u + .25, .045, .056, 3.47, 3.83, mat='HeroPaint', tone=WHITE*.9, bevel=0); [box(u - .19 + .02*k, u + .19 - .03*k, .055, .058, 3.76 - .07*k, 3.785 - .07*k, mat='HeroPaint', tone=LAMP*.5, bevel=0) for k in range(4)]
def door(u):
    """A dark carved door in a stepped white frame, with a yellow field over it."""
    h = rect(u, 1.90, FLOOR, 5.76); around(h, [(0, -.10), (0, .02), (.015, .035), (.20, .035), (.205, .060), (.245, .070), (.255, .10), (.30, .10), (.30, 0)], 0., tone=WHITE); beads(h, .11, .044, .10, (.075, .028, .05))
    D, Y = rect(u, 1.50, FLOOR, 4.90), rect(u, 1.38, 5.10, 5.62); g.sheet(rect(u, 1.94, FLOOR, 5.80), [D, Y], -.06, tone=WHITE); around(D, [(0, -.36), (0, .02), (.05, .02), (.06, 0)], -.06, tone=WHITE); around(Y, [(0, -.06), (0, .02), (.05, .02), (.06, 0)], -.06, skip_foot=False, tone=WHITE); g.sheet(wider(Y, .02), [], -.105, tone=SMOOTH)
    z = 4.18; e = -.34; window(rect(u, 1.50, z, 4.90), e, (), (), .10, .06, WOOD, DARK[4:]); box(u - .75, u + .75, e - .06, e + .03, z - .05, z + .06, mat='HeroWood', tone=WOOD, bevel=.012)
    for s in (-1, 1):
        q = u + s*.375; G = [rect(q, .44, 3.52, 3.98), rect(q, .44, 2.92, 3.38), rect(q, .44, 2.34, 2.78)]
        c.plate(rect(q, .735, FLOOR + .012, z - .045), G, e - .06, e, .010, 'HeroWood', WOOD, back=False)
        for p in G: m.flat(wider(p, .03), e - .035, 'HeroPane', (.8,)*3, uv=np.array([[(5.03 + i)/8, (2.03 + j)/4] for i, j in ((0, 0), (.9, 0), (.9, .9), (0, .9))])); around(p, [(-.0, .0), (.0, .014), (.03, .014), (.035, 0)], e, 'HeroWood', skip_foot=False, tone=WOOD*1.3)
        box(q - .24, q + .24, e - .01, e + .022, FLOOR + .10, FLOOR + .48, mat='HeroWood', tone=WOOD*1.25, bevel=.012)
    m.tube([(u - .05, e + .06, 2.55), (u - .05, e + .06, 2.95)], .013, 7, 'HeroGold', np.array([.45, .30, .11])); m.tube([(u + .05, e + .06, 2.55), (u + .05, e + .06, 2.95)], .013, 7, 'HeroGold', np.array([.45, .30, .11])); box(u - .014, u + .014, e - .02, e + .025, FLOOR + .012, z - .045, mat='HeroWood', tone=WOOD, bevel=.004)
    sheet(u - .80, u + .80, FLOOR - .1, 4.95, e - .075, tone=WOOD*.4); return wider(h, .02)


# --- the storey over the columns ----------------------------------------------------------------------------------------------------------------------
CROWN = [(0, 0), (.035, 0), (.035, .48), (.06, .50), (.06, .56), (.09, .60), (.20, .74), (.36, .87), (.46, .925), (.52, .93), (.54, .945), (.54, 1.13), (0, 1.155)]
def attic():
    z0 = TOP - .02; h0, h1 = AX - HA, AX + HA; e = LOWER
    end = [(h0, YA), (h1, YA), (h1, YT), (h0, YT)]; mid = [(AX - MID, YA2), (AX + MID, YA2), (AX + MID, YT - .5), (AX - MID, YT - .5)]
    ledge(end, [(o, FRIEZE - e + z) for o, z in CROWN], closed=True); ledge(mid, [(o, FRIEZE + z) for o, z in CROWN], closed=True); hotel.flat_roof(end, ATOP - e - .25, PARA - e, SMOOTH, METAL*.8, .22); hotel.flat_roof(mid, ATOP - .10, PARA, SMOOTH, METAL*.8, .22)
    P.skin(end, [(0, ATOP - e - .02, SMOOTH), (0, PARA - e, SMOOTH)], closed=True, step=9.); P.skin([mid[1], mid[2], mid[3], mid[0]], [(0, FRIEZE - e, SMOOTH), (0, FRIEZE + .02, SMOOTH)], step=9.); P.skin(mid, [(0, ATOP - .02, SMOOTH), (0, PARA, SMOOTH)], closed=True, step=9.)
    ledge([(h0, YT), (h0, YA), (AX - MID - .02, YA)], lip(z0, z0 + .21, .06)); ledge([(AX + MID + .02, YA), (h1, YA), (h1, YT)], lip(z0, z0 + .21, .06))
    for s, W in sides():
        X = lambda o: AX + s*o; R = lambda a, b: tuple(sorted((X(a), X(b))))
        with front(YA): sheet(*R(MID - .3, HA), z0 - .05, FRIEZE - e + .1, 0.); box(*R(HA - .52, HA), -.20, .028, z0, FRIEZE - e + .05, tone=WHITE, bevel=0); k = X((MID + HA - .52)/2); carving(k, 15.72, 0., 'leaf' if s < 0 else 'laugh', 3.5); [light(k + q, .02, z, 1.2) for q in (-.95, .95) for z in (16.74, 14.70)]
        with W(X(HA)): u, v = sorted((s*YA, s*YT)); sheet(u, v, z0 - .05, FRIEZE - e + .1, 0.); u, v = sorted((s*YA, s*(YA + .52))); box(u, v, -.20, .028, z0, FRIEZE - e + .05, tone=WHITE, bevel=0)
        with W(X(MID)): u, v = sorted((s*YA2, s*(YA + .1))); sheet(u, v, z0 - .05, FRIEZE - e + .001, 0., tone=WHITE)
        corner(X(HA), YA, s, -1, z0, FRIEZE - e + .3); corner(X(MID), YA2, s, -1, z0, SILL - .1); corner(X(HA), YT, s, 1, z0, FRIEZE - e + .3)
    with back(YT): sheet(-h1, -h0, z0 - .05, FRIEZE - e + .1, 0.)
    with front(YA2):
        a, b = AX - MID, AX + MID; sheet(a, b, z0 - .05, SILL - .02, .0, tone=WHITE); ledge([(a - .004, 0.), (b + .004, 0.)], lip(SILL - .10, SILL, .05), caps=True); box(a + .01, b - .01, -.60, .0, SILL - .096, SILL - .003, tone=WHITE, bevel=0); B = [AX + PITCH*(i - 2) for i in range(5)]
        N = [niche(u + q*WIN, .60, SILL - .02, NICHE, GLASS, -.12, kind=DARK*2 + BLINDS[:6] + CURTAINS) for u in B for q in (-1, 1)]; sheet(a, b, SILL - .02, FRIEZE + .1, -.12, N)
        for i in range(6): sw.trellis(min(max(AX + PITCH*(i - 2.5), a + LAT/2), b - LAT/2), LAT, SILL - .004, FRIEZE + .01, -.055, 5, WHITE, wide=.066)
        C = np.array([u + q for u in B for q in (-1.10, 0., 1.10)]); slim(C, -.085, SILL - .006, FRIEZE + .01); spot(C[1::3] + .13, .08, SILL - .005); spot(np.array([AX + PITCH*(i - 2.5) for i in range(6)]), .10, SILL - .005)
    for x, y, z in ((AX - 5, -15.5, 1.5), (AX + 6.5, -14.8, 1.1), (AX + 1, -19, .8)): box(x - .9, x + .9, -y - .6, -y + .6, ATOP - .5, ATOP + z, tone=DULL, bevel=.02); box(x - 1.0, x + 1.0, -y - .7, -y + .7, ATOP + z - .02, ATOP + z + .06, mat='HeroRoof', tone=METAL, bevel=.01)


# --- behind: walls of the courts, the hall, roofs --------------------------------------------------------------------------------------------------------
def plain(path, z0, z1, rows, tone, step=3.4, w=1.5, closed=False):
    """Plain plastered walls with rows of windows, for the courts."""
    H = {}; p = path + path[:1] if closed else path
    for i, (a, b) in enumerate(zip(p[:-1], p[1:])):
        l = np.hypot(b[0] - a[0], b[1] - a[1]); H[i] = []
        with P.side(a, b):
            for u in along(.5, l - .5, step) if l > 2 else ():
                for s, t in rows: h = light3(u, w, s, t, 0., .18, .74, (.5,)); around(h, [(0, -.22), (0, .012), (.05, .012), (.055, 0)], 0., skip_foot=False, tone=tone*1.1); H[i].append(wider(h)); box(u - w/2 - .08, u + w/2 + .08, -.02, .10, s - .10, s - .055, tone=WHITE*.8, bevel=.01)
    P.skin(path, [(0, z0, tone), (0, z1, tone)], H, closed, step=4., high=9., drips=((z1, .3, 2.5),))
def rear():
    n0, n1, ny = NOTCH; x0, x1, y0, y1 = COURT; T = TOP + .003; three = ((2.6, 4.6), (6.4, 8.4), (10.3, 12.2))
    plain([(n1, BY), (n1, ny), (n0, ny), (n0, BY)], DEEP, T, three, DULL); plain([(x0, y0), (x0, y1), (x1, y1), (x1, y0)], DEEP, T, three, DULL, closed=True)
    P.deck([(n0, ny), (n1, ny), (n1, BY), (n0, BY)], .0, SOIL*3, 'HeroStep'); P.deck([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], .0, SOIL*3, 'HeroStep')
    for a, b in ((AX - HW, n0), (n1, AX + HW)): P.skin([(b, BY), (a, BY)], [(0, DEEP, DULL), (0, T, DULL)], step=6., high=9.)
    for x, s in ((n0, 1), (n1, -1)): corner(x, BY, s, 1, DEEP, T - .03)
    x0, x1 = n1 + .12, COURT[0] - .12; W = [(x0, BY - .12), (x0, YT - .3), (x1, YT - .3), (x1, BY - .12)]; body = [(0, T - .1, DULL*1.1), (0, HALL, DULL*1.1)]; P.skin(W, body, closed=True, step=5., high=9.); ledge(W, lip(HALL - .02, HALL + .20, .28), tone=WHITE*.85, closed=True); o = .20
    P.deck([(x0, BY - .12), (x0, YT - .3), (x1, YT - .3), (x1, BY - .12)], HALL + .19, METAL, 'HeroRoof'); mr.hip(x0 - o, x1 + o, YT + .05, BY - .1 + o, HALL + .20, 1.75, METAL, ('s',)); z = TOP - .002; q = .55; a, b = AX - HW, AX + HW
    for r in ((a + q + .5, n1 - .1, WY + q + .35, ny - .1, 1.6, ()), (b - q - .5, COURT[0] + .1, WY + q + .35, COURT[2] - .1, 1.6, ()), (a + q, n0 - .1, WY + q, BY - .1, 1.25, ()), (COURT[1] + .1, b - q, WY + q, BY - .1, 1.15, ()), (COURT[0] - .02, b - q - .6, COURT[3] + .1, BY - .5, 1.05, ('w',))): mr.hip(min(r[0], r[1]), max(r[0], r[1]), r[2], r[3], z, r[4], METAL, r[5])
    for x, y, k in ((-20., -3., 2.2), (-29., 8., 1.9), (24., -9., 2.3), (31., 12., 1.9), (18., 18., 1.9)):          # chimneys
        box(x - .45, x + .45, -y - .3, -y + .3, z - .2, z + k, tone=np.array([.30, .20, .13]), bevel=.015); box(x - .55, x + .55, -y - .4, -y + .4, z + k - .02, z + k + .10, tone=DULL*.8, bevel=.02)


# --- stairs and beds -----------------------------------------------------------------------------------------------------------------------------------
def stairs():
    for i in range(STEPS):
        w = next(k for n, k in SPREAD if i >= n); y = EDGE - TREAD*(STEPS - 1 - i); z = RISE*(i + 1); n = 11
        w -= .006*(i % 2); X = np.linspace(AX - w, AX + w, n + 1); t = GRANITE*dice.uniform(.92, 1.08); zb = DEEP if i == 0 else z - RISE - .03; yb = y + TREAD + .10 if i < STEPS - 1 else WY + .15
        if i == STEPS - 1: box(AX - PORCH - .3, AX + PORCH + .3, -yb, -y - .62, zb, z, mat='HeroStep', tone=t*.95, bevel=0); yb = y + .625
        for a, b in zip(X[:-1], X[1:]): box(a + .002, b - .002, -yb, -y, zb, z, mat='HeroStep', tone=t*dice.uniform(.88, 1.12), bevel=.010)
    for s in (-1, 1):
        X = lambda o: AX + s*o; R = lambda a, b: tuple(sorted((X(a), X(b))))
        for a, b, y0, y1, z in ((9.36, 14.3, EDGE - 1.42, YB + .3, 1.80), (11.12, 17.2, EDGE - 2.78, WY + .3, 1.12), (13.22, 19.5, EDGE - 4.12, WY + .3, .56)):          # beds beside the stairs, their yellow walls and pale rims
            u, v = R(a, b); w = .26; box(u + .08, v - .08, -y1, -y0 - .08, DEEP, z - .22, mat='HeroStep', tone=SOIL, bevel=0)
            for p in ((u, v, -y0 - w, -y0), (u, u + w, -y1, -y0 - w), (v - w, v, -y1, -y0 - w)): box(p[0] + .002, p[1] - .002, p[2] + .002, p[3] - .002, DEEP, z - .07, mat='HeroStep', tone=CURB*dice.uniform(.95, 1.05), bevel=.008); box(p[0] - .03, p[1] + .03, p[2] - .03, p[3] + (.03 if p[0] == u and p[1] == v else -.0305), z - .072, z, mat='HeroStep', tone=CURB*1.25, bevel=.012)


def wings():
    for s, W in sides(): wing(s); side(s, W)
    ledges()
PARTS = {'wings': wings, 'block': block, 'attic': attic, 'cornice': cornice, 'rear': rear, 'stairs': stairs, 'court': court.build}
def build(parts=None):
    for k in parts or [*PARTS, *STATUES]: (PARTS.get(k) or STATUES[k])()


def hull():
    """What cars bump into: the house without its courts, the porch open between solid columns, a slope for the stairs, the monument."""
    B = m.hull_box; a, b = AX - HW - .05, AX + HW + .05; k, l = AX - HB, AX + HB; n0, n1, ny = NOTCH; x0, x1, y0, y1 = COURT; T = TOP
    B(a - .55, n1, WY - .1, ny, DEEP, T + .8); B(a - .55, n0, ny - .5, BY, DEEP, T + .8); B(x0, b + .55, WY - .1, y0, DEEP, T + .8); B(x1, b + .55, y0 - .5, BY, DEEP, T + .8); B(x0 - .5, x1 + .5, y1, BY, DEEP, T + .8); B(n1 - .5, x0 + .5, WY, BY, DEEP, HALL + 1.)
    B(k, l, YA + .2, YT, BEAM, PARA - .2); B(k, AX - PORCH, YB, WY + .5, DEEP, T); B(AX + PORCH, l, YB, WY + .5, DEEP, T); B(AX - MID, AX + MID, YM, WY + .5, BEAM, T)
    for i in range(6): x = AX + PITCH*(i - 2.5); B(x - .42, x + .42, YCOL - .42, YCOL + .42, DEEP, BEAM + .3)
    x, y = MONUMENT; B(x - 1.28, x + 1.28, y - 1.95, y + 1.45, DEEP, 2.95); B(x - .7, x + .7, y - .65, y + .75, 2.5, 5.5); B(x - 2.80, x + 2.80, y - 2.9, y + 2.9, DEEP, .20)
    foot = EDGE - TREAD*(STEPS - 1); q = [w for _, w in SPREAD]; m.hull_prism([(AX - q[2], foot), (AX + q[2], foot), (AX + q[0], EDGE), (AX - q[0], EDGE)], DEEP, [RISE, RISE, FLOOR, FLOOR]); B(AX - q[0], AX + q[0], EDGE - .01, WY + .3, DEEP, FLOOR)
    for s in (-1, 1):
        for a, b, y, z in ((9.36, 14.3, EDGE - 1.42, 1.8), (11.12, 17.2, EDGE - 2.78, 1.12), (13.22, 19.5, EDGE - 4.12, .56)): u, v = sorted((AX + s*a, AX + s*b)); B(u, v, y, WY + .3, DEEP, z)
    court.hull()
