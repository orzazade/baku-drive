"""What lies round the house and belongs to it: the paving one storey up with its stone walls, the lawns that climb to it from the avenue, two flights of stairs."""
import numpy as np
import curtain as cw, cladding as cl
from curtain import lay, unit
from mason import quads
import shape as S, shell
from front import STONE

D = S.DECK
# the edge of the upper paving, against the clock from the right front corner: x, y, height
RIM = [(41., -23., D), (54., -23.4, D), (59., -23.5, D), (69., 13., D), (72., 27., D), (75., 34., D), (77., 41., D), (79., 52., D), (80., 60., D), (77.5, 74., D), (74., 84., D), (69., 94., D), (56., 103., D), (39., 106., D), (24., 104.6, D), (0., 105.4, D), (-21., 106.4, D), (-40., 107.4, D), (-62., 108., D), (-72., 102., D), (-78., 92., D), (-81., 78., D),
       (-83., 62., D), (-84.6, 45., D), (-84.6, 30., D), (-84., 10., D), (-84., 0., D), (-84., -20., 6.2), (-84., -43.5, 4.9), (-63., -44.8, 4.9), (-44., -45., 4.9), (-44., -23., 6.2)]
LAWNS = {'front': [(58., -76., 1.5), (82., -78., 2.1), (83., -58., 2.9), (60., -57., 6.2)], 'long': [(59., -23.5, 6.9), (86., -24., 2.5), (88., 12., 3.1), (69., 13., 7.3)], 'middle': [(72., 27., 7.3), (88., 26., 3.3), (89., 31., 3.4), (75., 34., 7.3)], 'step': [(77., 41., 7.3), (89., 41., 3.6), (90., 58., 3.9), (80., 58., 7.3)], 'back': [(80., 60., 7.3), (91., 61., 3.9), (93., 94., 4.4), (74., 84., 7.3)]}
PAVE = np.array([.80, .79, .77])


def fan(p, mat, tone, tile, z=0.):
    """A flat or slightly bent field, seen from above."""
    p = np.array(p, float) + [0, 0, z]; T = cl.ears(p[:, :2])
    for t in T: q = p[list(t)]; n = unit(np.cross(q[1] - q[0], q[2] - q[0])); lay(mat, q, np.tile(n if n[2] > 0 else -n, (3, 1)), [[0, 1, 2]], q[:, :2]/tile, tone)


def stonewall(a, b, foot, out, cap=True, more=0.):
    """A wall of big smooth slabs under the line a to b (x, y, z), with a flat coping, down to `foot`."""
    a, b = np.array(a, float), np.array(b, float); l = np.hypot(*(b - a)[:2]); m = max(1, round(l/2.4)); n = np.append(np.array([(b - a)[1], -(b - a)[0]])/l*out, 0.); Q = []; hi = max(a[2], b[2]); rows = np.arange(hi, foot, -1.15)
    for i in range(m):
        for j, z in enumerate(rows):
            sh = .5 if j % 2 else 0.; s0, s1 = np.clip([(i + sh)/m, (i + 1 + sh)/m], 0, 1); cols = [(s0, s1)] + ([(0, .5/m)] if sh and i == 0 else [])
            for u, v in cols:
                z0 = max(z - 1.15, foot); c = [(u, z0), (v, z0), (v, z), (u, z)]; over = [a[2] + (b[2] - a[2])*x - y for x, y in c]; cut = []          # cut under the slanting top
                for k in range(4):
                    (x0, y0), (x1, y1), h0, h1 = c[k - 1], c[k], over[k - 1], over[k]
                    if (h0 >= 0) != (h1 >= 0): w = h0/(h0 - h1); cut.append((x0 + (x1 - x0)*w, y0 + (y1 - y0)*w))
                    if h1 >= 0: cut.append((x1, y1))
                if len(cut) > 2 and max(y for _, y in cut) > z0 + .03: Q.append(np.array([np.append((a + (b - a)*x)[:2], y) for x, y in cut]) + n*.05)
    shell.clad(Q, [STONE]*len(Q), [n]*len(Q), 'Stone', gap=.012, bevel=.004, thick=.06, tilt=.0004, core=None)
    q = np.array([[a[0], a[1], foot], [b[0], b[1], foot], b, a]); lay('Dark', q, np.tile(n, (4, 1)), quads(1), np.zeros((4, 2)), (.20, .195, .185))
    if cap: up = np.array([0, 0, 1.]); t = unit(b - a); A, B = a - t*.05, b + t*.05; R = [np.stack([p + n*x + up*z for x, z in ((-.42, -.10 - more), (.09 + more, -.10 - more), (.09 + more, .09 + more), (-.42, .09 + more))])[None] for p in (A, B)]; cw._bar('Stone', R[0], R[1], STONE*1.03); [lay('Stone', r[0], np.tile(t*s, (4, 1)), quads(1), np.zeros((4, 2)), STONE) for r, s in ((R[0], -1), (R[1], 1))]


def deck():
    r = np.array(RIM, float); fan(r, 'Pave', PAVE, 4.8); n = len(r)
    for i in range(n - 3): stonewall(r[i], r[i + 1], -3.2, 1., more=.006*(i % 2))
    for i in range(n - 3, n): a, b = r[i], r[(i + 1) % n]; q = np.array([[a[0], a[1], -3.2], [b[0], b[1], -3.2], b, a]); t = (b - a)[:2]/np.hypot(*(b - a)[:2]); m = np.array([t[1], -t[0], 0]); lay('Stone', q, np.tile(m, (4, 1)), quads(1), q[:, [0, 2]]/2.4, STONE*.9)


def lawns():
    for k, p in LAWNS.items():
        p = np.array(p, float); c = p.mean(0); n = len(p); soil = p.copy(); G = []; a = np.linspace(0, 1, 9)
        U, V = np.meshgrid(a, a); g = (p[0]*(1 - U[..., None]) + p[1]*U[..., None])*(1 - V[..., None]) + (p[3]*(1 - U[..., None]) + p[2]*U[..., None])*V[..., None]; g[..., 2] += .35*np.sin(np.pi*U)*np.sin(np.pi*V) - .07; P = g.reshape(-1, 3); N = unit(np.cross(np.gradient(g, axis=1), np.gradient(g, axis=0))).reshape(-1, 3); N = np.where(N[:, 2:] < 0, -N, N); lay('Lawn', P, N, [f for i in range(8) for j in range(8) for o in [i*9 + j] for f in ((o, o + 1, o + 10), (o, o + 10, o + 9))], P[:, :2]/3., (.86, .86, .86))
        for i in range(n): stonewall(p[i], p[(i + 1) % n], -3.2, 1.) if not shared(k, i) else None


def shared(k, i): return (k != 'front') and i == 3          # that side lies against the wall of the paving


def stairs():
    """Two flights from the avenue up to the paving, between the lawns."""
    for (x0, y0), (x1, y1), (x2, y2), (x3, y3), z0 in (((88., 12.4), (88., 25.6), (72., 26.6), (69.2, 13.4), 3.1), ((89., 31.4), (89., 40.6), (77., 40.6), (75.2, 34.4), 3.4)):
        n = int(round((D - z0)/.15)); a, b = np.array([(x0, y0), (x1, y1)], float), np.array([(x3, y3), (x2, y2)], float)
        for i in range(n):
            t0, t1 = .30 + .7*i/n, .30 + .7*(i + 1)/n; z = z0 + (i + 1)*(D - z0)/n; p = [a[0] + (b[0] - a[0])*t0, a[1] + (b[1] - a[1])*t0, a[1] + (b[1] - a[1])*t1, a[0] + (b[0] - a[0])*t1]; m = np.array([[*q, z] for q in p]); fan(m, 'Stone', STONE*.96, 2.4); r = np.array([[*p[0], z - .16], [*p[1], z - .16], [*p[1], z], [*p[0], z]]); lay('Stone', r, np.tile([1., 0, 0], (4, 1)), quads(1), r[:, 1:]/2.4, STONE*.86)
        p = [a[0], a[1], a[1] + (b[1] - a[1])*.3, a[0] + (b[0] - a[0])*.3]; m = np.array([[*q, z0] for q in p]); fan(m, 'Pave', PAVE, 4.8); r = np.array([[*a[0], -3.2], [*a[1], -3.2], [*a[1], z0], [*a[0], z0]]); lay('Stone', r, np.tile([1., 0, 0], (4, 1)), quads(1), r[:, 1:]/2.4, STONE*.9)


def build(): deck(); lawns(); stairs()
