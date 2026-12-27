"""The Palace of the Shirvanshahs, stone by stone. x to the east, y to the north, z up; zero is the paving of the upper court.
Sizes: README.md, "How the sizes were found"."""
import numpy as np
from parts import *

from levels import LOW, BATH, EAST               # the paving of the lower court; the ledge before the baths; the lane in the east
DEEP = LOW - 3.                                 # walls of the lower court go on down to here



# --- the tomb of the Shirvanshahs --------------------------------------------------------------------------------------------------------------------------
TOMB = [(-39.2, 3.0), (-37.2, -7.0), (-23.8, -4.3), (-25.9, 5.7)]          # corners: north-west, south-west, south-east, north-east
TOMB_TOP = LOW + 6.1
def tomb():
    t = TOMB_TOP; w = lambda u, z, ww, h, s: lattice(u, z, ww, h, s); c, W = (TOMB[2][0]*.5 + TOMB[3][0]*.5, TOMB[2][1]*.5 + TOMB[3][1]*.5), 4.8
    holes = {0: [w(5.1, LOW + 3.0, .72, 1.02, 'square'), slit(1.42, LOW + 1.6, .58), slit(8.75, LOW + 1.65, .58)], 1: [w(4.4, LOW + 3.0, .72, 1.0, 'square'), w(9.2, LOW + 3.0, .72, 1.0, 'square')],
             2: [w(1.45, LOW + 3.0, .72, 1.0, 'star'), gap(5.11, W), w(8.75, LOW + 3.0, .72, 1.0, 'star')], 3: [w(9.6, LOW + 3.0, .72, 1.0, 'square')]}
    ring(TOMB, DEEP, t, holes, 'tomb', 3, .22, .40, (.35, 1.05), .009, .010); e = np.array(TOMB[3]) - TOMB[2]; e /= np.linalg.norm(e); s, n = [tuple(np.array(c) + e*q) for q in (-W/2, W/2)]
    coping([n, TOMB[3], TOMB[0], TOMB[1], TOMB[2], s], t, .11, .24, .45, t + .16, closed=False); v = np.array([e[1], -e[0]])*1.62; k = [np.array(c) + e*q for q in (-W/2 + .03, W/2 - .03)]; roof([*TOMB[:3], tuple(k[0]), tuple(k[0] - v), tuple(k[1] - v), tuple(k[1]), TOMB[3]], t + .16); star_dome((-31.45, -.75), t + .16)
    portal(c, e, LOW, W, 8.3, 2.2, .55, 2.75, 6.55, 1.55, 3.95, 4, 9, high=.37, flutes=19, square=4.5, writing=(6.98, 7.52), carve=3.95, frame_=(.36, .86), door=leaf_door(W/2, .22, 1.0, 2.35, .35), shields=.26, seed=201, lines=2)
    hut((-33.9, 3.0), t + .16)

def hut(c, z):
    """The small house over the stairs on the roof of the tomb, with a sloping back (now under a solar panel)."""
    t = np.array([13.3, 2.7]); t /= np.linalg.norm(t); n = np.array([-t[1], t[0]]); p = lambda a, b: tuple(np.array(c) + t*a + n*b); A = [p(0, -.75), p(2.3, -.75), p(2.3, .75), p(0, .75)]; h = 1.95
    for i in range(4):
        with side(A[i], A[(i + 1) % 4], z) as L:
            o = [leaf_door(L/2, .02, .95, 1.62, .12, lin('a5662f'), False, False)] if i == 3 else []; out = None if i in (1, 3) else [(0, -.1), (L, -.1), (L, .45 if i == 0 else h), (0, h if i == 0 else .45)] if i in (0, 2) else None
            finestone.wall(0, L, -.1, h if i != 1 else .45, 0, [q.poly for q in o], outline=out, look=look('tomb', 210 + i), seed=210 + i, core=None); [q.fill() for q in o]
    q = lambda P, up: m.put('HeroPave', [(x, -y, zz) for (x, y), zz in P], [(t[0]*up[0], -t[1]*up[0], up[1])]*4, m.quads(1), [(0, 0), (1, 0), (1, 1), (0, 1)], PALE*.85); q([(A[0], z + h), (A[1], z + .45), (A[2], z + .45), (A[3], z + h)], (1.5/2.3, 1.))

def star_dome(c, z):
    """Eight sides with ribs on the corners; on each side a pointed field of coursed stone, and above it stars between smooth plates."""
    x, y = c; r, n = 3.36, 8; st = radians(101.3 - 22.5); drum, H = 1.16, 3.30
    ring(poly(x, y, r, n, st), z - .3, z + drum, {k: [slit(1.29, z + .32, .62, .26)] for k in (1, 3, 5, 7)}, 'tomb', 5, .28, .42, (.5, 1.0), .008, .009, drips=False)
    lid(poly(x, y, r - .007, n, st), z + drum - .001, GOLD*.6); R_ = finestone.smooth([(0, .985), (.16, .955), (.30, .895), (.51, .755), (.73, .515), (.88, .265), (1, .012)]); prof = lambda t: (r*R_(t), z + drum + H*t); rng = np.random.default_rng(6)
    light = PALE*[1.16, 1.165, 1.27]; pale, gold, dim = light, light*.66 + SAND*.09, light*.80          # one stone in two close shades: the stars show by their cut lines, not by paint
    Y = [([(.92, .01), (1, 0), (1, .35), (.45, .40)], gold, -.001), ([(.92, .01), (.45, .40), (.13, .385), (0, .34)], gold, -.001), ([(.13, .385), (.45, .40), (.13, .45)], dim, .0015), ([(0, .475), (.13, .45), (.45, .40), (.65, .485)], pale, .003),
         ([(.45, .40), (1, .35), (.65, .485)], pale, .003), ([(1, .35), (1, .63), (.85, .61), (.65, .485)], pale, .003), ([(0, .475), (.65, .485), (.85, .61), (.13, .62)], gold, -.001), ([(.13, .62), (.85, .61), (1, .63), (.25, .68)], pale, .003), ([(.25, .68), (1, .63), (1, .86), (.12, .86), (0, .76)], gold, -.001)]
    mid = [([(0, .34), (.13, .385), (.13, .45), (0, .475), (-.13, .45), (-.13, .385)], dim*.94, .0025), ([(0, .475), (.13, .62), (-.13, .62)], dim*.94, .0025), ([(-.13, .62), (.13, .62), (.25, .68), (0, .76), (-.25, .68)], pale, .003), ([(0, .76), (.12, .86), (-.12, .86)], pale, .003), ([(-1, .86), (1, .86), (1, .93), (-1, .93)], pale, .002), ([(-1, .93), (1, .93), (1, 1.), (-1, 1.)], pale, .002)]
    for i in range(n):
        with facet(x, y, st, n, i, prof, H) as half:
            put = lambda q, s=1: [(a*half*s, b*H) for a, b in q]; al = [(put(q, s), t, o) for q, t, o in Y for s in (1, -1)] + [(put(q), t, o) for q, t, o in mid]
            # the two halves of the plate beside the pointed field are one stone
            inlay([a[0] for a in al], [a[1]*(1 + rng.normal(0, .045)) for a in al], [a[2] for a in al], H*.05, 60 + i, .006, .008, soft=[put([(.92, .01), (.45, .40)], s) for s in (1, -1)])
            tri = put([(-.92, .01), (.92, .01), (0, .34)]); finestone.wall(-half, half, 0, H*.34, 0., outline=tri, look=look('tomb', 70 + i), seed=70 + i, low=.26, high=.36, length=(.4, .8)); q = put([(-1, 0), (1, 0), (.92, .01), (-.92, .01)]); inlay([q], [pale], [0.], .5, 80 + i)
    finestone.body(x, -y, [(R - .05, h - .02) for R, h in (prof(t) for t in np.linspace(0, .97, 12))], n, -st)
    for i in range(n):          # the ribs
        a = st + tau*i/n; e = np.array([cos(a), sin(a)]); s = np.array([-e[1], e[0]]); T = np.concatenate([[-1.], np.linspace(0, .97, 15)]); V, N = [], []
        for t in T: R, h = prof(max(t, 0)); h = z - .2 if t < 0 else h; w = .075*(1 - .55*max(t, 0)); o = R + .014; V += [(*(np.array(c) + e*(R - .08) + s*w*1.3), h), (*(np.array(c) + e*o + s*w*.8), h + .02*(t > 0)), (*(np.array(c) + e*o - s*w*.8), h + .02*(t > 0)), (*(np.array(c) + e*(R - .08) - s*w*1.3), h)]
        V = np.array(V); F = m.grid_faces(4, len(T)); n_ = V[:, :2] - c; relief_put(V, F, np.concatenate([n_*1., .35*np.ones((len(V), 1))], 1), light*1.04)
    spun(x, -y, [(.42, prof(.93)[1]), (.30, z + drum + H*.985), (.12, z + drum + H + .06), (.02, z + drum + H + .10)], 0, look('pale'), 7)




# --- the palace mosque and its minaret -----------------------------------------------------------------------------------------------------------------------
MINARET = (-13.12, -9.92); BLOCK_TOP, HALL_TOP = LOW + 8.2, LOW + 6.6
def minaret(z0=BLOCK_TOP - .3, x=MINARET[0], y=MINARET[1]):
    """A round shaft, an inscription, two rows of stalactites under the balcony, a thinner shaft and a cap like a melon."""
    s = .0505; r = 1.55; Z = lambda px: BLOCK_TOP + .15 + (299 - px)*s; lk = look('smooth', 90)
    rows = finestone.heights(z0, Z(157), .24, .34, 9); spun(x, -y, [(r + .03*(1 - (h - z0)/(Z(157) - z0)), h) for h in rows], 0, look('court', 89), 9, size=(.45, .85))
    band_ring(x, y, r + .012, Z(157), Z(146)); spun(x, -y, [(r - .04, Z(146)), (r + .06, Z(146)), (r + .07, Z(145)), (r + .02, Z(144)), (r + .0, Z(141))], 0, lk, 10)
    k = 20; b0, b1, b2, b3 = r, r + .22, r + .36, r + .46; circle = lambda q, n, shift=0.: np.array([(-q*cos(tau*(i + shift)/n), -q*sin(tau*(i + shift)/n)) for i in range(n + 1)])
    with centre(x, y):
        stalactite([(circle(b0, k), circle(b1, k), Z(141), Z(131)), (circle(b1, k, .5), circle(b2, k, .5), Z(131), Z(124))], fine=(5, 5), tone=SAND, seed=4, tip=1.15)
        stalactite([(circle(b2 - .10, 2*k), circle(b3, 2*k), Z(124), Z(116.5))], fine=(4, 5), tone=SAND*1.03, seed=5, foot=.30, tip=1.0)
    for q, h in ((b1, Z(131)), (b2, Z(124))): m.turned(x, -y, [(q - .3, h - .014), (q, h - .014), (q, h - .002), (q - .3, h - .002)], 96, tone=SAND*.8)
    m.turned(x, -y, [(r - .03, Z(160)), (r - .03, Z(141)), (b1 - .10, Z(131)), (b2 - .16, Z(124)), (b2 - .16, Z(116))], 48, tone=SAND*.6)          # a core, so no slit shows through
    spun(x, -y, [(b2 - .3, Z(116.6)), (b3 - .03, Z(116.6)), (b3 + .05, Z(115.8)), (b3 + .05, Z(114.6)), (b3, Z(114.2)), (b3, Z(107.8)), (b3 + .03, Z(107.4)), (b3 + .03, Z(106.8)), (b3 - .25, Z(106.6)), (1.0, Z(106.6))], 0, look('pale', 91), 11, size=(.9, 1.5))
    u = 1.18; top = Z(47); spun(x, -y, [(u, h) for h in finestone.heights(Z(106.6), top, .20, .30, 12)], 0, lk, 12, size=(.4, .75)); melon(x, y, u, top, 1.05)
    R, zf = b3 - .02, Z(106.8); n = 96          # the iron rail
    for h, t in ((.98, .022), (.12, .014), (.55, .010)): m.tube([(x + R*cos(tau*i/60), -(y + R*sin(tau*i/60)), zf + h) for i in range(61)], t, 6, 'HeroIron', IRON)
    a = tau*np.arange(n)/n; m.turned(x + R*np.cos(a), -(y + R*np.sin(a)), [(.0085, zf - .02), (.0085, zf + .98)], 4, mat='HeroIron', tone=IRON)
    a = tau*np.arange(8)/8; m.turned(x + R*np.cos(a), -(y + R*np.sin(a)), [(.022, zf - .02), (.022, zf + 1.02)], 6, mat='HeroIron', tone=IRON)

BLOCK = [(-22.4, -8.3), (-22.4, -14.7), (-11.7, -14.7), (-11.5, -8.3)]
HALL = [(-21.3, -14.7), (-21.3, -22.15), (-19.7, -22.1), (-18.0, -20.9), (-11.9, -20.8), (-11.7, -14.7)]
def mosque():
    """The north part is a little higher; on it the small dome and the minaret; behind it the hall with the large dome."""
    L = LOW; q = lambda u, z, w=.56, h=.60: lattice(u, L + z, w, h, 'square', .14); W = 4.5; c = 6.1
    n = Opening(c, L, W - .3, 7.45, lambda o: None); holes = {0: [q(1.5, 5.35), q(4.2, 5.35), q(4.15, 3.3)], 3: [n], 2: [q(2.2, 5.1), q(4.6, 3.2)]}
    ring(BLOCK, DEEP, BLOCK_TOP, holes, 'smooth', 11); coping(BLOCK, BLOCK_TOP, .05, .13, .30, BLOCK_TOP + .02); roof(BLOCK, BLOCK_TOP + .02)
    with side(BLOCK[3], BLOCK[0], L) as l:          # the frame in the north front, a wide low arch in it
        a, b, H = c - W/2 + .25, c + W/2 - .25, 7.35; around(m.rect(c, W - .5, 0, H), [(0, -.335), (0, -.10), (.10, -.10), (.10, 0), (.16, 0)][::1], 0, stone=.7); A = m.point(c, 2.7, 0, 5.75, 9, 62., .62)
        finestone.wall(a - .08, b + .08, 0, H + .08, -.32, [A], look=look('smooth', 31), seed=31); around([tuple(q) for q in m.grow(A, .0013)], [(0, -1.2), (0, 0), (.10, .03), (.16, 0)], -.32, stone=.5); d = leaf_door(c, .1, 1.15, 2.4, .25); w = lattice(c, 3.75, .62, .8, 'star', .12)
        finestone.wall(c - 1.36, c + 1.36, 0, 5.76, -1.52, [d.poly, w.poly], look=look('smooth', 32), seed=32)
        with m.at(0, 1.52): d.fill(); w.fill()
        m.box(a - .1, b + .1, -1.65, .03, -.3, .012, mat='HeroPave', tone=PALE*.8, bevel=0)
    H = {0: [q(3.2, 4.1), q(5.6, 2.2)], 1: [], 3: [q(3., 3.6)], 4: [q(2.0, 3.6), q(4.4, 3.6)]}; ring(HALL, DEEP, HALL_TOP, H, 'smooth', 12, skip=(5,)); coping(HALL[:], HALL_TOP, .05, .13, .30, HALL_TOP + .02); roof(HALL, HALL_TOP + .02)
    bowl(-16.75, -17.75, 2.72, HALL_TOP + .02, 4.0, .75, 41, 8); bowl(-18.9, -11.6, 2.1, BLOCK_TOP + .02, 2.55, .15, 43); minaret()


# --- the gate of Murad -------------------------------------------------------------------------------------------------------------------------------------------
def murad(c=(54.35, -17.5), turn=-.045, z=EAST):
    """The gate in the east wall."""
    e = np.array([-sin(turn), cos(turn)]); portal(c, e, z, 4.05, 8.35, 1.95, .35, 2.30, 6.85, 1.45, 4.50, 4, 9, high=.37, flutes=19, square=4.5, writing=(7.36, 7.70), carve=4.3, panel=1.75, frame_=(.30, .44), door=leaf_door(4.05/2, .06, 1.95, 3.0, .3), shields=.27, seed=101, back_door=leaf_door(4.05/2, .12, 2.1, 3.2, .3), sill=False)
    n = np.array([cos(turn), sin(turn)]); b = np.array(c) - n*1.6          # behind it two walls fall away to the court
    for s in (-1, 1):
        o, i = b + e*s*4.05/2, b + e*s*(4.05/2 - .75); far = lambda q: q - n*4.6
        for p, q, lo in ((o, far(o), s < 0), (i, far(i), s > 0)):
            A = [(0, -3.), (4.6, -3.), (4.6, 3.4), (0, 8.2)] if not lo else None
            with (side(tuple(q), tuple(p), z) if lo else side(tuple(p), tuple(q), z)): finestone.wall(0, 4.6, -3, 8.2, 0, outline=[(0, -3.), (4.6, -3.), (4.6, 8.2), (0, 3.4)] if lo else A, deep=-.6, look=look('smooth', 111 + s), seed=111 + s)
        with side(tuple(far(o)), tuple(far(i)), z) if s > 0 else side(tuple(far(i)), tuple(far(o)), z): finestone.wall(0, .75, -3, 3.4, 0, look=look('smooth', 114), seed=114)
        sloped([tuple(o), tuple(far(o)), tuple(far(i)), tuple(i)], [z + 8.2, z + 3.4, z + 3.4, z + 8.2])


# --- walls and gates of the lower court --------------------------------------------------------------------------------------------------------------------------
NG = np.array([-21.8, 11.3])                    # middle of the north gate
def north_gate(z=LOW + 1.2, W=3.6, H=5.8, back=1.15):
    """The gate to the lane in the north: a frame, a row of small niches under its top, a sunk field and a pointed door of dark wood."""
    e = np.array([-33.2, -5.4]); e /= np.linalg.norm(e); n = np.array([e[1], -e[0]])*1.; n = np.array([e[1], -e[0]]); a, b = [NG + e*s*W/2 + n*.28 for s in (-1, 1)]; P = [a, b, b - n*back, a - n*back]; u = W/2
    with side(a, b, z) as L:
        A = m.point(u, 1.95, 0, 3.45, 9); finestone.wall(0, W, -4.4, H, 0, [m.rect(u, W - .5, 0, H - .75)], look=look('tomb', 121), seed=121); around(m.rect(u, W - .5, 0, H - .75), [(0, -.10), (0, -.03), (.06, 0)], 0, stone=.7)
        finestone.wall(.21, W - .21, 0, H - .71, -.09, [m.rect(u, W - 1.1, 0, H - 1.3)], look=look('tomb', 122), seed=122); around(m.rect(u, W - 1.1, 0, H - 1.3), [(0, -.09), (0, -.03), (.05, 0)], -.09, stone=.7)
        finestone.wall(.51, W - .51, 0, H - 1.26, -.17, [A], look=look('tomb', 123), seed=123); around([tuple(q) for q in m.grow(A, .0013)], [(0, -.45), (0, 0), (.05, .03), (.13, .03), (.16, 0)], -.17, stone=.45); a_ = np.array(m.grow(A, .004)); m.flat([tuple(q) for q in a_], -.60, 'HeroWood', lin('4a2a22'), uv=np.stack([(a_[:, 0] - u)/1.95 + .5, a_[:, 1]/2.4], 1))
        for x in np.arange(.30, W - .30, .15):          # the small niches
            m.box(x - .012, x + .012, 0, .045, H - .58, H - .30, tone=SAND, bevel=0)
        m.moulding([(0, 0), (W, 0)], [(0, H - .30), (.05, H - .28), (.05, H - .22), (0, H - .20)], stone=.8); m.moulding([(0, 0), (W, 0)], [(0, H - .66), (.04, H - .64), (.04, H - .60), (0, H - .58)], stone=.8)
    for i in (1, 2, 3):
        with side(P[i], P[(i + 1) % 4], z) as L: finestone.wall(0, L, -4.4, H, 0, look=look('rough', 124 + i), seed=124 + i)
    coping([tuple(p) for p in P], z + H, .10, .20, .3, z + H + .1); roof(P, z + H + .1, tint=.8)

TEETH = [(-15.1, 12.2), (-14.05, 4.9), (-13.4, .1), (-12.2, -8.3)]
def low_walls():
    """The wall round the lower court: north to the lane, west over the baths, south beside the houses; the toothed wall in the east with the inner gate."""
    L = LOW; e = np.array([-33.2, -5.4]); e /= np.linalg.norm(e); g0, g1 = NG - e*1.75, NG + e*1.75; z = lambda x: L + 4.9 + (x + 23.6)/(-46 + 23.6)*(-1.7); ft = lambda x: L + 1.2 - (-23.6 - x)*.095 - 3.5
    fence([tuple(g1), (-43.3, 7.8), (-46.0, 8.6)], .75, [ft(-23.6), ft(-43), ft(-46)], [z(-23.6), z(-43.3), z(-46)], 'rough', 301, slits=(2.1, 1.25), inner=L - 3.)
    d = through(19.6, L + .12, 1.45, 2.35, .85); fence([(-46.0, 8.6), (-41.4, -16.8), (-39.5, -15.7), (-35.9, -21.9), (-22.4, -22.2), (-21.35, -22.15)], .85, [BATH - 3.1]*2 + [L - 4.1]*4, [L + 3.2]*6, 'rough', 311, low=.23, high=.40, length=(.40, 1.0), slits=(2.75, 1.05), holes={0: [d]}, inner=L - 3.)
    fence([(-15.1, 12.35), tuple(g0)], .7, L - 1.8, [L + 5.0, L + 5.0], 'rough', 321, inner=L - 3.); north_gate()
    # the toothed wall, outer face to the path in the east (going north)
    P = TEETH[::-1]; q = {2: [], 1: [through(2.42, L + .9, 1.25, 2.3, .5)]}; tops = [L + 3.75, L + 3.75, L + 3.9, L + 4.2]; fence(P, .5, L - 3., tops, 'rough', 331, low=.22, high=.36, length=(.35, .8), inner=L - 3., cope=False, holes=q); gate = (L + 3.75, L + 3.9)
    T = [tuple(np.array(p) - k*.012) for p, k in zip(P, mitres(P))]          # a hair behind the faces of the wall
    for i in (0, 2): teeth(T[i], T[i + 1], tops[i], tops[i + 1], .476, seed=340 + i)
    on_top(P, .5, tops, SAND*.8)
    inner_gate()

def inner_gate():
    """The gate house between the lower court and the path to the upper one: a deep vault with benches, and in its back the small door in the toothed wall."""
    L = LOW; b, a = np.array(TEETH[1]), np.array(TEETH[2]); t = (a - b)/np.linalg.norm(a - b); W = np.linalg.norm(a - b); w = np.array([t[1], -t[0]]); w = w if w[0] < 0 else -w; D = 2.6; b, a = b + w*.5, a + w*.5; P = [b + w*D, a + w*D, a, b]; H = 5.0; u = W/2
    with side(P[0], P[1], L) as l:
        A = m.point(u, 2.95, 0, 4.35, 10, 66., .5); finestone.wall(0, W, -3, H, 0, [m.rect(u, W - 1.3, 0, H - .28)], look=look('rough', 351), seed=351); around([tuple(q) for q in m.grow(m.rect(u, W - 1.3, 0, H - .28), .0013)], [(0, -.085), (0, 0)], 0, stone=.6)
        finestone.wall(.61, W - .61, 0, H - .24, -.07, [A], look=look('rough', 352), seed=352); around([tuple(q) for q in m.grow(A, .0013)], [(0, -D + .08), (0, 0)], -.07, stone=.42, tone=GOLD*.9); o = m.rect(u, 1.3, .3, 2.85); finestone.wall(u - 1.6, u + 1.6, 0, 4.4, -D + .08, [o], look=look('rough', 353), seed=353); around(o, [(0, -.12), (0, 0)], -D + .08, skip_foot=False, stone=.6)
        for s in (-1, 1): m.box(u + s*1.475, u + s*.95, -D + .05, .35, -.1, .55, mat='HeroPave', tone=SAND*.9, bevel=.02)
    for i in (1, 3):
        with side(P[i], P[(i + 1) % 4], L) as l: finestone.wall(0, l, -3, H, 0, look=look('rough', 354 + i), seed=354 + i)
    with side(P[2], P[3], L) as l: finestone.wall(0, l, 3.4, H, 0, look=look('rough', 359), seed=359)
    coping([tuple(p) for p in P], L + H, .05, .20, .35, L + H + .1); roof(P, L + H + .1, tint=.8)


import divankhana, residence, grounds
PARTS = [tomb, mosque, murad, low_walls, *divankhana.PARTS, *residence.PARTS, *grounds.PARTS]
def build(parts=None):
    for f in PARTS:
        if not parts or f.__name__ in parts: f()


def hull():
    import hull as h; h.hull()
