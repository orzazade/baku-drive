"""Ajdarbey Mosque (Əjdərbəy məscidi, Göy məscid): a limestone cube with a tall dome on a ring of windows, a half dome on its south side, a round minaret, a lower wing, halls behind and a carved wall to the street.
Metres: x to the south along the front, y to the east (back), z up from the pavement at the street. Sizes were read from four photographs, README.md says how."""
import numpy as np
from math import sin, cos, pi, tau, hypot, atan2, radians
import mason as m, carve as c, painted as P, hotel as H, blockhouse as bh, bodies as b, girih, fonttext
from curtain import lay as put

XN, XS, YW, YE, TOP = 2.3, 18.1, -18.2, -4.4, 9.7          # the cube, height of its cornice
WN, WY, WE, WTOP = -5.8, -17.3, -7.4, 8.95                # the lower wing
DOME, HALF, MIN = (10.6, -11.2), (18.1, -11.2), (19.54, -2.17)
NF, SF = (-13.7, -32.3), (39.8, -13.4)                     # ends of the street wall
SE_, NE_ = (36.3, -6.2), (-25.4, -6.2)                    # where it meets the halls
FOOT = -3.5
STONE = np.array([.475, .395, .280]); BAND, WARM = STONE*(.88, .80, .70), (.97, .89, .76); WOOD = np.array([.115, .042, .020]); GREEN = np.array([.030, .088, .064]); DARK = np.array([.012, .013, .014]); TEAL = np.array([.055, .135, .130]); IRON = np.array([.030, .030, .032])
RAIN = ((TOP - .5, .9), (14.1, .8), (13.1, .4), (5.4, .5), (21.5, .9), (2.5, .35))
rng = np.random.default_rng(1911)
MASS = [(-25.4, -6.0), (23.0, -5.6), (22.5, 21.3), (-24.4, 22.9), (-34.9, 18.5)]; HALL = [(35.7, -5.6), (22.7, 21.7), (13.5, 17.4), (26.5, -9.9)]; ANNEX = [(26.6, -16.2), (38.0, -12.2), (35.2, -6.6), (23.8, -10.6)]


def tone(k=1., n=None): return STONE*k*rng.uniform(.95, 1.04) if n is None else STONE*k*rng.uniform(.90, 1.07, n)[:, None]


# --- round stone ----------------------------------------------------------------------------------------------------------------------------------------
def shell(at, prof, long=.75, a0=0., a1=tau, mat='HeroStone', col=None, smooth=False, fine=.32, seg=None):
    """A round wall of stones: prof [(radius, height)] going up, each step one course. long: length of a stone (0: a moulding, one tone). seg: number of corners; two walls that meet need the same."""
    prof = np.asarray(prof, float); d = np.diff(prof, axis=0); n = np.stack([d[:, 1], -d[:, 0]], 1); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
    e = np.vstack([n[:1], n[:-1] + n[1:], n[-1:]]); e /= np.linalg.norm(e, axis=1)[:, None]; seg = seg or max(int(np.ceil((a1 - a0)*prof[:, 0].max()/fine)), 6)
    A = np.linspace(a0, a1, seg + 1); base = np.asarray(STONE if col is None else col)
    for i in range(len(d)):
        if long: k = max(1, round((a1 - a0)*max(prof[i, 0], .1)/long)); f = rng.choice([1., .955, 1.04, .91, 1.07], k, p=[.36, .24, .2, .12, .08]); own = f[(((A[:-1] - a0)/(a1 - a0) + rng.random())*k).astype(int) % k]
        else: own = np.full(seg, .98)
        q, z, N = [], [], []
        for j, s in ((i, 0), (i, 1), (i + 1, 1), (i + 1, 0)):
            a = A[s:seg + s]; r, h = prof[j]; w = e[j] if smooth else n[i]; q.append(np.stack([at[0] + r*np.cos(a), at[1] + r*np.sin(a), np.full(seg, h)], 1)); N.append(np.stack([w[0]*np.cos(a), w[0]*np.sin(a), np.full(seg, w[1])], 1)); z.append(np.stack([a*max(prof[i, 0], .6)/2.4, np.full(seg, (h + (r if abs(n[i, 1]) > .8 else 0))/2.4)], 1))
        V, W, U = (np.stack(x, 1).reshape(-1, x[0].shape[1]) for x in (q, N, z)); k = np.arange(seg)[:, None]*4; put(mat, V, W, np.concatenate([k + [0, 1, 2], k + [0, 2, 3]]), U, np.repeat(base*own[:, None], 4, 0))


def courses(r, z0, z1, h=.36): return [(r, z) for z in np.linspace(z0, z1, max(2, round((z1 - z0)/h) + 1))]


# --- lines and plates on any surface --------------------------------------------------------------------------------------------------------------------
def flat(a, d):
    """On a straight wall: s along it from a towards d, z, o outwards."""
    a = np.asarray(a, float); t = np.asarray(d, float) - a; t = t/np.linalg.norm(t); n = np.array([t[1], -t[0]])
    return lambda s, z, o: np.stack(np.broadcast_arrays(a[0] + t[0]*s + n[0]*o, a[1] + t[1]*s + n[1]*o, z), -1)


def tangent(at, r, a):
    """A flat piece before a round wall at the angle a. s runs so that one who looks at it has it from left to right."""
    e, t = np.array([cos(a), sin(a)]), np.array([-sin(a), cos(a)])
    return lambda s, z, o: np.stack(np.broadcast_arrays(at[0] + e[0]*(r + o) + t[0]*s, at[1] + e[1]*(r + o) + t[1]*s, z), -1)


def wrapped(at, line, a):
    """On a round wall whose radius changes with the height."""
    L = np.asarray(line, float)
    def F(s, z, o): r = np.interp(z, L[:, 1], L[:, 0]) + o; g = a + np.asarray(s, float)/np.interp(L[:, 1].mean(), L[:, 1], L[:, 0]); return np.stack(np.broadcast_arrays(at[0] + r*np.cos(g), at[1] + r*np.sin(g), z), -1)
    return F


def ribbon(F, path, w, o0, o1, mat='HeroStone', col=None, shut=False):
    """A bar of the width w along a line (s, z)."""
    p = np.asarray(path, float); q = np.vstack([p, p[:1]]) if shut else p; t = np.diff(q, axis=0); t /= np.maximum(np.linalg.norm(t, axis=1), 1e-9)[:, None]; k = np.stack([-t[:, 1], t[:, 0]], 1)
    e = np.vstack([k[-1:] if shut else k[:1], k]) + np.vstack([k, k[:1] if shut else k[-1:]]); e /= np.linalg.norm(e, axis=1)[:, None]; e /= np.maximum((e*np.vstack([k, k[:1] if shut else k[-1:]])).sum(1), .5)[:, None]
    l, r = q + e*w/2, q - e*w/2; g = lambda v, o: F(v[:, 0], v[:, 1], o); L0, L1, R0, R1 = g(l, o0), g(l, o1), g(r, o0), g(r, o1)
    b.hexa(np.stack([R0[:-1], R0[1:], L0[1:], L0[:-1], R1[:-1], R1[1:], L1[1:], L1[:-1]], 1), mat, np.broadcast_to(tone() if col is None else col, (len(t), 3)))


def plate(F, s0, s1, z0, z1, o0, o1, mat='HeroStone', col=None):
    q = np.broadcast_arrays(*[np.atleast_1d(np.asarray(v, float)) for v in (s0, s1, z0, z1, o0, o1)]); s0, s1, z0, z1, o0, o1 = q
    b.hexa(np.stack([F(s0, z0, o1), F(s1, z0, o1), F(s1, z0, o0), F(s0, z0, o0), F(s0, z1, o1), F(s1, z1, o1), F(s1, z1, o0), F(s0, z1, o0)], 1), mat, np.broadcast_to(tone() if col is None else col, (len(s0), 3)))


def face(F, L, o, mat, col):
    """A flat outline without thickness, seen from outside."""
    L = np.asarray(L, float); V = F(L[:, 0], L[:, 1], o); N = F(0., 0., 1.) - F(0., 0., 0.); n = len(L); T = np.array([[0, i, i + 1] for i in range(1, n - 1)]); g = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])@N; T = np.where((g < 0)[:, None], T[:, ::-1], T)
    put(mat, V, np.tile(N, (n, 1)), T, L/2.4, np.tile(np.asarray(col, float), (n, 1)))


def arch(u, w, z0, spring, top, n=8, point=.30):
    """A pointed arch, from its left foot over the top to the right foot."""
    a = np.linspace(0, pi/2, n + 1); x = np.cos(a); h = (1 - point)*np.sin(a) + point*(1 - x); R = np.stack([u + w/2*x, spring + (top - spring)*h], 1); L = R[:-1][::-1].copy(); L[:, 0] = 2*u - L[:, 0]; return np.concatenate([[(u + w/2, z0)], R, L, [(u - w/2, z0)]])[::-1]


def circle(u, z, r, n=24, a0=0., a1=tau): a = np.linspace(a0, a1, n + 1)[:n if a1 - a0 > 6.28 else n + 1]; return np.stack([u + r*np.cos(a), z + r*np.sin(a)], 1)


def over(F, L, z, o0, o1):
    """The stone over an arch line up to the height z."""
    L = np.asarray(L)[np.r_[True, np.diff(np.asarray(L)[:, 0]) > 1e-6]]; A, B = L[:-1], L[1:]; q = lambda p, h, o: F(p[:, 0], np.broadcast_to(h, len(p)), o)
    b.hexa(np.stack([q(A, A[:, 1], o1), q(B, B[:, 1], o1), q(B, B[:, 1], o0), q(A, A[:, 1], o0), q(A, z, o1), q(B, z, o1), q(B, z, o0), q(A, z, o0)], 1), 'HeroStone', np.tile(tone(), (len(A), 1)))


# --- parts of straight walls ------------------------------------------------------------------------------------------------------------------------------
def opening(u, w, z0, spring, top, cols=(.5,), bars=(.55,), deep=.22, frame=.05, wood=WOOD, point=.30):
    p = [tuple(q) for q in c.closed(arch(u, w, z0, spring, top, 7, point))]
    def lay():
        t = m.TRIM*bh.dice.uniform(.96, 1.03); bh.reveal(p, t, frame, .006 if frame < .1 else .05, deep); m.window(p, -deep, cols, bars, .06, .05, wood, None, .06)
    return H.Cell(p, lay)


def door(u, w, z0, z1, cols=(.5,), bars=(.7,), wood=WOOD): return bh.win(u, w, z0, z1, wood=wood, cols=cols, bars=bars, wide=.05, deep=.24, sill=0., edge=.07, bar=.06)


def crest(L, z, unit=.95, high=.64, thick=.34, back=.06):
    """The row of round teeth with a small point on a closed line."""
    n = len(L)
    for i in range(n):
        p, q = np.array(L[i], float), np.array(L[(i + 1) % n], float); l = np.linalg.norm(q - p); F = flat(p, q); k = max(2, round(l/unit)); w = l/k; plate(F, back + .02, l - back - .02 - thick, z - .02, z + .16, -back - thick - .013, -back + .013)
        for j in range(k):
            u, h = (j + .5)*w, w*.47; e = [(u - h, z + .14), (u + h, z + .14), (u + h*.98, z + .14 + high*.34), (u + h*.80, z + .14 + high*.66), (u + h*.45, z + .14 + high*.88), (u, z + .14 + high), (u - h*.45, z + .14 + high*.88), (u - h*.80, z + .14 + high*.66), (u - h*.98, z + .14 + high*.34)]
            if u - h < back or u + h > l - back: e = [(min(max(s, back + .003), l - back - .003), v) for s, v in e]
            e[:2] = [(v[0], v[1] + .004*(i % 2)) for v in e[:2]]; t = q - p; b.upright(e, p, atan2(t[1], t[0]), back + .001*(j % 2) + .002*(i % 2), back + thick, 'HeroStone', tone(rng.uniform(.93, 1.03)))


def cornice(L, z, out=.30, high=.55): bh.along(L, bh.crown(z - high, high, out), True)
def walls(L, z0, z1, cells=None, course=.36, length=(.5, 1.05)):
    for i in range(len(L)): bh.facade(L[i], L[(i + 1) % len(L)], z0, z1, (cells or {}).get(i, ()), course=course, length=length, bevel=.0025)


def square(at, h): x, y = at; return [(x - h, y - h), (x + h, y - h), (x + h, y + h), (x - h, y + h)]


def cube():
    L = [(XN, YW), (XS, YW), (XS, YE), (XN, YE)]; mid = (XS - XN)/2 + .3; east = [opening(u, .8, 6.1, 7.0, 7.7) for u in (4., 7.9, 11.8)]
    west = [door(mid, 1.42, 1.5, 4.38, (.5,), (.45, .72)), opening(mid, 1.2, 4.78, 5.35, 6.12, frame=.12), opening(mid - 1.75, .70, 1.5, 4.05, 4.85, bars=(.33, .66), frame=.12), opening(mid + 1.75, .70, 1.5, 4.05, 4.85, bars=(.33, .66), frame=.12)]
    walls(L, FOOT, TOP - .5, {0: west, 2: east}); cornice(L, TOP); b.prism([(XN - .2, YW - .2), (XS + .2, YW - .2), (XS + .2, YE + .2), (XN - .2, YE + .2)], TOP - .3, TOP + .012, 'HeroStone', STONE*.86); crest([(XN - .3, YW - .3), (XS + .3, YW - .3), (XS + .3, YE + .3), (XN - .3, YE + .3)], TOP); bh.back(L, FOOT, TOP - .32)
    F = flat(L[0], L[1]); ribbon(F, [(mid - 1.02, 1.45), (mid - 1.02, 4.52)], .16, -.03, .05); ribbon(F, [(mid + 1.02, 1.45), (mid + 1.02, 4.52)], .16, -.03, .05); plate(F, mid - 1.1, mid + 1.1, 4.50, 4.66, -.03, .09)
    for g in (-1, 1): ribbon(F, [(mid + g*1.22, 5.02), (mid + g*2.3, 5.02), (mid + g*2.3, 4.2)], .10, -.03, .04)


def wing():
    L = [(WN, WY), (XN + .3, WY), (XN + .3, WE), (WN, WE)]; pair = [opening(u, .50, 6.05, 6.85, 7.45, cols=(), bars=(.5,), point=.15) for u in (4.75, 5.47)]; four = [opening(WE - y, .52, 5.55, 6.85, 7.42, cols=(), bars=(.5,), point=.15) for y in (-14.75, -14.0, -13.25, -12.5)]
    walls(L, FOOT, WTOP - .5, {0: pair, 3: four}); cornice(L, WTOP, .28); b.prism([(WN - .19, WY - .19), (XN + .2, WY - .19), (XN + .2, WE), (WN - .19, WE)], WTOP - .3, WTOP + .012, 'HeroStone', STONE*.86)
    crest([(WN - .28, WY - .28), (XN - .02, WY - .28), (XN - .02, WE + .28), (WN - .28, WE + .28)], WTOP); bh.back(L, FOOT, WTOP - .32)
    for i in (0, 3, 2):          # the belt of knots
        F = flat(L[i], L[(i + 1) % 4]); l = bh.wide(L[i], L[(i + 1) % 4]); l = l - .32 if i == 0 else l; z = 7.93 + .003*(i % 2); plate(F, -.03, l + .03, z + .20, z + .25, -.03, .05); plate(F, -.03, l + .03, z - .25, z - .20, -.03, .05); n = round(l/.62); w = l/n
        for k in range(n): u = k*w; ribbon(F, [(u + .03, z - .09), (u + w*.42, z - .09), (u + w*.58, z + .09), (u + w - .03, z + .09)], .055, -.02, .035); ribbon(F, [(u + .03, z + .09), (u + w*.36, z + .09)], .055, -.02, .034); ribbon(F, [(u + w*.64, z - .09), (u + w - .03, z - .09)], .055, -.02, .034)
    F = flat(L[0], L[1]); ribbon(F, arch(2.15, 1.02, 4.9, 6.85, 7.32, 8, .1), .09, -.02, .04)
    for F, us, z in ((F, (4.40, 5.11, 5.82), 6.05), (flat(L[3], L[0]), [WE - y for y in (-15.12, -14.375, -13.625, -12.875, -12.12)], 5.55)):          # small columns between the lights, a band over them
        for u in us: e = F(u, 0., -.05); shell(e, [(.10, z - .03), (.10, z + .09), (.065, z + .13), (.065, 6.68), (.11, 6.80), (.11, 6.88), (.0, 6.885)], 0, fine=.06)
        ribbon(F, [(us[0] - .13, z - .05), (us[0] - .13, 7.60), (us[-1] + .13, 7.60), (us[-1] + .13, z - .05)], .08, -.02, .045); plate(F, us[0] - .17, us[-1] + .17, z - .14, z - .05, -.03, .09)


# --- the domes ------------------------------------------------------------------------------------------------------------------------------------------------
R, CAP = 5.62, 5.58          # wall of the ring, radius of the upper dome
def bulge(z0, z1, n): t = np.linspace(0, 1, n + 1); return [(5.74 - .52*(z - 14.1)/2.6 - .16*((z - 14.1)/2.6 - ((z - 14.1)/2.6)**2)*-1, z) for z in z0 + (z1 - z0)*t]
def topdome(n=13):
    a0 = np.arcsin(5.12/CAP); return [(CAP*sin(a), 20.3 - CAP*(1 - cos(a))) for a in np.linspace(a0, .10, n)]


def dome():
    n, w = 14, 1.08; g = tau/n; h = np.arcsin(w/2/R); z0, z1 = 10.62, 12.78
    shell(DOME, courses(R, TOP - .1, z0, .34), .8); shell(DOME, [(R - .30, TOP), (R - .30, 14.)], 0, col=DARK)
    for k in range(n):
        a = (k + .5)*g; shell(DOME, courses(R, z0, 13.2, .36), .7, a + h, a + g - h, fine=.25); F = tangent(DOME, R*cos(h), a); L = arch(0., w - .02, z0, 12.22, z1, 7, .12)
        b.hexa([np.concatenate([F(np.array([-w/2, w/2, w/2, -w/2]), 13.0, np.array([.02, .02, -.35, -.35])), F(np.array([-w/2, w/2, w/2, -w/2]), 13.2, np.array([.02, .02, -.35, -.35]))])], 'HeroStone', [tone()]); over(F, L[1:-1], 13.01, -.35, .02)
        for s in (-1, 1): plate(F, s*w/2 - .03, s*w/2 + .03, z0, 13.0, -.35, .004)
        face(F, arch(0., w - .10, z0, 12.22, z1 - .05, 7, .12), -.17, 'HeroGlass', TEAL*rng.uniform(.75, 1.2)); ribbon(F, arch(0., w - .13, z0 + .02, 12.22, z1 - .06, 7, .12), .09, -.20, -.10, 'HeroPaint', WOOD); plate(F, -w/2, w/2, z0 - .02, z0 + .09, -.20, -.096, 'HeroPaint', WOOD)
        for s in (-.22, 0., .22): plate(F, s - .012, s + .012, z0 + .1, 12.5, -.18, -.15, 'HeroPaint', TEAL*.45)
        for z in np.arange(z0 + .42, 12.3, .42): plate(F, -w/2 + .08, w/2 - .08, z - .012, z + .012, -.18, -.151, 'HeroPaint', TEAL*.45)
        for s in (-.70, .70): plate(F, s - .10, s + .10, z0 - .22, 12.86, -.12, .10); plate(F, s - .14, s + .14, 12.86, 12.98, -.12, .15); plate(F, s - .13, s + .13, z0 - .36, z0 - .22, -.12, .14)
        plate(F, -.94, .94, 12.98, 13.09, -.14, .17); plate(F, -1.0, 1.0, 13.09, 13.17, -.15, .24); plate(F, -.60, .60, z0 - .12, z0, -.35, .10)
    shell(DOME, [(R, 13.18), (R + .06, 13.22), (R + .06, 13.40), (R + .14, 13.44), (R + .20, 13.56), (R + .20, 13.64), (R + .34, 13.76), (R + .42, 13.80), (R + .42, 13.90), (R + .30, 13.94), (R + .14, 14.06), (5.74, 14.1)], 0, seg=104)
    low, mid = bulge(14.1, 15.16, 3), bulge(15.34, 16.58, 3); shell(DOME, low, .75, col=BAND, seg=104); shell(DOME, [(low[-1][0], 15.16), (low[-1][0] + .09, 15.19), (low[-1][0] + .09, 15.31), mid[0]], 0, seg=104); shell(DOME, mid, .75, col=BAND, seg=104); q = topdome(); shell(DOME, [mid[-1], (mid[-1][0] + .10, 16.60), (mid[-1][0] + .10, 16.74), q[0]], 0, seg=104); shell(DOME, q, .62, smooth=True, seg=104)
    line = low + mid
    for k in range(28): ribbon(wrapped(DOME, line, (k + .5)*tau/28), circle(0, 14.66, .27, 14), .11, -.05, .10, col=STONE*.97, shut=True)
    for k in range(7):          # a medallion of eight bows, then a field of upright strokes: an ornament, no real words
        F = wrapped(DOME, line, (k + .25)*tau/7); t = np.linspace(0, tau, 49)[:-1]; r = .40 + .085*np.abs(np.cos(2*t))**.6*np.sign(np.cos(4*t) + .35); ribbon(F, np.stack([r*1.05*np.cos(t), 15.96 + 1.12*r*np.sin(t)], 1), .085, -.05, .085, shut=True); ribbon(F, circle(0, 15.96, .16, 12), .07, -.05, .07, shut=True)
        F = wrapped(DOME, line, (k + .75)*tau/7); hi, lo = 16.42, 15.52
        for s in (-1.42, -1.16, -.66, -.42, .10, .34, .84, 1.08, 1.34): plate(F, s - .045, s + .045, lo + (.16 if s in (-.42, .34) else 0), hi, -.05, .085)
        for s, e in ((-.90, 1), (-.16, 1), (.60, 1)): ribbon(F, circle(s, 15.66, .13, 10), .075, -.05, .086, shut=True); ribbon(F, [(s + .13, 15.66), (s + .20, 15.52), (s + .26, 15.52)], .07, -.05, .083)
        for s0, s1 in ((-1.46, -1.05), (.05, .40), (.80, 1.40)): plate(F, s0, s1, lo - .04, lo + .045, -.05, .10)
        for s in (-1.55, 1.52): plate(F, s - .10, s + .02, hi - .08, hi, -.05, .084)
    e = topdome()[-1]; shell(DOME, [(e[0] + .5, 20.18), (.86, 20.27), (.86, 20.34), (.34, 20.40), (.16, 20.46), (.10, 20.62), (.20, 20.74), (.24, 20.86), (.18, 20.98), (.08, 21.06), (.12, 21.16), (.10, 21.3), (.02, 21.72), (.0, 21.73)], 0, fine=.12)


def halfdome():
    a0, a1, r = -pi/2 - .02, pi/2 + .02, 4.5; q = dict(a0=a0, a1=a1); shell(HALF, courses(r, FOOT, 4.32, .37), .8, **q); shell(HALF, [(r, 4.32), (r + .09, 4.36), (r + .09, 4.48), (r + .03, 4.52)], 0, **q); shell(HALF, courses(r + .03, 4.52, 5.3, .39), .8, **q)
    shell(HALF, [(r + .03, 5.3), (r + .12, 5.36), (r + .18, 5.46), (r + .18, 5.54), (r - .10, 5.585)], 0, **q); shell(HALF, [(r - .04, 5.42)] + [((r - .04)*cos(t), 5.58 + 3.35*sin(t)) for t in np.linspace(.0, pi/2 - .06, 13)], .62, smooth=True, **q); shell(HALF, [(.35, 8.90), (.35, 8.97), (.12, 9.03), (.10, 9.12), (.16, 9.22), (.10, 9.34), (.0, 9.36)], 0, fine=.1)
    for a in (-1.0, -.35, .35, 1.0): F = tangent(HALF, r, a); L = arch(0., .72, 2.75, 3.45, 3.98, 7); face(F, L, .018, 'HeroGlass', TEAL*.35); ribbon(F, L, .12, -.05, .07); plate(F, -.48, .48, 2.62, 2.75, -.05, .10)


def minaret():
    h = 1.72; L = square(MIN, h); w = [opening(h, .42, 6.9, 7.35, 7.7, cols=(), bars=(), frame=.12)]; walls(L, FOOT, 9.55, {0: w, 1: w}, .36, (.4, .8)); cornice(L, 10.05, .24, .5); b.prism(square(MIN, h + .15), 9.7, 10.06, 'HeroStone', STONE*.86); crest(square(MIN, h + .24), 10.05, .56, .46, .22, .05); bh.back(L, FOOT, 9.68)
    z0, z1, r0, r1 = 10.06, 20.2, 1.52, 1.30; rr = lambda z: r0 + (r1 - r0)*(z - z0)/(z1 - z0); shell(MIN, [(r0 + .08, 10.), (r0 + .08, 10.3), (r0, 10.4)], 0, fine=.2); shell(MIN, [(rr(z), z) for z in np.linspace(10.4, z1, 29)], .62, fine=.2)
    for a, z in ((-pi/2 + .75, 12.2), (-pi/2 + .75, 17.2), (.35, 14.7), (2.4, 13.4), (2.4, 18.)): F = tangent(MIN, rr(z) - .012, a); L = arch(0., .36, z, z + .55, z + .85, 5); face(F, L, .03, 'HeroGlass', DARK); ribbon(F, L, .09, -.06, .06)
    F = tangent(MIN, rr(19.2) - .01, -pi/2 + .85); face(F, [(-.17, 18.75), (.17, 18.75), (.17, 19.4), (-.17, 19.4)], .02, 'HeroGlass', DARK)
    line = [(rr(19.5), 19.5), (rr(20.1), 20.1)]
    for z in (19.52, 19.96): shell(MIN, [(rr(z) - .02, z - .03), (rr(z) + .04, z - .025), (rr(z) + .04, z + .025), (rr(z) - .02, z + .03)], 0, fine=.2)
    for k in range(26): F = wrapped(MIN, line, k*tau/26); s = .8*tau*1.31/26/2; ribbon(F, [(-s, 19.62), (0, 19.86), (s, 19.62)], .05, -.03, .035); ribbon(F, [(-s, 19.86), (0, 19.62), (s, 19.86)], .05, -.03, .044)
    shell(MIN, [(r1, 20.2), (r1 + .02, 20.4), (r1 + .12, 20.75), (r1 + .36, 21.05), (r1 + .62, 21.35), (r1 + .66, 21.5)], 0, fine=.2, col=STONE*.62); n = 24          # three rows of hanging niches
    for j, (za, zb, ra, rb, w, f) in enumerate(((20.12, 20.62, r1 + .02, r1 + .24, .10, 0), (20.55, 21.08, r1 + .16, r1 + .50, .15, .5), (21.0, 21.5, r1 + .42, r1 + .76, .20, 0))):
        for k in range(n):
            F = tangent(MIN, 0., (k + f)*tau/n); q = lambda s, z, o: F(np.array(s), np.array(z), np.array(o)); b.hexa([np.concatenate([q([-w*.35, w*.35, w*.35, -w*.35], [za]*4, [ra + .05, ra + .05, r1 - .1, r1 - .1]), q([-w, w, w, -w], [zb]*4, [rb, rb, r1 - .1, r1 - .1])])], 'HeroStone', [tone(rng.uniform(.93, 1.02))])
            if j == 0: plate(F, -.05, .05, za - .12, za + .02, r1 - .05, ra + .08)
    B = r1 + .80; shell(MIN, [(r1, 21.485), (B, 21.5), (B, 21.86), (B + .03, 21.88), (B + .03, 21.94), (r1 - .2, 21.95)], 0, fine=.2); RAILS = np.array([.50, .40, .29]); r = B - .06
    for z in (22.02, 22.82): shell(MIN, [(r - .02, z), (r + .02, z), (r + .02, z + .04), (r - .02, z + .04), (r - .02, z)], 0, mat='HeroPaint', col=RAILS, fine=.2)
    for k in range(56): e = tangent(MIN, r, k*tau/56); p, q = e(0., 21.93, 0.), e(0., 22.84, 0.); b.bars([p], [q], .035 if k % 7 == 0 else .018, .035 if k % 7 == 0 else .018, 'HeroPaint', RAILS)
    u = r1 - .13; shell(MIN, courses(u, 21.9, 24.78, .36), .6, fine=.2); F = tangent(MIN, u - .02, -pi/2 + .85); face(F, [(-.3, 21.95), (.3, 21.95), (.3, 23.75), (-.3, 23.75)], .035, 'HeroPaint', WOOD*.5); ribbon(F, [(-.33, 21.95), (-.33, 23.8), (.33, 23.8), (.33, 21.95)], .08, -.05, .07)
    shell(MIN, [(u, 24.78), (u + .05, 24.8), (u + .05, 24.88), (u + .02, 24.9), (u + .02, 25.06), (u + .10, 25.1), (u + .10, 25.2), (u + .04, 25.24)], 0, fine=.2)
    for k in range(30): plate(tangent(MIN, u, k*tau/30), -.06, .06, 24.91, 25.07, -.02, .075)
    t = np.linspace(0, 1, 9); cap = [((u + .04)*(1 - x)**.80*(1 + .16*x) + .07*x, 25.24 + 1.62*x) for x in t]; shell(MIN, cap, 0, smooth=True, fine=.2); N = 20
    for k in range(N): F = tangent(MIN, 0., k*tau/N); P0 = np.array([F(0., z, q - .01) for q, z in cap[:-1]]); b.bars(P0[:-1], P0[1:], .075, .11, 'HeroStone', STONE*.95)
    shell(MIN, [(.16, 26.72), (.22, 26.80), (.22, 26.86), (.09, 26.92), (.07, 27.02), (.13, 27.12), (.08, 27.22), (.04, 27.34), (.0, 27.62)], 0, fine=.08)
    y = -3.3; F = flat((XS + .05, y - .55), (MIN[0] - 1.6, y - .55)); b.box(XS - .2, MIN[0] - h + .3, y - .55, y + .55, TOP + .03, TOP + .16, 'HeroStone', STONE*.9)          # the small bridge from the roof
    for yy in (y - .52, y + .52):
        b.bars([[XS - 1.4, yy, z] for z in (TOP + .22, TOP + 1.05)], [[MIN[0] - h + .1, yy, z] for z in (TOP + .22, TOP + 1.05)], .04, .04, 'HeroPaint', RAILS); x = np.arange(XS - 1.38, MIN[0] - h + .1, .12); b.box(x - .009, x + .009, yy - .009, yy + .009, TOP + .02, TOP + 1.06, 'HeroPaint', RAILS)


# --- halls behind, wall to the street --------------------------------------------------------------------------------------------------------------------------------
def hip(L, z0, z1, out=.6, inn=2.4):
    """A roof of green metal on four walls: its ridge runs between the two short sides."""
    p = c.inset(c.closed(L), out); d = [np.linalg.norm(p[(i + 1) % 4] - p[i]) for i in range(4)]; k = 0 if d[0] + d[2] < d[1] + d[3] else 1; p = np.roll(p, -k, 0); m0, m1 = (p[0] + p[1])/2, (p[2] + p[3])/2; t = (m1 - m0)/np.linalg.norm(m1 - m0); r0, r1 = m0 + t*min(inn, d[k]/2), m1 - t*min(inn, d[k]/2)
    b.prism(p, z0 - .16, z0, 'HeroRoof', GREEN*.55, below=True); P3 = lambda q, z: np.array([*q, z]); A = [P3(q, z0 - .01) for q in p]; U, V = P3(r0, z1), P3(r1, z1)
    for q in ([A[0], A[1], U], [A[1], A[2], V, U], [A[2], A[3], V], [A[3], A[0], U, V]):
        q = np.array(q); n = np.cross(q[1] - q[0], q[2] - q[0]); n = n/np.linalg.norm(n); f = [[0, 1, 2]] + ([[0, 2, 3]] if len(q) == 4 else []); s = 1 if n[2] > 0 else -1; put('HeroRoof', q, np.tile(n*s, (len(q), 1)), np.array(f)[:, ::s], q[:, :2]/2.4, np.tile(GREEN*rng.uniform(.94, 1.05), (len(q), 1)))
        e = q[1] - q[0]; l = np.linalg.norm(e); e /= l; g = np.cross(n*s, e); g = g if g[2] > 0 else -g; J = np.array([[(x - q[0])@e, (x - q[0])@g] for x in q]); u = np.arange(.25, l, .42); top = np.array([min(((x - J[i, 0])/(J[j, 0] - J[i, 0])*(J[j, 1] - J[i, 1]) + J[i, 1]) for i, j in ([(1, 2), (2, 0)] if len(q) == 3 else [(1, 2), (2, 3), (3, 0)]) if min(J[i, 0], J[j, 0]) - 1e-6 <= x <= max(J[i, 0], J[j, 0]) + 1e-6 and abs(J[j, 0] - J[i, 0]) > 1e-6) if True else 0 for x in u]); ok = top > .3; u, top = u[ok], top[ok]
        b.bars(q[0] + e*u[:, None] + g*.04 + n*s*.005, q[0] + e*u[:, None] + g*(top - .16)[:, None] + n*s*.005, .035, .06, 'HeroRoof', GREEN*.86)


def halls():
    def row(L, i, skip=lambda u: False, step=3.6, w=1.25, z=(1.7, 3.0, 3.75)): l = bh.wide(L[i], L[(i + 1) % len(L)]); n = max(1, round((l - 1.)/step)); return [opening(u, w, *z, frame=.14, point=.1) for u in (np.arange(n) + .5)*l/n if not skip(u)]
    M, T = MASS, 4.9; walls(M, FOOT, T - .3, {0: row(M, 0, lambda u: u > 18.6), 2: row(M, 2), 3: row(M, 3), 4: row(M, 4)}, .42, (.7, 1.3)); bh.along(M, bh.crown(T - .32, .34, .2), True); b.prism([tuple(q) for q in c.inset(M, .05)], T - .2, T + .30, 'HeroStone', STONE*.95, top=('HeroRoof', np.array([.27, .26, .24]))); bh.back(M, FOOT, T - .22); bh.along(M, bh.ledge(1.25, .14, .07), True)
    for x, y, w, d, h in ((-12., 8., 5., 3., .9), (6., 12., 6., 3.4, .9), (13., 3., 1.6, 1.6, 1.3)): b.box(x - w/2, x + w/2, y - d/2, y + d/2, T + .2, T + .3 + h, 'HeroGlass' if h < 1 else 'HeroPaint', np.array([.16, .19, .20]))
    L, T = HALL, 5.7; gate = door(3.0, 3.0, 0., 3.7, (.5,), (.72,), np.array([.03, .03, .03])); walls(L, FOOT, T, {0: [gate] + [opening(u, 1.35, 1.8, 3.5, 4.25, frame=.14, point=.1) for u in np.arange(7.2, 29., 3.55)]}, .42, (.7, 1.3)); bh.back(L, FOOT, T - .05); bh.along(L, bh.ledge(T - .75, .2, .10), True); hip(L, T + .02, T + 1.9, .7, 5.); F = flat(L[0], L[1])
    for u in (1.2, 4.8): plate(F, u - .2, u + .2, FOOT, 3.75, -.05, .16); plate(F, u - .27, u + .27, 3.75, 3.95, -.05, .24)
    plate(F, .8, 5.2, 3.95, 4.3, -.05, .28)
    L, T = ANNEX, 3.75; walls(L, FOOT, T, {0: [opening(u, .9, 2.55, 2.9, 3.3, frame=.12, point=.1) for u in (3., 6., 9.)]}, .40, (.6, 1.2)); bh.back(L, FOOT, T - .05); hip(L, T + .02, T + 1.35, .6, 3.6)


def fenceline(a, e, n, lift=1., discs=True, high=2.55, sign=None):
    """A stretch of the wall to the street: plinth, pairs of half columns, a pierced round window under a bow in each field, small teeth and a coping."""
    F = flat(a, e); l = bh.wide(a, e); w = l/n; bh.facade(a, e, FOOT, high - .02, course=.42, length=(.7, 1.3), bevel=.0025); G = flat(e, a); bh.facade(e_ := tuple(F(l, 0., -.52)[:2]), tuple(F(0., 0., -.52)[:2]), FOOT, high - .02, course=.42, length=(.8, 1.4), bevel=.0025)
    plate(F, .003, l - .003, FOOT, .62, -.3, .08, col=STONE*.88); plate(F, 0., l, high - .06, high + .02, -.60, .10); plate(F, 0., l, high + .02, high + .10, -.64, .16)
    plate(F, .004, l - .004, FOOT, high - .03, -.512, -.012)          # full to the ends
    k = np.arange(.12, l - .05, .24); plate(F, k - .06, k + .06, high - .20, high - .05, -.05, .07); plate(F, .002, l - .002, high - .27, high - .19, -.05, .04)
    for i in range(n + 1):
        for s in (-.17, .17):
            u = min(max(i*w + s, .14), l - .14)
            if i in (0, n) and (s < 0) == (i == 0): continue
            e_ = F(u, 0., .10); shell(e_, [(.13, .62), (.13, .74), (.10, .80), (.095, high - .55), (.13, high - .46), (.13, high - .38), (0., high - .375)], 0, fine=.07)
        u0, u1 = max(i*w - .34, .001), min(i*w + .34, l - .001); plate(F, u0, u1, high - .38, high + .12, -.05, .26); plate(F, u0, u1, .60, .66, -.05, .25); plate(F, u0, u1, FOOT, .60, -.05, .24, col=STONE*.88)
    for i in range(n):
        u, z, r = (i + .5)*w, 1.47, .66
        if not discs: ribbon(F, [(i*w + .55, .85), ((i + 1)*w - .55, .85), ((i + 1)*w - .55, high - .5), (i*w + .55, high - .5)], .09, -.03, .045, shut=True); continue
        if sign != i:
            face(F, circle(u, z, r + .02, 28), .012, 'HeroPaint', DARK*2)
            with P.side(a, e): girih.fret([tuple(q) for q in circle(u, z, r, 28)], .52, 'eight', .014, .055, .045, STONE*1.0, both=False, middle=(u, z))
        ribbon(F, circle(u, z, r + .05, 28), .12, -.03, .085, shut=True); g = np.concatenate([[(u - 1.12, .72), (u - .80, .72), (u - .80, .92)], circle(u, z, .93, 22, pi + .62, -.62), [(u + .80, .92), (u + .80, .72), (u + 1.12, .72)]]); ribbon(F, g, .09, -.03, .06)
        for s in (-1, 1): x = u + s*(w/2 - .56); ribbon(F, [(x - .12, .98), (x + .12, .98), (x + .12, high - .55), (x - .12, high - .55)], .05, -.03, .04, shut=True)


def street():
    """All that stands at the street is of a warmer stone."""
    global STONE
    old = STONE; STONE = old*WARM
    with bh.tones(m.TRIM*WARM): _street()
    STONE = old


def _street():
    a, e = np.array(NF), np.array(SF); l = np.linalg.norm(e - a); t = (e - a)/l; at = lambda u: tuple(a + t*u); u0, u1, u2 = 4.1, 9.3, 12.9
    fenceline(at(0.), at(u0), 1, discs=False, high=3.1); fenceline(at(u1), at(u2), 1, discs=False, high=3.1); fenceline(at(u2), at(l), 13, sign=12); fenceline(tuple(SF), SE_, 2, high=2.562); fenceline(NE_, tuple(NF), 7, discs=False, high=3.112)
    F = flat(at(u1), at(u2)); plate(F, 1.0, 1.95, 0., 2.15, .0, .055, 'HeroPaint', WOOD); ribbon(F, [(.92, 0.), (.92, 2.22), (2.03, 2.22), (2.03, 0.)], .12, -.03, .09); plate(F, 2.25, 2.95, 1.25, 1.85, .0, .06, 'HeroPaint', np.array([.012, .05, .035]))
    F = flat(at(u2), at(l)); w = (l - u2)/13; u, z = 12.5*w, 1.55; b.upright([tuple(q) for q in circle(u, z, .82, 36)], at(u2), atan2(t[1], t[0]), -.16, -.02, 'HeroPaint', np.array([.0, .16, .075]))          # the round sign of the hall
    fonttext.write('MƏRASİM', F(u, z + .06, .16), (*t, 0.), .25, (.75, .78, .75), 'HeroPaint', .012, 1.35); fonttext.write('ZALI', F(u, z - .36, .16), (*t, 0.), .25, (.75, .78, .75), 'HeroPaint', .012, 1.)
    # the portal: a deep block with one pointed arch
    n = np.array([-t[1], t[0]]); o = .28; T = 5.0; Q = [a + t*u0 - n*o, a + t*u1 - n*o, a + t*u1 + n*7., a + t*u0 + n*7.]; Q = [tuple(map(float, q)) for q in Q]; w = u1 - u0; q = [tuple(x) for x in c.closed(arch(w/2, 3.1, .02, 2.05, 3.85, 12, .12))]
    def way(): bh.reveal(q, m.TRIM, .18, .06, .9)
    walls(Q, FOOT, T - .4, {0: [H.Cell(q, way)]}, .40, (.6, 1.2)); cornice(Q, T, .18, .42); b.prism([tuple(x) for x in c.inset(Q, .08)], T - .3, T + .10, 'HeroStone', STONE*.95, top=('HeroRoof', np.array([.27, .26, .24]))); bh.back(Q, FOOT, T - .32, inn=1.1); F = flat(Q[0], Q[1])
    for d in (.12, .50): ribbon(F, [(d + .06, .3), (d + .06, T - .56 - d*.6), (w - d - .06, T - .56 - d*.6), (w - d - .06, .3)], .06, -.03, .06)
    for u in (.35, w - .35):
        for zz in np.arange(.55, 4.0, .35): ribbon(F, [(u - .09, zz), (u, zz + .14), (u + .09, zz), (u, zz - .14)], .04, -.03, .045, shut=True)
    for x in np.arange(.75, w - .6, .30): ribbon(F, [(x - .10, 4.30), (x, 4.37), (x + .10, 4.30), (x, 4.23)], .035, -.03, .045, shut=True)
    A = arch(w/2, 2.95, .05, 2.05, 3.75, 12, .12); ribbon(F, A, .07, -.42, -.36, 'HeroPaint', IRON); plate(F, w/2 - 1.5, w/2 + 1.5, 2.02, 2.10, -.42, -.36, 'HeroPaint', IRON)          # iron gate with bows
    x = np.arange(w/2 - 1.4, w/2 + 1.41, .14); plate(F, x - .011, x + .011, .05, 2.03, -.40, -.378, 'HeroPaint', IRON)
    for d in (-.72, -.36, 0., .36, .72): r = .74; top = 2.1 + (1.35 if d == 0 else 1.05 if abs(d) < .5 else .66); ribbon(F, arch(w/2 + d, .72, 2.1, 2.1 + (top - 2.1)*.45, top, 8, .5), .035, -.40, -.37 + .002*d, 'HeroPaint', IRON)
    for i in (1, 3):
        G = flat(Q[i], Q[(i + 1) % 4])
        for k in range(2): s0 = .5 + k*3.35; ribbon(G, [(s0, 3.3), (s0 + 3.0, 3.3), (s0 + 3.0, 4.2), (s0, 4.2)], .07, -.03, .04, shut=True)
    # the terrace behind the north wall: a light roof on posts, brown slats over the wall
    F = flat(NE_, NF); s = np.arange(3., 26., .115); zz = np.arange(3.24, 3.95, .115); plate(F, 3., 26., zz, zz + .085, -.36, -.32, 'HeroPaint', np.array([.20, .085, .035])); s = np.arange(3., 26.2, 2.3); plate(F, s - .04, s + .04, 3.1, 4.1, -.44, -.37, 'HeroPaint', np.array([.10, .045, .02]))
    roof = [(-12.6, -28.6), (-9.0, -21.5), (-6.3, -17.8), (-6.3, -8.2), (-22.6, -8.2)]; b.prism(roof, 4.12, 4.20, 'HeroPaint', np.array([.42, .47, .50]), below=True)
    for i in range(5): p0, p1 = np.array(roof[i]), np.array(roof[(i + 1) % 5]); b.bars([[*p0, 4.08]], [[*p1, 4.08]], .08, .12, 'HeroPaint', np.array([.35, .37, .38]))
    for p0 in roof: x, y = (np.array(p0) - (-12., -15.))*.985 + (-12., -15.); b.box(x - .05, x + .05, y - .05, y + .05, FOOT, 4.1, 'HeroPaint', np.array([.35, .37, .38]))


PARTS = dict(cube=cube, wing=wing, dome=dome, halfdome=halfdome, minaret=minaret, halls=halls, street=street)


def hull():
    B, Pm = m.hull_box, m.hull_prism; B(XN, XS, YW, YE, FOOT, TOP + .7); B(WN, XN + .3, WY, WE, FOOT, WTOP + .7); r = lambda at, q, k=12, a0=0., a1=tau: [(at[0] + q*cos(a), at[1] + q*sin(a)) for a in np.linspace(a0, a1, k + (a1 - a0 < 6))[:k + (a1 - a0 < 6)]] if a1 - a0 < 6 else [(at[0] + q*cos(a), at[1] + q*sin(a)) for a in np.arange(k)*tau/k]
    Pm(r(DOME, 5.7), TOP, 16.7); Pm(r(DOME, 4.2), 16.7, 19.6); Pm(r(HALF, 4.5, 8, -pi/2, pi/2), FOOT, 6.6); B(MIN[0] - 1.72, MIN[0] + 1.72, MIN[1] - 1.72, MIN[1] + 1.72, FOOT, 10.5); Pm(r(MIN, 1.4, 10), 10.4, 25.2); Pm(MASS, FOOT, 5.1); Pm(HALL, FOOT, 5.8); Pm(ANNEX, FOOT, 3.8)
    a, e = np.array(NF), np.array(SF); l = np.linalg.norm(e - a); t = (e - a)/l; n = np.array([-t[1], t[0]])
    def strip(p, q, z): p, q = np.array(p), np.array(q); d = (q - p)/np.linalg.norm(q - p); k = np.array([-d[1], d[0]])*.55; Pm([tuple(p), tuple(q), tuple(q + k), tuple(p + k)], FOOT, z)
    strip(a, a + t*4.1, 3.2); strip(a + t*9.3, a + t*12.9, 3.2); strip(a + t*12.9, e, 2.65); strip(SF, SE_, 2.65); strip(NE_, NF, 3.2); Pm([tuple(a + t*4.1 - n*.28), tuple(a + t*9.3 - n*.28), tuple(a + t*9.3 + n*7), tuple(a + t*4.1 + n*7)], FOOT, 5.)
