"""Gənclik: the stairs, the hall with the turnstiles and its two stone pictures, the passage with the round niches, signs."""
import numpy as np
from math import cos, sin, tau, pi, sqrt
from core import Part, lin, turn, shapes
import stations as st, shallow as sh
from stations import flat
from genclik_print import uv

STONE = ('MarbleGrey', 'f8f4e9')
WARM = ('f3e6c8', 'ead6b0', 'efe8d6', 'dadcd4', 'f4ebd8', 'e0cba4')          # slabs of a warmer or greyer stone among the white ones


# ---- stairs
def rest(p, x0, x1, z): st.lay(p, st.grid(x0, x1, -sh.SIDE, sh.SIDE, .75, .75, 0), z, {}, lambda k: ('Granite', lin('8f908c')*p.r.uniform(.85, 1.15)))


def panels(p):
    """Dark joints that cut the walls of the stairs into slabs."""
    top = sh.UP + sh.HIGH
    for s in (1, -1):
        for i, z in enumerate(np.arange(.62, top - .1, .62)):
            p.box('Paint', (1.0, s*sh.SIDE - .0025, z - .0025), (15.2, s*sh.SIDE + .0025, z + .0025), '77756e', skip='xX' + ('Y' if s > 0 else 'y')); [p.box('Paint', (x - .0025, s*sh.SIDE - .0022, z - .62 + .003), (x + .0025, s*sh.SIDE + .0022, z - .003), '77756e', skip='zZ' + ('Y' if s > 0 else 'y')) for x in np.arange(1.4 + .55*(i % 2), 15., 1.1) if (z > (x - 1)*.36 - .4)]
            for x in np.arange(1.4 + .55*(i % 2), 14., 1.1):
                if p.r.random() < .28 and (x > 1.5 and z - .62 > (x + 1.1 - 1)*.36 + 1.35 or z < (x - 1)*.36 + .5 and z - .62 > (x + 1.1 - 1)*.36): sh.inlay(p, lambda u, v, o: (u, s*(sh.SIDE - o), v), [(x + .004, z - .616), (x + 1.096, z - .616), (x + 1.096, z - .004), (x + .004, z - .004)], (0, -s, 0), 'MarbleGrey', WARM[int(p.r.integers(6))], .0018)


def well():
    p = sh.well('GenclikStairs', 'Stairs from the platform to the hall, two flights of seventeen steps, 6 m wide; a slanting black band and short wooden rails on both walls', dict(wall=('MarbleGrey', 'f3efe2'), end=('Paint', 'f0f0ee'), step='8a8b89', rest=rest, rail='7a3f22', warm=4500), band=1.02); panels(p); return p


# ---- hall
INK, ROSE, OCHRE, PALE, MIST = '5f6c7c', 'b58a74', 'c8a56a', 'f4f1e8', '9fa9b0'


def limb(a, b, wa, wb, n=5):
    """The outline of an arm or leg: thick at a, thinner at b, round ends."""
    a, b = np.array(a, float), np.array(b, float); t = np.arctan2(*(b - a)[::-1]); return [(b[0] + wb*cos(t + q), b[1] + wb*sin(t + q)) for q in np.linspace(-pi/2, pi/2, n)] + [(a[0] + wa*cos(t + q), a[1] + wa*sin(t + q)) for q in np.linspace(pi/2, 3*pi/2, n)]


def arc(c, r0, r1, a0, a1, n=14): q = np.linspace(a0, a1, n); return [(c[0] + r1*cos(t), c[1] + r1*sin(t)) for t in q] + [(c[0] + r0*cos(t), c[1] + r0*sin(t)) for t in q[::-1]]


def art(p, s):
    """Stone pictures of sport and speed, one on each long wall: ours, in the manner of the real ones (flat pieces of coloured stone, no faces)."""
    y = s*sh.HW; look = (0, -s, 0); k = [0]
    for z0, z1 in ((.62, 1.08), (1.08, 1.54), (1.54, 2.0), (2.0, 2.46)):          # warm slabs, more of them in the upper courses
        x = float(p.r.uniform(.3, 1.4))
        while x < sh.STREET[0] - 3:
            w = float(p.r.choice([.6, .9, 1.2, 1.8])); m = .07 if z0 > 1.5 and p.r.random() < .5 else 0.; sh.inlay(p, lambda u, v, o: (u, y - s*o, v), [(x, z0 + .003 + 2*m), (x + w, z0 + .003 + 2*m), (x + w, z1 - .003 - m), (x, z1 - .003 - m)], look, 'MarbleGrey', WARM[int(p.r.integers(6))], .0016); x += w + float(p.r.choice([.02, .6, 1.4, 2.2]))
    def put(O, tint, mat='MarbleGrey'): k[0] += 1; sh.inlay(p, lambda u, v, o: ((3.6 + u) if s > 0 else (11.6 - u), y - s*o, v), O, look, mat, tint, .003 + .0008*k[0])
    if s > 0:          # a runner with a ribbon of light behind, birds before
        for i, (z, t) in enumerate(((1.55, OCHRE), (1.72, ROSE), (1.40, MIST))): put([(.2 + i*.4, z), (3.6, z + .10), (5.0, z - .05), (5.0, z + .08), (3.6, z + .24), (.2 + i*.4, z + .12)], t)
        o = np.array([5.55, 1.55]); f = lambda *q: [tuple(o + np.array(v)) for v in q]
        for a, b, w, v, t in (((0, 0), (.42, -.42), .10, .075, INK), ((.42, -.42), (.18, -.88), .075, .05, INK), ((0, 0), (-.40, -.34), .10, .075, INK), ((-.40, -.34), (-.92, -.26), .075, .045, INK), ((0, 0), (.24, .52), .115, .14, INK), ((.24, .50), (.66, .28), .06, .045, ROSE), ((.66, .28), (.92, .52), .045, .035, ROSE), ((.20, .50), (-.22, .34), .06, .045, ROSE), ((-.22, .34), (-.36, -.02), .045, .035, ROSE)): put(limb(o + a, o + b, w, v), t)
        put(shapes.circle(.105, 14, o[0] + .36, o[1] + .80), INK)
        for x, z, w in ((1.0, 2.25, .55), (1.9, 2.42, .45), (2.7, 2.18, .60), (3.6, 2.38, .42)): put([(x - w, z + .14), (x - w*.45, z + .16), (x, z), (x + w*.45, z + .20), (x + w, z + .10), (x + w*.4, z + .10), (x, z - .10), (x - w*.45, z + .07)], PALE if x < 2 else MIST)
    else:          # a bent figure inside turning rings
        c = np.array([2.3, 1.42]); put(arc(c, .98, 1.12, -.5, 4.2, 26), OCHRE); put(arc(c, 1.22, 1.40, .4, 2.6, 16), MIST); put(arc(c + [1.2, -.1], 1.05, 1.24, -1.0, 1.3, 16), MIST); put(arc(c + [1.9, -.2], 1.0, 1.24, -.95, 1.15, 16), ROSE); put(arc(c + [2.6, -.25], .95, 1.22, -.85, 1.05, 16), MIST)
        for a, b, w, v, t in (((-.55, -1.0), (-.25, -.45), .06, .085, INK), ((-.25, -.45), (.05, .02), .09, .12, INK), ((.60, -1.0), (.42, -.42), .06, .085, INK), ((.42, -.42), (.05, .02), .09, .12, INK), ((.05, .02), (-.18, .50), .13, .13, INK), ((-.18, .50), (.30, .66), .07, .05, ROSE), ((.30, .66), (.62, .30), .05, .04, ROSE), ((-.20, .48), (-.62, .22), .07, .05, ROSE), ((-.62, .22), (-.70, -.28), .05, .04, ROSE)): put(limb(c + a, c + b, w, v), t)
        put(shapes.circle(.115, 14, c[0] - .16, c[1] + .82), INK)


def tone(r, k, y, a, b):
    """Dark granite with rusty bands in the middle, a white strip at the pillars, pale marble in the aisles."""
    if abs(y) < sh.ROW: return ('Granite', lin(('5b6066', '62676d', '565b61', '6a625e')[int(r.integers(4))])*r.uniform(.88, 1.08))
    if b - a < 1: return ('MarbleGrey', lin('f3f1ea')*r.uniform(.88, 1.05))
    return ('MarbleGrey', lin(('d6d8ce', 'cbd2cc', 'dfddd2')[int(r.integers(3))])*r.uniform(.88, 1.0))


def joints(p):
    for x in sh.PILLARS:          # black pillars: pale hair lines in the slabs
        for s in (1, -1):
            h = .3 + .0018; y = s*sh.ROW; q = p.r
            for k in range(4):
                z = [q.uniform(.1, 2.3)]; u = np.linspace(-.29, .29, 6); [z.append(z[-1] + q.uniform(-.02, .11)) for _ in u[1:]]
                with p.at(turn(z=90*k, at=(x, y, 0))): [flat(p, 'Paint', [(u[i], -h, z[i]), (u[i + 1], -h, z[i + 1]), (u[i + 1], -h, z[i + 1] + .004), (u[i], -h, z[i] + .004)], (0, -1, 0), '77756f') for i in range(5) if z[i + 1] < 2.45]
    for s in (1, -1):
        for i, z in enumerate((.62, 1.08, 1.54, 2.0, 2.46)):
            stop = lambda a, b: not (s > 0 and z < sh.STREET[3] and a < sh.STREET[0] < b)
            for a, b in ((0, sh.STREET[0] - sh.STREET[2]/2), (sh.STREET[0] - sh.STREET[2]/2, sh.STREET[0] + sh.STREET[2]/2), (sh.STREET[0] + sh.STREET[2]/2, sh.HL)):
                if stop(a, b): q = sorted((s*sh.HW, s*(sh.HW - .0022))); p.box('Paint', (a, q[0], z - .002), (b, q[1], z + .002), '8f8d86', skip='xX' + ('Y' if s > 0 else 'y'))


def hall():
    p = sh.hall('GenclikHall', 'Hall with the turnstiles, 22 by 17 m: black marble pillars, white and grey walls with two stone pictures of athletes, desk behind glass, way in from the passages at y = 8.5', dict(wall=STONE, pillar=('Granite', '2b2d30'), floor=tone, warm=4300), art=art, street_sign=lambda p, x, y: p.box('Print', (x - .55, y - .04, 2.40), (x + .55, y, 2.62), faces={'y': (uv('open'), None, None)}, skip='Y')); joints(p); return p


# ---- the passage that belongs to this station
def passage():
    """Not laid in station.json: it goes in the place of a Passage of underpass/, 5 m wide."""
    L, W, H, B = 6., 2.5, 2.75, 2.45; p = Part('GenclikPassage', 'Six metres of the passage under the street, 5 m wide, as it looks at this station: sand-brown stone, round niches with a ring of light and a pattern in a frame, white beams, yellow terrazzo with dark waves. Repeats along x', seed=9, limit=9000); p.length = L; r = p.r; R, zc, D = .66, 1.28, .16; sand = 'e2cb9e'
    for s in (1, -1):
        P = lambda x, d, z: (x, s*(W + d), z); look = (0, -s, 0)
        for m, c in enumerate((1.5, 4.5)):
            q = np.linspace(0, tau, 33); x0, x1, z0, z1 = c - 1.5, c + 1.5, .22, H
            def out(t):
                u, v = cos(t), sin(t); k = min(((x1 - c)/u if u > 1e-9 else (x0 - c)/u if u < -1e-9 else 9e9), ((z1 - zc)/v if v > 1e-9 else (z0 - zc)/v if v < -1e-9 else 9e9)); return c + u*k, zc + v*k
            q = np.unique(np.r_[q, [np.arctan2(v - zc, u - c) % tau for u in (x0, x1) for v in (z0, z1)]])
            for a, b in zip(q[:-1], q[1:]):
                if b - a < 1e-6: continue
                A, B_ = (c + R*cos(a), zc + R*sin(a)), (c + R*cos(b), zc + R*sin(b)); flat(p, 'MarbleRose', [P(A[0], 0, A[1]), P(out(a)[0], 0, out(a)[1]), P(out(b)[0], 0, out(b)[1]), P(B_[0], 0, B_[1])], look, sand); n = (-(cos(a) + cos(b)), 0, -(sin(a) + sin(b))); flat(p, 'Paint', [P(A[0], 0, A[1]), P(A[0], D, A[1]), P(B_[0], D, B_[1]), P(B_[0], 0, B_[1])], n, 'dfe1e6', axes=(0, 1))
                I = lambda t, k: (c + k*cos(t), zc + k*sin(t)); lit = -1.4 < ((a + b)/2 + pi) % tau - pi < 1.9; u, v, w, x = I(a, R*.90), I(a, R), I(b, R), I(b, R*.90); p.oriented('Lamp' if lit else 'Paint', [P(u[0], D - .01, u[1]), P(v[0], D - .01, v[1]), P(w[0], D - .01, w[1]), P(x[0], D - .01, x[1])], [look]*4, [(0, 0), (1, 0), (1, 1), (0, 1)], [(0, 1, 2), (0, 2, 3)], 'ffffff' if lit else '8b8d94')
            p.oriented('Paint', [P(c + R*.90*cos(t), D, zc + R*.90*sin(t)) for t in np.linspace(0, tau, 24, endpoint=False)], [look]*24, [(cos(t), sin(t)) for t in np.linspace(0, tau, 24, endpoint=False)], [(0, i, i + 1) for i in range(1, 23)], '8b8d94'); p.light(P(c, .04, zc), (1.1, 1.1), 1500, 5000, look=[0., -float(s), 0.])
            K = turn(z=0 if s > 0 else 180, at=(c, s*(W + D - .002), zc)); 
            with p.at(K@turn(y=4 if m else -3)): w, h = .30, .37; p.box('Metal', (-w - .035, -.05, -h - .035), (w + .035, -.001, h + .035), 'd5d7da', skip='Y'); u = uv(f'round{(m + (s < 0)*2) % 4}'); d = (u[2] - u[0])*(1 - w/h)/2; p.poly('Print', [(-w, -.052, -h), (w, -.052, -h), (w, -.052, h), (-w, -.052, h)], [(u[0] + d, u[1]), (u[2] - d, u[1]), (u[2] - d, u[3]), (u[0] + d, u[3])])
        for x, z, l in ((.25, 1.15, .62), (2.78, .95, .80), (3.22, 1.75, .55), (5.75, 1.05, .70)): O = [(x - .05 - .16*l, z + l/2), (x - .05 + .16*l, z - l/2), (x + .05 + .16*l, z - l/2), (x + .05 - .16*l, z + l/2)]; flat(p, 'Granite', [P(max(0.002, min(L - .002, u)), -.004, v) for u, v in O], look, '5b5d63')
        q = sorted((s*W, s*(W - .02))); p.box('Granite', (0, q[0], -.02), (L, q[1], .22), 'cfc9a6', skip='zxX' + ('Y' if s > 0 else 'y')); p.hits_box((0, s*W, 0), (L, s*(W + .3), H))
    tone = lambda k: ('Granite', lin('d8cf9f')*r.uniform(.95, 1.25)); g = st.grid(0, L, -W, W, .75, .625, 0); g = st.shape(g, [(1.6 + 1.7*cos(t), -W + 1.15*sin(t)) for t in np.linspace(0, pi, 18)], 'blue'); g = st.shape(g, [(4.4 + 1.5*cos(t), W + 1.0*sin(t)) for t in np.linspace(pi, tau, 18)], 'blue'); st.lay(p, g, 0., {'blue': ('Granite', lambda: lin('4a5468')*r.uniform(.85, 1.15))}, tone)
    p.sheet('Paint', lambda a, b: np.stack([a, b, np.full_like(a, H)], -1), *np.meshgrid(np.linspace(0, L, 4), np.linspace(-W, W, 3)), (0, 0, -1, 0), 'efece0')
    for i in range(6): x = .5 + i; p.box('Paint', (x - .14, -W, B), (x + .14, W, H), 'f3efe2', skip='ZyY')
    for x in (0., 1., 2., 3., 4., 5.): p.box('Lamp', (x + .06 if x == 0 else x - .03, -1.2, H - .03), (x + .12 if x == 0 else x + .03, 1.2, H - .001), skip='Z'); p.light((x + .1, 0, H - .05), (.08, 2.2), 2400, 4000)
    p.hits_box((0, -W, -.3), (L, W, 0)); return p


# ---- signs
def screen():
    p = Part('GenclikScreen', 'Screen on two long rods from the ceiling of the platform hall, both sides: next trains, line, this station. z = 0 is its lower edge', seed=6, limit=200); w, h = 1.30, .78
    for s in (0, 180):
        with p.at(turn(z=s)): p.box('Paint', (-w/2 - .03, -.07, -.03), (w/2 + .03, 0, h + .03), 'e4e5e6', skip='Y'); st.picture(p, uv('screen'), -w/2, w/2, 0, h, -.0715); p.light((0, -.12, .4), (1.2, .7), 350, 7000, look=[0., -1., 0.])
    [p.rod('Metal', [(x, 0, h), (x, 0, 2.05)], .014, 8, 'c4c7c9') for x in (-.12, .12)]; return p


def board(name, k, w, h, what):
    p = Part(name, what, seed=7, limit=60); p.box('Paint', (-w/2, -.10, 0), (w/2, .10, h), 'e6e6e4', faces={'y': (uv(k), 'Print', None), 'Y': (uv(k), 'Print', None)}); p.light((0, -.14, h/2), (w*.9, h*.8), 260, 5500, look=[0., -1., 0.]); [p.box('Metal', (x - .012, -.012, h), (x + .012, .012, h + .22), 'b9bbbd', skip='zZ') for x in (-w/3, w/3)]; return p


PIECES = {'GenclikStairs': well, 'GenclikHall': hall, 'GenclikPassage': passage, 'GenclikScreen': screen, 'GenclikTrains': lambda: board('GenclikTrains', 'trains', 1.5, .50, 'Lit board over the stairs: which side for which stations. Hangs from the ceiling, z = 0 is its lower edge'), 'GenclikTrains2': lambda: board('GenclikTrains2', 'trains2', 1.5, .50, 'The same board for the stairs at x = 0, where left and right change places'), 'GenclikExit': lambda: board('GenclikExit', 'exit', 1.7, .57, 'Lit board: way out and what lies outside. Hangs, z = 0 is its lower edge')}
