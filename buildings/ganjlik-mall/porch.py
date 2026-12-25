"""The two corners: walls that meet behind a porch with a terrace on top, a red gate set at an angle, glass beside it."""
import numpy as np
import cladding as cl
from curtain import lay, unit
import shape as S
from skin import Face, stone, glass, marks, run, post, poly, plates, slab, STONE, WARM, BAR, WHITE, BLACK, dice
from walls import GROOVE, LOW, rail, shrub, coping

RED = np.array([.215, .072, .030]); SOFFIT = np.array([.40, .36, .32])


def drum(c, r, z0, z1, tone, mat='White', n=28, caps=(False, False)):
    """A round body; r may be two radii."""
    a = np.linspace(0, 2*np.pi, n + 1); r0, r1 = (r, r) if np.isscalar(r) else r; c = np.array(c, float); d = np.stack([np.cos(a), np.sin(a)], 1); A = np.column_stack([c + d*r0, np.full(n + 1, z0)]); B = np.column_stack([c + d*r1, np.full(n + 1, z1)]); N = unit(np.column_stack([d*(z1 - z0), np.full(n + 1, r0 - r1)])); k = np.arange(n)
    lay(mat, np.vstack([A, B]), np.vstack([N, N]), np.vstack([np.column_stack([k, k + 1, k + n + 2]), np.column_stack([k, k + n + 2, k + n + 1])]), np.vstack([np.column_stack([a*max(r0, r1)/2.4, np.full(n + 1, z/2.4)]) for z in (z0, z1)]), tone)
    for on, R, z, s in ((caps[0], r0, z0, -1), (caps[1], r1, z1, 1)):
        if on: lay(mat, np.vstack([[*c, z], np.column_stack([c + d[:-1]*R, np.full(n, z)])]), np.tile([0, 0, s*1.], (n + 1, 1)), [[0, i + 1, (i + 1) % n + 1] for i in range(n)], np.zeros((n + 1, 2)), tone)


def inset(line, d=.05):
    c = np.mean(line, 0); return [tuple(np.array(q) + np.sign(c - q)*d) for q in line]


def corner(s):
    """s = 1: the right corner, -1: the left one."""
    m = (lambda x, y: (x, y)) if s > 0 else (lambda x, y: (-x + .0, y - 1.7)); F = lambda a, b: Face(m(*a), m(*b)) if s > 0 else Face(m(*b), m(*a)); top = S.KTOP if s > 0 else S.NTOP; T = S.TERRACE
    x0, y1 = (S.KX, S.IY) if s > 0 else (-S.JX, S.JY + 1.7); y0 = S.KY if s > 0 else S.FRONT + 1.7; xe = S.RIGHT if s > 0 else -S.LEFT; thick = 1.9
    def wall(a, b, hole):
        f = F(a, b); L = f.long; h = [(u0, u1, z0, z1) if s > 0 else (L - u1, L - u0, z0, z1) for u0, u1, z0, z1 in hole]; stone(f, LOW, top, holes=h, tone=WARM, groove=GROOVE); [glass(f, marks(q[0], q[1], 1.9), [q[2], q[3]], lambda i, j: 20 + int(dice.integers(0, 4)), -.35) for q in h]; coping(f, 0, L, top); return f
    k = wall((x0, y0), (x0, y1), [(4.2, 17.6 if s > 0 else 16.6, T + .05, 15.4)]); i = wall((x0, y1), (xe, y1), [(.8, 13.6, T + .05, 15.4)])
    if s > 0: f = F((x0 - thick, y0), (x0, y0)); stone(f, LOW, top, tone=WARM, groove=GROOVE); g = Face((x0 - thick, S.GLASS_Y), (x0 - thick, y0)); stone(g, LOW, top, tone=WARM, groove=GROOVE); slab(inset([(x0 - thick, y0), (x0, y0), (x0, y1), (x0 - thick, y1)]), 18.5, top + .03, STONE, 'Stone')
    else: f = Face((S.STONE_L, S.FRONT), (S.STONE_L + 2.6, S.FRONT)); stone(f, S.BLOCK_TOP, top, tone=STONE); e = Face((S.STONE_L + 2.6, S.FRONT), (S.STONE_L + 2.6, S.JY)); stone(e, 18.5, top, tone=STONE); slab(inset([(S.STONE_L, S.FRONT), (S.STONE_L + 2.6, S.FRONT), (S.STONE_L + 2.6, S.JY), (S.STONE_L, S.JY)]), 18.5, top + .03, STONE, 'Stone')
    if s < 0: poly([(-77.4, -62., 12.2), (-77.4, -44.7, 12.2), (-77.4, -44.7, 21.), (-77.4, -62., 21.)], 'Dark', BLACK, look=(1, 0, 0))
    xb = x0 - (thick if s > 0 else 2.6); b = [m(xb, y1), m(xe, y1), m(xe, y1 + 1.9), m(xb, y1 + 1.9)]; slab(inset(b), 18.5, top + .03, STONE, 'Stone'); w = Face(b[2], b[3]) if s > 0 else Face(b[3], b[2]); stone(w, 18.5, top, tone=WARM); coping(w, .6, w.long, top - .006)
    # floor of the terrace over the porch, with its broad edge
    xf, yf = 95.2 if s > 0 else 94., -56.7; D = [(x0 + .02, yf), (xf, yf), (xf, y1 - .02), (x0 + .02, y1 - .02)]; slab([m(*p) for p in D], T - 1.05, T - .04, SOFFIT, 'Frame'); slab([m(p[0] + dx, p[1] + dy) for p, (dx, dy) in zip(D, ((0, .5), (-.5, .5), (-.5, 0), (0, 0)))], T - .1, T + .02, (.8, .74, .68), 'Pave')
    r = F((x0 + .1, yf + .25), (xf - .25, yf + .25)); rail(r, 0, r.long, T + .02); r = F((xf - .25, yf + .25), (xf - .25, y1 - .1)); rail(r, 0, r.long, T + .02)
    for u in np.linspace(1.5, 14.5, 7): p = m(x0 + u, yf + .9); cl.box(p[0] - .8, p[0] + .8, p[1] - .25, p[1] + .25, T, T + .55, (.12, .11, .10), 'Frame'); shrub((p[0], p[1], T + .85), .55)
    for q, z in ((((x0 + .3, -54.5), (x0 + 6.5, -47.), (x0 + .3, -42.)), (17.2, 16.2, 17.6)), (((x0 + 5., -41.), (x0 + 9.5, -49.), (x0 + 13.6, -41.)), (17., 15.9, 17.4))):          # two sails against the sun
        P = np.array([[*m(*a), h] for a, h in zip(q, z)]); n = np.cross(P[1] - P[0], P[2] - P[0]); n = n/np.linalg.norm(n)*np.sign(n[2])
        for d, o in ((.02, 1), (-.02, -1)): poly(P + n*d, 'Pave', (.86, .70, .45), look=n*o)
        for a, b_ in ((0, 1), (1, 2), (2, 0)): cl.beam(P[a], P[b_], .05, .05, (.45, .36, .22), 'Frame')
        cl.beam(P[1] - [0, 0, P[1][2] - T], P[1] + [0, 0, .3], .10, .10, (.3, .3, .3), 'Frame', up=(0, 1, 0))
    # the pillar under the terrace
    c = m(93.05 if s > 0 else 91.7, -54.7); drum(c, .58, LOW, T - 1.04, (.50, .465, .43), 'White'); drum(c, .72, -.02, .16, (.2, .2, .2), 'Frame', caps=(False, True))
    # the gate: a red frame that looks across the corner, and what one sees in it
    A, B = np.array((84.1, -53.1)), np.array((91.5, -45.7)); d = (B - A)/np.linalg.norm(B - A); o = np.array([d[1], -d[0]]); h = T - 1.06; w = np.linalg.norm(B - A); q = lambda u, v: tuple(A + d*u + o*v)
    def bar(u0, u1, v0, v1, z0, z1, t=RED): slab([m(*q(u0, v0)), m(*q(u1, v0)), m(*q(u1, v1)), m(*q(u0, v1))], z0, z1, t, 'Red')
    bar(-.2, 1., -4.2, 0., LOW, h); bar(w - 1., w + .2, -4.2, 0., LOW, h); bar(1., w - 1., -4.2, 0., h - 1.0, h)
    for z in np.arange(.5, h - 1.2, .62):          # slats inside, with lines of light
        for u, e in ((1., 1), (w - 1., -1)): a, b_ = m(*q(u + e*.05, -3.7)), m(*q(u + e*.05, -.35)); cl.beam((*a, z), (*b_, z), .10, .16, RED*.75, 'Red'); cl.beam((*m(*q(u + e*.03, -3.6)), z + .31), (*m(*q(u + e*.03, -.45)), z + .31), .05, .045, (1., .62, .42), 'Lamp')
    f = F(q(1., -3.5), q(w - 1., -3.5)); glass(f, marks(0, f.long, 1.85), [LOW, .02, 3.3, 5.8, 8.1, h - .9], lambda i, j: 24 + int(dice.integers(0, 4)), 0., bar=.09)
    e = m(*q(w/2, -2.6)); drum(e, 2.15, .0, 3.0, (.10, .11, .115), 'Frame', 24); drum(e, 2.45, 3.0, 3.55, (.70, .69, .67), 'White', 32, (True, True))
    for k in range(12): a = 2*np.pi*k/12; p = np.array(e) + 2.19*np.array([np.cos(a), np.sin(a)]); cl.beam((*p, .02), (*p, 3.0), .07, .07, (.42, .43, .43), 'Frame', up=(0, 1, 0))
    # glass left and right of the gate
    for a, b_ in (((x0 + .02, -54.1), q(-.2, -.9)), (q(w + .2, -.9), (91.6, y1 - .02))): f = F(a, b_); glass(f, marks(0, f.long, 1.9), [LOW, .05, 3.4, 6.7, h], lambda i, j: 24 + int(dice.integers(0, 4)) if j else 18, 0., bar=.08, shade=(.85, .95, 1.))
    slab([m(x0 + .05, yf + .6), m(xf - .6, yf + .6), m(xf - .6, y1 - .05), m(x0 + .05, y1 - .05)], LOW, .0, (.62, .60, .57), 'Pave')
    if s < 0: steps(m)


def steps(m):
    """The left corner lies one flight above the street: steps across the corner between low stone walls with hedges."""
    d = np.array([1, 1])/2**.5; o = np.array([1, -1])/2**.5; at = lambda v, u: m(*(d*v + o*u)); up = 105.6; n = 12; rise = -S.STREET/n; V = (21.2, 34.6); c = lambda v, u: at(v, u)
    # v runs along the steps, u outwards
    for k in range(n): slab([c(V[0], up + .34*k - (.0 if k else 3.)), c(V[1], up + .34*k - (0. if k else 3.)), c(V[1], up + .34*(k + 1)), c(V[0], up + .34*(k + 1))], LOW, -rise*k - (.0 if k else .001), (.60, .58, .55), 'Pave')
    for v0, v1 in ((V[0] - 1.6, V[0]), (V[1], V[1] + 1.6)):
        slab([c(v0, up - 5.), c(v1, up - 5.), c(v1, up + 4.4), c(v0, up + 4.4)], LOW, .75, STONE, 'Stone'); slab([c(v0 + .25, up - 4.7), c(v1 - .25, up - 4.7), c(v1 - .25, up + 4.1), c(v0 + .25, up + 4.1)], .7, 1.55, (1., 1., 1.), 'Leaf')
    for v in (V[0] + .5, V[1] - .5, V[0] + 4.2):
        A, B = np.array([*c(v, up + .2), .95]), np.array([*c(v, up + 4.1), .95 + S.STREET]); cl.beam(A, B, .06, .06, (.5, .5, .5), 'Frame'); [cl.beam(A + (B - A)*t - [0, 0, 1.05], A + (B - A)*t, .05, .05, (.5, .5, .5), 'Frame', up=(0, 1, 0)) for t in (0, .5, 1.)]
    slab([m(78.12, -61.5), m(83., -61.5), m(83., -56.2), m(78.12, -56.2)], LOW, .75, STONE, 'Stone'); slab([m(78.3, -61.2), m(82.7, -61.2), m(82.7, -56.5), m(78.3, -56.5)], .7, 1.5, (1., 1., 1.), 'Leaf')


def build(): corner(1); corner(-1)
