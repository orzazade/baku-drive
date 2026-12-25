"""Baku State Circus: a drum of forty bays between leaning concrete fins, five of them open to the street in three layers,
walls of coloured concrete rings beside them, high blue windows further round, and a ribbed dome with a crown of eight hoods."""
from base import *
N, STEP = 40, tau/40
R, IN = 29.75, 28.2                                    # face of the wall, back of a loggia
concrete, pale, buff, blue_, dark_ = 'c3c2bc', 'd2d2cd', 'cbc3ae', paint('2b4a94'), '23262a'
RIM, SKIRT, FIN = 11.6, 8.4, 10.2                      # top of the wall, foot of the solid band, top of a fin

def fin(a):
    """Deep at the top, thin at the foot, cut off slanting."""
    with tangent(R, a):
        w = .23; p = [(0, FOOT), (-.75, FOOT), (-.8, 0), (-1.42, FIN - .55), (-1.25, FIN), (.1, FIN + .55), (.1, FOOT)]     # (y, z)
        m.face(pale, *[(-w, y, z) for y, z in p]); m.face(pale, *[(w, y, z) for y, z in p[::-1]])
        for (y, z), (v, t) in zip(p[1:5], p[2:6]): m.face(pale, (-w, y, z), (w, y, z), (w, v, t), (-w, v, t))
        rod(steel('4a5058'), (0, -.28, FIN + .3), (0, -.28, RIM + 3.1), .045, 5)

def skirt(a, b, vents):
    """The blank concrete band under the roof, leaning out a little to its foot, with a row of small grilles in every other bay."""
    lo, hi = R + .42, R + .12
    if not vents: ring_wall(concrete, lo, hi, SKIRT, RIM - .25, a, b, 2)
    else:
        z0, z1 = 10.15, 10.62; f = lambda z: lo + (hi - lo)*(z - SKIRT)/(RIM - .25 - SKIRT); c, d = a + STEP*.14, b - STEP*.14
        ring_wall(concrete, lo, f(z0), SKIRT, z0, a, b, 2); ring_wall(concrete, f(z1), hi, z1, RIM - .25, a, b, 2)
        for p, q in ((a, c), (d, b)): ring_wall(concrete, f(z0), f(z1), z0, z1, p, q)
        for i in range(9):
            p, q = c + (d - c)*i/9, c + (d - c)*(i + 1)/9; r = f(z0) - (.05 if i % 2 == 0 else .3)
            ring_wall('6f6a5e' if i % 2 == 0 else 'a49c88', r, r, z0, z1, p, q)
            for s, w in ((p, 0), (q, 1)):
                e = (at(r, s, z0), at(f(z0), s, z0), at(f(z1), s, z1), at(r, s, z1)); m.face(concrete, *(e[::-1] if w == 0 else e))
        ring_flat(concrete, f(z0) - .3, f(z0), z0, z0, c, d, 2); ring_flat(concrete, f(z1) - .3, f(z1), z1, z1, c, d, 2, True)
    for j in range(9):                                                 # rain has run down the band
        t = a + (b - a)*(.1 + .8*((j*37 + int(a*991)) % 97)/97); g = .0012 + .0021*((j*5) % 4)/3; z = RIM - .3; e = z - .5 - 2.2*((j*29) % 10)/10; f = lambda z: lo + (hi - lo)*(z - SKIRT)/(RIM - .25 - SKIRT) + .006
        if not vents or t < a + STEP*.13 or t > b - STEP*.13 or j % 2: e = max(e, 10.65) if vents and a + STEP*.13 < t < b - STEP*.13 else e; ring_wall(('bfbdb6', 'c0beb6', 'bcbab1')[j % 3], f(e), f(z), e, z, t - g*(.4 if j % 2 else 1), t + g)
    ring_wall(buff, R + .16, R + .16, RIM - .25, RIM, a, b, 2); ring_flat(buff, R - .5, R + .16, RIM, RIM, a, b, 2); ring_flat(buff, R + .1, R + .16, RIM - .25, RIM - .25, a, b, 2, True)
    ring_flat(concrete, IN, lo, SKIRT, SKIRT, a, b, 2, True)

def band_(a, b, z0, z1):
    """A parapet with a sloping top: short upright face, then it leans back."""
    r = R + .62; ring_wall(buff, r, r, z0, z0 + .42, a, b, 2); ring_wall(buff, r, R - .12, z0 + .42, z1, a, b, 2)
    ring_flat(concrete, IN - 4., r, z0, z0, a, b, 2, True); ring_flat(buff, IN, R - .12, z1, z1, a, b, 2)

POSTER = ('3a62a8', 'c7912f', '9c3b2e', '3f6fc0', '7b4a2c')
def loggia(i, a, b):
    """Open porch, a painted board above it, windows with blue frames on top."""
    w = 2*IN*tan(STEP/2)
    band_(a, b, 3., 4.); band_(a, b, 5.7, 6.7)
    with tangent(IN*cos(STEP/2), (a + b)/2):
        glazed(-w/2, w/2, 6.7, SKIRT, 0, 3, .72, pane_('8f9a9c'), blue_[0], .055)
        for s in (-.36, .1): quad('d9d4c6', w*s, w*(s + .22), 6.8, 7.85, -.05)
        quad(dark_, -w/2, w/2, 4., 5.7); c = POSTER[i % 5]          # the boards: only colours, no words
        slab(c, 0, -.02, 4.12, w*.94, 1.45, .06)
        for j in range(4):                                            # tents, balls and rays
            x = w*.94*((j + .5)/4 - .5) + .12*((j*7 + i*3) % 3 - 1); k = ('e9d9b0', 'd8553a', '7fb3dc', 'f0c04a', '4b7a48', 'f2efe6')[(j*2 + i) % 6]; y = -.09 - .004*j
            if (j + i) % 2: m.face(k, *[(x + .42*cos(tau*t/10), y, 4.85 + .42*sin(tau*t/10)) for t in range(10)]); m.face('2a2f3c', *[(x + .17*cos(tau*t/8), y - .004, 4.9 + .17*sin(tau*t/8)) for t in range(8)])
            else:
                for t in range(6): c = -.6 + .2*t; m.face((k, 'f2efe6')[t % 2], (x + c, y, 4.2), (x + c + .2, y, 4.2), (x, y, 5.45))
    d = 4.; w2 = 2*(IN - d)*tan(STEP/2)                               # the porch goes four metres in
    with tangent((IN - d)*cos(STEP/2), (a + b)/2):
        for s in (-1, 1): box('c8b68c', s*(w2/2 - .22), -.2, 0, .44, .4, 3., 'ub')
        glazed(-w2/2 + .44, w2/2 - .44, .05, 3., 0, 3, .75, pane_('2c3a42'), blue_[0], .06); quad('c8b68c', -w2/2, w2/2, 0, .05)
        for s in (-1, 1): quad('c8b68c', min(s*w2/2, s*(w2/2 - .44)), max(s*w2/2, s*(w2/2 - .44)), .05, 3.)
    ring_flat('8d8a82', IN - d, R + .95, .0, .0, a, b, 2)
    if i in (-2, 2): s = a if i == -2 else b; p = [at(IN - d, s, 0), at(R, s, 0), at(R, s, 3.), at(IN - d, s, 3.)]; m.face('cbbd98', *(p if i == 2 else p[::-1]))
    for s, left in ((a, 1), (b, 0)):                                  # side walls of the upper layers, behind the fins
        for z0, z1 in ((4., 5.7), (6.7, SKIRT)): p = [at(IN - .2, s, z0), at(R, s, z0), at(R, s, z1), at(IN - .2, s, z1)]; m.face(concrete, *(p[::-1] if left else p))

def rings(a, b):
    """Ten rows of concrete blocks with a round tube in each, white, pink and yellow in slanting lines, dark glass bricks between."""
    w = 2*R*tan(STEP/2) - .46; h = SKIRT/10; u = w/3.5; mid = (a + b)/2
    with tangent(R*cos(STEP/2) - .1, mid):
        quad(pane_('343a38'), -w/2 - .2, w/2 + .2, 0, SKIRT)
        for r in range(10):
            z = r*h + .02
            for i in range(-1, 5):
                x = -w/2 + u*(i + (.5 if r % 2 else 0)) + u*.25; c = ('e4e2da', 'd9b9b4', 'dfcf98', 'e4e2da', 'e4e2da')[(i + (r + 1)//2 + 5) % 5]
                x0, x1 = x - u*.42, x + u*.42
                l, q = max(x0, -w/2), min(x1, w/2)
                if q - l < .1: continue
                t = u*.1; f = -.16; p = [(l, z), (q, z), (min(q, x1 - t), z + h - .06), (max(l, x0 + t), z + h - .06)]
                m.face(c, *[(s, f, v) for s, v in p])
                for (s, v), (e, g) in zip(p, p[1:] + p[:1]): m.face(c, (s, 0, v), (e, 0, g), (e, f, g), (s, f, v))
                if x - .36 < -w/2 or x + .36 > w/2: continue
                n = 16; y, zc = f - .3, z + h/2 - .03; o = [(cos(tau*j/n), sin(tau*j/n)) for j in range(n)]
                for (p0, p1), (q0, q1) in zip(o, o[1:] + o[:1]):
                    A, B = .355, .265
                    m.face(c, (x + A*p0, y, zc + A*p1), (x + A*q0, y, zc + A*q1), (x + B*q0, y, zc + B*q1), (x + B*p0, y, zc + B*p1))
                    m.face(c, (x + A*p0, y, zc + A*p1), (x + A*p0, f, zc + A*p1), (x + A*q0, f, zc + A*q1), (x + A*q0, y, zc + A*q1))
                    m.face('6d5c50', (x + B*q0, y, zc + B*q1), (x + B*q0, f - .02, zc + B*q1), (x + B*p0, f - .02, zc + B*p1), (x + B*p0, y, zc + B*p1))
                m.face(dark_, *[(x + .265*p0, f - .02, zc + .265*p1) for p0, p1 in o])

def tall(a, b, back=False):
    """One window over three floors in a blue grid, or in the back a plain wall with three small windows."""
    w = 2*R*tan(STEP/2) - .46
    with tangent(R*cos(STEP/2) - .35, (a + b)/2):
        if back:
            quad(concrete, -w/2 - .25, w/2 + .25, 0, SKIRT)
            for z in (1.2, 4.1, 6.7): glazed(-1.2, 1.2, z, z + 1.35, -.03, 1, None, pane_('4a5a62'), blue_[0], .06); slab(pale, 0, 0, z - .16, 2.8, .14, .16)
            return
        quad(concrete, -w/2 - .25, w/2 + .25, 0, .35); quad(blue_, -w/2 - .25, w/2 + .25, .35, SKIRT)
        for i in range(4):
            for j in range(8):
                x, z = -w/2 + w*i/4, .4 + 8*j/8*.99; c = ('32444c', '2b3b43', '3b5058', '44565c')[(i*3 + j*5) % 4]
                quad(pane_(c), x + .06, x + w/4 - .06, z + .05, z + .95, -.04)
        box(blue_, 0, -.09, .35, .16, .14, SKIRT - .35, 'ub')

def dome():
    """A flat cap, seamed like metal sheets, from 11 m at the rim to 25 m under the crown."""
    S, top = 37.4, 25.; z = lambda r: top - S + sqrt(S*S - r*r); rr = [29.2, 27., 24., 20.5, 16.5, 12.5, 8.5, 4.5, 0]; n = 80
    roof = steel('bfc4c8')
    ring_flat('8f8d86', 29.1, R - .4, z(29.2) - .15, z(29.2) - .15, 0, tau, 80)
    ring_wall('8f8d86', 29.2, 29.2, z(29.2) - .15, z(29.2), 0, tau, 80)
    for p, q in zip(rr, rr[1:]):
        for i in range(n):
            a, b = tau*i/n, tau*(i + 1)/n; ring_flat(roof if (i*7 + int(p)) % 9 else steel('b4b9bd'), q, p, z(q), z(p), a, b)
            if q > 1:                                                 # the standing seam
                d = .07; f = lambda r, s, h: tuple(Vector(at(r, a)) + Vector((cos(a), sin(a), 0))*s*d + Vector((0, 0, z(r) + h)))
                m.face(steel('8b9298'), f(p, 1, .0), f(q, 1, .0), f(q, 0, .14), f(p, 0, .14)); m.face(steel('8b9298'), f(q, -1, .0), f(p, -1, .0), f(p, 0, .14), f(q, 0, .14))
    for i in range(8): hood(tau*i/8, 8.8, 5.7, 2.75, 5.6, z)            # the crown
    for i in (-4, 4, 16, 24): hood(STEP*i, 27.6, 2.6, 1.5, 3., z)
    lathe(steel('a9aeb2'), 0, 0, [(24.6, 2.2), (25.5, 2.), (25.7, .4)], 16); rod(steel('5a6066'), (0, 0, 25.6), (0, 0, 30.5), .06, 5)

def hood(a, r, w, h, deep, z):
    """Half a shell that opens outward and dies away into the roof behind."""
    n = 8; k = steel('c6cacd')
    with tangent(r, a):
        base = z(r) - .15; back = z(r - deep) + .05
        o = [(-w/2*cos(pi*i/n), h*sin(pi*i/n)) for i in range(n + 1)]
        for (x, v), (s, t) in zip(o, o[1:]):
            both(k, (x, -.35 - 1.*(v/h), base + v), (s, -.35 - 1.*(t/h), base + t), (0, deep, back), under='4c4f52')
            both(steel('dfe2e4'), (x*1.05, -.42 - 1.*(v/h), base + v*1.05), (s*1.05, -.42 - 1.*(t/h), base + t*1.05), (s*.93, -.36 - 1.*(t/h), base + t*.93), (x*.93, -.36 - 1.*(v/h), base + v*.93))
        m.face('2c2f31', *[(x*.8, .9, base + v*.75) for x, v in o[::-1]])

def build(ring):
    for i in range(-20, 20):
        a, b = STEP*(i - .5), STEP*(i + .5); j = abs(i)
        fin(a); skirt(a, b, i % 2)
        if j <= 2: loggia(i, a, b)
        elif j == 3 or j == 11: rings(a, b)
        else: tall(a, b, j > 11)
        ring_wall('a9a498', R + .95, R + .95, FOOT, 0, a, b, 2)
        if j > 2: ring_flat('a9a498', R - .8, R + .95, 0, 0, a, b, 2)
        ring_wall(steel('41464c'), R - .02, R - .02, RIM + .72, RIM + .78, a, b, 2); ring_flat(steel('41464c'), R - .08, R - .02, RIM + .78, RIM + .78, a, b, 2)     # a rail on the rim
        for s in (0, .5): x, y, _ = at(R - .05, a + STEP*s); rod(steel('41464c'), (x, y, RIM), (x, y, RIM + .75), .03, 4)
    m.face('a9a498', *[at(R + .95, -tau*i/80, FOOT) for i in range(80)])
    dome()
