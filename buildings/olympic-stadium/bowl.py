"""Everything below the skin: stands and field, the wall with the doors, the round terrace with its columns, the three ramps, gates, lamps, and the hull for cars."""
import numpy as np
import shape as sh, ring, mason
from ring import pol, turn, tubes, boxes, loft
from skin import CONCRETE, STEEL, DARK, METAL, WHITE
import curtain as cw

FIELD = 72., 96.                            # the hollow round the track: half width, half length


def front(a, grow=0.): c, s = np.abs(np.cos(np.radians(a))), np.abs(np.sin(np.radians(a))); return ((c/(FIELD[0] + grow))**2.2 + (s/(FIELD[1] + grow))**2.2)**(-1/2.2)


def stand(A, prof, seats, tone, closed):
    """prof(a) -> closed outline (radius, height); side number `seats` carries the seats. The shade of the seats goes from `tone[0]` below to `tone[1]` above."""
    S = np.array([[pol(a, r, z) for r, z in prof(a)] for a in A]); k = S.shape[1]; loft(S, 'HeroConcrete', CONCRETE*np.array([[1.]]*k), closed, 4., not closed, skip=(seats,))
    T = np.concatenate([S, S[:1]]) if closed else S; lo, hi = T[:, seats], T[:, (seats + 1) % k]; n = 4; m = len(T) - 1; f = np.linspace(0, 1, n + 1)[None, :, None]; L = lo[:, None] + (hi - lo)[:, None]*f; Q = np.stack([L[:-1, :-1], L[1:, :-1], L[1:, 1:], L[:-1, 1:]], 2)
    g = cw.unit(np.cross(Q[:, :, 2] - Q[:, :, 0], Q[:, :, 3] - Q[:, :, 1])); g = np.where(g[..., 2:] < 0, -g, g); d = np.linalg.norm(hi - lo, axis=1); st = float(np.mean(d)); rows = np.linspace(0, max(1, round(st/.82))*.25, n + 1)
    ang = np.arange(m + 1)*(A[1] - A[0])/sh.STEP*4                                                                       # the picture holds a quarter of a block with its aisle
    uv = np.stack([np.stack(np.broadcast_arrays(ang[i:i + m, None], rows[None, j:j + n]), -1) for i, j in ((0, 0), (1, 0), (1, 1), (0, 1))], 2)
    t = np.stack([np.asarray(tone[0]) + (np.asarray(tone[1]) - np.asarray(tone[0]))*x for x in np.linspace(0, 1, n + 1)]); C = np.stack([t[:-1], t[:-1], t[1:], t[1:]], 1)[None].repeat(m, 0)
    cw.lay('HeroSeats', Q.reshape(-1, 3), np.repeat(g.reshape(-1, 3), 4, 0), ring.quads(m*n), (uv/4).reshape(-1, 2), C.reshape(-1, 3))


def inside():
    A = np.arange(0, 360, 3.); A = A + sh.POSTS[0] % 3; TEAL, PALE = np.array([.23, .56, .50]), np.array([.80, .84, .80]); mix = lambda x: TEAL + (PALE - TEAL)*x
    a = np.radians(np.arange(0, 360, 3.)); r = front(np.degrees(a), .4); P = np.column_stack([r*np.cos(a), r*np.sin(a), 0*a + .30]); V = np.vstack([[[0, 0, .30]], P]); i = np.arange(120)
    cw.lay('HeroField', V, np.tile([0., 0, 1], (121, 1)), np.column_stack([0*i, i + 1, (i + 1) % 120 + 1]), np.column_stack([V[:, 0]/150 + .5, V[:, 1]/200 + .5]), np.ones(3)*.98)
    stand(A, lambda a: [(front(a), -3.), (front(a), 1.5), (108., 14.6), (108., 17.6), (sh.R_WALL - .2, 17.6), (sh.R_WALL - .2, -3.)], 1, (mix(0), mix(.06)), True)
    # the dark band of boxes, its floor edge above, and the middle stand
    n = 240; b = np.arange(n)*1.5; k = np.arange(n) % 4 != 0; boxes(b[k] + .75, 107.7, 108.2, 2.55, 15.0, 17.2, 'HeroGlass', np.array([.5, .55, .6]))
    stand(A, lambda a: [(107., 17.5), (107., 18.7), (107.3, 18.7), (113.4, 21.3), (113.4, 23.4), (sh.R_WALL - .3, 23.4), (sh.R_WALL - .3, 17.5)], 2, (mix(.0), mix(.12)), True)
    for east in range(4):                                                                                                # upper stands: high ones east and west, low ones north and south
        a0, a1 = (sh.LOUVRE[0] if east == 0 else sh.LOUVRE[1]) if east < 2 else ((sh.LOUVRE[0][1], sh.LOUVRE[1][0]) if east == 2 else (sh.LOUVRE[1][1], sh.LOUVRE[0][0] + 360)); c, h = (a0 + a1)/2, (a1 - a0)/2; high = east < 2; q = np.linspace(a0, a1, int(round((a1 - a0)/3)) + 1)
        top = (lambda x: 40.6 - 3.2*((x - c)/h)**2) if high else (lambda x: 30.2); out = 133.9 if high else 131.6
        stand(q, lambda x: [(114., 23.3), (114., 24.3), (out, top(x)), (out + .3, top(x)), (out + .3, top(x) - 1.6), (118., 23.3)], 1, (mix(.10), mix(.85 if high else .45)), False)
        for x in np.arange(q[0] + 3, q[-1], 6.): S = np.array([[pol(x + o, r, z) for r, z in ((118.2, 23.3), (out + .1, top(x) - 1.7), (out + .1, top(x) - 2.9), (124., 23.3))] for o in (-.22, .22)]); loft(S, 'HeroConcrete', CONCRETE*.9)
        if not high: turn([(131.9, 30.2), (132.05, 30.2), (132.05, 31.3), (131.9, 31.3)], 'HeroSteel', STEEL, a0, a1, 3)


def doors():
    """The wall behind the leaning posts: two storeys of glass between bands of concrete."""
    w = sh.R_WALL; r = cw.rng; turn([(w - .6, 7.), (w - .6, 18.2), (w, 18.2), (w, 7.)], 'HeroConcrete', CONCRETE, step=3)
    for z0, z1, d in ((11.55, 13.1, .32), (16.5, 18.3, .32), (7.2, 7.55, .25)): turn([(w - .1, z0), (w - .1, z1), (w + d, z1), (w + d, z0)], 'HeroConcrete', CONCRETE*1.05, step=3)
    n = 480; a = (np.arange(n) + .5)*360/n + sh.POSTS[0]
    for z0, z1, s in ((7.5, 11.6, 0), (13.0, 16.55, 1)):
        d = np.radians(180/n)*1.002; P = np.stack([pol(a + e*np.degrees(d), w + .12 + r.normal(0, .004, n), z) for e, z in ((-1, z0), (1, z0), (1, z1), (-1, z1))], 1); g = pol(a, 1., 0.); u = np.arange(n)/16 + .4*s; v0, v1 = (.02, .48) if s == 0 else (.52, .98)
        uv = np.stack([np.column_stack([u + e/16, 0*u + v]) for e, v in ((0, v0), (1, v0), (1, v1), (0, v1))], 1); cw.lay('HeroGlass', P.reshape(-1, 3), np.repeat(g, 4, 0), ring.quads(n), uv.reshape(-1, 2), np.repeat(np.clip(r.normal(.92, .05, (n, 1))*np.ones(3), 0, 1), 4, 0))
        boxes(a + 180/n, w + .05, w + .24, .07, z0, z1, 'HeroSteel', STEEL*.8); turn([(w + .05, z0 + 2.5), (w + .05, z0 + 2.58), (w + .22, z0 + 2.58), (w + .22, z0 + 2.5)], 'HeroSteel', STEEL*.8, step=3)
    names = ('N', 'N1', 'W2', 'W', 'W1', 'S2', 'S', 'S1', 'E2', 'E', 'E1', 'N2')
    for i, t in enumerate(names):
        a = 90 + 30*i; a = sh.POSTS[0] + 6*np.round((a - sh.POSTS[0] - 3)/6) + 3; boxes(a, w + .1, 139.6, 9.6, 10.25, 11.5, 'HeroSteel', WHITE*.95); boxes(a, w + .1, 139.3, 9.2, 10.15, 10.26, 'HeroDark', DARK*3); write(t, a, 139.62, 10.45, .86, 'HeroDark', DARK)
        for e in (-1, 1) if i % 3 == 0 else (): boxes(a + e*sh.STEP, w + .3, w + .7, 8.6, 10.1, 11.0, 'HeroSteel', [.80, .42, .02]); boxes(a + e*sh.STEP, w + .69, w + .72, .55, 10.32, 10.8, 'HeroDark', DARK)


def write(text, a, r, z, high, mat, tone, deep=.05):
    """Standing letters on a face that looks outwards at angle a, from Blender's own typeface."""
    import bpy
    c = bpy.data.curves.new('t', 'FONT'); c.body = text; c.align_x = 'CENTER'; c.size = high/.70; c.extrude = deep/2; c.resolution_u = 4; o = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(o); me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); me.calc_loop_triangles()
    V = np.array([v.co for v in me.vertices]); F = np.array([t.vertices for t in me.loop_triangles]); o_, t_ = pol(a, 1., 0.), pol(a + 90, 1., 0.); W = o_*(r + V[:, 2:]) + t_*V[:, :1] + np.array([0, 0, 1.])*(z + V[:, 1:2]); q = W[F]; g = cw.unit(np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]))
    cw.lay(mat, q.reshape(-1, 3), np.repeat(g, 3, 0), np.arange(len(F)*3).reshape(-1, 3), np.zeros((len(F)*3, 2)), tone); bpy.data.objects.remove(o); bpy.data.curves.remove(c)


def under():
    """The angles of the columns at the edge of the terrace: every 3 degrees, none where a ramp runs over them."""
    a = np.arange(0, 360, 3.) + 1.; return a[np.min([np.abs((a - c + 180) % 360 - 180) for c in sh.RAMPS], 0) > 12.]


def edges():
    """The open pieces of the terrace wall between the ramps: (from, to)."""
    z = sorted(a % 360 for a in sh.RAMPS); return [(a + sh.GAP, b - sh.GAP) for a, b in zip(z, z[1:] + [z[0] + 360])]


def neck_line(k):
    """The wall of ramp k on its left side, seen going out: (s, t)."""
    q = np.concatenate([sh.S0 + np.array([0, .7, 1.6, 2.8, 4.5, 7, 10.5, 15, 21, 28]), np.linspace(200., sh.ENDS[k], 9)]); return np.column_stack([q, sh.ramp_wide(q, k)])


def terrace():
    w, R, D = sh.R_WALL - .1, sh.R_DECK, sh.DECK; ASPHALT, TILE, PALE = np.array([.72, .63, .53]), np.array([1., .95, .86]), np.array([.68, .63, .545]); r = cw.rng
    turn([(w, 5.2), (w, D), (141.2, D), (R - .45, D), (R - .45, 5.9)], 'HeroPave', np.array([TILE, TILE, ASPHALT, PALE, PALE*.6]), step=2, size=3., skip=(1, 4)); turn([(w, 5.2), (w, D), (141.2, D)], 'HeroConcrete', np.array([.66, .61, .53]), step=2, size=2.4, skip=(0, 2)); turn([(w, 5.2), (w, 5.9), (R - .45, 5.9)], 'HeroConcrete', CONCRETE*.8, step=2, skip=(0, 1))
    turn([(141.0, D - .1), (141.0, D + .035), (141.3, D + .035), (141.3, D - .1)], 'HeroDark', DARK*2, step=3)
    for a0, a1 in edges():
        turn([(R - .56, 5.88), (R - .56, D + 1.0), (R, D + 1.05), (R, 5.85)], 'HeroConcrete', PALE*1.1, a0, a1, 2); rail(pol(np.linspace(a0, a1, int((a1 - a0)/1.5)), R - .27, D + 1.0))
    a = np.arange(0, 360, 3.) + 1.; boxes(under(), R - 2.3, R - 1.2, 1.1, -3., 5.92, 'HeroConcrete', CONCRETE); boxes(a, 146., R - .8, .55, 5.1, 5.93, 'HeroConcrete', CONCRETE*.85); boxes(a[a.astype(int) % 2 == 0], 156.6, 157.6, 1., -3., 5.92, 'HeroConcrete', CONCRETE*.9)
    turn([(w, -3.), (w, 5.9), (146., 5.9), (146., -3.)], 'HeroConcrete', CONCRETE*.62, step=3); b = np.arange(0, 360, 6.); k = r.random(60) < .45; boxes(b[k], 145.8, 146.12, 5.2, -.2, 3.6, 'HeroSteel', STEEL*.55); boxes(b[~k], 145.8, 146.12, 7.4, .5, 4.2, 'HeroDark', DARK*1.5)
    # lamps on the terrace: a slim mast with a round head
    q = np.concatenate([np.linspace(a0 + 3, a1 - 3, 9) for a0, a1 in edges()]); lamps(pol(q, 163., D))


def rail(P):
    tubes(P[:-1] + [0, 0, .22], P[1:] + [0, 0, .22], .055, 'HeroSteel', [.30, .25, .18], 6); tubes(P, P + [0, 0, .24], .035, 'HeroSteel', [.30, .25, .18], 4)


def lamps(P, high=8.6):
    P = np.asarray(P, float).reshape(-1, 3); up = np.array([0, 0, 1.]); tubes(P - up*.1, P + up*high, .085, 'HeroSteel', [.20, .205, .21], 6, r2=.055); tubes(P + up*(high - .30), P + up*high, .10, 'HeroSteel', [.20, .205, .21], 8, r2=.42); tubes(P + up*high, P + up*(high + .12), .44, 'HeroSteel', [.20, .205, .21], 8); tubes(P + up*(high - .02), P + up*(high + .01), .36, 'HeroLamp', [.62, .62, .58], 8)


def ramps():
    PALE = np.array([.68, .63, .545]); ASPHALT = np.array([.72, .63, .53]); f = np.linspace(-1, 1, 11); lam = np.array([0, .02, .05, .1, .2, .33, .5, .7, 1.])
    for k in range(3):
        L = neck_line(k); at, wide, high = lambda s, t, z: sh.ramp_at(k, s, t, z), lambda s: sh.ramp_wide(s, k), lambda s: sh.ramp_high(s, k); s0 = np.sqrt((sh.R_DECK - .75)**2 - (sh.NECK*f)**2); near = [(s0*(1 - l) + 200*l, f*float(wide(sh.S0*(1 - l) + 200*l))) for l in lam]
        top = np.array([at(s, t, high(s) - .012) for s, t in near]); low = np.array([at(s[::-1], t[::-1], high(s[::-1]) - 1.43) for s, t in near]); m = len(f) - 1; loft(np.concatenate([top, low], 1), 'HeroPave', np.concatenate([np.tile(ASPHALT, (m, 1)), [PALE], np.tile(PALE*.55, (m + 1, 1))]), size=3.)
        s = np.linspace(200., sh.ENDS[k], 9); loft(np.array([[at(x, t, z) for t, z in ((-w, h), (w, h), (w, -3.), (-w, -3.))] for x, w, h in zip(s, wide(s), high(s))]), 'HeroPave', np.array([ASPHALT, PALE, PALE, PALE]), size=3.)
        d = np.diff(L, axis=0); d = np.vstack([d[:1], d[:-1] + d[1:], d[-1:]]); n = np.column_stack([-d[:, 1], d[:, 0]])/np.hypot(*d.T)[:, None]; n = np.where((n[:, 1:] < 0), -n, n); h = high(L[:, 0])
        for side in (1, -1):
            I, O = L - n*.02, L + n*.45; foot = np.where(L[:, 0] < 199, h - 1.47, -3.)
            loft(np.array([[at(p[0], side*p[1], z) for p, z in ((i_, b), (i_, t + 1.0), (o_, t + 1.05), (o_, b))] for i_, o_, b, t in zip(I, O, foot, h)]), 'HeroConcrete', PALE*1.1)
            m_ = (I + O)/2; g = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(m_, axis=0).T))]); x = np.linspace(0, g[-1], 90); s_, t_ = np.interp(x, g, m_[:, 0]), np.interp(x, g, m_[:, 1]); rail(at(s_, side*t_, high(s_) + 1.0))
            q = np.arange(192., sh.ENDS[k] - 15, 27.); lamps(at(q, side*(wide(q) - 1.0), high(q)))
        for s in (170.5, 181., 194.): t = np.array([-1.6, -.5, 0, .5, 1.6]); w = float(wide(s)); t = np.array([-w + 1.6, -w/2, 0, w/2, w - 1.6]); boxes_at(at(s, t, 0.), 1.1, -3., float(high(s)) - 1.35)


def boxes_at(P, wide, z0, z1): r = np.hypot(P[:, 0], P[:, 1]); boxes(np.degrees(np.arctan2(P[:, 1], P[:, 0])), r - wide/2, r + wide/2, wide, z0, z1, 'HeroConcrete', CONCRETE)


def hull():
    p = lambda a, r: tuple(pol(a, r, 0.)[:2]); D = sh.DECK
    for r, z0, z1 in ((sh.R_TOP - .6, sh.Z_FOOT, sh.Z_TOP), (143.6, D - .5, sh.Z_FOOT + .5), (146., -3., D - .4)): mason.hull_prism([p(a, r) for a in np.arange(0, 360, 12.)], z0, z1)
    a = np.linspace(0, 360, 31)
    for x, y in zip(a[:-1], a[1:]): mason.hull_prism([p(x, 142.), p(x, sh.R_DECK), p(y, sh.R_DECK), p(y, 142.)], 5.85, D)
    for x, y in edges():
        q = np.linspace(x, y, 9)
        for u, v in zip(q[:-1], q[1:]): mason.hull_prism([p(u, sh.R_DECK - .6), p(u, sh.R_DECK), p(v, sh.R_DECK), p(v, sh.R_DECK - .6)], D - .5, D + 1.05)
    for x in under(): h = np.degrees(.55/sh.R_DECK); mason.hull_prism([p(x - h, sh.R_DECK - 2.3), p(x - h, sh.R_DECK - 1.2), p(x + h, sh.R_DECK - 1.2), p(x + h, sh.R_DECK - 2.3)], -3., 6.)
    for k in range(3):
        q = lambda s, t: tuple(sh.ramp_at(k, s, t, 0.)[:2]); at = [150., sh.S0, 167., 175., 200., 240., sh.ENDS[k]]
        for s0, s1 in zip(at[:-1], at[1:]):
            w0, w1 = 26. if s0 < sh.S0 else float(sh.ramp_wide(s0, k)), float(sh.ramp_wide(s1, k)); z0, z1 = sh.ramp_high(s0, k), sh.ramp_high(s1, k); b = -3. if s0 >= 200 else 5.0; mason.hull_prism([q(s0, -w0), q(s1, -w1), q(s1, w1), q(s0, w0)], b, [z0, z1, z1, z0])
            for e in (-1, 1):
                if s0 >= sh.S0: mason.hull_prism([q(s0, e*w0), q(s1, e*w1), q(s1, e*(w1 + .55)), q(s0, e*(w0 + .55))], b, [z0 + 1.05, z1 + 1.05, z1 + 1.05, z0 + 1.05])


def build(): inside(); doors(); terrace(); ramps()
