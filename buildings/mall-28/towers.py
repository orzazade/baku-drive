"""The four corner towers: stone below, a tall field of pale plates with a lit board over every door, a white lantern with a dome and a mast on top."""
import numpy as np
import shape as S
import curtain as cw
import lit
from curtain import unit
from shape import UP, LOW, Side, wall, rim, block, quad, poly
from walls import STONE, PALE, STEEL, tone, tube, frame, glass, show
from flat import grid

WHITE, METAL, PLATE, BOARD = (.70, .70, .685), (.43, .44, .435), (.47, .49, .49), (.42, .47, .52)
LI, OUT = .95, .70                         # how far the lantern stands back, how far the cornices reach out


def face(s, street):
    m = s.L/2; H = [(m - 4.63, m + 4.63, 3.12, 18.60), (m - 4.2, m + 4.2, 0., 2.90)] if street else []; wall(s, 0, s.L, LOW, S.CORNICE0 - .3, 0., H, 'Stone', STONE)
    if not street: return
    # the field of pale plates, the metal frame in it, the lit board
    h = H[0]; r = cw.rng; rim(s, h, 0., -.45, 'Stone', np.array(STONE)*.85); inner = (m - 2.3, m + 2.3, 4.25, 16.45); wall(s, h[0], h[1], h[2], h[3], -.45, [inner], 'Plate', PLATE, size=3.2)
    frame(s, (h[0] + .1, h[1] - .1, h[2] + .1, h[3] - .1), -.45, .10, .08, t=(.42, .44, .46), foot=True); a0, a1, z0, z1 = inner; rim(s, inner, -.45, -.62, 'Frame', STEEL)
    for q in ((a0, a0 + .42, z0, z1), (a1 - .42, a1, z0, z1), (a0 + .42, a1 - .42, z0, z0 + .42), (a0 + .42, a1 - .42, z1 - .42, z1)): block(s, *q, -.55, -.24, 'Frame', np.array(STEEL)*1.1, skip='')
    for q in ((a0 - .10, a0, z0 - .1, z1 + .1), (a1, a1 + .10, z0 - .1, z1 + .1), (a0, a1, z0 - .1, z0), (a0, a1, z1, z1 + .1)): block(s, *q, -.45, -.12, 'Frame', np.array(STEEL)*1.1)
    Z = np.linspace(z0 + .42, z1 - .42, 9); V = lambda z: (z - Z[0])/(Z[-1] - Z[0])
    for p, q in zip(Z[:-1], Z[1:]): show(s, a0 + .42, a1 - .42, p + .006, q - .006, -.50 + r.uniform(-.006, .006), lit.uv(lit.BOARD, 0, 1, V(p), V(q)))
    number(s, m, 10.35, 2.3, -.47)
    for a in (h[0] + .30, h[1] - .30): block(s, a - .05, a + .05, h[2] + .5, h[3] - .3, -.45, -.36, 'Frame', STEEL); show(s, a - .035, a + .035, h[2] + .55, h[3] - .35, -.354, lit.uv(lit.LAMP))          # lines of light down both edges
    poly(s, [(a0 + .4, z0 + .4), (a1 - .4, z0 + .4), (a1 - .4, z1 - .4), (a0 + .4, z1 - .4)], -.53, 'Dark', (.05, .05, .055))
    # doors under a glass canopy on rods
    h = H[1]; rim(s, h, 0., -1.4, 'Stone', np.array(STONE)*.7, skip=(2,)); glass(s, h[0], h[1], .02, 2.25, -1.3, 6, bar=.09, pic=lit.uv(lit.CAFE, 0, 1, .04, .93)); glass(s, h[0], h[1], 2.25, 2.88, -1.3, 6, kind='bare', t=.9); poly(s, [(h[0], LOW), (h[1], LOW), (h[1], .03), (h[0], .03)], -1.3, 'Dark', (.03, .03, .03)); quad([s(h[0], .0, 0), s(h[1], .0, 0), s(h[1], .0, -1.3), s(h[0], .0, -1.3)], UP, 'Roof', (.30, .29, .27))
    c0, c1, D = m - 4.9, m + 4.9, 2.7; block(s, c0, c1, 3.06, 3.10, .0, D, 'Frame', (.16, .23, .21))
    for a in np.linspace(c0 + .3, c1 - .3, 5): block(s, a - .05, a + .05, 2.86, 3.055, .0, D - .1, 'Frame', (.42, .43, .43)); cw.strip([s(a, 3.1, D - .35), s(a, 4.75, -.02)], [s.u]*2, [unit(s.n*1.6 + UP*2.3)]*2, ((-.03, .03), (-.03, .03)), tone=(.55, .56, .56))
    for d in (.9, 1.8, D - .08): block(s, c0, c1, 2.96, 3.055, d - .04, d + .04, 'Frame', (.42, .43, .43), back=True)


def number(s, m, z, high, d):
    """The big 28 of the house: two thin round figures, the foot of the 2 runs up to the 8. z: its middle, high: its height."""
    k = high/2; t = np.linspace(0, 1, 15); arc = lambda x, y, r, a, b, e=1.: [(x + r*np.cos(np.radians(a + (b - a)*q)), y + r*e*np.sin(np.radians(a + (b - a)*q))) for q in t]
    two = arc(-.62, .52, .46, 165, -35) + [(-1.12, -.93), (-.98, -1.), (-.10, -1.), (.10, -.93)]; top, foot = arc(.55, .52, .41, -90, 270), arc(.55, -.45, .55, 90, -270)
    for j, line in enumerate((two, top, foot)):
        p = np.array(line)*k; q = [p[0]]; [q.append(v) for v in p[1:] if np.hypot(*(v - q[-1])) > .03]; p = np.array(q); g = unit(np.gradient(p, axis=0)); P = np.stack([s(m + a, z + b, d + .004*j) for a, b in p]); e = np.stack([-s.u*c[1] + UP*c[0] for c in g]); cw.strip(P, e, np.tile(s.n, (len(P), 1)), ((-.085, .085), (-.02, .075)), mat='Frame', tone=(.030, .045, .10))


def ring(b, d, z): x0, x1, y0, y1 = b; return np.array([(x0 - d, y0 - d, z), (x1 + d, y0 - d, z), (x1 + d, y1 + d, z), (x0 - d, y1 + d, z)])


def band(A, B, mat, t, size=2.4, down=False):
    for i in range(4):
        j = (i + 1) % 4; m = (A[i] + A[j])/2; o = m - (A[0] + A[2])/2; o[2] = 0; o = unit(o); f = o + UP*(-.5 if down else .5); l = np.linalg.norm(A[j] - A[i]); k = np.linalg.norm((B[i] + B[j] - A[i] - A[j])/2); e = unit(A[j] - A[i]); a = [(p - A[i])@e for p in (A[i], A[j], B[j], B[i])]
        quad([A[i], A[j], B[j], B[i]], f, mat, t, uv=np.stack([a, [0, 0, k, k]], 1)/size)


def arch(m, w=2.45, z0=23.42, z1=23.95, top=24.95):
    t = np.linspace(-1, 1, 13); return [(m - w, z0), (m + w, z0)] + [(m + w*-q, z1 + (top - z1)*np.sqrt(max(0., 1 - .92*q*q))) for q in t]


def tower(name, streets):
    b = S.TOWERS[name]; x0, x1, y0, y1 = b; F = {'S': Side((x0, y0), (x1, y0)), 'E': Side((x1, y0), (x1, y1)), 'N': Side((x1, y1), (x0, y1)), 'W': Side((x0, y1), (x0, y0))}
    for k, s in F.items(): face(s, k in streets)
    # cornice, the low skirt of metal over it, the lantern
    band(ring(b, 0, S.CORNICE0 - .3), ring(b, .22, S.CORNICE0 - .3), 'Stone', PALE, down=True); band(ring(b, .22, S.CORNICE0 - .3), ring(b, .22, S.CORNICE0), 'Stone', PALE); band(ring(b, .22, S.CORNICE0), ring(b, OUT, S.CORNICE0 + .06), 'Stone', PALE, down=True); band(ring(b, OUT, S.CORNICE0 + .06), ring(b, OUT, S.CORNICE1), 'Stone', PALE)
    band(ring(b, OUT, S.CORNICE1), ring(b, OUT - .06, S.CORNICE1 + .05), 'Metal', METAL); band(ring(b, OUT - .06, S.CORNICE1 + .05), ring(b, -LI, S.LANTERN), 'Metal', METAL)
    c = (x0 + LI, x1 - LI, y0 + LI, y1 - LI); G = [Side((c[0], c[2]), (c[1], c[2])), Side((c[1], c[2]), (c[1], c[3])), Side((c[1], c[3]), (c[0], c[3])), Side((c[0], c[3]), (c[0], c[2]))]
    for s in G:
        h = arch(s.L/2); wall(s, 0, s.L, S.LANTERN - .1, S.EAVE - .28, 0., [h], 'White', WHITE); mid = np.mean(h, 0)
        for p, q in zip(h, h[1:] + h[:1]): d = unit(mid - (np.array(p) + q)/2); quad([s(*p, 0), s(*q, 0), s(*q, -.25), s(*p, -.25)], s.u*d[0] + UP*d[1], 'White', np.array(WHITE)*.8)
        poly(s, h, -.25, 'Dark', (.09, .09, .088)); [block(s, a - .03, a + .03, 23.42, 24.507 if abs(a - s.L/2) > 1 else 24.857, -.25, -.19, 'Frame', (.17, .18, .19), skip='b') for a in s.L/2 + np.array([-1.5, -.5, .5, 1.5])]
        for z in np.arange(23.52, 24.90, .16): w = 2.38*np.sqrt(max(0., 1 - max(0., (z - 23.95)/1.)**2)); cw.strip([s(s.L/2 - w, z, -.24), s(s.L/2 + w, z, -.24)], [UP]*2, [s.n]*2, ((-.05, .02), (0., .04)), mat='Dark', tone=(.19, .19, .185))
    E = S.EAVE; band(ring(c, 0, E - .28), ring(c, OUT, E - .20), 'White', np.array(WHITE)*.9, down=True); band(ring(c, OUT, E - .20), ring(c, OUT, E - .04), 'White', WHITE); band(ring(c, OUT, E - .04), ring(c, OUT - .05, E), 'Metal', METAL); mid = np.array([(x0 + x1)/2, (y0 + y1)/2]); w = min(x1 - x0, y1 - y0)/2 - LI
    band(ring(c, OUT - .05, E), ring(c, -(w - 2.4), S.DOME0 + .55), 'Metal', METAL)
    R = ring(c, OUT - .05, E); Q = ring(c, -(w - 2.4), S.DOME0 + .55)
    for p, q in zip(R, Q): t = unit(q - p); e = unit(np.cross(t, UP)); cw.strip([p, q], [e]*2, [np.cross(e, t)]*2, ((-.05, .05), (-.05, .06)), mat='Metal', tone=np.array(METAL)*.9)
    # dome with its seams, a little ball, the mast
    n, k = 48, 11; a = np.linspace(0, 2*np.pi, n + 1); e = np.linspace(0, np.pi/2*.985, k); r, h = 3.75, S.DOME1 - S.DOME0; V = np.stack([mid[0] + r*np.cos(e)[:, None]*np.cos(a), mid[1] + r*np.cos(e)[:, None]*np.sin(a), S.DOME0 + h*np.sin(e)[:, None]*np.ones(n + 1)], 2)
    grid('Metal', V, np.stack(np.broadcast_arrays(a/(2*np.pi)*8., (e*r/2.4)[:, None]), 2), np.array(METAL)*1.1, V - np.array([*mid, S.DOME0 - 1]))
    B = np.array([[mid[0] + q*np.cos(t), mid[1] + q*np.sin(t), z] for q, z in ((3.90, S.DOME0 + .02), (3.90, S.DOME0 + .16), (3.72, S.DOME0 + .20)) for t in a]).reshape(3, n + 1, 3); grid('Metal', B, np.stack(np.broadcast_arrays(a*1.6, np.array([0, .05, .1])[:, None]), 2), np.array(METAL)*.9, np.stack(np.broadcast_arrays(np.cos(a), np.sin(a), .3), 1)[None])
    o = np.stack([np.cos(a[:-1:4]), np.sin(a[:-1:4]), a[:-1:4]*0], 1); top = np.array([*mid, S.DOME1 - .06])
    for q0, z0, q1, z1 in ((.30, 0, .30, .10), (.30, .10, .13, .22), (.13, .22, .13, 1.9), (.13, 1.9, .05, 2.0), (.05, 2.0, .035, S.MAST - S.DOME1 + .06)): A, C = top + o*q0 + UP*z0, top + o*q1 + UP*z1; grid('Frame', np.stack([np.vstack([A, A[:1]]), np.vstack([C, C[:1]])]), np.zeros((2, len(o) + 1, 2)), (.50, .51, .51), np.vstack([o, o[:1]]) + UP*.2)


def build():
    [tower(n, w) for n, w in (('SE', 'SE'), ('NE', 'NE'), ('NW', 'N'), ('SW', 'S'))]
