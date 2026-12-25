"""The Heydar Aliyev Sports and Concert Complex: a round hall inside a crown of white mesh on 72 pointed legs, eight entrances with white canopies, steps and paving all
round, the flight of stairs down to Tbilisi avenue, and the long training house behind. x to the right seen from the avenue, y to the back, z up; the middle of the
hall is 0, 0; z = 0 is the ring road at the feet of the crown. Every size stands in the first lines; README.md says where each comes from."""
import numpy as np
import mason as m, bodies as bd, curtain as cw, ring, folded
from curtain import lay, unit
from ring import pol

dice = np.random.default_rng(1989)
N, STEP = 72, 2.5                                        # points of the crown; degrees between two uprights of its net (half a point)
R = np.array([60.20, 58.88, 58.33, 58.62, 59.41, 61.14, 64.2])      # the net, from its points to its feet: radius and height of each row of knots
Z = np.array([29.50, 24.53, 19.80, 15.20, 10.57, 5.73, 0.0])
DEEP = -3.2
FLOOR, GLASS, BAND, B0, B1 = .45, 54.2, 57.6, 3.06, 5.26 # floor before the doors; radii of the glass and of the white band; foot and top of the band
DRUM, TOP = 50., 26.3                                    # the hall itself
PAVE = 66.0                                              # the paving ends here, the ring road begins
GATES = 'GFEDCBAH'                                       # letters of the entrances, against the clock from the front

MESH, TOOTH, BEAM, WHITE = np.array([.350, .326, .285]), np.array([.290, .290, .286]), np.array([.56, .445, .355]), np.array([.70, .715, .70])
STEEL, CREAM, DARK, CONCRETE = np.array([.36, .345, .315]), np.array([.46, .43, .345]), np.array([.022, .025, .028]), np.array([.37, .355, .32])
GRANITE, BROWN, LIME, PLASTER, ROOF = np.array([.215, .208, .19]), np.array([.36, .235, .125]), np.array([.47, .415, .31]), np.array([.36, .285, .225]), np.array([.105, .103, .10])

PATCH = np.array([[.60, .575, .53], [.20, .138, .105], [.44, .36, .27]])     # plates on the training house


def knot(l, k):
    """A knot of the net: row 0 (points) to 6 (feet); k counts half points from the front, against the clock."""
    return pol(-90 + np.asarray(k)*STEP, R[l], Z[l])


def gate(k):
    """Half points between k and the middle of the next entrance (one every 18)."""
    return (np.asarray(k) + 9) % 18 - 9


# --- the crown ------------------------------------------------------------------------------------------------------------------------------------------
def outward(P, a, d):
    """Square to the bar direction d and to the net at the angle a."""
    t = np.stack([-np.sin(np.radians(a)), np.cos(np.radians(a)), 0*a], -1); n = pol(a, 1., 0.); n[..., 2] = .12; n = n - (n*d).sum(-1, keepdims=True)*d; return unit(n)


def bar(P, Q, a, wide, back, front, mat, tone):
    """Square bars from P to Q; `front` metres stand out before the net, `back` behind it."""
    P, Q = np.atleast_2d(P), np.atleast_2d(Q); a = np.atleast_1d(np.asarray(a, float)); d = unit(Q - P); n = outward(P, a, d); s = np.cross(d, n)*np.asarray(wide)/2; back, front = (np.broadcast_to(np.asarray(v, float), len(P))[:, None] for v in (back, front))
    bd.hexa(np.stack([P - s - n*back, Q - s - n*back, Q + s - n*back, P + s - n*back, P - s + n*front, Q - s + n*front, Q + s + n*front, P + s + n*front], 1), mat, tone)


def crown():
    """72 rows of diamonds: the mesh in each, the beams between them, a lamp on each knot, and the light steel net behind."""
    beams()
    s = np.linspace(0, 1, 11); G, U, T = [], [], []
    for l in range(5):
        for k in range(l % 2 + 1, 2*N + 1, 2) if l % 2 == 0 else range(0, 2*N, 2): panel(l, k)
    net()


def panel(l, k):
    """One diamond of mesh: knot (l, k) above, (l+1, k-1) and (l+1, k+1) at the sides, (l+2, k) below. Tight cloth between four bars: a bent face."""
    g = int(gate(k)); cut = {(3, 0): 1.5, (4, 1): .5, (4, -1): .5}.get((l, g), 9.); A, L, B, C = knot(l, k), knot(l + 1, k - 1), knot(l + 1, k + 1), knot(l + 2, k); C = C + (A - C)*.03 if l == 4 else C; n = 10; e = np.linspace(0, 1, n + 1)
    S, T = np.meshgrid(e, e, indexing='ij'); P = lambda s, t: A*((1 - s)*(1 - t))[..., None] + B*(s*(1 - t))[..., None] + L*((1 - s)*t)[..., None] + C*(s*t)[..., None]
    V = P(S, T).reshape(-1, 3); du, dv = np.gradient(P(S, T), axis=0), np.gradient(P(S, T), axis=1); M = unit(np.cross(du, dv)).reshape(-1, 3); o = pol(-90 + k*STEP, 1., 0.); M = M*np.sign((M@o).mean()); i, j = [q.ravel() for q in np.meshgrid(np.arange(n), np.arange(n), indexing='ij')]; a = i*(n + 1) + j
    F = np.concatenate([np.stack([a, a + n + 1, a + 1], 1), np.stack([a + n + 1, a + n + 2, a + 1], 1)]); w = (S + T).ravel(); F = F[(w[F].max(1) <= cut + 1e-6)]
    c = l*3 + int(dice.integers(0, 3)); st = .012 + .976*np.stack([S.ravel(), T.ravel()], 1); st = st[:, ::-1] if dice.random() < .5 else st; uv = np.stack([(c % 4 + st[:, 0])/4, (c//4 + st[:, 1])/4], 1); f = dice.normal(1, .022)*np.array([1, 1 + dice.normal(0, .006), 1 + dice.normal(0, .012)])
    turn = (np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])*M[F[:, 0]]).sum(1) < 0; F = np.where(turn[:, None], F[:, ::-1], F); lay('HeroMesh', V + M*.02, M, F, uv, np.full(3, .97)*f); lay('HeroMesh', V - M*.02, -M, F[:, ::-1], uv, np.full(3, .72)*f)


def beams():
    P, Q, A, W, K = [], [], [], [], []
    for l in range(6):
        for k in range(1 - l % 2, 2*N + 1 - l % 2, 2):
            for d in (-1, 1):
                a, b, g = knot(l, k), knot(l + 1, k + d), gate(k)
                if (l == 4 and g*d == -1) or (l == 5 and g == 0) or (l == 5 and abs(g + d) == 1): continue      # nothing where an entrance is
                if l == 5: b = b + unit(b - a)*.55                                                  # the legs go on into the ground
                if l == 0: a = a + unit(a - b)*.22
                P.append(a); Q.append(b); A.append(-90 + (k + d/2)*STEP); W.append(d); K.append(l)
    # the bars that end on the header of an entrance
    for k0 in range(0, 2*N, 18):
        for d in (-1, 1): P.append(knot(4, k0 + d)); Q.append((knot(4, k0 + d) + knot(5, k0))/2); A.append(-90 + (k0 + d*.7)*STEP); W.append(-d); K.append(4)
        e = [(knot(4, k0 + d) + knot(5, k0 + 2*d))/2 for d in (-1, 1)]; o = pol(-90 + k0*STEP, 1., 0.); u = unit(e[1] - e[0]); bar(e[0] - u*.10, e[1] + u*.10, -90 + k0*STEP, .30, .20, .235, 'HeroBeam', BEAM*1.02)
    P, Q, A, W, K = np.array(P), np.array(Q), np.array(A), np.array(W), np.array(K); t = BEAM*dice.normal(1, .03, (len(P), 1))*(1 + dice.normal(0, .008, (len(P), 3)))
    bar(P, Q, A, .29, np.where(W > 0, .15, .162), np.where(W > 0, .17, .182), 'HeroBeam', t)
    # little round lamps on the knots and in the middle of each bar
    L = np.concatenate([P, (P + Q)/2]); a = np.concatenate([np.degrees(np.arctan2(P[:, 1], P[:, 0])), A]); d = np.tile(unit(Q - P), (2, 1)); n = outward(L, a, d); _, one = np.unique(np.round(L, 2), axis=0, return_index=True); one = np.sort(one[L[one, 2] < 29.4]); ring.tubes(L[one] + n[one]*.16, L[one] + n[one]*.245, .062, 'HeroWhite', WHITE*.85, 6)
    f = np.arange(1, 2*N, 2); f = f[np.abs(gate(f)) != 1]; q = knot(6, f)                                                               # shoes of the legs, down into the ground
    ring.boxes(-90 + f*STEP, 63.88, 64.52, .62, DEEP, .05, 'HeroStone', GRANITE*.8, 2.)


def net():
    """The light steel behind the mesh: one sees it from the hill, on the far side of the crown, and through the entrances."""
    inn = lambda P: P - unit(P*[1, 1, 0])*.34; A, B = [], []; k = np.arange(2*N)
    for l in range(6):
        o = k[(k + l) % 2 == 1]; p = inn(knot(l, o)); q = inn(knot(l, o + 2))
        if l > 0: A.append(p); B.append(q)                                                            # a ring through the knots
        if l == 5: continue
        for d in (1, -1):                                                                              # half-way ring, and the crossing bars
            m0 = (inn(knot(l, o)) + inn(knot(l + 1, o + d)))/2; ok = np.abs(gate(o + d*.5)) > 1.6 if l == 4 else np.ones(len(o), bool)
            if d == 1: e = (inn(knot(l, o + 2)) + inn(knot(l + 1, o + 1)))/2; m2 = (inn(knot(l, o)) + inn(knot(l + 1, o - 1)))/2; A.append(m2[ok]); B.append(m0[ok]); (A.append(m0[ok]), B.append(e[ok])) if l else None
            c = (inn(knot(l + 1, o + 1)) + inn(knot(l + 1, o - 1)))/2; A.append(m0[ok]); B.append(c[ok])
            if l: c = (inn(knot(l, o + 1 + d)) + inn(knot(l, o - 1 + d)))/2; A.append(m0[ok]); B.append(c[ok])
    ring.tubes(np.concatenate(A), np.concatenate(B), .05, 'HeroSteel', STEEL, 4, caps=False)


# --- the hall inside ------------------------------------------------------------------------------------------------------------------------------------
def drum():
    ring.turn([(DRUM - .5, 9.), (DRUM, 9.), (DRUM, TOP), (DRUM - .5, TOP), (DRUM - .5, 25.3)], 'HeroConcrete', CONCRETE*.8, step=2.5, size=3.)
    a = np.arange(96)*3.75 + 1.875; w = 2*(DRUM + .3)*np.tan(np.radians(1.875)) - .03
    for z0, z1, r, t in ((22.7, TOP + .06, .42, 1.12), (17.6, 19.4, .30, 1.0)): ring.boxes(a, DRUM - .05, DRUM + r, w, z0, z1, 'HeroConcrete', CONCRETE*dice.normal(t, .04, (96, 1)), 3.)
    ring.turn([(DRUM - .1, 19.4), (DRUM + .06, 19.4), (DRUM + .06, 22.7), (DRUM - .1, 22.7)], 'HeroDark', DARK*1.6, step=3.75)
    p = np.arange(48)*7.5 - 90.; ring.boxes(p, DRUM - .1, DRUM + .95, .62, 9.3, 22.3, 'HeroConcrete', CONCRETE*dice.normal(1., .05, (48, 1)), 3.); ring.boxes(p, DRUM - .3, DRUM + .85, .70, 22.3, 26.72, 'HeroConcrete', CONCRETE*.92, 3.)
    # struts from the posts to the crown
    A, B, r = [], [], []
    for k in range(0, 2*N, 2):
        x = -90 + k*STEP; n = np.round((x + 90)/7.5); c = [n*7.5 - 90]; c += [c[0] + 7.5, c[0] - 7.5] if abs(c[0] - x) < .1 else [c[0] + 7.5*np.sign(x - c[0])]; q = knot(1, k) - pol(x, .25, 0.)
        for i, e in enumerate(c): A.append(q); B.append(pol(e, DRUM + .75, 26.45)); r.append(.085)
        A.append(q); B.append(pol(c[0], DRUM + .85, 22.9)); r.append(.10)
        w = knot(3, k) - pol(x, .3, 0.); A.append(w); B.append(pol(c[0], DRUM + .8, 15.6)); r.append(.07)
    ring.tubes(A, B, r, 'HeroSteel', STEEL*.95, 6, caps=False)
    roof()


def roof():
    """Nobody has photographed it from above for us: a flat cone of dark felt with raised seams, a ring where the steel ring hangs inside, a low lantern."""
    a = np.arange(96)*3.75; rr = [(49.6, 25.4), (42., 26.15), (33.4, 27.0)], [(32.6, 27.05), (22., 27.95), (12., 28.7), (5.4, 29.15)]
    for line in rr:
        for (r0, z0), (r1, z1) in zip(line[:-1], line[1:]):
            q = np.stack([pol(a, r0, z0), pol(a + 3.75, r0, z0), pol(a + 3.75, r1, z1), pol(a, r1, z1)], 1); bd.quads(q, np.tile([0, 0, 1.], (96, 1)), 'HeroRoof', ROOF*dice.normal(1, .10, (96, 1))); ring.tubes(pol(a, r0, z0 + .01), pol(a, r1, z1 + .01), .055, 'HeroRoof', ROOF*1.25, 4, caps=False)
    ring.turn([(32.5, 26.6), (33.5, 26.6), (33.5, 27.42), (32.5, 27.42)], 'HeroRoof', ROOF*1.5, step=3.75); ring.turn([(4.9, 28.6), (5.5, 28.6), (5.5, 30.1), (4.9, 30.1)], 'HeroWhite', WHITE*.6, step=7.5)
    ring.turn([(0.001, 30.0), (5.9, 30.0), (5.9, 30.16), (0.001, 30.9)], 'HeroRoof', ROOF*1.7, step=7.5); s = np.arange(24)*15.; ring.boxes(s, 5.45, 5.62, .9, 28.95, 29.85, 'HeroDark', DARK)
    for i, x in enumerate(np.arange(16)*22.5 + 9): ring.boxes(x, 38.6, 40.4, 1.6, 26.2, 27.5 + .25*(i % 3 == 0), 'HeroWhite', WHITE*.55); ring.boxes(x, 38.9, 40.1, 1.2, 27.4, 27.9, 'HeroSteel', STEEL*.7)


def ground():
    """Paving, three steps, the floor before the doors, the glass wall between leaning pillars, the white band over it and the windows above."""
    ring.turn([(60.1, DEEP), (PAVE, DEEP), (PAVE, .02), (61.25, .02), (61.25, .15), (60.85, .15), (60.85, .30), (60.45, .30), (60.45, FLOOR), (60.1, FLOOR)], 'HeroStone', [GRANITE*t for t in (.9, .9, 1., .8, 1.05, .8, 1.05, .8, 1.05, .9)], step=2.5, size=3., skip=(0, 9))
    ring.turn([(49., FLOOR - .4), (60.1, FLOOR - .4), (60.1, FLOOR), (49., FLOOR)], 'HeroStone', GRANITE*.92, step=2.5, size=3., skip=(0, 1)); ring.turn([(PAVE, DEEP), (PAVE + .16, DEEP), (PAVE + .16, .05), (PAVE, .05)], 'HeroStone', GRANITE*.95, step=2.5, size=3.)
    a = np.arange(0, 360, 5.) - 90
    a0 = np.arange(144)*2.5 - 90 + 1.25; off = np.abs((a0 + 90 + 22.5) % 45 - 22.5)
    for r, z0, z1, keep, kind in ((GLASS, FLOOR + .42, B0 + .02, off > 6.5, 'bare'), (GLASS + .35, B1 + .05, 7.35, off > -1, 'room'), (GLASS + .35, 7.35, 9.35, off > -1, 'room')):
        for x in a0[keep]:
            p, q = pol(x - 1.25, r, z0), pol(x + 1.25, r, z0); w = cw.flat_wall((p, q, q + [0, 0, z1 - z0], p + [0, 0, z1 - z0]), pol(x, 1., 0.)); L = np.linalg.norm(q - p); cw.panes(w, L/2, z0, z1, 'HeroGlass', kind, tone=(.62, .70, .76))
            cw.uprights(w, L/2, z0, z1, .07, .05, .06, 'HeroSteel', STEEL*.45); cw.ledges(w, L/2, z0 + (z1 - z0)*(.66 if kind == 'bare' else .985), .07, .06, .05, 'HeroSteel', STEEL*.45)
    ring.boxes(a0[off > 6.5], GLASS - .15, GLASS + .10, 2*GLASS*np.tan(np.radians(1.25)) + .01, FLOOR - .02, FLOOR + .43, 'HeroWhite', WHITE*.85)
    ring.turn([(49., B0 + .10), (GLASS + .40, B0 + .10), (GLASS + .40, B1 + .06), (49., B1 + .06)], 'HeroDark', DARK*2, step=5.)          # the floor above
    ring.turn([(GLASS - .2, B0 + .04), (BAND - .06, B0 + .04), (BAND - .06, B1 - .05), (GLASS - .2, B1 - .05)], 'HeroConcrete', [CREAM*.8, CONCRETE*.6, CONCRETE*.8, CONCRETE*.6], step=5., size=3.)
    b = np.arange(72)*5. - 90 + 2.5; w = 2*BAND*np.tan(np.radians(2.5)) - .018
    for z0, z1 in ((B0, (B0 + B1)/2 - .009), ((B0 + B1)/2 + .009, B1)): ring.boxes(b, BAND - .05, BAND + .03, w, z0, z1, 'HeroWhite', WHITE*dice.normal(1, .018, (72, 1)))
    ring.boxes(b, BAND - .3, BAND + .05, w + .02, B1 + .004, B1 + .05, 'HeroWhite', WHITE*.9)
    ring.turn([(48.9, 9.35), (GLASS + 1.1, 9.35), (GLASS + 1.1, 9.8), (48.9, 9.8)], 'HeroConcrete', CONCRETE*.85, step=5., size=3.)
    # leaning pillars, three plates high, one each five degrees, none where the entrances are
    p = np.arange(72)*5. - 90 + 2.5; o = np.abs((p + 90 + 22.5) % 45 - 22.5); p = p[o > 9]; zs = np.linspace(FLOOR, B0 + .06, 4); lean = -1.25/(B0 - FLOOR)
    for z0, z1 in zip(zs[:-1], zs[1:]): d0 = (z0 - FLOOR)*lean; ring.boxes(p, 57.35 + d0, 58.75 + d0, .86, z0 + (.012 if z0 > FLOOR else -.02), z1, 'HeroWhite', WHITE*dice.normal(.98, .02, (len(p), 1)), lean=(z1 - z0)*lean)
    ring.boxes(p, 57.0, 58.0, .74, FLOOR + .3, B0, 'HeroDark', DARK*3, lean=-.7)


# --- entrances ------------------------------------------------------------------------------------------------------------------------------------------
def gates():
    for i in range(8):
        with m.at(0, 0, i*.5): entrance(GATES[i])


def box(x0, x1, r0, r1, z0, z1, tone, mat='HeroWhite', skip=()): turnbox([(x0, r0), (x1, r0), (x1, r1), (x0, r1)], [(x0, r0), (x1, r0), (x1, r1), (x0, r1)], z0, z1, tone, mat, skip)


def turnbox(lo, hi, z0, z1, tone, mat='HeroWhite', skip=()):
    """A body from two outlines (x, metres out from the middle of the hall), in the axes of the entrance."""
    q = np.array([[(x, -r, z0) for x, r in lo] + [(x, -r, z1) for x, r in hi]]); bd.hexa(q, mat, tone, skip)


def entrance(letter):
    w = lambda: WHITE*dice.normal(1.02, .012); front, wide, z0, z1 = 66.9, 4.42, 3.28, 5.36; back = 56.6
    # canopy: a dark frame with white plates before it, open coffers below
    for x in (-1, 1):
        box(*sorted((x*(wide - .05), x*(wide - .40))), back, front - .05, z0 + .02, z1 - .03, WHITE*.55)
        for a, b in ((back, 60.0), (60.0, 63.45), (63.45, front - .046)):
            for c, d in ((z0, (z0 + z1)/2 - .008), ((z0 + z1)/2 + .008, z1)): box(*sorted((x*(wide - .05), x*wide)), a + .008, b - .008, c, d, w())
    box(-wide + .4, wide - .4, front - .42, front - .05, z0 + .02, z1 - .03, WHITE*.55); xs = (-wide, -2.76, 0., 2.76, wide)
    for a, b in zip(xs[:-1], xs[1:]):
        for c, d in ((z0, (z0 + z1)/2 - .008), ((z0 + z1)/2 + .008, z1)): box(a + (.008 if a > -4 else 0), b - (.008 if b < 4 else 0), front - .046, front, c, d, w())
    box(-wide + .38, wide - .38, back, front - .4, z0 + .55, z1 - .02, CREAM*.7, 'HeroConcrete'); box(-wide + .02, wide - .02, back + .1, front - .03, z1 - .025, z1 + .012, WHITE*.7)
    for r in np.arange(back + 1.3, front - .6, 1.45): box(-wide + .39, wide - .39, r - .09, r + .09, z0 + .2, z0 + .58, CREAM*.8, 'HeroConcrete')
    # the round sign with the letter of the entrance
    t = np.linspace(0, 2*np.pi, 33)[:-1]; o = np.column_stack([.43*np.cos(t), -np.full(32, front + .022), (z0 + z1)/2 + .43*np.sin(t)]); lay('HeroDark', o, np.tile([0, -1., 0], (32, 1)), [[0, i, i + 1] for i in range(1, 31)], np.zeros((32, 2)), np.array([.10, .13, .145])); e = np.roll(o, -1, 0); g = o + [0, .03, 0]; h = e + [0, .03, 0]; nn = np.column_stack([np.cos(t + .1), 0*t, np.sin(t + .1)]); bd.quads(np.stack([o, e, h, g], 1), nn, 'HeroDark', np.array([.10, .13, .145]))
    folded.letters(letter, 0., (z0 + z1)/2 - .235, front + .029, .47, .012, WHITE*1.05, 'HeroWhite', middle=True)
    # the block that carries it: planter of brown granite, two fields with plants, a fin, and the trunk that grows wider upwards
    box(-2.78, 2.78, 57.4, 63.4, -.1, .40, BROWN*dice.normal(1, .04), 'HeroStone'); f = FLOOR - .05
    box(-2.28, 2.28, 57.5, 61.7, f - .1, 1.78, CREAM*1.05, 'HeroConcrete'); box(-.34, .34, 61.6, 62.75, f - .1, 1.85, CREAM*1.15, 'HeroConcrete')
    for x in (-1, 1): box(*sorted((x*2.12, x*2.30)), 61.6, 62.6, f - .1, 1.79, CREAM*1.1, 'HeroConcrete'); plants(*sorted((x*.45, x*2.02)))
    turnbox([(-2.32, 57.5), (2.32, 57.5), (2.32, 62.65), (-2.32, 62.65)], [(-2.95, 57.5), (2.95, 57.5), (2.95, 63.9), (-2.95, 63.9)], 1.77, 3.86, CREAM*.95, 'HeroConcrete')
    # the two great leaning side walls, clad in plates
    for x in (-1, 1):
        lo = np.array([(8.55, 59.75), (9.75, 59.55), (10.0, 54.0), (6.95, 54.0)]); hi = np.array([(7.75, 57.55), (8.95, 57.35), (9.6, 54.0), (6.75, 54.0)]); zs = (.22, 1.05, 1.92, B0 + .05); q = lambda z: lo + (hi - lo)*(z - .22)/(zs[-1] - .22); mir = lambda p: [(x*a, b) for a, b in (p if x > 0 else p[::-1])]
        for a, b in zip(zs[:-1], zs[1:]): turnbox(mir(q(a + (.014 if a > .3 else 0))), mir(q(b)), a + (.014 if a > .3 else 0), b, w())
        turnbox(mir(q(.3)*[1, .996] - [0, .05]), mir(q(B0)*[1, .996] - [0, .05]), .3, B0, DARK*3, 'HeroDark'); turnbox(mir(lo + [(.06, .0), (.10, .0), (.1, 0), (-.05, 0)]), mir(lo + [(.05, -.04), (.09, -.04), (.1, 0), (-.04, 0)]), .02, .24, BROWN*.9, 'HeroStone')
    # the wall with the doors, deep in the shade
    box(-7.4, 7.4, 52.0, 52.4, FLOOR - .03, B0 + .12, CREAM*.8, 'HeroConcrete')
    for x in (-1, 1):
        for a, b in ((2.85, 5.0),): wall = cw.flat_wall(((x*a, -52.46, FLOOR + .02), (x*b, -52.46, FLOOR + .02), (x*b, -52.46, 2.95), (x*a, -52.46, 2.95)), (0, -1., 0)); cw.panes(wall, (b - a)/2, FLOOR + .02, 2.35, 'HeroGlass', 'room', tone=(.55, .62, .68)); cw.panes(wall, (b - a)/2, 2.35, 2.95, 'HeroGlass', 'strip', tone=(.55, .62, .68)); [cw.uprights(wall, (b - a)/2, u, v, .09, .06, .07, 'HeroWhite', WHITE*.8) for u, v in ((FLOOR + .02, 2.95),)]; [cw.ledges(wall, (b - a)/2, z, .08, .055, .07, 'HeroWhite', WHITE*.8) for z in (2.35, 2.92)]
        box(*sorted((x*5.6, x*6.3)), 52.3, 53.3, FLOOR - .02, B0 + .11, CREAM*1.05, 'HeroConcrete')
    box(-.42, .42, 53.8, 55.0, B1 + .05, 9.36, CONCRETE*.8, 'HeroConcrete')                               # the pillar one sees over the canopy


def plants(x0, x1):
    """Low red and green flowers in the planter: a hundred small leaves."""
    k = 110; p = np.column_stack([dice.uniform(x0, x1, k), -dice.uniform(61.95, 63.1, k), .42 + dice.uniform(0, .16, k)]); a = unit(dice.normal(0, 1, (k, 3)))*.075; b = unit(np.cross(a, dice.normal(0, 1, (k, 3))))*.075; n = unit(np.cross(a, b)); n = np.where(n[:, 2:] < 0, -n, n); Q = np.stack([p - a, p + b, p + a, p - b], 1); red = dice.random(k) < .5
    bd.quads(Q, n, 'HeroDark', np.where(red[:, None], [.16, .018, .022], [.035, .075, .02])*dice.uniform(.6, 1.4, (k, 1))); box(x0, x1, 61.9, 63.15, .36, .425, np.array([.05, .035, .025]), 'HeroDark')


# --- stairs to the avenue -------------------------------------------------------------------------------------------------------------------------------
def stairs():
    """Two flights between walls of pale limestone, from the ring road (radius 80) down towards the avenue."""
    r, z, half = 80.6, 0., 2.3; box(-3.6, 3.6, 79.4, r, DEEP, .03, LIME*.85, 'HeroStone')
    for flight in (9, 8):
        for i in range(flight): z -= .15; box(-half - .3, half + .3, r, r + .36, DEEP - 2.2, z, LIME*dice.normal(.88, .03), 'HeroStone'); r += .355
        box(-half - 1.2, half + 1.2, r, r + 3.4, DEEP - 2.2, z - .003, LIME*.80, 'HeroStone'); r += 3.395
    for x in (-1, 1):
        a = lambda u, v, s, e, z0, z1, t: slope(x, u, v, s, e, z0, z1, t); a(half, half + 1.05, 79.6, 80.9, .62, .55, 1.); a(half, half + 1.05, 80.9, 84.4, .55, -.72, 1.); a(half + .9, half + 1.95, 84.4, 87.0, -.72, -.80, .98); a(half + .9, half + 1.95, 87.0, 90.4, -.80, -2.0, .98)


def slope(x, u0, u1, r0, r1, z0, z1, t):
    q = [(x*u0, r0), (x*u1, r0), (x*u1, r1), (x*u0, r1)]; h = (z0, z0, z1, z1); c = np.array([[(a, -b, DEEP - 2.2) for a, b in q] + [(a, -b, k) for (a, b), k in zip(q, h)]]); bd.hexa(c, 'HeroStone', LIME*t*dice.normal(1, .02))
    g = .07; q = [(x*(u0 - g), r0 - .02), (x*(u1 + g), r0 - .02), (x*(u1 + g), r1 - .025), (x*(u0 - g), r1 - .025)]; c = np.array([[(a, -b, k + .002) for (a, b), k in zip(q, h)] + [(a, -b, k + .09) for (a, b), k in zip(q, h)]]); bd.hexa(c, 'HeroStone', LIME*t*1.08)


# --- the training house ---------------------------------------------------------------------------------------------------------------------------------
HOUSE = [((-120.75, -54.9), (-89.85, 99.5), 15.6), ((-89.95, -54.6), (-82.75, -24.5), 12.4)]
LINKS = [((-89.95, -20.8), (-61.4, -7.3), 15.2), ((-89.95, 4.0), (-62.4, 16.4), 15.2)]


def house():
    """Plaster the colour of sand with rows of blue-dark windows in raised frames. Only one corner of it is on a photograph."""
    for i, ((x0, y0), (x1, y1), h) in enumerate(HOUSE + LINKS):
        P = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        for j in range(4):
            a, b = np.array(P[j]), np.array(P[(j + 1) % 4])
            if i >= 2 and j == 1: bd.prism([a, b, b - [.3, 0], a - [.3, 0]], DEEP, h - .004, 'HeroPlaster', PLASTER*.8, sides=(0,)); continue
            if (i >= 2 and j == 3) or (i == 1 and j == 3): continue
            facade(a, b, h, i, j, low=(i == 0 and j == 1))
        L = np.array(P); g = .32; I = [(x0 + g, y0 + g), (x1 - g, y0 + g), (x1 - g, y1 - g), (x0 + g, y1 - g)]
        for j in range(4):
            q = [P[j], P[(j + 1) % 4], I[(j + 1) % 4], I[j]]; bd.prism(q, h - .75, h + .02*(i % 2), 'HeroPlaster', PLASTER*.9, sides=(2,)); bd.prism([np.array(p) + (np.array(p) - L.mean(0))/np.abs(np.array(p) - L.mean(0))*(.05 if n < 2 else -.02) for n, p in enumerate(q)], h + .0, h + .07, 'HeroSteel', STEEL*.6, below=True)
        bd.box(x0 + .1, x1 - .1, y0 + .1, y1 - .1, h - 1.2, h - .7, 'HeroRoof', ROOF*(1.7 - .1*(i % 2)), skip=(0,))
    for x, y, w, d, h in ((-113, -40, 4, 6, 2.2), (-98, -10, 5, 3.4, 1.8), (-112, 25, 3.4, 7, 2.1), (-99, 52, 6, 4, 2.4), (-110, 80, 4, 4, 1.7), (-104, 6, 2.2, 2.2, 1.3), (-104, 66, 2.2, 2.2, 1.3), (-76, -14, 3, 3, 1.4), (-76, 10, 3, 3, 1.4)): z = 15.6 - .72 if x < -90 else 15.2 - .72; bd.box(x - w/2, x + w/2, y - d/2, y + d/2, z, z + h, 'HeroConcrete', CONCRETE*dice.normal(1.1, .06)); bd.box(x - w/2 + .3, x + w/2 - .3, y - d/2 - .06, y + d/2 + .06, z + .4, z + h - .4, 'HeroDark', DARK*2.5)


def facade(a, b, h, i, j, low):
    """One wall with its windows cut in; bays of about 6.4 m."""
    d = b - a; L = np.linalg.norm(d); u = d/L; n = np.array([u[1], -u[0], 0.]); bays = max(1, round((L - .8)/6.4)); w = (L - .8)/bays; H = []; rows = [(h - 5.0, h - 3.3), (h - 8.6, h - 7.0)] + ([(h - 12.2, h - 10.6)] if h > 14 else [])
    for z0, z1 in rows:
        for k in range(bays):
            c = .4 + w*(k + .5)
            if w < 4.2: H.append((c - 1.3, c + 1.3, z0, z1)); continue
            H += [(c - 2.75, c - .18, z0, z1), (c + .18, c + 2.75, z0, z1)] if dice.random() > .08 else [(c - 2.75, c + 2.75, z0, z1)]
    for k in range(0, bays, 2): c = .4 + w*(k + .5); H.append((c - 1.6, c + 1.6, .55 if k % 4 else 0.02, 2.75))
    cw.clad((*a, DEEP), (*b, DEEP), (*b, h), (*a, h), [[(q[0], q[2] - DEEP), (q[1], q[2] - DEEP), (q[1], q[3] - DEEP), (q[0], q[3] - DEEP)] for q in H], 'HeroPlaster', PLASTER*dice.normal(1, .015), deep=.30, glass=(1.29, 9.), size=4., dark=.62)
    at = lambda s, z, o: np.array([*(a + u*s), z]) + n*o; A, B = [], []
    for z0, z1 in rows:                                                   # raised frames above and below each row, uprights between the bays
        for z in (z0 - .26, z1 + .10): bd.bars(at(.35, z + .08, .05), at(L - .35, z + .08, .05), .20, .16, 'HeroPlaster', PLASTER*1.12)
    # the patchwork: big plates of white, brown and sand over the plaster, between the rows of windows
    lines = [2.95] + [z for r in rows[::-1] for z in (r[0] - .40, r[1] + .24)] + [h - .12]
    for z0, z1 in zip(lines[::2], lines[1::2]):
        x = .5; top = z1 > h - 1
        while x < L - 1.2:
            q = min(dice.uniform(1.8, 5.2), L - .5 - x); t = dice.integers(0, 6) if top or dice.random() < .3 else 0; mid = z0 + (z1 - z0)*(dice.choice([.45, .55, 1.]) if top else 1.); tones = [None, PATCH[0], PATCH[1], None, PATCH[2], PATCH[1]]
            for (y0, y1), c in (((z0, mid - .02), tones[t]), ((mid, z1), tones[(t + 2) % 6] if mid < z1 else None)):
                if c is not None and y1 - y0 > .25 and q > .8: P = at(x, y0, .0); bd.hexa(np.array([[at(x + e, z, o) for z in (y0, y1) for e, o in ((.0, .002), (q - .02, .002), (q - .02, .035), (.0, .035))]]), 'HeroPlaster', c*dice.normal(1, .02))
            x += q
    for k in range(bays + 1): s = np.clip(.4 + w*k, .5, L - .5); bd.bars(at(s, rows[-1][0] - .1, .03), at(s, rows[0][1] + .02, .03), .12, .26, 'HeroPlaster', PLASTER*1.06)
    bd.bars(at(.02, 0.0, .03), at(L - .02, 0.0, .03), .14, .5, 'HeroStone', GRANITE*.9)


def hull():
    """What cars bump into: the legs of the crown, the hall, canopies' blocks, stairs' walls, the house. The paving and the steps are free."""
    a = np.radians(np.arange(16)*22.5 + 11.25); r = GLASS + .3; m.hull_prism([(r*np.cos(t)/np.cos(np.radians(11.25))*.985, r*np.sin(t)/np.cos(np.radians(11.25))*.985) for t in a], DEEP, 9.6); r = DRUM/np.cos(np.radians(11.25))*.99; m.hull_prism([(r*np.cos(t), r*np.sin(t)) for t in a], 9.4, 26.4)
    for k in range(1, 2*N, 2):
        if abs(gate(k)) != 1: t = np.radians(-90 + k*STEP); c, s = np.cos(t), np.sin(t); m.hull_prism([(63.0*c - .7*q*s, 63.0*s + .7*q*c) for q in (-1, 1)] + [(64.35*c - .3*q*s, 64.35*s + .3*q*c) for q in (1, -1)], DEEP, 2.4)
    for g in range(8):
        t = np.radians(-90 + 45*g); c, s = np.cos(t), np.sin(t); W = lambda P: [(x*-s + r*c, x*c + r*s) for x, r in P]
        m.hull_prism(W([(-2.8, 54.), (2.8, 54.), (2.8, 63.4), (-2.8, 63.4)]), DEEP, 3.3); m.hull_prism(W([(-4.4, 55.), (4.4, 55.), (4.4, 66.9), (-4.4, 66.9)]), 3.29, 5.36)
        for x in (-1, 1): m.hull_prism(W([(x*6.95, 53.5), (x*9.9, 53.5), (x*9.6, 59.6), (x*8.4, 59.6)]), DEEP, 3.1)
    for x in (-1, 1): m.hull_box(*sorted((x*2.3, x*3.4)), -84.4, -79.6, DEEP - 2.2, .3); m.hull_box(*sorted((x*3.2, x*4.25)), -90.37, -84.4, DEEP - 2.2, -.8)
    for y0, y1, a, b in ((-83.79, -80.6, -1.35, -.02), (-87.19, -83.79, -1.35, -1.351), (-90.03, -87.19, -2.55, -1.36), (-93.43, -90.03, -2.55, -2.551)): m.hull_ramp(-2.6 if y0 > -90 else -3.5, 2.6 if y0 > -90 else 3.5, y0, y1, DEEP - 2.2, a, b, 'y')          # the flights as slopes
    for (x0, y0), (x1, y1), h in HOUSE + LINKS: m.hull_box(x0, x1, y0, y1, DEEP, h)
    for q in range(48):                                                   # the crown itself, high over the road, in 24 broad fields of two heights
        if q % 2: continue
        t = [np.radians(-90 + 7.5*(q + e)) for e in (0, 2)]; m.hull_prism([(58.6*np.cos(t[0]), 58.6*np.sin(t[0])), (60.2*np.cos(t[0]), 60.2*np.sin(t[0])), (60.2*np.cos(t[1]), 60.2*np.sin(t[1])), (58.6*np.cos(t[1]), 58.6*np.sin(t[1]))], 9.7, 28.)


PARTS = dict(crown=crown, drum=drum, ground=ground, gates=gates, stairs=stairs, house=house)
