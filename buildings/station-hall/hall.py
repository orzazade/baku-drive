"""The hall and office tower of Baku's main station (1977, dressed again in 2017). x to the right of the front that looks west to the metro square, y to the back, z up. Sizes: README.md."""
import numpy as np
from math import pi
import mason as m, finestone as f, folded as k

WHITE, ALU, GREY, SAND = np.array([.59, .582, .565]), np.array([.46, .485, .515]), np.array([.255, .25, .24]), np.array([.69, .515, .315])
FLOOR, DARK, FRAME, ROOF = np.array([.30, .285, .27]), np.array([.075, .078, .085]), np.array([.20, .195, .18]), np.array([.36, .37, .38])
X, YF, YB = 66.90, -25.0, 24.25                      # half the length, front and back of the roof edge
LOW, UP = (3.80, 6.45), (13.20, 16.0)                # the two bands
IN, GF, UF, PF = 5.6, .60, 6.25, 5.90                  # how far the walls lie back; floors: below, gallery, platform side
TX, TY, TZ = (32.6, 61.2), (-19.3, -3.2), (15.6, 55.0)       # the tower
GROUND = -3.0
CW, CD = .72, 1.40                                     # a column: its face, its depth
FRONT = np.linspace(X - 1.75, -X + 1.75, 25); SIDE = np.linspace(YF + 1.75, YB - 1.75, 9)
AWAY, STEP = 61.3, 57.4                                # up to here the back towards the old station is closed; there it steps back and grows higher
END = 31.0                                             # there the old station touches; beyond it the platform side begins


def flat(mat, P, n, tone): m.put(mat, P, [n]*4, m.quads(1), [(p[0]/m.TILE, p[1]/m.TILE) for p in P], tone)


def edges(z0, z1, x0=-X, sides='fseb'):
    """A band round the roof: f front, s the right end, b back, n the left end."""
    if 'f' in sides:
        with m.at(0, YF): k.fascia(x0, X, z0, z1, 0., ends=(.45, .45), white=WHITE)
    if 's' in sides:
        with m.at(X, 0, 1): k.fascia(YF + .30, YB - .30, z0, z1, 0., ends=(.32, .32), white=WHITE)


def column(x, y, z0, z1, along, tone=GREY):
    """A blade of grey stone slabs. along: 0 its narrow face looks to the front or back, 1 to the ends."""
    sx, sy = (CW, CD) if along == 0 else (CD, CW); z1 += .098                   # up to the ceiling
    if abs(abs(x) - FRONT[0]) < .01 and along == 0 and y < 0: sx = CD
    n = max(1, round((z1 - z0)/.56)); h = (z1 - z0)/n; t = tone*(1 + m.rng.normal(0, .05, n))[:, None]
    m.boxes([(x, -y, z0 + (i + .5)*h) for i in range(n)], (sx, sy, h - .010), tone=t, bevel=.008); m.box(x - sx/2 + .012, x + sx/2 - .012, -y - sy/2 + .012, -y + sy/2 - .012, z0 - .01, z1, tone=GREY*.35, bevel=0); a, b = sx/2 + .001, sy/2 + .001
    m.boxes([(x + p*a, -y + q*b, (z0 + z1)/2) for p in (-1, 1) for q in (-1, 1)], (.022, .022, z1 - z0 - .004), 'HeroMetal', (.52, .52, .51), bevel=0); m.box(x - a - .012, x + a + .012, -y - b - .012, -y + b + .012, z0 - .02, z0 + .10, mat='HeroMetal', tone=(.36, .36, .355), bevel=.004)


def ceiling(x0, x1, y0, y1, z, tone=(.60, .60, .59), lamps=True):
    U, W = [np.linspace(a, b, max(1, round((b - a)/s)) + 1) for a, b, s in ((x0, x1, 1.35), (y0, y1, 1.40))]; g = .006; V = [(p, -q, z) for a, b in zip(U, U[1:]) for c, d in zip(W, W[1:]) for p, q in ((a + g, c + g), (b - g, c + g), (b - g, d - g), (a + g, d - g))]
    m.put('HeroPanel', V, [(0, 0, -1)]*len(V), m.quads(len(V)//4), [(0, 0)]*len(V), np.repeat(np.asarray(tone)*(1 + m.rng.normal(0, .012, len(V)//4))[:, None], 4, 0)); flat('HeroPanel', [(x0, -y0, z + .02), (x1, -y0, z + .02), (x1, -y1, z + .02), (x0, -y1, z + .02)], (0, 0, -1), np.asarray(tone)*.2)
    if lamps:
        for x in np.arange(x0 + 1.4, x1 - .5, 2.7):
            for y in ((y0 + y1)/2,) if y1 - y0 < 7 else np.arange(y0 + 2, y1 - 1, 4.): m.turned(x, -y, [(.10, z - .02), (.13, z - .02), (.13, z + .012)], 12, mat='HeroPanel', tone=(.8, .8, .78)); m.put('HeroLamp', [(x + .11*np.cos(a), -y + .11*np.sin(a), z - .021) for a in np.linspace(0, 2*pi, 13)[:-1]], [(0, 0, -1)]*12, [[0, i, i + 1] for i in range(1, 11)], [(0, 0)]*12, (.95, .93, .86))


def paving(x0, x1, y0, y1, z, size=.9):
    keep = m.TRIM, m.TONES; m.TRIM = FLOOR*1.45; m.TONES = np.array([m.TRIM*q for q in (1., 1.07, .94, 1.12, .88)]); m.slab(x0, x1, -y1, -y0, z, True, size=size, tint=1., grey=0.); m.TRIM, m.TONES = keep


def stone(u0, u1, z0, z1, d, holes=(), seed=1, tone=None):
    """Pale sawn stone in long low slabs, as on the walls behind the columns."""
    tone = SAND if tone is None else tone; n = max(2, round((z1 - z0)/.42)); H = [m.rect((a + b)/2, b - a, c, e) for a, b, c, e in holes]
    f.wall(u0, u1, z0, z1, d, H, zs=np.linspace(z0, z1, n + 1), length=(1.0, 1.7), look=lambda n_, u, z, r: (tone*(1 + r.normal(0, .05, n_))[:, None]*(1 + r.normal(0, 1, n_)[:, None]*[.012, 0, -.03]), r.normal(0, .001, n_)), seed=seed, bevel=.004, sink=.006, core=(0., 0.))
    for a, b, c, e in holes: m.around(m.rect((a + b)/2, b - a, c, e), [(0, -.22), (0, -.004), (.004, 0.)], d, skip_foot=False, tone=tone*.9)


def shopfront(u0, u1, z0, z1, d, door=False):
    t = DARK*1.6; m.box(u0, u1, d - .12, d + .035, z1 - .24, z1, mat='HeroMetal', tone=t*1.3); z1 -= .24; w = 2.0; c = (u0 + u1)/2; parts = [(u0, u1)]
    if door: parts = [(u0, c - w/2), (c + w/2, u1)]
    for a, b in parts:
        if b - a > .4: k.glasswall(a, b, z0 + .16, z1, d, 1.45, (.80, 1.), tone=t, kinds=SHOP); m.box(a, b, d - .10, d + .02, z0, z0 + .16, mat='HeroMetal', tone=t*1.2)
    if door:
        k.glasswall(c - w/2, c + w/2, z0 + 2.38, z1, d, 2.1, (1.,), tone=t); m.box(c - w/2, c + w/2, d - .1, d + .10, z0, z0 + .02, mat='HeroMetal', tone=(.42, .42, .41))
        for q in (-1, 1):
            a, b = sorted((c + q*.012, c + q*(w/2 - .03))); k.window(a, b, z0 + .02, z0 + 2.38, d - .02, 1, tone=t*1.2, kind=(0, 1, 8, 9), frame=.075); m.tube([(c + q*.13, d - .02, z0 + .80), (c + q*.13, d + .055, z0 + .84), (c + q*.13, d + .055, z0 + 1.76), (c + q*.13, d - .02, z0 + 1.80)], .016, 8, 'HeroMetal', (.55, .55, .54))


# --- the long front and the right end: two storeys of columns -----------------------------------------------------------------------------------------------------------------
def front():
    edges(*UP, sides='fs'); edges(*LOW, sides='fs'); wy, wx = YF + IN, X - IN
    for x in FRONT: column(x, YF + 1.75, GF, LOW[0], 0); column(x, YF + 1.75, UF, UP[0], 0)
    for y in SIDE[1:]: column(X - 1.75, y, GF, LOW[0], 1); column(X - 1.75, y, UF, UP[0], 1)
    ceiling(-X + .1, X - .1, YF + .1, wy + .05, LOW[0] + .10); ceiling(-X + .1, X - .1, YF + .1, wy + .05, UP[0] + .10); ceiling(wx - .05, X - .1, wy + .05, YB - .1, LOW[0] + .10); ceiling(wx - .05, X - .1, wy + .05, YB - .1, UP[0] + .10)
    paving(-X + .1, X - .1, YF + .1, wy, UF); paving(wx, X - .1, wy, YB - .1, UF); paving(-X + .1, X, YF + .1, wy, GF); paving(wx, X - .1, wy, YB - .1, GF)
    # the long wall behind the columns, below: shops between piers of stone; above: glass out by the columns, and three open bays at the right end
    with m.at(0, wy):
        hs = []; x = -X + 1.2; i = 0
        while x < wx - 6: w = (6.2, 4.6, 7.4, 3.2)[i % 4]; hs.append((x, x + w, GF + .02, 3.35)); x += w + (1.1, .8, 1.5, 2.4)[i % 4]; i += 1
        stone(-X + .2, wx, GF - .06, LOW[0] + .17, 0., hs, 5)
        for i, h in enumerate(hs): shopfront(*h, -.16, door=i % 2 == 0)
        up = [(48.6 - 4.9, 48.6 - .3, 6.27, 9.0), (49.3, 52.3, 6.27, 9.0), (54.0, 57.4, 6.27, 9.0), (43.8, 47.2, 10.6, 12.2), (49.0, 53.0, 10.6, 12.2), (54.6, 59.6, 10.6, 12.2)]; stone(41.5, wx, UF - .06, UP[0] + .17, 0., up, 6); [k.glasswall(*h, -.16, 1.2, (1.,)) for h in up]
    with m.at(0, YF + .62): k.glasswall(-X + .5, FRONT[4] - .3, UF, UP[0] + .10, 0., 1.8, (.36, .70, 1.), tone=(.42, .43, .44), post=.05, kinds=HALL)
    with m.at(FRONT[4] - .30, 0, 1): k.glasswall(YF + .62, wy, UF, UP[0] + .10, 0., 1.6, (.36, .70, 1.), tone=(.42, .43, .44), post=.05, kinds=HALL)
    with m.at(wx, 0, 1):
        lo = [(-17.6, -11.4, GF + .02, 3.35), (-9.6, -4.4, GF + .02, 3.35), (-1.2, 3.8, GF + .02, 3.35), (6.2, 8.0, GF + .02, 2.75), (11.2, 16.8, GF + .02, 3.35)]; stone(wy, YB - 1.85, GF - .06, LOW[0] + .17, 0., lo, 7); [shopfront(*h, -.16, door=i in (1, 4)) for i, h in enumerate(lo)]
        hi = [(-18.0, -13.0, 6.27, 9.3), (-11.4, -6.4, 6.27, 9.3), (-3.6, 1.6, 6.27, 9.3), (3.4, 7.8, 6.27, 9.3), (10.2, 11.5, 7.4, 9.2), (-18.4, -13.6, 10.6, 12.3), (-12.2, -7.4, 10.6, 12.3), (-6.0, -1.2, 10.6, 12.3), (.2, 5.0, 10.6, 12.3), (6.4, 11.2, 10.6, 12.3), (12.6, 17.4, 10.6, 12.3)]; stone(wy, YB - 1.85, UF - .06, UP[0] + .17, 0., hi, 8); [k.glasswall(*h, -.16, 1.2, (1.,)) for h in hi]
    # three low steps all along, and a wall down into the ground under them
    n = 4; h = GF/n
    for i in range(n):
        o = .34*(n - i) - .02; z0, z1 = (GROUND if i == 0 else i*h - .05), (i + 1)*h - (.004 if i == n - 1 else 0.); L = np.linspace(-X + .005*i, X + o, 60); c = [((a + b)/2, -(YF - o + .5*(o + .12)), (z0 + z1)/2) for a, b in zip(L, L[1:])]; m.boxes(c, (L[1] - L[0] - .004, o + .12 + .008*i, z1 - z0), tone=FLOOR*1.25*(1 + m.rng.normal(0, .05, len(c)))[:, None])
        L = np.linspace(YF + .12, YB - .005*i, 26); c = [(X + (o - .12)/2, -(a + b)/2, (z0 + z1)/2) for a, b in zip(L, L[1:])]; m.boxes(c, (o + .12 + .008*i, L[1] - L[0] - .004, z1 - z0), tone=FLOOR*1.25*(1 + m.rng.normal(0, .05, len(c)))[:, None])


def frame(a, b, c, e, d=0.):
    """A flat metal band round a window."""
    m.around(m.rect((a + b)/2, b - a, c, e), [(-.02, 0.), (-.02, .03), (.09, .03), (.09, 0.)], d, 'HeroPanel', skip_foot=False, tone=ALU*1.2)


# --- the back: closed beside the old station, a glass hall towards the platforms ----------------------------------------------------------------------------------------------------
def back():
    with m.at(0, YB, 2): k.fascia(-X, X, *UP, 0., ends=(.45, .45), white=WHITE); k.fascia(-X, -57.4, *LOW, 0., ends=(.45, .45), white=WHITE)
    with m.at(57.4, 0, 3): m.box(-YB + .06, -YB + 1.5, -.30, -.006, LOW[0] + .003, LOW[1] - .003, mat='HeroPanel', tone=WHITE*.95)
    yb = YB - 1.5
    WOOD = (.23, .12, .07); ROOM = (0, 1, 8, 9, 3, 11); wx = X - IN
    with m.at(0, yb, 2):                                                                       # plates of blue-grey metal with small windows, shops below
        hs = [(-55.6, -51.0, 7.0, 8.4), (-48.6, -44.0, 7.0, 8.4), (-41.6, -37.0, 7.0, 8.4), (-55.6, -51.0, 10.0, 11.4), (-48.6, -44.0, 10.0, 11.4), (-41.6, -37.0, 10.0, 11.4), (-55.4, -51.6, .10, 3.1), (-50.4, -46.6, .10, 3.1), (-45.2, -41.4, .10, 3.1)]
        k.panels(-STEP, -END, .02, 12.35, 0., hs, (1.18, 1.36), ALU, even=.035); [k.window(*h, -.10, 4, tone=WOOD, kind=ROOM) for h in hs[:6]]; [shopfront(*h, -.12, door=True) for h in hs[6:]]
        for h in hs[:6]: frame(*h)
        m.box(-STEP - .06, -END - .02, -.35, .10, 12.35, 12.60, mat='HeroPanel', tone=ALU*1.25); m.box(-AWAY - .05, -END, -.6, -.02, GROUND, .02, tone=FLOOR); m.box(-STEP - .05, -END, -.3, .05, GROUND, .018, tone=FLOOR)
        k.panels(-STEP, -END, 12.55, UP[0] + .1, -1.6, (), (2.4, .8), ALU*.45); flat('HeroRoof', [(-STEP, -1.7, 12.5), (-END, -1.7, 12.5), (-END, 0., 12.5), (-STEP, 0., 12.5)], (0, 0, 1), ROOF); flat('HeroPanel', [(-STEP, -1.7, UP[0] + .108), (-END, -1.7, UP[0] + .108), (-END, 1.3, UP[0] + .108), (-STEP, 1.3, UP[0] + .108)], (0, 0, -1), (.5, .5, .5))
        hs = [(-60.4, -58.5, 7.0, 8.4), (-60.4, -58.5, 10.0, 11.4), (-59.9, -58.8, .10, 2.4)]; k.panels(-wx, -STEP + .02, .02, UP[0] + .1, -.35, hs, (1.0, 1.36), ALU, even=.035); [k.window(*h, -.45, 2, tone=WOOD, kind=ROOM) for h in hs[:2]]; k.window(*hs[2], -.45, 1, tone=ALU*.8, kind=(0, 1))
        for h in hs[:2]: frame(*h, -.35)
        for u, z in ((-53.4, 12.62), (-47.2, 12.62), (-44.9, 12.62), (-39.5, 12.62)): m.box(u, u + .84, -.95, -.60, z, z + .60, mat='HeroPanel', tone=(.5, .5, .49)); m.box(u + .10, u + .56, -.61, -.595, z + .08, z + .52, mat='HeroMetal', tone=(.09, .09, .09))
    with m.at(STEP, 0, 1): k.panels(yb - .36, yb, .02, 12.35, 0., (), (.4, 1.36), ALU)
    with m.at(STEP, 0, 3): k.panels(-yb + .36, -yb + 1.7, 12.3, UP[0] + .16, 0., (), (1.4, .9), ALU); m.box(-yb + .33, -yb + .42, -.08, .012, 12.3, UP[0] + .16, mat='HeroPanel', tone=ALU)
    ceiling(STEP, wx - .05, yb - .4, YB - .2, LOW[0] + .10, lamps=False); ceiling(STEP - .03, wx - .05, yb - .45, YB - .1, UP[0] + .10, lamps=False); paving(STEP, wx, yb - .36, YB - .2, UF)
    with m.at(0, YB, 2): m.box(-X, -wx + .3, -.5, -.10, GROUND, GF - .005, tone=FLOOR*1.2)
    # the hall towards the platforms: columns, dark plates beside the old station, then glass
    gy = YB - 4.6; m.box(END - .30, END + .012, -YB - .002, -YB + .30, GROUND, PF - .12, tone=FLOOR*1.35)
    for x in FRONT:
        if x < END - 1.: column(x, YB - 1.75, PF, UP[0], 0, GREY*[1.75, 1.72, 1.66])
    ceiling(-X + .1, END, gy - .05, YB - .2, UP[0] + .10); paving(-X + .1, END + .1, gy - .05, YB - .28, PF)
    with m.at(0, YB, 2): stone(-END, X, GROUND, PF - .10, -.01, (), 12, FLOOR*1.35); L = np.linspace(-END, X, 80); m.boxes([((a + b)/2, -.135, PF - .06) for a, b in zip(L, L[1:])], (L[1] - L[0] - .005, .33, .14), tone=FLOOR*1.5*(1 + m.rng.normal(0, .04, 79))[:, None])          # the coping of the terrace
    with m.at(END, 0, 1): stone(yb - .40, YB - .006, GROUND, PF - .004, 0., (), 13, FLOOR*1.35)
    with m.at(END, 0, 3): k.panels(-YB + .35, -gy, PF - .06, UP[0] + .16, 0., (), (1.5, 1.4), ALU*.6)
    with m.at(END + .13, 0, 1): k.panels(yb - 1.75, YB - .35, PF - .06, UP[0] + .16, 0., (), (1.2, 1.4), ALU*.6); m.box(YB - .37, YB - .31, -.15, .012, PF - .06, UP[0] + .16, mat='HeroPanel', tone=ALU*.7); m.box(yb - .1, YB - .312, -.16, .01, PF - .13, PF - .05, mat='HeroPanel', tone=ALU*.7)      # its other side
    with m.at(0, gy, 2): k.panels(-END, -24.6, PF - .05, UP[0] + .16, 0., (), (1.6, 1.4), GREY*.55, even=.05); k.glasswall(-24.6, X - .3, PF, UP[0] + .12, 0., 1.52, (.36, .68, 1.), tone=(.17, .17, .175)); [m.box(x - .05, x + 2.95, .02, .34, PF + 2.55, PF + 2.72, mat='HeroMetal', tone=(.3, .3, .3)) for x in (-8.6, -3.2, 2.2)]


# --- the left end stands against other houses: plain ----------------------------------------------------------------------------------------------------------------------------
def left():
    for a, b in ((YF + .20, YF + .46), (YB - .46, YB - .004)): m.box(-X - .02, -X + .37, -b, -a, GROUND, UP[0] + .16, tone=GREY)                              # stone posts at both ends of the wall
    with m.at(-X + .32, 0, 1): stone(YF + .3, YF + IN + .02, 0., LOW[0] + .17, 0., (), 21); k.panels(YB - 4.65, YB - .3, PF - .03, UP[0] + .16, 0., (), (1.45, 1.4), GREY*.9)
    with m.at(-X, 0, 3): k.fascia(-YB + .30, -YF - .30, *UP, 0., ends=(.32, .32), white=WHITE); k.panels(-YB + .3, -YF - .3, .02, UP[0] + .05, -.12, [(-18., -12.6, 8.2, 10.), (-9., -3.6, 8.2, 10.), (0., 5.4, 8.2, 10.), (9., 14.4, 8.2, 10.)], (1.5, 1.36), ALU*1.05); [k.window(a, a + 5.4, 8.2, 10., -.22, 4, kind=(0, 1, 8, 9)) for a in (-18., -9., 0., 9.)]; m.box(-YB, -YF, -.5, -.08, GROUND, .02, tone=FLOOR)


# --- roofs --------------------------------------------------------------------------------------------------------------------------------------------------------------------------
def roof():
    z = UP[1] - .28; flat('HeroRoof', [(-X + .25, -YF - .25, z), (X - .25, -YF - .25, z), (X - .25, -YB + .25, z), (-X + .25, -YB + .25, z)], (0, 0, 1), ROOF)
    x0, x1, y0, y1, zt = -62.4, 24.5, -18.5, 17.6, 18.25                                       # the raised roof over the hall, with a strip of plates round it
    for q, y, t, a, b in ((0, y0, 0, x0, x1), (x1, 0, 1, y0, y1), (0, y1, 2, -x1, -x0), (x0, 0, 3, -y1, -y0)):
        with m.at(q, y, t): k.panels(a, b, z, zt, 0., (), (1.35, 9.), WHITE*.86, even=.02); m.box(a - .05, b + .05, -.3, .07 - .003*(t % 2), zt - .004*(t % 2), zt + .12 - .004*(t % 2), mat='HeroPanel', tone=WHITE*.95)
    flat('HeroRoof', [(x0, -y0, zt + .02), (x1, -y0, zt + .02), (x1, -y1, zt + .02), (x0, -y1, zt + .02)], (0, 0, 1), ROOF*1.15)
    for x in np.arange(x0 + 4, x1 - 6, 8.): m.box(x, x + 3.6, 2.2, 5.2, zt, zt + .55, mat='HeroPanel', tone=WHITE*.8); m.box(x + .3, x + 3.3, 2.5, 4.9, zt + .5, zt + .58, mat='HeroMetal', tone=(.10, .12, .14))
    for x in (26.4, 28.3, 30.2): m.turned(x, -16.0, [(.72, z), (.74, z + 1.5), (.52, z + 1.78), (.2, z + 1.86), (.02, z + 1.86)], 20, False, mat='HeroPanel', tone=(.62, .63, .62))          # water tanks beside the tower
    for x, y, w, dd, h in ((-20, 21.0, 2.2, 1.2, 1.3), (6, 21.0, 2.2, 1.2, 1.3), (45, 4.5, 3.4, 2.2, 1.7), (52, 9., 2.4, 1.6, 1.2), (40, 14., 2.6, 1.8, 1.5)): m.box(x - w/2, x + w/2, -y - dd/2, -y + dd/2, z, z + h, mat='HeroPanel', tone=(.52, .53, .53)); m.box(x - w/2 + .15, x + w/2 - .15, -y + dd/2, -y + dd/2 + .03, z + .2, z + h - .2, mat='HeroMetal', tone=(.12, .12, .12))


SHOP, HALL = tuple(range(24, 32)), (18, 19, 20, 21)          # cells of the picture of the panes: lit shops, the gallery
def signs():
    # names of shops on the lower band, all invented; their places and colours as on the photograph of November 2024
    for (x, y, turn), q in (((0, YF + .02, 0), ((47.5, 'XƏZƏR MODA', (.03, .10, .52)), (24., 'ÇİNAR KAFE', (.50, .03, .03)), (12., 'KİTAB EVİ', (.06, .06, .065)), (-14., 'GÜNEŞ OPTİKA', (.02, .24, .20)))), ((X - .02, 0, 1), ((2., 'XƏZƏR MODA', (.03, .10, .52)),))):
        with m.at(x, y, turn):
            for u, text, tone in q: k.letters(text, u, LOW[0] + .92, .19, .92, .10, tone, middle=True)
    t = 'BAKI DƏMİR YOLU VAĞZALI'; z = UP[1] + .10
    for x, y, turn, a, h in ((0, YF + .22, 0, 48.3, 1.25), (X - .22, 0, 1, .4, 1.25), (0, YB - .22, 2, -12.5, 1.40)):
        with m.at(x, y, turn):
            L = k.letters(t, a, z, 0., h, .10, WHITE*1.05, long=16.6); m.boxes([(a + L/2, -.10, z + .25), (a + L/2, -.10, z + h*.75)], (L, .04, .04), 'HeroMetal', (.4, .4, .4), bevel=0); u = np.arange(a + .3, a + L, 1.6); m.boxes([(q, -.10, z + h*.35) for q in u], (.04, .05, h*.9), 'HeroMetal', (.4, .4, .4), bevel=0)


# --- the tower -------------------------------------------------------------------------------------------------------------------------------------------------------------------------
ROWS_, FL = 12, 2.80; DIM = (0, 1, 8, 9, 16, 17)*9 + (2, 3, 5, 10, 12)
def tower():
    x0, x1 = TX; y0, y1 = TY; z0, z1 = TZ; base = UP[1] - .05; head = base + ROWS_*FL; E = .52; w = x1 - x0
    for t, y in ((0, y0), (2, y1)):
        with m.at((x0 + x1)/2, y, t):
            a, b = -w/2 + E, w/2 - E; wide, pair, one = 3.42, 2.26, 1.16; s = (b - a)/(5*wide + 4*pair + 2*one); wide, pair, one = wide*s, pair*s, one*s; cells = [(one, 1)]
            for i in range(5): cells += [(wide, 4)] + ([(pair, 2)] if i < 4 else [])
            cells.append((one, 1)); fins, u = [a], a; spots = []
            for q, n in cells: spots.append((u, u + q, n)); u += q; fins.append(u)
            for i in range(ROWS_):
                zb = base + i*FL; band(a, b, zb)
                for l, r, n in spots:
                    if n == 2: c = (l + r)/2; k.window(l + .05, c - .04, zb + 1.42, zb + FL + .02, -.20, 1, tone=FRAME, kind=DIM); k.window(c + .04, r - .05, zb + 1.42, zb + FL + .02, -.20, 1, tone=FRAME, kind=DIM); m.box(c - .05, c + .05, -.32, .10, zb + 1.40, zb + FL + .01, mat='HeroPanel', tone=WHITE*.9)
                    else: k.window(l + .05, r - .05, zb + 1.42, zb + FL + .02, -.20, n, tone=FRAME, kind=DIM)
            for u in fins[1:-1]: m.box(u - .06, u + .06, -.34, .46, base, head + .02, mat='HeroPanel', tone=WHITE*.98)
            for c in [(l + r)/2 for l, r, n in spots if n == 2]: m.box(c - .045, c + .045, -.30, .44, base, head + .02, mat='HeroPanel', tone=WHITE*.98)
            for l, r in ((-w/2, a), (b, w/2)): m.box(l, r, -.40, .50, base - .4, z1, mat='HeroPanel', tone=WHITE*.97)
            m.box(a, b, -.40, .06, head + .001, head + .42, mat='HeroPanel', tone=(.055, .055, .06)); k.fold(a, b, head + .42, z1 - .55, .30, .92, 4, white=WHITE*1.02, out=.16); m.box(a, b, -.40, .50, z1 - .55, z1, mat='HeroPanel', tone=WHITE*.98); m.box(a, b, -.37, .30, head + .42, head + .44, mat='HeroPanel', tone=WHITE*.9); m.box(a, b, -.4, .10, head + .43, z1 - .54, mat='HeroPanel', tone=WHITE*.7)
    dd = y1 - y0
    for t, x in ((1, x1), (3, x0)):
        with m.at(x, (y0 + y1)/2, t):
            a, b = -dd/2 - .10, dd/2 + .10; n = round((z1 - .55 - base)/1.12); n += n % 2
            for l, r in ((a + .30, -.62), (.62, b - .30)): k.fold(l, r, base, z1 - .55, .12, .92, n, white=WHITE*1.02, out=.14); m.box(l, r, -.35, -.02, base - .3, z1 - .5, mat='HeroPanel', tone=WHITE*.6)
            for l, r in ((a - .22, a + .30), (b - .30, b + .22)): m.box(l, r, -.40, .30, base - .4, z1 - .01, mat='HeroPanel', tone=WHITE*.97)
            m.box(a + .30, b - .30, -.40, .30, z1 - .55, z1 - .012, mat='HeroPanel', tone=WHITE*.98)
            for q in (-1, 1): m.box(*sorted((q*.62, q*.50)), -.55, .26, base - .3, z1 - .55, mat='HeroPanel', tone=WHITE*.93)
            for i in range(13): zb = base + i*FL; zz = min(zb + FL, z1 - .55); m.box(-.50, .50, -.60, -.20, zb, min(zb + 1.42, zz), mat='HeroPanel', tone=WHITE*.72); zz > zb + 1.9 and k.window(-.50, .50, zb + 1.42, zz, -.28, 1, tone=FRAME, kind=DIM)
    m.box(x0 + .2, x1 - .2, -y1 + .2, -y0 - .2, z1 - .7, z1 - .28, mat='HeroRoof', tone=ROOF); m.box(40., 52., 7.6, 13., z1 - .3, z1 + 1.1, mat='HeroPanel', tone=WHITE*.8); m.box(41.4, 44., 13.02, 13.05, z1 - .1, z1 + .9, mat='HeroMetal', tone=(.1, .1, .1))
    for x, h in ((46.4, 5.2), (47.0, 4.4), (43.2, 2.6)): m.tube([(x, 9.0, z1 + 1.), (x, 9.0, z1 + h)], (.05, .02), 6, 'HeroMetal', (.5, .5, .5))


def band(a, b, zb):
    """The white band under a row of windows: it leans out over the row below."""
    p = [(-.34, zb), (.02, zb), (.30, zb + .62), (.30, zb + 1.34), (.25, zb + 1.42), (-.34, zb + 1.42)]; n = 9; U = np.linspace(a, b, n + 1); V, N, C = [], [], []
    for (d0, h0), (d1, h1) in zip(p, p[1:]):
        l = np.hypot(d1 - d0, h1 - h0); nd, nz = (h1 - h0)/l, -(d1 - d0)/l
        for u0, u1 in zip(U, U[1:]): g = .006*(d0 > .2 and d1 > .2); V += [(u0 + g, d0, h0), (u1 - g, d0, h0), (u1 - g, d1, h1), (u0 + g, d1, h1)]; N += [(0, nd, nz)]*4; C += [WHITE*k.rng.uniform(.95, 1.01)]*4
    m.put('HeroPanel', V, N, m.quads(len(V)//4), [(v[0]/m.TILE, v[2]/m.TILE) for v in V], np.array(C)); m.box(a + .01, b - .01, -.5, .24, zb + .60, zb + 1.40, mat='HeroPanel', tone=WHITE*.4, bevel=0)


def cores():
    """Dark closed blocks inside, so that no look through a joint gets behind the walls."""
    gy, yb, wy, wx = YB - 4.6, YB - 1.5, YF + IN, X - IN; t = SAND*.08
    m.box(-X + .45, END - .12, -(YB - .12), -(gy - .10), GROUND, PF - .16, tone=t, bevel=0); m.box(-X + .45, wx - .40, -(gy - .40), -(wy + .40), GROUND, UP[0] + .06, tone=t, bevel=0); m.box(END + .20, wx - .42, -(yb - .55), -(gy - .5), GROUND, 12.2, tone=t, bevel=0); m.box(TX[0] + .8, TX[1] - .8, -TY[1] + .6, -TY[0] - .6, UP[1] - .1, TZ[1] - .72, tone=t, bevel=0)


PARTS = dict(cores=cores, front=front, back=back, left=left, roof=roof, signs=signs, tower=tower)
def build(some=None):
    for n, g in PARTS.items():
        if not some or n in some: g()


def hull():
    """What cars bump into. The rows of columns stand open: a car fits between them."""
    b = m.hull_box; wy, wx = YF + IN, X - IN
    b(-X, X + 1.3, YF - 1.3, YB, GROUND, GF/2); b(-X, X, YF, YB, GROUND, GF); b(-X, wx, wy, YB - 1.5, GF, LOW[0]); b(-X, X, YF, YB - 1.5, LOW[0], UF); b(wx, X, YB - 1.5, YB, LOW[0], UF); b(-X, END, YB - 1.5, YB, GF, PF); b(-X, wx, wy, YB - 4.6, UF, UP[0]); b(-X, FRONT[4] - .3, YF + .5, wy, UF, UP[0]); b(END, AWAY, YB - 4.6, YB - 1.5, UF, UP[0]); b(-X, X, YF, YB, *UP); b(TX[0], TX[1], TY[0], TY[1], UP[1], TZ[1]); b(-62.4, 24.5, -18.5, 17.6, UP[1], 18.3)
    for x in FRONT: b(x - .36, x + .36, YF + 1.05, YF + 2.45, GF, LOW[0]); x > FRONT[4] - .2 and b(x - .36, x + .36, YF + 1.05, YF + 2.45, UF, UP[0]); x < END - 1. and b(x - .36, x + .36, YB - 2.45, YB - 1.05, PF, UP[0])
    for y in SIDE[1:]: b(X - 2.45, X - 1.05, y - .36, y + .36, GF, LOW[0]); b(X - 2.45, X - 1.05, y - .36, y + .36, UF, UP[0])
