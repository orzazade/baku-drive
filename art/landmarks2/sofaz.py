"""The tower of the State Oil Fund: a glass block between four free white posts, tied to it by short black arms, with four beams that meet over
the roof, on a round foot of white and glass bands. x runs along the avenue, y goes away from it. No name on it."""
from base import *

W, W2, W3 = paint('e4e1d9'), paint('d3cfc5'), paint('bdb8ac'); FR = paint('5c7584'); DARK = paint('2b3036'); ROOF = paint('9a9a96'); GR = paint('8b8d8c')
BLUE = [glaze(k) for k in ('6585a0', '6989a3', '62829d', '6e8da6', '67879f')]; SEA = [glaze(k) for k in ('527784', '567b88', '4e7380', '5b7f8b')]
R = 27.6; FOOT, F = 21., 3.87; NF = 20; TOP = FOOT + NF*F; CROWN = 110.; GX, GY = 13.2, 14.2

def band(k, r0, z0, r1, z1, n=72): ring_(k, r0, z0, r1, z1, n)

def glassface(w, plant=9):
    """One side of the block: a net of panes, two rows a storey; the ninth storey is the plant floor with dark grilles."""
    n = max(8, round(w/1.76)); u = w/n
    for j in range(NF):
        z = FOOT + j*F
        for i in range(n):
            x = -w/2 + u*i
            if j == plant:
                mid = abs(i + .5 - n/2) < n*.17; quad(BLUE[1] if mid else DARK, x, x + u, z + .3, z + F - .3, 0 if mid else .12)
                continue
            for a, b, q in ((0, 1.15, 0), (1.15, F, 1)): quad(BLUE[(i*3 + j*7 + q*2 + i*j) % 5], x, x + u, z + a, z + b)
        for a in (0, 1.15): slab(FR, 0, 0, z + a - .04, w, .08, .07)
    for i in range(n + 1): slab(FR, -w/2 + u*i, 0, FOOT, .07, TOP - FOOT, .1)
    z = FOOT + plant*F; slab(W, 0, 0, z - .1, w, .42, .3); slab(W, 0, 0, z + F - .32, w, .42, .3)
    for i in range(n*3):
        x = -w/2 + w*(i + .5)/(n*3)
        if abs(x) > w*.17: slab(W3, x, .12, z + .3, .07, F - .6, .08)
    slab(W, 0, 0, TOP, w + .3, 1.6, .35)

def build(ring):
    # the round foot
    n = 72; z0 = -3.
    rows = [(W2, 0., .8, .1), (None, .8, 6.2, -.35), (W, 6.2, 8.4, 0.), (None, 8.4, 12.1, -.3), (W, 12.1, 15.2, 0.), (None, 15.2, 18.6, -.3), (W, 18.6, FOOT, 0.)]
    band(GR, R + .3, z0, R + .3, .0, n); last = R + .3
    for k, a, b, d in rows:
        r = R + d; ring_(W3, last, a, r, a, n, flip=False) if last > r else ring_(W3, r, a, last, a, n, flip=True)
        if k: band(k, r, a, r, b, n)
        else:
            grid(lambda i, j: SEA[(i*5 + i//3) % 4], lambda t, v: (r*cos(t), r*sin(t), v), steps_(0, tau, 96), (a, b))
            for i in range(96):
                with frame(0, 0, tau*i/96):
                    with frame(0, -r): slab(FR, 0, 0, a, .09, b - a, .12)
            band(FR, r + .06, a, r + .06, a + .12, n); band(FR, r + .06, b - .12, r + .06, b, n)
        last = r
    for r, a, b in ((R + .06, 6.2, 6.35), (R + .06, 8.25, 8.4), (R + .06, 12.1, 12.25), (R + .06, 15.05, 15.2), (R + .12, FOOT - .3, FOOT)): band(W2, r, a, r, b, n); ring_(W2, r, b, R - .1, b, n); ring_(W3, R - .1, a, r, a, n)
    for i in range(48):                                                                              # the chain of links cut in the middle band
        with frame(0, 0, tau*i/48):
            with frame(0, -R - .02):
                p = [(-1.05, 0), (-.55, .55), (.55, .55), (1.05, 0), (.55, -.55), (-.55, -.55)]; q = [(x*.8, z*.74) for x, z in p]
                for a in range(6): b = (a + 1) % 6; fit(W3, [(p[a][0], -.03, 13.65 + p[a][1]), (p[b][0], -.03, 13.65 + p[b][1]), (q[b][0], -.03, 13.65 + q[b][1]), (q[a][0], -.03, 13.65 + q[a][1])], (0, -1, 0))
                m.face(W3, *[(1.8 + x*.3, -.03, 13.65 + z*.3) for x, z in p[::-1]])
    lid(ROOF, [((R - .4)*cos(tau*i/n), (R - .4)*sin(tau*i/n)) for i in range(n)], FOOT - .5); ring_(W2, R - .1, FOOT, R - .4, FOOT, n); ring_(W3, R - .4, FOOT - .5, R - .4, FOOT, n, flip=True)
    # the gate frame towards the avenue
    with frame(0, -R + .4):
        for x in (-4.6, 4.6): box(W, x, -1.1, -3, 1.5, 3.0, 3 + 8.9); box(W2, x, -1.1, 0, 1.7, 3.2, .5)
        box(W, 0, -1.1, 8.9, 10.7, 3.0, 1.9)
        for x in (-2.1, 2.1): box(W, x, -.9, -3, .8, 1.2, 3 + 8.9)
        quad(SEA[2], -3.85, 3.85, .2, 8.9, -.45); bars(FR, -3.85, 3.85, .2, 8.9, -.5, 6, 3, .1); quad(DARK, -1.2, 1.2, .2, 3., -.52)
        for i in range(3): box(GR, 0, -3.2 - .4*i, -3, 13 + i, 2.2, 3 + .18 - .16*i + .16, 'u')
    # the block
    for a, w, d in ((0, 2*GX, GY), (pi/2, 2*GY, GX), (pi, 2*GX, GY), (-pi/2, 2*GY, GX)):
        with frame(0, 0, a):
            with frame(0, -d): glassface(w)
    lid(ROOF, rect(-GX - .2, GX + .2, -GY - .2, GY + .2), TOP + 1.2)
    for a, w, d in ((0, 2*GX, GY), (pi/2, 2*GY, GX), (pi, 2*GX, GY), (-pi/2, 2*GY, GX)):
        with frame(0, 0, a): m.face(W2, (w/2 + .1, -d + .1, TOP + 1.2), (-w/2 - .1, -d + .1, TOP + 1.2), (-w/2 - .1, -d + .1, TOP + 1.6), (w/2 + .1, -d + .1, TOP + 1.6)); m.face(W, (-w/2 - .3, -d - .35, TOP + 1.6), (w/2 + .3, -d - .35, TOP + 1.6), (w/2 + .1, -d + .1, TOP + 1.6), (-w/2 - .1, -d + .1, TOP + 1.6))
    turned(lambda i: (DARK, DARK, W3)[i], [(TOP + 1.2, 8.8), (TOP + 4.6, 8.2), (TOP + 4.7, 9.), (TOP + 5.1, 9.)], 32)
    for i in range(32):
        with frame(0, 0, tau*i/32):
            with frame(0, -8.75): rod(W3, (0, -.05, TOP + 1.3), (0, .5, TOP + 4.6), .06, 4)
    turned(lambda i: W2 if i % 2 else W, [(TOP + 5.1, 6.2), (TOP + 6.6, 4.6), (TOP + 6.65, 4.), (CROWN + .4, 4.), (CROWN + .5, 4.2), (CROWN + 1, 4.2)], 32)
    rod(W3, (0, 0, CROWN), (0, 0, CROWN + 9), .12, 6)
    # four posts, their arms and the beams over the roof
    for sx in (-1, 1):
        for sy in (-1, 1):
            w, d = (2.4, 2.4) if sy < 0 else (1.7, 3.6); x, y = sx*(GX + 1.35 + w/2), sy*(GY + 1.3 + d/2) if sy < 0 else sy*(GY - .2 + d/2)
            box(W, x, y, FOOT - .5, w, d, CROWN - FOOT + .5)
            for j in range(1, 23): box(W3, x, y, FOOT + j*F - .02, w + .03, d + .03, .05)
            for j in range(0, NF, 2):
                z = FOOT + j*F + .3
                if j == 0: z += 1
                bar(DARK, (sx*(GX - .3), sy*(GY - 1.), z), (x - sx*w/2 + sx*.1, sy*(GY - 1.) if sy > 0 else y + 1., z), .5, .45)
                if sy < 0: bar(DARK, (sx*(GX - 1.), sy*(GY - .3), z), (x - sx*w/2 + sx*.5, y + d/2 - .1, z), .5, .45)
            a, b = Vector((x, y, 0)), Vector((sx*2.6, sy*2.9, 0)); s = (b - a).normalized(); o = Vector((-s.y, s.x, 0))*1.1; za, zb = (CROWN - 4.6, CROWN + .0), (CROWN - 6.6, CROWN - 2.4)
            p = [a - o, a + o, b + o, b - o]; low = [(*p[0].xy, za[0]), (*p[1].xy, za[0]), (*p[2].xy, zb[0]), (*p[3].xy, zb[0])]; up = [(*p[0].xy, za[1] - .03), (*p[1].xy, za[1] - .03), (*p[2].xy, zb[1]), (*p[3].xy, zb[1])]
            fit(W, up, (0, 0, 1)); fit(W3, low, (0, 0, -1)); fit(W, [low[0], low[3], up[3], up[0]], tuple(-o)); fit(W, [low[1], low[2], up[2], up[1]], tuple(o))
