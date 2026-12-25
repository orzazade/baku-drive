"""The round podium of the SOFAZ Tower: three bands of pale stone, the middle one with a carved chain, glass between them, the deep porch with its bronze door, the landing, two flagpoles."""
import numpy as np
import mason, shape
import curtain as cw, lattice as lt
from curtain import unit, strip, plate, slab
from twist import plates
from tower import lathe, pole, cell
from shape import R, IN, STONE, DECK, PORCH, BAY

CREAM, BRONZE, GOLD, PAVE, LINE = (.63, .56, .43), (.085, .058, .040), (.36, .24, .06), (.40, .385, .35), (.03, .035, .04)
Z = np.array([0, 0, 1.]); N = 100


def drum(r, n=N):
    """A round wall; a counts its panes against the clock, 0 at the back, n/2 in the middle of the front."""
    return lt.Face(lambda a, z: np.stack([-r*np.sin(2*np.pi*np.asarray(a, float)/n), r*np.cos(2*np.pi*np.asarray(a, float)/n), np.asarray(z, float)], -1)*np.array([1, 1, 1.]), lambda P: P*[1, 1, 0], step=.05)


def bands():
    for k, (a, b) in enumerate(STONE):
        rows = round((b - a)/.70); n = 260; f = drum(R, n); z = np.linspace(a, b, rows + 1); lt.panels(f, np.arange(n + 1.), z[:-1], z[1:], 'Stone', CREAM, .012, .035, .0008); q = np.meshgrid(np.arange(n + 1.), [a, b]); P = drum(R - .014, n).at(*q); lt.sheet(P, P*[1, 1, 0], 'Dark', (.10, .09, .07))
        for z, o, w in ((a, -Z, .5), (b, Z, .5)):          # lower and upper edge
            i, h = np.arange(n + 1.), np.full(n + 1, z); A, B = drum(R - (.0006 if o[2] > 0 else .003), n).at(i, h), drum(R - w, n).at(i, h); lt.sheet(np.stack([A, B]), o, 'Stone', np.array(CREAM)*(.95 if o[2] > 0 else .8))
    i = np.arange(0, 261.); A, B = [drum(R - .5, 260).at(i, np.full(261, z)) for z in (DECK, STONE[2][1])]; lt.sheet(np.stack([A, B]), lambda_in(A, B), 'Stone', np.array(CREAM)*.85)
    p = [tuple(q[:2]) for q in A[:-1]][::-1]; p = p if mason.area(p) > 0 else p[::-1]; cw.top(p, DECK, 'Roof', (.42, .40, .36))
    # beds with low green along the edge of the deck
    r = cw.rng
    for a0, a1 in ((8, 17), (33, 42), (58, 67), (83, 92)):
        q = np.arange(a0, a1 + .1, 1.); f = lambda rad, z: drum(rad).at(q, np.full(len(q), z)); lt.sheet(np.stack([f(27.2, DECK + .95), f(25.9, DECK + .95)]), Z, 'Grass', (.05, .075, .03)); lt.sheet(np.stack([f(25.9, DECK - .05), f(25.9, DECK + .95)]), -f(1., 0.)[None].repeat(2, 0), 'Stone', np.array(CREAM)*.8); lt.sheet(np.stack([f(27.2, DECK - .05), f(27.2, DECK + .95)]), f(1., 0.)[None].repeat(2, 0), 'Stone', np.array(CREAM)*.8)
        for e, s in ((q[0], 1), (q[-1], -1)): u, v = drum(25.9).at(e, DECK - .05), drum(27.2).at(e, DECK - .05); t = np.cross(Z, u)*s; plate([u, v, v + Z, u + Z], -np.cross(Z, u*[1, 1, 0])*s, 'Stone', np.array(CREAM)*.8)


def lambda_in(*P): return -np.stack(P)*np.array([1, 1, 0.])


def glass():
    f = drum(IN); A = np.arange(N + 1.)
    for a, b in ((STONE[0][1], STONE[1][0]), (STONE[1][1], STONE[2][0])):
        lt.panes(f, A, a - .05, b + .05, tilt=.0022, cell=lambda i, j, c: 20 + c % 6); lt.uprights(f, A[:-1], a - .25, b + .25, .05, .035, .06, tone=LINE); [lt.ledges(f, A, z, .07, .05, .05, tone=LINE) for z in (a + .035, b - .035)]
    k = np.degrees(np.arcsin(BAY[0]/IN))/360*N; A = np.linspace(50 + k, 150 - k, N - 6); m = 2.95
    for a, b in ((.1, m), (m, STONE[0][0] + .05)): lt.panes(f, A, a, b, tilt=.0022, cell=lambda i, j, c, up=b > m + 1: np.where(up, 26 + c % 3, 29 + c % 3)); lt.uprights(f, A, a, b, .05, .035, .06, tone=LINE)
    [lt.ledges(f, A, z, .07, .05, .05, tone=LINE) for z in (.2, m, STONE[0][0] - .035)]
    i = np.linspace(50 + k, 150 - k, 61); P = [drum(IN + .05).at(i, np.full(61, z)) for z in (-3., .15)]; lt.sheet(np.stack(P), np.stack(P)*[1, 1, 0], 'Stone', np.array(CREAM)*.7); Q = drum(IN - .1).at(i, np.full(61, .15)); lt.sheet(np.stack([P[1], Q]), Z, 'Stone', np.array(CREAM)*.8)


def chain():
    """The carved chain on the middle band: long eight-cornered links, between them a lattice of crossing lines."""
    n = 66; f = drum(R, n); z0, h = 15.35, .50; L = []
    link = [(-.36, 0), (-.27, 1), (.27, 1), (.36, 0), (.27, -1), (-.27, -1), (-.36, 0)]; L += [link, [(q[0]*.90, q[1]*.80) for q in link]]
    for s in (-1, 1): L += [[(.27, s), (.60, -s*.55)], [(.40, s), (.73, -s)], [(.36, 0), (.50, s*.95)], [(.64, 0), (.50, s*.95)]]
    for i in range(n):
        for k, l in enumerate(L):
            u = np.unique(np.concatenate([np.linspace(j, j + 1, max(1, round(abs(b[0] - c[0])/.13)) + 1) for j, (b, c) in enumerate(zip(l[:-1], l[1:]))])); a, z = [np.interp(u, np.arange(len(l)), [q[m] for q in l]) for m in (0, 1)]; a, z = a + i + .5, z0 + h*z; P, M, _ = f.frame(a, z)
            for p, q, m, o in zip(P[:-1], P[1:], M[:-1], M[1:]): t = unit(q - p); g = unit(m + o); s = np.cross(g, t)*.022; plate([p - s + m*(.004 + .0018*k), q - s + o*(.004 + .0018*k), q + s + o*(.004 + .0018*k), p + s + m*(.004 + .0018*k)], g, 'Paint', (.36, .305, .215))


# --- the porch -----------------------------------------------------------------------------------------------------------------------------------------------
def porch():
    w, y, top = PORCH; b, back = BAY; p = lambda x, y, z: np.array([x, y, z]); X, Y = np.array([1., 0, 0]), np.array([0, 1., 0]); leg, high, door = 2.2, 8.9, -27.5; T = CREAM; z0 = STONE[0][0]; edge = -np.sqrt(R*R - b*b)
    plates([p(-w, y, -3.), p(w, y, -3.), p(w, y, .15), p(-w, y, .15)], 1, 1, 'Stone', T, -Y, dark=None, joint=0)
    for s in (-1, 1):
        plates([p(s*leg, y, .15), p(s*w, y, .15), p(s*w, y, high), p(s*leg, y, high)], 1, 11, 'Stone', T, -Y); plates([p(s*w, y, .15), p(s*w, back, .15), p(s*w, back, top), p(s*w, y, top)], 5, 12, 'Stone', T, X*s); plates([p(s*leg, y, .15), p(s*leg, door, .15), p(s*leg, door, high), p(s*leg, y, high)], 3, 11, 'Stone', T, -X*s)
        # the recess: glass in two panes, over a door, and the cheek of stone
        plates([p(s*b, edge, .15), p(s*b, back, .15), p(s*b, back, z0), p(s*b, edge, z0)], 2, 10, 'Stone', T, -X*s); q = [s*w, s*(w + b)/2, s*b]
        for a, c in zip(q[:-1], q[1:]):
            a, c = min(a, c), max(a, c)
            for u, v, t in ((.15, 2.5, 30), (2.75, 4.4, 26), (4.4, z0, 27)): plate([p(a, back, u), p(c, back, u), p(c, back, v), p(a, back, v)], -Y, 'Glass', (.9, .85, .7), uv=cell(t))
        for x in q: strip([p(x, back, .15), p(x, back, z0)], [X]*2, [-Y]*2, ((-.05, .05), (-.02, .09)), tone=LINE)
        for z, h in ((.2, .05), (2.62, .14), (4.4, .035), (z0 - .05, .05)): strip([p(q[0], back, z), p(q[2], back, z)], [Z]*2, [-Y]*2, ((-h, h), (-.02, .075)), tone=LINE)
        strip([p(s*b, edge, .15), p(s*b, edge, z0)], [X]*2, [-Y]*2, ((-.10, .10), (-.40, .03)), tone=LINE); h = z0 - .004; plates([p(s*w, -27.2, h), p(s*b, -27.2, h), p(s*b, back, h), p(s*w, back, h)], 3, 3, 'Stone', np.array(T)*.8, -Z)
    plates([p(-w, y, high), p(w, y, high), p(w, y, top), p(-w, y, top)], 5, 1, 'Stone', T, -Y); plates([p(-w, y, top), p(w, y, top), p(w, back, top), p(-w, back, top)], 5, 4, 'Stone', T, Z)
    m = (y + door)/2; [plates(q, 6, 1, 'Stone', np.array(T)*.75, -Z) for q in ([p(-leg - .1, y, high), p(leg + .1, y, high), p(leg + .1, m, 8.5), p(-leg - .1, m, 8.5)], [p(-leg - .1, m - .04, 8.36), p(leg + .1, m - .04, 8.36), p(leg + .1, door, 7.4), p(-leg - .1, door, 7.4)])]; plate([p(-leg - .1, m - .02, 8.34), p(leg + .1, m - .02, 8.34), p(leg + .1, m - .02, 8.54), p(-leg - .1, m - .02, 8.54)], Y*-1, 'Dark', (.1, .09, .07))
    # the door of bronze: a wide field above, two leaves with four squares each, golden stars in them
    d = door; plate([p(-leg - .2, d, .1), p(leg + .2, d, .1), p(leg + .2, d, 7.6), p(-leg - .2, d, 7.6)], -Y, 'Bronze', np.array(BRONZE)*.6); field = lambda x0, x1, u, v, o: strip([p(x0, d, (u + v)/2), p(x1, d, (u + v)/2)], [Z]*2, [-Y]*2, ((-(v - u)/2, (v - u)/2), (0, o)), 'Bronze', BRONZE); field(-leg + .08, leg - .08, 5.45, 7.32, .05)
    for s in (-1, 1):
        x0, x1 = sorted((s*.03, s*(leg - .08))); field(x0, x1, .2, 5.38, .05); H = np.linspace(.35, 5.28, 5)
        for u, v in zip(H[:-1], H[1:]): x = (x0 + x1)/2; field(x - .78, x + .78, u + .08, v - .08, .085); star(p(x, d - .09, (u + v)/2), .30)
    for x, z in ((-.34, 6.25), (.34, 6.25), (0, 6.72)): star(p(x, d - .055, z), .19)
    # the landing
    slab([(-7.2, -32.3), (7.2, -32.3), (7.2, -27.), (-7.2, -27.)], -3., .10, 'Stone', PAVE); q = [(-6.9, -32.0), (6.9, -32.0), (6.9, back - .2), (-6.9, back - .2)]; slab([(-6.0, -32.0), (6.0, -32.0), (6.0, back - .1), (-6.0, back - .1)], .05, .152, 'Pave', PAVE)


def star(c, r):
    """An eight-pointed star of flat gold, with a ring round it."""
    A = np.arange(17)*np.pi/8; f = lambda a, q: c + np.array([np.cos(a)*q, 0, np.sin(a)*q])
    for a, b, i in zip(A[:-1], A[1:], range(16)): u, v = (r*.72, r*.46) if i % 2 == 0 else (r*.46, r*.72); plate([c - [0, .012, 0], f(a, u) - [0, .004, 0], f(b, v) - [0, .004, 0]], (0, -1, 0), 'Bronze', GOLD); plate([f(a, r*.86), f(b, r*.86), f(b, r), f(a, r)], (0, -1, 0), 'Bronze', GOLD)


def flags():
    """Two poles on the lawn right of the porch: the flag of the country, and the white one of the fund."""
    for k, (x, y) in enumerate(((12.0, -35.6), (15.2, -35.2))):
        pole(x, y, -3., 11.6, .08, .04, (.6, .6, .6)); pole(x, y, -.2, .18, .24, .22, (.45, .45, .45)); S = np.linspace(0, 1, 13); d = unit(np.array([.90, -.43, 0.])); o = np.array([-d[1], d[0], 0]); r = 1.3 + 2*k
        P = lambda s, v: np.array([x, y, 9.6]) + d*(.07 + s*2.5) + o*(.22*s*np.sin(5.5*s + r)) + Z*(1.7*v - .9*s**1.5 + .12*np.sin(4*s + r)*s)
        for a, b in zip(S[:-1], S[1:]):
            for j, t in enumerate(((.03, .22, .06), (.55, .02, .03), (.0, .27, .52)) if k == 0 else ((.62, .62, .60),)*3): q = np.array([P(a, j/3), P(b, j/3), P(b, (j + 1)/3), P(a, (j + 1)/3)]); g = unit(np.cross(q[2] - q[0], q[3] - q[1])); g = g if g@o > 0 else -g; plate(q + g*.006, g, 'Paint', t); plate(q - g*.006, -g, 'Paint', t)


def build(): bands(); glass(); chain(); porch(); flags()


def hull():
    H = mason.hull_prism; w, y, top = PORCH; b, back = BAY; e = -np.sqrt(R*R - b*b); a = np.arcsin(-back/R); full = lambda A: [(R*np.cos(q), R*np.sin(q)) for q in A]
    H(full(np.linspace(-a, np.pi + a, 36)), -3., STONE[2][1])          # the round body behind the recess, a piece on each side of it, and the storeys above it
    for s in (-1, 1): q = np.linspace(np.arccos(b/R), a, 5); H([(s*b, back)] + [(s*R*np.cos(v), -R*np.sin(v)) for v in q], -3., STONE[2][1])
    H([(-b, back), (b, back)] + [(R*np.sin(v), -R*np.cos(v)) for v in np.linspace(np.arcsin(b/R), -np.arcsin(b/R), 5)], STONE[0][0], STONE[2][1])
    for s in (-1, 1): x = sorted((s*2.2, s*w)); H([(x[0], y), (x[1], y), (x[1], back + .1), (x[0], back + .1)], -3., top)
    H([(-2.3, y), (2.3, y), (2.3, back + .1), (-2.3, back + .1)], 8.0, top); H([(-2.3, -27.5), (2.3, -27.5), (2.3, back + .1), (-2.3, back + .1)], -3., top); H([(-7.2, -32.3), (7.2, -32.3), (7.2, -27.), (-7.2, -27.)], -3., .15)
    for x, y in ((12.0, -35.6), (15.2, -35.2)): H([(x - .27, y - .27), (x + .27, y - .27), (x + .27, y + .27), (x - .27, y + .27)], -3., 11.5)
