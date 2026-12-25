"""The flat roof as one sees it from the hill: gravel, the long glass vault over the malls inside, machines, walks."""
import numpy as np
import cladding as cl
from curtain import lay
import shape as S
from skin import Face, poly, slab, stone, marks, run, WHITE, BAR, STONE, BLACK, dice, cell

FLOOR = 18.9


def floor():
    p = [(-75.6, -51.), (76.7, -51.), (76.7, -39.), (95.5, -39.), (95.5, 62.3), (-10.7, 62.1), (-55.6, 33.5), (-95.3, 23.4), (-95.3, -41.), (-75.6, -41.)]; T = cl.ears(p); q = np.array(p, float)
    for t in T: w = q[list(t)]; poly(np.column_stack([w, np.full(3, FLOOR)]), 'Pave', (.62, .63, .62), w/4.8, look=(0, 0, 1))
    for a, b, z in (((S.RIGHT - .45, 7.), (S.RIGHT - .45, -38.7), (float(S.parapet(7.)), float(S.parapet(-38.7)))), ((S.LEFT + .62, S.JY + 1.5), (S.LEFT + .62, -8.), (21.3, float(S.parapet(-8.))))): f = Face(a, b); stone(f, FLOOR - .1, z, tone=STONE*.9)
    P = [(60., S.BACK - .45), (-10.5, 61.95), (-55.4, 33.4), (-66., 30.6)]
    for a, b in zip(P[1:], P[:-1]): f = Face(a, b); poly([f.p(0, FLOOR - .1), f.p(f.long, FLOOR - .1), f.p(f.long, 19.9), f.p(0, 19.9)], 'Rib', (.9, .9, .9), np.array([(0, 0), (f.long, 0), (f.long, 1.), (0, 1.)])/2.4, f.out)
    for (x0, y0, x1, y1), h in ((( -75.6, -51.2, 76.7, -50.9), None),): pass


def vault():
    """The glass roof over the long bent hall."""
    n, m = 64, 8; s = np.linspace(-1, 1, n + 1); cx, cy = 62.*s, -6. - 11.*(1 - s**2); t = np.gradient(np.stack([cx, cy], 1), axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; w = np.stack([-t[:, 1], t[:, 0]], 1); half = 9.2*np.sqrt(np.clip(1 - np.abs(s)**5, .12, 1)); a = np.linspace(-1, 1, m + 1)
    P = np.stack([np.column_stack([cx + w[:, 0]*half*k, cy + w[:, 1]*half*k, FLOOR + 1.35 + 2.5*(1 - k*k)*np.sqrt(np.clip(1 - np.abs(s)**5, .0, 1))]) for k in a], 1)
    for i in range(n):
        for j in range(m):
            q = [P[i, j], P[i + 1, j], P[i + 1, j + 1], P[i, j + 1]]; k = cell(20 + int(dice.integers(0, 4)))
            for tri in ((0, 1, 2), (0, 2, 3)): poly([q[x] for x in tri], 'Glass', np.array([.80, .92, 1.])*dice.uniform(.9, 1.), k[list(tri)], (0, 0, 1))
    for j in range(m + 1):
        for i in range(n): cl.beam(P[i, j] + [0, 0, .02], P[i + 1, j] + [0, 0, .02], .09 if 0 < j < m else .3, .12 + .004*(i % 2), WHITE, 'White')
    for i in range(0, n + 1, 2):
        for j in range(m): cl.beam(P[i, j] + [0, 0, .02], P[i, j + 1] + [0, 0, .02], .11 if 0 < i < n else .3, .14, WHITE, 'White')
    edge = np.vstack([P[:, 0], P[::-1, m]])
    for a, b in zip(edge, np.roll(edge, -1, 0)):
        d = b - a
        if np.hypot(*d[:2]) < 1e-6: continue
        q = [(a[0], a[1], FLOOR - .1), (b[0], b[1], FLOOR - .1), b, a]; c = (a + b)/2 - [np.interp((a[0] + b[0])/2, cx, cx), np.interp((a[0] + b[0])/2, cx, cy), 0]; e = np.array([d[1], -d[0], 0]); poly(q, 'White', WHITE*.8, look=e)


def machines():
    """Air handling units, pipes, hatches; low enough to stay hidden from the avenue."""
    r = np.random.default_rng(77); spots = [(x, y) for y in (12., 24., 40.) for x in np.arange(-38., 56., 12.5)]
    for x, y in spots:
        if r.random() < .14 or (x < -6 and y > 34 + (x + 6)*.55): continue
        x, y = x + r.uniform(-1.5, 1.5), y + r.uniform(-1, 1); l, w, h = r.uniform(4., 7.5), r.uniform(2., 2.8), r.uniform(1.7, 2.6); g = r.uniform(.42, .55); z = FLOOR
        cl.box(x - l/2, x + l/2, y - w/2, y + w/2, z + .35, z + .35 + h, (g, g*1.01, g*1.02), 'White', .03)
        for k in (-.4, .4): cl.box(x + l*k - .12, x + l*k + .12, y - w/2 + .04, y + w/2 - .04, z - .05, z + .36, (.15, .15, .15), 'Frame')
        for k in range(int(l//1.9)): from_ = x - l/2 + 1.1 + 1.9*k; fan((from_, y, z + .35 + h), .7)
        for s in (-1, 1): q = y + s*(w/2 + .015); [cl.box(x - l*.38, x + l*.1, min(q, q - s*.03), max(q, q - s*.03), z + .7 + .24*i, z + .82 + .24*i, (.13, .135, .14), 'Frame', .0) for i in range(5)]
    for y in (18., 32.): cl.box(-20. if y > 20 else -44., 57., y - .55, y + .55, FLOOR + .5, FLOOR + 1.35, (.50, .51, .52), 'White', .02); [cl.box(x - .1, x + .1, y - .5, y + .5, FLOOR - .05, FLOOR + .52, (.15, .15, .15), 'Frame', .0) for x in np.arange(-18. if y > 20 else -42., 56., 6.)]
    for x, y in ((-70., -30.), (70., -30.), (-30., -33.), (30., -34.)): cl.box(x - 2.6, x + 2.6, y - 2., y + 2., FLOOR - .1, FLOOR + 2.8, (.40, .41, .42), 'Rib', .02)


def fan(c, r):
    from porch import drum
    drum(c[:2], r, c[2] - .02, c[2] + .28, (.30, .31, .32), 'Frame', 18, (False, False)); drum(c[:2], r*.94, c[2] - .02, c[2] + .20, (.03, .03, .03), 'Dark', 18, (False, True)); drum(c[:2], r*.25, c[2] + .1, c[2] + .27, (.2, .2, .2), 'Frame', 10, (False, True))
    a = np.linspace(0, 2*np.pi, 19); d = np.stack([np.cos(a), np.sin(a)], 1)
    for i in range(18): poly([(*(np.array(c[:2]) + d[k]*q), c[2] + .28) for k, q in ((i, r*.9), (i, r), (i + 1, r), (i + 1, r*.9))], 'Frame', (.3, .31, .32), look=(0, 0, 1)); poly([(*(np.array(c[:2]) + d[k]*r*.9), z) for k, z in ((i, c[2] + .1), (i + 1, c[2] + .1), (i + 1, c[2] + .28), (i, c[2] + .28))], 'Frame', (.2, .2, .2), look=(*-d[i], 0))


def build(): floor(); vault(); machines()
