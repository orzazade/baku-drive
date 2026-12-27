"""The two porches: square piers, a cornice on brackets, and between them the carved doorway: a round arch in three rings, half columns shaped like minarets, writing, scrolls, a door of dark wood."""
import numpy as np
from math import cos, sin, pi, tau
import mason as m, carve, finestone as fs, shape as sh, parts as p, body
from parts import LIME, MAHOGANY, box, around, bow, flat, plain, trim, shaped, face
A, B = sh.PIER; R = sh.RECESS; SPRING, DOOR, SILL = 4.64, .82, 1.6; TOP = sh.PTOP
ROWS = body.ROWS[body.ROWS < 6.2]; ZS = np.concatenate([ROWS, [6.58, 6.95, 7.24]])
CORNICE = [(-.16, 7.84), (.06, 7.84), (.06, 7.91), (.12, 7.96), (.12, 8.03), (.22, 8.10), (.27, 8.12), (.32, 8.17), (.32, TOP), (-.30, TOP + .03)]


def stones(u0, u1, z0, z1, d, seed, **k): fs.wall(u0, u1, z0, z1, d=d, zs=ZS, look=p.look, length=(.60, .90), bevel=.008, sink=.014, seed=seed, **k)


def bracket(u, d, tone):
    """A block that carries the cornice, its foot cut into three small hanging steps."""
    w = .070*(1 + m.rng.uniform(-.04, .04)); shaped(u - w, u + w, [(d - .02, 7.55), (d + .03, 7.56), (d + .05, 7.62), (d + .11, 7.64), (d + .13, 7.71), (d + .21, 7.73), (d + .23, 7.85), (d - .02, 7.85)], tone); shaped(u - w*.45, u + w*.45, [(d - .02, 7.42), (d + .03, 7.46), (d + .04, 7.58), (d - .02, 7.58)], tone*.95)


def piers(back):
    F = sh.PORCH; s0 = 200 + 50*back
    for s in (-1, 1):
        a, b = sorted((s*A, s*B)); stones(a, b, body.LOWZ, 7.24, R, s0 + s); fs.wall(a, b, 7.24, 7.86, d=R, zs=[7.52], look=p.look, length=(.3, .6), seed=s0 + 3 + s, bevel=.004)
        with m.at(s*A, -R/2, 3 if s > 0 else 1): stones(-R/2, R/2, body.LOWZ, 7.24, 0., s0 + 6 + s); fs.wall(-R/2, R/2, 7.24, 7.86, zs=[7.52], look=p.look, length=(.3, .6), seed=s0 + 8 + s, bevel=.004)
        with m.at(s*B, F/2 - R, 1 if s > 0 else 3):              # the flank with its small window; u runs away from the front on the right side
            h = F/2; e = s; f = lambda q, r: tuple(sorted((e*q, e*r))); c = .12*e; W = p.arched(c, .30, 3.35, 4.62, 10)
            stones(*f(-h, -h + .95), body.LOWZ, 7.24, 0., s0 + 11 + s); stones(*f(h - .40, h), body.LOWZ, 7.24, 0., s0 + 13 + s); stones(*f(-h + .95, h - .40), body.LOWZ, 7.24, -sh.IN, s0 + 15 + s, holes=[W], core=(-.03, -.03)); fs.wall(-h, h, 7.24, 7.86, zs=[7.52], look=p.look, length=(.4, .8), seed=s0 + 17 + s, bevel=.004)
            for u, g in ((e*(-h + .95), e), (e*(h - .40), -e)): plain('HeroStone', [[[u, -sh.IN - .03, 1.], [u, 0, 1.], [u, 0, 7.26], [u, -sh.IN - .03, 7.26]]], LIME*.93, (g, 0, 0))
            body.window(c, w=.30, sill=3.35, spring=4.62, ring=False, room=3); t = np.linspace(0, pi, 13); arc = lambda r: np.stack([c + r*np.cos(t), 4.62 + r*np.sin(t)], 1); bow('wave', c, 4.62, .33, .47, 0, pi, -sh.IN + .03, LIME*1.02, 14)
            carve.edge(arc(.32), [(-.02, -.02), (-.02, .045), (.01, .05), (.02, .03)], -sh.IN, tone=trim()[0], shut=False); carve.edge(arc(.48), [(-.02, .03), (.0, .06), (.04, .05), (.045, -.02)], -sh.IN, tone=trim()[0], shut=False); [box(c + g*.42 - .12, c + g*.42 + .12, -sh.IN - .01, -sh.IN + .075, 4.565, 4.626, trim()[0], sides=p.ALL) for g in (-1, 1)]
            for u in (e*(-h + .14), e*(-h + .55), e*(-h + .90)): bracket(u, 0., trim()[0])
        for u in np.linspace(A + .09, B - .09, 4): bracket(s*u, R, trim()[0])
    for u in np.linspace(-A + .30, A - .30, 9):
        bracket(u, 0., trim()[0])
    for u in (np.linspace(-A + .30, A - .30, 9)[:-1] + .305): carve.edge([[u - .12, 7.52], [u + .12, 7.52], [u + .12, 7.76], [u - .12, 7.76]], [(-.04, .004), (-.03, .03), (.0, .03), (.01, -.02)], 0., tone=trim()[0])
    P = [(-B, F - R + .1), (-B, -R), (-A, -R), (-A, 0), (A, 0), (A, -R), (B, -R), (B, F - R + .1)]; o, U, D = m.here[-1]; P = [tuple((o + U*x - D*y)[:2]) for x, y in P]; E = [tuple((o + U*x)[:2]) for x in (-1.36, 1.36)]          # the foot stops at the door
    around(P, [(-.16, 7.20), (.04, 7.21), (.07, 7.25), (.07, 7.29), (-.16, 7.32)], shut=False, piece=.9); around(P, CORNICE, shut=False, piece=.9); [around(q, [(-.03, 1.), (.075, 1.), (.075, 2.14), (.05, 2.2), (.03, 2.27), (-.03, 2.30)], shut=False, piece=1.) for q in (P[:4] + [E[0]], [E[1]] + P[4:])]
    around(P, [(.20, TOP - .02), (-.26, TOP), (-.26, TOP + .16), (-.22, TOP + .17), (-.22, TOP + .21), (-.5, TOP + .22)], shut=False, piece=1.2, tone=np.array([.60, .56, .49])); plain('HeroPave', [[[u0, d0, TOP + .19], [u1, d0, TOP + .19], [u1, d1, TOP + .19], [u0, d1, TOP + .19]] for u0, u1, d0, d1 in ((-B + .3, B - .3, -.35, -F + R - .5), (-B + .3, -A - .3, R - .3, -.35), (A + .3, B - .3, R - .3, -.35))], np.array([.30, .295, .28]), (0, 0, 1.))


def column(u, kind):
    """A half column like a small minaret: carved rings, a folded head, a ribbed cap, a crescent."""
    d = .07; r = .145; T = LIME*1.02; roll = lambda z, q=.035: p.turned(u, d, [(r - .01, z - .035), (r + q, z - .012), (r + q, z + .012), (r - .01, z + .035)], T, 12)
    p.turned(u, d, [(.06, 2.30), (.12, 2.34), (r + .03, 2.40), (r + .03, 2.46), (r, 2.50)], T, 12); p.turned(u, d, [(r - .006, 2.48), (r - .006, 5.76)], LIME*.7, 12)
    for a, b, name in ((2.50, 2.74, 'fret' if kind else 'vine'), (2.76, 3.12, 'vine')): p.wrapped(name, u, d, r, a, b, T, 10, -.35, pi + .35)
    p.turned(u, d, [(r + .015, 3.21), (r + .015, 3.66)], T, 28, flute=.10)
    if kind: p.turned(u, d, [(r + .005, 3.76), (r + .005, 4.46)], T, 28, flute=.10); p.turned(u, d, [(r, 4.54), (r, 5.14)], T, 28, flute=.10); p.wrapped('wave', u, d, r, 5.22, 5.74, T, 10, -.35, pi + .35)
    else: [p.wrapped('vine', u, d, r, a, b, T, 10, -.35, pi + .35) for a, b in ((3.76, 4.08), (4.10, 4.46), (4.54, 4.84), (4.84, 5.14), (5.22, 5.48), (5.48, 5.74))]
    [roll(z) for z in (2.75, 3.16, 3.71, 4.50, 5.18, 5.77)]
    for t in range(4):                                       # the head: four rows of leaves, each further out
        z, q = 5.80 + t*.10, r + .008 + t*.018; p.turned(u, d, [(q - .06, z), (q + .012, z + .02), (q + .016, z + .085), (q - .004, z + .10), (q - .07, z + .103)], T*(.98 - .03*(t % 2)), 20, flute=.13)
    p.turned(u, d, [(r + .06, 6.20), (r + .085, 6.22), (r + .085, 6.26), (.004, 6.271)], T, 16); p.turned(u, d, [(r - .03, 6.254), (r + .03, 6.265), (r + .035, 6.31), (r - .01, 6.40), (.075, 6.49), (.035, 6.55), (.022, 6.58)], T, 20, flute=.09); p.turned(u, d, [(.02, 6.57), (.042, 6.60), (.042, 6.62), (.018, 6.65)], T, 8)
    a = np.linspace(-.5, pi + .5, 15); c = np.array([u, 6.74]); O = np.stack([c[0] + .085*np.cos(a + pi), c[1] + .085*np.sin(a + pi)], 1); I = np.stack([c[0] + .062*np.cos(a[::-1] + pi), c[1] + .03 + .070*np.sin(a[::-1] + pi)], 1); carve.plate(np.concatenate([O, I[1:-1]]), [], d - .01, d + .03, bevel=0, tone=T, back=True)


def ribs(r0, r1, d0, d1, n, tone):
    """The middle ring: a fan of narrow stone folds."""
    a = np.linspace(0, pi, n + 1); c = lambda r, t, d: [r*cos(t), d, SPRING + r*sin(t)]; Q, N, T = [], [], []; w = (r1 - r0)/3
    for i in range(n):
        b = (a[i] + a[i + 1])/2; k = tone*(1 + m.rng.normal(0, .03))
        for j in range(3):
            q0, q1 = r0 + j*w, r0 + (j + 1)*w; e0, e1 = d0 + (d1 - d0)*(j/3), d0 + (d1 - d0)*((j + 1)/3); g = .036
            if j == 0: Q += [[c(q0, a[i], e0 - .12), c(q0, b, e0 - .12), c(q0, b, e0 + g), c(q0, a[i], e0)], [c(q0, b, e0 - .12), c(q0, a[i + 1], e0 - .12), c(q0, a[i + 1], e0), c(q0, b, e0 + g)]]; N += [(-cos(b), 0, -sin(b))]*2; T += [k]*2
            Q += [[c(q0, a[i], e0), c(q0, b, e0 + g), c(q1, b, e0 + g + .012), c(q1, a[i], e0)], [c(q0, b, e0 + g), c(q0, a[i + 1], e0), c(q1, a[i + 1], e0), c(q1, b, e0 + g + .012)], [c(q1, a[i], e0 - .02), c(q1, b, e0 + g + .012), c(q1, b, e1 + g), c(q1, a[i], e1)], [c(q1, b, e0 + g + .012), c(q1, a[i + 1], e0 - .02), c(q1, a[i + 1], e1), c(q1, b, e1 + g)]]; v = (cos(b), sin(b)); N += [(sin(b)*.8, 1, -cos(b)*.8), (-sin(b)*.8, 1, cos(b)*.8), (-v[0], .3, -v[1]), (-v[0], .3, -v[1])]; T += [k]*2 + [k*.9]*2
    plain('HeroStone', Q, np.array(T), N)


def door(kind):
    D = -.50; w = DOOR; z1 = 4.30; bar = lambda u0, u1, a, b, o=0., t=MAHOGANY, q='udDzZ': box(u0, u1, D - .10, D + o, a, b, t, 'HeroWood', q); f = p.arched(0, w, SILL, SPRING, 18); PT = MAHOGANY*1.15
    carve.edge(f, [(-.09, -.05), (-.09, .02), (-.05, .05), (.0, .05)], D, 'HeroWood', MAHOGANY); p.slices('HeroWood', 0, w - .01, SILL, lambda u: SPRING + np.sqrt(max((w - .01)**2 - u*u, 0)), D - .02, MAHOGANY*.8, lambda u, z: np.stack([u, z], -1), 16)
    bar(-w + .02, w - .02, z1 - .07, z1 + .09, .07); bar(-.06, .06, SILL, SPRING + w - .06, .06); bar(-.035, .035, 3.9, z1 - .05, .10)
    for s in (-1, 1):
        a, b = sorted((s*.12, s*.66)); c = (a + b)/2; mould = [(-.03, .0), (-.02, .02), (.01, .025), (.02, .0)]
        for za, zb, name in ((2.52, 4.12, 'leaf'), (1.74, 2.30, 'square')):
            P = [[a + .03, D + .0, za + .03], [b - .03, D + .0, za + .03], [b - .03, D + .0, zb - .03], [a + .03, D + .0, zb - .03]]; p.panel(name, P, PT, flip=s < 0, turn=name == 'leaf'); carve.edge([[a, za], [b, za], [b, zb], [a, zb]], mould, D - .004, 'HeroWood', MAHOGANY*1.1)
        q = .66; P = np.array([[s*.10, D + .004, z1 + .12], [s*.10 + s*q, D + .004, z1 + .12], [s*.10 + s*q, D + .004, z1 + .12 + q], [s*.10, D + .004, z1 + .12 + q]]); t = np.linspace(0, pi/2, 9); O = np.array([s*.10, z1 + .12]); x0, y0, x1, y1 = p.cv.PANELS['fan']; Q = [[[O[0], D + .004, O[1]], [O[0] + s*q*cos(g)*.93, D + .004, O[1] + q*sin(g)*1.15], [O[0] + s*q*cos((g + h)/2)*.93, D + .004, O[1] + q*sin((g + h)/2)*1.15], [O[0] + s*q*cos(h)*.93, D + .004, O[1] + q*sin(h)*1.15]] for g, h in zip(t[:-1], t[1:])]
        k = x1 - x0; face('HeroPanel', Q, np.array([[[x0, y0], [x0 + k*cos(g), y0 + k*sin(g)], [x0 + k*cos((g + h)/2), y0 + k*sin((g + h)/2)], [x0 + k*cos(h), y0 + k*sin(h)]] for g, h in zip(t[:-1], t[1:])])/p.cv.SIDE, PT, (0, 1., 0))
        box(s*.16 - .012, s*.16 + .012, D + .02, D + .05, 2.62, 2.92, np.array([.45, .42, .35]), 'HeroIron', p.ALL)
    if kind:                                                  # at the back the lower half is glazed from outside in brown frames
        g = -.16; T = np.array([.17, .060, .028]); q = lambda u0, u1, a, b: box(u0, u1, g - .06, g + .02, a, b, T, 'HeroWood', p.ALL)
        for z in (SILL + .04, 2.95, 4.24): q(-w, w, z - .04, z + .06)
        for u in (-w + .04, 0, w - .04): q(u - .04, u + .04, SILL + .1, 4.2)
        for u0, u1 in ((-w + .08, -.04), (.04, w - .08)):
            for a, b in ((SILL + .1, 2.91), (3.01, 4.20)): face('HeroPane', [[[u0, g - .02, a], [u1, g - .02, a], [u1, g - .02, b], [u0, g - .02, b]]], [[[.02, .3], [.15, .3], [.15, .9], [.02, .9]]], np.array([.55, .45, .38]), (0, 1., 0))


def portal(kind):
    """The carved wall between the piers. kind 0: the front with its line of writing; 1: the back, with a square of writing between flowers."""
    Z = 7.22; s0 = 300 + 30*kind; T = LIME*1.03; O = p.arched(0, DOOR, SILL, SPRING, 26); H = p.arched(0, 1.12, SILL - .5, SPRING, 26)
    fs.wall(-A, A, body.LOWZ, 7.86, zs=np.r_[ZS, 7.52], holes=[H], look=p.look, length=(.55, .9), bevel=.008, sink=.014, seed=s0)
    for s in (-1, 1):                                        # frame of six-sided rings
        a, b = sorted((s*1.86, s*2.08)); flat('fret', a, b, 2.34, 6.82, .026, T, True); box(a - .012, a, -.02, .034, 2.32, 6.84, T, sides='uD'); box(b, b + .012, -.02, .034, 2.32, 7.05, T, sides='uD'); box(a, b, -.02, .0255, 2.32, 6.82, T*.9, sides='z')
        column(s*1.60, kind); a, b = sorted((s*1.30, s*1.42)); flat('vine', a, b, 5.36, 6.72, .032, T, True); box(a - .012, a, -.02, .04, 5.3, 6.74, T, sides='uDz'); box(b, b + .012, -.02, .04, 5.3, 6.74, T, sides='uDz')
        a, b = sorted((s*1.344, s*A)); shaped(a - (.0 if s > 0 else -.0), b, [(-.02, 1.), (.13, 1.), (.13, 2.12), (.17, 2.16), (.19, 2.22), (.19, 2.27), (.10, 2.31), (-.02, 2.32)], trim()[0]); a, b = sorted((s*DOOR, s*1.36)); shaped(a, b, [(-.30, 1.), (.05, 1.), (.05, 2.20), (.02, 2.26), (-.30, 2.27)], trim()[0])
        a, b = sorted((s*1.12, s*1.42)); stones(a, b, 2.26, 4.30, .045, s0 + 5 + s, core=None); box(a, b, -.02, .043, 2.26, 4.30, LIME*.6, sides='u')
        a, b = sorted((s*DOOR, s*1.12)); box(a, b, -.20, .0, 2.26, 4.30, T, sides='uD'); flat('vine', a + .035, b - .035, 2.42, 4.24, .010, T, True); [box(x, x + .02, -.02, .022, 2.40, 4.26, T, sides='uDzZ') for x in (a + .012, b - .032)]
        for a, b, d in ((DOOR - .01, 1.124, .03), (1.124, 1.44, .075)):       # the folded heads the rings stand on
            a, b = sorted((s*a, s*b)); box(a, b, -.30, d + .05, 4.58, 4.65, T, sides=p.ALL); n = 5; x = np.linspace(a, b, n + 1); box(a + .01, b - .01, -.30, d, 4.28, 4.60, T*.6, sides='uDz'); [shaped(x[i] + .006, x[i + 1] - .006, [(-.02, 4.29), (d + .012, 4.31), (d + .032, 4.36), (d + .020, 4.44), (d + .044, 4.48), (d + .044, 4.60), (-.02, 4.60)], T*(1 + .04*(i % 2))) for i in range(n)]
    flat('fret', -1.86, 1.86, 6.82, 7.04, .026, T); [flat('fret', *sorted((s*1.86, s*2.08)), 6.82, 7.04, .0262, T) for s in (-1, 1)]; box(-2.092, 2.092, -.02, .036, 7.04, 7.055, T, sides=p.ALL); box(-1.85, 1.85, -.02, .036, 6.805, 6.82, T, sides=p.ALL)
    y = .034; Zt = 6.29, 6.70                                 # writing
    if not kind: p.panel('naskh', [[-1.29, y, Zt[0]], [1.29, y, Zt[0]], [1.29, y, Zt[1]], [-1.29, y, Zt[1]]], T)
    else: p.panel('naskh', [[-.42, y, Zt[0]], [.42, y, Zt[0]], [.42, y, Zt[1]], [-.42, y, Zt[1]]], T, box=(.05, .17, .72, .40)); [flat('wave' if s < 0 else 'wave', *sorted((s*.42, s*1.29)), *Zt, y, T) for s in (-1, 1)]
    box(-1.304, 1.304, -.02, .042, 6.70, 6.73, T, sides=p.ALL); box(-1.304, 1.304, -.02, .042, 6.235, 6.285, T, sides=p.ALL); k = .904; u = np.linspace(0, 1.30, 15); line = np.column_stack([u, SPRING + np.sqrt(1.50**2 - u*u)])
    for f in (False, True): p.outline('door', line, 0, SPRING + .60, .030, T, f, 6.24, k)
    a = np.linspace(0, pi, 33); arc = lambda r: np.stack([r*np.cos(a), SPRING + r*np.sin(a)], 1); E = lambda r, q, t=T: carve.edge(arc(r), q, 0., tone=t, shut=False, soft=.5)
    E(1.42, [(-.01, .02), (-.005, .10), (.03, .125), (.06, .11), (.075, .07), (.09, .035), (.095, -.02)]); ribs(1.12, 1.42, .015, .085, 46, T); E(1.09, [(-.035, .0), (-.03, .035), (.0, .045), (.03, .03), (.035, -.03)]); bow('vine', 0, SPRING, DOOR + .02, 1.06, 0, pi, .010, T, 30, d1=.012); E(DOOR, [(.0, -.06), (.0, .02), (.012, .028), (.03, .02), (.03, .0)])
    b = np.linspace(0, pi, 27); plain('HeroStone', [[[r0*cos(x), -.02, SPRING + r0*sin(x)], [r0*cos(q), -.02, SPRING + r0*sin(q)], [1.14*cos(q), -.02, SPRING + 1.14*sin(q)], [1.14*cos(x), -.02, SPRING + 1.14*sin(x)]] for r0 in (DOOR,) for x, q in zip(b[:-1], b[1:])], T*.55, (0, 1., 0)); carve.edge(O, [(.004, -.56), (.004, -.02)], 0., tone=LIME*.92)
    box(-1.44, 1.44, -.62, .52, .6, SILL, np.array([.60, .52, .40]), 'HeroPave', 'uDZ'); door(kind)


def build():
    for back, (y, t) in enumerate(((sh.Y0 - sh.PORCH + R, 0), (sh.Y1 + sh.PORCH - R, 2))):
        with m.at(0, y, t): piers(back); portal(back)
