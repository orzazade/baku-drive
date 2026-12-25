"""The Museum Centre: a house of 11 by 9 steps between columns, an open front of twelve columns, half columns on the other three sides, a wide stair with two lamps,
a flat roof with two yards, a low block between them and a dome of milky glass on it. All numbers were solved from photographs, see README.md."""
import numpy as np
from math import pi, cos, sin, tau
import mason as m, painted as P, hotel as H, blockhouse as b, carve as c, bodies

STONE = (.605, .498, .350); GRANITE = np.array([.330, .208, .128]); FLOORING = np.array([.36, .345, .315]); ROOFING = np.array([.315, .275, .225])
FRAME = np.array([.032, .024, .020]); DOOR = np.array([.165, .052, .022]); IRON = np.array([.018, .019, .018]); MILK = np.array([.33, .325, .295]); RIBS = np.array([.36, .37, .36])
DARK, CURTAIN, ANY = list(range(0, 10)), list(range(20, 24)), list(range(0, 10)) + [10, 12] + [20, 21, 22, 23]*3
A = 4.70                                                   # from column to column
X, YF, YR = 5.5*A, -4.5*A, 4.5*A; YW = YF + A              # axes of the corner columns; YW: wall behind the open front
FL = 1.95                                                  # floor behind the columns
Z = dict(neck=14.31, bell=14.71, slab=15.52, arch=15.88, ceiling=16.32, frieze=16.85, leaf=18.40, teeth=18.77, plate=19.47, wave=19.77, tip=20.02, attic=20.42, top=21.45)
E = .50                                                    # face of the beam before the axis of the columns
PX, PF, PB = X + 1.25, YF - 1.60, YR + 1.25                # edge of the plinth
STEPS, TREAD, SX = 14, .45, 17.30                          # stairs: risers, tread, half width of the uppermost step
LAMP = (18.82, YF - 2.50)
WELL = (10.30, 16.60, -4.60, 12.00); BLOCK = (9.00, -8.50, 8.90, 23.50); DOME = (0., .20, 7.30, 3.10)
ARCHED, MIDDLE, LOW = (11.17, 13.62, 1.08, 1.90), (6.27, 8.95, 1.86), (2.90, 4.63, 1.26); LEDGE = 10.82
RAIN = ((Z['tip'] - .3, .5), (Z['frieze'], .7), (LEDGE - .1, .8), (6.1, .7))
FRONT = [A*(i - 5.5) for i in range(12)]; SIDE = [YF + A*i for i in range(1, 10)]
RECT = lambda o: [(-X - o, YF - o), (X + o, YF - o), (X + o, YR + o), (-X - o, YR + o)]
PARTS = ['plinth', 'stairs', 'lamps', 'walls', 'columns', 'beam', 'cornice', 'roof', 'dome']


# --- windows and doors ------------------------------------------------------------------------------------------------------------------------------------
def pane(p, z, kind, deep=.24, top=True):
    """One wide light over a narrow three-fold one."""
    lo, hi = np.min(p, 0), np.max(p, 0); u, w = (lo[0] + hi[0])/2, hi[0] - lo[0]; t = FRAME*b.dice.uniform(.85, 1.2)
    m.window(H.rect(u, w, lo[1], z), -deep, (1/3, 2/3), (), .08, .085, t, kind, .06); m.window(H.rect(u, w, z, hi[1]), -deep, (), (), .08, .085, t, kind, .06)


def square(u, z0, z1, w, part=.66, sill=.09):
    p = H.rect(u, w, z0, z1)
    def lay():
        b.reveal(p, m.TRIM, .05, .006, .24); pane(p, z0 + (z1 - z0)*part, ANY)
        if sill: H.side_view([(-.22, z0 - .12), (sill, z0 - .12), (sill, z0 - .015), (-.22, z0 + .012)], u - w/2 - .16, u + w/2 + .16, m.TRIM*b.dice.uniform(.88, 1.))
    return H.Cell(p, lay)


def soft(u, w, z0, spring, rise, n=22):
    """An arch that is almost round, with a hint of a point."""
    a = np.linspace(0, pi, n + 1); x, y = np.cos(a), np.sin(a); lift = .90*y + .10*(1 - np.abs(x)); return [(u - w/2, z0), (u + w/2, z0)] + [(u + w/2*q, spring + rise*l) for q, l in zip(x, lift)]


def arched(u):
    """The tall window of the main floor: a soft point, a ring of stone round it on two small blocks, a flat strip below them."""
    z0, spring, rise, w = ARCHED; p = soft(u, w, z0, spring, rise)
    def lay():
        b.reveal(p, m.TRIM, .05, .006, .24); t = FRAME*b.dice.uniform(.85, 1.2); zt = z0 + .545*(spring + rise - z0); m.window(p, -.24, (), (.545,), .08, .075, t, ANY, .06)
        for s in (-1, 1):
            m.bar((u + s*w/6 - .042, u + s*w/6 + .042), (z0 + .07, zt - .04), -.30, -.254, 0, t); q = np.linspace(0, 1, 9); band([(u + s*w*(1/6 + .150*k**2), zt + .03 + (spring + rise*.735 - zt - .03)*k) for k in q], .08, -.285, .032, t, 'HeroWood')      # over the crossbar both uprights bend outwards to the arch
        c.edge([tuple(x) for x in p[2:]], [(.03, -.02), (.03, .045), (.11, .07), (.27, .07), (.31, .11), (.42, .11), (.42, -.02)], 0., tone=m.TRIM, shut=False, ends=True, stone=.6)
        for s in (-1, 1): m.boxes([(u + s*(w/2 + .23), .055, spring - .09), (u + s*(w/2 + .21), .015, (z0 + spring - .19)/2)], [(.48, .19, .15), (.34, .09, spring - .19 - z0)], tone=m.TRIM*b.dice.uniform(.93, 1.02), bevel=.010)
    return H.Cell(p, lay)


def door(u):
    """A door of two leaves with small panes, and over it a panel with a plain shield."""
    w, z0, z1 = 1.70, FL + .02, 4.72; p = H.rect(u, w, z0, z1)
    def lay():
        b.reveal(p, m.TRIM, .05, .006, .30); t = DOOR*b.dice.uniform(.85, 1.15); m.window(p, -.30, (.5,), (), .10, .11, t, CURTAIN, .06)
        for s in (-1, 1):
            for z, h, glass in ((z0 + .16, .50, 0), (z0 + .80, .50, 1), (z0 + 1.44, .50, 1), (z0 + 2.08, .50, 1)):
                e = .70; cx = u + s*.40
                if glass: m.boxes([(cx + q*(e/2 - .08), -.30, z + h/2) for q in (-1, 1)] + [(cx, -.30, z + .025), (cx, -.30, z + h - .025)], [(.16, .07, h)]*2 + [(e - .32, .07, .05)]*2, mat='HeroWood', tone=t, bevel=.008)
                else: m.boxes([(cx, -.30, z + h/2)], (e, .08, h), mat='HeroWood', tone=t*1.1, bevel=.02)
            m.boxes([(u + s*.40, -.30, z) for z in (z0 + .73, z0 + 1.37, z0 + 2.01, z0 + 2.63)], (.71, .06, .15), mat='HeroWood', tone=t*.9, bevel=.008); m.boxes([(u + s*.10, -.24, z0 + 1.1)], (.03, .05, .5), mat='HeroMetal', tone=(.42, .30, .12), bevel=.008)
        f = m.TRIM; q = 5.52; m.boxes([(u, .06, 6.11), (u, .05, 4.94), (u - 1.18, .05, q), (u + 1.18, .05, q)], [(2.66, .20, .13), (2.54, .15, .11), (.13, .12, 1.04), (.13, .12, 1.04)], tone=f, bevel=.015)
        sh = [(0., -.40), (.17, -.28), (.27, -.08), (.29, .30), (.14, .34), (0., .28), (-.14, .34), (-.29, .30), (-.27, -.08), (-.17, -.28)]; m.solid([(u + x, q + y) for x, y in sh], -.01, .09, tone=f*1.03, bevel=.0); m.solid([(u + x*.72, q + .01 + y*.72) for x, y in sh], .08, .125, tone=f*.96)
        for s in (-1, 1):                                    # scrolls and leaves on both sides of the shield
            for (cx, cz), R, a0, turns, hand in (((.72, -.12), .27, 200., 1.6, 1), ((.98, .24), .15, 20., 1.3, -1), ((.44, .33), .11, 160., 1.2, -1)):
                L = c.curl((cx, cz), R, a0, turns, 22, hand, .2); band([(u + s*x, q + y) for x, y in L], .052 if R > .12 else .034, .0, .054 + .05*R, f*1.02)
                for e, g, h in ((-1, .052, .071), (0, .036, .068)): m.solid([(u + s*L[e][0] + g*cos(a*tau/8), q + L[e][1] + g*sin(a*tau/8)) for a in range(8)], -.01, h, tone=f*1.02)      # both ends of a scroll are closed by a small eye
            for i, (x, y, a, L) in enumerate(((.42, -.30, .15, .30), (.60, -.38, .05, .34), (.92, -.34, .25, .28), (.52, .12, 1.0, .28), (.80, .30, .5, .26), (.98, -.02, -.5, .22), (.36, .10, 1.4, .22))):
                o = np.array([u + s*x, q + y]); v = np.array([s*cos(a), sin(a)]); n = np.array([-v[1], v[0]]); m.solid([tuple(o + v*L*k + n*g*L) for k, g in ((0, -.05), (.3, -.24), (.6, -.20), (1., 0.), (.6, .20), (.3, .24), (0, .05))], -.01, .036 + .003*i, tone=f*.97)
        m.solid([(u - .30, q + .37), (u + .30, q + .37), (u + .24, q + .44), (u, q + .47), (u - .24, q + .44)], -.01, .075, tone=f)
    return H.Cell(p, lay)


# --- the walls ----------------------------------------------------------------------------------------------------------------------------------------------
def wall(p, q, bays, low=None, blind=()):
    """A wall with one window over the other in each bay. bays: middles along the wall."""
    C = []
    for i, u in enumerate(bays):
        if i in blind: continue
        C += [arched(u), square(u, *MIDDLE)] + [low(u, i) if low else square(u, *LOW, part=.70, sill=.05)]
    b.facade(p, q, FL - .3, Z['ceiling'] + .05, C, course=.52, length=(.75, 1.55), bevel=.005)
    with P.side(p, q):
        for u in list(bays) + ([A/2, 2*X - A/2] if low else []): e = 1.72; m.boxes([(u, .045, LEDGE - .06), (u, .03, LEDGE - .18)], [(2*e, .19, .13), (2*e - .06, .12, .10)], tone=m.TRIM*b.dice.uniform(.93, 1.02), bevel=.012)          # the ledge on which the tall windows stand


def walls():
    near = [A*(i + 1.5) for i in range(9)]                                      # the wall behind the open front: nine windows, a blind bay at each end
    wall((-X, YW), (X, YW), near, low=lambda u, i: door(u) if i in (3, 4, 5) else square(u, *LOW, part=.70, sill=.05))
    side = [A*(i + .5) for i in range(8)]; back = [A*(i + .5) for i in range(11)]
    wall((X, YW), (X, YR), side); wall((X, YR), (-X, YR), back); wall((-X, YR), (-X, YW), side)
    for x in FRONT[2:-2]: flat_pillar(x)
    with P.side((-X, YW), (X, YW)):                                            # thin strips on both sides of the flat pillars, under the ledge
        u = np.array([A*i + s*.80 for i in range(1, 11) for s in (-1, 1)]); h = LEDGE - .26 - FL; m.boxes(np.stack([u, np.full(20, .018), np.full(20, FL + h/2)], 1), (.13, .07, h), tone=m.TRIM*.97, bevel=.008)
    for q in ([(-X, YW), (X, YW), (X, WELL[2] - .6), (-X, WELL[2] - .6)], [(-X, WELL[3] + .6), (X, WELL[3] + .6), (X, YR), (-X, YR)], [(-X, WELL[2] - 1.), (-WELL[1] - .6, WELL[2] - 1.), (-WELL[1] - .6, WELL[3] + 1.), (-X, WELL[3] + 1.)], [(WELL[1] + .6, WELL[2] - 1.), (X, WELL[2] - 1.), (X, WELL[3] + 1.), (WELL[1] + .6, WELL[3] + 1.)], [(-WELL[0] + .6, WELL[2] - 1.), (WELL[0] - .6, WELL[2] - 1.), (WELL[0] - .6, WELL[3] + 1.), (-WELL[0] + .6, WELL[3] + 1.)]): b.back(q, -3., Z['attic'] - .4, inn=.43)
    # ceiling and beams of the open front
    y0, y1 = YF + E, YW; P.deck([(-X + E, y0), (X - E, y0), (X - E, y1), (-X + E, y1)], Z['ceiling'], m.TRIM*.92, up=False, step=2.35); t = m.TRIM*.97; za, zc = Z['arch'], Z['ceiling']
    H.quad([(X - E, y0, za), (-X + E, y0, za), (-X + E, y0, zc), (X - E, y0, zc)], (0, 1, 0), 'HeroStone', t)
    for s in (-1, 1): H.quad([(s*(X - E), y0, za), (s*(X - E), y1, za), (s*(X - E), y1, zc), (s*(X - E), y0, zc)], (-s, 0, 0), 'HeroStone', t)
    for x in FRONT[1:-1]: m.boxes([(x, -(y0 + y1)/2, za + .23)], (.96, y1 - y0 + .1, .42), tone=t*b.dice.uniform(.96, 1.03), bevel=.012)


def net(n, high):
    """Two sets of crossing bows round the head of a column, like a basket of pointed arches."""
    def h(phi, t):
        s = 1.02*np.clip(t/.94, 0, 1)**1.55; r = 0.
        for q in (phi - s, phi + s, phi - s - .5, phi + s + .5): r = np.maximum(r, np.exp(-(((q + .5) % 1 - .5)/.085)**2)*(np.ones_like(t) if q is not None else 0))
        return high*np.maximum(r*np.clip((1. - t)/.06, 0, 1), np.clip((t - .93)/.04, 0, 1))
    return h


NET = net(8, .062)
def bell(w, t): return .665 + .345*t**1.9 + NET(w*8/tau, t)


def column(x, y):
    """A smooth shaft of drums, three rings, the net of bows, a square slab."""
    r = lambda z: .765 - .105*((z - FL)/(Z['neck'] - FL))**1.6; zs, d, R, D = [FL], b.dice, [(.0, FL - .01), (r(FL), FL - .01)], [0]
    while zs[-1] < Z['neck'] - 1.5: zs.append(zs[-1] + d.uniform(.72, 1.12))
    zs = [FL + (z - FL)*(Z['neck'] - FL)/(zs[-1] - FL) for z in zs]
    for i, z in enumerate(zs[1:]):
        last = i == len(zs) - 2; R += [(r(z - .008), z - .008)] + ([] if last else [(r(z) - .007, z - .003), (r(z) - .007, z + .003), (r(z + .008), z + .008)]); D += [i] + ([] if last else [i, i, i + 1])
    R += [(.0, R[-1][1])]; D += [D[-1]]; m.turned(x, -y, R, 40, False, drum=D[:len(R) - 1]); k = Z['neck'] - .008
    m.turned(x, -y, [(.0, k - .01), (.655, k - .01), (.725, k + .02), (.745, k + .07), (.725, k + .12), (.685, k + .13), (.685, k + .15), (.735, k + .17), (.752, k + .215), (.735, k + .26), (.685, k + .27), (.685, k + .29), (.735, k + .31), (.735, Z['bell']), (.0, Z['bell'])], 40, False)
    c.bumpy(x, -y, Z['bell'] - .004, Z['slab'] + .002, bell, 160, 17, foot=True, top=True); t = m.TRIM*d.uniform(.95, 1.03)
    m.boxes([(x, -y, Z['slab'] + .05), (x, -y, (Z['slab'] + .10 + Z['arch'])/2)], [(2.08, 2.08, .11), (2.22, 2.22, Z['arch'] - Z['slab'] - .102)], tone=t, bevel=.02)


def band(L, w, d, high, tone, mat='HeroStone'):
    """A raised strip along a line on a wall, in one piece with mitred bends and closed ends; line: (u, z)."""
    L = np.asarray(L, float); t = np.diff(L, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; n = np.stack([-t[:, 1], t[:, 0]], 1); a, e = np.vstack([n[:1], n]), np.vstack([n, n[-1:]])
    k = (a + e)/(1 + (a*e).sum(1))[:, None]*w/2; at = lambda i, f, y: (L[i, 0] + f*k[i, 0], y, L[i, 1] + f*k[i, 1]); V, N, F = [], [], []
    def quad(p, nn): o = len(V); V.extend(p); N.extend([nn]*4); F.extend([[o, o + 1, o + 2], [o, o + 2, o + 3]])
    for i in range(len(L) - 1):
        u = n[i]
        for (f, y), (g, z), nn in (((1, d), (.6, d + high), (u[0], .3, u[1])), ((.6, d + high), (-.6, d + high), (0, 1, 0)), ((-.6, d + high), (-1, d), (-u[0], .3, -u[1]))): quad([at(i, f, y), at(i + 1, f, y), at(i + 1, g, z), at(i, g, z)], nn)
    for i, h in ((0, -1), (len(L) - 1, 1)): v = t[0 if h < 0 else -1]*h; q = [at(i, 1, d), at(i, .6, d + high), at(i, -.6, d + high), at(i, -1, d)]; quad(q[::-h], (v[0], 0, v[1]))
    m.put(mat, V, N, F, np.array([(v[0], v[2]) for v in V])/m.TILE, tone)


def flat_pillar(x):
    """The flat brother of the columns on the wall behind them."""
    with m.at(x, YW):
        n = 20; h = (Z['neck'] - FL)/n; m.boxes([(0, .13, FL + h*(i + .5)) for i in range(n)], [(1.14, .30, h - .003)]*n, tone=m.TRIM*b.dice.uniform(.92, 1.05), bevel=.006); t = m.TRIM
        for z, w in ((Z['neck'] + .06, 1.14), (Z['neck'] + .19, 1.16), (Z['neck'] + .32, 1.13)): m.boxes([(0, .15, z)], (w, .34, .10), tone=t, bevel=.03)
        z0, z1 = Z['bell'], Z['slab']; m.boxes([(0, .15, (z0 + z1)/2)], (1.08, .32, z1 - z0), tone=t*.80, bevel=.004); w = 1.06; q = np.linspace(0, 1, 9)
        for s in (-1, 1):
            for j, a in enumerate((-1, -.5, 0., .5, 1.)):
                L = np.stack([a*w/2 + s*w/2*1.02*q**1.55, z0 + .02 + (z1 - z0 - .06)*q], 1); L = L[np.abs(L[:, 0]) <= w/2 - .02]
                if len(L) > 1: band(L, .075, .270 + .013*(s > 0) + .0024*j, .080, t)
        m.boxes([(0, .20, z1 + .05), (0, .23, (z1 + .10 + Z['arch'])/2)], [(1.34, .46, .11), (1.5, .54, Z['arch'] - z1 - .102)], tone=t, bevel=.02)


def columns():
    for x in FRONT: column(x, YF)
    for s in (-1, 1): [column(s*X, y) for y in SIDE]
    for x in FRONT[1:-1]: column(x, YR)
    for x in (FRONT[1], FRONT[-2]): column(x, YW)


# --- the band over the columns ------------------------------------------------------------------------------------------------------------------------------
def run(prof, o=E, **k): b.along(RECT(o), prof, closed=True, **k)


def beam():
    z = Z; run([(-1.0, z['arch']), (0., z['arch']), (0., z['arch'] + .215), (.03, z['arch'] + .225), (.03, z['arch'] + .475), (.06, z['arch'] + .485), (.06, z['arch'] + .735)], stone=1.9)
    run([(.06, z['arch'] + .735), (.09, z['arch'] + .76), (.10, z['arch'] + .80), (.20, z['arch'] + .92), (.22, z['arch'] + .93), (.22, z['frieze'] - .03), (0., z['frieze'] + .01)], stone=1.6, wet=.3); R = RECT(E)
    for i in range(4): b.facade(R[i], R[(i + 1) % 4], z['frieze'], z['leaf'] + .05, course=.66, length=(1.1, 2.1), bevel=.004, drips=[(0, 60, z['leaf'], .30, .9)])
    for i in range(4): b.facade(R[i], R[(i + 1) % 4], z['attic'] - .1, z['top'] - .2, course=.45, length=(.9, 1.7), bevel=.004, drips=[(0, 60, z['top'] - .2, .55, 1.2)])
    run([(-.02, z['top'] - .22), (.07, z['top'] - .19), (.07, z['top'] - .12), (.12, z['top'] - .09), (.12, z['top'] - .01), (.11, z['top']), (-.85, z['top'] + .03)], stone=1.5, wet=.5)


def cornice():
    z = Z; run([(-.02, z['leaf']), (.05, z['leaf'] + .02), (.05, z['leaf'] + .06), (.10, z['leaf'] + .36), (.10, z['leaf'] + .40), (.05, z['teeth']), (.05, z['plate']), (.46, z['plate']), (.46, z['wave'] - .03), (.50, z['wave'])], stone=1.4)
    run([(.50, z['wave']), (.515, z['wave'] + .04), (.60, z['wave'] + .22), (.74, z['tip'] - .06), (.74, z['tip']), (.81, z['tip'] + .02), (.81, z['tip'] + .19), (.79, z['tip'] + .20), (-.02, z['attic'] + .02)], stone=1.4, wet=.35); R = RECT(E)
    for i in range(4):
        L = b.wide(R[i], R[(i + 1) % 4]); n = round(L/.8365); g = L/n; u = g*(np.arange(n) + .5); o = np.ones(n); t = m.TRIM
        with P.side(R[i], R[(i + 1) % 4]):
            T = (t[None]*b.dice.uniform(.9, 1.06, n)[:, None]); h = z['plate'] - z['teeth']
            for j in range(n):                                                 # brackets with a folded foot
                H.side_view([(.04, z['teeth'] + .06), (.16, z['teeth'] + .05), (.215, z['teeth'] + .10), (.20, z['teeth'] + .19), (.24, z['teeth'] + .23), (.31, z['teeth'] + .27), (.34, z['teeth'] + .35), (.32, z['teeth'] + .42), (.40, z['teeth'] + .47), (.42, z['plate'] - .06), (.42, z['plate'] + .004), (.04, z['plate'] + .004)], u[j] - .17, u[j] + .17, T[j])
                m.boxes([(u[j] + q, .425, z['plate'] - .12) for q in (-.10, 0., .10)], (.055, .03, .20), tone=T[j], bevel=.008)
            c.balls(np.stack([np.r_[u, u[:-1] + g/2], np.full(2*n - 1, .465), np.full(2*n - 1, (z['plate'] + z['wave'])/2 - .01)], 1), np.r_[o*.055, o[:-1]*.032], 6)
            k = 4*n; w = L/k; v = w*(np.arange(k) + .5); a = np.array([.532, z['wave'] + .065]); e = np.array([.735, z['tip'] - .075]); nrm = np.array([-(e - a)[1], (e - a)[0]])/np.linalg.norm(e - a)*-1
            W = lambda uu, f: np.stack([uu, a[0] + (e[0] - a[0])*f, a[1] + (e[1] - a[1])*f], 1)
        way = np.array([(R[(i + 1) % 4][0] - R[i][0])/L, (R[(i + 1) % 4][1] - R[i][1])/L]); out = np.array([way[1], -way[0]]); G = lambda q: np.stack([R[i][0] + way[0]*q[:, 0] + out[0]*q[:, 1], R[i][1] + way[1]*q[:, 0] + out[1]*q[:, 1], q[:, 2]], 1)
        lo, hi = W(v - w*.5, np.zeros(k)), W(v, np.ones(k)); lo2 = W(v + w*.5, np.zeros(k)); d = np.array([0, -.004, .004])                                # the wave: a line that runs up and down over the hollow
        bars(G(lo + d), G(hi + d), m.TRIM*1.02); bars(G(hi), G(lo2), m.TRIM*1.02); q = W(v, np.full(k, .16)); q[:, 1] -= .012
        with P.side(R[i], R[(i + 1) % 4]): c.balls(q, .045, 6); k2 = 4*n; w2 = L/k2; b_ = w2*(np.arange(k2) + .5); m.boxes(np.stack([b_, np.full(k2, .083), np.full(k2, z['leaf'] + .20)], 1), (w2*.72, .06, .23), tone=m.TRIM*.99, bevel=.028)


def bars(p, q, tone): bodies.bars(p, q, .062, .062, 'HeroStone', tone)


# --- foot, stairs, lamps -------------------------------------------------------------------------------------------------------------------------------------
def plinth():
    R = [(-PX, PF), (PX, PF), (PX, PB), (-PX, PB)]
    with b.tones(np.array(STONE)*(.80, .77, .74)):
        for i in range(4): b.facade(R[i], R[(i + 1) % 4], -3., FL - .20, course=.44, length=(.7, 1.45), bevel=.028, grey=.12)
        for s in (-1, 1):
            x0, x1 = LAMP[0] - .93, LAMP[0] + .93; y0, y1 = PF - 1.80, PF; Q = [(s*x0, y1), (s*x0, y0), (s*x1, y0), (s*x1, y1)][::s]
            for i in range(3): b.facade(Q[i], Q[i + 1], -3., FL - .20, course=.44, length=(.6, 1.1), bevel=.028, grey=.12)
    cap = [(-.08, FL - .22), (.06, FL - .20), (.075, FL - .17), (.075, FL - .02), (.06, FL), (-.45, FL)]; tone = m.TRIM*.90; L = LAMP[0]
    b.along([(L + .985, PF), (PX, PF), (PX, PB), (-PX, PB), (-PX, PF), (-L - .985, PF)], cap, tone=tone, stone=1.5)
    for s in (-1, 1): b.along([(s*(L - .93), PF), (s*(L - .93), PF - 1.8), (s*(L + .93), PF - 1.8), (s*(L + .93), PF)][::s], cap, tone=tone, stone=1.5); b.floor(s*L - .49, s*L + .49, PF - 1.36, PF, FL - .002, tone*.97, 'HeroStone', .9); b.floor(s*L - (.96 if s > 0 else 1.02), s*L + (1.02 if s > 0 else .96), PF - .03, PF + .47, FL - .004, tone*.97, 'HeroStone', .9)
    b.along([(-L + .93, PF), (L - .93, PF)], [(-.03, FL - .139), (0., FL - .139), (0., FL - .035), (.02, FL - .032), (.02, FL - .006), (.014, FL), (-.45, FL)], tone=GRANITE*1.05, mat='HeroStep', stone=1.7, caps=False)
    i = .45; b.floor(-PX + i, PX - i, PF + i, YW, FL, FLOORING, size=1.0)
    for s in (-1, 1): a, e = sorted((s*(PX - i), s*(X - .1))); b.floor(a, e, YW, PB - i, FL, FLOORING*.95, size=1.0)
    b.floor(-X + .1, X - .1, YR - .1, PB - i, FL, FLOORING*.95, size=1.0)


def stairs():
    h = FL/STEPS
    for k in range(1, STEPS):
        z = FL - h*k; x, y = SX + TREAD*k, PF - TREAD*k; foot = -3. if k == STEPS - 1 else z - h - .03
        b.along([(-x, PF + .02), (-x, y), (x, y), (x, PF + .02)], [(0., foot), (0., z - .035), (.02, z - .032), (.02, z - .006), (.014, z), (-TREAD - .03, z)], tone=GRANITE*b.dice.uniform(.92, 1.08), mat='HeroStep', stone=1.7, caps=False)


def lamps():
    for s in (-1, 1):
        x, d = s*LAMP[0], -LAMP[1]; st = m.TRIM*.98; z = FL; ir = lambda r, n=20, t=IRON: m.turned(x, d, r, n, False, 'HeroMetal', t)
        m.boxes([(x, d, z + .10), (x, d, z + .73), (x, d, z + 1.36), (x, d, z + 1.47)], [(1.34, 1.34, .20), (1.10, 1.10, 1.06), (1.24, 1.24, .20), (1.06, 1.06, .02)], tone=st, bevel=.02)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)): m.boxes([(x + dx*.55, d + dy*.55, z + .73)], (.05 if dx else .74, .05 if dy else .74, .74), tone=st*.93, bevel=.02)          # a sunk field shows as a thin plate
        z += 1.47; ir([(.0, z), (.40, z), (.42, z + .06), (.40, z + .12), (.30, z + .16), (.28, z + .24), (.34, z + .34), (.35, z + .46), (.29, z + .58), (.27, z + .64), (.31, z + .68), (.31, z + .74), (.0, z + .75)])
        for a in range(8): w = a*tau/8; c.balls(np.array([[x + .335*cos(w), d + .335*sin(w), z + .41]]), .075, 7, 'HeroMetal', IRON*1.5, 1.7)
        z += .745; m.turned(x, d, [(.0, z), (.235, z), (.235, z + .05), (.222, z + .06), (.195, z + 3.02), (.21, z + 3.05), (.21, z + 3.12), (.0, z + 3.125)], 8, True, tone=st*1.02)
        z += 3.12; ir([(.0, z), (.24, z), (.26, z + .05), (.22, z + .10), (.24, z + .16), (.40, z + .30), (.46, z + .42), (.44, z + .47), (.20, z + .50), (.12, z + .62), (.14, z + .80), (.08, z + .95), (.10, z + 1.05), (.17, z + 1.12), (.17, z + 1.16), (.0, z + 1.17)])
        for a in range(6):
            w = a*pi/3; q = np.array([cos(w), sin(w)]); path = [(x + q[0]*r, d + q[1]*r, z + v) for r, v in ((.36, .36), (.50, .27), (.64, .29), (.72, .38), (.72, .48))]; m.tube(path, .034, 7, 'HeroMetal', IRON); globe(x + q[0]*.72, d + q[1]*.72, z + .46, .205)
            m.boxes([(x + cos(w + pi/6)*.42, d + sin(w + pi/6)*.42, z + .22)], (.12, .12, .22), mat='HeroMetal', tone=IRON*1.4, bevel=.04)
        globe(x, d, z + 1.15, .225)


def globe(x, d, z, r):
    """A lamp of milk glass like a drop that stands on its thick end, with a tip of iron."""
    m.turned(x, d, [(.0, z), (r*.55, z), (r*.60, z + .05), (r*.5, z + .09), (.0, z + .095)], 14, False, 'HeroMetal', IRON); k = [(.0, .0), (.48, .0), (.78, .28), (.97, .72), (1., 1.08), (.93, 1.48), (.74, 1.88), (.46, 2.24), (.24, 2.46), (.0, 2.50)]
    m.turned(x, d, [(r*a, z + .088 + r*h) for a, h in k], 18, False, 'HeroLamp', (.62, .61, .57)); m.turned(x, d, [(.0, z + r*2.44 + .08), (r*.30, z + .08 + r*2.42), (r*.30, z + .08 + r*2.52), (.02, z + .08 + r*2.66), (.0, z + .09 + r*3.)], 8, False, 'HeroMetal', IRON)


# --- the roof ------------------------------------------------------------------------------------------------------------------------------------------------
def light(x, y, w, l, h=.42, rise=.40, tone=None):
    """A roof light: a low box of stone and two slopes of milky glass between bars."""
    z = Z['attic'] + .02; m.boxes([(x, -y, z + h/2 - .05)], (w, l, h + .1), tone=m.TRIM*b.dice.uniform(.72, .9), bevel=.015); long = w > l; a, e = (w, l) if long else (l, w); n = max(2, round(a/.75)); u = np.linspace(-a/2 + .06, a/2 - .06, n + 1); f = e/2 - .06; z += h
    G = lambda s, t, k: (x + s, y + t, z + k) if long else (x + t, y + s, z + k); tone = MILK if tone is None else np.asarray(tone); N = np.array([rise, f])/np.hypot(rise, f)
    for side in (-1, 1):
        for i in range(n): g = b.dice.normal(0, .012, 2); v = np.array([g[0], side*N[0], N[1]]); v = v if long else v[[1, 0, 2]]; q = [G(u[i], side*f, .02), G(u[i + 1], side*f, .02), G(u[i + 1], 0, rise), G(u[i], 0, rise)]; H.quad(q, tuple(v/np.linalg.norm(v)), 'HeroDome', tone*b.dice.uniform(.75, 1.12))
        for i in range(n + 1): bodies.bars(np.array([G(u[i], side*f, .03)]), np.array([G(u[i], .02*side, rise + .01)]), .05, .05, 'HeroPaint', RIBS*.8)
    for s in (u[0], u[-1]): q = [G(s, -f, .0), G(s, f, .0), G(s, 0, rise)]; o = np.sign(s); H.world('HeroPaint', q, [(o, 0, 0) if long else (0, o, 0)]*3, [[0, 1, 2]], RIBS*.7)
    bodies.bars(np.array([G(-a/2, 0, rise + .02)]), np.array([G(a/2, 0, rise + .02)]), .09, .06, 'HeroPaint', RIBS*.8); bodies.bars(np.array([G(-a/2 + .02, s*f, .03) for s in (-1, 1)]), np.array([G(a/2 - .02, s*f, .03) for s in (-1, 1)]), .07, .07, 'HeroPaint', RIBS*.8)


def roof():
    z, top = Z['attic'], Z['top']; q = RECT(E - .85); x0, x1, y0, y1 = WELL; W = [[(s*x0, y0), (s*x1, y0), (s*x1, y1), (s*x0, y1)] for s in (-1, 1)]; W = [w if s > 0 else w[::-1] for w, s in zip(W, (-1, 1))]
    P.skin(q[::-1], [(0, z, m.TRIM*.75), (0, top + .03, m.TRIM*.8)], closed=True, step=2.5, high=9.); P.deck(RECT(E - .84), z, ROOFING, 'HeroRoof', holes=W, step=1.6)
    for s in (-1, 1):                                                          # the two yards: walls that look inwards, windows, a low rim
        a, e = sorted((s*x0, s*x1)); w = [(a, y0), (a, y1), (e, y1), (e, y0)]; P.deck([(a, y0), (e, y0), (e, y1), (a, y1)], 2.6, FLOORING*.6, 'HeroStep')
        for i in range(4):
            p, r = w[i], w[(i + 1) % 4]; L = b.wide(p, r); n = 4 if L > 9 else 2
            with b.tones(np.array(STONE)*(.88, .87, .85)): b.facade(p, r, 2.5, z - .01, [b.win(L*(k + .5)/n, 1.35, v, v + 2.1, FRAME*2, ANY, cols=(.5,), bars=(.7,)) for k in range(n) for v in (4.4, 9.4, 13.9)], course=.52, length=(.8, 1.6), bevel=None)
        g, o = .13, .021; t = m.TRIM*.8; m.boxes([((a + e)/2, -(y0 - g - o), z + .20), ((a + e)/2, -(y1 + g + o), z + .20), (a - g - o, -(y0 + y1)/2, z + .20), (e + g + o, -(y0 + y1)/2, z + .20)], [(e - a + 4*g, 2*g, .44)]*2 + [(2*g, y1 - y0 + 2*o - .004, .44)]*2, tone=t, bevel=.02)
    light(0, 15.2, 8.4, 4.2, .75, .7)
    for x, y in ((-11.4, -12.3), (0., -12.3), (11.6, -12.2)): light(x, y, 5.2, 3.3, .5, .55, tone=(.50, .52, .51))
    for x, y in ((-14.6, -18.4), (-7.4, -18.5), (-.4, -18.3), (6.6, -18.5), (13., -18.4)): light(x, y, 3.7, 2.0, .35, .5)
    for x, y in ((-22.1, -12.), (-21.6, -2.6), (-21.2, 7.9), (22., -11.4), (21.8, -1.5), (21.4, 7.9)): light(x, y, 2.3, 3.6)
    for x, y in ((-21.8, 17.2), (-12.6, 16.6), (12.8, 17.2), (21.8, 17.2)): light(x, y, 3.2, 2.4)
    for x, y, r, h in ((-18.4, -8., .22, 1.1), (19., 4.4, .22, .9), (7.6, 18.2, .16, .8), (-6.2, -10., .2, 1.)): m.turned(x, -y, [(0, z - .1), (r, z - .1), (r, z + h), (r*1.7, z + h + .02), (r*1.7, z + h + .06), (.02, z + h + .26), (0, z + h + .265)], 14, False, 'HeroPaint', RIBS*.8)


def dome():
    hx, y0, y1, top = BLOCK; z = Z['attic']; R = [(-hx, y0), (hx, y0), (hx, y1), (-hx, y1)]; openings = {0: (4.2, 15.), 1: (3.4, 13.8), 2: (5., 12.6), 3: (2.6, 9.4, 14.4)}
    for i in range(4): b.facade(R[i], R[(i + 1) % 4], z - .1, top - .30, [b.win(u, 1.1, z + 1.1, z + 1.95, FRAME*1.5, DARK, cols=(.5,), sill=.04) for u in openings[i]], course=.52, length=(.8, 1.6), bevel=.004, tint=.95)
    b.along(R, [(-.03, top - .32), (.05, top - .30), (.05, top - .20), (.14, top - .12), (.14, top + .01), (-.44, top + .03), (-.46, top + .02), (-.46, top - .06)], closed=True, stone=1.6, wet=.4); P.deck(c.inset(c.closed(R), -.44), top, ROOFING*.95, 'HeroRoof', step=1.6); b.back(R, z - .5, top - .1)
    for i, u in ((3, 6.2), (0, 9.6)):
        with P.side(R[i], R[(i + 1) % 4]): b.cooler(u, z + 1.3, 0.)
    k = .10; line = [(-hx + k, y0 + k), (hx - k, y0 + k), (hx - k, y1 - k), (-hx + k, y1 - k), (-hx + k, y0 + k)]; b.rail(line, top + .02, .80, IRON*3, 1.6, 2)
    x, y, r, h = DOME; Q = (r*r + h*h)/(2*h); a1 = np.arcsin(r/Q); n, k = 48, 9; c0 = top + .28 + h - Q; m.turned(x, -y, [(r + .30, top - .01), (r + .30, top + .20), (r + .22, top + .28), (r - .25, top + .30)], 72, False, tone=m.TRIM*.85); T = np.linspace(a1, .075, k + 1); wa = tau*np.arange(n)/n
    pt = lambda w, t, o=0.: np.array([x + (Q + o)*sin(t)*cos(w), y + (Q + o)*sin(t)*sin(w), c0 + (Q + o)*cos(t)])
    for i in range(n):
        w0, w1 = wa[i], wa[i] + tau/n
        for j in range(k): p = [pt(w0, T[j]), pt(w1, T[j]), pt(w1, T[j + 1]), pt(w0, T[j + 1])]; v = np.cross(p[1] - p[0], p[3] - p[0]); v = v/np.linalg.norm(v) + b.dice.normal(0, .010, 3); H.quad([tuple(e) for e in p], tuple(v/np.linalg.norm(v)), 'HeroDome', MILK*b.dice.uniform(.80, 1.12)*(1. - .12*(b.dice.random() < .08)))
        S = np.array([pt(w0, t, .028) for t in np.linspace(a1, .07, 13)]); bodies.bars(S[:-1], S[1:], .062, .085, 'HeroPaint', RIBS)
    for j in range(1, k): S = np.array([pt(w, T[j], .008) for w in np.append(wa, tau)]); bodies.bars(S[:-1], S[1:], .035, .05, 'HeroPaint', RIBS*.95)
    zt = c0 + Q; m.turned(x, -y, [(.95, zt - .06), (.95, zt + .03), (.80, zt + .08), (.10, zt + .13), (.07, zt + .2), (.055, zt + 1.6), (.035, zt + 1.62), (.03, zt + 3.1), (.0, zt + 3.12)], 20, False, 'HeroPaint', RIBS)


def lay(k): globals()[k]()


def hull():
    """What cars bump into."""
    h, pr = m.hull_box, m.hull_prism; h(-X - E, X + E, YW, YR + E, -3, Z['top']); h(-PX, PX, PF, PB, -3, FL); h(-X - E, X + E, YF - E, YW, Z['arch'], Z['top']); ring = lambda x, y, r, n=8: [(x + r*cos(tau*(i + .5)/n), y + r*sin(tau*(i + .5)/n)) for i in range(n)]
    for x in FRONT: pr(ring(x, YF, .80), FL, Z['arch'])
    for s in (-1, 1): [pr(ring(s*X, y, .80), FL, Z['arch']) for y in SIDE]; x, y = s*LAMP[0], LAMP[1]; h(x - .93, x + .93, PF - 1.8, PF, -3, FL); h(x - .62, x + .62, y - .62, y + .62, FL, FL + 1.47); h(x - .26, x + .26, y - .26, y + .26, FL + 1.47, 9.)
    [pr(ring(x, YR, .80), FL, Z['arch']) for x in FRONT[1:-1]]
    k = STEPS - 1; x1, y1 = SX + TREAD*k, PF - TREAD*k; pr([(-x1, y1), (x1, y1), (SX, PF), (-SX, PF)], -3, [.1, .1, FL, FL])
    for s in (-1, 1): pr([(s*x1, y1), (s*x1, PF), (s*SX, PF)], -3, [.1, .1, FL])
    h(-BLOCK[0], BLOCK[0], BLOCK[1], BLOCK[2], Z['attic'], BLOCK[3] + .8); pr(ring(DOME[0], DOME[1], DOME[2]*.86, 16), BLOCK[3], BLOCK[3] + DOME[3]*.8)
