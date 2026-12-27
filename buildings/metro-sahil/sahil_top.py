"""Sahil: the slanting tunnel of steel with its four escalators, the round hall upstairs with dome and ring of light, the way to the street, and what stands and hangs in the station."""
import numpy as np
from math import cos, sin, tau, pi, sqrt, tan, radians
import escalator as es, steel
from core import Part, lin, turn, shapes
import stations as st
from stations import flat, rail
from sahil_print import uv, PLATE, ROW, FOOT, RED, GREEN, LIGHT, NIGHT, BLUE
from sahil import stone, foot, knots, floor, tactile, GRAN

LANE = (-2.34, -.78, .78, 2.34)
FOUR = dict(SPACE=1., LANES=LANE, DECK="8d8f99", PANEL="565866")
UPPER = dict(FOUR, DECK="a4a6ab")
GAPS = (-1.56, 1.56)                     # the decks with lit panels


# ---- escalators
def foot4():
    with steel.tunnel(**FOUR): p = es.foot('SahilSlopeFoot', 'Lower end of the slanting tunnel, polished steel, four lanes with lines of light, golden ring round the opening'); steel.lines(p, es.foot_line, np.r_[2.45, [x for x in es.bend(3.0, es.FOOT) if x > 2.5]]); steel.panels(p, es.foot_line, (4.35,), GAPS); steel.wall_light(p, es.foot_line, (4.2,)); steel.drums(p, 2.15, -1, 0.); return p
def middle4():
    with steel.tunnel(**FOUR): p = es.middle('SahilSlope', 'Five metres of the slope, 2.5 m up: four lanes under a vault of polished steel with golden seams'); Z = lambda x: np.asarray(x, float)*tan(es.A30); steel.lines(p, Z, np.array([0, es.MIDDLE])); steel.panels(p, Z, (es.MIDDLE/2,), GAPS); steel.wall_light(p, Z, (es.MIDDLE/2,)); return p
ARR_END, ARR_UP = 4.66, 1.20             # where the vault of the last piece ends, and how much it has risen over the slope by then
def arrive4():
    with steel.tunnel(**UPPER): p = steel.arrive('SahilArrive', 'The last ten metres below the hall: the vault rises and ends at the back wall of the niche in SahilTop, then the slope lies open', ARR_END, ARR_UP, gaps=GAPS); p.limit = 30000; return p
def head4():
    with steel.tunnel(True, **UPPER): p = es.head('SahilSlopeHead', 'Upper end of the escalators, without a vault: it stands in the round hall'); steel.lines(p, es.head_line, np.r_[[x for x in es.HEAD - es.bend(3.0, es.HEAD)[::-1] if 0 <= x < 1.9], 1.95]); steel.drums(p, es.HEAD - 2.15, 1, es.RISE_HEAD); return p


# ---- the round hall. x = 0 is the end of the landing, x runs away from the escalators
XC, RR, SEG = 1.65, 7.71, 96             # middle and radius of the room, corners of its outline
BOT, TOP, OUTW = 2.58, 2.99, .10         # lower and upper edge of the band of knots, how far it stands out
NW, XB = es.WALL, -es.HEAD - 2*es.MIDDLE + ARR_END      # half width of the niche, its back wall
DOOR = 1.70                              # half width of the ways to the street, at y = +-RR
DOME = 5.35


def ringpoint(a, r=RR): return np.array([XC + r*cos(a), r*sin(a)])


def top():
    p = Part('SahilTop', 'Round hall upstairs, 15.4 m across: niche of the escalators, white dome with a ring of light, band of knots; open ways at y = +7.7 and -7.7', seed=20, limit=60000); r = p.r
    a0 = pi - np.arcsin(NW/RR); ad = np.arcsin(DOOR/RR); walls = [(-a0, -pi/2 - ad), (-pi/2 + ad, pi/2 - ad), (pi/2 + ad, a0)]; full = np.linspace(-pi, pi, SEG + 1)
    def bent(f, a, b, look, make):
        q = np.r_[a, [x for x in full if a + .01 < x < b - .01], b]
        for u, v in zip(q[:-1], q[1:]): make(f(u), f(v), (-cos((u + v)/2), -sin((u + v)/2)))
    k = 1/PLATE/4/2; v = lambda h: (h - FOOT)/ROW/4
    for a, b in walls:
        q = np.r_[a, [x for x in full if a + .01 < x < b - .01], b]
        for i, (c, d) in enumerate(zip(q[:-1], q[1:])):
            P, Q = ringpoint(c), ringpoint(d); n = (-cos((c + d)/2), -sin((c + d)/2), 0); N0, N1 = (-cos(c), -sin(c), 0), (-cos(d), -sin(d), 0)
            p.oriented('Stone', [(*P, .42), (*Q, .42), (*Q, BOT), (*P, BOT)], [N0, N1, N1, N0], [(c*RR*k, v(.42)), (d*RR*k, v(.42)), (d*RR*k, v(BOT)), (c*RR*k, v(BOT))], [(0, 1, 2), (0, 2, 3)], 'efeae0')
            o = r.random(2); u = np.array(n[:2])*.012; w = .5/1.2; p.oriented('Granite', [(*(P + u), -.01), (*(Q + u), -.01), (*(Q + u), .42), (*(P + u), .42)], [n]*4, [(o[0], o[1]), (o[0] + w, o[1]), (o[0] + w, o[1] + .35), (o[0], o[1] + .35)], [(0, 1, 2), (0, 2, 3)], lin(GRAN)*r.uniform(.9, 1.1)); flat(p, 'Granite', [(*(P + u), .42), (*(Q + u), .42), (*Q, .42), (*P, .42)], (0, 0, 1), GRAN)
        for i in range(max(2, round((b - a)*RR/1.5))): m = a + (b - a)*(i + .5)/max(2, round((b - a)*RR/1.5)); P = ringpoint(m, RR + .15); p.hits_box((P[0] - .75, P[1] - .75, 0), (P[0] + .75, P[1] + .75, 3.)) if False else None
    for a in np.arange(-pi, pi, tau/28):          # things to bump into follow the wall
        if abs(abs(a) - pi/2) < ad + .10 or abs(abs(a) - pi) < np.arcsin(NW/RR) + .05: continue
        P = ringpoint(a, RR + .55); p.hits_box((P[0] - .62, P[1] - .62, 0), (P[0] + .62, P[1] + .62, 3.))
    # band of knots all the way round, its lower and upper side, the dome with the light that comes from behind the band
    m = 48; ri = RR - OUTW; u = uv('knotsand')
    for i in range(m):
        c, d = -pi + tau*i/m, -pi + tau*(i + 1)/m; h = (c + d)/2
        for j, (e, f) in enumerate(((c, h), (h, d))):
            P, Q = ringpoint(e, ri), ringpoint(f, ri); g0, g1 = 1 - j/2, .5 - j/2; p.oriented('Print', [(*P, BOT), (*Q, BOT), (*Q, TOP), (*P, TOP)], [(-cos(e), -sin(e), 0), (-cos(f), -sin(f), 0), (-cos(f), -sin(f), 0), (-cos(e), -sin(e), 0)], [(u[0] + (u[2] - u[0])*g0, u[1]), (u[0] + (u[2] - u[0])*g1, u[1]), (u[0] + (u[2] - u[0])*g1, u[3]), (u[0] + (u[2] - u[0])*g0, u[3])], [(0, 1, 2), (0, 2, 3)], 'ffffff')
            P2, Q2 = ringpoint(e, RR), ringpoint(f, RR); P3, Q3 = ringpoint(e, RR + .25), ringpoint(f, RR + .25); flat(p, 'Paint', [(*P, BOT), (*Q, BOT), (*Q2, BOT), (*P2, BOT)], (0, 0, -1), 'c9b88c'); flat(p, 'Paint', [(*P, TOP), (*Q, TOP), (*Q3, TOP), (*P3, TOP)], (0, 0, 1), 'efe9da')
            a_, b_ = ringpoint(e, RR + .02), ringpoint(f, RR + .02); c_, d_ = ringpoint(e, RR + .10), ringpoint(f, RR + .10); flat(p, 'Lamp', [(*a_, TOP + .012), (*b_, TOP + .012), (*d_, TOP + .012), (*c_, TOP + .012)], (0, 0, 1))
        b = ringpoint(c, ri - .001); e = np.array([sin(c), -cos(c)])*.003; flat(p, 'Paint', [(*(b - e), BOT), (*(b + e), BOT), (*(b + e), TOP), (*(b - e), TOP)], (-cos(c), -sin(c), 0), '8c7d57')
    for i in range(32): c = tau*(i + .5)/32; P = ringpoint(c, RR + .05); p.light((*P, TOP + .05), (1.5, .06), 2600, 5200, look=[round(-cos(c)*.45, 3), round(-sin(c)*.45, 3), .89], along=[round(-sin(c), 3), round(cos(c), 3), 0.])
    rd = RR + .25; t = np.linspace(0, pi/2, 13); X, A = np.meshgrid(np.linspace(-pi, pi, 65), t); dome = lambda a, q: np.stack([XC + rd*np.cos(q)*np.cos(a), rd*np.cos(q)*np.sin(a), TOP + (DOME - TOP)*np.sin(q)], -1); p.sheet('Paint', dome, X, A, (XC, 0, 1.), 'eef0f0', lambda a, q: np.stack([a*3, q*3], 2))
    # the great ring of light, on four thin rods
    R0, R1, ZR, HR = 3.32, 3.78, 3.55, .26; seg = np.linspace(0, tau, 65)
    for c, d in zip(seg[:-1], seg[1:]):
        q = lambda a, rr, z: (*ringpoint(a, rr), z); n0 = (cos((c + d)/2), sin((c + d)/2), 0)
        flat(p, 'Lamp', [q(c, R0 + .02, ZR), q(d, R0 + .02, ZR), q(d, R1 - .05, ZR), q(c, R1 - .05, ZR)], (0, 0, -1))
        for rr, s, z0 in ((R1, 1, ZR - .015), (R0, -1, ZR - .015)): p.oriented('Paint', [q(c, rr, z0), q(d, rr, z0), q(d, rr, ZR + HR), q(c, rr, ZR + HR)], [(s*cos(c), s*sin(c), 0), (s*cos(d), s*sin(d), 0)]*1 + [(s*cos(d), s*sin(d), 0), (s*cos(c), s*sin(c), 0)], [(0, 0), (1, 0), (1, .3), (0, .3)], [(0, 1, 2), (0, 2, 3)], 'dcc99f' if s > 0 else 'd9d6cc')
        for ra, rb in ((R1 - .05, R1), (R0, R0 + .02)): flat(p, 'Paint', [q(c, ra, ZR - .015), q(d, ra, ZR - .015), q(d, rb, ZR - .015), q(c, rb, ZR - .015)], (0, 0, -1), 'dcc99f')
        flat(p, 'Paint', [q(c, R0, ZR + HR), q(d, R0, ZR + HR), q(d, R1, ZR + HR), q(c, R1, ZR + HR)], (0, 0, 1), 'e9e6dc'); p.oriented('Paint', [q(c, R1 - .05, ZR - .015), q(d, R1 - .05, ZR - .015), q(d, R1 - .05, ZR), q(c, R1 - .05, ZR)], [(-n0[0], -n0[1], 0)]*4, [(0, 0), (1, 0), (1, .1), (0, .1)], [(0, 1, 2), (0, 2, 3)], 'f2efe6'); p.oriented('Paint', [q(c, R0 + .02, ZR - .015), q(d, R0 + .02, ZR - .015), q(d, R0 + .02, ZR), q(c, R0 + .02, ZR)], [n0]*4, [(0, 0), (1, 0), (1, .1), (0, .1)], [(0, 1, 2), (0, 2, 3)], 'f2efe6')
    for i in range(16): c = tau*(i + .5)/16; p.light((*ringpoint(c, (R0 + R1)/2), ZR - .03), (1.15, .32), 3600, 5000, along=[round(-sin(c), 3), round(cos(c), 3), 0.])
    for i in range(4): c = tau*(i + .4)/4; P = ringpoint(c, (R0 + R1)/2); z = TOP + (DOME - TOP)*sqrt(1 - ((R0 + R1)/2/rd)**2); p.rod('Metal', [(*P, ZR + HR - .01), (*P, z + .02)], .012, 6, '8d9093'); p.rod('Paint', [(*P, z - .05), (*P, z + .02)], .05, 10, 'd9dbdc')
    # niche of the escalators
    xn = XC - sqrt(RR*RR - NW*NW); shelf = steel.shelf_line; X = np.array([XB, (XB - es.HEAD)/2, -es.HEAD, xn]) if xn > -es.HEAD else np.array([XB, (XB + xn)/2, xn]); zc = shelf(XB) + ARR_UP
    for s in (1, -1):
        for a, b in zip(X[:-1], X[1:]): q = [(a, s*NW, shelf(a)), (b, s*NW, shelf(b)), (b, s*NW, BOT), (a, s*NW, BOT)]; p.oriented('Stone', q, [(0, -s, 0)]*4, [(e[0]*k*2, v(e[2])) for e in q], [(0, 1, 2), (0, 2, 3)], 'e6dfd2')
        xs = [x for x in (-4.4, -4.0, -3.5, -3.0, -2.6) if x > xn]; P = [(xn, s*NW, -.02), (-2.15, s*NW, -.02), (-2.15, s*NW, es.SHELF), *[(x, s*NW, shelf(x)) for x in xs[::-1]], (xn, s*NW, max(shelf(xn), -.02))]; flat(p, 'Metal', P, (0, s, 0), 'b3b4b8'); p.hits_box((xn, min(s*NW, s*(NW - .3)), 0), (-2.15, max(s*NW, s*(NW - .3)), .95)); p.hits_box((XB, min(s*NW, s*(NW + .4)), -3), (xn - .02, max(s*NW, s*(NW + .4)), 3))
    arc = [(NW*cos(q), zc + es.VAULT*sin(q)) for q in np.linspace(pi, 0, 37)]; back = lambda P: p.oriented('Stone', [(XB, *e) for e in P], [(1, 0, 0)]*len(P), [(e[0]*k*2, v(e[1])) for e in P], [(0, i, i + 1) for i in range(1, len(P) - 1)], 'e6dfd2')
    for a, b in zip(arc[:-1], arc[1:]):
        back([a, b, (b[0], BOT), (a[0], BOT)]); g = lambda q, o: (q[0]*(1 + o/NW), zc + (q[1] - zc)*(1 + o/es.VAULT)); mid = np.array([0, (a[0] + b[0])/2, (a[1] + b[1])/2 - zc])
        if min(a[1], b[1]) > zc + .2: flat(p, 'Metal', [(XB + .03, *g(a, 0)), (XB + .03, *g(b, 0)), (XB + .03, *g(b, .05)), (XB + .03, *g(a, .05))], (1, 0, 0), steel.LOOK['ring']); flat(p, 'Metal', [(XB, *g(a, 0)), (XB, *g(b, 0)), (XB + .03, *g(b, 0)), (XB + .03, *g(a, 0))], -mid, steel.LOOK['ring'], axes=(0, 1)); flat(p, 'Metal', [(XB, *g(a, .05)), (XB, *g(b, .05)), (XB + .03, *g(b, .05)), (XB + .03, *g(a, .05))], mid, steel.LOOK['ring'], axes=(0, 1))
    c0 = [x for x in full if abs(abs(x) - pi) < np.arcsin(NW/RR) - .01]; line = [ringpoint(-a0)] + [ringpoint(x) for x in sorted(c0, key=lambda x: x % tau, reverse=True)] + [ringpoint(a0)]; line = sorted({(round(float(q[0]), 6), round(float(q[1]), 6)) for q in line}, key=lambda q: q[1])
    for a, b in zip(line[:-1], line[1:]): flat(p, 'Paint', [(XB, a[1], BOT), (XB, b[1], BOT), (*b, BOT), (*a, BOT)], (0, 0, -1), 'e2e0da')
    p.box('Paint', (XB + .5, -1.6, BOT - .05), (XB + .62, 1.6, BOT), 'd9dadb', skip='Z'); p.box('Lamp', (XB + .52, -1.55, BOT - .06), (XB + .60, 1.55, BOT - .049), skip='Z'); p.light((XB + .56, 0, BOT - .08), (.08, 3.0), 3800, 4600)
    # floor: speckled granite, the part between gates and escalators in blue-grey, plates of ribbed steel before the combs
    grid = [(P, None, i) for i, (P, _, _) in enumerate(st.grid(XC - RR, XC + RR, -RR, RR, .62, .62, 0))]; disc = [ringpoint(x) for x in np.unique(np.r_[full[:-1], a0, -a0, -pi/2 - ad, -pi/2 + ad, pi/2 - ad, pi/2 + ad])]
    inn = [(P, None, s) for P, m_, s in st.shape(grid, disc, 'in') if m_ == 'in']; inn = [q for q in st.shape(inn, [(-20, -NW), (0, -NW), (0, NW), (-20, NW)], 'pit') if q[1] is None]; inn = st.shape(inn, [(0, -NW), (1.55, -NW), (1.55, NW), (0, NW)], 'plate'); inn = st.shape(inn, GREY, 'grey')
    tint = lambda s: ('Granite', lin(('c9b9a0', 'bfae93', 'd0c1a9', 'c4b196')[s*7 % 4])*(1 + .05*((s*13) % 5 - 2)))
    st.lay(p, inn, 0., {'grey': ('Granite', lambda: lin('8b9499')*r.uniform(.88, 1.10)), 'plate': ('Metal', lambda: lin('8f9296')*r.uniform(.94, 1.04))}, tint); p.hits_box((XC - RR, -RR, -.3), (XC + RR, -NW, 0)); p.hits_box((XC - RR, NW, -.3), (XC + RR, RR, 0)); p.hits_box((0, -NW, -.3), (XC + RR, NW, 0))
    for a in np.arange(-1.36, -.01, .34): flat(p, 'Metal', [(a, -NW + .02, .0045), (min(a + .335, -.001), -NW + .02, .0045), (min(a + .335, -.001), NW - .02, .0045), (a, NW - .02, .0045)], (0, 0, 1), lin('a3a6aa')*r.uniform(.94, 1.05))
    for i in range(12): x = .06 + i*.125; p.box('Metal', (x - .012, -NW + .05, 0), (x + .012, NW - .05, .004), 'a9acb0', skip='z')
    # thresholds of the two ways to the street, up to where SahilWay begins
    for s in (1, -1):
        q = sorted([x for x in full if abs(x - s*pi/2) < ad - .01] + [s*pi/2 - ad, s*pi/2 + ad]); e = s*WAY0
        for a, b in zip(q[:-1], q[1:]): P, Q = ringpoint(a), ringpoint(b); flat(p, 'Granite', [(*P, 0), (*Q, 0), (Q[0], e, 0), (P[0], e, 0)], (0, 0, 1), 'c4b196'); flat(p, 'Paint', [(*P, BOT), (*Q, BOT), (Q[0], e, BOT), (P[0], e, BOT)], (0, 0, -1), 'e2e0da')
        for d in (1, -1): P = ringpoint(s*pi/2 - s*d*ad); stone(p, (P[0], P[1]), (P[0], e), .42, BOT, (-d, 0), n=1, tint='efeae0'); foot(p, (P[0], P[1]), (P[0], e), (-d, 0), 0., .42)
        p.hits_box((XC - DOOR, min(s*(RR - .3), e), -.3), (XC + DOOR, max(s*(RR - .3), e), 0))
    tactile(p, (XC, 7.6), (XC, 6.4)); return p


GREY = [(1.55, -4.6), (6.4, -4.6), (6.9, 1.4), (4.6, 3.0), (1.55, 3.4)]          # corners of the grey field, against the clock
WAY0 = RR + .30


WAYL, LOBBY, WL, WD, HL = 17.80, 6.4, 4.3, 1.95, 3.10          # length of the way to the street, end of its wide part, half widths of both parts, height


def way(name='SahilWay', inwards=True):
    """From the round hall to the street, through the ground floor of a house: a lobby with a strip of windows in its far wall, then a passage. x = 0 lies at the hall, x runs outwards, y = 0 is the middle."""
    L, X0, X1, H = WAYL, .30, LOBBY, HL; p = Part(name, f"Way {'in from' if inwards else 'out to'} the street, {L} m: frame of steel, lobby with cream walls over the granite foot, strip of windows, round lamps, glass doors, the lit name over the open end", seed=22 if inwards else 23, limit=9000); p.length = L; white, steelc, dark = 'eceeed', 'b9bcbf', '3a3d42'
    # frame of steel sheets round the opening to the hall
    for s in (1, -1): p.box('Metal', (.001, min(s*(DOOR - .02), s*WL), 0), (X0, max(s*(DOOR - .02), s*WL), H), steelc, skip='zZ' + ('Y' if s > 0 else 'y'))
    p.box('Metal', (.001, -DOOR + .02, BOT - .02), (X0, DOOR - .02, H), steelc, skip='yYZ')
    # walls: the lobby, its far wall, the passage
    def wall(a, b, look, n, z1=H): stone(p, a, b, FOOT, z1, look, wide=2, n=n); foot(p, a, b, look)
    wall((X0, WL), (X1, WL), (0, -1), 6); wall((X1, -WL), (X0, -WL), (0, 1), 6); wall((X1, WD), (L, WD), (0, -1), 10); wall((L, -WD), (X1, -WD), (0, 1), 10)
    for s in (1, -1):
        a, b, y0, y1, z0, z1 = s*WD, s*WL, s*(WD + .35), s*(WL - .35), 2.06, 2.62; q = lambda u, v: ((X1, max(u, v)), (X1, min(u, v))); foot(p, *q(a, b), (-1, 0)); stone(p, *q(a, b), FOOT, z0, (-1, 0), wide=2, n=2); stone(p, *q(a, b), z1, H, (-1, 0), wide=2, n=2)
        for u, v in ((a, y0), (y1, b)): stone(p, *q(u, v), z0, z1, (-1, 0), n=1)
        lo, hi = sorted((y0, y1)); e = X1 + .16; flat(p, 'Paint', [(X1, lo, z0), (X1, hi, z0), (e, hi, z0), (e, lo, z0)], (0, 0, 1), white); flat(p, 'Paint', [(X1, lo, z1), (X1, hi, z1), (e, hi, z1), (e, lo, z1)], (0, 0, -1), white); [flat(p, 'Paint', [(X1, y, z0), (e, y, z0), (e, y, z1), (X1, y, z1)], (0, k, 0), white) for y, k in ((lo, 1), (hi, -1))]
        flat(p, 'Paint', [(e, lo, z0), (e, hi, z0), (e, hi, z1), (e, lo, z1)], (-1, 0, 0), 'dfe8ee'); p.light((X1 - .02, (lo + hi)/2, 2.34), (.5, 1.5), 900, 6500, look=[-1., 0., 0.])          # daylight behind milky panes
        for y in np.linspace(lo, hi, 5): p.box('Paint', (e - .05, max(y - .025, lo), z0), (e - .012, min(y + .025, hi), z1), 'f2f3f3', skip='zZ')
        for z in (z0 + .025, z1 - .025): p.box('Paint', (e - .048, lo, z - .025), (e - .014, hi, z + .025), 'f2f3f3', skip='yY')
    # floor, ceiling, lamps
    floor(p, 0, X1, -WL, WL); floor(p, X1, L, -WD, WD); tactile(p, (.35, 1.05), (L - 2.2, 1.05)); p.hits_box((0, -WL, -.3), (X1, WL, 0)); p.hits_box((X1, -WD, -.3), (L, WD, 0))
    for a, b, w in ((X0, X1, WL), (X1, L, WD)): flat(p, 'Paint', [(a, -w, H), (b, -w, H), (b, w, H), (a, w, H)], (0, 0, -1), 'f4f5f4')
    def lamp(x, y):
        for r, z, m, c in ((.13, .004, 'Metal', 'd5d8da'), (.105, .008, 'Lamp', 'ffffff')): c_ = shapes.circle(r, 20, x, y); p.oriented(m, [(a, b, H - z) for a, b in c_], [(0, 0, -1)]*20, c_, [(0, i, i + 1) for i in range(1, 19)], c)
        p.light((x, y, H - .02), (.2, .2), 1500, 4700)
    [lamp(x, y) for x in (1.5, 3.4, 5.3) for y in (-3., -1., 1., 3.)]; [lamp(x, y) for x in np.arange(7.7, L - .5, 2.2) for y in (-.85, .85)]
    # glass wall with two pairs of doors, one pair stands open: to the way out right behind the frame, to the way in near the street
    x, w, d = (L - 1.5, WD, .03) if inwards else (.62, DOOR + .35, .03); fr = steelc if inwards else dark
    if not inwards: [p.box('Metal', (X0, min(s*(w - .01), s*(w + .06)), 0), (x + d, max(s*(w - .01), s*(w + .06)), H), fr, skip='xzZ') for s in (1, -1)]
    for y in (-w + .03, -1.02, 0., 1.02, w - .03): p.box('Metal', (x - d, y - .03, 0), (x + d, y + .03, H), fr, skip='zZ')
    for z in (2.16, H - .03): p.box('Metal', (x - d + .003, -w, z - .03), (x + d - .003, w, z + .03), fr, skip='yY')
    for a, b in ((-w + .06, -1.05), (-.99, -.03), (.03, .99), (1.05, w - .06)):
        p.box('Glass', (x - .004, a, 2.19), (x + .004, b, H - .06), skip='yYzZ')
        if a > .9 or a < -1.2: p.box('Metal', (x - d + .004, a, 0), (x + d - .004, b, .12), fr, skip='yYz'); p.box('Glass', (x - .004, a, .12), (x + .004, b, 2.13), skip='yYzZ')
    for s in (1, -1):
        with p.at(turn(z=s*84, at=(x, s*.98, 0))):
            a, b = sorted((0., -s*.94))
            for y in (a + .035, b - .035): p.box('Metal', (-.02, y - .035, .02), (.02, y + .035, 2.12), fr)
            for z in (.10, 2.06): p.box('Metal', (-.018, a + .07, z - .06), (.018, b - .07, z + .06), fr, skip='yY')
            p.box('Glass', (-.004, a + .07, .16), (.004, b - .07, 2.0), skip='yYzZ')
    if inwards: p.box('Paint', (x + d, -.92, 2.2), (x + d + .03, .92, 2.47), 'ffffff', faces={'X': (uv('open'), 'Print', 'ffffff')})
    # the name over the street, as one reads it from outside
    p.box('Paint', (L - .25, -WD, 2.90), (L + .06, WD, H + .42), '1a1b1e', faces={'X': (uv('street'), 'Print', 'ffffff')}); q = uv('m'); p.box('Paint', (L - .02, -.42, H + .42), (L + .05, .42, H + 1.26), '1a1b1e', faces={'X': (q, 'Print', 'ffffff')}); p.light((L + .2, 0, 3.2), (.2, 3.4), 900, 2700, look=[.8, 0., -.6])
    for s in (1, -1): p.hits_box((0, min(s*DOOR, s*WL), 0), (X0, max(s*DOOR, s*WL), H)); p.hits_box((X0, min(s*WL, s*(WL + .3)), 0), (X1, max(s*WL, s*(WL + .3)), H)); p.hits_box((X1, min(s*WD, s*(WL + .3)), 0), (L, max(s*WD, s*(WL + .3)), H))
    p.more['way_on'] = [L, 0., 0.]; return p


# ---- things. A front looks to -y, y = 0 is the wall
def sign(name, k, w, h, what, d=.03, light=0):
    p = Part(name, what, seed=5, limit=60); p.box('Paint', (-w/2, -d, 0), (w/2, 0, h), 'dfe1e3', faces={'y': (uv(k), 'Print', 'ffffff')}); p.light((0, -d - .05, h/2), (w*.9, h*.8), light, 6500, look=[0., -1., 0.]) if light else None; return p


def screen(name='SahilScreen', arm=True):
    p = Part(name, 'Two screens back to back on an arm from the vault: next trains and the lines; the arm goes to +x. z = 0 is its lower edge' if arm else 'Two screens back to back under a ceiling, on two rods', seed=6, limit=200); w, h = 1.36, .80; B = (0, 180)
    for a in B:
        with p.at(turn(z=a)): p.box('Paint', (-w/2 - .03, -.09, -.03), (w/2 + .03, -.0, h + .03), '15181c', skip='Y'); st.picture(p, uv('screen'), -w/2, w/2, 0, h, -.0915); p.light((0, -.14, .4), (1.3, .7), 350, 7000, look=[0., -1., 0.])
    if arm: [p.rod('Metal', [(w/2 + .02, .0, z), (w/2 + .55, .0, z + .20)], .018, 8, '8f9396') for z in (.42, .66)]
    else: [p.rod('Metal', [(x, 0, h), (x, 0, h + .42)], .018, 8, '3b3d40') for x in (-.2, .2)]
    return p


def name_(): p = Part('SahilName', 'The name on the walls, five steel letters 29 cm high, set far apart, 2.6 m', seed=8, limit=4000); [p.writing(c, (-1.16 + i*.58, 0, 0), .29, 'Metal', 'd9dbde', .028) for i, c in enumerate('SAHİL')]; return p


def lines():
    """The lines of the metro stuck on the brown wall, 9 m wide."""
    p = Part('SahilLines', 'Map of the lines on the wall behind the track, 8.8 m wide: red over green up to 28 May, then up to Sahil and down to the green line', seed=9, limit=1800); w = .17; d = .012
    def strap(k, x, z, L, y=0.): u = uv(k); p.box('Paint', (x, -d - y, z - w/2), (x + L, 0, z + w/2), '2c2c2c', faces={'y': (u, 'Print', 'ffffff')}, skip='Y')
    def curve(P, col, y=0.):
        P = np.asarray(P, float); t = np.gradient(P, axis=0); t = t/np.linalg.norm(t, axis=1)[:, None]; n = np.stack([-t[:, 1], t[:, 0]], 1)*w/2
        for i in range(len(P) - 1): flat(p, 'Paint', [(q[0], -d - y, q[1]) for q in (P[i] - n[i], P[i + 1] - n[i + 1], P[i + 1] + n[i + 1], P[i] + n[i])], (0, -1, 0), col)
    s = lambda a, b, n=12: [(a[0] + (b[0] - a[0])*t, a[1] + (b[1] - a[1])*(3*t*t - 2*t**3)) for t in np.linspace(0, 1, n)]
    def dot(x, z, y=.004, col='f6f6f2'): c = shapes.circle(.055, 14, x, z); p.oriented('Paint', [(a, -d - y, b) for a, b in c], [(0, -1, 0)]*14, c, [(0, i, i + 1) for i in range(1, 13)], col)
    strap('red', -4.4, .60, 5.1); strap('green', -4.4, .60 - w, 5.1); curve([(.70, .60), (1.30, .60)] + s((1.30, .60), (2.05, 1.10)), RED, .002); strap('here', 2.05, 1.10, .62); curve([(.70, .60 - w), (1.30, .60 - w)] + s((1.30, .60 - w), (2.05, .02)), GREEN, .001); strap('nizami', 2.05, .02, 4.4*.62 + .0); curve(s((4.77, .02), (5.35, .30)), NIGHT, .001); strap('purple', 5.35, .30, 1.2)
    strap('xetai', -.55, 1.04, .75); curve(s((.20, 1.04), (.95, .80)), LIGHT, .003); strap('bakmil', -1.75, .08, .95); curve(s((-.80, .08), (.0, .60 - w)), RED, .0005); p.box('Paint', (.98, -d - .008, .52), (1.05, -d - .004, .86), 'f6f6f2'); dot(1.015, .50, .009); dot(1.015, .84, .009)
    p.writing('28 May', (1.32, -d - .003, .57), .055, 'Paint', 'ffffff', .002); dot(2.12, 1.30, .004, '2458c0'); dot(2.12, 1.30, .005); flat(p, 'Paint', [(2.075, -d - .004, 1.27), (2.12, -d - .004, 1.17), (2.165, -d - .004, 1.27)], (0, -1, 0), '2458c0'); return p


def seat():
    p = Part('SahilSeat', 'Three folding seats of grey steel on two legs, folded up; y = 0 is the wall', seed=11, limit=900); g = '8f959a'
    for x in (-.62, .62): p.box('Metal', (x - .03, -.30, 0), (x + .03, -.24, .42), g); p.box('Metal', (x - .09, -.42, 0), (x + .09, -.10, .012), g, skip='z')
    p.box('Metal', (-.80, -.31, .40), (.80, -.23, .47), g)
    for i in range(3):
        with p.at(turn(x=-9, at=(-.53 + i*.53, -.26, .44))): p.box('Metal', (-.255, -.10, .0), (.255, -.055, .50), 'a3a9ae', .012); p.box('Metal', (-.25, -.045, -.04), (.25, .0, .46), g, .012); u = uv('seat'); p.poly('Print', [(-.155, -.1012, .10), (.155, -.1012, .10), (.155, -.1012, .41), (-.155, -.1012, .41)], [(u[0], u[1]), (u[2], u[1]), (u[2], u[3]), (u[0], u[3])])
    p.hits_box((-.82, -.45, 0), (.82, -.05, .95)); return p


def glass_end():
    p = Part('SahilGreen', 'Wall of yellow-green glass plates across the end of the platform, 2.1 m wide; y = 0 lies on the end wall', seed=12, limit=300)
    for i in range(3): p.box('Paint', (-1.05 + i*.70, -.05, .01), (-1.05 + i*.70 + .694, 0, 2.27), lin('a8b062')*p.r.uniform(.94, 1.05), skip='z')
    return p


def post(): p = Part('SahilPost', 'Tall red board for the call of help on the outer wall of the platform', seed=13, limit=60); p.box('Paint', (-.09, -.05, .62), (.09, 0, 2.22), 'c22b26'); p.box('Paint', (-.06, -.07, 1.18), (.06, -.05, 1.42), 'e9eaea'); return p


def bow_rail():
    p = Part('SahilBow', 'Bent rail before the head of an escalator: two bows of steel tube, .4 m wide', seed=14, limit=900); c = 'cfd1d3'
    for y in (-.20, .20): p.rod('Metal', [(0, y, 0), (0, y, .92), (.03, y, .99), (.10, y, 1.02), (.95, y, 1.02)], .022, 10, c); p.rod('Metal', [(.55, y, 0), (.55, y, 1.02)], .022, 10, c)
    p.rod('Metal', [(.95, -.20, 1.02), (.98, -.12, 1.02), (.98, .12, 1.02), (.95, .20, 1.02)], .022, 10, c); p.hits_box((-.02, -.22, 0), (.98, .22, 1.04)); return p


def number(i): p = Part(f'SahilNumber{i}', f'Plate for the head of an escalator: {i}, with a small light', seed=15, limit=60); u = uv(f'n{i}'); c = np.array(shapes.circle(.055, 20, 0, 0)); p.oriented('Print', [(a, -.004, b) for a, b in c], [(0, -1, 0)]*20, [((u[0] + u[2])/2 + a/.055*(u[2] - u[0])*.45, (u[1] + u[3])/2 + b/.055*(u[3] - u[1])*.45) for a, b in c], [(0, j, j + 1) for j in range(1, 19)], 'ffffff'); return p


def extinguisher():
    p = Part('SahilFire', 'Fire extinguisher on wheels, red', seed=16, limit=900); p.lathe('Paint', [(.0, .10), (.12, .10), (.14, .16), (.14, .72), (.09, .84), (.04, .88), (.04, .95), (0, .95)], 16, 'c4221d'); p.rod('Paint', [(-.13, .16, .06), (-.13, .16, .95), (-.10, .16, 1.02), (.10, .16, 1.02), (.13, .16, .95), (.13, .16, .06)], .014, 7, 'b81f1b'); [p.prism('Paint', [(.16 + .08*cos(t), .08 + .08*sin(t)) for t in np.linspace(0, tau, 13)[:-1]], x - .02, x + .02, 'x', '1d1e20') for x in (-.17, .17)]; p.rod('Paint', [(0, .03, .92), (.12, -.06, .86), (.16, -.10, .60), (.10, -.14, .35)], .014, 7, '1d1e20'); p.hits_box((-.2, -.17, 0), (.2, .24, 1.)); return p


def cabinet(): p = Part('SahilCabinet', 'Steel cupboard in the wall of the round hall, and the red box of the hydrant beside it', seed=17, limit=200); p.box('Metal', (-.42, -.03, 1.30), (.42, 0, 1.92), 'b4aea0', .008); p.box('Metal', (-.37, -.04, 1.35), (.37, -.03, 1.87), 'c4beb0'); p.box('Paint', (-1.38, -.16, 1.04), (-1.08, 0, 1.70), 'bb221e'); p.box('Paint', (-1.33, -.165, 1.10), (-1.13, -.16, 1.64), '2a1a1a'); return p


PIECES = {'SahilSlopeFoot': foot4, 'SahilSlope': middle4, 'SahilArrive': arrive4, 'SahilSlopeHead': head4, 'SahilTop': top, 'SahilWay': way, 'SahilWayOut': lambda: way('SahilWayOut', False), 'SahilScreen': screen, 'SahilScreens': lambda: screen('SahilScreens', False), 'SahilName': name_, 'SahilLines': lines, 'SahilSeat': seat, 'SahilGreen': glass_end, 'SahilPost': post, 'SahilBow': bow_rail, **{f'SahilNumber{i}': (lambda i=i: number(i)) for i in (1, 2, 3, 4)}, 'SahilFire': extinguisher, 'SahilCabinet': cabinet,
          'SahilGate': lambda: steel.gate('SahilGate', uv('reader')), 'SahilGateBack': lambda: steel.gate('SahilGateBack', uv('reader'), -1, 'The same turnstile with its arms on the other side'), 'SahilFence': lambda: steel.fence('SahilFence'), 'SahilCell': lambda: steel.cell('SahilCell', uv('guard')), 'SahilExit': lambda: sign('SahilExit', 'exit', 1.5, .465, 'Yellow and white board: way out and what lies outside'), 'SahilRules': lambda: sign('SahilRules', 'rules', .30, .435, 'White board with what is not allowed on the escalator', .006), 'SahilArea': lambda: sign('SahilArea', 'plans', 1.1, .705, 'Map of the surroundings, invented streets')}
