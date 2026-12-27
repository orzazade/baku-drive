"""28 May: the hall on the station square with the turnstiles, the four escalators that come up in a pit in its floor, and the signs."""
import numpy as np
from math import cos, sin, tau, pi, sqrt, tan, radians
import escalator as es
from core import Part, lin, turn, shapes
import stations as st
from stations import wall, bow, flat, rail
from may28_print import uv, GREEN, RED, NIGHT
from may28 import STEEL, BLACK

FOUR = dict(SPACE=1.55, LANES=(-1.5, -.5, .5, 1.5), DECK='6f88b8', PANEL='4c5157')
UPPER = dict(FOUR, DECK='c9a94c', PANEL='6d6455', OPEN=True)
GREENSTONE, CREAM, SAND, PALE = '1b4438', 'f4ecdf', 'dcc7a8', 'f4f4f1'


# ---- escalators
def wall_lamps(p, Z, xs, lumen=3000):
    """Lit panels on both sides of the slope."""
    a = .20; y = es.WALL*cos(a) - .02; h = es.SHELF + es.VAULT*sin(a); t = radians(30)
    for x in xs:
        for s in (1, -1):
            K = np.eye(4); u = np.array([cos(t), 0, sin(t)]); n = np.array([0, -s*cos(.25), -sin(.25)]); n = n - u*(n@u); n = n/np.linalg.norm(n); K[:3, 0] = u*(-s); K[:3, 1] = -n; K[:3, 2] = np.cross(K[:3, 0], K[:3, 1]); K[:3, 3] = (x, s*y, float(Z(x)) + h)
            if K[2, 2] < 0: K[:3, 0] *= -1; K[:3, 2] *= -1
            with p.at(K): p.box('Metal', (-.56, -.03, -.20), (.56, .05, .20), 'b9bcc0', skip='Y'); p.box('Lamp', (-.52, -.036, -.16), (.52, -.029, .16), skip='Y'); p.light((0, -.06, 0), (1.0, .3), lumen, 5200, look=(K[:3, :3]@[0, -1, 0]).round(3).tolist(), along=(K[:3, 0]).round(3).tolist())


def foot4():
    with es.other(**FOUR): p = es.foot('EscalatorFoot4', 'EscalatorFoot with four lanes, 1.55 m apart, in the same tunnel'); wall_lamps(p, es.foot_line, (3.9,)); return p
def middle4():
    with es.other(**FOUR): p = es.middle('EscalatorMiddle4', 'EscalatorMiddle with four lanes, lit from the walls'); wall_lamps(p, lambda x: x*tan(es.A30), (es.MIDDLE/2,)); return p
def open4():
    with es.other(**UPPER): return es.middle('EscalatorOpen4', 'The same slope without a vault: it lies in the pit of May28Top')
def head4():
    with es.other(**UPPER): return es.head('EscalatorHead4', 'EscalatorHead with four lanes and without a vault, for a pit in the floor of a hall')


# ---- the hall. x = 0 is the end of the landing, x runs away from the escalators; the pit lies at x < 0
X0, X1, WIDE, H, B = -18.4, 18.4, 13.8, 6.2, 4.6
PIT = -(es.HEAD + 2*es.MIDDLE); PW, PT, PH = es.WALL, .30, 1.05          # its low end, half width, thickness and height of the parapet
shelf = lambda x: (float(es.head_line(max(x + es.HEAD, 0.))) if x > -es.HEAD else (x + es.HEAD)*tan(es.A30)) - es.RISE_HEAD + es.SHELF
R1, R2, ZB = 1.42, 1.84, 3.66          # the arched windows


def face(p, mat, a, b, z0, z1, d=0., t='ffffff', uvk=1.): flat(p, mat, [(a, -d, z0), (b, -d, z0), (b, -d, z1), (a, -d, z1)], (0, -1, 0), t, uvk)


def wall_bay(p, kind, seed, lamp=False):
    """4.6 m of the wall, x from -2.3 to 2.3, looking to -y: foot with doors or windows, green band, striped stone with an arch."""
    r = np.random.default_rng(seed); w = B/2; e = w - .33; ring = lambda q, r_: (r_*cos(q), ZB + r_*sin(q))
    for s in (-1, 1):          # half a pilaster at both ends
        a, b = sorted((s*e, s*w)); d = .22; z = 0.
        for h, t in ((.12, GREENSTONE), (.14, CREAM), (.16, GREENSTONE), (.14, CREAM), (.16, GREENSTONE), (.14, CREAM), (.16, GREENSTONE), (.14, CREAM), (H - 1.16, GREENSTONE)): face(p, 'Granite' if t == GREENSTONE else 'Marble', a, b, z, z + h, d, t); flat(p, 'Granite' if t == GREENSTONE else 'Marble', [(s*e, -d, z), (s*e, 0, z), (s*e, 0, z + h), (s*e, -d, z + h)], (-s, 0, 0), t); z += h
        if lamp: p.box('Metal', (s*(w - .001) - (.12 if s > 0 else 0), -d - .10, 2.95), (s*(w - .001) + (0 if s > 0 else .12), -d, 3.2), 'c5c8ca', skip='Y' + ('X' if s > 0 else 'x'))
    face(p, 'Granite', -e, e, 2.75, 3.30, .03, GREENSTONE); face(p, 'Marble', -e, e, 3.30, 3.42, .034, CREAM); face(p, 'Granite', -e, e, 3.42, ZB, .03, GREENSTONE); flat(p, 'Granite', [(-e, -.03, 2.75), (e, -.03, 2.75), (e, 0, 2.75), (-e, 0, 2.75)], (0, 0, -1), GREENSTONE); flat(p, 'Granite', [(-e, -.03, ZB), (e, -.03, ZB), (e, .16, ZB), (-e, .16, ZB)], (0, 0, 1), GREENSTONE)
    zs = np.arange(ZB, H + .01, .254)
    for i, (a, b) in enumerate(zip(zs[:-1], zs[1:])):          # stone in stripes, round the arch
        t = lin(CREAM if i % 2 else SAND)*r.uniform(.95, 1.05); m = R2 - .03; cut = sorted({a, b, *([ZB + m] if a < ZB + m < b else [])})
        for u, v in zip(cut[:-1], cut[1:]):
            if u >= ZB + m - 1e-6: face(p, 'Marble', -e, e, u, v, 0, t); continue
            g = lambda z: sqrt(max(m*m - (z - ZB)**2, 0)); k = np.linspace(u, v, 3)
            for c, d in zip(k[:-1], k[1:]): [flat(p, 'Marble', [(s*e, 0, c), (s*g(c), 0, c), (s*g(d), 0, d), (s*e, 0, d)], (0, -1, 0), t) for s in (-1, 1)]
    n = 21
    for i in range(n):          # the ring of black and white stones
        q0, q1 = pi*i/n, pi*(i + 1)/n; t, mt = ('24302c', 'Granite') if i % 2 == 0 else ('f1ece2', 'Marble'); P = [ring(q0, R1), ring(q0, R2), ring(q1, R2), ring(q1, R1)]; flat(p, mt, [(x, -.06, z) for x, z in P], (0, -1, 0), t); m = (q0 + q1)/2
        flat(p, mt, [(*(ring(q0, R2)[:1]), -.06, ring(q0, R2)[1]), (ring(q0, R2)[0], 0, ring(q0, R2)[1]), (ring(q1, R2)[0], 0, ring(q1, R2)[1]), (ring(q1, R2)[0], -.06, ring(q1, R2)[1])], (cos(m), 0, sin(m)), t); flat(p, mt, [(ring(q0, R1)[0], -.06, ring(q0, R1)[1]), (ring(q0, R1)[0], .16, ring(q0, R1)[1]), (ring(q1, R1)[0], .16, ring(q1, R1)[1]), (ring(q1, R1)[0], -.06, ring(q1, R1)[1])], (-cos(m), 0, -sin(m)), t)
    [flat(p, 'Granite', [(s*R1, -.06, ZB), (s*R2, -.06, ZB), (s*R2, 0, ZB), (s*R1, 0, ZB)], (0, 0, -1), '24302c') for s in (-1, 1)]
    A = np.linspace(0, pi, n + 1); glass = kind in ('shop', 'door', 'street'); back = [(R1*cos(q), .14, ZB + R1*sin(q)) for q in A]; p.oriented('Granite' if glass else 'Marble', back, [(0, -1, 0)]*len(back), [(q[0]/2, q[2]/2) for q in back], [(0, i, i + 1) for i in range(1, n)], '5d6b78' if glass else 'b7a88f')
    if glass: [p.bar('Metal', (x, .10, ZB), (x, .10, ZB + sqrt(R1*R1 - x*x) - .01), .045, .05, (0, -1, 0), 'e6e8ea') for x in (-.86, -.29, .29, .86)]
    for s in (-1, 1): p.rod('Metal', [(s*.10, -.02, ZB + .08), (s*1.0, .02, ZB + .98)], .012, 6, STEEL)
    with p.at(turn(x=90, at=(0, -.10, ZB + .02))): p.prism('Metal', [(.17*cos(q), .17*sin(q)) for q in np.linspace(0, pi, 10)], -.04, .04, 'z', 'cdd0d2')
    # the foot
    top = 2.75; steel = 'd9dcde'; dark = '3a4654'
    def frame(a, b, z0, z1, cols, rows=(), pane=dark, d=.02):
        face(p, 'Granite', a, b, z0, z1, -.05, pane)
        for x in np.linspace(a, b, cols + 1): x = min(max(x, a + .03), b - .03); p.box('Metal', (x - .03, -d, z0), (x + .03, .05, z1), steel, skip='zZY')
        for z in (z0 + .03, *rows, z1 - .03): p.box('Metal', (a, -d + .004, z - .03), (b, .05, z + .03), steel, skip='xXY')
        for s, x in ((1, a), (-1, b)): flat(p, 'Granite', [(x, 0, z0), (x, .05, z0), (x, .05, z1), (x, 0, z1)], (s, 0, 0), GREENSTONE)
        flat(p, 'Granite', [(a, 0, z1), (b, 0, z1), (b, .05, z1), (a, .05, z1)], (0, 0, -1), GREENSTONE); flat(p, 'Granite', [(a, 0, z0), (b, 0, z0), (b, .05, z0), (a, .05, z0)], (0, 0, 1), GREENSTONE)
    if kind == 'shop': face(p, 'Granite', -e, e, 0, .28, 0, GREENSTONE); frame(-e, e, .28, top, 5, (2.15,))
    elif kind == 'door': frame(-e, e, .0, top, 6, (2.15,)); [p.box('Metal', (x - .02, -.07, .9), (x + .02, -.03, 1.3), 'eef0f0') for x in (-.12, .12)]; [p.box('Print', (x - .10, -.0, 1.5), (x + .10, .045, 1.7), RED) for x in (-.33, .33)]
    elif kind == 'cash':
        z = 0.
        for h, t in ((.25, GREENSTONE), (.26, CREAM), (.26, SAND), (.26, CREAM)): face(p, 'Marble' if t != GREENSTONE else 'Granite', -e, e, z, z + h, 0, t); z += h
        for a, b in ((-e, -1.45), (1.45, e)): face(p, 'Marble', a, b, z, top, 0, CREAM)
        frame(-1.45, 1.45, z, top, 4, (2.25,), 'c98f3a'); [p.box('Paint', (x - .33, -.0, 2.29), (x + .33, .046, top - .07), '2c3fa0', skip='Y') for x in (-1.08, -.36, .36, 1.08)]; [p.box('Paint', (x - .33, .02, z + .07), (x + .33, .046, 2.21), 'e8eaea', skip='Y') for x in (.36,)]; [flat(p, 'Paint', [(x, -.0 + .045, z + .07), (x + .05, .03, z + .07), (x + .05, .03, 2.2), (x, .045, 2.2)], (-.3, -1, 0), 'd8a24a') for x in np.arange(-1.38, -.05, .075)]
        p.box('Granite', (-1.5, -.22, z - .05), (1.5, .0, z), BLACK, skip='Y')
    elif kind == 'plain':
        z = 0.
        for i in range(11): h = top/11; face(p, 'Granite' if i == 0 else 'Marble', -e, e, z, z + h, 0, GREENSTONE if i == 0 else (CREAM if i % 2 else SAND)); z += h
    elif kind == 'street':          # glass on both sides, the doorway in the middle is open, its leaves stand outwards
        for a, b in ((-e, -1.15), (1.15, e)): frame(a, b, 0, top, 1, (2.35,))
        q = .30; p.box('Metal', (-1.15, -.02, 2.35), (1.15, q, 2.42), steel); face(p, 'Granite', -1.15, 1.15, 2.42, top, -.05, dark); p.box('Print', (-.95, -.05, 2.42), (.95, -.02, 2.70), faces={'y': (uv('open'), None, None)}, skip='zZ')
        for s in (-1, 1):
            p.box('Metal', (min(s*1.15, s*1.21), -.02, 0), (max(s*1.15, s*1.21), q, 2.35), steel, skip='z')
            with p.at(turn(z=-s*86, at=(s*1.12, q - .04, 0))):
                L = -s*1.08; a, b = sorted((0, L))
                for x in (a + .035, b - .035): p.box('Metal', (x - .035, -.02, .02), (x + .035, .02, 2.30), 'eef0f0')
                for z in (.09, 2.24): p.box('Metal', (a + .07, -.018, z - .06), (b - .07, .018, z + .06), 'eef0f0', skip='xX')
                p.box('Glass', (a + .07, -.005, .15), (b - .07, .005, 2.18), skip='xXzZ')
    if kind != 'street': p.hits_box((-w, 0, 0), (w, .4, H))
    else: [p.hits_box((a, 0, 0), (b, .4, H)) for a, b in ((-w, -1.15), (1.15, w))]; p.hits_box((-1.15, 0, 2.35), (1.15, .4, H))


def column(p, x, y):
    s = .36; z = 0.
    for i, (h, t) in enumerate(((.14, GREENSTONE), *(((.16, CREAM), (.18, GREENSTONE))*4), (H - .14 - 4*.34, GREENSTONE))): p.box('Granite' if t == GREENSTONE else 'Marble', (x - s, y - s, z), (x + s, y + s, z + h), t, skip='zZ'); z += h
    for u, v in ((1, 0), (-1, 0), (0, 1), (0, -1)): p.box('Metal', (x + u*(s + .07) - .11, y + v*(s + .07) - .11, 2.7), (x + u*(s + .07) + .11, y + v*(s + .07) + .11, 2.95), 'c5c8ca')
    p.hits_box((x - s, y - s, 0), (x + s, y + s, H))


def top():
    p = Part('May28Top', 'Hall on the station square, 36.8 by 27.6 m: the pit of the escalators, green columns, arched windows, ceiling with round lamps; two open doorways at x = 18.4', seed=28, limit=60000); r = p.r
    # four walls. The front wall (x = X1) has the doors to the street
    def side(K, kinds, seed):
        with p.at(K):
            for i, k in enumerate(kinds):
                with p.at(turn(at=(B*(i + .5), 0, 0))): wall_bay(p, k, seed + i)
    side(turn(z=0, at=(X0, WIDE, 0)), ('shop', 'plain', 'cash', 'plain', 'cash', 'door', 'cash', 'plain'), 10); side(turn(z=180, at=(X1, -WIDE, 0)), ('shop', 'door', 'door', 'shop', 'door', 'shop', 'shop', 'shop'), 20)
    side(turn(z=-90, at=(X1, WIDE, 0)), ('shop', 'street', 'shop', 'shop', 'street', 'shop'), 30); side(turn(z=90, at=(X0, -WIDE, 0)), ('shop', 'shop', 'plain', 'plain', 'door', 'shop'), 40)
    for x in (-9.2, 9.2): [column(p, x, s*B) for s in (-1, 1)]
    # floor: pale slabs with green bands along the lines of the columns, the pit left open
    looks = {'band': ('Granite', lambda: lin('1d3a31')*r.uniform(.85, 1.2))}; tone = lambda k: ('Granite', lin(PALE)*r.uniform(1.12, 1.36)); o = PW + PT
    for a, b, c, d in ((X0, PIT - PT, -WIDE, WIDE), (PIT - PT, -es.HEAD, o, WIDE), (PIT - PT, -es.HEAD, -WIDE, -o), (-es.HEAD, 0, PW, WIDE), (-es.HEAD, 0, -WIDE, -PW), (0, X1, -WIDE, WIDE)):
        g = st.grid(a, b, c, d, .92, .92, 0)
        for y in (-9.2, -B, 0, B, 9.2): g = st.stripe(g, (0, y), (1, y), .30, 'band') if c + .2 < y < d - .2 else g
        for x in np.arange(-13.8, X1, B): g = st.stripe(g, (x, 0), (x, 1), .30, 'band') if a + .2 < x < b - .2 else g
        st.lay(p, g, 0., looks, tone); p.hits_box((a, c, -.3), (b, d, 0))
    # the pit
    xs = np.linspace(PIT, -es.HEAD, 4)
    for s in (1, -1):
        for a, b in zip(xs[:-1], xs[1:]): flat(p, 'Granite', [(a, s*PW, shelf(a)), (b, s*PW, shelf(b)), (b, s*PW, PH), (a, s*PW, PH)], (0, -s, 0), GREENSTONE)
        flat(p, 'Granite', [(PIT - PT, s*o, -.02), (-es.HEAD, s*o, -.02), (-es.HEAD, s*o, PH), (PIT - PT, s*o, PH)], (0, s, 0), GREENSTONE); q = sorted((s*(PW - .03), s*(o + .03))); p.box('Granite', (PIT, q[0], PH), (-es.HEAD + .03, q[1], PH + .05), '20302b', skip='x'); flat(p, 'Granite', [(-es.HEAD, s*PW, -.02), (-es.HEAD, s*o, -.02), (-es.HEAD, s*o, PH), (-es.HEAD, s*PW, PH)], (1, 0, 0), GREENSTONE); p.hits_box((PIT - PT, q[0], -4.5), (-es.HEAD, q[1], PH))
        flat(p, 'Metal', [(-es.HEAD, s*PW, -.02), (-2.15, s*PW, -.02), (-2.15, s*PW, es.SHELF), *[(x, s*PW, shelf(x)) for x in (-2.6, -3.0, -3.4, -3.9)], (-es.HEAD, s*PW, shelf(-es.HEAD))], (0, s, 0), '8c8f92'); p.hits_box((-es.HEAD, min(s*PW, s*(PW - .4)), 0), (-2.15, max(s*PW, s*(PW - .4)), .95))
    zc = shelf(PIT); Q = np.linspace(pi, 0, 31); arc = [(PW*cos(q), zc + es.VAULT*sin(q)) for q in Q]
    for (a, za), (b, zb) in zip(arc[:-1], arc[1:]): flat(p, 'Granite', [(PIT, a, za), (PIT, b, zb), (PIT, b, PH), (PIT, a, PH)], (1, 0, 0), GREENSTONE)
    p.box('Granite', (PIT - PT - .03, -o - .03, PH), (PIT, o + .03, PH + .05), '20302b'); flat(p, 'Granite', [(PIT - PT, -o, -.02), (PIT - PT, o, -.02), (PIT - PT, o, PH), (PIT - PT, -o, PH)], (-1, 0, 0), GREENSTONE); p.hits_box((PIT - PT, -o, -1.6), (PIT, o, PH))
    for (a, za), (b, zb) in zip(arc[:-1], arc[1:]): m = np.array([0, (a + b)/2, (za + zb)/2 - zc]); u = lambda y, z, k: (y*(1 + k/PW), zc + (z - zc)*(1 + k/es.VAULT)); flat(p, 'Paint', [(PIT + .02, *u(a, za, 0)), (PIT + .02, *u(b, zb, 0)), (PIT + .02, *u(b, zb, .12)), (PIT + .02, *u(a, za, .12))], (1, 0, 0), 'f1f2f3'); flat(p, 'Paint', [(PIT, a, za), (PIT, b, zb), (PIT + .02, b, zb), (PIT + .02, a, za)], -m, 'f1f2f3', axes=(0, 1)); A, B_ = u(a, za, .12), u(b, zb, .12); flat(p, 'Paint', [(PIT, *A), (PIT, *B_), (PIT + .02, *B_), (PIT + .02, *A)], m, 'f1f2f3', axes=(0, 1))
    # ceiling: white panels with rows of grey ones, beams, lamps with a ring
    g = st.grid(X0, X1, -WIDE, WIDE, 1.15, 1.15, 0); k = lambda q: q[0].mean(0); st.lay(p, [(q, 'grey' if (int((c[0] - X0)//1.15) % 4 == 1 and int((c[1] + WIDE)//1.15) % 3 != 0) or int((c[1] + WIDE)//1.15) % 6 == 4 and int((c[0] - X0)//1.15) % 4 != 3 else 'white', s) for q, _, s in g for c in (q.mean(0),)], H, {'grey': ('Paint', lambda: lin('8e8f92')*r.uniform(.95, 1.05)), 'white': ('Paint', lambda: lin('eeeceb')*r.uniform(.96, 1.02))}, None, -1)
    for x in np.arange(X0 + .575, X1, .575*2): p.box('Paint', (x - .575 - .008, -WIDE, H - .006), (x - .575 + .008, WIDE, H), 'b4b4b4', skip='ZyY') if x - .575 > X0 + .1 else None
    for y in np.arange(-WIDE + 1.15, WIDE - .1, 1.15): p.box('Paint', (X0, y - .008, H - .0052), (X1, y + .008, H), 'b4b4b4', skip='ZxX')
    for s in (1, -1): p.box('Paint', (X0, s*B - .42, H - .75), (X1, s*B + .42, H), 'f3f3f3', skip='ZxX')
    for x in (-9.2, 9.2): [p.box('Paint', (x - .40, a, H - .70), (x + .40, b, H), 'f3f3f3', skip='ZyY') for a, b in ((-WIDE, -B - .42), (-B + .42, B - .42), (B + .42, WIDE))]
    for i, x in enumerate(np.arange(X0 + 1.725, X1, 3.45)):
        for j, y in enumerate((-12.075, -9.2, -6.9, -2.3, 2.3, 6.9, 9.2, 12.075)):
            if abs(abs(x) - 9.2) < .7: continue
            with p.at(turn(at=(x, y, H))): p.lathe('Paint', [(.21, -.045), (.30, -.075), (.36, -.05), (.37, -.0)], 20, 'fafafa')
            c = np.arange(20)/20*tau; p.oriented('Lamp', [(x + .21*cos(t), y + .21*sin(t), H - .045) for t in c], [(0, 0, -1)]*20, [(cos(t), sin(t)) for t in c], [(0, q, q + 1) for q in range(1, 19)], 'ffffff')
            if j in (0, 2, 3, 4, 5, 7): p.light((x, y, H - .10), (.6, .6), 13500, 4800)
    p.more['parapet'] = [round(PIT, 3), PW, PH]; return p


# ---- signs. A front looks to -y, y = 0 is the wall
def sign(name, k, w, h, what, limit=60):
    p = Part(name, what, seed=5, limit=limit); d = .03; p.box('Paint', (-w/2, -d, 0), (w/2, 0, h), 'dfe1e3', faces={'y': (uv(k), 'Print', None)}); return p


def screen(name='May28Screen'):
    p = Part(name, 'Screen on an arm from the wall of the hall: next trains, the lines and this station; the arm goes to +x. z = 0 is its lower edge', seed=6, limit=200); w, h = 1.36, .80; p.box('Paint', (-w/2 - .03, -.05, -.03), (w/2 + .03, .05, h + .03), '15181c', .008); st.picture(p, uv('screen'), -w/2, w/2, 0, h, -.0515)
    for z in (.30, .55): p.rod('Metal', [(w/2 + .02, .0, z), (w/2 + .42, .0, z + .16)], .018, 8, STEEL)
    p.light((0, -.10, .4), (1.3, .7), 350, 7000, look=[0., -1., 0.]); return p


def rules(): 
    p = Part('May28Rules', 'Two screens back to back on steel rods, with the rules of the metro', seed=7, limit=200); w, h = 1.30, 1.02
    for s in (0, 180):
        with p.at(turn(z=s)): p.box('Paint', (-w/2 - .03, -.10, -.03), (w/2 + .03, -.03, h + .03), '15181c'); st.picture(p, uv('rules'), -w/2, w/2, 0, h, -.1015); p.light((0, -.15, .5), (1.2, .9), 300, 6500, look=[0., -1., 0.])
    for x in (-.3, .3): p.rod('Metal', [(x, 0, -.0), (x, 0, 2.2)], .02, 8, STEEL)
    return p


def name_():
    p = Part('May28Name', 'The name on the wall behind the track, 2.1 m of thin grey letters', seed=8, limit=6000); p.writing('28 MAY', (0, 0, 0), .30, 'Metal', 'b9babd', .03, wide=2.1); return p


def lines():
    """The two lines that meet here, stuck on the wall: 6.6 m wide."""
    p = Part('May28Lines', 'Map of the two lines on the wall behind the track, 6.6 m wide: green and red bands that meet at a blue pin', seed=9, limit=1200); w = .15; d = .004
    def strap(k, x, z, L): u = uv(k); p.poly('Print', [(x, -d, z - w/2), (x + L, -d, z - w/2), (x + L, -d, z + w/2), (x, -d, z + w/2)], [(u[0], u[1]), (u[2], u[1]), (u[2], u[3]), (u[0], u[3])])
    def curve(P, col, y=-d + .0006):
        P = np.asarray(P, float); t = np.gradient(P, axis=0); t = t/np.linalg.norm(t, axis=1)[:, None]; n = np.stack([-t[:, 1], t[:, 0]], 1)*w/2
        for i in range(len(P) - 1): flat(p, 'Paint', [(q[0], y, q[1]) for q in (P[i] - n[i], P[i + 1] - n[i + 1], P[i + 1] + n[i + 1], P[i] + n[i])], (0, -1, 0), col)
    s = lambda a, b, n=14: [(a[0] + (b[0] - a[0])*t, a[1] + (b[1] - a[1])*(3*t*t - 2*t**3)) for t in np.linspace(0, 1, n)]; L = w*2040/50; strap('green', -3.6, .60, L*.72); x = -3.6 + L*.72; curve(s((x - .002, .60), (x + 1.35, .075)) + [(x + 2.35, .075)], GREEN)
    strap('red', x - 1.7, -.42, 1.9); curve(s((x + .198, -.42), (x + 1.35, -.080)) + [(x + 2.35, -.080)], RED, -d + .0003); strap('black', -2.9, .22, 1.1); curve(s((-1.802, .22), (-1.35, .55), 9), NIGHT, -d + .001)
    c = shapes.circle(.115, 18, x + 1.5, .16); p.oriented('Paint', [(a, -d - .002, b) for a, b in c], [(0, -1, 0)]*18, c, [(0, i, i + 1) for i in range(1, 17)], '1f56a6'); c = shapes.circle(.055, 14, x + 1.5, .165); p.oriented('Paint', [(a, -d - .004, b) for a, b in c], [(0, -1, 0)]*14, c, [(0, i, i + 1) for i in range(1, 13)], 'f6f6f2'); flat(p, 'Paint', [(x + 1.42, -d - .003, .08), (x + 1.5, -d - .003, -.02), (x + 1.58, -d - .003, .08)], (0, -1, 0), '1f56a6'); p.writing('28 May', (x + 2.0, -.004, .045), .075, 'Paint', 'ffffff', .002); return p


def booth():
    p = Part('May28Booth', 'White booth of the attendant with a yellow sign, 1.0 by 1.0 m; it looks to -y', seed=10, limit=900); w, h = .5, 2.25; p.box('Paint', (-w, -w, 0), (w, w, 1.0), 'e4e7e8', .01, skip='zZ'); p.box('Paint', (-w - .01, -w - .01, 1.98), (w + .01, w + .01, h), 'e4e7e8', faces={'y': (uv('guard'), 'Print', None)})
    for x in (-w + .03, w - .03):
        for y in (-w + .03, w - .03): p.box('Metal', (x - .03, y - .03, 1.0), (x + .03, y + .03, 1.98), 'd3d6d8', skip='zZ')
    for (a, b), (c, d) in ((((-w + .06, -w + .02), (w - .06, -w + .03))), (((-w + .06, w - .03), (w - .06, w - .02))), (((-w + .02, -w + .06), (-w + .03, w - .06))), (((w - .03, -w + .06), (w - .02, w - .06)))): p.box('Glass', (a, b, 1.03), (c, d, 1.95), skip='zZ')
    p.box('Paint', (-w + .002, -w + .002, .96), (w - .002, w - .002, .998), '9aa0a3'); p.box('Paint', (-.2, .0, 1.0), (.2, .06, 1.35), '1c1e20', skip='z'); p.hits_box((-w, -w, 0), (w, w, h)); return p


PIECES = {'EscalatorFoot4': foot4, 'EscalatorMiddle4': middle4, 'EscalatorOpen4': open4, 'EscalatorHead4': head4, 'May28Top': top, 'May28Exit': lambda: sign('May28Exit', 'exit', 1.9, .646, 'Yellow and white board over the arch: way out and what lies outside'), 'May28Change': lambda: sign('May28Change', 'change', .85, .48, 'Small board: way to Cəfər Cabbarlı, for the vault over a pillar'), 'May28Pillar': lambda: sign('May28Pillar', 'pillar', .46, .56, 'Small board with the name, for a pillar on the side of the train'),
          'May28Board': lambda: sign('May28Board', 'board', 2.6, 1.36, 'Large picture in yellow with a pattern of stars and a line of words, for the end wall'), 'May28Way': lambda: sign('May28Way', 'way', 1.6, .30, 'Board over the opening to Cəfər Cabbarlı'), 'May28Area': lambda: sign('May28Area', 'plans', 1.2, .77, 'Map of the surroundings, invented streets'), 'May28Screen': screen, 'May28Rules': rules, 'May28Name': name_, 'May28Lines': lines, 'May28Booth': booth}
