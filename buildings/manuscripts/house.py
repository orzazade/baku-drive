"""The Institute of Manuscripts, once the school of Taghiyev for girls, wall by wall round its plan (shape.py). Local axes as in kit/mason.py: u to the right, d out of the wall, z up."""
import numpy as np
from math import sin, cos, pi, tau, radians, hypot
import mason as m, carve, baroque as b, finestone as fs, moorish as mo, palazzo as p, painted
from mason import at, rect, moulding, box, boxes, turned, window, tube, flat
from plaster import quad
import outline as ol, shape as S, garden

fs.JOINT = .74          # flat stones, joints 3 to 6 mm filled nearly level
W = ol.walls(S.LINE); rng = np.random.default_rng(1901)
ROWS = np.sort(np.concatenate([S.ZERO + S.ROW*np.arange(-20, 14), S.ZERO + S.DARK + S.ROW*np.arange(-20, 14)]))
def T(c=None, e=.04): return np.asarray(S.LIGHT*.98 + S.OCHRE*.02 if c is None else c)*(1 + rng.normal(0, e))
TRIM = (S.LIGHT*.72 + S.OCHRE*.28)*.95; LIP = S.LIGHT*.9 + S.OCHRE*.1


# --- stone ------------------------------------------------------------------------------------------------------------------------------------------------
def striped(top=99., low=0.):
    """Light and ochre courses by turns up to `top`; above it the courses are light, with an ochre stone now and then."""
    def look(n, u, z, r):
        k = (((z - S.ZERO) % S.ROW) < S.DARK) & (z < top) & (z > low); odd = r.random(n) < np.where(z < top, .003, .08); k = k ^ odd
        c = np.where(k[:, None], S.OCHRE*(1 + r.normal(0, .035, n))[:, None]*np.stack([np.ones(n), 1 + r.normal(0, .014, n), 1 + r.normal(0, .035, n)], 1), S.LIGHT*(1 + r.normal(0, .025, n))[:, None]*np.stack([np.ones(n), 1 + r.normal(0, .006, n), 1 + r.normal(0, .015, n)], 1)); return c, r.normal(0, .0008, n)
    return look

def smooth(c, e=.03): return lambda n, u, z, r: (np.asarray(c)*(1 + r.normal(0, e, n))[:, None]*np.stack([np.ones(n), 1 + r.normal(0, .007, n), 1 + r.normal(0, .02, n)], 1), r.normal(0, .0008, n))

def lay(u0, u1, z0, z1, d=0., holes=(), look=None, seed=0, zs=None, length=(.42, .95), core=(.04, .04)): fs.wall(u0, u1, z0, z1, d, holes=holes, zs=ROWS if zs is None else zs, look=look or striped(), length=length, seed=abs(int(seed)), bevel=.003, sink=.0025, core=core)

def side(u, d0, d1, z0, z1, s, look=None, zs=None):
    """The narrow face where a wall steps from d0 out to d1; s = 1: it looks to the right."""
    n = d1 - d0
    with (at(u, -d1, 1) if s > 0 else at(u, -d0, 3)): lay(0., n, z0, z1, 0., look=look, seed=u*31 + z0*7, zs=zs, core=(0., 0.))

def frieze(u0, u1, z0, z1, R, pitch=.245):
    """The row of small pointed niches that stands on a ledge and carries the wall above."""
    n = max(1, round((u1 - u0)/pitch)); w = (u1 - u0)/n; h = z1 - z0; H = []
    for i in range(n): c = u0 + (i + .5)*w; a = w*.36; H.append([(c - a, z0 + .035), (c + a, z0 + .035), (c + a, z0 + h*.52), (c + a*.72, z0 + h*.72), (c, z0 + h*.90), (c - a*.72, z0 + h*.72), (c - a, z0 + h*.52)])
    k = 8
    for j in range(0, n, k):
        q = H[j:j + k]; x0, x1 = u0 + j*w - (.03 if j == 0 else 0.), u0 + min(j + k, n)*w + (.03 if j + k >= n else 0.); carve.plate([(x0, z0), (x1, z0), (x1, z1), (x0, z1)], q, -R*.86, -.014, bevel=0., tone=T(LIP))
    flat(rect((u0 + u1)/2, u1 - u0 + .06, z0, z1), -min(R*.84, .082), tone=TRIM*.62); us = u0 + np.arange(1, n)*w; turned(us, np.full(n - 1, .0), [(.0, z0 - .01), (.028, z0), (.034, z0 + h*.10), (.022, z0 + h*.16), (.022, z0 + h*.42), (.040, z0 + h*.52), (.0, z0 + h*.60)], 6, False, tone=T(TRIM))

def ledge(path, z, out=.07, h=.15):
    """A thin moulding under the niches."""
    moulding(path, [(-.08, z - .012), (.012, z), (.02, z + h*.22), (out*.55, z + h*.38), (out*.6, z + h*.55), (out, z + h*.66), (out, z + h*.94), (-.08, z + h + .02)], stone=1.6, wet=.3, tint=1.)

def stalactites(u0, u1, z0, z1, n, d=0., high=.19):
    """The row of small vaults: arches above, hanging drops below."""
    w = (u1 - u0)/n; soft = lambda x, e: np.clip(.5 - x/e, 0, 1)
    def H(P):
        a = np.abs(((P[..., 0] - u0)/w) % 1 - .5); t = (P[..., 1] - z0)/(z1 - z0); b_ = .5 - a                      # a: from the middle of an arch, b_: from the drop between two
        wide = np.where(t < .60, .36, .36*np.clip((.90 - t)/.30, 0, 1)**.62); edge = a - wide; g = np.where(t > .46, np.where(edge > 0, .66, .22), 0.)                # the pointed opening in a flat field
        g = np.maximum(g, .98*soft(np.abs(edge - .045) - .035, .06)*(t > .46)); g = np.where(t > .945, 1., g)                                                       # its raised edge, the band on top
        for lo, hi, h0, h1, top in ((.34, .62, .10, .19, .92), (.17, .36, .065, .115, .70), (.05, .19, .04, .055, .50)): k = np.clip((t - lo)/(hi - lo), 0, 1); g = np.maximum(g, np.where((t > lo) & (t < hi), top*soft(b_ - (h0 + (h1 - h0)*k**2), .05), 0.))
        g = np.maximum(g, .52*np.sqrt(np.clip(1 - (b_/.06)**2 - ((t - .06)/.055)**2, 0, 1)))
        for lo, hi, r in ((.40, .74, .15), (.26, .44, .07)): k = np.clip((t - lo)/(hi - lo), 0, 1); g = np.maximum(g, .62*np.sqrt(np.clip(1 - (a/(r*np.sin(k*pi)**.7 + .001))**2, 0, 1))*(t > lo)*(t < hi))
        return g
    carve.relief(u0, u1, z0, z1, H, d, high, step=.022, tone=T(TRIM), dark=.55)

def lean(z0, k, make):
    """Work laid while this runs leans out by k for each metre above z0: the hollow of a cornice."""
    o, u, d = m.here[-1]; M = np.array([u, d, [0, 0, 1.]])
    def warp(V, N): V = np.array(V, float); V[:, 1] += (V[:, 2] - z0)*k; N = np.array(N, float); N[:, 2] -= N[:, 1]*k; return o + V@M, N@M
    m.warp = warp
    try: make()
    finally: m.warp = None

def lobe(Q, kind=0):
    """One figure of the carved bands inside -1..1: two stems that swell, cross and roll up, with a bud between them."""
    X = np.stack([np.abs(Q[..., 0]), Q[..., 1]], -1); g = np.zeros(X.shape[:-1])
    if kind == 0: L = [([(.0, -.95), (.42, -.62), (.70, -.18), (.42, .22), (.12, .40), (.30, .66), (.62, .60), (.60, .34), (.40, .36)], .13), ([(.0, .98), (.45, .92), (.92, .70)], .12), ([(.0, -.98), (.5, -.90), (.95, -.70)], .12)]
    elif kind == 1: L = [([(.0, .95), (.30, .62), (.66, .30), (.74, -.12), (.40, -.46), (.10, -.40), (.20, -.16), (.42, -.20)], .13), ([(.06, -.95), (.40, -.80), (.80, -.86)], .12), ([(.86, .95), (.70, .66), (.94, .42)], .10)]
    else: L = [([(.0, -.90), (.50, -.70), (.78, -.10), (.50, .46), (.0, .80)], .12), ([(.95, -.95), (.62, -.80), (.95, -.40)], .11), ([(.95, .95), (.55, .84), (.95, .40)], .11)]
    for l, w in L: g = np.maximum(g, .92*carve.stroke(X, l, w, 1., .35))
    a = np.clip(X[..., 0]/.26, 0, 2); y = X[..., 1] + (.12 if kind == 0 else -.10 if kind == 1 else .0); bud = 1 - a**2 - (y/.42)**2*np.where(y > 0, 1 + a, 1.); g = np.maximum(g, np.where(bud > 0, .55 + .45*np.sqrt(np.clip(bud, 0, 1)), 0)*(1 - .45*(X[..., 0] < .035)))
    return g

def band(u0, u1, z0, z1, pitch, d, high, step=.022, kinds=(0,), turn=False, cut=None, tone=None):
    """A strip of such figures: along the wall, or upwards with turn."""
    n = max(1, round(((z1 - z0) if turn else (u1 - u0))/pitch))
    def H(P):
        a = (P[..., 0] - u0)/(u1 - u0); t = (P[..., 1] - z0)/(z1 - z0); s = (t if turn else a)*n; i = np.clip(np.floor(s), 0, n - 1); v = 2*(s - i) - 1; Q = np.stack([2*a - 1, v], -1) if turn else np.stack([v, 2*t - 1], -1); g = np.zeros(i.shape)
        for k, kind in enumerate(kinds): on = (i % len(kinds)) == k; g = np.where(on, lobe(Q*1.02, kind), g)
        return g
    carve.relief(u0, u1, z0, z1, H, d, high, step=step, tone=T(TRIM) if tone is None else tone, dark=.66, cut=cut)

def crown(u0, u1, L, wide, d=0.):
    """The carved hollow under a cornice: a bent strip with figures on it."""
    k = (.17 if L is S.MID else .20)/(L['cb1'] - L['cb0']); lean(L['cb0'], k, lambda: band(u0, u1, L['cb0'] + .02, L['cb1'] - .01, wide, d + .055, .040, step=.027, kinds=(2, 0) if wide > .32 else (0, 1)))


# --- windows ---------------------------------------------------------------------------------------------------------------------------------------------
def keel(u, w, z0, top, slope=30., r=None, n=6):
    """A flat pointed arch: small round shoulders, then straight lines to the point. The first two points are the foot."""
    h = w/2; b_ = radians(slope); r = r or min(.42*h, .40); xe = h - r + r*sin(b_); zs = top - xe*np.tan(b_) - r*cos(b_); q = [(h - r + r*cos(a), zs + r*sin(a)) for a in np.linspace(0, pi/2 - b_, n)]
    return [(u - h, z0), (u + h, z0)] + [(u + x, z) for x, z in q] + [(u, top)] + [(u - x, z) for x, z in q[::-1]]

def glass(line, d, part=.66, doors=0.):
    """One pane above, two sashes below; line is convex. doors: height of a second bar, for the way to the balcony."""
    q = np.array(line, float); lo, hi = q.min(0), q.max(0); z = lo[1] + (hi[1] - lo[1])*part; k = dict(frame=.065, sash=.06, wood=S.WOOD, kind=p.PANES, foot=True); a = [tuple(x) for x in m.clip([tuple(x) for x in q], (hi[0], z), (lo[0], z), True)]; c = [tuple(x) for x in m.clip([tuple(x) for x in q], (lo[0], z), (hi[0], z), True)]
    if m.area(a) < m.area(c) and 0: a, c = c, a
    top, low = (a, c) if np.array(a)[:, 1].mean() > np.array(c)[:, 1].mean() else (c, a); window(top, d, cols=(), bars=(), **k); window(low, d, cols=(.5,), bars=(), **k) if not doors else (window(rect((lo[0] + hi[0])/2, hi[0] - lo[0], lo[1] + doors, z), d, cols=(), bars=(), **k), window(rect((lo[0] + hi[0])/2, hi[0] - lo[0], lo[1], lo[1] + doors), d, cols=(.5,), bars=(), **k))

def light(u, d, z, w=.5): box(u - w/2, u + w/2, d - .02, d + .09, z - .03, z + .02, mat='HeroPaint', tone=(.42, .43, .44), bevel=0.)

def sill(u, w, z, d, high=.10): box(u - w/2, u + w/2, d - .05, d + high*.55, z - .17, z - .07, tone=T(TRIM), bevel=.02); box(u - w/2 - .03, u + w/2 + .03, d - .06, d + high, z - .08, z + .006, tone=T(TRIM), bevel=.02)

def fluted(u, w, z0, z1, d):
    """The panel under a window of the ground floor: a row of slim bottles."""
    carve.edge(rect(u, w + .10, z0 - .04, z1 + .03), [(-.05, -.006), (-.04, .03), (.0, .03), (.01, -.006)], d, tone=T(TRIM)); n = 8
    def H(P): v = ((P[..., 0] - u + w/2)/w*n) % 1 - .5; t = (P[..., 1] - z0)/(z1 - z0); r = np.where(np.floor((P[..., 0] - u + w/2)/w*n) % 2 == 0, .16 + .26*np.clip(t - .1, 0, 1)**2, .42 - .26*np.clip(t, 0, 1)**.7); q = 1 - (v/r)**2 - np.clip(np.abs(t - .5)/.46, 0, 2)**14; return np.sqrt(np.clip(q, 0, 1))
    carve.relief(u - w/2, u + w/2, z0, z1, H, d, .05, step=.021, tone=T(TRIM))

def low_window(u, w, z0, z1, d, grille=False, cheeks=True, panel=True):
    """A window of the ground floor: square, with carved shoulders in its upper corners."""
    o = rect(u, w + .16, z0, z1); carve.edge(o, [(0, -.30), (0, -.012), (.012, .002)], d, tone=TRIM*.86); glass(o, d - .20)
    if cheeks:
        for e in (-1, 1):
            q = [(0, 0), (.20, 0), (.20, -.09), (.185, -.15), (.145, -.19), (.145, -.27), (.12, -.33), (.075, -.36), (.075, -.46), (.05, -.52), (0, -.56)]; carve.plate([(u + e*(-w/2 - .085 + x), z1 + .005 + z) for x, z in q][::e], [], d - .20, d - .02, tone=T(TRIM), bevel=.012)
        k = w/2 + .17; mo.strip([(u - k, z1 - .34), (u - k, z1 + .09), (u + k, z1 + .09), (u + k, z1 - .34)], .07, .05, d, tone=T(TRIM))
    if grille:
        for i in range(8): x = u - w/2 + (i + .5)*w/8; tube([(x, d - .06, z0 + .02), (x, d - .06, z1 - .01)], .008, 4, mat='HeroPaint', tone=S.IRON)
        for z in np.linspace(z0 + .3, z1 - .3, 4): tube([(u - w/2 - .07, d - .06, z), (u + w/2 + .07, d - .06, z)], .008, 4, mat='HeroPaint', tone=S.IRON)
    if panel: sill(u, w + .26, z0, d); fluted(u, w + .04, z0 - .70, z0 - .24, d); light(u, d, z0 - .84)
    return o

def up_window(u, L, d, w=1.33, panel=True):
    """A window of the upper floor under a flat pointed arch."""
    o = keel(u, w, L['sill'], L['apex']); op = mo.Opening(u, o, [o]); mo.reveal(op, d, deep=.32, lip=.07, back=.10, roll=.008, tone=T(LIP)); glass(m.grow(o, .02), d - .22, .60)
    if panel: sill(u, w + .20, L['sill'], d + .01); under(u, w + .02, L['sill'] - .64, L['sill'] - .19, d); light(u, d, L['sill'] - .80)
    return op.holes(.085)

def under(u, w, z0, z1, d): carve.edge(rect(u, w + .08, z0 - .03, z1 + .02), [(-.05, -.006), (-.04, .03), (.0, .03), (.01, -.006)], d, tone=T(TRIM)); band(u - w/2, u + w/2, z0, z1, w/3, d, .045, step=.018, kinds=(2, 0))

def hoods(U, a, u0, u1, L, d, ends=True):
    """One raised line that runs along the wall and rises over every window."""
    path = [(u0, L['hood'])] if ends else []
    for u in U:
        q = [(x, z) for x, z in keel(u, 2*a, L['hood'] - 1, L['apex'] + .30, r=.42)[2:]][::-1]; q = [(x, max(z, L['hood'])) for x, z in q]
        if not ends: path = []; q = [(u - a - .20, L['hood'])] + q + [(u + a + .20, L['hood'])]
        path += q
        if not ends: mo.strip(path, .085, .065, d, tone=T(TRIM))
        turned(u, d, [(0, L['apex'] + .30), (.05, L['apex'] + .30), (.06, L['apex'] + .35), (.05, L['apex'] + .40), (0, L['apex'] + .40)], 6, False, tone=T(TRIM))
    if ends: mo.strip(path + [(u1, L['hood'])], .085, .065, d, tone=T(TRIM))

def pipe(u, d, z0, z1, out=.10):
    t = np.array((.50, .45, .34)); L = [(z1, .36), (z1 - .45, .34), (z1 - 1.0, out), (z0, out)]
    for (a, x), (c, y) in zip(L[:-1], L[1:]): tube([(u, d + x, a + .02), (u, d + y, c - .02)], .055, 8, tone=t, mat='HeroPaint')
    box(u - .13, u + .13, d + .20, d + .50, z1 - .02, z1 + .30, mat='HeroPaint', tone=t, bevel=.03); [turned(u, d + out, [(.05, z), (.068, z), (.068, z + .05), (.05, z + .05)], 8, False, mat='HeroPaint', tone=t) for z in np.arange(z0 + 1.4, z1 - 1.2, 2.2)]


# --- one front ----------------------------------------------------------------------------------------------------------------------------------------------
def front(s, L, pl, pr, R, low=(), up=(), seed=0, top=None, niches=True, low_holes=(), up_holes=(), run=.31):
    """Plinth, striped wall in a shallow recess between piers, niches, plain wall above. pl, pr: width of the piers. low, up: holes of the windows."""
    a, q = pl or -run, s.L - pr + (0. if pr else run); top = top or L['cb0'] + .04; plain = smooth(S.PLINTH, .06); foot = np.r_[S.FOOT, -3., -1.6, np.arange(-1.2, L['led'], .37)]; st = striped(L['n0'] - .5)
    z = L['led'] - .02; zf = L['nl'] + .03 if niches else top; w = L['n1'] if niches else top
    lay(a, q, S.FOOT, z, -R + .05, holes=low_holes, look=plain, seed=seed + 1, zs=foot, length=(.55, 1.3)); lay(a, q, z, zf, -R, holes=[*low, *up], look=st, seed=seed + 2)
    for u0, u1, k in ((0., pl, 1), (s.L - pr, s.L, -1)):
        if u1 - u0 < .02: continue
        lay(u0 - (.05 if k > 0 and s.t0 > .5 else 0.), u1 + (.05 if k < 0 and s.t1 > .5 else 0.), S.FOOT, z, .05, look=plain, seed=seed + 3 + k, zs=foot, length=(.55, 1.3)); lay(u0, u1, z, w, 0., look=st, seed=seed + 5 + k)
        side(u1 if k > 0 else u0, -R + .05, .05, S.FOOT, z, k, plain, foot); side(u1 if k > 0 else u0, -R, 0., z, L['n0'] + .01 if niches else zf, k, st)
    if niches: frieze(a, q, L['n0'], L['n1'], R); lay(0., s.L, w, top, 0., look=st, seed=seed + 9)
    if niches: ledge([(a, -R), (q, -R)], L['nl'], out=R + .05, h=L['n0'] - L['nl'])

def paired(c): return [c + g*S.PAIR + e*S.HALF for g in (-1, 0, 1) for e in (-1, 1)]

def middle(s):
    L = S.MID; c = S.DOOR - S.XL; R = .30; d = -R; U = paired(c); lows = [u for u in U if abs(u - c) > 1.5]; z0, z1 = L['low']; low = [low_window(u, 1.0, z0, z1, d) for u in lows]; ups = []
    for i, u in enumerate(U):
        foot = 5.96 if abs(u - c) < 1.5 else L['sill']; op = mo.bulb(u, 1.12, foot, 8.94, .60, tip=70.); mo.reveal(op, d, deep=.32, lip=.05, back=.10, roll=.006, tone=T(LIP)); ups += op.holes(.065); line = mo.bulb(u, 1.26, foot, 8.94, .63, tip=70.).line; glass(line, d - .22, .76 if foot < 6 else .67, 1.72 if foot < 6 else 0.)
        if foot > 6: sill(u, 1.24, foot, d + .01); under(u, 1.08, 6.30, 6.72, d); light(u, d, 6.13)
    cellar = [keel(c + g*(S.PAIR + e*.69), .74, .0, .95, 24., .30) for g in (-1, 1) for e in (-1, 1)]
    for o in cellar: carve.edge(o, [(-.004, -.26), (-.004, .0), (.012, .003)], d + .05, tone=S.PLINTH*.8); glass(o, d - .12, .62)
    arch = [(c - .94, 0.), (c + .94, 0.), *keel(c, 1.88, 0., 3.84)[2:]]; hole = [rect(c, 3.0, .0, 4.40)]
    front(s, L, 1.02, .98, R, low=[*low, *hole], up=ups, seed=100, low_holes=[*cellar, *hole])
    # arches over the pairs, the line above, the small columns between
    r = .96; zc = 9.13; k = radians(72.); V = np.arccos(S.HALF/r); tip = zc + r/sin(k)
    for g in (-1, 0, 1):
        x = c + g*S.PAIR; q = []
        for e in (-1, 1): f = x + e*S.HALF; lo, hi = (pi + .34, V) if e < 0 else (pi - V, -.34); q += [(f + r*cos(t), zc + r*sin(t)) for t in np.linspace(lo, pi - k, 9)] + [(f, tip)] + [(f + r*cos(t), zc + r*sin(t)) for t in np.linspace(k, hi, 9)]
        q = [(q[0][0] - .12, q[0][1] - .02)] + q + [(q[-1][0] + .12, q[-1][1] - .02)]; mo.strip(q, .10, .075, d, tone=T(TRIM)); turned([x - S.HALF, x + S.HALF], [d + .02]*2, [(0, tip - .05), (.07, tip - .05), (.085, tip + .02), (.07, tip + .09), (0, tip + .09)], 8, False, tone=T(TRIM))
        z = L['sill'] if g else 5.96; column(x, d - .02, z, 8.25, 8.70, .088)
        if g: column(x, d - .02, z0, 3.46, 3.96, .092)
    mo.strip([(1.02, 10.08), (s.L - .98, 10.08)], .08, .055, d, tone=T(TRIM), caps=False)
    # upper wall
    stalactites(0., s.L, *S.STALK, 34); crown(.03, s.L - .03, L, .36)
    door(c, d); balcony(c, d)
    box(7.1 + 7.49 + .02, 7.1 + 7.49 + .66, -.02, .07, 1.95, 3.05, mat='HeroPaint', tone=(.045, .048, .050), bevel=.02)
    for u, z in ((U[0] + .22, 6.95), (U[1] + .22, 6.95), (U[4] + .20, 6.95), (U[5] + .22, 6.95)): p.cooler(u, d - .06, z)

def column(u, d, z0, zc, z1, r):
    """A small column between two windows, with a leafy head."""
    t = T(TRIM); box(u - r*1.7, u + r*1.7, d - r*1.2, d + r*1.7, z0 - .01, z0 + .10, tone=t, bevel=.01); turned(u, d, [(r*1.5, z0 + .09), (r*1.6, z0 + .13), (r*1.4, z0 + .19), (r*1.08, z0 + .22), (r, z0 + .30), (r*.95, zc - .05)], 14, False, tone=t); m.TRIM_WAS = None
    b.put(b.composite(.19), u, d, zc - .02, (r*.92/.19*1.22, r*.92/.19*1.15, (z1 - zc)/.40), tone=t, dirt=.35); box(u - .20, u + .20, d - .16, d + .20, z1 - .035, z1 + .05, tone=t, bevel=.012)

def door(c, d0):
    """The door under a flat pointed arch in a square field full of carving, with a drop-shaped flower in each upper corner."""
    d = d0; t = T(TRIM, .02); A = lambda o, foot=0.: [(c + .94 + o, foot), *keel(c, 1.88 + 2*o, foot, 3.84 + o*1.15, r=.39 + o)[2:-0 or None], (c - .94 - o, foot)]
    arch = [(c - .94, 0.), (c + .94, 0.), *keel(c, 1.88, 0., 3.84)[2:]]
    # the plate behind the carving, open at the arch, and its thick sides
    carve.plate([(c - 1.52, .0), (c - .94, .0), *[q for q in keel(c, 1.88, 0., 3.84)[2:][::-1]], (c + .94, .0), (c + 1.52, .0), (c + 1.52, 4.42), (c - 1.52, 4.42)], [], d - .55, d + .02, tone=t, bevel=.004)
    box(c - .96, c + .96, d - .55, d + .12, S.FOOT, .015, mat='HeroStep', tone=T(S.PLINTH*.9), bevel=.02)
    for e in (-1, 1): a, q = sorted((c + e*.945, c + e*1.56)); box(a, q, d - .1, d + .085, S.FOOT, 1.13, tone=T(S.PLINTH), bevel=.02)
    carve.edge([(c + 1.50, 1.12), (c + 1.50, 4.44), (c - 1.50, 4.44), (c - 1.50, 1.12)], [(-.17, .0), (-.165, .035), (-.11, .05), (-.10, .085), (-.05, .095), (-.04, .12), (.03, .12), (.05, -.02)], d, tone=t, shut=False, ends=True)
    carve.edge(A(.0, 1.12), [(-.006, -.10), (-.006, .03), (.03, .06), (.07, .065), (.08, .09), (.13, .095), (.15, .05), (.16, -.02)], d, tone=t, shut=False, ends=True)
    inside = np.array(keel(c, 1.88 + .36, 0., 3.84 + .21, r=.57)); w = 1.33
    def free(P): x = np.abs(P[..., 0] - c); r = inside[inside[:, 0] >= c - 1e-6]; r = r[np.argsort(r[:, 0])]; top = np.interp(x + c, r[:, 0], r[:, 1], right=-9.); return (P[..., 1] > top) & (x < w) & (P[..., 1] > 1.15) & (P[..., 1] < 4.27)
    drops = [(c + e*.90, 3.93, e) for e in (-1, 1)]
    def H(P):
        x, z = P[..., 0], P[..., 1]; a = np.abs(x - c); g = np.zeros(x.shape); n = 8; k = 2*w/n; i = np.floor((x - c + w)/k); v = 2*((x - c + w)/k - i) - 1
        for lo, hi, kind in ((3.92, 4.27, 1), (3.55, 3.92, 0), (3.18, 3.55, 1)): t_ = 2*(z - lo)/(hi - lo) - 1; g = np.where((z >= lo) & (z < hi), lobe(np.stack([v, t_], -1), kind), g)
        q = 2*(a - .985)/.345 - 1; zz = [(1.15, 1.56, 1), (1.56, 1.98, 0), (1.98, 2.18, 2), (2.18, 2.58, 1), (2.58, 3.18, 0)]
        for lo, hi, kind in zz: t_ = 2*(z - lo)/(hi - lo) - 1; g = np.where((z >= lo) & (z < hi) & (a > .985), lobe(np.stack([q, t_], -1), kind), g)
        for cx, cz, e in drops:
            X, Z = (x - cx)*e, z - cz; hgt = np.clip((Z + .24)/.56, 0, 1); lean_ = -.10*np.clip(hgt - .55, 0, 1)**1.3*2; half = .175*np.sqrt(np.clip(1 - ((hgt - .32)/.33)**2, 0, 1)); half = np.where(hgt > .32, .175*np.clip(1 - (hgt - .32)/.68, 0, 1)**.75, half); r = np.abs(X - lean_)/np.maximum(half, 1e-3); on = (Z > -.24) & (Z < .32) & (r < 1.18)
            bead = .75 + .25*np.sin(np.arctan2(Z + .06, X)*26); g = np.where(on, np.where(r > .80, bead, np.where(r > .70, .18, .30 + .55*lobe(np.stack([X/.12, (Z + .06)/.17], -1), 0))), g)
        return g
    carve.relief(c - w, c + w, 1.13, 4.29, H, d + .02, .055, step=.0145, tone=t, dark=.72, cut=free)
    leaves(c, d - .40)

def leaves(c, d):
    t = S.DOORWOOD; K = dict(mat='HeroWood'); line = keel(c, 1.92, .0, 3.86); m.solid(line, d - .10, d - .04, 'HeroWood', t*.8)
    mo.strip([(c - .87, .02), *keel(c, 1.74, 0., 3.72)[2:][::-1], (c + .87, .02)], .14, .07, d - .04, tone=t, mat='HeroWood')
    pent = [(c - .60, 2.93), (c + .60, 2.93), (c + .60, 3.08), (c, 3.43), (c - .60, 3.08)]; box(c - .90, c + .90, d - .05, d + .05, 2.56, 2.78, tone=t, bevel=.02, **K); pane(pent, d - .025); mo.strip(pent, .09, .05, d - .035, True, t*1.1, 'HeroWood')
    for e in (-1, 1):
        a, q = sorted((c + e*.008, c + e*.82)); box(a, q, d - .06, d, .02, 2.56, tone=t*(1 + rng.normal(0, .06)), bevel=.01, **K)
        for z in (1.98, 1.42, .86):
            x0, x1 = .19, .48; s = .06; o = [(c + e*x0, z), (c + e*x1, z + s), (c + e*x1, z + .43 - s*.2), (c + e*x0, z + .43 + s*.8)] if z > 1.9 else [(c + e*x0, z), (c + e*x1, z + s), (c + e*x1, z + .43 + s), (c + e*x0, z + .43)]; o = o[::e]; pane(o, d + .006); mo.strip(o, .035, .03, d, True, t*1.15, 'HeroWood')
            o = rect(c + e*.62, .13, z + .02, z + .45); pane(o, d + .006); mo.strip(o, .035, .03, d, True, t*1.15, 'HeroWood')
        tube([(c + e*.14, d + .05, .77), (c + e*.70, d + .05, .77)], .020, 6, tone=t*1.2, **K); [box(c + e*x - .02, c + e*x + .02, d - .01, d + .05, .75, .79, tone=t, bevel=0., **K) for x in (.18, .66)]
        carve.edge(rect(c + e*.42, .56, .16, .62), [(-.06, -.004), (-.05, .03), (.0, .035), (.02, -.004)], d, 'HeroWood', tone=t*1.15); carve.edge(rect(c + e*.42, .40, .24, .54), [(-.03, -.004), (-.02, .02), (.0, .02), (.01, -.004)], d, 'HeroWood', tone=t*1.15)
    box(c - .025, c + .025, d - .01, d + .03, .03, 2.55, tone=t, bevel=.01, **K); tube([(c + .10, d, 1.05), (c + .10, d + .06, 1.05), (c + .22, d + .06, 1.05)], .011, 6, tone=(.45, .33, .12), mat='HeroPaint')

def pane(o, d):
    o = np.array(o, float); o = o if m.area([tuple(q) for q in o]) > 0 else o[::-1]; q = o - o.min(0); flat([tuple(x) for x in o], d, 'HeroPane', (.8,)*3, uv=[(.80 + x*.05, .30 + z*.05) for x, z in q])

def balcony(c, d):
    """A stone slab on four brackets with an iron rail of rings and drops."""
    x, o = 2.36, 1.02 + d; t = T(TRIM)
    for u in (-2.12, -1.66, 1.66, 2.12): b.put(b.bracket(.34, 1.10, .62, head=False), c + u, d, 4.92, (.78, 1.18, .76), tone=T(TRIM), dirt=.35)
    box(c - x + .20, c + x - .20, d - .03, o - .22, 5.70, 5.78, tone=t, bevel=.02); box(c - x + .08, c + x - .08, d - .03, o - .08, 5.77, 5.86, tone=t, bevel=.03); box(c - x, c + x, d - .03, o, 5.85, 5.96, tone=t, bevel=.03)
    carve.edge(rect(c, 3.02, 4.92, 5.52), [(-.12, -.006), (-.11, .05), (-.05, .06), (-.03, .025), (.0, .025), (.01, -.006)], d, tone=T(TRIM))
    k = dict(mat='HeroPaint', tone=S.IRON); z0, z1 = 5.97, 6.78; f = o - .09; e = x - .10; P = [(c - e, d + .02), (c - e, f), (c + e, f), (c + e, d + .02)]
    for (a0, b0), (a1, b1) in zip(P[:-1], P[1:]):
        n = max(3, round(hypot(a1 - a0, b1 - b0)/.128)); v = np.array((a1 - a0, b1 - b0)); l = np.linalg.norm(v); v = v/l
        for z, r in ((z1, .020), (z1 - .10, .009), (z0 + .42, .009), (z0 + .07, .012)): tube([(a0, b0, z), (a1, b1, z)], r, 4 if r < .015 else 6, **k)
        for i in range(n + 1):
            q = np.array((a0, b0)) + v*l*i/n; tube([(*q, z0 - .01), (*q, z1)], .008, 4, **k)
            if i == n: continue
            g = q + v*l/n/2; w = l/n; ring = [(*(g + v*w*.40*cos(a)), z0 + .15 + .055*sin(a)) for a in np.linspace(0, tau, 9)]; tube(ring, .006, 4, **k)
            leaf = [(0, -.10), (.030, -.05), (.036, -.01), (.018, .04), (0, .09), (-.018, .04), (-.036, -.01), (-.030, -.05)]
            for h in (z0 + .28, z0 + .56): V = np.array([(*(g + v*x_), h + z_*(1 if h < z0 + .4 else -1)) for x_, z_ in leaf]); nn = np.array([v[1], -v[0]]); [m.put('HeroPaint', V + np.array([*(nn*s_*.004), 0]), np.tile([*(nn*s_), 0.], (8, 1)), [[0, j, j + 1] for j in range(1, 7)], np.zeros((8, 2)), S.IRON) for s_ in (-1, 1)]
    for a0, b0 in P[1:3]: tube([(a0, b0, z0 - .01), (a0, b0, z1 + .04)], .022, 6, **k); carve.balls([(a0, b0, z1 + .06)], .035, 6, **k)

def cheek(s, right):
    """The short side of the middle part."""
    L = {**S.SIDE, 'led': S.MID['led'], 'nl': S.MID['nl'], 'n0': S.MID['n0'], 'n1': S.MID['n1'], 'cb0': S.MID['cb0'], 'cb1': S.MID['cb1'], 'low': (2.36, 4.26)}; R = .28; pl, pr = (0., 1.0) if not right else (1.0, 0.); u = 1.28 if not right else s.L - 1.28
    low = low_window(u, 1.10, *L['low'], -R, panel=False); sill(u, 1.36, 2.36, -R); up = up_window(u, L, -R, 1.25); front(s, L, pl, pr, R, low=[low], up=up, seed=200 + 50*right); a, q = (.01, s.L - 1.0) if not right else (1.0, s.L - .01); hoods([u], .90, a, q, L, -R)
    stalactites(0., s.L, *S.STALK, 8); crown(.03, s.L - .03, S.MID, .36); mo.strip([(a, 10.08), (q, 10.08)], .07, .05, -R, tone=T(TRIM), caps=False)

def wing(s, right):
    L = S.SIDE; R = .12; pl, pr = (0., 1.95) if right else (1.95, 0.); U = [S.FIRST + i*S.PITCH for i in range(6)]; U = U if right else [s.L - u for u in U[::-1]]; low = [low_window(u, 1.12, *L['low'], -R, grille=not right) for u in U]; up = [h for u in U for h in up_window(u, L, -R)]
    front(s, L, pl, pr, R, low=low, up=up, seed=300 + 50*right); hoods(U, .93, pl, s.L - pr, L, -R); crown(.0, s.L, L, .30)
    for i in ((0, 4) if right else (4, 1) if 0 else (0, 4)): u = (U[i] + U[i + 1])/2; pipe(u + (.0 if right else .0), -R + .05, -1.8, L['cb0'] + .1, .07)
    for i in rng.choice(6, 3, replace=False): p.cooler(U[i] + .28, -R - .08, L['sill'] + .02)
    p.cooler(U[0 if right else 5] + .30, -R - .08, L['low'][0] + .02)

def bay(s, right, end=False):
    """The striped stretch on the flank next to a corner."""
    L = S.SIDE; R = .12; pl, pr = 1.0, 1.0
    if not end: pl, pr = (1.95, .9) if right else (.9, 1.95)
    u = 3.55 if right else s.L - 3.55
    if end: u = s.L/2
    low = low_window(u, 1.12, *L['low'], -R, grille=True); up = up_window(u, L, -R); front(s, L, pl, pr, R, low=[low], up=up, seed=400 + 50*right + 20*end); hoods([u], .93, pl, s.L - pr, L, -R); crown(.0, s.L, L, .30); p.cooler(u + (1.5 if right else -1.5), -R, 3.0); p.cooler(u + (1.5 if right else -1.5), -R, 3.55)

def groups(right):
    """Windows of the long flanks, metres from the front corner."""
    return [9.45, 11.65, 13.85, 18.1, 20.3, 22.5, 26.6, 28.8, 31.0] + ([35.2, 37.4, 39.6, 42.2] if right else [])

def plain(s, right):
    """The long smooth part of a flank: windows in threes."""
    L = S.SIDE; U = [g - (s_ := abs(S.END - S.WING)) for g in groups(right)]; U = [u for u in U if u < s.L - .9]; U = U if right else [s.L - u for u in U[::-1]]; look = smooth(S.PLAIN, .035); low, up, cell = [], [], []; zs = np.r_[S.FOOT, -3., -1.6, np.arange(-1.2, L['led'] - .1, .37), L['led'], np.linspace(L['led'], L['cb0'] + .04, 22)[1:]]
    for u in U:
        o = [(u - .60, 2.22), (u + .60, 2.22), (u + .60, 4.02), (u + .34, 4.18), (u, 4.24), (u - .34, 4.18), (u - .60, 4.02)]; carve.edge(o, [(-.004, -.28), (-.004, .0), (.012, .003)], 0., tone=S.PLAIN*.86); glass(o, -.18); low.append(o); sill(u, 1.5, 2.22, 0., .07)
        for i in range(8): x = u - .60 + (i + .5)*.15; tube([(x, -.05, 2.23), (x, -.05, 4.10)], .009, 4, mat='HeroPaint', tone=S.IRON)
        for z in (2.6, 3.2, 3.8): tube([(u - .60, -.05, z), (u + .60, -.05, z)], .009, 4, mat='HeroPaint', tone=S.IRON)
        up += up_window(u, L, 0., 1.20, panel=False); sill(u, 1.45, L['sill'], 0., .07)
        if rng.random() < .55: p.cooler(u + rng.choice([-1, 1])*1.05, .02, 6.3 + rng.uniform(-.3, .3))
        if rng.random() < .45: p.cooler(u + rng.choice([-1, 1])*1.05, .02, 3.1 + rng.uniform(-.3, .3))
    hoods(U, .84, 0, 0, L, 0., ends=False); gate = None
    if not right: g = s.L - 2.35; gate = rect(g, 1.10, -1.42, .82); cell.append(gate); carve.edge(gate, [(-.004, -.25), (-.004, .0), (.10, .03), (.12, -.01)], 0.05, tone=S.PLINTH*.9); m.solid(gate, -.24, -.16, 'HeroWood', S.WOOD*.75); [box(g - .40 + i*.2 - .008, g - .40 + i*.2 + .008, -.16, -.145, -1.3, .7, mat='HeroWood', tone=S.WOOD*.9, bevel=0.) for i in range(5)]
    lay(0., s.L, S.FOOT, L['led'] - .02, .05, holes=cell, look=smooth(S.PLINTH*.95), seed=600 + right, zs=zs, length=(.7, 1.6)); lay(0., s.L, L['led'] - .02, L['cb0'] + .04, 0., holes=low + up, look=look, seed=610 + right, zs=zs, length=(.7, 1.5))
    # the niches stand out here
    n = round(s.L/2.45); box(0., s.L, -.02, .12, L['n1'] - .01, L['n1'] + .05, tone=T(TRIM), bevel=.01); ledge([(0., 0.), (s.L, 0.)], L['nl'], out=.15, h=L['n0'] - L['nl'])
    with at(0, -.10): frieze(.0, s.L, L['n0'], L['n1'], .14)
    crown(.0, s.L, L, .30)
    for u in ((U[2] + U[3])/2, (U[5] + U[6])/2, *(((U[8] + U[9])/2,) if right else ())): pipe(u, .0, -1.8, L['cb0'] + .1)

def court(s):
    L = S.SIDE; look = smooth(S.PLAIN*.97, .04); zs = np.r_[S.FOOT, -3., -1.5, np.linspace(-.5, L['cb0'] + .3, 27)]; U = []
    if s.L > 3.2: n = max(1, int((s.L - 1.4)/2.9)); U = list(s.L/2 + (np.arange(n) - (n - 1)/2)*2.9)
    H = []
    for u in U:
        for z0, z1 in ((2.22, 4.21), (6.72, 8.80)): o = rect(u, 1.2, z0, z1); carve.edge(o, [(-.004, -.28), (-.004, .0), (.11, .02), (.12, -.006)], 0., tone=S.PLAIN*.9); glass(o, -.18); H.append(o); sill(u, 1.5, z0, 0., .06)
        if rng.random() < .3: p.cooler(u + .95, .02, 6.4)
    e = [.05 if t > .5 else 0. for t in (s.t0, s.t1)]; z = L['led'] - .02; foot = np.r_[S.FOOT, -3., -1.5, np.linspace(-.5, z, 6)]
    lay(-e[0], s.L + e[1], S.FOOT, z, .05, look=smooth(S.PLINTH*.95), seed=650 + s.a[0]*3 + s.a[1], zs=foot, length=(.7, 1.6)); lay(0., s.L, z, L['cb0'] + .3, 0., holes=H, look=look, seed=700 + s.a[0]*3 + s.a[1], zs=zs, length=(.7, 1.6))


# --- lines, roofs --------------------------------------------------------------------------------------------------------------------------------------------
def world(q): return [(x, -y) for x, y in q]

def ledges():
    I = [s.kind for s in W]; ml, mr = I.index('cheekl'), I.index('cheekr'); n = len(W); L, D = S.MID, S.SIDE
    # the middle: plinth line follows the piers
    def jog(s, pl, pr, R): return [s.point(u, d) for u, d in ((0, 0), (pl, 0), (pl, -R), (s.L - pr, -R), (s.L - pr, 0), (s.L, 0)) if (pl or u > .001 or d) and (pr or u < s.L - .001 or d)]
    def clean(q): return [x for i, x in enumerate(q) if i == 0 or np.linalg.norm(x - q[i - 1]) > 1e-4]
    prof = lambda z, k=1.: [(-.10, z - .24), (.062, z - .23), (.07, z - .17), (.10, z - .13), (.13, z - .05), (.13, z), (.02, z + .05), (-.10, z + .06)]
    a, c, e = W[ml], W[ml + 1], W[mr]; dm = S.DOOR - S.XL; left = clean(jog(a, 0., 1.0, .28) + jog(c, 1.02, .98, .30)); i = next(k for k, q in enumerate(left) if abs(q[0] - (S.XL + 1.02)) < .01 and q[1] > S.FRONT + .1); y = S.FRONT + .30
    with at(0, 0):
        moulding(world([left[0] + (0, .3)] + left[1:i + 1] + [(S.DOOR - 1.55, y)]), prof(L['led']), stone=1.6, wet=.4); moulding(world([(S.DOOR + 1.55, y)] + left[i + 1:] + clean(jog(e, 1.0, 0., .28))[1:-1] + [np.array((S.XR - .28, S.WING + .3))]), prof(L['led']), stone=1.6, wet=.4)
        # the wings and flanks
        def run(js): q = []; [q.extend(js_) for js_ in js]; return clean(q)
        r = [W[(mr + 1 + k) % n] for k in range(8)]; R = [jog(r[0], 0., 1.95, .12), jog(r[1], 1.95, .9, .12), [r[2].b], [r[3].b], [r[4].b], jog(r[5], 1., 1., .12)]; q = run(R); q[0] = q[0] + (-.3, 0); q[-1] = q[-1] + (0, .045); moulding(world(q), prof(D['led']), stone=1.6, wet=.4)
        l = [W[k] for k in range(ml)]; R = [jog(l[0], 1., 1., .12), [l[1].b], [l[2].b], [l[3].b], jog(l[4], .9, 1.95, .12), jog(l[5], 1.95, 0., .12)]; q = run(R); q[-1] = q[-1] + (.3, 0); q[0] = q[0] + (0, .045); moulding(world(q), prof(D['led']), stone=1.6, wet=.4)
        # cornices
        def cornice(path, L, closed=False, big=.42): z0, z1, t = L['cb0'], L['cb1'], L['top']; h = .17 if L is S.MID else .20; moulding(path, [(-.10, z0 - .05), (.05, z0 - .04), (.075, z0 - .01), (.07, z0 + .02), (.075, z0 + .06), (.02 + h*.5, (z0 + z1)/2), (.055 + h, z1 - .01), (.08 + h, z1), (.08 + h, z1 + .05), (big - .05, z1 + .08), (big, z1 + .14), (big, t - .02), (.10, t), (-.3, t + .01)], closed, stone=1.7, wet=.4)
        y1 = -20.4; cornice(world([(S.XL, y1), (S.XL, S.FRONT), (S.XR, S.FRONT), (S.XR, y1)]), L, True, .40)
        q = [W[(mr + 1 + k) % n].a for k in range(8)] + [W[(mr + 8) % n].b]; q = clean([q[0] + (-.4, 0)] + q[1:7]); cornice(world(q), D); q = [W[k].a for k in range(ml)] + [W[ml].a + (.4, 0)]; cornice(world(clean(q)), D)
        q = [W[(mr + 7 + k) % n] for k in range(n - ml - 0)]; q = [s for s in W if s.kind == 'court']; path = [q[0].a] + [s.b for s in q]; moulding(world(path), [(-.10, D['led'] - .16), (.062, D['led'] - .15), (.09, D['led'] - .08), (.09, D['led']), (-.10, D['led'] + .04)], stone=1.8, wet=.4); moulding(world(path), [(-.1, D['cb0'] + .1), (.04, D['cb0'] + .11), (.06, D['cb0'] + .3), (.38, D['cb1']), (.40, D['top'] - .02), (-.1, D['top'])], stone=1.8, wet=.4)

def inner_corners():
    """Dark stone behind the two corners where the wings meet the middle: the joints of both walls end there."""
    for x, e in ((S.XL, 1), (S.XR, -1)):
        for near, out in ((-.028, .016), (.016, -.028)): a, c = sorted((x + e*near, x + e*(.18 + near))); box(a, c, -(S.WING + .18 + out), -(S.WING + out), S.FOOT + .2 - near, 10.4 - near, tone=S.PLINTH*.5, bevel=0.)

def parapet():
    """The teeth: flared stones with a sunk field, taller ones at the corners."""
    y1 = -20.4; P = [(S.XL, y1), (S.XL, S.FRONT), (S.XR, S.FRONT), (S.XR, y1)]; z0, z1 = S.TEETH; L = S.MID
    for i in range(3):
        a, c = np.array(P[i]), np.array(P[i + 1]); l = np.linalg.norm(c - a); t = (c - a)/l; w = np.arctan2(t[1], t[0])/(pi/2)
        with at(*a, w):
            d = .16; lo, hi = (.16 if i == 1 else 0.), l - (.16 if i == 1 else 0.); lo, hi = (0., l) if i == 1 else ((.0, l - .44) if i == 0 else (.44, l)); lay(lo - (.16 if i == 1 else 0), hi + (.16 if i == 1 else 0), L['top'] - .05, z0, d, look=smooth(S.PLINTH*.9), zs=[L['top'] - .05, z0], seed=800 + i, length=(.7, 1.2)); box(lo - (.156 if i == 1 else 0), hi + (.156 if i == 1 else 0), d - .44, d - .013, L['top'] - .06, z0 - .002, tone=S.PLINTH*.85, bevel=0.)
            n = round(l/.355); g = l/n
            for k in range(n):
                u = (k + .5)*g if i == 1 else .33 + k*.355 if i == 2 else l - .33 - k*.355
                if not .1 < u < l - .1: continue
                h = z1 - z0; e = 1 + rng.normal(0, .02); tn = T(S.PLINTH*.95, .07); v = z1 + rng.normal(0, .006); x = .124*e
                m.solid([(u - .068, z0 + h*.36), (u + .068, z0 + h*.36), (u + x, z0 + h*.60), (u + x, v), (u - x, v), (u - x, z0 + h*.60)], d - .34, d - .015, tone=tn, bevel=0.); m.solid([(u - .125, z0 - .01), (u + .125, z0 - .01), (u + .066, z0 + h*.40), (u - .066, z0 + h*.40)], d - .33, d - .028, tone=tn*.97, bevel=0.)
                carve.edge(rect(u, 2*x - .05, z0 + h*.64, z1 - .035), [(0, -.002), (0, .022), (.018, .024), (.022, -.002)], d - .015, tone=tn); carve.balls([(u, d - .012, z0 + h*.42)], .036, 6, tone=tn, squash=.7)
            if i == 1:
                for u, s in ((0., -1), (l, 1)): box(*sorted((u + s*.06, u + s*.172)), d - .30, d + .012, L['top'] - .06, z0 + .01, tone=T(S.PLINTH, .05), bevel=.006); box(u - .13, u + .13, d - .30, d - .01, z0 - .01, z1 + .26, tone=T(S.PLINTH, .05), bevel=.02); [box(u - .15, u + .15, d - .32, d + .01, z, z + .05, tone=T(S.PLINTH, .05), bevel=.01) for z in (z0 + .16, z0 + .36)]; box(u - .165, u + .165, d - .335, d + .025, z1 + .16, z1 + .28, tone=T(S.PLINTH), bevel=.02)

def roofs():
    z0, z1 = S.SIDE['top'] + .02, 11.72; P = [q[:2] for q in S.LINE]; Z = S.ZINC; n = len(P); q = [k for k in range(n) if not (W[k].kind in ('step',) or W[k].kind in ('cheekl', 'cheekr', 'mid'))]
    Q = [(S.XA, S.BACKL), (S.XA, S.WING), (S.XB, S.WING), (S.XB, S.BACK)] + [w[:2] for w in S.LINE[16:]]; lo, hi = ol.offset(Q, -.36), ol.offset(Q, 2.7)
    with at(0, 0):
        for i in range(len(Q)):
            j = (i + 1) % len(Q); V = [(*lo[i], z0), (*lo[j], z0), (*hi[j], z1), (*hi[i], z1)]; V = [(x, -y, z) for x, y, z in V]; A, B, C, E = [np.array(v) for v in V]; N = np.cross(B - A, E - A); L = np.linalg.norm(B - A)
            if np.linalg.norm(N) < 1e-6: continue
            N = N/np.linalg.norm(N); N = N if N[2] > 0 else -N; quad(V, N, Z, 'HeroZinc', 2.); r = max(2, int(L/.62))
            for k in range(1, r): f = k/r; tube([A + (B - A)*f + N*.012, E + (C - E)*f + N*.012], .014, 4, mat='HeroZinc', tone=Z*1.1)
            quad([tuple(A - (0, 0, .06)), tuple(B - (0, 0, .06)), tuple(B), tuple(A)], np.array([N[0], N[1], 0.])/max(hypot(N[0], N[1]), 1e-6), Z*.7, 'HeroZinc', 2.); k = np.array((0, 0, .012*(i % 2))); tube([E + k, C + k], .05, 6, mat='HeroZinc', tone=Z*1.15)
        G = ol.offset(Q, -.05)          # the underside of the eave, seen from the street
        for i in range(len(Q)): j = (i + 1) % len(Q); quad([(lo[i][0], -lo[i][1], z0 - .06), (lo[j][0], -lo[j][1], z0 - .06), (G[j][0], -G[j][1], z0 - .06), (G[i][0], -G[i][1], z0 - .06)], (0, 0, -1), Z*.55, 'HeroZinc', 2.)
        painted.deck([tuple(x) for x in hi], z1 + .012, Z*1.1, 'HeroZinc', step=1.4)
        painted.deck([(S.XL + .1, S.FRONT + .1), (S.XR - .1, S.FRONT + .1), (S.XR - .1, -20.5), (S.XL + .1, -20.5)], S.MID['top'] + .02, Z*1.1, 'HeroZinc', step=1.2)
        # the higher roof behind the middle part, with its chimney
        body((S.XL + .012, S.WING - .1, S.XR - .012, -20.4), 10.4, S.MID['cb0'] + .1, S.PLAIN*.95)
        x0, x1, y0, y1, zt, zr = S.XL + .5, S.XR - .5, -20.6, -8.2, 12.35, 13.75; body((x0, y0, x1, y1), 10.3, zt, S.PLAIN*.95); hip((x0 - .3, y0 - .2, x1 + .3, y1 + .3), zt, zr, Z)
        for x, y, w, t in ((2.0, -17.2, .50, 15.1), (-20.5, -17., .38, 13.0), (-21.5, 4., .38, 13.0), (21., 12., .4, 15.2), (-2., -10.5, .4, 14.6)): chimney(x, y, w, t)
    attic()

def body(R, z0, z1, tone):
    x0, y0, x1, y1 = R; c = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for i in range(4):
        a, q = np.array(c[i]), np.array(c[(i + 1) % 4]); l = np.linalg.norm(q - a)
        with at(*a, i): quad([(0, 0, z0), (l, 0, z0), (l, 0, z1), (0, 0, z1)], (0, 1, 0), tone, 'HeroStone', 1.)

def hip(R, z0, z1, tone):
    """A low roof with four sides and a flat eave."""
    x0, y0, x1, y1 = R; k = min(x1 - x0, y1 - y0)*.36; c = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; h = [(x0 + k, y0 + k), (x1 - k, y0 + k), (x1 - k, y1 - k), (x0 + k, y1 - k)]
    for i in range(4):
        j = (i + 1) % 4; V = [(*c[i], z0 + .10), (*c[j], z0 + .10), (*h[j], z1), (*h[i], z1)]; V = [(x, -y, z) for x, y, z in V]; A, B, C, E = [np.array(v) for v in V]; N = np.cross(B - A, E - A); N /= np.linalg.norm(N); N = N if N[2] > 0 else -N; quad(V, N, tone, 'HeroZinc', 2.); L = np.linalg.norm(B - A); r = max(2, int(L/.62))
        for q in range(1, r): f = q/r; tube([A + (B - A)*f + N*.012, E + (C - E)*f + N*.012], .014, 4, mat='HeroZinc', tone=tone*1.1)
        w = np.array([N[0], N[1], 0.]); w /= np.linalg.norm(w); quad([tuple(A - (0, 0, .13)), tuple(B - (0, 0, .13)), tuple(B), tuple(A)], w, tone*.7, 'HeroZinc', 2.); tube([B, C], .04, 6, mat='HeroZinc', tone=tone*1.15); tube([E + (0, 0, .012*(i % 2)), C + (0, 0, .012*(i % 2))], .04, 6, mat='HeroZinc', tone=tone*1.15)
    flat([(0, 0), (1, 0), (1, 1)], -99, tone=tone) if 0 else None; painted.deck([tuple(q) for q in h], z1 + .008, tone*1.05, 'HeroZinc', step=1.4); quad([(x0, -y0, z0 - .03), (x1, -y0, z0 - .03), (x1, -y1, z0 - .03), (x0, -y1, z0 - .03)], (0, 0, -1), tone*.5, 'HeroZinc', 2.)

def chimney(x, y, w, top):
    with at(x, y): box(-w, w, -w*.8, w*.8, 11.2, top - .55, tone=T(S.PLAIN*.8), bevel=.02); box(-w - .07, w + .07, -w*.8 - .07, w*.8 + .07, top - .56, top - .44, tone=T(S.PLAIN*.75), bevel=.02); box(-w*.8, w*.8, -w*.62, w*.62, top - .45, top - .12, tone=T(S.PLAIN*.7), bevel=.02); box(-w - .02, w + .02, -w*.8 - .02, w*.8 + .02, top - .13, top, tone=T(S.PLAIN*.75), bevel=.03)

def attic():
    """The later floor over the right wing."""
    x0, y0, x1, y1, t = S.ATTIC; c = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; look = smooth(S.PLAIN*1.0, .03); L = dict(sill=11.35, apex=12.95); zs = np.linspace(10.9, t - .5, 8)
    for i in range(4):
        a, q = np.array(c[i]), np.array(c[(i + 1) % 4]); l = np.linalg.norm(q - a); H = []
        with at(*a, i):
            U = [g - (y0 - S.WING) for g in groups(True)] if i == 1 else [l*.16] if i == 0 else [2. + 3.1*k for k in range(int((l - 2)/3.1))]
            for u in U:
                if i == 0: o = rect(u, 1.0, 11.9, 12.7); carve.edge(o, [(0, -.12), (0, .003)], 0., tone=S.PLAIN*.8); flat(o, -.10, 'HeroPaint', S.IRON*1.5); [tube([(u - .5 + k*.125, -.03, 11.9), (u - .5 + k*.125, -.03, 12.7)], .012, 4, mat='HeroPaint', tone=S.IRON) for k in range(1, 8)]; H.append(o); continue
                if u > l - .8: continue
                H += up_window(u, L, 0., 1.15, panel=False); sill(u, 1.35, L['sill'], 0., .06)
                if rng.random() < .5: p.cooler(u + .95, .0, 11.6)
            if i == 1: hoods([u for u in U if u < l - .8], .78, 0, 0, dict(hood=12.55, apex=12.92), 0., ends=False)
            lay(0., l, 10.6, t - .45, 0., holes=H, look=look, seed=900 + i, zs=zs, length=(.7, 1.6))
            if i == 0: pipe(l - 1.6, 0., 11.0, t - .5); pipe(l*.09, 0., 11.0, t - .5)
    with at(0, 0): moulding(world(c), [(-.02, t - .95), (.05, t - .94), (.09, t - .86), (.09, t - .80), (-.1, t - .77)], True, stone=1.8, wet=.3); moulding(world(c), [(-.02, t - .46), (.05, t - .45), (.07, t - .30), (.22, t - .18), (.36, t - .15), (.38, t - .03), (-.1, t)], True, stone=1.8, wet=.4)
    with at(0, 0): hip((x0 - .40, y0 - .40, x1 + .40, y1 + .40), t - .02, t + .75, S.ZINC)

def corners():
    """A plain post behind the joint at every corner, so that no look slips through."""
    n = len(W)
    for s in W:
        k = abs(s.t0)
        if k < .3 or s.kind == 'step': continue
        with ol.on(s): e = 1 if s.t0 > 0 else -1; turned(.14*e, -.14*1., [(0, S.FOOT + .1), (.055, S.FOOT + .1), (.055, 10.6), (0, 10.6)], 6, True, tone=TRIM*.5)


def build(parts=None):
    def walls(*kinds):
        for s in W:
            if s.kind.rstrip('lr') not in kinds and s.kind not in kinds: continue
            right = s.a[0] > 0
            with ol.on(s): {'mid': lambda: middle(s), 'cheekl': lambda: cheek(s, False), 'cheekr': lambda: cheek(s, True), 'wingl': lambda: wing(s, False), 'wingr': lambda: wing(s, True), 'bay': lambda: bay(s, right), 'end': lambda: bay(s, right, True), 'plainl': lambda: plain(s, False), 'plainr': lambda: plain(s, True), 'court': lambda: court(s),
                            'step': lambda: (lay(-.05 if s.t0 > .5 else 0., s.L + (.05 if s.t1 > .5 else 0.), S.FOOT, S.SIDE['led'] - .02, .05, look=smooth(S.PLINTH), seed=s.a[1] + 5, core=(0., 0.)), lay(0., s.L, S.SIDE['led'] - .02, S.SIDE['cb0'] + .04, 0., look=smooth(S.PLAIN), seed=s.a[1], core=(0., 0.)))}[s.kind]()
    todo = dict(mid=lambda: walls('mid', 'cheekl', 'cheekr'), wings=lambda: walls('wingl', 'wingr'), flanks=lambda: walls('bay', 'end', 'plainl', 'plainr', 'step'), court=lambda: walls('court'), lines=lambda: (ledges(), corners(), inner_corners()), top=parapet, roofs=roofs, garden=garden.build)
    for k, g in todo.items():
        if not parts or k in parts: g()


def hull():
    H = m.hull_prism; B = m.hull_box; t = S.SIDE['top']; B(S.XL - .1, S.XR + .1, S.FRONT, S.WING + 6, S.FOOT, S.TEETH[1]); B(S.XL - .40, S.XR + .40, S.FRONT - .40, -20.4, 12.65, 13.2); B(S.XA, S.XB, S.WING, -11.2, S.FOOT, t); B(-10.4, 15.4, -11.3, -4.9, S.FOOT, t); B(-5.4, 5.1, -5., -2.1, S.FOOT, t); B(S.XA, -16.4, -11.3, 6.5, S.FOOT, t); B(S.XA, -13.3, 6.4, S.BACKL, S.FOOT, t); B(15.45, S.XB, -11.3, S.BACK, S.FOOT, t); B(12., 15.6, 2.3, S.BACK - 8.7, S.FOOT, t); B(3.86, 12.1, 11.6, 18.55, S.FOOT, t)
    B(S.XA - .42, S.XL + .1, S.WING - .42, -11.3, 10.2, 10.85); B(S.XR - .1, S.XB + .42, S.WING - .42, -11.3, 10.2, 10.85); B(S.XA - .42, -16., -11.4, S.BACKL + .40, 10.2, 10.85); B(15.5, S.XB + .42, -11.4, S.BACK + .38, 10.2, 10.85)
    x0, y0, x1, y1, z = S.ATTIC; B(x0, x1, y0, y1, 10.7, z + .5); B(S.DOOR - 2.36, S.DOOR + 2.36, S.FRONT - .72, S.FRONT + .1, 5.75, 6.75); B(1.5, 2.5, -17.7, -16.7, 11., 15.1); B(S.XL + .5, S.XR - .5, -20.6, -8.2, 10.7, 13.)
    garden.hull()
