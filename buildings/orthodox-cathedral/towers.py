"""The bell tower over the front, and behind the hall the dome on its two squares, the two sacristies and the apse."""
import numpy as np
from math import pi, sin, cos, tan, radians
import mason as m, carve, finestone as fs, palazzo as p, painted
from mason import at, moulding, box, boxes, turned, tube, rect, arch
import shape as s, parts as q
from parts import tone, wall, STONE, GILT, BRASS, IRON, DARK
from hall import face, rough, legs, corbel_row, pier

T8 = tan(pi/8)


def square(x, y, h): return [(x - h, y - h), (x + h, y - h), (x + h, y + h), (x - h, y + h)]
def eight(x, y, a): r = a/cos(pi/8); return [(x + r*sin(radians(22.5 + 45*k)), y - r*cos(radians(22.5 + 45*k))) for k in range(-1, 7)]
def loop(P): return [(x, -y) for x, y in P]


def dentils(P, o, z0, z1, w=.13, pitch=.27, deep=.13): p.dentils(loop(list(P) + [P[0]]), o, z0, z1, w, pitch, deep)


def broaches(y, h, a, z0, z1, high):
    """Stone slopes from a square of half width h to the eight-sided drum that stands on it (from its axis to a face: a)."""
    r = a*T8; t = STONE*.80
    for k in range(4):
        with at(0, y, k): face([(-h, h, z0), (h, h, z0), (r, a, z1), (-r, a, z1)], (0, 1., 1), t=t); face([(h, h, z0), (a, r, high), (r, a, high)], (1, 1., .5), t=t*1.06); face([(h, h, z0), (r, a, high), (r, a, z1)], (0, 1., .6), t=t); face([(h, h, z0), (a, r, z1), (a, r, high)], (1., 0, .6), t=t*.96)


def corner_shafts(y, h, z0, z1, r):
    for a in (-1, 1):
        for b in (-1, 1): q.shaft(a*h, -(y + b*h), z0, z1, r, .5, z0 + (z1 - z0)*.36, .3, 16)


def bell_tower():
    y, h, top = s.TOWER_Y, s.TOWER, s.TOWER_TOP
    # the square with three arched windows to the front
    for k in range(4):
        with at(0, y, k):
            with at(0, -h, 0):
                H = [arch(c, .37, 10.72, 12.70, 18) for c in (-1.42, 0, 1.42)] if k == 0 else []; wall(-h, h, 10.2, 14.0, 0., H, seed=40)
                for o, c in zip(H, (-1.42, 0, 1.42)): carve.edge(o, [(.0015, -.26), (.0015, 0)], 0., tone=p.DARKER); q.dark_window(o, -.18, cols=(), bars=(.70,), frame=.06, sash=.05, kind=p.PANES); q.band(q.half(c, .70, 12.70), q.half(c, .58, 12.70), 0., .13); q.band(q.half(c, .58, 12.70), q.half(c, .47, 12.70), 0., .07)
                if k == 0: [q.shaft(c, .03, 10.60, 12.74, .125, .42, 11.55, .22) for c in (-.71, .71)]; [box(c - .10, c + .10, -.02, .12, 12.45, 12.74, tone=tone(), bevel=.02) for c in (-2.12, 2.12)]
    corner_shafts(y, h - .06, 10.50, 13.86, .17); S = square(0, y, h)
    moulding(loop(S), [(0, 13.86), (.05, 13.88), (.06, 13.95), (.06, 14.16), (.24, 14.18), (.26, 14.24), (.34, 14.32), (.36, 14.44), (.33, top), (0, top + .02)], True, wet=.2); dentils(S, .05, 13.99, 14.13, .13, .28, .12)
    a = s.BELFRY; broaches(y, h + .33, a, top, top + .16, 15.25)
    # the eight-sided floor of the bells
    O = eight(0, y, a); C = loop(O); moulding(C, [(0, 16.10), (.035, 16.12), (.035, 16.20), (0, 16.22)], True); moulding(C, [(0, 16.58), (.06, 16.60), (.09, 16.66), (.20, 16.70), (.22, 16.78), (.20, 16.82), (0, 16.86)], True, wet=.2); r = a*T8
    for k in range(8):
        with at(0, y, k/2):
            with at(0, -a, 0):
                p.ash(-r, r, 14.4, 16.60, 0., ends=(2, 2), length=.9, high=.5); boxes([(u, .01, 16.40) for u in np.linspace(-.42, .42, 6)], (.075, .10, .34), tone=np.stack([tone(.9) for _ in range(6)]), bevel=.02)
                w = .64; hole = arch(0, w, 16.95, 20.02, 22); z = 20.20; top_ = np.concatenate([[(r, 16.80)], q.keel(0, r, z, .22, 30, foot=.02), [(-r, 16.80)]]); carve.plate(top_, [hole], -.42, 0., bevel=0, tone=tone(), back=True); carve.plate(rect(0, 2*r - .02, 16.84, 17.0), [], -.01, .05, tone=tone(), back=True)
                for (o0, o1, d) in ((0., .12, .26), (.12, .24, .18), (.24, .36, .10)): q.band(q.keel(0, r - o0, z, .20 - o0*.4, 28), q.half(0, r - o1, z, n=28), 0., d)
                q.strip(q.keel(0, r, z, .20, 28), -.424, .26, .035, 'HeroPaint', DARK*2.5); carve.edge(hole[2:], [(.03, 0), (.05, .05), (.10, .05), (.12, 0)], 0., tone=tone(), shut=False, ends=True)
                for g in (-1, 1):
                    P = [(-r + .002, 0.), (-w - .02, 0.)] if g < 0 else [(w + .02, 0.), (r - .002, 0.)]
                    moulding(P, [(0, 17.20), (.05, 17.22), (.05, 17.30), (0, 17.34)], mitre=False); moulding(P, [(0, 18.94), (.05, 18.96), (.06, 19.05), (.09, 19.08), (.09, 19.42), (.15, 19.48), (.17, 19.58), (0, 19.62)], wet=.2); c = g*(r - .22); [box(c - w_/2, c + w_/2, -.02, d, h0, h0 + .10, tone=tone(), bevel=.01) for w_, d, h0 in ((.30, .14, 19.90), (.38, .20, 20.0), (.44, .27, 20.10))]
                    boxes([(g*(r - .33), .0, 18.15)], (.05, .06, .95), tone=tone(.8), bevel=.005)
                # the white bowed railing
                white = np.array([.55, .54, .50])
                for u in np.linspace(-w + .07, w - .07, 8): t = np.linspace(0, 1, 9); tube([(u, -.24 + .20*sin(pi*v)*(1 - .4*v), 17.05 + 1.2*v) for v in t], .012, 4, 'HeroPaint', white)
                for h_ in (17.06, 18.25): tube([(-w, -.24, h_), (w, -.24, h_)], .016, 5, 'HeroPaint', white)
    # inside: a dark core so that no look goes through, and the bells before it
    turned(0, -y, [(2.30, 16.2), (2.30, 21.6)], 8, True, 'HeroPaint', DARK*1.6); I = eight(0, y, a - .30); painted.deck(I, 16.93, STONE*.35); painted.deck(eight(0, y, a - .35), 20.16, STONE*.25, up=False); painted.deck(eight(0, y, a - .35), 20.165, STONE*.25)
    for k in range(8):
        w = radians(45*k); R = [.30, .24, .34][k % 3]; x, d = 2.50*sin(w), -y + 2.50*cos(w); turned(x, d, [(.02, 18.80), (R*.90, 18.76), (R*.94, 18.70), (R, 18.70), (R*.97, 18.74), (R*.72, 18.98), (R*.60, 19.25), (R*.48, 19.42), (R*.15, 19.50), (.02, 19.55)], 14, False, 'HeroGold', np.array([.16, .11, .06])); tube([(x, d, 19.5), (x, d, 20.8)], .02, 5, 'HeroPaint', IRON)
    for z_ in (19.62, 20.3): tube([(2.5*sin(radians(45*k)), -y + 2.5*cos(radians(45*k)), z_) for k in range(9)], .06, 6, 'HeroPaint', np.array([.09, .06, .04]))
    # tent with gilt scales, four small stone dormers, onion, cross
    with at(0, y, 0):
        c8 = 1/cos(pi/8); q.scaled([(2.293*c8, 21.0), (1.70*c8, 23.1), (.50*c8, 27.93)], (.36, .34), .035); turned(0, 0, [(3.01, 20.17), (2.42, 21.35)], 8, True, 'HeroPaint', q.GREEN*.5)
        for k in range(4):
            with at(0, 0, k): dormer()
        turned(0, 0, [(.30, 27.85), (.56, 27.86), (.60, 27.90), (.60, 27.96), (.43, 28.0), (.41, 28.32)], 16, False, 'HeroGold', GILT)
        with at(0, 0, 0, 28.30): q.onion(.71, 0., 1.62, .41)
        turned(0, 0, [(.01, 29.84), (.10, 29.85), (.045, 30.12)], 10, False, 'HeroGold', GILT); carve.balls([(0, 0, 30.24)], .17, 14, 'HeroGold', GILT); q.cross(30.36, 32.5, .74, .036, wires=[(x, d, 22.95) for x in (-1.72, 1.72) for d in (-.45, .45)])


def dormer():
    """A small window house of stone on the slope of the tent."""
    d, w, z0, z1 = 2.12, .52, 22.35, 23.90
    with at(0, -d, 0):
        carve.plate(rect(0, 2*w - .10, z0, z1), [rect(0, .60, z0 + .25, z1 - .12)], -.16, 0., tone=tone(.82)); m.flat(rect(0, .7, z0 + .2, z1 - .05), -.15, 'HeroPaint', DARK)
        for g in (-1, 1): turned(g*.40, .02, [(.075, z0 + .2), (.075, z0 + .5), (.06, z0 + .54), (.06, z1 - .25), (.085, z1 - .15), (.085, z1 - .03), (.01, z1 - .029)], 8, False, tone=tone(.85)); u = g*(w - .05); face([(u, -.16, z0), (u, -1.5, z0), (u, -1.5, z1), (u, -.16, z1)], (g, 0, 0), t=STONE*.7)
        moulding([(-w + .05, -1.4), (-w + .05, 0.), (w - .05, 0.), (w - .05, -1.4)], [(0, z1 - .06), (.05, z1 - .04), (.07, z1 + .04), (.12, z1 + .06), (.12, z1 + .13), (0, z1 + .15)]); z = z1 + .14; carve.plate(np.concatenate([q.keel(0, .54, z, .12)]), [], -.10, .10, tone=tone(.85)); q.band(q.half(0, .44, z), q.half(0, .34, z), .10, .14); q.strip(q.keel(0, .55, z, .12), -1.7, .10, .03, 'HeroPaint', DARK*3)
        moulding([(-w + .053, 0.), (w - .053, 0.)], [(0, z0 + .06), (.12, z0 + .08), (.14, z0 + .2), (0, z0 + .23)])


def dome():
    y, h, h2, a = s.DOME_Y, s.BLOCK, s.TIER, s.DRUM; S, S2 = square(0, y, h), square(0, y, h2)
    for k in range(4):
        with at(0, y, k):
            with at(0, -h, 0):
                wall(-h, h, 1.5, 10.2, 0., seed=60 + k); q.frieze(-h + .5, h - .5, 6); [q.hanging(u) for u in (-1.2, 1.2)]; corbel_row(-h, h)
            with at(0, -h2, 0):
                wall(-h2, h2, 10.2, 11.65, 0., seed=70 + k); z = 10.20
                for c, r in ((-1.72, .74), (1.72, .74), (0, .95)): f = .30 if not c else .18; q.band(q.half(c, r, z) if c else q.keel(c, r, z, .16), q.half(c, r*.80, z), -.02, f); q.band(q.half(c, r*.80, z), q.half(c, r*.62, z), -.02, f - .08); q.band(q.half(c, r*.62, z), q.half(c, r*.46, z), -.02, f - .15)
    moulding(loop(S), [(0, 9.32), (.05, 9.33), (.05, 9.40), (.09, 9.42), (.09, 9.51), (.13, 9.55), (.14, 9.62), (0, 9.63)], True); moulding(loop(S), [(0, 9.90), (.31, 9.90), (.33, 9.98), (.40, 10.03), (.44, 10.12), (.44, 10.20), (0, 10.24)], True, wet=.2); moulding(loop(S), [(0, 8.42), (.045, 8.44), (.045, 8.52), (0, 8.55)], True); painted.deck(square(0, y, h + .01), 10.225, STONE*.62)
    painted.skin(S, [(-.004, -3., STONE*.8), (-.004, 1.3, STONE*.62)], closed=True); moulding(loop(S), [(-.02, 1.25), (.10, 1.255), (.15, 1.28), (.18, 1.34), (.18, 1.40), (.14, 1.47), (.07, 1.52), (.05, 1.56), (0, 1.575)], True)
    for ctx, l in legs(S, True):
        with ctx: rough(0, l, -.05, 1.27, 0., seed=8)
    corner_shafts(y, h2 - .02, 10.22, 11.62, .15); moulding(loop(S2), [(0, 11.60), (.10, 11.62), (.14, 11.70), (.22, 11.76), (.24, 11.88), (0, 11.92)], True, wet=.2); broaches(y, h2 + .20, a, 11.89, 12.10, 13.05)
    # the drum
    O = eight(0, y, a); C = loop(O); r = a*T8
    for k in range(8):
        with at(0, y, k/2):
            with at(0, -a, 0):
                w = .56; hole = arch(0, w, 13.95, 16.22, 22); p.ash(-r, r, 11.85, 13.401, 0., ends=(2, 2), length=.9, high=.42); carve.plate(rect(0, 2*r, 13.40 - .002*(k % 2), 17.62), [hole], -.40, 0., bevel=.008, tone=tone()); q.dark_window(arch(0, w + .02, 13.93, 16.22, 22), -.30, cols=(.5,), bars=(.72,), frame=.07, sash=.05, wood=np.array([.10, .055, .04]), kind=p.PANES)
                for (r0, r1, d) in ((1.02, .88, .22), (.88, .75, .15), (.75, .62, .08)): q.band(q.keel(0, r0, 16.22, .16) if r0 > 1 else q.half(0, r0, 16.22), q.half(0, r1, 16.22), 0., d)
                for g in (-1, 1): turned(g*.82, .06, [(.17, 13.62), (.17, 13.98), (.13, 14.05), (.115, 14.12), (.115, 14.62), (.15, 14.66), (.15, 14.76), (.115, 14.8), (.112, 15.5), (.15, 15.54), (.15, 15.60), (.12, 15.63), (.17, 15.80), (.18, 15.95)], 14, False, tone=tone()); box(g*.82 - .22, g*.82 + .22, -.02, .27, 15.94, 16.22, tone=tone(), bevel=.02); m.solid([(g*.82 - .20, 13.40), (g*.82 - .06, 13.12), (g*.82 + .06, 13.12), (g*.82 + .20, 13.40)], -.05, .24, tone=tone(), back=False)
                moulding([(-1.08, 0.), (1.08, 0.)], [(0, 13.40), (.24, 13.42), (.28, 13.50), (.28, 13.62), (0, 13.66)]); [moulding(P, [(0, 16.10), (.05, 16.12), (.05, 16.20), (0, 16.23)]) for P in ([(-r, 0.), (-1.0, 0.)], [(1.0, 0.), (r, 0.)])]
                z = 18.36
                for c in (-r/2, r/2): q.band(q.half(c, r/2, z), q.half(c, r*.40, z), -.40, .22); q.band(q.half(c, r*.40, z), q.half(c, r*.29, z), -.40, .14); carve.plate(q.half(c, r*.30, z), [], -.4, .06, tone=tone(.93))
                if k % 2 == 0: carve.plate([(r*.42, z + .02), (0, z + 1.35), (-r*.42, z + .02)], [], -.35, .10, tone=tone()); q.strip([(r*.42, z + .1), (0, z + 1.37), (-r*.42, z + .1)], -.35, .10, .03)
                q.strip(q.half(-r/2, r/2, z), -.4, .22, .02); q.strip(q.half(r/2, r/2, z), -.4, .223, .02)
    moulding(C, [(0, 17.60), (.05, 17.62), (.06, 17.72), (.06, 17.92), (.24, 17.94), (.28, 18.02), (.36, 18.10), (.40, 18.22), (.40, 18.34), (0, 18.38)], True, wet=.2); dentils(O, .05, 17.76, 17.90, .12, .25, .12)
    with at(0, y, 0):
        turned(0, 0, [(3.60, 18.3), (3.60, 19.20), (3.78, 19.24), (3.78, 19.40), (3.70, 19.46), (3.40, 19.47)], 8, True, 'HeroGold', GILT*.85); q.scaled(q.smooth(s.DOME, 5), (.50, .44), .045); turned(0, 0, [(.95, 24.30), (.95, 24.42), (.84, 24.46), (.80, 24.80)], 8, True, 'HeroGold', GILT)
        with at(0, 0, 0, 24.78): q.scaled([(a_, b_) for a_, b_ in q.smooth([(.80, 0.), (1.04, .22), (1.15, .50), (1.08, .78), (.78, 1.0), (.40, 1.14), (.16, 1.26)], 4)], (.26, .22), .022)
        turned(0, 0, [(.20, 26.0), (.10, 26.16), (.05, 26.42)], 12, False, 'HeroGold', GILT); carve.balls([(0, 0, 26.55)], .16, 14, 'HeroGold', GILT); q.cross(26.66, 29.05, .82, .036, wires=[(x, d, 23.6) for x in (-2.6, 2.6) for d in (-.7, .7)])


def sacristy(g):
    """The low block in the corner between hall and dome: a blind door with a small stair, one arched window to the back, a hipped metal roof."""
    x1, y0, y1, z = s.SACRISTY; c = 34.0
    with at(g*x1, 0, 1 if g > 0 else 3):
        W = (y0, y1) if g > 0 else (-y1, -y0); o = arch(g*c, .62, 1.45, 5.10, 20); wall(*W, 1.45, z, 0., [o], seed=80); carve.edge(o, [(.0015, -.20), (.0015, 0)], 0., tone=tone(.95)); m.flat(m.grow(o, .006), -.19, tone=tone(1.0)); q.band(q.half(g*c, .98, 5.10), q.half(g*c, .84, 5.10), 0., .16); q.rays(g*c, 5.10, .70, .84, 13, 0., .10)
        for h in (-1, 1): q.shaft(g*c + h*.80, .03, 1.5, 4.86, .12, .40, 3.4); box(g*c + h*.80 - .24, g*c + h*.80 + .24, -.02, .24, 4.84, 5.06, tone=tone(), bevel=.015)
        [q.cross_mark(g*c + 1.75*g, 5.6)]; a, b = W; k = g*c
        for u0, u1 in ((a, k - 1.05), (k + 1.05, b)): moulding([(u0, 0.), (u1, 0.)], [(0, 4.34), (.05, 4.36), (.07, 4.42), (.11, 4.44), (.115, 4.51), (0, 4.55)]) if u1 - u0 > .2 else None
    with at(0, y1, 2):
        a, b = sorted((-g*h_ for h_ in (3.9, x1))); u = -g*5.85; o = arch(u, .42, 3.10, 5.35, 18); wall(a, b, 1.45, z, 0., [o], seed=81); carve.edge(o, [(.0015, -.26), (.0015, 0)], 0., tone=p.DARKER); q.dark_window(o, -.2, cols=(.5,), bars=(.7,), frame=.06, sash=.05, kind=p.PANES); q.band(q.half(u, .72, 5.35), q.half(u, .50, 5.35), 0., .12); moulding([(u - .72, 0.), (u + .72, 0.)], [(0, 2.92), (.12, 2.94), (.15, 3.04), (0, 3.08)])
        for u0, u1 in ((a, u - .75), (u + .75, b)): moulding([(u0, 0.), (u1, 0.)], [(0, 4.34), (.05, 4.36), (.07, 4.42), (.11, 4.44), (.115, 4.51), (0, 4.55)])
    R = [(g*3.9, y1), (g*x1, y1), (g*x1, y0)]; R = R if g < 0 else R[::-1]; L = loop(R); moulding(L, [(0, z - .30), (.05, z - .28), (.08, z - .16), (.18, z - .10), (.22, z), (.22, z + .05), (0, z + .08)], wet=.2); moulding(L, [(-.02, 1.25), (.10, 1.255), (.15, 1.28), (.18, 1.34), (.18, 1.40), (.14, 1.47), (.07, 1.52), (.05, 1.56), (0, 1.575)]); painted.skin(R, [(-.004, -3., STONE*.8), (-.004, 1.3, STONE*.62)])
    for ctx, l in legs(R):
        with ctx: rough(0, l, -.05, 1.27, .0, seed=3)
    metal = q.GREEN; e = x1 + .24; yb = y1 + .24; zt = z + .08; P = lambda x, y, z_: (g*x, -y, z_); A, B, C, D, E = P(e, y0, zt), P(e, yb, zt), P(3.9, yb, zt), P(5.9, y0, 7.85), P(3.9, y1 - 1.9, 7.85)
    F = P(5.9, y1 - 1.7, 7.75); face([A, B, F, D], (g, 0, 1.), 'HeroPaint', metal); face([B, C, P(3.9, y1 - 1.7, 7.75), F], (0, -1., 1.), 'HeroPaint', metal); face([D, F, P(3.9, y1 - 1.7, 7.75), P(3.9, y0, 7.85)], (0, 0, 1.), 'HeroPaint', metal*.95); tube([B, F], .04, 6, 'HeroPaint', metal*.9)
    side = [(e, y0), (e, yb), (3.9, yb)]
    for a, b, o in ((side[0], side[1], (g, 0, 0)), (side[1], side[2], (0, -1., 0))): face([P(*a, zt - .06), P(*b, zt - .06), P(*b, zt), P(*a, zt)], o, 'HeroPaint', metal*.8)
    s2 = [(e - .10, y0), (e - .10, yb - .10), (3.9, yb - .10)]; [face([P(*a, zt - .06), P(*b, zt - .06), P(*b_, zt - .06), P(*a_, zt - .06)], (0, 0, -1.), 'HeroPaint', metal*.6) for a, b, a_, b_ in zip(side, side[1:], s2, s2[1:])]
    # the stair to the blind door
    n = 5; x2 = x1 + 1.25; box(*sorted((g*(x1 - .1), g*x2)), -(c + .945), -(c - .95), -3., 1.42, tone=STONE*.7, bevel=0)
    for i in range(1, 8): zz = 1.42 - i*.178; box(*sorted((g*(x1 - .1), g*(x2 - .02))), -(c - .95 - .26*(i - 1) + .02), -(c - .95 - .26*i), -3., zz, tone=STONE*.7*(1 + .03*(i % 2)), bevel=0)
    with at(g*x2, 0, 1 if g > 0 else 3): a, b = sorted((g*(c - .95 - 1.82), g*(c + .95))); t = lambda u: min(1.416, 1.416 - .685*max(c - .95 - g*u, 0)); O = [(a, -3.), (b, -3.), (b, t(b)), (g*(c - .95), 1.416), (a, t(a))]; m.solid(O, -.06, .036, tone=STONE*.7); rough(a, b, -.05, 1.40, .04, t, 9)
    from hall import stone_rail
    stone_rail([(g*(x2 - .06), c - .95, 1.42), (g*(x2 - .06), c + .95, 1.42)], .80); stone_rail([(g*(x2 - .06), c - 2.77, .20), (g*(x2 - .06), c - .95, 1.42)], .80); stone_rail([(g*(x1 + .16), c + .95, 1.42), (g*(x2 - .06), c + .95, 1.42)], .80)


def apse():
    A = [(x, y) for x, y in s.APSE]; R = A                                   # against the clock, from the right side round the back to the left
    painted.skin(R, [(-.004, -3., STONE*.8), (-.004, 1.3, STONE*.62)]); C = loop(R); z = 7.0
    for i, (ctx, l) in enumerate(legs(R)):
        with ctx:
            rough(0, l, -.05, 1.27, .0, seed=4); o = arch(l/2, .42, 3.20, 5.40, 18); win = 0 < i < 4; wall(0, l, 1.45, z, 0., [o] if win else [], seed=90 + i)
            if win: carve.edge(o, [(.0015, -.26), (.0015, 0)], 0., tone=p.DARKER); q.dark_window(o, -.2, cols=(.5,), bars=(.7,), frame=.06, sash=.05, kind=p.PANES); q.band(q.half(l/2, .72, 5.40), q.half(l/2, .50, 5.40), 0., .12); moulding([(l/2 - .72, 0.), (l/2 + .72, 0.)], [(0, 3.0), (.12, 3.02), (.15, 3.12), (0, 3.18)])
            for a, b in ((0, l/2 - .76), (l/2 + .76, l)) if win else ((0, l),): moulding([(a, 0.), (b, 0.)], [(0, 4.34), (.05, 4.36), (.07, 4.42), (.11, 4.44), (.115, 4.51), (0, 4.55)]) if b - a > .1 else None
    moulding(C, [(-.02, 1.25), (.10, 1.255), (.15, 1.28), (.18, 1.34), (.18, 1.40), (.14, 1.47), (.07, 1.52), (.05, 1.56), (0, 1.575)]); moulding(C, [(0, z - .30), (.05, z - .28), (.08, z - .16), (.18, z - .10), (.22, z), (.22, z + .05), (0, z + .08)], wet=.2)
    from hall import offset
    E = offset(A, .25); t = (0., 38.24, 8.35)
    for a, b in zip(E[:-1], E[1:]): n = np.array([b[1] - a[1], -(b[0] - a[0])]); face([(a[0], -a[1], z + .08), (b[0], -b[1], z + .08), (t[0], -t[1], t[2])], (n[0], -n[1], 3.), 'HeroPaint', q.GREEN); face([(a[0], -a[1], z), (b[0], -b[1], z), (b[0], -b[1], z + .08), (a[0], -a[1], z + .08)], (n[0], -n[1], 0), 'HeroPaint', q.GREEN*.8)
    I = offset(A, .15); [face([(a[0], -a[1], z), (b[0], -b[1], z), (d[0], -d[1], z), (c[0], -c[1], z)], (0, 0, -1.), 'HeroPaint', q.GREEN*.6) for a, b, c, d in zip(E[:-1], E[1:], I[:-1], I[1:])]
    for a in E[1:-1]: tube([(a[0], -a[1], z + .10), (t[0], -t[1], t[2] + .02)], .04, 6, 'HeroPaint', q.GREEN*.9)


def build(): bell_tower(); dome(); sacristy(1); sacristy(-1); apse()
