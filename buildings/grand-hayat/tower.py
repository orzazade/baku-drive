"""One tower of Grand Hayat: five square blocks of about five floors on a base of three, each block turned 4.4 degrees one way or the other. Tower 1 has the hall on the avenue.
All four sides are the same: a blank stone plate at one end, balconies with pale edges along the rest. x to the right of the front (north-west), y to the back, z up from the pavement."""
import numpy as np
from math import radians, cos, sin
import mason, bodies as b, fonttext
from curtain import lay as put

lin = lambda h: np.array([((int(h[i:i + 2], 16)/255 + .055)/1.055)**2.4 for i in (0, 2, 4)])
H, W, ANGLE, FOOT = 16.65, 15.2, radians(4.4), -3.5                # half a turned block, half the house behind the balconies
Z0, FLOOR, RISE, BLOCKS = 13.2, 3.1, 15.5, 5                        # underside of the first block, floor to floor, block to block
PLATE, THICK, TW, TH = 9.0, .30, 1.125, .60                         # length and thickness of the stone plate, size of its tiles
TOP = Z0 + (BLOCKS - 1)*RISE + 4*FLOOR + 1.0                        # upper edge of the last block
STONE, EDGE, WALL, PIER, FRAME, DARK = np.array([.62, .525, .415]), lin('b9b1a2'), lin('716f6c'), lin('4a4a4b'), lin('c9cac8'), lin('1b1c1f')
RAIL, GREEN, GOLD, WHITE = np.array([.085, .135, .130]), np.array([.065, .100, .095]), np.array([.30, .215, .115]), lin('b4b6b2')
BAYS = 9
dice = np.random.default_rng(1)


class Side:
    """A wall from a to c, outside to the right: boxes in metres along it (u), outwards (o) and up."""
    def __init__(s, a, c): s.a = np.array(a, float); d = np.array(c, float) - s.a; s.L = np.linalg.norm(d); s.d = d/s.L; s.n = np.array([s.d[1], -s.d[0]])
    def at(s, u, o): return s.a + s.d*u + s.n*o
    def box(s, u0, u1, o0, o1, z0, z1, mat, tone, skip=()):
        q = np.broadcast_arrays(*[np.atleast_1d(np.asarray(v, float)) for v in (u0, u1, o0, o1, z0, z1)]); u0, u1, o0, o1, z0, z1 = q; p = lambda u, o, z: np.concatenate([s.a + s.d*u[:, None] + s.n*o[:, None], z[:, None]], 1)
        b.hexa(np.stack([p(u0, o1, z0), p(u1, o1, z0), p(u1, o0, z0), p(u0, o0, z0), p(u0, o1, z1), p(u1, o1, z1), p(u1, o0, z1), p(u0, o0, z1)], 1), mat, tone, skip)
    def sheet(s, u0, u1, z0, z1, o, mat, tone, uv):
        P = [(*s.at(u, o), z) for u, z in ((u0, z0), (u1, z0), (u1, z1), (u0, z1))]; put(mat, P, np.tile([*s.n, 0.], (4, 1)), [[0, 1, 2], [0, 2, 3]], uv, np.tile(np.asarray(tone, float), (4, 1)))
    def pane(s, u0, u1, z0, z1, o, k):
        cx, cy = k % 8, k//8; s.sheet(u0, u1, z0, z1, o, 'HeroPane', (.28,)*3, [((cx + p)/8, (cy + q)/4) for p, q in ((.02, .02), (.98, .02), (.98, .98), (.02, .98))])


def square(half, turn=0.):
    c, s = cos(turn), sin(turn); return [(half*(x*c - y*s), half*(x*s + y*c)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]


def sides(half, turn=0.): q = square(half, turn); return [Side(q[i], q[(i + 1) % 4]) for i in range(4)]


def plate(s, u0, u1, z0, z1):
    """The blank stone plate: whole tiles from its lower left corner."""
    s.box(u0, u1, -THICK, 0., z0, z1, 'HeroStone', STONE*.92, skip=(2,)); w, h, k = (u1 - u0)/TW, (z1 - z0)/TH, int(dice.integers(0, 4)); s.sheet(u0, u1, z0, z1, 0., 'HeroStone', STONE*(1 + dice.normal(0, .02)), [((k + x*w)/4, y*h/8) for x, y in ((0, 0), (1, 0), (1, 1), (0, 1))])


def block(i):
    """Block i, counted from below; the even ones are turned with the clock."""
    way = -1 if i % 2 == 0 else 1; z0 = Z0 + i*RISE; last = i == BLOCKS - 1; F = z0 + .35 + FLOOR*np.arange(5); L = 2*H; turn = way*ANGLE
    for k, z in enumerate(F): b.prism(square(H - .155, turn), z - .28, z, 'HeroPaint', EDGE*(.80 if k else .95), below=True)
    for s, w in zip(sides(H, turn), sides(W)):
        a, c = ((0., PLATE), (PLATE + .006, L - THICK - .006)) if way < 0 else ((L - PLATE, L), (THICK + .006, L - PLATE - .006)); top = np.r_[F[:4] + .20, F[4] + (.65 if last else .20)]
        plate(s, *a, z0, F[4] + (.65 if last else 1.05)); s.box(*c, -.15, 0., F - .35, top, 'HeroPaint', EDGE*(1 + dice.normal(0, .02, 5))[:, None])
        f = F[:4] if last else F; s.box(*c, -.105, -.08, f + .20, f + 1.0, 'HeroGlass', RAIL*(1 + dice.normal(0, .06, len(f)))[:, None]); s.box(*c, -.125, -.06, f + 1.0, f + 1.045, 'HeroPaint', PIER)
        e = np.linspace(0., w.L, BAYS + 1); free = [j for j in range(BAYS) if (e[j] > PLATE - 1.4 if way < 0 else e[j + 1] < w.L - PLATE + 1.4)]; deep = lambda u: (s.a - w.a)@w.n + (u - (s.a - w.a)@w.d)*(s.d@w.n)/(s.d@w.d)
        for k, z in enumerate(F[:4] if last else F):
            up = z + FLOOR - .28 if k < 4 else z0 + RISE + .07
            for j in range(BAYS): w.sheet(e[j], e[j + 1], z, up, 0., 'HeroPaint', WALL, [(0, 0)]*4)
            for j in free:
                m = (e[j] + e[j + 1])/2 + dice.uniform(-.2, .2); r = dice.random(); h = z + 2.3; q = int(dice.integers(0, 24))
                if r < .55: parts = [(m - 1.02, m - .10, z + .06), (m - .02, m + 1.10, z + .92)]
                elif r < .85: parts = [(m - 1.05, m - .02, z + .06), (m + .04, m + 1.05, z + .06)]
                else: parts = [(m - .8, m + .8, z + .92)]
                for g, (u0, u1, v0) in enumerate(parts): w.box(u0 - .06, u1 + .06, -.05, .03 + .002*g, v0 - .06, h + .06 + .005*g, 'HeroPaint', FRAME, skip=(4,)); w.pane(u0, u1, v0, h, .04 + .002*g, (q + g) % 24)
            for j in (3, 6):
                if j in free and j - 1 in free: d = min(deep(e[j] - .06), deep(e[j] + .06)); w.box(e[j] - .06, e[j] + .06, .32, d - .16, z - .01, up + .01 if k < 4 else z0 + RISE - .02, 'HeroPaint', WALL*.9)
        p = [e[j] for j in range(1, BAYS) if j in free or j - 1 in free]; w.box(np.array(p) - .28, np.array(p) + .28, -.02, .32, F[0] - .02, F[-1] - .1 if last else z0 + RISE + .09, 'HeroPaint', PIER)


def base():
    """Three high floors: stone plates down to the street at the other ends of the sides, glass between them."""
    L, turn = 2*H, ANGLE; F = np.array([4.5, 8.4, 12.2]); b.prism(square(W - .3), 12.2, Z0 + .1, 'HeroPaint', WALL*.8)
    for z in F: b.prism(square(H - .155, turn), z - .28, z, 'HeroPaint', EDGE*.62, below=True)
    b.prism(square(H - .16, turn), FOOT, .02, 'HeroPaint', lin('8b8984'))
    for s, w in zip(sides(H, turn), sides(W)):
        a, c = (L - PLATE, L), (THICK + .006, L - PLATE - .006); plate(s, *a, FOOT, 12.75); s.box(*c, -.15, 0., F - .36, F + .10, 'HeroPaint', np.array([DARK*2, DARK*2, EDGE])); u1 = w.L - PLATE + 1.0; w.box(0., w.L, -.3, -.12, 0., 12.0, 'HeroPaint', DARK*.6)
        n = 15; e = np.linspace(.06, u1, n + 1)
        for k in range(n): w.pane(e[k] + .03, e[k + 1] - .03, .35, 4.15, -.06, int(dice.integers(14, 32)))
        for z, y in ((4.5, 8.05), (8.4, 11.85)):
            for v0, v1 in ((z + .05, z + 1.0), (z + 1.06, y)): w.box(e[:-1] + .03, e[1:] - .03, -.10, -.06, v0, v1, 'HeroGlass', GREEN*(1 + dice.normal(0, .07, n))[:, None])
        w.box(e - .03, e + .03, -.13, .02, .02, 11.95, 'HeroPaint', DARK*1.8); w.box(.0, u1, -.13, .06, .0, .35, 'HeroPaint', DARK*2.2)


def roof():
    z = Z0 + (BLOCKS - 1)*RISE + .35 + 4*FLOOR; b.box(-7.6, 7.6, -6.6, 6.6, z - .02, z + 3.1, 'HeroPaint', WALL*1.25); b.box(-7.9, 7.9, -6.9, 6.9, z + 3.08, z + 3.35, 'HeroPaint', EDGE*.8); b.box([-6.2, 2.4], [-1.4, 6.4], [-4., -3.], [3., 3.4], z + 3.3, [z + 5.0, z + 4.6], 'HeroPaint', WALL*1.1)
    b.box([-13., 9.4, 10., -12.4], [-10.6, 12.6, 12.4, -10.], [-9., 6., -11., 8.], [-5.4, 8.4, -8., 11.], z - .02, [z + 1.0, z + .9, z + .7, z + .85], 'HeroPaint', FRAME*.6)


A, B, C, D = (-61.3, -16.7), (-18.4, -21.0), (-18.4, 20.4), (-61.3, 20.4)            # corners of the hall: along the avenue from A to B
LOW, ROOF = 5.9, 14.7


def hall():
    """A long box of bronze mirrors over a floor of glass that stands back; white plates to the south-east."""
    b.prism([(A[0] + .3, A[1] + .3), (B[0] - .3, B[1] + .3), (C[0] - .3, C[1] - .3), (D[0] + .3, D[1] - .3)], ROOF - .9, ROOF - .7, 'HeroPaint', lin('77766f')); f, r, k, e = Side(A, B), Side(B, C), Side(C, D), Side(D, A); L = f.L
    inner = [Side(p, q) for p, q in ((f.at(.4, -1.5), f.at(L - .3, -1.5)),)][0]
    f.box(.012, L - .012, -1.7, -.09, LOW, ROOF - .02, 'HeroPaint', DARK); f.box(-.0, L, -.6, .05, ROOF - .08, ROOF + .02, 'HeroPaint', DARK*2.2); f.box(0., L, -1.7, .05, LOW - .12, LOW + .04, 'HeroPaint', DARK*1.6)
    n = 26; u = np.linspace(.02, L - .02, n + 1)
    for z0, z1 in ((LOW + .06, 10.25), (10.29, ROOF - .10)): o = dice.normal(0, .002, n); t = GOLD*np.where(dice.random(n) < .12, .55, 1.)[:, None]*(1 + dice.normal(0, .06, n))[:, None]; f.box(u[:-1] + .012, u[1:] - .012, -.05 + o, o, z0, z1, 'HeroSteel', t)
    inner.box(0., inner.L, -.4, -.12, FOOT, LOW - .1, 'HeroPaint', DARK*.6); m = 28; v = np.linspace(0., inner.L, m + 1)
    for i in range(m): inner.pane(v[i] + .03, v[i + 1] - .03, .3, 3.3, -.05, int(dice.integers(14, 32)))
    inner.box(v[:-1] + .03, v[1:] - .03, -.10, -.05, 3.38, LOW - .14, 'HeroGlass', GREEN*(1 + dice.normal(0, .07, m))[:, None]); inner.box(v - .03, v + .03, -.13, .03, 0., LOW - .11, 'HeroPaint', FRAME*.5); inner.box(0., inner.L, -.13, .05, FOOT, .3, 'HeroPaint', DARK*2.2); inner.box(0., inner.L, -.14, .04, 3.3, 3.38, 'HeroPaint', FRAME*.5)
    x = np.array([.35, *np.arange(1, 6)*L/6]); f.box(x - .22, x + .22, -.62, -.18, FOOT, LOW - .1, 'HeroPaint', DARK*2.5)
    f.box(.2, L - .2, -1.6, .0, FOOT, .012, 'HeroPaint', lin('8b8984'))
    # the south-east end: white plates, below them the glass of a shop under a black canopy
    def white(s, u0, u1, z0, z1, tone=WHITE, under=.01):
        w, h = max(1, round((u1 - u0)/3.1)), max(1, round((z1 - z0)/1.2)); a, c = np.linspace(u0, u1, w + 1), np.linspace(z0, z1, h + 1); g = [(i, j) for i in range(w) for j in range(h)]; i, j = np.array(g).T; s.box(u0 + .002, u1 - .002, -.4, -.04, z0, z1 - under, 'HeroPaint', DARK*2); s.box(a[i] + .006, a[i + 1] - .006, -.05, 0., c[j] + .006, c[j + 1] - .006, 'HeroPaint', tone*(1 + dice.normal(0, .015, len(g)))[:, None])
    white(e, .06, e.L - 1.75, 4.2, ROOF); white(e, e.L - 1.74, e.L - .06, LOW + .05, ROOF - .1); e.box(e.L - 2.1, e.L - 1.72, -.41, .0, FOOT, 4.19, 'HeroPaint', WHITE*.9); e.box(.06, 5.2, -.4, 0., FOOT, 4.19, 'HeroPaint', WHITE*.9)
    e.box(5.2, e.L - 2.1, -.6, -.4, FOOT, 4.19, 'HeroPaint', DARK*.6); m = 18; v = np.linspace(5.2, e.L - 2.1, m + 1)
    for i in range(m): e.pane(v[i] + .03, v[i + 1] - .03, .3, 3.6, -.33, int(dice.integers(14, 32)))
    e.box(v[1:-1] - .03, v[1:-1] + .03, -.4, -.27, .29, 3.61, 'HeroPaint', DARK*1.8); e.box(5.2, e.L - 2.1, -.41, -.22, FOOT, .3, 'HeroPaint', DARK*2.2); e.box(5.0, e.L - 1.9, -.38, 1.7, 3.6, 4.15, 'HeroPaint', DARK*1.3)
    white(k, .06, k.L - .06, .4, ROOF, WHITE*.9, .016); k.box(.0, k.L, -.4, .03, FOOT, .4, 'HeroPaint', WHITE*.5); white(r, .06, r.L - .06, .4, ROOF - .1, WHITE*.9); r.box(1.9, r.L, -.4, .03, FOOT, .4, 'HeroPaint', WHITE*.5)
    b.box([-54., -40., -30.], [-50.5, -36., -27.], [2., 8., -4.], [6., 11.5, -.5], ROOF - .72, [ROOF + .7, ROOF + .9, ROOF + .6], 'HeroPaint', FRAME*.7)
    p = f.at(29.2, .02); fonttext.write('GRAND HAYAT', (*p, 8.2), (*f.d, 0.), .95, lin('d9dadb'), 'HeroPaint', .12, 8.6)


def lay(p):
    global dice
    dice = np.random.default_rng(p['seed']); base(); roof()
    for i in range(BLOCKS): block(i)
    if p['hall']: hall()


def hull(p):
    mason.hull.clear(); mason.hull_prism(square(H, ANGLE), FOOT, 12.7)
    for i in range(BLOCKS): z = Z0 + i*RISE; mason.hull_prism(square(H, -ANGLE if i % 2 == 0 else ANGLE), z, TOP if i == BLOCKS - 1 else z + RISE - .8)
    if p['hall']: mason.hull_prism([A, B, C, D], FOOT, ROOF)
