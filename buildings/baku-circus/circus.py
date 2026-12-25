"""The circus. Curved parts are strips swept round the middle (`round_`), the parts of one bay lie in kit/mason.py's local axes turned to that bay: u to the right, d from the middle of the house, z up."""
import numpy as np
from math import sin, cos, pi, tan, radians
import mason as m, carve
from mason import at, rect, box, window, tube, disc, turned
from plaster import sheet, quad
import shape as S

CON = np.array((.665, .650, .610)); ROUGH = CON*.93; BLUE = np.array((.050, .105, .27)); DARK = np.array((.02, .021, .023)); METAL = np.array((.50, .51, .52)); IRON = np.array((.10, .11, .13))
WHITE, PINK, YELLOW = np.array((.72, .715, .68)), np.array((.68, .53, .50)), np.array((.68, .59, .34))
dice = np.random.default_rng(1967)
def T(t=None, k=.03): return (CON if t is None else t)*(1 + dice.normal(0, k))
def bay(j): return at(0, 0, j*4/S.BAYS)
HALF = lambda r: r*tan(S.STEP/2)

def round_(prof, a0, a1, n, tone, mat='HeroStone', tile=3., joint=False):
    """Sweeps a line of (radius, height) from the angle a0 to a1 (bays from the front). Going up the line, the outside lies to the right: outwards."""
    P = np.array(prof, float); A = np.linspace(a0, a1, n + 1)*S.STEP; run = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
    for i, ((r0, z0), (r1, z1)) in enumerate(zip(P[:-1], P[1:])):
        k = max(1, int(np.ceil(np.hypot(r1 - r0, z1 - z0)/.7))); t = np.linspace(0, 1, k + 1); r, z = r0 + (r1 - r0)*t, z0 + (z1 - z0)*t; nr, nz = z1 - z0, r0 - r1; l = np.hypot(nr, nz)
        a, r = np.meshgrid(A, r); z = np.broadcast_to(z[:, None], a.shape); V = np.stack([r*np.sin(a), r*np.cos(a), z], -1).reshape(-1, 3); N = np.stack([np.sin(a)*nr/l, np.cos(a)*nr/l, np.full(a.shape, nz/l)], -1).reshape(-1, 3)
        UV = np.stack([a*30.1/tile, np.broadcast_to((run[i] + l*t)[:, None], a.shape)/tile], -1).reshape(-1, 2)
        with at(0, 0): m.put(mat, V, N, m.grid_faces(n + 1, k + 1), UV, tone, joint)

def slab(out, u0, u1, tone, mat='HeroStone', worn=.02):
    """An outline of (d, z) made w thick between u0 and u1: a fin."""
    P = np.array(out, float); n = len(P); c = P.mean(0); Q = c + (P - c)*(1 - worn/np.maximum(np.linalg.norm(P - c, axis=1), .1))[:, None]; o = dice.random(2)*5
    for u, s, w in ((u0, -1, u0 + worn), (u1, 1, u1 - worn)):
        Z = np.linspace(P[:, 1].min(), P[:, 1].max(), 2); V = np.stack([np.full(n, u), Q[:, 0], Q[:, 1]], 1); m.put(mat, V, np.tile([s, 0, 0.], (n, 1)), [[0, i, i + 1] for i in range(1, n - 1)], (Q + o)/3., tone)
        for i in range(n): j = (i + 1) % n; e = P[j] - P[i]; f = np.array([e[1], -e[0]])/np.linalg.norm(e); f = f if f@((P[i] + P[j])/2 - c) > 0 else -f; quad([(u, *Q[i]), (u, *Q[j]), (w, *P[j]), (w, *P[i])], (s*.7, *(f*.7)), tone, mat)
    for i in range(n):
        j = (i + 1) % n; e = P[j] - P[i]; f = np.array([e[1], -e[0]])/np.linalg.norm(e); f = f if f@((P[i] + P[j])/2 - c) > 0 else -f; k = max(1, int(np.linalg.norm(e)/1.4))
        for q in range(k): a, b = P[i] + e*q/k, P[i] + e*(q + 1)/k; quad([(u0 + worn, *a), (u1 - worn, *a), (u1 - worn, *b), (u0 + worn, *b)], (0, *f), tone*.98, mat)


# --- the round walls ----------------------------------------------------------------------------------------------------------------------------------------------
def fins():
    for j in range(S.BAYS):
        with bay(j + .5): w = S.FIN_W/2; slab([(28.7, S.FOOT), (S.FIN + .06, S.FOOT), (S.FIN + .06, 0.), (S.FIN - .06, S.FIN_TOP[0]), (S.WALL - .05, S.FIN_TOP[1]), (28.7, S.FIN_TOP[1])], -w, w, T(ROUGH, .035))
        with bay(j + .5):          # the mast on it, held by two short arms
            top = 15.0 + dice.normal(0, .04); lean = dice.normal(0, .02); tube([(0, S.WALL + .30, 11.35), (lean, S.WALL + .30, top)], .042, 7, tone=IRON*(.7, .8, 1.3)); turned(lean, S.WALL + .30, [(.01, top - .02), (.075, top + .03), (.075, top + .08), (.01, top + .13)], 8, False, mat='HeroPaint', tone=IRON)
            for z in (11.45, 11.80): tube([(0, S.WALL - .05, z - .1), (0, S.WALL + .30, z)], .02, 5, tone=IRON)

def band():
    """The high band over the windows. In every second bay it has nine small openings, five with a screen."""
    for j in range(S.BAYS):
        t = T(CON, .02); lo, hi = S.SLOTS; foot = [(S.GLASS - .1, S.HEAD + .05), (S.WALL, S.HEAD)]; head = [(S.WALL, S.TOP - .10), (S.WALL + .07, S.TOP - .06), (S.WALL + .07, S.TOP), (S.WALL - .5, S.TOP + .05)]
        if j % 2 == 0: round_([*foot, *head], j - .5, j + .5, 14, t); continue
        w = 2*1.94/9; E = [-1.94 + i*w for i in range(10)]; cut = sorted([x for i in range(9) for x in (E[i] + .035, E[i + 1] - .035)]); A = np.array([-HALF(S.WALL), *cut, HALF(S.WALL)])/HALF(S.WALL)*.5; A[0], A[-1] = -.5, .5
        for i in range(len(A) - 1):
            a, q = j + A[i], j + A[i + 1]; round_([*foot, (S.WALL, lo)], a, q, 1, t); round_([(S.WALL, hi), *head], a, q, 1, t)
            if i % 2 == 0: round_([(S.WALL, lo), (S.WALL, hi)], a, q, 1, t); continue
            k = i//2; deep = .10 if k % 2 == 0 else .42; r = S.WALL
            with bay(j):
                u0, u1 = [np.tan(x*S.STEP)*r*np.cos(x*S.STEP) for x in (A[i], A[i + 1])]; d0, d1 = [r*np.cos(x*S.STEP) for x in (A[i], A[i + 1])]; g = t*.8
                quad([(u0, d0, lo), (u1, d1, lo), (u1, d1 - deep, lo), (u0, d0 - deep, lo)], (0, 0, 1), g); quad([(u0, d0, hi), (u1, d1, hi), (u1, d1 - deep, hi), (u0, d0 - deep, hi)], (0, 0, -1), g)
                quad([(u0, d0, lo), (u0, d0 - deep, lo), (u0, d0 - deep, hi), (u0, d0, hi)], (1, 0, 0), g); quad([(u1, d1, lo), (u1, d1 - deep, lo), (u1, d1 - deep, hi), (u1, d1, hi)], (-1, 0, 0), g)
                quad([(u0, d0 - deep, lo), (u1, d1 - deep, lo), (u1, d1 - deep, hi), (u0, d0 - deep, hi)], (0, 1, 0), DARK*3 if deep > .2 else t*.75)
                if deep < .2:
                    for x in np.linspace(u0 + .045, u1 - .045, 5):
                        for z in np.linspace(lo + .06, hi - .06, 6): d = d0 + (d1 - d0)*(x - u0)/(u1 - u0) - deep + .004; q = [(x + .027*cos(e), d, z + .027*sin(e)) for e in np.arange(6)*pi/3]; m.put('HeroPaint', q, np.tile([0, 1., 0], (6, 1)), [[0, i, i + 1] for i in range(1, 5)], np.zeros((6, 2)), DARK)

def rail():
    n = S.BAYS*4
    for z, r in ((S.TOP + .42, .022),): tube([(S.WALL*.994*np.sin(a), S.WALL*.994*np.cos(a), z) for a in np.linspace(0, 2*pi, n + 1)], r, 6, tone=IRON*1.2)
    for j in np.arange(S.BAYS*2)/2: a = (j + .25)*S.STEP; x, y = S.WALL*.994*sin(a), S.WALL*.994*cos(a); tube([(x, y, S.TOP - .02), (x, y, S.TOP + .42)], .018, 5, tone=IRON*1.2)

def balconies():
    """The front: two rows of windows over sloped sills, and under them the deep porch with the doors."""
    a0, a1 = S.FRONT[0] - .5, S.FRONT[-1] + .5; n = 50
    round_([(S.GLASS - .2, S.HEAD2), (30.42, S.HEAD2 - .02), (30.42, S.BAND3), (S.GLASS - .04, S.SILL3 + .01), (S.GLASS - .2, S.SILL3 + .01)], a0, a1, n, T()); round_([(S.DOORS - .1, S.LINTEL + .14), (30.46, S.LINTEL), (30.46, S.BAND2), (S.GLASS - .04, S.SILL2 + .01), (S.GLASS - .2, S.SILL2 + .01)], a0, a1, n, T())
    w = 2*(HALF(S.GLASS) - .21)
    for j in S.FRONT:
        with bay(j):
            for z0, z1, kinds in ((S.SILL3, 7.80, [0, 2, 8, 10, 12, 16, 18, 26]), (7.80, S.HEAD + .06, [6, 14, 22, 30]), (S.SILL2, S.HEAD2 + .02, [6, 14, 22, 30, 6, 14, 22, 30, 5])):          # curtains under a strip of dark glass; dark below
                e = w + .16; window(rect(0, e, z0 - .02*(z0 != 7.8), z1), S.GLASS, cols=(.2, .4, .6, .8), bars=(), frame=.07, sash=.06, wood=BLUE, kind=kinds, foot=True)
            # doors: dark glass in blue frames between beige posts
            h = HALF(S.DOORS); window(rect(0, 2*h - .5, 0., S.LINTEL + .16), S.DOORS, cols=(.25, .5, .75), bars=(.74,), frame=.08, sash=.08, wood=BLUE*.8, kind=[6, 14, 22, 30])
            for s in (-1, 1): box(*sorted((s*(h - .27), s*(h + .06))), S.DOORS - .2, S.DOORS + .12 + .004*(s > 0), -.1, S.LINTEL + .16, tone=T(CON*np.array((.92, .84, .68))), bevel=.02)
            box(-.55, .55, 27.2, 27.55, S.LINTEL + .01, S.LINTEL + .075, mat='HeroPaint', tone=np.array((.5, .5, .48)), bevel=.01)
    round_([(31.4, S.FOOT), (31.4, .0), (S.DOORS - .1, .005)], a0, a1, n, T(CON*.70), 'HeroStep', 2.)          # floor of the porch
    for s, a in ((-1, a0), (1, a1)):          # its two ends
        with bay(a): u0, u1 = sorted((s*-.05, s*.21)); box(u0, u1, S.DOORS - .3, 29., -.1, S.LINTEL + .2, tone=T(CON*np.array((.95, .88, .74))), bevel=.01)

def panel(j):
    """The wall of hollow blocks in white, pink and yellow before a wall of glass bricks."""
    s = np.sign(j); h = HALF(S.WALL) - S.FIN_W/2; p = 2*h/3.5; rows = 10; z0 = .24; H = (S.HEAD - .02 - z0)/rows
    with bay(j):
        sheet(rect(0, 2*h + .3, -.5, S.HEAD + .1), [], S.WALL - .62, DARK*4, 1., mat='HeroPaint'); g = .195; nu, nz = int((2*h + .2)/g), int((S.HEAD + .1)/g)
        for a in range(nu):
            for b in range(nz): u, z = (a - nu/2 + .5)*g, (b + .5)*g; quad([(u - .088, S.WALL - .60, z - .088), (u + .088, S.WALL - .60, z - .088), (u + .088, S.WALL - .60, z + .088), (u - .088, S.WALL - .60, z + .088)], (dice.normal(0, .02), 1, dice.normal(0, .02)), np.array((.17, .185, .175))*dice.uniform(.6, 1.25), 'HeroPaint')
        for row in range(rows):
            zt = S.HEAD - .02 - row*H
            for i in range(4):
                k = 2*i + (1 if row % 2 == (0 if s < 0 else 1) else 0); u = -h + k*p/2
                q = (k + row) % 8 if s < 0 else (k - row) % 8; c = T({3: YELLOW, 5: PINK}.get(q, WHITE) if s < 0 else {4: YELLOW, 2: PINK}.get(q, WHITE), .035); f0, f1 = S.WALL - .50, S.WALL - .12; cz = zt - H*.50
                L = [(max(-h - .15, min(h + .15, u + x)), z) for x, z in ((-.325*p, zt - H + .004), (.325*p, zt - H + .004), (.395*p, zt - .004), (-.395*p, zt - .004))]; edge = abs(u) > h - .1
                if edge: L = [(max(-h - .05, min(h + .05, a)), z) for a, z in L]
                r = .275; D = disc(u, cz, r, 26); hole = [D] if not edge else []
                carve.plate(L, hole, f0, f1, tone=c, bevel=.015)
                carve.edge(D, [(0., .15), (.03, .175), (.075, .175), (.095, .15), (.095, -.02)], f1, tone=c); inner = c*({5: (.42, .20, .26)} if s < 0 else {2: (.42, .20, .26)}).get(q, (.42, .38, .30) if q == (3 if s < 0 else 4) else (.34, .36, .36)); carve.edge(D, [(-.005, -.36), (-.005, .15), (.002, .152)], f1, tone=inner)
                if edge: q_ = [(a, z) for a, z in D]; V = np.array([(a, f1 + .01, z) for a, z in q_]); m.put('HeroPaint', V, np.tile([0, 1., 0], (len(V), 1)), [[0, i_, i_ + 1] for i_ in range(1, len(V) - 1)], np.zeros((len(V), 2)), DARK*3)

def tall(j):
    """A bay of glass from the ground to the band, in blue frames."""
    w = 2*(HALF(S.GLASS) - .21) + .16
    with bay(j): window(rect(0, w, .34, S.HEAD + .06), S.GLASS, cols=(.25, .49, .54, .77), bars=tuple(np.arange(1, 9)/9), frame=.09, sash=.055, wood=BLUE, kind=[6, 14, 22, 30])

def back(j):
    """The bays of the back: plastered wall with two rows of windows; in the middle the gate for lorries, beside it two doors."""
    w = 2*HALF(S.WALL - .35); d = S.WALL - .35; k = (j - 20); H = [] if j % 2 else [rect(0, 2.5, 5.55, 7.05), rect(0, 2.5, 2.35, 3.85)]; gate = rect(0, 3.3, .0, 3.9) if k == 0 else rect(0, 1.3, .0, 2.3) if abs(k) in (3, 7) else None
    if gate: H = [h for h in H if h[0][1] > 5] + [gate]
    with bay(j):
        sheet(rect(0, w, S.FOOT, S.HEAD + .06), H, d, T(CON, .025), 1.)
        for h in H:
            m.around(h, [(0, -.30), (0, .0)], d, tone=CON*.8)
            if h is gate:
                c = BLUE*1.2 if k else np.array((.30, .31, .32)); lo, hi = h[0], h[2]; box(lo[0], hi[0], d - .30, d - .20, -.05, hi[1] + .02, mat='HeroPaint', tone=c, bevel=0); n = 11 if k == 0 else 4
                for i in range(n): u = lo[0] + (i + .5)*(hi[0] - lo[0])/n; box(u - .03, u + .03, d - .21, d - .175, .05, hi[1] - .05, mat='HeroPaint', tone=c*.9, bevel=.01)
            else: window(h, d - .16, cols=(.33, .67), bars=(), frame=.07, wood=BLUE); box(h[0][0] - .1, h[1][0] + .1, d - .05, d + .09, h[0][1] - .09, h[0][1] + .01, tone=T(CON*.95), bevel=.015)

def walls():
    fins(); band(); rail(); balconies(); [panel(j) for j in S.PANELS]; [tall(j) for j in S.TALL]; [back(j) for j in range(10, 31)]
    for a, b in ((2.5, 9.5), (-9.5, -2.5)): round_([(S.GLASS + .36, S.FOOT), (S.GLASS + .36, .32), (S.GLASS - .2, .36)], a, b, 28, T(ROUGH*.95))
    round_([(28.75, S.FOOT), (28.75, S.TOP)], 2.5, 37.5, 140, DARK*2, 'HeroPaint', joint=True); round_([(28.75, S.LINTEL + .2), (28.75, S.TOP)], -2.5, 2.5, 20, DARK*2, 'HeroPaint', joint=True); round_([(S.DOORS - .3, -.3), (S.DOORS - .3, S.LINTEL + .3)], -2.6, 2.6, 20, DARK*2, 'HeroPaint', joint=True)


# --- the roof ----------------------------------------------------------------------------------------------------------------------------------------------------------
def height(r):
    """The roof at the radius r: a smooth line through the measured points."""
    D = S.DOME[::-1]; x, y = D[:, 0], D[:, 1]; h = np.diff(x); k = np.diff(y)/h; s = np.r_[0., (k[:-1] + k[1:])/2, k[-1]*1.02]; r = np.clip(np.asarray(r, float), 0, x[-1]); i = np.clip(np.searchsorted(x, r, 'right') - 1, 0, len(h) - 1); t = (r - x[i])/h[i]
    return y[i]*(1 + 2*t)*(1 - t)**2 + s[i]*h[i]*t*(1 - t)**2 + y[i + 1]*t*t*(3 - 2*t) + s[i + 1]*h[i]*t*t*(t - 1)

def dome():
    R = np.linspace(S.DOME[0][0], .0, 30); n = 200; A = np.linspace(0, 2*pi, n + 1); r, a = np.meshgrid(R, A, indexing='ij'); z = height(r); s = (height(r + .02) - height(np.maximum(r - .02, 0)))/(np.minimum(r + .02, 40) - np.maximum(r - .02, 0)); l = np.hypot(1, s)
    V = np.stack([r*np.sin(a), r*np.cos(a), z], -1); N = np.stack([-s/l*np.sin(a), -s/l*np.cos(a), 1/l], -1); t = np.random.default_rng(5).normal(1, .035, n)
    with at(0, 0):
        for i in range(n): k = [i, i + 1]; m.put('HeroZinc', V[:, k].reshape(-1, 3), N[:, k].reshape(-1, 3), m.grid_faces(2, len(R)), np.zeros((2*len(R), 2)), METAL*t[i])
        for i in range(n):
            r1 = 2.6 if i % 8 == 0 else 5.5 if i % 4 == 0 else 10.5 if i % 2 == 0 else 16.; q = np.linspace(S.DOME[0][0] - .02, r1, max(4, int((S.DOME[0][0] - r1)/1.05))); a_ = A[i]; tube([(x*sin(a_), x*cos(a_), float(height(x)) + .012) for x in q], .021, 4, mat='HeroZinc', tone=METAL*.92)
        round_([(S.WALL - .52, S.TOP + .02), (S.DOME[0][0] - .5, S.TOP + .03)], 0, S.BAYS, 160, METAL*.7, 'HeroZinc'); round_([(S.DOME[0][0] + .02, S.TOP), (S.DOME[0][0] + .02, S.DOME[0][1] + .03), (S.DOME[0][0] - .1, S.DOME[0][1] + .05)], 0, S.BAYS, 200, METAL*.9, 'HeroZinc')
        turned(0, 0, [(3.4, 25.7), (3.4, 26.32), (3.2, 26.42), (.5, 26.62), (0.01, 26.64)], 40, False, mat='HeroZinc', tone=METAL*.95)
        tube([(-1.6, 0, 26.3), (-1.6, 0, S.MAST)], .06, 8, tone=IRON)

def hood(deg, r0, r1, w, h, lean, louver=False):
    """A shell like half a cone lying on the roof, open to the outside. r0: radius of its mouth, r1: where it dies into the roof."""
    n, k = 15, 13; t = np.linspace(0, 1, k); f = np.linspace(0, pi, n); tt, ff = np.meshgrid(t, f, indexing='ij')
    def skin(g):          # g: how much smaller (the inside)
        ww, hh = np.maximum(w/2*(1 - tt)**.75 - g, .0), np.maximum(h*(1 - tt)**.85 - g, 0); x = ww*np.cos(ff); up = hh*np.sin(ff)**.9; d = r0 + (r1 - r0)*tt + lean*np.sin(ff)*(1 - tt)**2; rr = np.hypot(x, d); return np.stack([x, d, height(np.minimum(rr, 29.5)) - .03 - .45*tt**6 + up], -1)
    def norm(X, s): a, b = np.gradient(X, axis=0), np.gradient(X, axis=1); N = np.cross(a, b); N /= np.maximum(np.linalg.norm(N, axis=-1), 1e-9)[..., None]; c = X[:, n//2:n//2 + 1]*0 + X.mean(1, keepdims=True) - np.array([0, 0, .3]); return N*np.where(((X - c)*N).sum(-1, keepdims=True) > 0, 1, -1)*s
    with at(0, 0, deg/90):
        O, I = skin(0.), skin(.11); F = m.grid_faces(n, k); lead = METAL*dice.uniform(.92, 1.02)
        m.put('HeroZinc', O[:-1].reshape(-1, 3), norm(O, 1)[:-1].reshape(-1, 3), m.grid_faces(n, k - 1), np.zeros((n*(k - 1), 2)), lead); j = 2 if louver else 9; m.put('HeroZinc', I[:j].reshape(-1, 3), norm(I, -1)[:j].reshape(-1, 3), m.grid_faces(n, j), np.zeros((n*j, 2)), lead*.85)
        for i in range(n - 1): quad([tuple(O[0, i]), tuple(O[0, i + 1]), tuple(I[0, i + 1]), tuple(I[0, i])], (0, 1, .2), lead*1.05, 'HeroZinc')          # the lip
        for i in range(2, n - 2, 2): tube([tuple(p + np.array([0, 0, .012])) for p in O[:-2, i]], .018, 4, mat='HeroZinc', tone=lead*.92)
        c = I[j - 1]; m.put('HeroPaint', c, np.tile([0, 1., 0], (n, 1)), [[0, i, i + 1] for i in range(1, n - 1)], np.zeros((n, 2)), DARK*2)          # dark at the end of it

def roof():
    dome(); [hood(a, 10.35, 4.3, 3.5, 2.05, .55) for a in S.HOODS]; [hood(a, 26.6, 23.2, 1.9, 1.55, .1, True) for a in S.LOW]


def build(parts=None):
    todo = dict(walls=walls, roof=roof)
    for k, g in todo.items():
        if not parts or k in parts: g()


def hull():
    def ring(r, n=40, a=0.): t = (np.arange(n) + a)*2*pi/n; return list(zip(r*np.sin(t), -r*np.cos(t)))
    def wedge(r0, r1, a0, a1, z0, z1): t0, t1 = a0*S.STEP, a1*S.STEP; m.hull_prism([(r0*sin(t0), -r0*cos(t0)), (r1*sin(t0), -r1*cos(t0)), (r1*sin(t1), -r1*cos(t1)), (r0*sin(t1), -r0*cos(t1))], z0, z1)
    m.hull_prism(ring(S.DOORS), S.FOOT, 12.); o = (S.FIN + .06)/cos(.02)
    for j in range(S.BAYS):
        if j in (0, 1, 2, 38, 39): wedge(24., 31.4/cos(S.STEP/2), j - .5, j + .5, S.FOOT, 0.); wedge(24., 30.5/cos(S.STEP/2), j - .5, j + .5, S.LINTEL, 12.1)
        else: wedge(24., S.WALL/cos(S.STEP/2), j - .5, j + .5, S.FOOT, 12.1)
    for j in range(S.BAYS):
        t = (j + .5)*S.STEP; e, f = np.array([sin(t), -cos(t)]), np.array([cos(t), sin(t)]); P = [e*29. - f*.26, e*(S.FIN + .06) - f*.26, e*(S.FIN + .06) + f*.26, e*29. + f*.26]; m.hull_prism([tuple(q) for q in P], S.FOOT, 11.)
    for r, z0, z1 in ((29.6, 12., 14.), (25., 13.9, 18.), (18.5, 17.9, 22.), (10.6, 21.9, 26.6)): m.hull_prism(ring(r, 20), z0, z1)
