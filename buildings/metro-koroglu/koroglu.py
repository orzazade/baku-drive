"""Koroğlu (1972, as rebuilt in 2011): square columns of waved granite below and steel above, dark slats between them, white beams at the sides. x along the track, y = 0 the middle, z = 0 the platform. Sizes: README.md."""
import numpy as np
import stones, columns as c, shallow as sh, stations as st
from core import Part, lin, shapes
from stations import flat

ARTIST = 1
stones.use({'Waves': (stones.waves(), 3.), 'Bricks': (stones.slabs(3.4, (.283,), (.42, .62, .85), ('b9b8b4', 'a9a7a2', 'c8c6c0', '9b9a97'), (.4, .27, .2, .13), '77736d', .5, seed=4), 3.4)},
           stones.sheet('Koroğlu', 'red', ((('Heydər Əliyev prospekti', 'Heydar Aliyev avenue'), ('Olimpiya stadionu', 'Olympic stadium'), ('Avtobuslar', 'Buses')), (('Heydər Əliyev prospekti', 'Heydar Aliyev avenue'), ('Ziya Bünyadov prospekti', 'Ziya Bunyadov avenue')))))
BAY, ROW, COLS, END = 6.0, 1.95, 16, 3.0
SLAT, TOP, RIB = 4.20, 4.95, 4.35                       # lower face of the slats, ceiling at the sides, lower edge of its beams
HALF, SIDE = .28, 2.55                                  # half a column, half width of the slatted part
STONE, CORN, BASE = 2.66, 2.86, -.55                    # wall behind the track: top of the bricks, of the dark band, foot of the bricks
SLATE = '3f444c'
WAVE = ('ffffff', 'f3f3f1', 'ffffff', 'e9eae8')


def floor(p, x0, x1, cols): c.floor(p, x0, x1, WAVE, (1.2, .94), pads=[(c.square(x, s*ROW, .56), SLATE) for x in cols for s in (1, -1)], mat='Waves', lo=.92, hi=1.06)


def ceiling(p, x0, x1, lamps, beams):
    """Slats across the middle with square lamps, white beams from there to the walls."""
    c.slats(p, x0, x1, -SIDE, SIDE, SLAT, .125, .035, .09, '7d8187', '26282b', 'y', [(x - .52, x + .52, -.56, .56) for x in lamps])
    for x in lamps: c.panel(p, x, 0, SLAT + .02, .94, 1.02, 19500, 4800, 2, 2, 'c9cbcd')
    W = sh.WALL + .30; X = np.linspace(x0, x1, 4)
    for s in (1, -1):
        for a, b in zip(X[:-1], X[1:]): flat(p, 'Paint', [(a, s*SIDE, SLAT), (b, s*SIDE, SLAT), (b, s*SIDE, TOP), (a, s*SIDE, TOP)], (0, s, 0), 'd9dade')
        c.sheet(p, X, sorted((s*SIDE, s*W)), TOP, 'eceef6'); u, v = sorted((s*SIDE, s*W))
        for x in beams: p.prism('Paint', [(x - .34, TOP), (x - .20, RIB), (x + .20, RIB), (x + .34, TOP)], u, v, 'y', 'f0f1f8', (False, False), closed=False)
        for a in np.arange(x0 + .1, x1 - .5, 2.9): p.box('Paint', (a, s*(SIDE + .03) - .03, SLAT + .06), (a + 2.7, s*(SIDE + .03) + .03, SLAT + .14), 'cfd1d6'); p.box('Lamp', (a + .05, s*(SIDE + .03) - .02 + s*.05, SLAT + .08), (a + 2.65, s*(SIDE + .03) + .02 + s*.05, SLAT + .135)); p.light((a + 1.35, s*(SIDE + .14), SLAT + .11), (2.5, .05), 6200, 6500, look=[0., s*.93, .25])


def bay():
    p = Part('KorogluBay', 'One bay of the hall, 6.0 m: floor with a dark plate round each column, slatted ceiling with a square lamp, white beams at the sides, the two columns', seed=1); p.length = BAY; m = BAY/2; floor(p, 0, BAY, (m,)); ceiling(p, 0, BAY, (0. + m,), (1., 3., 5.))
    for s in (1, -1): c.pillar(p, m, s*ROW, HALF, [(0, .17, 'Granite', SLATE, .004), *[(z, z + .612, 'Waves', ('d8d8d2', 'c4c4bd', 'e6e6e0'), .012) for z in (.17, .785, 1.40)], (2.015, 2.63, 'Waves', ('d8d8d2', 'c4c4bd'), .012), (2.63, SLAT, 'Metal', 'd0d4d8', -.012)]); [p.box('Paint', (m - HALF - .0135, s*ROW - HALF - .0135, z - .003), (m + HALF + .0135, s*ROW + HALF + .0135, z + .003), '3c3f40', skip='zZ') for z in (.785, 1.40, 2.015)]; [p.box('Paint', (m + a - .003, s*ROW + b*(HALF - .012) - .002, 2.64), (m + a + .003, s*ROW + b*(HALF - .012) + .002, SLAT), '5b5e62', skip='zZ') for a in (-.09, .09) for b in (1, -1)]
    return p


def end():
    p = Part('KorogluEnd', 'Last 3 m of the platform before the stairs; x = 0 fits the bays', seed=2); p.length = END; floor(p, 0, END, ()); ceiling(p, 0, END, (), (1.,)); return p


def edge(): return c.edge('KorogluEdge', 'Six metres of the platform edge: grey stone, a line of white light behind it', [(-.60, -.53, 'Granite', SLATE), (-.53, -.49, 'Lamp', 'ffffff'), (-.49, -.42, 'Granite', SLATE), (-.42, 0., 'Granite', ('a8a9a8', '9a9b9b', 'b3b3b1'))], light=(420, 6000))


def trackwall(): return c.trackwall('KorogluWall', 'Six metres of the wall behind the track: grey marble in long bricks, dark base and band, white wall over it', [(-1.05, BASE, -.012, 'Granite', '4a4e55'), (BASE, STONE, 0., 'Bricks', 'ffffff'), (STONE, CORN, -.018, 'Granite', '464a5c'), (CORN, TOP, .10, 'Paint', 'eceefa')])


def emblem():
    """A round shield of steel bars, as a photo of the opening shows one at the end of the hall. Our own drawing."""
    p = Part('KorogluShield', 'Round shield of steel rings and bars on a post, 1.1 m across, at the side of the platform', seed=8, limit=4000); z = 1.32; k = np.linspace(0, 2*np.pi, 33)
    for r, w in ((.55, .022), (.40, .012), (.17, .014)): p.rod('Metal', [(r*np.cos(a), 0, z + r*np.sin(a)) for a in k[:-1]], w, 8, 'c2b48e' if r < .5 else 'b9bdc0', close=True)
    for a in k[:-1:4]: p.rod('Metal', [(.17*np.cos(a), .0, z + .17*np.sin(a)), (.54*np.cos(a + .3), .0, z + .54*np.sin(a + .3))], .010, 6, 'b9bdc0')
    p.box('Metal', (-.05, -.04, .03), (.05, .04, z - .56), '8d9194', skip='zZ'); p.box('Metal', (-.25, -.16, 0), (.25, .16, .03), '8d9194', skip='z'); p.hits_box((-.55, -.1, 0), (.55, .1, 1.9)); return p


# ---- stairs and the hall upstairs
def rest(p, x0, x1, z): st.lay(p, st.grid(x0, x1, -sh.SIDE, sh.SIDE, .75, .75, 0), z, {}, lambda k: ('Granite', lin('83868a')*p.r.uniform(.85, 1.15)))
def well(): return sh.well('KorogluStairs', 'Stairs from the platform to the hall, two flights of seventeen steps, 6 m wide, between walls of grey marble', dict(wall=('Bricks', 'f2f2f0'), end=('Paint', 'e9ebf2'), step='a4a7ab', rest=rest, warm=5000, lumen=11000), ceiling=TOP + .1)


HALL = dict(L=22., W=8.5, H=2.95, wall=('Bricks', 'efeee6'), skirt=(.56, '30353c'), doors=[(17.9, 1, 2.7, 2.30)], desk=(-2.6, 2.6, .95, 1.95), warm=5000)
ROWS, ARCH = 3.24, 3.75


def hall_floor(p):
    dark = [[(0, s*ROWS - .11), (22., s*ROWS - .11), (22., s*ROWS + .11), (0, s*ROWS + .11)] for s in (1, -1)] + [[(x - .1, -ROWS + .11), (x + .1, -ROWS + .11), (x + .1, ROWS - .11), (x - .1, ROWS - .11)] for x in (3., 10.)]
    c.floor(p, 0, 22., ('d6cfc2', 'c5bfb4', 'e2dccf', 'b9b6ae'), (1.2, .94), y=8.5, pads=[(o, '2f343b') for o in dark], mat='Waves', lo=.9, hi=1.05, hit=False)


def hall_ceiling(p):
    """Between the rows a bright vault over a line of bulbs, beside them low and level."""
    H = HALL['H']; b0, b1 = ROWS - .30, ROWS + .30; X = np.linspace(0, 22., 12); Q = [(y, H + (ARCH - H)*np.sqrt(max(0, 1 - (y/(b0 - .02))**2))) for y in (b0 - .02)*np.sin(np.linspace(-np.pi/2, np.pi/2, 17))]; st.bow(p, 'Paint', Q, X, 'ffffff', toward=(0, -1))
    for x, s in ((0., 1), (22., -1)): p.oriented('Paint', [(x, y, z) for y, z in Q], [(s, 0, 0)]*len(Q), [(y, z) for y, z in Q], [(0, i, i + 1) for i in range(1, len(Q) - 1)], 'fbfbfa')
    for s in (1, -1):
        p.box('Paint', (0, min(s*b0, s*b1), 2.52), (22., max(s*b0, s*b1), H), 'e9e9e6', skip='ZxX'); q = sorted((s*b0, s*8.5)); c.sheet(p, np.linspace(0, 22., 7), np.linspace(*sorted((s*b1, s*8.5)), 3), H - .12, 'e4e4e0'); q = sorted((s*(b0 - .16), s*b0)); p.box('Paint', (0, q[0], H - .06), (22., q[1], H - .02), '8b8a86', skip='xX')
        for i in range(44): x = .25 + i*.5; p.box('Lamp', (x - .03, s*(b0 - .09) - .03, H - .02), (x + .03, s*(b0 - .09) + .03, H + .035), skip='z')
        for x in np.arange(1.1, 22., 2.2): p.light((x, s*(b0 - .09), H + .06), (1.9, .06), 9000, 4300, look=[0., -s*.75, .65])
        for x in (2.5, 7., 11.5, 16., 20.): c.tube(p, x - .7, x + .7, s*5.9, H - .20, 5200, 4600)


def hall_pillars(p):
    for s in (1, -1):
        for x in sh.PILLARS: c.pillar(p, x, s*ROWS, .28, [(z, z + .50, 'Waves', ('a9a193', '968f84', 'b9b0a0')) for z in (-.02, .48, .98, 1.48)] + [(1.98, 2.52, 'Waves', ('a9a193', 'b9b0a0'))]); [p.box('Paint', (x - .2815, s*ROWS - .2815, z - .003), (x + .2815, s*ROWS + .2815, z + .003), '26282a', skip='zZ') for z in (.48, .98, 1.48, 1.98)]


HALL.update(floor=hall_floor, ceiling=hall_ceiling, pillars=hall_pillars); N = 'Koroglu'
PIECES = {'KorogluBay': bay, 'KorogluEnd': end, 'KorogluEdge': edge, 'KorogluWall': trackwall, 'KorogluStairs': well, 'KorogluHall': lambda: c.hall('KorogluHall', 'Hall with the turnstiles, 22 by 17 m: a bright vault between two rows of granite pillars', HALL), 'KorogluShield': emblem,
          'KorogluName': lambda: c.name('KorogluName', 'The name in steel letters, 4.2 m wide, and the stations towards Həzi Aslanov on red plates', 'KOROĞLU', .27, 2.35, [f'p{i}' for i in range(11, 5, -1)]), 'KorogluName2': lambda: c.name('KorogluName2', 'The same with the stations towards İçərişəhər', 'KOROĞLU', .27, 2.35, [f'p{i}' for i in range(0, 7)]),
          'KorogluSeat': lambda: c.seat('KorogluSeat', 'Seat of grey steel on one foot, at a column'), 'KorogluScreen': lambda: c.screen('KorogluScreen', SLAT - 3.15), **c.signs(N, .22), **c.steel_goods(N), **sh.mouths('KorogluMouth', TOP + .15, 'dfe1ea')}
