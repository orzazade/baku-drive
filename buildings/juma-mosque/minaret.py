"""The minaret of 1437: a round tower that grows thinner, rough blocks below and cut stone above, a band of writing, hanging folds, a balcony of carved and pierced slabs, a drum with a ribbed cap."""
import numpy as np
from math import cos, sin, pi, tau
import mason as m, carve, finestone as fs, shape as sh, parts as p
from parts import OLD, IRON, box, face, plain
Z = np.array([-1.5, 0., 5.4, 15.7, 17.9]); RAD = np.array([3.03, 2.92, 2.52, 1.69, 1.62]); W = 2.2            # u runs W metres for one radian
radius = lambda z: np.interp(z, Z, RAD)


def look(n, u, z, rng):
    """Old stone: yellow-grey and brown, darker and more uneven low down."""
    k = rng.choice(5, n, p=[.42, .20, .18, .14, .06]); T = np.array([[1, 1, 1], [1.09, 1.09, 1.07], [1.02, .96, .87], [.90, .905, .92], [.80, .785, .76]])[k]; s = np.where(z < 9, .045, .035); return OLD*(1 + .10*np.clip((z - 6)/9, 0, 1))[:, None]*T*(1 + rng.normal(0, 1, n)*s)[:, None], rng.normal(0, 1, n)*np.where(z < 9, .006, .002)


class round_:
    """Flat work laid on the tower: u once round is 2 pi W, d out of the wall. r: another radius than that of the shaft."""
    def __init__(s, r=None): s.r = r
    def __enter__(s):
        x, y = sh.MINARET
        def f(P, N):
            a = P[:, 0]/W - pi/2; R = (radius(P[:, 2]) if s.r is None else s.r) + P[:, 1]; c, q = np.cos(a), np.sin(a); return np.column_stack([x + R*c, y + R*q, P[:, 2]]), np.column_stack([N[:, 1]*c - N[:, 0]*q, N[:, 1]*q + N[:, 0]*c, N[:, 2]])
        m.warp = f
    def __exit__(s, *a): m.warp = None


FULL = tau*W


def shaft():
    f = float(sh.land(*sh.MINARET)); A = -.12*W                    # the door looks to the front, a little to the left
    with round_():
        zs = np.r_[-1.5, -.5, np.cumsum(np.r_[.4, m.rng.uniform(.27, .46, 24)])]; zs = np.r_[zs[zs < 8.7], 9.]; D = np.array([[A - .46, f - .2], [A + .46, f - .2], [A + .46, f + 1.75], [A - .46, f + 1.75]])
        fs.wall(-FULL/2, FULL/2, -1.5, 9., zs=zs, holes=[D], look=look, length=(.26, .48), seed=1437, mat='HeroOld', bevel=.010, sink=.030)
        z2 = np.r_[9., 9. + np.cumsum(np.tile([.31, .27, .34], 9))]; z2 = z2[z2 < 14.7]; fs.wall(-FULL/2, FULL/2, 9., 14.86, zs=z2, holes=[np.array([[x - .10, z], [x + .10, z], [x + .10, z + .55], [x - .10, z + .55]]) for x, z in ((1.9, 10.4), (-3.6, 12.6))], look=look, length=(.26, .42), seed=1438, mat='HeroOld', bevel=.005, sink=.021)
        for x, z in ((1.9, 10.4), (-3.6, 12.6)): box(x - .12, x + .12, -.40, -.034, z - .02, z + .57, OLD*.05, 'HeroIron', 'D'); carve.edge([[x - .10, z], [x + .10, z], [x + .10, z + .55], [x - .10, z + .55]], [(-.010, -.048), (-.010, .006), (.03, .006), (.03, -.03)], 0., mat='HeroOld', tone=OLD*.8)
        # the door: a stone frame, a beam, a slab with writing over it, a dark plank leaf
        carve.edge(D, [(-.007, -.42), (-.007, .03), (.10, .035), (.10, -.03)], 0., mat='HeroOld', tone=OLD*1.02); box(A - .72, A + .72, -.02, .06, f + 1.76, f + 2.05, OLD*1.08, 'HeroOld', p.ALL); box(A - .47, A + .47, -.46, -.36, f - .3, f + 1.8, np.array([.055, .035, .024]), 'HeroWood', 'D'); [box(A + x - .008, A + x + .008, -.37, -.352, f - .2, f + 1.75, np.array([.02, .013, .01]), 'HeroWood', 'Du') for x in (-.23, 0., .23)]
        box(A - .37, A + .37, -.02, .045, f + 2.44, f + 2.92, OLD*1.05, 'HeroOld', p.ALL); p.panel('rim', [[A - .33, .047, f + 2.48], [A + .33, .047, f + 2.48], [A + .33, .047, f + 2.88], [A - .33, .047, f + 2.88]], OLD*1.2, box=(.9, .02, 1.5, .32))
        k = 40; a = np.linspace(-FULL/2, FULL/2, k + 1)
        for d, z0, z1, look_ in ((-.042, -1.5, 14.9, 1),): q = np.linspace(z0, z1, 48); u, v = np.meshgrid(a[:-1], q[:-1]); du, dv = a[1] - a[0], q[1] - q[0]; u, v = u.ravel(), v.ravel(); keep = ~((np.abs(u + du/2 - A) < .8) & (v < f + 1.85)) ; u, v = u[keep], v[keep]; plain('HeroOld', np.stack([np.column_stack([u, 0*u + d, v]), np.column_stack([u + du, 0*u + d, v]), np.column_stack([u + du, 0*u + d, v + dv]), np.column_stack([u, 0*u + d, v + dv])], 1), OLD*.62, (0, 1., 0))


def teeth(z, high, d0, d1, n, tone):
    """A row of small pyramids round the tower."""
    u = np.arange(n)*FULL/n; w = FULL/n/2; c = lambda x, d, h: np.column_stack([x, 0*u + d, 0*u + h]); T = c(u + w, d1, z + high*.55); d0 = d0 - .03; q = [c(u, d0, z), c(u + 2*w, d0, z), c(u + 2*w, d0, z + high), c(u, d0, z + high)]; Q = np.concatenate([np.stack([T, q[i], (q[i] + q[(i + 1) % 4])/2, q[(i + 1) % 4]], 1) for i in range(4)]); up = np.repeat([(0, 1, -1.), (1, 1, 0.), (0, 1, 1.), (-1, 1, 0.)], n, 0); plain('HeroOld', Q, np.tile(tone*(1 + m.rng.normal(0, .06, (n, 1))), (4, 1)), up)


def ring(z0, z1, d0, d1, tone, n=48, mat='HeroOld', lips=True):
    """A smooth belt from (d0, z0) to (d1, z1); its lips run back into the wall, a little aslant, so no edge stays open."""
    if lips and z1 - z0 > .005: ring(z0 + .004, z0, d0 - .10, d0, tone, n, mat, False); ring(z1, z1 - .004, d1, d1 - .10, tone, n, mat, False)
    u = np.linspace(0, FULL, n + 1); c = lambda i, d, z: np.column_stack([u[i], 0*u[i] + d, 0*u[i] + z]); i = np.arange(n); Q = np.stack([c(i, d0, z0), c(i + 1, d0, z0), c(i + 1, d1, z1), c(i, d1, z1)], 1); k = np.hypot(z1 - z0, d1 - d0); v = np.array([(z1 - z0)/k, -(d1 - d0)/k]); N = np.tile([0, v[0], v[1]], (n*4, 1)); s = m.rng.random(2)*3; uv = np.stack([np.column_stack([u[i + o]/1.8 + s[0], 0*u[i] + s[1] + h*k/1.8]) for o, h in ((0, 0), (1, 0), (1, 1), (0, 1))], 1); face(mat, Q, uv, tone, (0, v[0], v[1]), N)


def crown():
    """Two bands of teeth with writing between them, three rows of hanging folds, the balcony."""
    T = OLD*1.14
    with round_():
        ring(14.80, 14.90, -.02, .05, T); ring(14.90, 14.94, .05, .05, T); teeth(14.94, .15, .02, .085, 72, T); ring(14.92, 15.12, .02, .02, T*.7); ring(15.09, 15.13, .05, .06, T); u = np.linspace(-FULL/2, FULL/2, 61)
        x0, y0, x1, y1 = p.cv.PANELS['rim']; per = FULL/4; ring(15.12, 15.72, .015, .015, T*.8)
        for i in range(60):
            a, b = u[i], u[i + 1]; g = ((a + FULL/2) % per)/per; h = g + (b - a)/per; face('HeroPanel', [[[a, .022, 15.17], [b, .022, 15.17], [b, .022, 15.55], [a, .022, 15.55]]], np.array([[[x0 + (x1 - x0)*q, y] for q, y in ((g, y0), (h, y0), (h, y1), (g, y1))]])/p.cv.SIDE, T*1.05, (0, 1., 0), np.tile([0, 1., 0], (4, 1)))
        ring(15.55, 15.60, .02, .06, T); teeth(15.60, .15, .03, .10, 72, T); ring(15.74, 15.80, .0, .03, T); ring(15.58, 15.78, .02, .02, T*.7)
    n = 22; w = FULL/n; R0 = float(radius(15.8))
    with round_(R0):                                         # hanging folds: pointed drops with ridges, a hollow under a small arch between two of them
        for t, (z0, z1, d0, d1) in enumerate(((15.78, 16.22, .015, .11), (16.18, 16.62, .10, .22), (16.58, 17.0, .21, .34))):
            ring(z0, z1 + .02, d0 - .012, d0 - .01, T*.55, 44); Q, N, C = [], [], []
            for i in range(n):
                x = (i + .5*(t % 2))*w; h = w*.40; tone = T*(1 + m.rng.normal(0, .06)); zm = z0 + (z1 - z0)*.45; zb = z0 + .02 + (z1 - z0)*.02; e = d1 + .015; f = d0 - .01
                P = dict(tip=[x, f, zb], L=[x - h, f, zm], R=[x + h, f, zm], l=[x - h*.55, e, zm + .04], r=[x + h*.55, e, zm + .04], k=[x, e + .035, zm], lt=[x - h*.72, e, z1], rt=[x + h*.72, e, z1], kt=[x, e + .035, z1], Lt=[x - h*1.12, f, z1], Rt=[x + h*1.12, f, z1])
                for q, up in ((('tip', 'k', 'l', 'L'), (-.7, .7, -.6)), (('tip', 'R', 'r', 'k'), (.7, .7, -.6)), (('l', 'k', 'kt', 'lt'), (-.3, 1, 0)), (('k', 'r', 'rt', 'kt'), (.3, 1, 0)), (('L', 'l', 'lt', 'Lt'), (-1, .4, 0)), (('r', 'R', 'Rt', 'rt'), (1, .4, 0))): Q.append([P[j] for j in q]); N.append(up); C.append(tone)
                y = x + w/2; a = np.linspace(pi, 0, 6); O = [(y + w*.19*np.cos(b), z1 - .20 + .14*np.sin(b)) for b in a]                 # the small shell between
                for (a0, b0), (a1, b1) in zip(O[:-1], O[1:]): Q.append([[a0, f, b0], [a1, f, b1], [a1, e*.9 + f*.1, b1 + .05], [a0, e*.9 + f*.1, b0 + .05]]); N.append((0, .4, -1.)); C.append(tone*.9)
                Q.append([[y - w*.25, e*.9 + f*.1, z1 - .14], [y + w*.25, e*.9 + f*.1, z1 - .14], [y + w*.25, e*.9 + f*.1, z1], [y - w*.25, e*.9 + f*.1, z1]]); N.append((0, 1, 0)); C.append(tone*.97)
            plain('HeroOld', Q, np.array(C), np.array(N, float)); ring(z1 - .012, z1 - .01, d0 - .02, d1 + .055, T*.8, 44); ring(z1 - .01, z1 + .03, d1 + .055, d1 + .055, T, 44); ring(z1 + .03, z1 + .032, d1 + .055, d0 - .02, T, 44)
        teeth(17.03, .15, .345, .43, 76, T); ring(16.98, 17.2, .345, .345, T*.7, 44); ring(17.17, 17.24, .37, .37, T, 44)
        ring(17.0, 17.17, .35, .37, T*.7, 44)
    balcony(R0 + .33)


def balcony(R):
    """Eighteen slabs: most carved, five pierced through; an iron band on top."""
    T = OLD*1.18; n = 18; w = FULL/n; top = 17.93; z0 = 17.20; k = R/W
    with round_(R):
        for i in range(n):
            x = i*w - FULL/2; a, b = x + .010, x + w - .010; col = T*(1 + m.rng.normal(0, .05)); kind = [0, 3, 1, 3, 0, 2, 4, 1, 3, 2, 0, 3, 1, 4, 2, 0, 3, 1][i]
            if kind == 3:                                    # pierced: rows of six-sided holes
                H = []; r = (b - a)/9.2
                for j in range(7):
                    for q in range(4 - j % 2): c = a + (b - a)*((q + .5 + .5*(j % 2))/4); z = z0 + .085 + j*.093; H.append(np.array([[c + r*.92*cos(t), z + r*.62*sin(t)] for t in np.arange(6)*pi/3]))
                carve.plate([[a, z0], [b, z0], [b, top], [a, top]], H, -.10, .0, bevel=0, mat='HeroOld', tone=col, back=True)
            else:
                box(a, b, -.10, .0, z0, top, col, 'HeroOld', p.ALL); name = ['fret', 'plait', 'vine', '', 'wave'][kind]; c = np.linspace(a + .03, b - .03, 2); rows = [(z0 + .05, z0 + .34), (z0 + .37, z0 + .67)] if kind in (0, 1) else [(z0 + .05, z0 + .67)]
                for lo, hi in rows: p.strip(name, np.column_stack([c, 0*c + .0025, 0*c + lo]), np.column_stack([c, 0*c + .0025, 0*c + hi]), c - c[0], col*1.05, (0, 1., 0), .11*i)
        ring(top - .005, top + .02, .02, .02, IRON, 36, 'HeroIron'); ring(top + .02, top + .021, .02, -.12, IRON, 36, 'HeroIron'); ring(top - .006, top - .005, -.12, .02, IRON, 36, 'HeroIron')
        ring(17.225, 17.235, .02, -1.2, OLD*.8, 36)
    x, y = sh.MINARET; r = 1.23
    with round_(r):
        fs.wall(-FULL/2, FULL/2, 17.2, 20.02, zs=np.arange(17.2, 20., .235), holes=[np.array([[-.35*2 - .52, 17.3], [-.35*2 + .52, 17.3], [-.35*2 + .52, 18.95], [-.35*2 - .52, 18.95]])], look=look, length=(.22, .38), seed=1441, mat='HeroOld', bevel=.006, sink=.018); ring(17.2, 20.02, -.035, -.035, OLD*.3, 36); ring(19.98, 20.03, .0, .05, OLD*1.05, 40); ring(20.03, 20.09, .05, .055, OLD*1.05, 40); ring(20.09, 20.10, .055, -.2, OLD, 40)
    n = 14; per = 6; a = np.arange(n*per + 1)*tau/(n*per); t = np.linspace(0, 1, 11)                              # the ribbed cap
    q = [(np.column_stack([x + rr*np.cos(a), y + rr*np.sin(a), 0*a + z]), rr) for z, rr in ((20.08 + 1.24*np.sin(s*pi/2), (r + .03)*np.cos(s*pi/2)**.75*(.86 + .14*np.abs(np.sin(a*n/2))**.6) + .03) for s in t)]
    for (A, ra), (B, rb) in zip(q[:-1], q[1:]):
        c = np.array([x, y, 20.3]); Q = np.stack([A[:-1], A[1:], B[1:], B[:-1]], 1); mid = Q.mean(1) - c; g = np.cross(Q[:, 1] - Q[:, 0], Q[:, 3] - Q[:, 0]); g *= np.sign((g*mid).sum(1))[:, None]; g /= np.maximum(np.linalg.norm(g, axis=1), 1e-9)[:, None]; rib = np.repeat(m.rng.normal(0, .03, (n, 1)), per, 0); p.world('HeroOld', Q, np.stack([np.column_stack([a[:-1]*r, 0*a[1:] + A[0, 2]]), np.column_stack([a[1:]*r, 0*a[1:] + A[0, 2]]), np.column_stack([a[1:]*r, 0*a[1:] + B[0, 2]]), np.column_stack([a[:-1]*r, 0*a[1:] + B[0, 2]])], 1)/1.8, OLD*1.2*(1 + rib), g)
    with m.at(x, y): p.turned(0, 0, [(.13, 21.28), (.10, 21.36), (.05, 21.40), (.10, 21.46), (.12, 21.53), (.07, 21.60), (.03, 21.66), (.01, 21.78)], OLD*1.1, 10)
    with round_(r + .1): [horn(u) for u in (-3.2, 1.0, 4.6)]


def horn(u):
    """A loudspeaker on the drum."""
    P = [[u, .0, 19.2], [u, .18, 19.2]]; p.rod(P[0], P[1], .02, IRON*3, 5); a = np.linspace(0, tau, 11); f = lambda r, d: np.column_stack([u + r*np.cos(a)*W/1.33, 0*a + d, 19.2 + r*np.sin(a)]); A, B = f(.03, .15), f(.13, .42); h = (a[1:] + a[:-1])/2; N = np.column_stack([np.cos(h), 0*h - .3, np.sin(h)]); C = np.array([.50, .50, .48])
    plain('HeroIron', np.stack([A[:-1], A[1:], B[1:], B[:-1]], 1), C, N); plain('HeroIron', np.stack([A[:-1], A[1:], B[1:], B[:-1]], 1), C*.4, -N)


def build(): shaft(); crown()
