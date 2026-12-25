"""The house itself: core, glass, stone walls, roof with its slatted cover, and the three cloth ribbons with their pipes, arms, masts and wires."""
import numpy as np
import shape as sh, ring, way, mason
import curtain as cw
from curtain import lay, unit
from mason import quads
from shape import SIDES, S, LEAN

FRAME, DARK = np.array([.085, .078, .070]), np.array([.02, .022, .026]); PIPE = np.array([.60, .59, .56]); CLOTH = np.array([.74, .735, .71]); SILVER = np.array([.52, .53, .525]); GROUND = -sh.FLOOR - 3.
STONES = (np.array([.47, .46, .44]), .42), (np.array([.27, .275, .28]), .30), (np.array([.50, .40, .235]), .28)
RIBBONS = 'HeroRibbonBlue', 'HeroRibbonRed', 'HeroRibbonGreen'
PANES = 24                                         # panes in one picture of the hall behind the glass
N = int(sh.S_SPLIT/sh.PANE); EDGE = N*sh.PANE      # the glass runs from -EDGE to EDGE


def facing(Q, out): g = unit(np.cross(Q[:, 2] - Q[:, 0], Q[:, 3] - Q[:, 1])); return np.where((g*out).sum(1)[:, None] < 0, -g, g)


def core():
    """One closed dark body behind all walls, and the roof over it, which falls towards the back."""
    n = 220; T = sh.outline(sh.TOP_BACK - .3, -.25, n, lambda s: sh.top(s) - .3); flat = sh.outline(0., -.25, n); low = flat.copy(); low[:, 2] = -3.; R = [low, flat] + [flat + (T - flat)*f for f in (.35, .7, 1.)]
    for a, b in zip(R[:-1], R[1:]):
        Q = np.stack([a, np.roll(a, -1, 0), np.roll(b, -1, 0), b], 1); o = Q.mean(1) - [*sh.MIDDLE, 0]; o[:, 2] = 0; g = facing(Q, o); lay('HeroFrame', Q.reshape(-1, 3), np.repeat(g, 4, 0), quads(n), np.zeros((4*n, 2)), DARK)
    for r, up, mat, tone in ((T, 1, 'HeroRoof', SILVER*.62), (low, -1, 'HeroFrame', DARK)):
        i = np.arange(n//2 - 1); Q = np.stack([r[i], r[n - 1 - i], r[n - 2 - i], r[i + 1]], 1); lay(mat, Q.reshape(-1, 3), np.repeat(facing(Q, np.array([[0, 0, up]])), 4, 0), quads(len(i)), Q.reshape(-1, 3)[:, :2]/4., tone)
    rim = np.stack([sh.outline(sh.TOP_BACK + z, d, n, lambda s, z=z: sh.top(s) + z) for d, z in ((.14, -.30), (.14, .02), (-.75, .02), (-.75, -.34))], 1); ring.loft(rim, 'HeroFrame', FRAME*1.5, True)


def glass():
    r = cw.rng; k = np.arange(-N, N); s0, s1 = k*sh.PANE, (k + 1)*sh.PANE; lines = sh.ROWS
    for j, (z0, z1) in enumerate(zip(lines[:-1], lines[1:])):
        z0 = z0 - (.05 if j == 0 else 0); Q = np.stack([SIDES.at(S(a), b) for a, b in ((s0, z0), (s1, z0), (s1, z1), (s0, z1))], 1); o = SIDES.at(S((s0 + s1)/2), z0, 1.) - SIDES.at(S((s0 + s1)/2), z0); g = unit(facing(Q, o) + r.normal(0, .0045, (len(k), 3)))
        u = np.stack([k, k + 1, k + 1, k], 1)/PANES; v = np.broadcast_to(np.array([z0, z0, z1, z1])/14.7, u.shape); tone = np.clip(r.normal(.92, .10, len(k)), .6, 1.15)[:, None]*np.array([[.96, 1., 1.02]]); lay('HeroGlass', Q.reshape(-1, 3), np.repeat(g, 4, 0), quads(len(k)), np.stack([u, np.clip(v, 0, 1)], -1).reshape(-1, 2), np.repeat(tone, 4, 0))
    k = np.arange(-N, N + 1); thick = k % 6 == 0; w = np.where(thick, .085, .03); way.boxes(SIDES, S(k*sh.PANE - w), S(k*sh.PANE + w), -.08, 14.13, -.2, np.where(thick, .13, .085), 'HeroFrame', FRAME, .04)
    for z in lines[1:-1]: k0 = k[:-1]*sh.PANE; way.boxes(SIDES, S(k0), S(k0 + sh.PANE), z - .032, z + .032, -.17, .055, 'HeroFrame', FRAME*1.05)
    # doors: dark portals with a light glazed front, at the nose and on both flanks
    for c, m, bright in ((-5.25, 6.5, 1), (2.75, 6.5, 1), (27., 6.6, 0), (-24.5, 4.2, 0), (51.1, 5.6, 0), (-52.5, 5.6, 0), (78.1, 5.6, 0), (-80.9, 5.6, 0), (103.7, 5.6, 0)):
        a, b = c - m/2, c + m/2; way.boxes(SIDES, S(np.array([a, b - .22, a])), S(np.array([a + .22, b, b])), np.array([-.08, -.08, 2.72]), np.array([2.72, 2.72, 3.05]), -.15, .30, 'HeroFrame', FRAME*.8); q = np.linspace(a + .22, b - .22, max(3, int(m/1.05)) + 1); 
        if bright: way.boxes(SIDES, S(q[:-1]), S(q[1:]), -.08, 2.72, -.1, .10, 'HeroSteel', np.array([.10, .24, .33]), .08)
        else: way.boxes(SIDES, S(q[:-1]), S(q[1:]), -.08, 2.72, -.1, .10, 'HeroGlass', np.ones(3), 0., 34.08, own=False)
        way.boxes(SIDES, S(q[1:-1] - .035), S(q[1:-1] + .035), -.08, 2.72, 0., .15, 'HeroFrame', FRAME)
        way.boxes(SIDES, S(q[1:-1] - .11), S(q[1:-1] - .07), .9, 1.25, .08, .2, 'HeroSteel', PIPE*.8)


def stone():
    """Lying slabs in three shades on the back part, laid in broken courses."""
    r = cw.rng; H, W = .60, 1.62; P, tone = [], []
    def side(sign):
        for j, z in enumerate(np.arange(-.1, sh.TOP, H)):
            q = np.arange(EDGE + .2 - (j*.37 % 1)*W, sh.LONG + 12, W); a = np.maximum(q[:-1], EDGE + .2); b = q[1:]; ok = b > a + .05; a, b = a[ok], b[ok]; z1 = z + H
            c0, c1 = sh.corner(z, 0.), sh.corner(z1, 0.); a0, b0, a1, b1 = np.minimum(a, c0), np.minimum(b, c0), np.minimum(a, c1), np.minimum(b, c1); t0, t1 = [np.minimum(z1, sh.top(x) - .05) for x in (a1, b1)]; ok = (b1 > a1 + .02) & (t0 > z + .02) & (t1 > z + .02); a0, a1, b0, b1, t0, t1 = [x[ok] for x in (a0, a1, b0, b1, t0, t1)]
            P.append(np.stack([SIDES.at(S(sign*a0), z), SIDES.at(S(sign*b0), z), SIDES.at(S(sign*b1), t1), SIDES.at(S(sign*a1), t0)], 1)); tone.append(colour(len(a0)))
    def colour(n):          # the shades come in runs of a few slabs
        run = np.repeat(np.arange(n), r.integers(1, 4, n))[:n]; c = r.choice(3, n + 1, p=[w for _, w in STONES])[run]; return np.array([t for t, _ in STONES])[c]*(1 + r.normal(0, .04, n))[:, None]
    side(1); side(-1)
    for j, z in enumerate(np.arange(-.1, sh.TOP_BACK - .05, H)):
        z1 = min(z + H, sh.TOP_BACK - .05); e = [[SIDES.at(S(s*sh.corner(h, 0.)), h) for s in (1, -1)] for h in (z, z1)]; long = np.linalg.norm(e[0][1] - e[0][0]); m = int(round(long/W)); f = np.clip((np.arange(m + 2) - (j*.37 % 1))/m, 0, 1); f = np.unique(f)[:, None]; A, B = [p[0] + (p[1] - p[0])*f for p in e]; P.append(np.stack([A[:-1], A[1:], B[1:], B[:-1]], 1)); tone.append(colour(len(f) - 1))
    Q, C = np.concatenate(P), np.concatenate(tone); o = Q.mean(1) - np.array([*sh.place((0., 45.)), 0]); o[:, 2] = 0; n = len(Q); i, j = r.integers(0, 4, n), r.integers(0, 8, n); L = np.linalg.norm(Q[:, 1] - Q[:, 0], axis=1)/W; h = (Q[:, 3, 2] - Q[:, 0, 2])/H
    uv = np.stack([np.stack([i + 0*L, j + 0*h], 1), np.stack([i + np.where(L > .97, 1, L), j + 0*h], 1), np.stack([i + np.where(L > .97, 1, L), j + np.minimum(h, 1)], 1), np.stack([i + 0*L, j + np.minimum(h, 1)], 1)], 1)/[4, 8]; lay('HeroStone', Q.reshape(-1, 3), np.repeat(facing(Q, o), 4, 0), quads(n), uv.reshape(-1, 2), np.repeat(C, 4, 0))
    for s in (-1, 1): way.boxes(SIDES, S(s*EDGE + s*.1 - .32), S(s*EDGE + s*.1 + .32), -.08, 14.13, -.2, .22, 'HeroFrame', FRAME*.9)
    # windows with louvres, after the drawings of the two sides: (from s, to s, foot, head)
    for a, b, z0, z1 in ((-187, -170, 8.1, 9.9), (-182, -171.5, 4.6, 6.3), (-187.5, -181, .9, 2.7), (-155, -150.4, 4.6, 6.3), (-139, -124.5, 8.1, 9.9), (-138, -128, .9, 2.7), (163, 176, 8.1, 9.9), (160, 170, 4.6, 6.3)): louvre(SIDES, S(a), S(b), z0, z1)
    for a, b in ((-153.5, -150), (-144.5, -139.2), (-191, -188.6), (150.6, 153.4), (180, 184)): gate(SIDES, S(a), S(b), 2.7)
    for a, b, z1 in ((24, 30, 3.6), (46, 52, 3.6), (68, 74, 3.6), (57, 59, 2.4), (90, 92, 2.4)): gate(sh.BACKS, a, b, z1)
    for a, b in ((30, 42), (54, 66), (78, 90)): louvre(sh.BACKS, a, b, 6.4, 8.)


def lying(w, a, b, z0, z1, d0, d1, tone):
    """One box from a to b, in short pieces so that it follows the bend of the wall."""
    way.band(w, a, b, z0, z1, d0, d1, 'HeroFrame', tone, 1.5, 0., 0.)
def louvre(w, a, b, z0, z1):
    n = int((z1 - z0 - .16)/.17); lying(w, a, b, z0, z1, -.15, .03, DARK)
    for z in z0 + .09 + np.arange(n)*(z1 - z0 - .18)/max(1, n - 1): lying(w, a + .01, b - .01, z - .035, z + .035, .012, .08, FRAME*.7)
    way.boxes(w, np.array([a - .07, b - .03]), np.array([a + .03, b + .07]), z0 + .02, z1 - .02, -.1, .11, 'HeroFrame', FRAME)
    for z in (z0 - .08, z1 - .02): lying(w, a - .07, b + .07, z, z + .1, -.1, .11, FRAME)
def gate(w, a, b, z1):
    n = max(2, int(round((b - a)/1.1))); q = np.linspace(a, b, n + 1); way.boxes(w, q[:-1] + .02, q[1:] - .02, -.08, z1, -.13, .05, 'HeroFrame', FRAME*.9); lying(w, a, b, -.06, z1 - .02, -.18, .02, DARK); way.boxes(w, np.array([a - .14, b]), np.array([a, b + .14]), -.08, z1, -.1, .13, 'HeroFrame', FRAME*1.2); lying(w, a - .14, b + .14, z1, z1 + .14, -.1, .13, FRAME*1.2)


def cover():
    """The slatted screen that rises behind the edge of the roof and lies over it as far back as v = 40."""
    e = sh.s_of(40.); s = np.linspace(-e, e, 171); rings = [SIDES.at(S(s), z, -i - LEAN*(z - sh.TOP)) for i, z in SCREEN]; n = len(s)
    for a, b, f0, f1 in zip(rings[:-1], rings[1:], RUN[:-1], RUN[1:]):
        Q = np.stack([a, np.roll(a, -1, 0), np.roll(b, -1, 0), b], 1); o = Q.mean(1) - [*sh.MIDDLE, 0]; o[:, 2] = 1.; g = facing(Q, o); u = np.arange(n)[:, None]*2*e/n + np.array([[0, 1, 1, 0]])*2*e/n; v = np.broadcast_to([f0, f0, f1, f1], u.shape); lay('HeroRoof', Q.reshape(-1, 3), np.repeat(g, 4, 0), quads(n), np.stack([v, u], -1).reshape(-1, 2)/4., SILVER)
    t = rings[-1]; i = np.arange((n - 1)//2 + 1); L, R = t[i], t[n - 1 - i]; i = i[:-1]; Q = np.stack([L[:-1], R[:-1], R[1:], L[1:]], 1); f = lambda p: np.stack([(p[..., 0]*-np.sin(np.radians(sh.TURN)) + p[..., 1]*np.cos(np.radians(sh.TURN))), p[..., 0]*np.cos(np.radians(sh.TURN)) + p[..., 1]*np.sin(np.radians(sh.TURN))], -1); lay('HeroRoof', Q.reshape(-1, 3), np.tile([0, 0, 1.], (4*len(Q), 1)), quads(len(Q)), f(Q).reshape(-1, 2)/4., SILVER*1.5)
    b = rings[0]; Q = np.stack([L*0 + b[np.arange(len(L))], b[n - 1 - np.arange(len(L))]], 1); Q = np.stack([Q[:-1, 0], Q[:-1, 1], Q[1:, 1], Q[1:, 0]], 1); lay('HeroRoof', Q.reshape(-1, 3), np.tile([0, 0, -1.], (4*len(Q), 1)), quads(len(Q)), Q.reshape(-1, 3)[:, :2]/4., SILVER*.4)
    # round rails that stand free over the curve: the light edge against the sky
    q = np.arange(-e + 1, e - 1 + .01, 2.); s = np.linspace(-e + 1, e - 1, 200)
    for i, z in ((3.2, 18.), (4.7, 18.5), (6.4, 18.72)): P = SIDES.at(S(s), z, -i - LEAN*(z - sh.TOP)); ring.pipe(P, .045, [0, 0, 1.], 'HeroSteel', SILVER*1.25, 5); P = SIDES.at(S(q), z, -i - LEAN*(z - sh.TOP)); A = P - [0, 0, .75]; ring.tubes(A, P, .03, 'HeroSteel', SILVER*1.2, 4)
SCREEN = ((.85, 14.05), (.95, 14.8), (1.45, 16.), (2.3, 16.95), (3.5, 17.65), (5., 18.1), (7., 18.3))      # metres behind the edge of the glass, height
RUN = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(np.array(SCREEN), axis=0).T))])


def plant():
    """The sunk yard with machines on the plain roof at the back."""
    a = np.radians(sh.TURN)
    def box(u, v, wu, wv, z0, z1, mat, tone): p = sh.place([(u - wu/2, v - wv/2), (u + wu/2, v - wv/2), (u + wu/2, v + wv/2), (u - wu/2, v + wv/2)]); S_ = np.stack([np.column_stack([p, np.full(4, z + sh.FLOOR)]) for z in (z0, z1)]); ring.loft(S_, mat, tone)
    roof = lambda v: sh.TOP + (sh.TOP_BACK - sh.TOP)*(v - sh.SPLIT)/(sh.BACK - sh.SPLIT) - .3
    for u, v, wu, wv in ((0, 48., 44., .3), (0, 66., 44., .3), (-21.85, 57., .3, 17.7), (21.85, 57., .3, 17.7)): box(u, v, wu, wv, roof(v) - .8, roof(48) + .9, 'HeroRoof', SILVER*.9)
    for i, u in enumerate((-17, -10.5, -4, 3, 9.5, 16.)): box(u, 54., 4.6, 6.2, roof(54) - .3, roof(48) + (.2 if i % 2 else .75), 'HeroSteel', SILVER*(.9 + .08*(i % 3))); box(u + .5, 62., 3.2, 3.4, roof(62) - .3, roof(48) + .1, 'HeroSteel', SILVER*.8)


def ribbons():
    O = []
    for k, mat in enumerate(RIBBONS):
        I, E = sh.ribbon(k); O.append((I, E)); out = unit((E - I)*[1, 1, .2] + 1e-9); out[:20] = out[20]; ring.cloth(I, E, mat, CLOTH, .12, 4); ring.pipe(I, .075, out, 'HeroSteel', PIPE, 6); ring.pipe(E, .115, out, 'HeroSteel', PIPE, 8)
        d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(E, axis=0), axis=1))]); at = lambda P, x: np.stack([np.interp(x, d, P[:, i]) for i in range(3)], 1); x = np.arange(12., d[-1] - .6, 3.2); w = at(E, x) - at(I, x); n = unit(np.cross(at(E, x + .3) - at(E, x - .3), w))
        for g in (-.064, .064): ring.tubes(at(I, x) + n*g, at(E, x) + n*g, .010, 'HeroSteel', CLOTH*.72, 4)          # the seams of the cloth, over the struts inside
        x = np.arange(4., d[-1] - .3, .55); o = at(out, x); p = at(E, x); ring.tubes(p + o*.09, p + o*.155, .035, 'HeroFrame', FRAME, 4)
    s = sh.MASTS; line = np.concatenate([np.arange(-140., 137.01, 1.)]); m = len(line); at = lambda P, x: np.stack([np.interp(x, line, P[:m, i]) for i in range(3)], 1); q = sh.S(s); steel = PIPE*.95; ends = []
    for I, E in O:
        a, b = at(I, s), at(E, s); foot = a + (a - b)*(.62/ARM_IN(a, b)); ring.tubes(foot, b, .055, 'HeroSteel', steel, 6); ends.append(b)
    foot, tip = SIDES.at(q, 14.2, -.55), SIDES.at(q, 17.19, -.55 - LEAN*2.99); ring.tubes(foot, tip, .06, 'HeroSteel', steel, 6); ring.tubes(tip - [0, 0, .12], tip + [0, 0, .10], .10, 'HeroSteel', steel, 6); wire = lambda a, b: ring.tubes(a, b, .014, 'HeroSteel', steel*.8, 3)
    for side in (-2.2, 2.2): wire(tip, SIDES.at(q + side, 15.6, -1.2 - LEAN*1.2))
    wire(tip, ends[0]); wire(ends[0], ends[1]); wire(ends[1], ends[2]); wire(ends[2], SIDES.at(q, 2.46, -.05))
def ARM_IN(a, b): return np.linalg.norm(a - b, axis=1)[:, None]


def build(): core(); glass(); stone(); cover(); plant(); ribbons()
