"""What stands at the foot: the four boxes with their lattice of small cells and round hoods, the round house with its flat roof, the long house to the south, steps and paving. x, y from the axis."""
import numpy as np
from math import cos, sin, pi, tau, radians, hypot, atan2
import shape as S
import mason, mosque as mq, glb
import curtain as cw, lattice as lt
from curtain import unit
from lattice import Face
from tower import lathe, polar, rod, box, rain, opening, CONCRETE, PLATE, WHITE, STEEL, DARK, RED

WALL, STONE, ROOF, PAVE = (.44, .42, .375), (.34, .32, .28), (.50, .51, .49), (.40, .385, .35)


def hood_line(w, n=14):
    """The pointed arch of a hood, half width w: (across, height above its foot), from one side over the tip to the other. Two arcs that meet."""
    h = S.BOX['top'] - S.BOX['z1']; R = (w*w + h*h)/(2*w); t0 = atan2(h, R - w); t = np.linspace(0, t0, n//2 + 1); q = [(w - R + R*cos(x), R*sin(x)) for x in t]; return np.array(q + [(-x, y) for x, y in q[-2::-1]])


def boxes():
    """Each box leans in a little on its way up. Its front is a deep frame with a lattice of small cells before the dark; above the lattice the arch stands open under a hood."""
    B = S.BOX; tones = lambda P: np.array(CONCRETE)*rain(P)
    for k in range(4):
        a = S.NICHE + k*pi/2; e, o = np.array([-sin(a), cos(a), 0]), np.array([cos(a), sin(a), 0]); up = np.array([0, 0, 1.]); Z = np.concatenate([[6.6], np.arange(B['z0'], B['z1'] - .5, 1.3), [B['z1']]])
        def at(x, d, z): return o*d + e*x + up*z
        def patch(Q, n, mat='Concrete', tone=None, uv=None):
            """A grid of points as one skin."""
            Q = np.asarray(Q, float); r, c = Q.shape[:2]; f = mason.grid_faces(c, r); P = Q.reshape(-1, 3); g = np.stack([P@e, P@o*.9 + P@e*.1, P[:, 2]], 1); w = np.stack([(g[:, 0] if abs(np.asarray(n)@o) > .5 else g[:, 1]), P[:, 2]], 1)/9.6 if uv is None else uv
            cw.lay(mat, P, np.tile(unit(np.asarray(n, float)), (len(P), 1)), f, w, tones(P + o*.01) if tone is None else tone)
        R, H = S.box_at(Z); inner = S.shaft(Z) - .5; T = .42                                            # T: how thick the frame is
        for s in (-1, 1):
            patch([[at(s*h, r0 + (r - r0)*t, z) for t in (0, .5, 1)] for z, r, h, r0 in zip(Z, R, H, inner)], e*s)
            patch([[at(s*h, r, z), at(s*(h - T), r, z)] for z, r, h in zip(Z, R, H)], o); patch([[at(s*(h - T), r, z), at(s*(h - T), r - 1.1, z)] for z, r, h in zip(Z, R, H)], -e*s)
        # the lattice: bars and slabs between 56 rows of 5 cells, dark behind
        patch([[at(-(h - T), r - .95, z), at(h - T, r - .95, z)] for z, r, h in zip(Z, R, H)], o, 'Dark', DARK); rows = np.linspace(B['z0'] + .5, B['z1'], S.RAIL_ROWS + 1); rr, hh = S.box_at(rows)
        patch([[at(-(h - T), r - .10, z), at(h - T, r - .10, z)] for z, r, h in ((Z[0], *S.box_at(Z[0])), (rows[0], rr[0], hh[0]))], o); patch([[at(-(hh[0] - T), rr[0] - d, rows[0]), at(hh[0] - T, rr[0] - d, rows[0])] for d in (.10, .96)], up)
        for z, r, h in zip(rows[1:], rr[1:], hh[1:]): cw.strip([at(-(h - T) - .02, r - .40, z), at(h - T + .02, r - .40, z)], [up]*2, [o]*2, ((-.10, .10), (-.42, .22)), mat='Concrete', tone=np.array(CONCRETE)*(.86 + .10*mason.rng.random()), caps=False)
        for j in range(1, S.COLS): x = 2*j/S.COLS - 1; cw.strip([at(x*(hh[0] - T), rr[0] - .40, rows[0] - .01), at(x*(hh[-1] - T), rr[-1] - .40, rows[-1])], [e]*2, [o]*2, ((-.09, .09), (-.42, .20)), mat='Concrete', tone=np.array(CONCRETE)*.92, caps=False)
        # the hood: an arch that runs back into the shaft, open in front, dark inside
        r1, h1 = [float(x) for x in S.box_at(B['z1'])]; A, C = hood_line(h1), hood_line(h1 - T); C[:, 1] *= (B['top'] - B['z1'] - T*1.1)/C[:, 1].max(); back = float(S.shaft(B['top'])) - .7; lip = .35
        def shell(L, d0, d1, sign, mat='Concrete', tone=None):
            P0, P1 = [np.array([at(x, d, B['z1'] + y) for x, y in L]) for d in (d0, d1)]; t = np.gradient(L, axis=0); n = np.stack([t[:, 1], -t[:, 0]], 1); mid = len(L)//2
            for i in range(len(L) - 1):
                m = np.array([L[i + 1][1] - L[i][1], -(L[i + 1][0] - L[i][0])]); m /= max(hypot(*m), 1e-9); m = m if m[1] > 0 or (abs(m[1]) < 1e-6 and m[0]*L[i][0] > 0) else -m; g = np.array([P0[i], P0[i + 1], P1[i + 1], P1[i]]); cw.lay(mat, g, np.tile(sign*(e*m[0] + up*m[1]), (4, 1)), mason.quads(1), np.stack([g@o, g[:, 2] + g@e], 1)/9.6, tones(g) if tone is None else tone)
        shell(A, back, r1 + lip, 1); shell(C, r1 + lip, back, -1, tone=np.array(CONCRETE)*.55)
        f0 = [at(x, r1 + lip, B['z1'] + y) for x, y in A]; f1 = [at(x, r1 + lip, B['z1'] + y) for x, y in C]
        for i in range(len(A) - 1): cw.plate([f0[i], f0[i + 1], f1[i + 1], f1[i]], o, 'Concrete', np.array(CONCRETE)*.97, size=9.6)
        for s in (-1, 1): patch([[at(s*h1, r1 - .02, B['z1']), at(s*(h1 - T), r1 - .02, B['z1'])], [at(s*h1, r1 + lip, B['z1']), at(s*(h1 - T), r1 + lip, B['z1'])]], -up)
        patch([[at(-(h1 - T), r1 - 1., B['z1']), at(h1 - T, r1 - 1., B['z1'])], [at(-(h1 - T), back, B['z1']), at(h1 - T, back, B['z1'])]], up, 'Dark', DARK)
        box(at(0, r1 - .4, B['z1'] + .35), a, (.8, .5, .5), 'Light', (.42, .46, .50))


def house():
    """The round house: grey stone on a plinth, windows between flat piers, a ledge with a red line, above it a closed band of large slabs with small blocks under the coping; a flat roof inside a parapet."""
    H = S.HOUSE; r, z1, top, z0_ = H['r'], H['line'], H['top'], H['foot']; W = np.array(S.WING); inside = lambda x, y, m=0.: all((b[0] - a[0])*(y - a[1]) - (b[1] - a[1])*(x - a[0]) > m*hypot(*(b - a)) for a, b in zip(W, np.roll(W, -1, 0)))
    soil = lambda P: (1 - .16*np.exp(-np.maximum(P[:, 2], 0)/.8) - .14*glb.noise3(P*[1, 1, .15], .9, 31)*np.clip((P[:, 2] - 4.)/3.4, .2, 1) - .08*glb.noise3(P, 6., 32))[:, None]*np.ones(3); L = np.array(WALL)
    lathe([(r - .60, z0_), (r - .32, z0_), (r - .32, .72), (r - .46, .84), (r - .60, .84)], 'Concrete', STONE, 144, weather=soil); lathe([(r - .55, .80)] + [(r - .55, z) for z in np.linspace(1., z1 - .6, 6)] + [(r - .55, z1 - .30)], 'Concrete', L, 144, weather=soil)
    lathe([(r - .6, z1 - .42), (r - .10, z1 - .40), (r - .10, z1 - .12)], 'Paint', RED, 144, size=2.4, soft=.9); lathe([(r - .16, z1 - .20), (r + .02, z1 - .18), (r + .02, z1), (r - .40, z1 + .05)], 'Paint', (.30, .29, .27), 144, size=2.4, soft=.9)
    lathe([(r - .32, z) for z in np.linspace(z1 + .02, top - .5, 6)] + [(r - .32, top - .20)], 'Concrete', L*1.04, 144, weather=soil); lathe([(r - .36, top - .22), (r, top - .20), (r, top), (r - .75, top), (r - .75, top - .62)], 'Concrete', L*1.08, 144, soft=.9)
    lathe([(r - .70, top - .60), (6.6, top - .45)], 'Roof', ROOF, 96, size=2.4, soft=.9)
    for i in range(96): a = tau*i/96; box(polar(r - .22, a, top - .40), a, (.42, .30, .36), 'Concrete', L*mason.rng.uniform(.94, 1.06))
    for i in range(48):                         # upright joints between the slabs
        a = tau*i/48; box(polar(r - .335, a, (z1 + top)/2 - .2), a, (.035, .05, top - z1 - .7), 'Dark', (.10, .10, .09))
    n = 48
    for i in range(n):
        a = tau*(i + .5)/n; free = not inside(*polar(r + .6, a, 0)[:2])
        if not free: continue
        box(polar(r - .40, a + pi/n, 2.14), a + pi/n, (.60, .44, 2.62), 'Concrete', L*1.06*mason.rng.uniform(.96, 1.04)); door = i % 12 == 5
        w, z0, zh = 1.65, (.12 if door else 1.25), 3.05; e = np.array([-sin(a), cos(a), 0]); o = polar(1., a, 0); c = polar(r - .53, a, 0)
        cw.plate([c + e*x + o*.05 + [0, 0, z] for x, z in ((-w/2, z0), (w/2, z0), (w/2, zh), (-w/2, zh))], o, 'Glass', np.array([.8, .8, .8])*mason.rng.uniform(.85, 1.1), uv=(np.array([(.02, .02), (.98, .02), (.98, .98), (.02, .98)]) + [mason.rng.integers(8), mason.rng.integers(3)])/[8, 4])
        for x in (-w/2, 0., w/2): box(c + e*x + o*.08 + [0, 0, (z0 + zh)/2], a, (.09, .10, zh - z0), 'Paint', (.55, .54, .52))
        for z in (z0, 2.35, zh): box(c + o*.08 + [0, 0, z], a, (w + .07, .08, .09), 'Paint', (.55, .54, .52))
        if not door: box(c + o*.14 + [0, 0, z0 - .10], a, (w + .4, .36, .10), 'Concrete', STONE)
        else: cw.slab(np.array([(c + e*x + o*d)[:2] for x, d in ((-1.6, -.1), (-1.6, 2.4), (1.6, 2.4), (1.6, -.1))]), z0_, .13, 'Pave', PAVE); box(c + o*1.25 + [0, 0, 3.22], a, (3.2, 2.2, .14), 'Paint', (.42, .42, .41))
        if i % 6 == 2: box(c + o*.75 + [0, 0, 4.6], a, (.85, .34, .60), 'Paint', (.62, .62, .60))
    for i in range(16): a = tau*(i + .5)/16; box(polar(12.6, a, top + .10), a, (.75, .45, .5), 'Light', (.42, .46, .50)); box(polar(12.6, a, top - .25), a, (.25, .25, .6), 'Steel', STEEL)          # floodlights that light the shaft at night
    for a, q, s in ((1.0, 16., (2.6, 1.6, 1.5)), (2.3, 17., (1.6, 1.2, 1.2)), (4.4, 16.5, (3.2, 1.8, 1.7)), (5.6, 15.5, (1.4, 1.4, 1.0))): box(polar(q, a, top - .55 + s[2]/2), a, s, 'Steel', STEEL)          # machines on the roof
    # the long house: leans on the round one
    zt = S.WING_TOP; w = W; c = w.mean(0); holes = {}
    for i in (0, 1, 3):
        L = hypot(*(w[(i + 1) % 4] - w[i])); m = int(L/3.6); s = L/m; q = []
        for j in range(m):
            x = s*(j + .5); p = w[i] + (w[(i + 1) % 4] - w[i])*x/L
            if hypot(*p) < r + 2.2: continue
            door = (i, j) == (0, m//2); hw, z0 = (1.3, .12) if door else (.85, 1.3); q.append([(x - hw, z0 - S.HOUSE['foot']), (x + hw, z0 - S.HOUSE['foot']), (x + hw, 3.1 - S.HOUSE['foot']), (x - hw, 3.1 - S.HOUSE['foot'])])
        holes[i] = q
    cw.block(w, S.HOUSE['foot'], zt, 0., holes=holes, mat='Concrete', tone=WALL, rim=.35, roof='Roof', rooftone=np.array(ROOF)*.8, sink=.35, size=9.6, dark=.35)
    for i in (0, 1, 3):                        # plinth, red line, coping, bars in the windows, a canopy with two posts and steps over the door
        p, q = w[i], w[(i + 1) % 4]; k_ = .004*i; L = hypot(*(q - p)); u = (q - p)/L; o = np.array([u[1], -u[0]]); e3, o3 = np.array([*u, 0]), np.array([*o, 0]); far = [t for t in np.linspace(0, L, 200) if hypot(*(p + u*t)) > r + .45]; t0, t1 = min(far), max(far); on = lambda t, z: np.array([*(p + u*t), z])
        for z0, z1, d, mat, tone in ((S.HOUSE['foot'], .55, .10, 'Concrete', STONE), (zt - .62, zt - .42, .05, 'Paint', RED), (zt - .02, zt + .10, .14, 'Roof', np.array(ROOF)*.9)):
            doors = [(h[0][0] - .05, h[1][0] + .05) for h in holes[i] if h[0][1] + S.HOUSE['foot'] < .5] if z0 < 0 else []; cuts = [t0 - (.1 if i == 1 else 0)] + [x for h in doors for x in h] + [t1 + (.1 if i == 1 else 0)]
            for x0, x1 in zip(cuts[::2], cuts[1::2]): cw.strip([on(x0, (z0 + z1)/2 + k_), on(x1, (z0 + z1)/2 + k_)], [np.array([0, 0, 1.])]*2, [o3]*2, ((-(z1 - z0)/2, (z1 - z0)/2), (-.3 if z0 > 0 else -.02, d)), mat=mat, tone=tone)
        for h in holes[i]:
            x0, x1, z0, z1 = h[0][0], h[1][0], h[0][1] + S.HOUSE['foot'], h[2][1] + S.HOUSE['foot']; back = o3*-.22
            for x in (x0 + .045, (x0 + x1)/2, x1 - .045): cw.strip([on(x, z0) + back, on(x, z1) + back], [e3]*2, [o3]*2, ((-.05, .05), (-.04, .04)), mat='Paint', tone=(.55, .54, .52))
            for z in (z0 + .05, z1 - .62, z1 - .05): cw.strip([on(x0, z) + back, on(x1, z) + back], [np.array([0, 0, 1.])]*2, [o3]*2, ((-.05, .05), (-.05, .05)), mat='Paint', tone=(.55, .54, .52))
            if z0 > .5: cw.strip([on(x0 - .1, z0 - .058), on(x1 + .1, z0 - .058)], [np.array([0, 0, 1.])]*2, [o3]*2, ((-.05, .05), (-.05, .16)), mat='Concrete', tone=STONE)
            else:
                c = (x0 + x1)/2; cw.slab(np.array([(p + u*(c + x) + o*d) for x, d in ((-2.6, -.02), (-2.6, 3.), (2.6, 3.), (2.6, -.02))]), S.HOUSE['foot'], .13, 'Pave', PAVE)
                cw.strip([on(c - 2.4, 3.42) + o3*1.3, on(c + 2.4, 3.42) + o3*1.3], [np.array([0, 0, 1.])]*2, [o3]*2, ((-.12, .12), (-1.35, 1.35)), mat='Paint', tone=(.42, .42, .41)); [rod(on(c + x, .1) + o3*2.4, on(c + x, 3.32) + o3*2.4, .16, 'Paint', (.42, .42, .41)) for x in (-2.1, 2.1)]
        for t in np.arange(t0 + 3.4, t1 - 1, 7.2): box(on(t, 2.7) + o3*.17, atan2(o[1], o[0]), (.85, .34, .60), 'Paint', (.62, .62, .60))
    for t, v in ((.25, .3), (.55, .55), (.4, .8)): c = w[0]*(1 - t)*(1 - v) + w[1]*t*(1 - v) + w[2]*t*v + w[3]*(1 - t)*v; (hypot(*c) > r + 2.5) and box((*c, zt + .45), .6, (1.8, 1.1, 1.0), 'Steel', STEEL)


def ground():
    """A ring of flags round the round house, with a kerb."""
    n = 96; r0, r1 = S.HOUSE['r'] - .7, S.HOUSE['r'] + 2.6; lathe([(r1, S.HOUSE['foot']), (r1, .06), (r1 - .25, .10), (r0, .10)], 'Pave', PAVE, n, size=2.4)


def build(): boxes(); house(); ground()


def hull():
    import tower
    H = S.HOUSE; ring = lambda r, n: [(r*cos(tau*i/n), r*sin(tau*i/n)) for i in range(n)]; p = lambda q, z0, z1: mason.hull_prism([(x + S.AXIS[0], y + S.AXIS[1]) for x, y in q], z0, z1)
    p(ring(H['r'], 32), H['foot'], H['top']); p([tuple(q) for q in S.WING], S.HOUSE['foot'], S.WING_TOP); p(ring(9.6, 16), H['top'] - .1, 62.); p(ring(6., 12), 61.9, 156.); p(ring(14.8, 20), 155.9, 178.); p(ring(9., 12), 177.9, 199.4); p(ring(2., 8), 199.3, 309.)
