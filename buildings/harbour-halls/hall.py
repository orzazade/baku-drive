"""One of the two halls. Walls in roughcast, pale cast panels with three windows for each bay, a frieze with slots, a stepped gable at both ends, a roof of standing seams."""
import numpy as np
import mason as m, bodies as b, plaster, lites
from lites import rect, rim, flat, window, architrave, ledge, round_it
import shape as S
from shape import W, L

ROUGH, CAST, IRON, PIPE, SHEET, STONE = [np.array(c) for c in ((.290, .270, .238), (.590, .552, .485), (.030, .033, .038), (.050, .055, .062), (.600, .600, .590), (.300, .292, .280))]
b.SIZE.update(Rough=2.4, Cast=3., Roof=3., Granite=2.)
dice = np.random.default_rng(1)
cells = lambda *k: int(dice.choice(k))


def edges(u0, u1, z0, z1, y0, y1, mat, tone, top=True):
    """The narrow sides of a plate that stands before a wall."""
    q = [[(u0, y0, z0), (u0, y1, z0), (u0, y1, z1), (u0, y0, z1)], [(u1, y0, z0), (u1, y1, z0), (u1, y1, z1), (u1, y0, z1)]]; n = [(-1, 0, 0), (1, 0, 0)]
    if top: q.append([(u0, y0, z1), (u1, y0, z1), (u1, y1, z1), (u0, y1, z1)]); n.append((0, 0, 1))
    b.quads(q, n, mat, tone)


def lamp(u0, u1, z, y):
    """A long flood lamp on two feet."""
    b.box(u0, u1, y - .13, y - .02, z + .03, z + .11, 'Alu', (.62, .62, .60)); b.box([u0 + .12, u1 - .16], [u0 + .16, u1 - .12], y - .10, y - .05, z - .01, z + .04, 'Frame', IRON)


SILL = lambda z, p=.15: [(-.03, z - .16), (.04, z - .16), (.05, z - .10), (p - .05, z - .07), (p, z - .06), (p, z - .015), (-.03, z)]
CROWN = lambda z: [(-.07, z), (.04, z), (.06, z + .07), (.13, z + .12), (.17, z + .13), (.17, z + .20), (-.07, z + .225)]
DEEP = .30                                                     # glass behind the wall
RISE = .06                                                     # pale panel before the wall


def frame(u0, u1, z0, z1, tone, foot=None): architrave(u0, u1, z0, z1, [(.10, RISE + .025), (.13, RISE + .05)], 'Cast', tone, foot=foot, back=-RISE + .02)


def bay(c, wide, hole, across, door=None, exit_=False):
    """door: None, 'glass', 'gate' or 'high' (the three kinds of portal). exit_: the upper window has a door to the fire stair."""
    t = CAST*dice.uniform(.965, 1.035); u0, u1, a, e = c - wide/2, c + wide/2, c - hole/2, c + hole/2; blind = lambda: cells(0, 1, 2, 3, 4, 5, 6, 0, 1); k = blind()
    H = [rect(a, e, *S.UP)] + ([rect(a, e, *S.LOW), rect(a, e, *S.MID)] if not door else [rect(a, e, S.PLINTH - .6, 5.55)])
    if exit_: H[0] = [(a, S.UP[0]), (c - .55, S.UP[0]), (c - .55, 6.68), (c + .55, 6.68), (c + .55, S.UP[0]), (e, S.UP[0]), (e, S.UP[1]), (a, S.UP[1])]
    low = S.PLINTH - .05
    if door: outline, H = [(u0, low), (a, low), (a, 5.55), (e, 5.55), (e, low), (u1, low), (u1, S.PANEL), (u0, S.PANEL)], H[:1]
    else: outline = rect(u0, u1, low, S.PANEL)
    drips = [(u0 - .1, u1 + .1, z, s, r) for z, s, r in ((7.6, .20, .9), (4.42, .16, .5), (S.PANEL, .15, .5))]
    plaster.sheet(outline, H, RISE, t, .42, 'Cast', drips=drips, salt=int(dice.integers(99))); edges(u0, u1, low, S.PANEL, -RISE, .03, 'Cast', t, top=False)
    ledge(u0, u1, CROWN(S.PANEL), 'Cast', t, -RISE + .02, .1); [lamp(p, q, S.PANEL + .22, -.02) for p, q in ((u0 + .06, c - .08), (c + .02, u1 - .10))]
    rim(H[0], -RISE + .02, DEEP, 'Cast', t*.97); rim(H[0], -RISE, -RISE + .02, 'Cast', t, skip=(5, 6, 7)) if exit_ else None; frame(a, e, *S.UP, t); ledge(u0 + .02, u1 - .02, SILL(S.UP[0]), 'Cast', t, -RISE, .1) if not exit_ else [ledge(p, q, SILL(S.UP[0]), 'Cast', t, -RISE, .1) for p, q in ((u0 + .02, c - .62), (c + .62, u1 - .02))]
    window(a, e, *S.UP, across, 8, DEEP - .02, k)
    if exit_: b.box(c - .55, c + .55, DEEP - .10, DEEP + .02, 6.68, 8.95, 'Frame', PIPE); flat(rect(c - .43, c + .43, 6.85, 8.83), DEEP - .105, 'Alu', (.33, .38, .39))
    if not door:
        for z0, z1, up in ((*S.LOW, 6), (*S.MID, 2)):
            rim(rect(a, e, z0, z1), -RISE + .02, DEEP, 'Cast', t*.97); frame(a, e, z0, z1, t); ledge(u0 + .02, u1 - .02, SILL(z0), 'Cast', t, -RISE, .1); window(a, e, z0, z1, across, up, DEEP - .02, blind() if z0 > 4 or dice.random() < .6 else cells(8, 9, 10, 11))
        lamp(c - .62, c + .58, 5.93, -RISE); lamp(c - .60, c + .56, .66, -RISE); return
    # a portal: opening from the threshold to the top of the middle window, a heavier frame, its own cornice
    s, hi, p0, p1 = {'glass': (.33, 2.62, 3.52, 4.54), 'high': (.84, 2.62, 2.62, 3.47), 'gate': (.55, 3.70, 3.70, 4.67)}[door]
    rim(rect(a, e, s, 5.55), -RISE + .02, DEEP, 'Cast', t*.97, skip=(0,)); architrave(a, e, s, 5.55, [(.12, RISE + .05), (.15, RISE + .09)], 'Cast', t, foot=S.FOOT, back=-RISE + .02)
    b.box(a - .30, e + .30, -.17, .05, 5.79, 6.02, 'Cast', t); ledge(a - .30, e + .30, [(-.05, 6.02), (.03, 6.02), (.05, 6.08), (.16, 6.14), (.24, 6.15), (.24, 6.23), (-.05, 6.27)], 'Cast', t, -.17, .2); [lamp(p, q, 6.26, -.17) for p, q in ((u0 + .02, c - .10), (c + .02, u1 - .02))]
    b.box(a, e, DEEP - .22, DEEP + .05, p0, p1, 'Cast', t); window(a, e, p1, 5.55, across, 2 if door != 'high' else 5, DEEP - .02, cells(8, 9, 10)); b.box(a - .02, e + .02, -.10, DEEP + .1, S.FOOT, s, 'Granite', STONE)
    if door == 'gate':
        b.box(a, e, DEEP - .06, DEEP + .04, s, p0, 'Frame', (.045, .050, .060)); b.box(c - .012, c + .012, DEEP - .064, DEEP, s, p0, 'Frame', IRON*.5); b.box([c - .16, c + .10], [c - .10, c + .16], DEEP - .13, DEEP - .05, 1.55, 1.85, 'Alu', (.4, .4, .4))
    else:
        U = np.linspace(a, e, across + 1); lo = hi - .09 if door == 'high' else hi; Z = np.concatenate([np.linspace(s, hi, 6), np.linspace(hi, p0, 3)[1:]]) if p0 - hi > .3 else np.linspace(s, hi, 6); w = U[1], U[-2]; k = cells(12, 13, 9)
        out = lambda u, z: not (w[0] < u < w[1] and z < hi); lites.panes(U, Z, DEEP - .02, k, keep=out); flat(rect(a, e, s, p0), DEEP + .02, 'Frame', (.02, .02, .022)); y0, y1 = DEEP - .07, DEEP + .01
        b.box([U[0], U[-1] - .07], [U[0] + .07, U[-1]], y0, y1, s, p0, 'Frame', IRON); b.box(U[1] - .035, U[1] + .035, y0, y1, s, p0, 'Frame', IRON); b.box(U[-2] - .035, U[-2] + .035, y0, y1, s, p0, 'Frame', IRON)
        for q in Z[1:-1]: b.box([U[0], U[-2]], [U[1], U[-1]], y0 + .005, y1 - .005, q - .025, q + .025, 'Frame', IRON) if q < hi - .01 else b.box(U[0], U[-1], y0 + .005, y1 - .005, q - .03, q + .03, 'Frame', IRON)
        if p0 - hi > .3: b.box(U[2:-2] - .025, U[2:-2] + .025, y0, y1, hi, p0, 'Frame', IRON)
        g = (.066, .066, .074); x0, x1 = w[0] + .035, w[1] - .035; b.box([x0, x1 - .13], [x0 + .13, x1], y0 - .02, y1, s + .02, hi - .03, 'Frame', g); b.box(x0 + .13, x1 - .13, y0 - .02, y1, [s + .02, hi - .19], [s + .17, hi - .03], 'Frame', g); lites.panes([x0 + .12, x1 - .12], [s + .16, hi - .18], DEEP - .04, k, tilt=.004)
        b.box(x1 - .10, x1 - .06, y0 - .09, y0 - .05, 1.10 + s - .33, 1.55 + s - .33, 'Alu', (.45, .45, .45)); b.box([x1 - .10]*2, [x1 - .06]*2, y0 - .06, y0 - .01, [1.12 + s - .33, 1.50 + s - .33], [1.15 + s - .33, 1.53 + s - .33], 'Alu', (.45, .45, .45)); b.box(x0 + .25, x0 + .55, y0 - .07, y0 - .015, hi - .17, hi - .11, 'Alu', (.6, .6, .58))
    n = {'glass': 3, 'high': 2, 'gate': 1}[door]                                  # flights of low steps, all three sides
    for i in range(n): d = .55 + .36*i; b.box(c - 1.42 - .34*i, c + 1.42 + .34*i, -d, .0 if i == 0 else -d + .37, S.FOOT, s - .005 - .11*i, 'Granite', STONE*(1 + .04*dice.normal()))
    for i in range(1, n): d = .55 + .36*i; b.box([c - 1.42 - .34*i, c + 1.42 + .34*(i - 1)], [c - 1.42 - .34*(i - 1), c + 1.42 + .34*i], -d + .37, 0., S.FOOT, s - .005 - .11*i, 'Granite', STONE)


def slot(c, w, z0, z1): r = w/2; a = np.linspace(0, np.pi, 5); return [(c + r*np.cos(x), z1 - r + r*np.sin(x)) for x in a] + [(c - r*np.cos(x), z0 + r - r*np.sin(x)) for x in a]
def soft(u0, u1, z0, z1, r=.07): a = np.linspace(0, np.pi/2, 4); return [(x + r*np.cos(p + q), z + r*np.sin(p + q)) for x, z, q in ((u1 - r, z1 - r, 0), (u0 + r, z1 - r, np.pi/2), (u0 + r, z0 + r, np.pi), (u1 - r, z0 + r, 1.5*np.pi)) for p in a]


def frieze(half, n):
    """The band with pairs of slots and sunk panels between them; half: half its length, n: how many groups."""
    t = CAST; z0, z1 = S.FRIEZE; C = np.linspace(-half + .16, half - .16, n); p = C[1] - C[0]; H = []
    for i, c in enumerate(C):
        H += [slot(c - .10, .065, z0 + .37, z1 - .16), slot(c + .10, .065, z0 + .37, z1 - .16)]
        if i < n - 1: H.append(soft(c + .265, c + p - .265, z0 + .37, z1 - .14))
    plaster.sheet(rect(-half - .055, half + .055, z0 + .25, z1 + .02), H, .055, t, .6, 'Cast', drips=[(-half, half, z1, .22, .35)], salt=int(dice.integers(99)))
    for h in H: rim(h, -.055, -.012, 'Cast', t*.9)
    flat(rect(-half - .012, half + .012, z0 + .25, z1 + .02), -.012, 'Cast', t*.96)


def wall(half, bays, portals, wide, hole, across, exit_=None, pipes=()):
    H = [rect(c - wide/2 + .06, c + wide/2 - .06, S.FOOT + .3, S.PANEL - .06) for c in bays]; z = S.FRIEZE[0]
    drips = [(-half, half, z, .20, .8)] + [(c - wide/2 - .22, c - wide/2 + .1, 7.7, .16, .7) for c in bays] + [(c + wide/2 - .1, c + wide/2 + .22, 7.7, .16, .7) for c in bays] + [(p - .3, p + .3, 13.2, .22, 3.) for p in pipes]
    plaster.sheet(rect(-half, half, S.FOOT + .1, z + .03), H, 0., ROUGH, .55, 'Rough', drips=drips, salt=int(dice.integers(99)))
    for i, c in enumerate(bays): bay(c, wide, hole, across, portals.get(i), i == exit_)
    for p in pipes:
        o = [(p + .065*np.cos(a), -.10 + .065*np.sin(a)) for a in np.linspace(0, 2*np.pi, 9)[:-1]]; b.prism(o, S.FOOT, 13.05, 'Frame', PIPE); h = [(p - .17, 13.36), (p + .17, 13.36), (p + .15, 13.16), (p + .07, 13.0), (p - .07, 13.0), (p - .15, 13.16)]; b.upright(h, (0, 0), 0., -.24, .0, 'Frame', PIPE); b.box(p - .09, p + .09, -.18, .0, np.array([2., 5., 8., 11.]), np.array([2.04, 5.04, 8.04, 11.04]), 'Frame', PIPE)
    mids = [(bays[i] + bays[i + 1])/2 for i in range(len(bays) - 1)] + [-half + .45, half - .45]
    for u in mids:
        if min([abs(u - p) for p in pipes] + [9]) < .5: u += .55
        o = [(u + .06*np.cos(a), -.30 + .06*np.sin(a)) for a in np.linspace(0, 2*np.pi, 9)[:-1]]; b.prism(o, .60, .92, 'Alu', (.66, .61, .50), below=True); b.box(u - .03, u + .03, -.26, .0, .70, .76, 'Alu', (.5, .47, .40))
    frieze(half, 17 if half < 15 else 37)


def gable():
    """The stepped wall over one end, seen from both sides."""
    t = ROUGH; q = S.STEPS; z0 = 15.05; body = .06; line = []
    for w, z in q: line += [(w, line[-1][1] if line else z0), (w, z - body)]
    o = line + [(-u, z) for u, z in line[::-1]]; f = 19.03; drips = [(-4.9, 4.9, f, .24, .9), (4.7, 7.2, 17.95, .22, .6), (-7.2, -4.7, 17.95, .22, .6), (7., 9.5, 16.45, .22, .4), (-9.5, -7., 16.45, .22, .4)]
    plaster.sheet(o, (), 0., t, .5, 'Rough', drips=drips, salt=int(dice.integers(99))); plaster.sheet(o, (), -S.THICK, t, .5, 'Rough', back=True, drips=drips, salt=int(dice.integers(99)))
    P = b._round(o); n = len(P); j = (np.arange(n) + 1) % n; e = P[j] - P; k = [i for i in range(n) if P[i][1] > z0 + .01 or P[j[i]][1] > z0 + .01]; N = np.stack([e[:, 1], 0*e[:, 0], -e[:, 0]], 1); N /= np.linalg.norm(N, axis=1)[:, None]; b.quads(np.stack([np.column_stack([P[k][:, 0], np.full(len(k), y), P[k][:, 1]]) for y in (0., S.THICK)] + [np.column_stack([P[j][k][:, 0], np.full(len(k), y), P[j][k][:, 1]]) for y in (S.THICK, 0.)], 1), N[k], 'Rough', t)
    for (w0, z), w1 in zip(q[:2], (q[1][0], q[2][0])):
        prof = [(-.05, z - .34), (.03, z - .34), (.05, z - .24), (.09, z - .20), (.10, z - .12), (.15, z - .08), (.18, z - .07), (.18, z - .015), (-.05, z)]
        for s in (1, -1): a, c = sorted((s*w0, s*w1)); round_it(a, c, 0., S.THICK, prof, 'Cast', CAST); b.box(a + .02, c - .02, .02, S.THICK - .02, z - .08, z - .012, 'Cast', CAST, skip=(0,))
    w, z = q[2]; C = np.linspace(-w + .04, w - .04, 21); H = [rect(c + d - .028, c + d + .028, f + .15, f + .40) for c in C[1:-1] for d in (-.085, 0., .085)]
    for turn in (0, 1):
        with m.at(0, 0 if not turn else S.THICK, 2*turn):
            plaster.sheet(rect(-w - .05, w + .05, f, f + .46), H, .05, CAST, .5, 'Cast'); flat(rect(-w, w, f + .1, f + .42), -.022, 'Cast', CAST*.9); [rim(h, -.05, -.022, 'Cast', CAST*.85) for h in H]; b.box(-w - .07, w + .07, -.07, .0, f - .02, f + .07, 'Cast', CAST)
    b.quads([[(s*(w + .05), -.05, f), (s*(w + .05), S.THICK + .05, f), (s*(w + .05), S.THICK + .05, f + .46), (s*(w + .05), -.05, f + .46)] for s in (1, -1)], [(1, 0, 0), (-1, 0, 0)], 'Cast', CAST)
    round_it(-w, w, 0., S.THICK, [(-.05, f + .43), (.06, f + .43), (.09, f + .50), (.22, f + .56), (.34, f + .59), (.34, f + .64), (.40, f + .65), (.44, f + .69), (.44, z - .015), (-.05, z)], 'Cast', CAST); b.box(-w + .02, w - .02, .02, S.THICK - .02, z - .08, z - .012, 'Cast', CAST, skip=(0,))


def roof():
    e, z = W + .44, 15.24; y = L - S.THICK - .005; t = SHEET
    for s in (1, -1):
        n = np.array([(S.RIDGE - z), 0, e]); n = n/np.linalg.norm(n)*[s, 1, 1]; Y = np.linspace(-y, y, 97); X = np.linspace(0, 1, 9); p = lambda a, r, up=0.: np.array([s*(e*(1 - a) + 0*a), r, z + (S.RIDGE - z)*a]) + n*up
        G = np.array([[p(a, r) for a in X] for r in Y]); T = np.repeat(np.repeat((t*(1 + .012*dice.normal(size=(97, 1, 1)))), 9, 1), 1, 0)*(1 + .015*dice.normal(size=(97, 9, 1))); b.surface(G, 'Roof', T, way=n)
        k = np.arange(-y + .2, y, .42); b.hexa(np.array([[p(0, r - .012, -.01), p(0, r + .012, -.01), p(1, r + .012, -.01), p(1, r - .012, -.01), p(0, r - .012, .045), p(0, r + .012, .045), p(1, r + .012, .045), p(1, r - .012, .045)] for r in k]), 'Roof', t*.97)
        b.quads([[(s*e, -y, z - .07), (s*e, y, z - .07), (s*e, y, z), (s*e, -y, z)]], [(s, 0, 0)], 'Roof', t*.9)
    X = np.linspace(0, 1, 9); o = [(-e, z - .07)] + [(-e*(1 - a), z + (S.RIDGE - z)*a) for a in X] + [(e*a, S.RIDGE - (S.RIDGE - z)*a) for a in X[1:]] + [(e, z - .07)]
    for turn, s in ((0, -1), (2, 1)):
        with m.at(0, s*y, turn): flat(o, 0., 'Roof', t*.8)
    b.bars([(0, -y, S.RIDGE + .02)], [(0, y, S.RIDGE + .02)], .30, .09, 'Roof', t*.85)


def stair():
    """The steel fire stair at the long side towards the city; x along the wall is y of the hall."""
    k = 'Frame'; t = IRON*1.1; y = lambda d: -d; z1, z2 = 6.66, 3.77
    def deck(u0, u1, d0, d1, z): b.box(u0, u1, y(d1), y(d0), z - .05, z, k, t*1.4); b.box(u0, u1, y(d1), y(d1) + .06, z - .22, z - .05, k, t); b.box(u0, u1, y(d0) - .06, y(d0), z - .22, z - .05, k, t); b.box([u0, u1 - .06], [u0 + .06, u1], y(d1) + .06, y(d0) - .06, z - .20, z - .05, k, t)
    def rail(P, step=1.15, w=.04):
        P = np.array(P, float)
        for i, (a, e) in enumerate(zip(P[:-1], P[1:])):
            n = max(1, round(np.linalg.norm(e - a)/step)); q = (a + (e - a)*np.linspace(0, 1, n + 1)[:, None])[1 if i else 0:]; b.bars(q, q + [0, 0, 1.06], w, w, k, t); [b.bars([a + [0, 0, h]], [e + [0, 0, h]], .045 if h > 1 else .022, .045 if h > 1 else .022, k, t) for h in (1.06, .20, .40, .60, .82)]
    def flight(a, e, z0, z1_, d0, d1):
        n = round(abs(z1_ - z0)/.172); U = np.linspace(a, e, n + 1); Z = np.linspace(z0, z1_, n + 1)
        for u, q in zip(U[:-1], Z[1:]): c = u + (e - a)/n/2; b.box(c - .15, c + .15, y(d1) + .03, y(d0) - .03, q - .04, q, k, t*1.4)
        for d in (d0, d1): b.bars([(a, y(d), z0 - .02)], [(e, y(d), z1_ - .02)], .05, .24, k, t); rail([(a, y(d), z0), (e, y(d), z1_)], w=.034)
    deck(-10.6, -6.9, .10, 1.25, z1); rail([(-10.55, -.12, z1), (-10.55, -1.22, z1), (-6.9, -1.22, z1)]); deck(-1.2, 2.2, .10, 2.40, z2); rail([(2.15, -.12, z2), (2.15, -2.37, z2), (-1.2, -2.37, z2)])
    flight(-1.2, -6.9, z2, z1, .15, 1.2); flight(-7.7, -1.2, .06, z2, 1.32, 2.36); rail([(-1.24, -1.255, z2), (-1.24, -1.305, z2)], w=.03)
    b.box(np.array([-10.59, -7.0, -1.19, 2.09]), np.array([-10.49, -6.91, -1.09, 2.19]), np.array([-1.24, -1.24, -2.39, -2.39]), np.array([-1.14, -1.14, -2.29, -2.29]), S.FOOT, np.array([z1, z1, z2, z2]) - .05, k, t); b.bars([(1.6, -.05, 1.9), (1.6, -.05, 1.9)], [(1.6, -2.3, 3.6), (-.2, -2.3, 3.6)], .10, .10, k, t); b.box(-8.2, -7.6, -2.42, -1.26, S.FOOT, .05, 'Granite', STONE)


def build(east):
    """east: the hall with the fire stair."""
    global dice
    dice = np.random.default_rng(63 if east else 65); lites.dice = np.random.default_rng(163 if east else 165); plaster.dice = np.random.default_rng(263 if east else 265)
    n = [2.42, 1.90, 5]; s = [3.55, 2.86, 7]
    with m.at(0, -L, 0): wall(W, S.END, {1: 'glass', 4: 'glass'}, *n); gable()
    with m.at(0, L, 2): wall(W, S.END, {1: 'gate', 4: 'high'}, *n); gable()          # seen from the land the first bay is at +x
    with m.at(W, 0, 1): wall(L, S.SIDE, {}, *s, exit_=2 if east else None, pipes=S.PIPES); stair() if east else None
    with m.at(-W, 0, 3): wall(L, S.SIDE, {}, *s, pipes=S.PIPES)
    d = 5.25 + 1.24; e = 5.25 - 1.24; prof = [(-.05, S.FOOT), (.17, S.FOOT), (.17, .32), (.13, .35), (.12, .39), (.09, .42), (-.05, .42)]
    for P in ([(-d, -L), (-W, -L), (-W, L), (-d, L)], [(d, L), (W, L), (W, -L), (d, -L)], [(e, -L), (-e, -L)], [(-e, L), (e, L)]): b.along([(*p, 0) for p in P], prof, 'Cast', CAST*.97)
    f = S.FRIEZE[0]; round_it(-W, W, -L, L, [(-.05, f), (.10, f), (.10, f + .055), (.08, f + .06), (.08, f + .26), (-.05, f + .26)], 'Cast', CAST)
    round_it(-W, W, -L, L, [(-.03, 14.84), (.09, 14.84), (.12, 14.90), (.22, 14.94), (.36, 14.99), (.42, 15.0), (.42, 15.06), (.48, 15.07), (.54, 15.12), (.54, 15.18), (-.5, 15.21)], 'Cast', CAST); roof()


def hull(east):
    m.hull_box(-W - .1, W + .1, -L - .1, L + .1, S.FOOT, 15.19); e = W + .54; y = L - S.THICK
    for s in (1, -1): m.hull_prism([(0, -y), (s*e, -y), (s*e, y), (0, y)], 14.5, [S.RIDGE, 15.2, 15.2, S.RIDGE])
    for s in (1, -1):
        y0, y1 = sorted((s*(L + .05), s*(L - .55))); w0 = 0
        for w, z in S.STEPS[::-1]: [m.hull_box(*sorted((q*w0, q*w)), y0, y1, 15., z) for q in (1, -1)]; w0 = w
    for s, n, c, h in ((-1, 3, -5.25, .33), (-1, 3, 5.25, .33), (1, 1, 5.25, .55), (1, 2, -5.25, .84)):
        for i in range(n): d = .55 + .36*i; m.hull_box(c - 1.42 - .34*i, c + 1.42 + .34*i, *sorted((s*(L - .1), s*(L + d))), S.FOOT, h - .11*i)
    if east: m.hull_ramp(W + 1.3, W + 2.4, -7.7, -1.2, S.FOOT, .1, 3.77, 'y'); m.hull_box(W, W + 2.4, -1.2, 2.2, 3.1, 3.77); m.hull_box(W, W + 1.25, -10.6, -6.9, 6.0, 6.66)
