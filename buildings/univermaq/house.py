"""The Merkezi Univermaq: four floors of tall windows between flat stone piers, a carved door with an arch, a glass shop floor that stands out all round, letters on the roof."""
import numpy as np
import curtain as cw, bays, mason, folded
from curtain import lay, unit
from mason import quads
from bays import Way, boxes, panes, rods, holed, sheet, run, shell, prism
from sculpt import Relief
from shape import *

STONE, PALE, WHITE = np.array([.470, .358, .222]), np.array([.600, .500, .355]), np.array([.74, .74, .72])
GREEN, SHOPGREEN, RED, YELLOW, GRANITE = np.array([.018, .105, .040]), np.array([.015, .060, .028]), np.array([.52, .035, .045]), np.array([.80, .47, .02]), np.array([.165, .050, .034])
DARK, LINE, ZINC = (.013, .014, .016), (.05, .05, .052), np.array([.40, .41, .42])
BROWN, ROOM, SHOPS = [*range(16)], [*range(16, 24)], [*range(24, 32)]
rect = lambda x0, x1, y0, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)]          # sides: west (front), south, east, north


# ---- the upper floors ---------------------------------------------------------------------
def bay(w, c, half=HALF, blind=.88):
    """One bay: three rows of white windows with white fields between them, two low windows on top. The wall of the bay lies behind the piers."""
    r = cw.rng; e = RECESS + half - HALF; U = c + half*np.array([-1, -.70, 0, .70, 1]); g = -.46; z0, z1 = BELT - .1, FRIEZE - .1; m = .28
    holed(w, c - e, c + e, z0, 19.9, [(c - half, c + half, ROWS[0][0], ROWS[2][-1])], 'Stone', STONE*.98, .8, -.24); holed(w, c - e, c + e, 19.9, z1, [(*sorted((c + s*m, c + s*(half - .1))), *ATTIC) for s in (-1, 1)], 'Stone', STONE*.98, .8, -.24)
    for s in (-1, 1): boxes(w, *sorted((c + s*e, c + s*(e - .10))), z0, z1, -.3, -.11, 'Stone', STONE*1.03, 0., 3.6, own=False)
    for k, Z in enumerate(ROWS):
        some = lambda n: BROWN*8 + ROOM if r.random() < blind else ROOM; Z = list(Z)
        for a, b, x in zip(U[:-1], U[1:], range(4)): sheet(w, [a, b], Z, g, (1., 1., 1.), some(1), WHITE, .07, .06, 'Paint', edge=False)
        boxes(w, U - [0, .04, .06, .04, .09], U + [.09, .04, .06, .04, 0], Z[0] + .004, Z[-1] - .004, g - .05, g + .085, 'Paint', WHITE); boxes(w, U[0] + .09, U[-1] - .09, [Z[0], Z[-1] - .08], [Z[0] + .08, Z[-1]], g - .05, g + .083, 'Paint', WHITE)
        if k < 2:
            a, b = Z[-1], ROWS[k + 1][0]; boxes(w, U[0], U[-1], a, b, g - .06, g + .04, 'Paint', WHITE*.93); boxes(w, c + half*np.array([-.68, -.02, .66]), c + half*np.array([-.66, .02, .68]), a + .034, b - .034, g, g + .055, 'Paint', WHITE*.78); boxes(w, U[0] + .02, U[-1] - .02, [a + .03, b - .07], [a + .07, b - .03], g, g + .058, 'Paint', WHITE*.82)
    for s in (-1, 1): a, b = sorted((c + s*m, c + s*(half - .1))); q = b - .52 if s > 0 else a + .52; sheet(w, [a, q, b], ATTIC, g, (1., 1., 1.), BROWN*4 + ROOM, WHITE*.9, .07, .06, 'Paint')
    boxes(w, c - half - .06, c + half + .06, ROWS[0][0] - .10, ROWS[0][0] + .01, -.5, -.14, 'Stone', STONE*1.02); boxes(w, c - half - .06, c + half + .06, ATTIC[0] - .10, ATTIC[0] + .01, -.5, -.17, 'Stone', STONE*1.02)


def upper():
    w = bays.loop(rect(-W, W, -D, D)); s = w.s; bays.core([(-W + 1.3, -D + 1.3), (W - 1.3, -D + 1.3), (W - 1.3, D - 1.3), (-W + 1.3, D - 1.3)], BELT - .5, TOP - .6)
    small = ((6.7, 9.2), (11.5, 14.3), (16.5, 18.9), (20.35, 22.0)); end = FIRST + (BAYS - 1)*PITCH + RECESS
    for i in range(4):
        L = s[i + 1] - s[i]; c = (s[i] + s[i + 1])/2; plain = []
        if i == 0: C = [c + k*P for k in range(-2, 3)]; H = [HALF]*5
        elif i == 2: C, H = [], []; plain = [c + k*P*.98 for k in range(-2, 3)]
        else:
            u = FIRST + PITCH*np.arange(BAYS); u = u if i == 1 else L - u[::-1]; C, H = list(s[i] + u), [2.03]*BAYS; e = np.array([end + 2.6, end + 6.1, end + 9.6]); plain = list(s[i] + (e if i == 1 else L - e))
        z0, z1 = BELT - .1, FRIEZE - .1; holes = [(a - RECESS - h + HALF, a + RECESS + h - HALF, z0, z1) for a, h in zip(C, H)] + [(a - (1.2 if i == 2 else .72), a + (1.2 if i == 2 else .72), lo, hi) for a in plain for lo, hi in small]
        holed(w, s[i], s[i + 1], z0, z1, holes, 'Stone', STONE, .8)
        for a, h in zip(C, H): bay(w, a, h, .92 if i == 0 else .75)
        for a in plain:
            h = 1.2 if i == 2 else .72
            for lo, hi in small: sheet(w, np.linspace(a - h, a + h, 4 if i == 2 else 3), [lo, lo + (hi - lo)*.70, hi], -.30, (1., 1., 1.), BROWN + ROOM, WHITE*.9, .07, .06, 'Paint'); boxes(w, a - h - .1, a + h + .1, lo - .12, lo + .01, -.3, .08, 'Stone', STONE*1.03)
    # under the roof: a flat field, a row of small leaves, a hollow cornice
    f = FRIEZE; run(w, [(-.8, f - .1), (.05, f - .1), (.09, f - .05), (.09, f + .03), (.03, f + .08), (.03, 23.02), (-.8, 23.02)], 'Stone', STONE*1.02); run(w, [(-.8, 23.02), (.10, 23.02), (.13, 23.06), (.13, 23.10), (.06, 23.12), (.06, 23.40), (-.8, 23.40)], 'Stone', STONE*.80)
    for i in range(4):
        L = s[i + 1] - s[i]; n = int(L/.36); u = s[i] + (np.arange(n) + .5)*L/n; boxes(w, u - .11, u + .11, 23.15, 23.27, .05, .125, 'Stone', STONE*1.05); boxes(w, u - .055, u + .055, 23.268, 23.37, .05, .115, 'Stone', STONE*1.05); boxes(w, u + L/n/2 - .025, u + L/n/2 + .025, 23.15, 23.38, .05, .10, 'Stone', STONE*1.0)
    run(w, [(-.8, 23.40), (.15, 23.40), (.20, 23.47), (.36, 23.52), (.56, 23.68), (.74, 23.94), (.82, 24.10), (.90, 24.12), (.90, 24.36), (.97, 24.42), (.97, 24.54), (.90, TOP), (-.8, TOP)], 'Stone', STONE*1.0); run(w, [(-.5, TOP - .02), (1.0, TOP - .02), (1.0, TOP + .03), (-.5, TOP + .03)], 'Frame', ZINC*.8)
    cw.top([(-W + .7, -D + .7), (W - .7, -D + .7), (W - .7, D - .7), (-W + .7, D - .7)], TOP - .25, 'Pave', (.34, .32, .29), True, 2.4)


# ---- the ground floor ---------------------------------------------------------------------
def shops():
    x, yf, yb, zt = SHOP; q = 1.5; O = [(-x + q, -yf), (x - q, -yf), (x, -yf + q), (x, yb), (-x, yb), (-x, -yf + q)]; w = bays.loop(O + O[:1]); s = w.s; u, o, face, z1, z2, z3 = PORTAL; c = (s[0] + s[1])/2; r = cw.rng
    bays.core([(-x + 1.6, -yf + 2.4), (x - 1.6, -yf + 2.4), (x - 1.6, yb - 1.), (-x + 1.6, yb - 1.)], -3., zt); bays.core([(-x + 1.6, yb - 1.), (-x + 1.6, yb - 1.02), (x - 1.6, yb - 1.02), (x - 1.6, yb - 1.)][::-1], -3., zt) if False else None
    def glass(a, b, z0, Z, wide, kinds, frame, n=None):
        n = n or max(1, round((b - a)/wide)); sheet(w, np.linspace(a, b, n + 1), Z, -.12, (1., 1., 1.), kinds, frame, .09, .06, 'Paint'); boxes(w, a, b, -3., z0, -.6, .10, 'Stone', PALE*.92, 0., 3.6, own=False)
    # to the avenue: dark shop windows in green frames, a row of round green awnings
    for a, b in ((s[0], c - u), (c + u, s[1])): glass(a, b, .90, [.90, 3.95, zt], 2.2, SHOPS, SHOPGREEN)
    for i in (1, 5): glass(s[i], s[i + 1], .90, [.90, 3.95, zt], 2.2, SHOPS, SHOPGREEN)
    # the sides: two rows of white windows, the lower ones to the pavement, which falls towards the back
    for i in (2, 4):
        L = s[i + 1] - s[i]; n = round(L/1.45); U = np.linspace(s[i], s[i + 1], n + 1); sheet(w, U, [1.75, 4.45, zt], -.12, (1., 1., 1.), SHOPS*2 + ROOM, WHITE*.9, .08, .06, 'Paint'); boxes(w, s[i] + .03, s[i + 1] - .03, 1.12, 1.75, -.6, .02, 'Paint', WHITE*.80); boxes(w, s[i], s[i + 1], -3., LOW + .15, -.6, .06, 'Stone', PALE*.8, 0., 3.6, own=False)
        sheet(w, U, [LOW + .15, 1.12], -.12, (.9, .9, .9), SHOPS + ROOM*2, WHITE*.9, .08, .06, 'Paint')
    glass(s[3], s[4], LOW + .2, [LOW + .2, 1.6, zt], 2.6, ROOM, WHITE*.8)
    boxes(w, s[:-1], s[1:], zt, zt + .16, -.6, -.02, 'Stone', PALE*.95)
    # the ledge over it, with round corners and small teeth
    X, Y0, Y1, R = 19.5, -33.6, 32.3, 1.7; L = []
    for a, (cx, cy) in zip((180, 270, 0, 90), ((-X + R, Y0 + R), (X - R, Y0 + R), (X - R, Y1 - R), (-X + R, Y1 - R))): L += [(cx + R*np.cos(t), cy + R*np.sin(t)) for t in np.radians(np.linspace(a, a + 90, 9))]
    e = bays.loop(L + L[:1]); run(e, [(-.35, 5.36), (-.16, 5.36), (-.16, 5.56), (-.02, 5.60), (0., 5.64), (0., 5.80), (.06, 5.84), (.06, BELT - .02), (-.35, BELT)], 'Stone', PALE); inner = [tuple(p) for p in (np.array(L) - np.array([0, 0]))*[1 - .2/X, 1 - .2/33]]
    cw.top(inner, 5.38, 'Paint', WHITE*.8, False, 2.4); cw.top(inner, BELT - .015, 'Pave', (.36, .33, .28), True, 2.4); t = np.arange(.12, e.long, .27); t = t[np.min(np.abs(t[:, None] - e.s[None]), 1) > .085]; boxes(e, t - .07, t + .07, 5.42, 5.555, -.17, -.05, 'Stone', PALE*1.03)
    return w, s, c


def awnings():
    names = ['GİLAVAR', 'NƏRGİZ', 'XƏZRİ', 'LALƏ', 'SƏDƏF', 'TƏRANƏ']; y = -SHOP[1] - .13; h, high, deep, z = 2.17, 1.35, 1.55, 3.92; p = np.linspace(0, np.pi/2*.985, 9); a = np.linspace(-np.pi/2, np.pi/2, 25); ex = .42
    ux = np.sign(np.sin(a))*np.abs(np.sin(a))**ex; uy = np.abs(np.cos(a))**ex
    for k, x in enumerate((-15.05, -10.55, -6.05, 6.05, 10.55, 15.05)):
        G = np.stack([np.stack([x + h*ux*(1 - .10*np.sin(q)**4), y - deep*uy*np.cos(q)**.9, np.full(len(a), z + high*np.sin(q))], 1) for q in p]); shell(G, .03, 'Cloth', GREEN)
        for j in range(2, 23, 4): cw.strip if False else None
        V = np.stack([np.stack([G[0][:, 0], G[0][:, 1], np.full(len(a), zz) - (np.arange(len(a)) % 2)*.05*(zz < z - .1)], 1) for zz in (z - .26, z - .002)]); shell(V, .02, 'Cloth', GREEN*.9)
        n = names[k]; L = .30*len(n); f = np.arctan2; tilt = .50
        old = mason.warp; o = np.array([x, y - deep*.905, z + high*.42]); up = np.array([0, np.sin(tilt), np.cos(tilt)]); out = np.array([0, -np.cos(tilt), np.sin(tilt)])
        mason.warp = lambda V, N: (o + V[:, :1]*[1, 0, 0] + V[:, 1:2]*out + V[:, 2:]*up, N[:, :1]*[1, 0, 0] + N[:, 1:2]*out + N[:, 2:]*up)
        folded.letters(n, 0., -.16, .02, .34, .10, WHITE, 'Sign', L, True); mason.warp = old


# ---- the door -----------------------------------------------------------------------------
def vine(u0, u1, v0, v1, along, step=.022):
    """A field of scrolls and leaves between two thin borders."""
    R = Relief(u0, u1, v0, v1, step); L, wide = (v1 - v0, u1 - u0) if along else (u1 - u0, v1 - v0); n = max(1, round(L/(wide*1.02))); p = L/n; pt = (lambda t, s: (u0 + wide/2 + s, v0 + t)) if along else (lambda t, s: (u0 + t, v0 + wide/2 + s)); turn = np.pi/2 if along else 0.
    for k in range(n):
        m = (k + .5)*p; w = 1 if k % 2 else -1; a, b = pt(m, 0.); r = wide*.35; R.spiral(a, b, r, 1.35, .036, .05, .0, turn + np.pi, w, .25, .3); R.fan(*pt(m + r*.2, w*r*.1), r*.9, 3, 1.5, turn + w*.9, .05, 0.); R.limb([pt(m - p*.5, -w*wide*.06), pt(m - p*.30, -w*r*.7), pt(m + p*.05, -w*r*1.08), pt(m + p*.5, w*wide*.06)], .03, .045, 0., .3)
        for s in (-1, 1): R.leaf(*pt(m + s*p*.36, w*s*wide*.16), wide*.24, wide*.075, turn + s*w*.9, .045); R.leaf(*pt(m + s*p*.30, w*wide*.28), wide*.22, wide*.07, turn + np.pi/2 - s*.7, .045); R.leaf(*pt(m + s*p*.18, -w*wide*.36), wide*.20, wide*.06, turn + (0 if s > 0 else np.pi), .04)
    return R


def door():
    u, o, y, z1, z2, z3 = PORTAL; back = -SHOP[1] + .3; w = Way([(-u - 1., y), (u + 1., y)]); c = u + 1.; T = PALE; deep = back - y; F = FLOOR - .1; d = -y
    holed(w, 1., 1. + 2*u, F, z2 - .16, [(c - o, c + o, F, z1)], 'Stone', T, deep, 0.)
    for s in (-1, 1):                              # feet, inner frame, border of the carved fields
        boxes(w, *sorted((c + s*(o - .012), c + s*(u + .06))), F, 1.05, -.3, .09, 'Stone', T*.97, 0., 3.6); boxes(w, *sorted((c + s*(u - .10), c + s*(u + .03))), 1.05, z2 - .162, -.3, .06, 'Stone', T); boxes(w, *sorted((c + s*(o - .02), c + s*(o + .20))), 1.05, z1 + .20, -.4, .07, 'Stone', T)
    boxes(w, c - o - .0, c + o + .0, z1 - .012, z1 + .198, -.4, .068, 'Stone', T); top = Way([(-u, y), (u, y)])
    prof = [(-deep, z2 - .16), (.05, z2 - .16), (.10, z2 - .08), (.17, z2 - .04), (.17, z2 + .04), (-deep, z2 + .04)]; run(top, prof, 'Stone', T, 0., 2*u); [run(Way(q), prof, 'Stone', T, 0., deep) for q in (() if True else ())]
    # the arch: a segment of stone with a rim
    h = 2.56; e = z3 - z2 - .04; R = (h*h + e*e)/(2*e); cz = z3 - R; A = np.arcsin(h/R); a = np.linspace(-A, A, 33); zz = z2 + .038; ring = lambda r: np.stack([r*np.sin(a), cz + r*np.cos(a)], 1)
    def slab(pts, y0, y1, tone, down=None):
        """A plate from y0 (front) to y1 under the line pts, down to the line `down` or to the edge."""
        a = np.asarray(pts, float); b = np.stack([a[:, 0], np.full(len(a), zz)], 1) if down is None else np.asarray(down, float); g = lambda q, yy: np.column_stack([q[:, 0], np.full(len(q), yy), q[:, 1]]); L = [(g(b, y0), g(a, y0)), (g(a, y0), g(a, y1)), (g(a, y1), g(b, y1)), (g(b, y1), g(b, y0))]
        for p, q in L: Q = np.stack([p[:-1], p[1:], q[1:], q[:-1]], 1); lay('Stone', Q.reshape(-1, 3), np.repeat(unit(np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1])), 4, 0), quads(len(Q)), (Q[..., [0, 2]]/3.6).reshape(-1, 2), tone)
        for k, s in ((0, 1), (-1, -1)):
            if abs(a[k, 1] - b[k, 1]) > .004: Q = np.stack([g(b, y0)[k], g(a, y0)[k], g(a, y1)[k], g(b, y1)[k]])[None]; Q = Q if s > 0 else Q[:, ::-1]; Q = Q[:, ::-1] if False else Q; n = unit(np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1])); n = np.where((n[:, :1]*a[k, 0]) < 0, -n, n); lay('Stone', Q.reshape(-1, 3), np.repeat(n, 4, 0), quads(1), np.zeros((4, 2)), tone)
    slab(ring(R - .09), y + .02, y + .72, T); slab(ring(R), y - .10, y + .76, T, ring(R - .13)); slab(ring(R - .13), y - .05, y + .3, T*1.02, ring(R - .20))
    # carving: vines on both sides and over the door, a shell with leaves and the name in the arch
    J = vine(-.36, .36, 1.22, z2 - .30, True); [J.lay(d, T*1.04, 'Stone', du=s*(o + .20 + (u - .10 - o - .20)/2)) for s in (-1, 1)]; vine(-o + .10, o - .10, z1 + .20, z2 - .17, False).lay(d, T*1.04, 'Stone')
    G = Relief(-2.0, 2.0, z2 + .06, z2 + 1.0, .022); m = z2 + .30; G.fan(0, m, .46, 7, 2.4, np.pi/2, .07, .0); G.blob(0, m, .12, .12, .10); G.spiral(.42, m + .0, .20, 1.3, .035, .055, 0., np.pi, -1); G.limb([(.30, m - .1), (.75, m - .14), (1.15, m + .02), (1.50, m - .10)], .035, .05); [G.leaf(x, m - .06, .30, .075, t, .05) for x, t in ((.62, .9), (.85, .5), (1.05, 1.1), (1.25, .2), (.8, -.35), (1.42, -.2))]; G.both(); G.lay(d - .02, T*1.04, 'Stone')
    for s in (-1, 1):                              # a scroll at each foot of the arch
        S = Relief(-.36, .36, z2 + .05, z2 + .66, .022); S.spiral(0., z2 + .33, .23, 1.4, .05, .10, .02, -np.pi/2*s, s, .2); S.lay(d + .03, T*1.03, 'Stone', du=s*(h + .13)); boxes(w, c + s*(h + .13) - .24, c + s*(h + .13) + .24, z2 + .036, z2 + .56, -.6, -.03, 'Stone', T)
    old = mason.warp; r = R - .72; txt = 'MƏRKƏZİ UNİVERMAQ'; long = 2*A*r*.86
    mason.warp = lambda V, N: ((lambda f, q: np.column_stack([q*np.sin(f), y + .02 - V[:, 1], cz + q*np.cos(f)]))(V[:, 0]/r, r + V[:, 2]), (lambda f: np.column_stack([N[:, 0]*np.cos(f) + N[:, 2]*np.sin(f), -N[:, 1], N[:, 2]*np.cos(f) - N[:, 0]*np.sin(f)]))(V[:, 0]/r)); folded.letters(txt, 0., 0., .02, .36, .07, T*.93, 'Stone', long, True); mason.warp = old
    # inside: dark red walls, a glass front with black bars
    i = Way([(-o, -SHOP[1] + 1.55), (o, -SHOP[1] + 1.55)]); sheet(i, [0, .62, o, 2*o - .62, 2*o], [FLOOR, 3.1, 4.3], 0., (1., 1., 1.), SHOPS, LINE, .08, .07); boxes(i, [0, 0], [2*o, 2*o], [4.3, FLOOR - .3], [z1 + .2, FLOOR], [-.3, -.3], [.1, .1], 'Frame', LINE)
    for s in (-1, 1): q = Way([(s*o, y + .5), (s*o, -SHOP[1] + 1.62)]) if s < 0 else Way([(s*o, -SHOP[1] + 1.62), (s*o, y + .5)]); boxes(q, .15, q.long, FLOOR, z1 + .1, .0, .12, 'Granite', GRANITE*.4)
    cw.top([(-o - .1, y + .3), (o + .1, y + .3), (o + .1, -SHOP[1] + 1.7), (-o - .1, -SHOP[1] + 1.7)], z1 + .03, 'Paint', WHITE*.25, False)
    for s in (-1, 1): boxes(i, o + s*.16 - .025, o + s*.16 + .025, FLOOR + .8, FLOOR + 1.6, .07, .13, 'Frame', ZINC*1.4)
    # steps of red granite
    for k in range(5): z = FLOOR*(1 - k/5); f = 35.3 + .36*k; x = 8.2 + .0*k; cw.slab([(-x - .012*k, -f), (x + .012*k, -f), (x + .012*k, -SHOP[1] - .11 if k == 0 else -f + .5), (-x - .012*k, -SHOP[1] - .11 if k == 0 else -f + .5)], -3., z - (.0 if k else .001), 'Granite', GRANITE*(1.25 if k == 0 else 1.))
    cw.slab([(-o + .01, -SHOP[1] - .115), (o - .01, -SHOP[1] - .115), (o - .01, -SHOP[1] + 1.5), (-o + .01, -SHOP[1] + 1.5)], -.5, FLOOR + .004, 'Granite', GRANITE*1.25)


# ---- on the roof and on the walls ---------------------------------------------------------
def sign(long, far, e=0., low=0.):
    """The letters along one side, in the frame of that side: u from -long/2 to long/2, looking out."""
    B = lambda u0, u1, d0, d1, z0, z1, tone, mat='Frame': mason.box(u0, u1, d0, d1, z0, z1, mat=mat, tone=tone) if False else boxes(L, u0 + long/2, u1 + long/2, z0, z1, d0, d1, mat, tone)
    h = long/2; L = far; m = 4.1; n = int(long/1.5); u = np.linspace(.2, long - .2, n)
    for a, b in ((.3 + e, .34 + e + m), (long - .34 - e - m, long - .3 - e)): boxes(L, a, b, 25.35 + low, 25.62 - low, -.75, -.25, 'Paint', YELLOW*.45)
    boxes(L, m + .6, long - m - .6, 25.62, 25.86, -.62, -.52, 'Paint', np.array([.02, .42, .22])); rods(L, .2, long - .2, np.array([25.3, 26.2, 26.75, 27.3]), -.86, .045, tone=ZINC*.7); boxes(L, u - .025, u + .025, TOP - .1, 27.7, -.90, -.85, 'Frame', ZINC*.7); boxes(L, u - .02, u + .02, TOP - .1, 25.4, -.5, -.46, 'Frame', ZINC*.7); boxes(L, u - .03, u + .03, 24.62, 24.66, -2.1, -.4, 'Frame', ZINC*.7)
    return h, m


def signs():
    for turn, long, at in ((0, 2*W, (0., -D)), (3, 2*D, (-W, 0.))):
        w = Way([(-W, -D), (W, -D)]) if turn == 0 else Way([(-W, D), (-W, -D)]); e = .9*(turn > 0); h, m = sign(long, w, e, .012*(turn > 0))
        for x in (.32 + e, long - .32 - e - m): mum(w, x, m)
        with mason.at(*at, turn): folded.letters('MƏRKƏZİ UNİVERMAQ', 0., 26.0, -.36, 1.30, .22, RED, 'Sign', long - 2*m - 2.2 - 2*e, True)


def mum(w, u, wide, z=25.61, high=1.95):
    """The three yellow letters, each one flat plate."""
    a = wide/3*.86; k = .30; t = np.linspace(np.pi, 2*np.pi, 13); r = a/2; zm = r*.9
    M = [(0, 0), (k, 0), (k, high*.62), (a/2, high*.20), (a - k, high*.62), (a - k, 0), (a, 0), (a, high), (a - k*.95, high), (a/2, high*.52), (k*.95, high), (0, high)]
    U = [(r + r*np.cos(x), zm + zm*np.sin(x)) for x in t] + [(a, high), (a - k, high)] + [(r + (r - k)*np.cos(x), zm + (zm - k)*np.sin(x)) for x in t[::-1]] + [(k, high), (0, high)]
    for i, q in enumerate((M, U, M)): prism(w, [(u + i*(wide - a)/2 + x, z + y) for x, y in q], -.47, -.13, 'Sign', YELLOW)


def small():
    """Air boxes on the walls, a pipe, masts and little houses on the roof."""
    r = cw.rng; w = bays.loop(rect(-W, W, -D, D)); s = w.s
    def air(u, z, d): boxes(w, u - .43, u + .43, z, z + .62, d, d + .32, 'Paint', WHITE*.82); boxes(w, u - .30, u + .22, z + .06, z + .56, d + .31, d + .335, 'Frame', LINE)
    L = s[4] - s[3]; C = s[4] - FIRST - PITCH*np.arange(BAYS)
    for k in range(BAYS):
        for e in (-1, 1):
            if r.random() < .8: air(C[k] + e*(1.2 + .5*r.random()), 18.95 + .3*r.random(), -.24)
            if e > 0 and r.random() < .7: air(C[k] + e*3.3, BELT + .12, .1)
    for u in (6.4, 9.6, 22.9): air(s[0] + u, BELT + .12, .15)
    p = s[4] - FIRST - PITCH*1.5; boxes(w, p - .06, p + .06, BELT, 23.3, .02, .14, 'Paint', STONE*.55)
    z = TOP - .26
    for x0, x1, y0, y1, h in ((-6., 5., 2., 11., 3.0), (6., 11., 14., 19., 2.4), (-11., -8., -14., -9., 1.6)): cw.slab([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z, z + h, 'Stone', STONE*.85); cw.slab([(x0 - .2, y0 - .2), (x1 + .2, y0 - .2), (x1 + .2, y1 + .2), (x0 - .2, y1 + .2)], z + h, z + h + .15, 'Pave', (.36, .33, .29))
    for x, y in ((-13.6, -28.2), (-12., -28.6), (8.6, -28.4), (9.4, -28.4), (9., -27.8), (-14., 20.)): mason.turned(x, -y, [(.05, z), (.05, 28.2), (.12, 28.2), (.12, 29.6), (0., 29.6)], 8, mat='Paint', tone=WHITE*.8, flat_sides=False)
    for k in range(14): x, y = -14 + 2.1*(k % 7)*2, -5 + 17*(k//7); cw.slab([(x, y), (x + 1.3, y), (x + 1.3, y + .8), (x, y + .8)], z, z + .9, 'Paint', WHITE*.6)
