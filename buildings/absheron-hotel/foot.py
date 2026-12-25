"""The foot: a stone body under the tower, the glass hall towards the square with its bent canopy, the low shops, the forecourt with the doors."""
import numpy as np
import shape as S
import curtain as cw
from curtain import unit
from flat import UP, Side, quad, poly, wall, rim, block, box
from tower import STONE, EDGE, RAIL, STEEL, ribbon, tone, balcony, glazing, normals

LOW, BRONZE, FELT = S.LOW, (.13, .125, .12), (.33, .325, .31)


def glass(s, a0, a1, Z, d, wide=1.3, kind='room', t=.95, bar=.05, out=.07, last=True):
    n = max(1, round((a1 - a0)/wide)); W = (a1 - a0)/n; w = cw.flat_wall((s(a0, Z[0], d), s(a1, Z[0], d), s(a1, Z[-1], d), s(a0, Z[-1], d)), s.n)
    for a, b in zip(Z[:-1], Z[1:]): cw.panes(w, W, a, b, kind=kind, tilt=.0025, tone=(t*cw.rng.uniform(.92, 1.05),)*3)
    for i in range(n + 1 if last else n): block(s, a0 + i*W - bar/2, a0 + i*W + bar/2, Z[0], Z[-1], d - .04, d + out, 'Frame', STEEL, skip='tb')
    for z in Z: block(s, a0, a1, z - .035, z + .035, d - .04, d + out + .012, 'Frame', STEEL, skip='lr')


def rail(s, a0, a1, z, d, h=1.1):
    n = max(1, round((a1 - a0)/1.35)); W = (a1 - a0)/n
    for i in range(n): c = np.array(RAIL)*cw.rng.uniform(.85, 1.2); block(s, a0 + i*W + .015, a0 + (i + 1)*W - .015, z + .05, z + h, d - .016, d, 'Rail', c, back=True); block(s, a0 + i*W - .03, a0 + i*W + .03, z - .02, z + .32, d - .05, d + .03, 'Frame', (.32, .33, .33), back=True)


def body():
    x0, x1, y0, y1 = S.BODY; z = S.BODY_Z; B = S.BOX_Y; K = -29.9; r = cw.rng
    for y, m in ((y0, -1), (y1, 1)):                                    # the stone at both ends, and its side towards the lane, where the round glass begins
        s = Side((x0, y), (x1, y)) if m < 0 else Side((x1, y), (x0, y)); wall(s, 0, s.L, LOW, z, 0., (), 'Stone', STONE); e = Side((x1, y), (x1, m*30.)) if m < 0 else Side((x1, m*30.), (x1, y)); wall(e, 0, e.L, LOW, z, 0., (), 'Stone', STONE)
        c = Side((x1, -30.), (x1, -20.)) if m < 0 else Side((x1, 20.), (x1, 30.)); wall(c, 0, c.L, S.DECK_A - .5, z, 0., (), 'Stone', STONE)
    c = Side((x1, -20.), (x1, 20.)); wall(c, 0, c.L, S.DECK_A - .5, z, 0., (), 'Stone', STONE)
    lane()
    w = Side((x0, y1), (x0, y0)); wall(w, 0, w.L, LOW, z, 0., (), 'Stone', STONE)                                                                        # towards the square: plain on both sides of the hall
    cw.top([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], z - .35, 'Roof', FELT, size=4.8)
    for j, (a, b) in enumerate((((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0)))): c = Side(a, b); block(c, .0, c.L, z - .001 - .004*j, z + .06 + .005*j, -.38, .03, 'Stone', np.array(STONE)*1.05, back=True); quad([c(.35, z - .35, -.36), c(c.L - .35, z - .35, -.36), c(c.L - .35, z, -.36), c(.35, z, -.36)], -c.n, 'Stone', STONE)
    # the upper step at both corners, with a grille
    for q0, q1, m in ((y0 + 1.1, -30.4, -1), (30.4, y1 - 1.1, 1)): box(x0 + .9, x1 - 1., q0, q1, z - .36, S.TIER_Z, 'Stone', STONE); f = Side((x0 + .9, q0), (x1 - 1., q0)) if m < 0 else Side((x1 - 1., q1), (x0 + .9, q1)); a = 5.2 if m < 0 else f.L - 9.4; block(f, a, a + 4.2, z + .45, S.TIER_Z - .3, 0., .03, 'Dark', (.05, .05, .05)); [block(f, a, a + 4.2, u, u + .08, .03, .09, 'Frame', (.33, .31, .29)) for u in np.arange(z + .5, S.TIER_Z - .35, .17)]


def lane():
    """The foot behind the stone: round glass on two floors between two pale slabs, and the stone wall towards the lane with its gates."""
    A, B, X, Y = S.DECK_A, S.DECK_B, S.LANE_X, S.STONE_Y; F = S.FOOT_GLASS
    for s in (-1, 1):
        balcony(s, A, S.FOOT, (S.ROUND[0] - .2, S.ROUND[1] - .2), thick=.6); balcony(s, B, S.FOOT, (F[0] - .2, F[1] - .2), rail=False, thick=.6); glazing(s, B - .03, A - .25, F, doors=1); glazing(s, 3.2, B - .25, F, doors=1, t=.8); glazing(s, .02, 3.2, F, doors=9, t=.8)
        G = S.end(s, F, 61); N = normals(G); ribbon(G, LOW, G, .06, 'Dark', (.03, .03, .03), np.column_stack([N, N[:, 0]*0])); x = float(G[-1][0]); y = s*(Y - .004); quad([(X - .5, y, LOW), (x, y, LOW), (x, y, A - .02), (X - .5, y, A - .02)], (0, -s, 0), 'Stone', STONE); cw.strip([(x, y, LOW), (x, y, A - .3)], [[1, 0, 0]]*2, [[0, 1, 0]]*2, ((-.06, .05), (-.05, .05)), tone=STEEL)
        # planting behind a low stone wall, in one piece from the stone to the lane
        O = np.array([(-20., s*47.2), (-8., s*47.4), (4., s*47.2), (13., s*45.8), (20.5, s*43.4)]); h, w = 1.05, .35; t = unit(np.diff(O, axis=0)); m = s*np.stack([-t[:, 1], t[:, 0]], 1); M = unit(np.vstack([m[:1], m[:-1] + m[1:], m[-1:]])); I = O - M*w; I[0, 0], I[-1, 0] = -20., 20.5
        f = np.column_stack([M, M[:, 0]*0]); ribbon(O, LOW, O, h, 'Stone', STONE, f, size=4.8); ribbon(O, h, I, h, 'Stone', STONE, UP, size=4.8); ribbon(I, LOW, I, h, 'Stone', STONE, -f, size=4.8)
        for k, y1, d in ((0, 34., 1), (-1, 32.8, -1)):                  # its two short ends
            x = O[k][0]; yo, yi, yj = O[k][1], I[k][1], float(np.interp(x + d*w, *I.T)); quad([(x, s*y1, LOW), (x, yo, LOW), (x, yo, h), (x, s*y1, h)], (-d, 0, 0), 'Stone', STONE, size=4.8); quad([(x, s*y1, h), (x, yi, h), (x + d*w, yj, h), (x + d*w, s*y1, h)], UP, 'Stone', STONE, size=4.8); quad([(x + d*w, s*y1, LOW), (x + d*w, yj, LOW), (x + d*w, yj, h), (x + d*w, s*y1, h)], (d, 0, 0), 'Stone', STONE, size=4.8)
        G = S.end(s, (F[0] - .4, F[1] - .4), 80); G = G[(G[:, 0] > -19.8) & (G[:, 0] < 20.3)]; q = np.concatenate([I*[.99, 1.] + [0, s*.1], G[::-1]]); cw.top(q if s < 0 else q[::-1], h - .45, 'Dark', (.045, .036, .026))
        for p, q in zip(O[:-1], O[1:]):
            c = Side(p, q) if s < 0 else Side(q, p); a = .5
            while a < c.L - 1.2: l = cw.rng.uniform(.9, 1.7); [hedge(c, a, min(a + l, c.L - .5), h - .6, h + cw.rng.uniform(.15, .75) + g, -1.7 - g*3, -.42 - g*3) for g in (0., .5)]; a += l
    e = Side((X, -Y), (X, Y)); H = [(1.6 + 8.2*i, 6.8 + 8.2*i, 0., 4.) for i in range(5)] + [(1.6 + 8.2*i, 6.8 + 8.2*i, 5.4, 8.) for i in range(5)] + [(1.6 + 8.2*i, 6.8 + 8.2*i, 9.4, 13.2) for i in range(5)]; wall(e, 0, e.L, LOW, A, 0., H, 'Stone', STONE)
    for i, h in enumerate(H):
        rim(e, h, 0., -.4, 'Stone', np.array(STONE)*.8, skip=(2,) if i < 5 else ())
        if i in (1, 3): poly(e, [(h[0], 0), (h[1], 0), (h[1], 4.), (h[0], 4.)], -.35, 'Dark', (.02, .02, .022)); [poly(e, [(h[0], q), (h[1], q), (h[1], q + .46), (h[0], q + .46)], -.33, 'Frame', tone((.30, .31, .31))) for q in np.arange(0, 3.9, .5)]
        else: glass(e, h[0], h[1], [h[2] + .05, h[2] + (3. if i < 5 else 1.3), h[3]], -.35, wide=1.35)
        if i < 5: poly(e, [(h[0], LOW), (h[1], LOW), (h[1], .05), (h[0], .05)], -.36, 'Dark', (.03, .03, .03)); quad([e(h[0], 0, 0), e(h[1], 0, 0), e(h[1], 0, -.4), e(h[0], 0, -.4)], UP, 'Stone', STONE)
    cw.top([(S.STONE_E - .3, -Y), (X, -Y), (X, Y), (S.STONE_E - .3, Y)], A, 'Stone', STONE)


def hall():
    """The glass hall: a bent front, straight sides, a floor plate with a rail, a canopy that reaches over it."""
    y0, y1 = S.BOX_Y; z0, z1 = S.BOX_Z0, S.BOX_Z1; Y = np.linspace(y1, y0, 9); X = S.box_x(Y); x0 = S.BODY[0]
    for a, b, c, d in zip(X[:-1], Y[:-1], X[1:], Y[1:]): s = Side((a, b), (c, d)); glass(s, 0, s.L, [z0, z0 + 3.6, z0 + 7.2, z1], 0., t=.9, last=d == Y[-1])
    for s in (Side((X[-1], y0), (x0, y0)), Side((x0, y1), (X[0], y1))): m = min(s.L, 9.); a = 0 if s.n[1] < 0 else s.L - m; glass(s, a, a + m, [z0, z0 + 3.6, z0 + 7.2, z1], 0., t=.8); (wall(s, m, s.L, z0, z1, 0., (), 'Stone', STONE) if s.n[1] < 0 else wall(s, 0, a, z0, z1, 0., (), 'Stone', STONE)) if s.L > 9.05 else None
    for x, y in ((X[-1], y0), (X[0], y1)): cw.strip([(x, y, z0), (x, y, z1)], [[1, 0, 0]]*2, [[0, 1, 0]]*2, ((-.09, .09), (-.09, .09)), tone=(.35, .36, .37), caps=False)
    # floor plate
    q0, q1 = -28.6, 32.2; Y = np.linspace(q0, q1, 33); D = np.stack([S.bow(S.DECK, Y), Y], 1); f = np.tile([-1., 0, 0], (33, 1)); a, b = 7.95, z0; ribbon(D, a, D, b, 'Stone', STONE, f, size=4.8); back = np.stack([np.full(33, x0), Y], 1); ribbon(D, b, back, b, 'Roof', np.array(FELT)*1.2, UP); ribbon(D, a, back, a, 'White', np.array(EDGE)*.8, -UP)
    for y, i, m in ((q0, 0, -1), (q1, -1, 1)): c = Side((D[i][0], y), (x0, y)) if m < 0 else Side((x0, y), (D[i][0], y)); poly(c, [(0, a), (c.L, a), (c.L, b), (0, b)], 0., 'Stone', STONE); rail(c, .1, c.L - .1, b, -.12)
    for p, q in zip(D[::-1][:-1:4], D[::-1][4::4]): c = Side(p, q); rail(c, .05, c.L - .05, b, -.12)
    # canopy
    q0, q1 = -29.9, 35.4; Y = np.linspace(q0, q1, 41); C = np.stack([S.bow(S.CANOPY, Y), Y], 1); f = np.tile([-1., 0, 0], (41, 1)); a, b = S.BOX_Z1 + .02, S.CANOPY_Z; ribbon(C, a + .14, C, b, 'White', EDGE, f); I = C + [.6, 0]; ribbon(C, a + .14, I, a, 'White', np.array(EDGE)*.85, -UP + f*.2); xe = -22.; back = np.stack([np.full(41, xe), Y], 1); ribbon(I, a, np.stack([np.full(41, x0 + .5), Y], 1), a, 'White', (.60, .585, .555), -UP); ribbon(C, b, back, b, 'Roof', FELT, UP, size=4.8)
    for y, i, m in ((q0, 0, -1), (q1, -1, 1)): c = Side((C[i][0], y), (xe, y)) if m < 0 else Side((xe, y), (C[i][0], y)); poly(c, [(0, a + .14), (.6, a), (c.L, a), (c.L, b), (0, b)] if m < 0 else [(0, a), (c.L - .6, a), (c.L, a + .14), (c.L, b), (0, b)], 0., 'White', EDGE)


def under():
    """Stone between the roof of the body and the canopy."""
    box(S.BODY[0] + .06, -22.4, -29.8, 35.3, S.BODY_Z - .4, S.BOX_Z1 + .05, 'Stone', STONE)


def shops():
    """The low wing towards the avenue with its shops, its plain counterpart inland, and the terraces on their roofs."""
    z = S.WING_Z; x0, x1 = S.WING_X, S.BODY[0]; r = cw.rng
    for m in (-1, 1):
        yo, yi = m*42.3, m*S.WING_Y; xw = x0 if m < 0 else -62.; s = Side((xw, yo), (x1, yo)) if m < 0 else Side((x1, yo), (xw, yo)); H = [(a - xw, b - xw, 0., 3.15) for a, b in S.SHOPS] if m < 0 else [(4. + 6.*i, 7.6 + 6.*i, 0.9, 3.15) for i in range(4)]; wall(s, 0, s.L, LOW, z, 0., H, 'Stone', STONE)
        for i, h in enumerate(H):
            rim(s, h, 0., -.55, 'Stone', np.array(STONE)*.8, skip=(2,) if m < 0 else ())
            if m < 0 and i == 4: poly(s, [(h[0], LOW), (h[1], LOW), (h[1], h[3]), (h[0], h[3])], -.55, 'Dark', (.06, .052, .045))
            else: glass(s, h[0], h[1], [max(.12, h[2]), h[3]], -.5, wide=1.8, t=1.1, bar=.07)
            if m < 0: poly(s, [(h[0], LOW), (h[1], LOW), (h[1], .13), (h[0], .13)], -.49, 'Dark', (.04, .04, .04)); quad([s(h[0], 0, 0), s(h[1], 0, 0), s(h[1], 0, -.55), s(h[0], 0, -.55)], UP, 'Stone', STONE)
        w = Side((xw, yi), (xw, yo)) if m < 0 else Side((xw, yo), (xw, yi)); wall(w, 0, w.L, LOW, z, 0., (), 'Stone', STONE); c = Side((x1, yi), (xw, yi)) if m < 0 else Side((xw, yi), (x1, yi)); G = [(2.5 + 6.4*i, 7.1 + 6.4*i, 0., 3.4) for i in range(int((c.L - 3)/6.4))]; wall(c, 0, c.L, LOW, z, 0., G, 'Stone', STONE)
        for h in G: rim(c, h, 0., -.5, 'Stone', np.array(STONE)*.8, skip=(2,)); glass(c, h[0], h[1], [.05, 2.6, 3.4], -.45); poly(c, [(h[0], LOW), (h[1], LOW), (h[1], .06), (h[0], .06)], -.45, 'Dark', (.03, .03, .03)); quad([c(h[0], 0, 0), c(h[1], 0, 0), c(h[1], 0, -.5), c(h[0], 0, -.5)], UP, 'Stone', STONE)
        lo, hi = sorted((yo, yi)); cw.top([(xw, lo), (x1, lo), (x1, hi), (xw, hi)], z - .95, 'Roof', np.array(FELT)*1.3, size=4.8)
        for j, q in enumerate((s, w, c)): block(q, 0, q.L, z, z + .08 + .005*j, -.42, .04, 'Stone', np.array(STONE)*1.05, back=True); quad([q(.3, z - .95, -.40), q(q.L - .3, z - .95, -.40), q(q.L - .3, z, -.40), q(.3, z, -.40)], -q.n, 'Stone', STONE)
        a = .5
        while a < s.L - 1.6: l = r.uniform(.8, 1.5); hedge(s, a, a + l, z - .9, z + r.uniform(.25, .55), -1.35, -.46); a += l
        # the restaurant under the hall: dark glass between posts, and a few steel frames for sun sails, without the sails
        b = Side((S.bow(S.DECK, 0.) + 3.6, m*(24.5 if m < 0 else 26.)), (x1, m*(24.5 if m < 0 else 26.))) if m < 0 else Side((x1, m*26.), (S.bow(S.DECK, 0.) + 3.6, m*26.)); glass(b, 0, b.L, [z - .95, z + 1.6, 7.96], 0., t=.75); 
        e = Side((S.bow(S.DECK, 0.) + 3.6, m*(S.WING_Y + .07)), (S.bow(S.DECK, 0.) + 3.6, m*26.)) if m > 0 else Side((S.bow(S.DECK, 0.) + 3.6, -S.WING_Y - .07), (S.bow(S.DECK, 0.) + 3.6, -24.5)); e = e if e.n[0] < 0 else Side(tuple(e(e.L, 0)[:2]), tuple(e.p[:2])); glass(e, 0, e.L, [z - .95, z + 1.6, 7.96], 0., t=.75)
        if m < 0:
            for x in (-66., -60.4, -54.8, -49.2, -43.6, -38.): cw.strip([(x, -40.6, z - .95), (x, -40.6, z + 2.455)], [[1, 0, 0]]*2, [[0, 1, 0]]*2, ((-.04, .04), (-.04, .04)), tone=(.6, .6, .59))
            cw.strip([(-66., -40.6, z + 2.5), (-38., -40.6, z + 2.5)], [UP]*2, [[0, 1, 0]]*2, ((-.04, .04), (-.04, .04)), tone=(.6, .6, .59))


def hedge(s, a0, a1, z0, z1, d0, d1):
    """A low plant: a rough block of leaves."""
    r = cw.rng; A, D = np.linspace(a0, a1, 6), np.linspace(d0 - r.uniform(0, .08), d1 - r.uniform(0, .08), 4); g = np.array([.040, .058, .020])*r.uniform(.7, 1.4); T = [[s(A[i], z1 - r.uniform(0, .20) - (.10 if j in (0, 3) else 0), D[j]) for j in range(4)] for i in range(6)]
    for i in range(5):
        for j in range(3): quad([T[i][j], T[i + 1][j], T[i + 1][j + 1], T[i][j + 1]], UP, 'Dark', g*r.uniform(.7, 1.4))
        for j, f in ((0, -s.n), (3, s.n)): quad([s(A[i], z0, D[j]), s(A[i + 1], z0, D[j]), T[i + 1][j], T[i][j]], f, 'Dark', g*r.uniform(.6, 1.2))
    for i, f in ((0, -s.u), (5, s.u)):
        for j in range(3): quad([s(A[i], z0, D[j]), s(A[i], z0, D[j + 1]), T[i][j + 1], T[i][j]], f, 'Dark', g*r.uniform(.6, 1.2))


def doors():
    """The way in under the hall: glass across the forecourt, four round pillars, a flat glass canopy."""
    x = S.bow(S.DECK, 0.) + 3.6; y = S.WING_Y; s = Side((x, y), (x, -y)); glass(s, 0, s.L, [.04, 3.0, 5.6, 7.96], 0., wide=1.5, t=1.1, bar=.07); poly(s, [(0, LOW), (s.L, LOW), (s.L, .05), (0, .05)], 0., 'Dark', (.03, .03, .03))
    for q in (-13.5, -5., 5., 13.5): k = np.linspace(0, 2*np.pi, 25)[:-1]; o = np.stack([np.cos(k), np.sin(k)], 1); P = o*.55 + [x - 2.2, q]; R = np.concatenate([P, P[:1]]); f = np.concatenate([o, o[:1]]); ribbon(R, LOW, R, 7.96, 'Stone', STONE, np.column_stack([f, f[:, 0]*0]), size=4.8)
    c = Side((x, 4.5), (x, -4.5)); block(c, 0, c.L, 3.72, 3.78, 0., 6.5, 'Rail', (.15, .22, .21)); [block(c, a - .06, a + .06, 3.46, 3.715, 0., 6.36, 'Frame', (.5, .5, .5), skip='t') for a in np.linspace(.2, 8.8, 6)]; [block(c, 0, c.L, 3.52, 3.715, d - .05, d + .05, 'Frame', (.5, .5, .5), skip='t') for d in (3.2, 6.35)]
    for a in (.3, 8.7): cw.strip([c(a, LOW, 6.1), c(a, 3.5, 6.1)], [c.u]*2, [c.n]*2, ((-.07, .07), (-.07, .07)), tone=(.5, .5, .5))


def build(): body(); hall(); under(); shops(); doors()
