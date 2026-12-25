"""The house beside the palace, built as the Mariinsky school for girls, now the second house of the museum. The walls are laid along its outline (shape.PLAN2); local axes as in kit/mason.py."""
import numpy as np
from math import hypot
import mason as m, carve, palazzo as p
from mason import at, rect, arch, moulding, box, window, tube
from plaster import sheet, quad, pier
from palace import pale, T, SIDES, arched, console, ZINC, ROOF
import shape as S

BLOCK = dict(c=.040, deep=.060, high=.425, length=1.05, even=.05); FINE = dict(c=.016, deep=.022, high=.385, length=2.3, even=.045); FLAT = dict(c=.008, deep=.022, high=.55, length=1.5, even=.04)
BASE, G1, SILL = 1.05, 4.72, 6.06                # top of the plain foot, end of the rough ground floor, ledge under the windows of the main floor
# from .. to of the parts of a wall above that ledge: main floor, plain band, ledge; pedestal; top floor, plain band, cornice
WING = dict(f2=(SILL, 9.42), belt=(10.20, S.B2), ped=11.98, f3=(11.98, 14.86), corn=(15.66, S.C3), top=S.P3)
MID = dict(f2=(SILL, 11.12), belt=(11.78, S.MB), ped=13.92, f3=(13.92, 17.62), corn=(18.32, S.MC), top=S.MP)
CUT = (S.S1 - .004, S.T1 + .004); CUT2 = (S.S2 - .004, S.T2 + .004); CUT3 = (S.S3 - .004, S.T3 + .004)          # the courses break at the windows all round the house, so that the joints meet at the corners
N = len(S.PLAN2); MIDDLE = range(3, 11)          # the edges that belong to the middle part
GUT = np.array((.62, .57, .46))


def edges():
    """Each wall: number, turn, its line, from, to, how it ends (2: outer corner, 1: inner corner)."""
    P = np.array(S.PLAN2); out = []
    for i in range(N):
        a, b, o, q = P[i], P[(i + 1) % N], P[i - 1], P[(i + 2) % N]; t = b - a; turn = [0, 1, 2, 3][int(np.argmax([t[0], t[1], -t[0], -t[1]]))]; c = lambda u, v: 2 if u[0]*v[1] - u[1]*v[0] > 0 else 1
        u = {0: (a[0], b[0]), 1: (a[1], b[1]), 2: (-a[0], -b[0]), 3: (-a[1], -b[1])}[turn]; out.append((i, turn, (0, a[1]) if turn in (0, 2) else (a[0], 0), *u, (c(a - o, t), c(t, q - b))))
    return out

def spread(u0, u1, pitch, edge=1.6):
    n = max(1, round((u1 - u0 - 2*edge)/pitch) + 1); return list(np.linspace(u0 + edge, u1 - edge, n)) if n > 1 else [(u0 + u1)/2]


# --- one wall -------------------------------------------------------------------------------------------------------------------------------------------------
def frame(c, w, z0, z1, d=0., sill=True, ears=False):
    o = rect(c, w, z0, z1); p.reveal(o, d, .30); p.glass(c, w, z0, z1, d - .17, .64); m.around(o, [(0, 0), (0, .03), (.13, .04), (.14, 0)], d, tone=pale(), skip_foot=True)
    if sill: box(c - w/2 - .18, c + w/2 + .18, d - .05, d + .12, z0 - .11, z0 + .012, tone=pale(), bevel=.015)

def field(c, w, z0, z1, d=0.): carve.edge(rect(c, w, z0, z1), [(-.05, -.02), (-.045, .025), (0, .025), (.01, -.02)], d, tone=pale())          # a thin frame under a window

def sunk(c): carve.plate(rect(c, 1.16, 1.24, 1.84), [], -.15, .012, tone=T()); field(c, .88, 1.36, 1.72, .012)

def fan(c, w, z1, d=0.):
    """Splayed stones over a window of the ground floor."""
    k = 5; a = np.linspace(-1, 1, k + 1); lo, hi = w/2 + .06, w/2 + .36
    for i in range(k): q, r = a[i] + .02, a[i + 1] - .02; t = .06 if i == k//2 else 0; carve.plate([(c + lo*q, z1 + .05), (c + lo*r, z1 + .05), (c + hi*r, z1 + .50 + t*.4), (c + hi*q, z1 + .50 + t*.4)], [], d - .15, d + .035 + t*.5, tone=T())

def strips(c, z0, z1, d=0., w=1.14, one=False):
    """A pair of flat strips with a groove between them and a cap on top."""
    for e in ((0,) if one else (-1, 1)):
        a, q = (c - w/2, c + w/2) if one else sorted((c + e*.05, c + e*w/2)); box(a + .004, q - .004, d - .03, d + .052, z0 - .02, z1 + .02, tone=T(p.STONE*.9), bevel=0); p.bands(a, q, courses(z0, z1, CUT2 if z0 < 9 else CUT3), d + .075, c=FINE['c'], deep=FINE['deep'], even=.045)
        l, r = (0, 0) if one else ((.005, .06), (.06, .005))[e < 0]; l, r = (.06, .06) if one else (l, r); box(a - l*.6, q + r*.6, d - .034, d + .13, z1 - .01, z1 + .07, tone=pale(), bevel=.02); box(a - l, q + r, d - .038, d + .17, z1 + .07, z1 + .15, tone=pale(), bevel=.02)

def twin_window(c):
    """Two narrow windows with a post between them and one ledge above."""
    z0, z1, w = S.S2, S.T2, .60
    for e in (-1, 1): frame(c + e*.48, w, z0, z1, sill=False)
    box(c - .97, c + .97, -.05, .13, z0 - .11, z0 + .012, tone=pale(), bevel=.015); box(c - .92, c + .92, -.02, .10, z1 + .20, z1 + .36, tone=pale(), bevel=.01); box(c - 1.05, c + 1.05, -.02, .22, z1 + .35, z1 + .47, tone=pale(), bevel=.03); box(c - .1, c + .1, -.02, .10, z0 + .012, z1 + .10, tone=pale(), bevel=.03)

def nook(u0, u1, ends):
    """Closes the sunk joints behind the corners."""
    for u, e, s in ((u0, ends[0], -1), (u1, ends[1], 1)):
        for z0, z1, k in ((S.FOOT, BASE + .02, .024), (BASE, G1 + .02, .062), (G1, S.MC - .1, .024)): a, q = sorted((u - s*.12, u + s*(k + .004 if e == 1 else -k))); n = int((z1 - z0)/.8) + 1; Z = np.linspace(z0, z1, n + 1); [quad([(a, -k, za), (q, -k, za), (q, -k, zb), (a, -k, zb)], (0, 1, 0), p.STONE*.7) for za, zb in zip(Z[:-1], Z[1:]) if zb < S.C3 or L_TOP[0]]
L_TOP = [False]

def courses(z0, z1, cut=()):
    """The heights of the joints of a wall in fine courses, the same as p.rustic finds."""
    zs = sorted({z0, z1, *[z for z in cut if z0 < z < z1]}); Z = [z0]
    for a, c in zip(zs[:-1], zs[1:]): q = max(1, round((c - a)/FINE['high'])); Z += [a + (c - a)*(i + 1)/q for i in range(q)]
    return Z

def wall(i, u0, u1, ends, L, xs=(), pair=(), post=True, low=True):
    """A wall of three storeys with windows at xs (`pair`: a double one on the main floor)."""
    w1, w2, w3 = 1.02, 1.0, 1.06; X = list(xs); one = [x for x in X if x not in pair]; big = u1 - u0 > 2.
    if low:
        p.rustic(u0, u1, S.FOOT, .02, 0., ends=ends, **{**FLAT, 'high': .9}); p.rustic(u0, u1, .02, BASE, 0., ends=ends, **{**FLAT, 'high': .5}); p.rustic(u0, u1, BASE + .02, G1, 0., [SIDES(x, w1, S.S1, S.T1) for x in X], ends=ends, at=CUT, **BLOCK)
        for x in X: frame(x, w1, S.S1, S.T1); fan(x, w1, S.T1); sunk(x)
        p.rustic(u0, u1, S.B1 - .02, SILL - .08, 0., ends=ends, **FLAT)
        for x in X: field(x, .95, S.B1 + .22, SILL - .30)
    z0, z1 = L['f2']; H = [SIDES(x, w2, S.S2, S.T2) for x in one] + [SIDES(x + e*.48, .60, S.S2, S.T2) for x in pair for e in (-1, 1)]
    mid = L is MID; L_TOP[0] = mid; nook(u0, u1, ends); p.rustic(u0, u1, z0, z1, 0., H, ends=ends, at=() if mid else CUT2, **FINE); p.rustic(u0, u1, z1, L['belt'][0] + .03, 0., ends=ends, **FLAT); p.rustic(u0, u1, L['belt'][1] - .02, L['ped'] - .08, 0., ends=ends, **FLAT)
    a, q = L['f3']; p.rustic(u0, u1, a, q, 0., [SIDES(x, w3, S.S3, S.T3) for x in X], ends=ends, at=() if mid else CUT3, **FINE); p.rustic(u0, u1, q, L['corn'][0] + .03, 0., ends=ends, **FLAT)
    for x in one: frame(x, w2, S.S2, S.T2)
    for x in pair: twin_window(x)
    for x in X: frame(x, w3, S.S3, S.T3); field(x, 1.0, L['ped'] - .72, L['ped'] - .26)
    if post and len(X) > 1:
        for b, c in zip(X[:-1], X[1:]):
            if c - b > 2.2: strips((b + c)/2, z0 + .02, z1 - .16); strips((b + c)/2, a + .02, q - .16)
        for x, e in ((X[0], -1), (X[-1], 1)):
            r = x + e*1.25; far = u0 if e < 0 else u1
            if abs(far - r) > .5: r = (r + .29*e); strips(r, z0 + .02, z1 - .16, w=.55, one=True); strips(r, a + .02, q - .16, w=.55, one=True)


# --- the middle -----------------------------------------------------------------------------------------------------------------------------------------------
def bay(c, u0, u1, ends, door=False):
    """One bay of the middle part: between two rough piers a tall arched window in a sunk field, over it a window with a small gable. The outermost bay has the door and a balcony."""
    L = MID; L_TOP[0] = True; nook(u0, u1, ends); g, r = (1.62, .80) if not door else (1.62, .84); z0, z1 = L['f2']; a, q = L['f3']; dn = -.24; W = 2.44; D = arch(c, W/2, .0, 2.75)
    p.rustic(u0, u1, S.FOOT, .02, 0., ends=ends, **{**FLAT, 'high': .9}); hole = [(c - W/2 - .3, c + W/2 + .3, .0, S.T1 + .004)] if door else []
    p.rustic(u0, u1, .02, BASE, 0., [(h[0], h[1], -1, 9) for h in hole], ends=ends, **{**FLAT, 'high': .5}); p.rustic(u0, u1, BASE + .02, G1, 0., hole or [SIDES(c, 1.06, S.S1, S.T1)], ends=ends, at=CUT, **BLOCK)
    if door:
        big = [(c - W/2 - .3, .02), (c + W/2 + .3, .02), (c + W/2 + .3, S.T1 + .004), (c - W/2 - .3, S.T1 + .004)]; carve.plate(big, [D], -.30, -.002, tone=T()); p.reveal(D, -.299, .20)
        A = [(c + (W/2)*np.cos(t), 2.75 + (W/2)*np.sin(t)) for t in np.linspace(0, np.pi, 25)]; A = [(c + W/2, .03)] + A + [(c - W/2, .03)]; carve.edge(A, [(0, .001), (0, .05), (.10, .06), (.11, .03), (.22, .03), (.23, -.01)], -.002, tone=pale(), shut=False, ends=True)
        leaf(c, W)
    else: frame(c, 1.06, S.S1, S.T1); fan(c, 1.06, S.T1); sunk(c)
    p.rustic(u0, u1, S.B1 - .02, SILL - .08, 0., ends=ends, **FLAT); field(c, 1.9, S.B1 + .22, SILL - .30) if not door else None
    for (lo, hi), top in (((z0, z1), 0), ((a, q), 1)):
        for s, e in ((-1, ends[0]), (1, ends[1])): x = sorted((c + s*g, u0 if s < 0 else u1)); p.bands(x[0], x[1], courses(lo, hi), 0., ends=(e if s < 0 else 1, e if s > 0 else 1), c=FINE['c'], deep=FINE['deep'], even=.045); quad([(c + s*g, y, z) for y, z in ((dn - .06, lo - .1), (-.022, lo - .1), (-.022, hi + .02), (dn - .06, hi + .02))], (-s, 0, 0), T())
        quad([(c - g, dn - .06, hi + .002), (c + g, dn - .06, hi + .002), (c + g, .0, hi + .002), (c - g, .0, hi + .002)], (0, 0, -1), p.STONE*.75)
        quad([(c - g, dn - .06, lo + .004), (c + g, dn - .06, lo + .004), (c + g, .02, lo + .004), (c - g, .02, lo + .004)], (0, 0, 1), p.STONE*.85)
    spring = S.T2 + .47; sheet(rect(c, 2*g + .02, z0 - .02, z1 + .02), [arch(c, r, SILL + .08, spring)], dn, T(), .7); arched(c, dn, r, SILL + .08, spring, g=g, bare=True, bars=(.36, .74))
    w = 1.3; o = rect(c, w, S.MS, S.MT); sheet(rect(c, 2*g + .02, a - .02, q + .02), [o], dn, T(), .7); frame(c, w, S.MS, S.MT, dn); x = w/2 + .28
    m.around(rect(c, 2*g - .10, a + .02, q - .04), [(0, -.01), (0, .05), (-.0, .05), (.04, .06), (.05, -.01)], dn, tone=pale(), skip_foot=True)
    for s in (-1, 1): console(c + s*x, dn, 16.32, 16.80, .17, .17); box(c + s*x - .07, c + s*x + .07, dn - .02, dn + .04, S.MS - .1, 16.34, tone=pale(), bevel=.01)
    zt = 16.79; h = x + .20; box(c - h, c + h, dn - .02, dn + .24, zt, zt + .11, tone=pale(), bevel=.03); tip = zt + .60
    P = [(c - h + .05, zt + .1), (c + h - .05, zt + .1), (c, tip - .05)]; carve.plate(P, [], dn - .01, dn + .10, tone=T())
    for s in (-1, 1): V = [(c + s*h, zt + .10), (c, tip)]; V = V if s < 0 else V[::-1]; carve.edge([(u, z) for u, z in V][::-1], [(-.03, -.01), (-.03, .22), (.04, .26), (.08, .27), (.09, -.01), (-.03, -.01)], dn, tone=pale(), shut=False, ends=True)
    for s, e in ((-1, ends[0]), (1, ends[1])):                       # caps of the piers
        x = sorted((c + s*(g + .02), (u0 if s < 0 else u1)))
        for hi in (z1, q): box(x[0] - (.10 if s < 0 and e == 2 else 0), x[1] + (.10 if s > 0 and e == 2 else 0), -.05, .10, hi - .26, hi - .15, tone=pale(), bevel=.03)
    p.rustic(u0, u1, z1, L['belt'][0] + .03, 0., ends=ends, **FLAT); p.rustic(u0, u1, q, L['corn'][0] + .03, 0., ends=ends, **FLAT)
    if door:          # a row of balusters under the top window, in a hole of the wall
        k = 1.5; b0, b1 = L['belt'][1] + .30, L['ped'] - .30; p.rustic(u0, u1, L['belt'][1] - .02, L['ped'] - .08, 0., [(c - k, c + k, b0, b1)], ends=ends, **FLAT); sheet(rect(c, 2*k + .02, b0 - .02, b1 + .02), [], -.26, T(p.STONE*.8), .7); p.reveal(rect(c, 2*k - .004, b0 + .002, b1 - .002), -.014, .26); n = 8
        p.balusters(c - k + .06 + (np.arange(n) + .5)*(2*k - .12)/n, -.12, b0, b1, .135); balcony(c)
    else: p.rustic(u0, u1, L['belt'][1] - .02, L['ped'] - .08, 0., ends=ends, **FLAT); field(c, 2.4, L['belt'][1] + .30, L['ped'] - .36)

def leaf(c, W):
    """The door: two leaves with tall panes, a fan of panes over them."""
    wood = np.array((.11, .030, .018)); d = -.36; window(arch(c, W/2 + .006, 2.72, 2.75), d, cols=(.28, .72), bars=(), frame=.09, wood=wood, kind=p.PANES); box(c - W/2, c + W/2, d - .09, d + .05, 2.62, 2.80, mat='HeroWood', tone=wood, bevel=.02); box(c - W/2, c + W/2, d - .12, d - .04, -.02, 2.7, mat='HeroWood', tone=wood*.8, bevel=0)
    for k in range(4):
        u = c - W/2 + (k + .5)*W/4; h = W/8 - .03; box(u - h, u + h, d - .06, d, .04, 1.0, mat='HeroWood', tone=wood, bevel=.012); window(rect(u, 2*h, .99, 2.63), d, cols=(), bars=(), frame=.075, wood=wood, kind=p.PANES)
        for a, q in ((.14, .42), (.50, .92)): box(u - h + .08, u + h - .08, d - .02, d + .022, a, q, mat='HeroWood', tone=wood*1.2, bevel=.02)

def balcony(c):
    """The balcony over the door, on two carved consoles."""
    x, o = 3.42, 1.05; z0, zt = 4.98, 6.17; box(c - x, c + x, -.05, o - .06, z0 - .22, z0 - .06, tone=T(), bevel=.03); box(c - x - .08, c + x + .08, -.05, o + .04, z0 - .07, z0 + .07, tone=pale(), bevel=.04)
    for s in (-1, 1): console(c + s*(x - .42), 0., 3.62, z0 - .21, .40, .92)
    for q, r in (((c - x, -.04), (c - x, o - .14)), ((c - x, o - .14), (c + x, o - .14)), ((c + x, o - .14), (c + x, -.04))):
        for a, b, w in ((z0 + .06, z0 + .19, .13), (zt - .16, zt, .15)): moulding([q, r], [(-w, a), (w, a), (w + .02, (a + b)/2), (w, b), (-w, b), (-w - .02, (a + b)/2), (-w, a)], stone=1.4, caps=False)
    P = [c - x, c - x/3 - .1, c + x/3 + .1, c + x]
    for u in P: box(u - .17, u + .17, o - .31, o + .03, z0 + .05, zt - .14, tone=T(), bevel=.012); box(u - .20, u + .20, o - .34, o + .06, zt - .15, zt + .03, tone=pale(), bevel=.03)
    for a, b in zip(P[:-1], P[1:]): n = max(3, round((b - a - .4)/.235)); p.balusters(a + .2 + (np.arange(n) + .5)*(b - a - .4)/n, o - .14, z0 + .18, zt - .15, .095)
    for u in (c - x, c + x): p.balusters([u], .22, z0 + .18, zt - .15, .095); p.balusters([u], .46, z0 + .18, zt - .15, .095)


# --- long lines -----------------------------------------------------------------------------------------------------------------------------------------------
def belt(z0, z1, out=.30, low=True): h = z1 - z0; return [(-.12, z0 - .012), (.03, z0), (.03, z0 + h*.22), (.07, z0 + h*.27), (.07, z0 + h*.42), (out*.62, z0 + h*.55), (out*.70, z0 + h*.62), (out*.88, z0 + h*.64), (out*.88, z0 + h*.80), (out, z0 + h*.95), (.05, z1), (-.12, z1 + .03)]
def thin(z): return [(-.10, z - .11), (.03, z - .10), (.09, z - .05), (.09, z), (.03, z + .012), (-.10, z + .06)]

def paths():
    """The outline as lines for mouldings (x, d): all of it; the wings without the middle; the middle where it looks over the wings."""
    P = [(x, -y) for x, y in S.PLAN2]; a, b = P[3], P[10]; back = -S.F2Y - S.BACK3; full = P; wings = P[10:] + P[:4]; top = [(P[3][0], back), *P[4:10], (P[10][0], back)]
    wings = [(P[10][0] - .3, P[10][1])] + P[11:] + P[:3] + [(P[3][0] + .3, P[3][1])]; front = [(P[3][0], P[3][1] - .3), *P[4:10], (P[10][0], P[10][1] - .3)]; return full, wings, front, top

def lines():
    full, wings, front, top = paths()
    with at(0, 0):
        D = S.CX + 1.55, S.CX - 1.55; f = -S.PLAN2[7][1]; prof = [(-.12, BASE - .10), (.06, BASE - .09), (.09, BASE - .04), (.02, BASE + .02), (-.12, BASE + .05)]; moulding([(D[0], f), *full[7:], *full[:7], (D[1], f)], prof, stone=1.8)          # the door breaks it
        moulding(full, belt(G1 - .02, S.B1, .22), True, stone=1.9, wet=.4); moulding(full, thin(SILL), True, stone=1.9)
        moulding(wings, belt(*WING['belt']), stone=1.9, wet=.5); moulding(wings, thin(WING['ped']), stone=2.2); moulding(wings, belt(*WING['corn'], .46), stone=1.9, wet=.5)
        moulding(front, belt(*MID['belt'], .34), stone=1.9, wet=.5); moulding(front, thin(MID['ped']), stone=1.9); loop = top; moulding(loop, belt(*MID['corn'], .50), True, stone=1.9, wet=.5)
        parapet(wings, S.C3, S.P3, False)
        for x in (S.CX - S.BREAK2, S.CX + S.BREAK2): box(x - .2, x + .2, -S.F2Y - .75, -S.F2Y - .335, WING['corn'][0] - .15, S.C3 - .06, tone=p.STONE*.8, bevel=0)          # fills the cornice at the small steps
        for s in (-1, 1): e = S.CX + s*S.BREAK2; box(*sorted((e + s*.026, e + s*.21)), -S.F2Y - .74, -S.F2Y - .026, 14.80, S.C3 - .07, tone=p.STONE*.7, bevel=0)          # and closes the joints of the wall behind them
    with at(0, 0):
        parapet([(S.CX - S.RH, top[1][1]), top[1], top[0], top[-1], top[-2], (S.CX + S.RH, top[1][1])][::-1], S.MC, S.MP, False)

def parapet(path, z, zt, closed):
    """A low wall with posts and a thin iron rail between them."""
    lo = zt - .46; moulding(path, [(-.36, z - .03), (-.02, z - .03), (-.02, lo - .12), (.03, lo - .09), (.03, lo - .01), (-.02, lo + .03), (-.36, lo + .03), (-.41, lo - .01), (-.41, lo - .09), (-.36, lo - .12), (-.36, z - .03)], closed, stone=1.7, wet=.4)
    P = np.array(path); spots = []
    for i in range(len(P) - 1):
        a, b = P[i], P[i + 1]; l = hypot(*(b - a)); t = (b - a)/l; n = np.array([-t[1], t[0]])*1.; k = max(1, round(l/2.75))
        for j in range(k + 1):
            if j in (0, k) and not (l > 2.): continue
            f = min(max(j*l/k, .20), l - .20); q = a + t*f + n*.19*(-1); spots.append((q, t))
    seen = []
    for q, t in spots:
        if any(hypot(*(q - s)) < .8 for s, _ in seen): continue
        seen.append((q, t)); w = .27; box(q[0] - w, q[0] + w, q[1] - w, q[1] + w, z - .02, zt - .13, tone=T(), bevel=.012); box(q[0] - w - .05, q[0] + w + .05, q[1] - w - .05, q[1] + w + .05, zt - .14, zt - .05, tone=pale(), bevel=.025); box(q[0] - w - .09, q[0] + w + .09, q[1] - w - .09, q[1] + w + .09, zt - .06, zt + .03, tone=pale(), bevel=.025)
    for i in range(len(P) - 1):
        a, b = P[i], P[i + 1]; l = hypot(*(b - a)); t = (b - a)/l; n = np.array([-t[1], t[0]]); a, b = a - n*.19, b - n*.19; ir = p.IRON*1.2
        for h in (.12, .36): tube([(*a, lo + h), (*b, lo + h)], .011, 4, tone=ir)
        for f in np.arange(.15, l, .30): q = a + t*f; tube([(*q, lo), (*q, lo + .42)], .008, 4, tone=ir)


# --- top of the middle, roofs, pipes, steps ----------------------------------------------------------------------------------------------------------------------
def gable():
    """The wall over the middle bay with a sunk field and a flat gable."""
    y = S.PLAN2[7][1]; h = S.RH; z0, z1, tip = S.MC - .02, 20.30, S.GABLE
    with at(S.CX, y):
        box(-h, h, -1.0, -.03, z0, z1 + .02, tone=T(), bevel=.01); carve.edge(rect(0, 4.4, z0 + .28, z1 - .22), [(-.07, -.01), (-.065, .03), (0, .03), (.01, -.01)], -.03, tone=pale()); H = h + .05
        carve.plate([(-H, z1), (H, z1), (0, tip - .16)], [], -.75, -.03, tone=T()); sheet([(-H, z1), (H, z1), (0, tip - .16)], [], -.75, T(), .9, back=True); box(-H - .04, H + .04, -.79, .05, z1 - .02, z1 + .10, tone=pale(), bevel=.03)
        for s in (-1, 1): V = [(s*(H + .22), z1 + .10), (0, tip - .14)]; V = V if s < 0 else V[::-1]; carve.edge(V[::-1], [(-.04, -.80), (-.04, .06), (.03, .10), (.04, .22), (.12, .28), (.14, .28), (.15, -.80), (-.04, -.80)], -.03, tone=pale(), shut=False, ends=True)

def upper():
    """The three sides of the middle part that look over the roofs of the wings."""
    a, b = S.CX - S.MH, S.CX + S.MH; y0 = S.PLAN2[3][1]; y1 = S.F2Y + S.BACK3; z = 16.0
    for (x, y), turn, u0, u1, ends in (((a, 0), 3, -y1, -y0, (2, 1)), ((b, 0), 1, y0, y1, (1, 2)), ((0, y1), 2, -b, -a, (2, 2))):
        with at(x, y, turn): p.rustic(u0, u1, z, MID['corn'][0] + .03, 0., ends=ends, **FLAT)
    hip(a + .22, b - .22, S.PLAN2[4][1] + .22, y1 - .22, S.MC + .02, S.MC + .62)

def hip(x0, x1, y0, y1, z, top):
    """A low metal roof with standing seams."""
    w = min(x1 - x0, y1 - y0)/2; long = x1 - x0 >= y1 - y0; R = [(x0 + w, (y0 + y1)/2), (x1 - w, (y0 + y1)/2)] if long else [((x0 + x1)/2, y0 + w), ((x0 + x1)/2, y1 - w)]
    C = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; ends = [(0, 1), (1, 1), (1, 0), (0, 0)] if long else [(0, 0), (0, 1), (1, 1), (1, 0)]
    with at(0, 0):
        for i in range(4):
            a, b = C[i], C[(i + 1) % 4]; r0, r1 = R[ends[i][0]], R[ends[i][1]]; V = np.array([(a[0], -a[1], z), (b[0], -b[1], z), (r1[0], -r1[1], top), (r0[0], -r0[1], top)], float); nn = np.cross(V[1] - V[0], V[2] - V[0]); nn /= np.linalg.norm(nn); nn = nn if nn[2] > 0 else -nn
            X = lambda u, v: (V[0]*(1 - u) + V[1]*u)*(1 - v) + (V[3]*(1 - u) + V[2]*u)*v; n = max(2, int(np.linalg.norm(V[1] - V[0])/1.25))
            for k in range(n):
                for l in range(4): quad([tuple(X(u, v)) for u, v in ((k/n, l/4), ((k + 1)/n, l/4), ((k + 1)/n, (l + 1)/4), (k/n, (l + 1)/4))], tuple(nn), ROOF, 'HeroZinc', 2.)
            L = np.linalg.norm(V[1] - V[0]); e = (V[1] - V[0])/L; inn = np.array([e[1], -e[0], 0.])*w; inn[2] = top - z; inn = inn if np.dot((V[2] + V[3])[:2]/2 - V[0][:2], inn[:2]) > 0 else inn*(-1, -1, 1)
            for t in np.linspace(0, L, 2*n + 1)[1:-1]: v = min(t, L - t, w)/w; q = V[0] + e*t + nn*.012; tube([q, q + inn*v], .014, 4, mat='HeroZinc', tone=ROOF*1.05)

def roofs():
    y = S.F2Y; hip(S.L2 + .5, S.R2 - .5, y + .55, -5.85, S.C3 + .03, S.C3 + 1.15); hip(S.L2 + .55, -8.8, -14., 22., S.C3 + .02, S.C3 + 1.4); hip(S.L2 + .75, 22.4, 14.95, 29.7, S.C3 + .01, S.C3 + 2.0)
    for x, yy in ((-17., -14.), (14., -16.), (-19., 4.), (-12., 20.), (6., 24.), (17., 21.)): box_(x, yy)

def box_(x, y):
    with at(x, y): box(-.45, .45, -.32, .32, S.C3, S.C3 + 2.0, mat='HeroStep', tone=p.STONE*.75, bevel=.02); box(-.52, .52, -.39, .39, S.C3 + 2., S.C3 + 2.12, mat='HeroStep', tone=p.STONE*.7, bevel=.02)

def pipe(x, y, turn, z):
    """A drainpipe with a bucket; it steps out round the ledges."""
    with at(x, y, turn):
        L = [(z + .05, .62), (z - .55, .54), (z - 1.15, .13), (11.4, .13), (10.8, .42), (10.45, .42), (10., .13), (6.5, .13), (6.2, .22), (5.8, .13), (5.3, .13), (5.05, .33), (4.8, .33), (4.4, .12), (-1.5, .12)]; L = [q for q in L if q[0] < z + .1]
        m.turned(0, .62, [(.09, z), (.12, z + .16), (.17, z + .36), (.18, z + .50), (.12, z + .51)], 12, False, mat='HeroPaint', tone=GUT)
        for (za, da), (zb, db) in zip(L[:-1], L[1:]): a, b = np.array((0, da, za)), np.array((0, db, zb)); e = (b - a)/np.linalg.norm(b - a)*.03; tube([a - e, b + e], .062, 9, tone=GUT)
        for zc in (14., 12.2, 8.6, 7., 3., 1.4): m.turned(0, .13, [(.080, zc), (.080, zc + .06)], 9, False, mat='HeroPaint', tone=GUT*.9)

def steps():
    """Steps from the door down to the pavement of the street, between two low walls."""
    with at(S.CX, S.PLAN2[7][1]):
        g = np.array((.33, .29, .25)); box(-2.1, 2.1, -.5, 1.25, S.FOOT, .0, mat='HeroStep', tone=g, bevel=.02)
        for i in range(6): box(-1.9 - .003*i, 1.9 + .003*i, 1.2, 1.25 + .33*(i + 1), S.FOOT, -.15*(i + 1), mat='HeroStep', tone=g*p.dice.uniform(.93, 1.07), bevel=.015)
        for s in (-1, 1): a, q = sorted((s*2.02, s*2.42)); box(a, q, .02, 3.35, S.FOOT, .28, tone=T(), bevel=.02); box(a - .05, q + .05, .02, 3.42, .27, .40, tone=pale(), bevel=.03)


def build(parts=None):
    E = {e[0]: e for e in edges()}; cx = S.CX; todo = {}
    def walls():
        W = {0: dict(xs=[cx - x for x in S.WW[:0:-1]]), 12: dict(xs=[cx + x for x in S.WW[1:]]), 2: dict(xs=[cx - S.WW[0]], pair=[cx - S.WW[0]])}
        for i, turn, o, u0, u1, ends in E.values():
            with at(*o, turn):
                if i in (4, 6, 8): c = {4: cx - S.WM, 6: cx, 8: cx + S.WM}[i]; bay(c, u0, u1, ends, door=i == 6); continue
                k = W.get(i, {}); L = MID if i in (3, 5, 7, 9) else WING
                if i == 10: k = dict(xs=[cx + S.WW[0]], pair=[cx + S.WW[0]])
                elif i in (13, 23): k = dict(xs=spread(u0, u1, 2.62, 1.75))
                elif not k and u1 - u0 > 4.: k = dict(xs=spread(u0, u1, 2.9, 1.75))
                wall(i, u0, u1, ends, L, **k)
    todo = dict(walls=walls, lines=lines, gable=gable, upper=upper, roofs=roofs, steps=steps, pipes=lambda: [pipe(*q) for q in ((S.CX - S.MH - .22, S.PLAN2[3][1], 0, S.C3), (S.CX + S.MH + .22, S.PLAN2[3][1], 0, S.C3), (S.L2 + .25, S.F2Y, 0, S.C3), (S.R2 - .25, S.F2Y, 0, S.C3), (S.L2 + .3, S.F2Y + S.STEP3 + .25, 3, S.C3), (S.R2 - .3, S.F2Y + S.STEP3 + .25, 1, S.C3))])
    for k, g in todo.items():
        if not parts or k in parts: g()


def hull():
    H = m.hull_box; F = S.F2Y; o = .46
    H(S.L2, S.R2, F, -5.5, S.FOOT, 15.7); H(S.L2 + .1, -8.45, -5.6, 14.7, S.FOOT, 15.7); H(S.L2 + .3, 22.78, 14.6, 30.05, S.FOOT, 15.7)
    H(S.L2 - o, S.R2 + o, F - o, -5.5 + o, 15.6, 17.3); H(S.L2 - .16, -8.45 + o, -5.2, 14.3, 15.6, 17.3); H(S.L2 - .16, 22.78 + o, 14.6 - o, 30.05 + o, 15.6, 17.3)
    f = S.PLAN2[4][1]; r = S.PLAN2[7][1]; H(S.CX - S.MH, S.CX + S.MH, f, F + 1., S.FOOT, 18.4); H(S.CX - S.MH - .5, S.CX + S.MH + .5, f - .5, F + S.BACK3 + .5, 18.3, 20.1); H(S.CX - S.RH, S.CX + S.RH, r, f + .3, S.FOOT, 18.4); H(S.CX - S.RH - .5, S.CX + S.RH + .5, r - .5, r + 1., 18.3, 21.0)
    H(S.CX - 3.5, S.CX + 3.5, r - 1.09, r, 4.76, 6.2)
    H(S.CX - 2.47, S.CX + 2.47, r - 1.25, r + .1, S.FOOT, .0); m.hull_ramp(S.CX - 1.9, S.CX + 1.9, r - 3.23, r - 1.25, S.FOOT, -.9, -.05, 'y')
    for s in (-1, 1): a, q = sorted((S.CX + s*1.93, S.CX + s*2.47)); H(a, q, r - 3.42, r, S.FOOT, .4)
