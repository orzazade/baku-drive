"""The old Baku railway station of 1884, stone by stone. x to the right of the front, y to the back, z up from the pavement at the middle steps. Sizes: README.md."""
import numpy as np
from math import sin, cos, pi, tau, hypot, radians as rad
import mason as m, finestone as f, moorish as k, folded as f2, clipped

LIGHT, SAND, BASALT, CREAM = np.array([.665, .585, .465]), np.array([.470, .382, .276]), np.array([.400, .345, .270]), np.array([.66, .60, .49])
WOOD, DARK, IRON = np.array([.215, .080, .040]), np.array([.050, .029, .024]), (.36, .38, .385)
ZINC, SHEET = np.array([.33, .335, .345]), np.array([.27, .275, .285])
# --- plan -----------------------------------------------------------------------------------------------------------------------------------------------------------
END, PAV, MID, IN = 43.55, 28.50, 11.60, 6.30           # half the length; where the wings meet the pavilions; the middle block; the inner edge of its towers
YP, YW, YM, YC, YF = -11.45, -10.92, -12.30, -11.35, -14.05       # fronts: pavilions and towers, wings, raised bays, middle, porch
YB, YWB = 11.45, 10.20                                  # backs: pavilions and middle, wings
WINGS = (13.30, 16.75, 20.10, 23.45, 26.85)             # windows of a wing, from the middle block outwards
BAYS = (3.17, 7.45, 11.85); RAISED = (4.95, 9.95)       # windows of a pavilion and its raised bay, from the outer corner inwards
GROUND, BACK = -3.0, 4.30                               # so deep go the walls; the platforms at the back lie this much higher than the square
# --- rows of stone: light and dark by turns, one light and one dark row make .70 m -----------------------------------------------------------------------------------
PL, LEDGE = .36, 2.12
ROWS = np.array(sorted([LEDGE] + [2.55 + .7*i for i in range(18)] + [2.88 + .7*i for i in range(18)]))
def is_light(z): return ((np.asarray(z) - 2.55) % .7 < .33) & (np.asarray(z) > 2.55)


def look(kind):
    """How stones look: 's' in stripes, 'd' all sand, 'l' all light."""
    def g(n, u, z, rng):
        a = is_light(z) if kind == 's' else np.full(n, kind == 'l'); t = np.where(a[:, None], LIGHT, SAND)*(1 + rng.normal(0, np.where(a, .055, .075)))[:, None]; warm = rng.normal(0, 1, n)[:, None]*np.array([.010, 0, -.022])
        old = rng.random(n) < .05; t = t*(1 + warm); t[old] *= rng.uniform(.80, .92, old.sum())[:, None]; return t, rng.normal(.001, .0025, n)
    return g


seed = [100]
def patch(u0, u1, z0, z1, d, holes, kind, core=(0., 0.), drips=(), length=(.42, .95)):
    seed[0] += 1; near = [h for h in holes if min(p[0] for p in h) < u1 and max(p[0] for p in h) > u0 and min(p[1] for p in h) < z1 and max(p[1] for p in h) > z0]
    f.wall(u0, u1, z0, z1, d, near, zs=ROWS, length=length, look=look(kind), seed=seed[0], bevel=.007, sink=.009, core=core, drips=drips)


def rustic(u0, u1, d, holes, core=(0., 0.), z1=LEDGE):
    """The foot of the walls: four rows of light blocks with wide brown joints."""
    seed[0] += 1; near = [h for h in holes if min(p[0] for p in h) < u1 and max(p[0] for p in h) > u0 and min(p[1] for p in h) < z1]; keep, f.JOINT = f.JOINT, .50
    f.wall(u0, u1, PL, z1, d, near, zs=np.linspace(PL, z1, 5), length=(.62, 1.05), look=look('l'), seed=seed[0], bevel=.026, sink=.024, core=core, drips=[(u0, u1, z1, .16, .5)]); f.JOINT = keep


def face(u0, u1, z1, d=0., holes=(), panels=(), core=(.0, .0), kind='s', z0=PL, drips=()):
    """One flat front: the foot, then stripes; inside the panels (u0, u1, z0, z1) all stones are sand."""
    if z0 < LEDGE: rustic(u0, u1, d, holes, core)
    zc = sorted({max(z0, LEDGE), z1} | {z for p in panels for z in p[2:] if max(z0, LEDGE) < z < z1})
    for a, b in zip(zc, zc[1:]):
        on = [p for p in panels if p[2] < b - .01 and p[3] > a + .01]; uc = sorted({u0, u1} | {round(u, 4) for p in on for u in p[:2] if u0 < u < u1})
        for i, (l, r) in enumerate(zip(uc, uc[1:])):
            inside = any(p[0] < (l + r)/2 < p[1] for p in on); patch(l, r, a, b, d, holes, 'd' if inside else kind, (core[0] if l == u0 else 0., core[1] if r == u1 else 0.), drips)


def gaps(u0, u1, cuts):
    """What is left of u0..u1 between the openings."""
    out, a = [], u0
    for l, r in sorted(cuts):
        if l > a + .02: out.append((a, min(l, u1)))
        a = max(a, r)
    return out + ([(a, u1)] if u1 > a + .02 else [])


def plinth(u0, u1, d, doors=(), ends=(0., 0.)):
    """The low plain foot, sand stone since the repair of 2017 (it was dark grey before), down into the ground. doors: (middle, width): there a step lies before the sill."""
    plinth.n = (plinth.n + 1) % 7; top = PL + .0013*plinth.n                      # where two meet at a corner their tops must not lie in one plane
    keep = m.TRIM, m.TONES; m.TRIM, m.TONES = BASALT, np.array([BASALT*q for q in (1., 1.1, .9, 1.2, .85)])
    for a, b in gaps(u0 - ends[0], u1 + ends[1], [(c - w/2, c + w/2) for c, w in doors]): m.moulding([(a - .0025, d), (b + .0025, d)], [(.075, -.03), (.075, PL - .07), (.02, top), (-.04, top), (-.04, -.03)], stone=1.1); m.box(a, b, d - .40, d + .074, GROUND, 0., tone=BASALT)
    m.TRIM, m.TONES = keep
    for c, w in doors:
        for q in (-1, 1): x = c + q*(w/2 + .06); m.box(x - .071, x + .071, d - .50, d + .070, -.03, PL + .0105, tone=BASALT*1.1); m.box(x - .070, x + .070, d - .50, d + .069, GROUND, 0., tone=BASALT)
        m.box(c - w/2 + .002, c + w/2 - .002, d - .45, d + .07, GROUND, .015, tone=BASALT*1.25)


plinth.n = 0


def ledge(u0, u1, z, d, out=.05, high=.10, cuts=(), tint=1.):
    for a, b in gaps(u0, u1, cuts): m.moulding([(a, d), (b, d)], [(0., z - high*.55), (out, z - high*.25), (out, z + high*.25), (0., z + high*.45)], tint=tint)


def cornice(path, z0, z1, closed=False, base=.30, out=.32, low=True):
    """The cornice in steps, each row standing out a little more, and the foot of the parapet. path: as in mason.moulding, along the wall."""
    h = z1 - z0; p = [(0., z0 - .10), (.05, z0 - .05), (.05, z0 + .03), (.085, z0 + .07), (.085, z0 + .30*h - .03), (.14, z0 + .30*h + .02), (.14, z0 + .30*h + .08), (.115, z0 + .30*h + .10), (.115, z0 + .58*h), (.21, z0 + .58*h + .07), (.21, z0 + .58*h + .13), (.19, z0 + .58*h + .15), (.19, z1 - .20), (out, z1 - .08), (out, z1)]
    m.moulding(path, p + [(.20, z1 + .02), (.20, z1 + base), (-.24, z1 + base), (-.24, z1 - .55)], closed=closed, stone=1.25, even=.07, wet=.36, caps=not closed)


def crown(a, b, z, ends=(True, True), **q):
    """Teeth on the parapet from corner a to corner b (x, y), outside to the right of the way."""
    t = round((np.arctan2(b[1] - a[1], b[0] - a[0]))/(pi/2)); L = hypot(b[0] - a[0], b[1] - a[1])
    with m.at(a[0], a[1], t): k.teeth(-.168 if ends[0] else 0., L + (.168 if ends[1] else 0.), z, -.16, .18, ends=ends, tone=SAND*1.22, **q)


# --- openings with all that belongs to them -----------------------------------------------------------------------------------------------------------------------------
def woodwork(op, d, zt, points, tone=WOOD, mull=True, grid=(), kind=None, dirt=None, bar=.045):
    """A window: frame, transom at zt, two leaves below, a star in the round above."""
    tone = tone*m.rng.uniform(.85, 1.15); inner = k.frame(op.line, d, .065, .10, tone); g = d - .075; lo, hi = op.uc - op.w/2 + .03, op.uc + op.w/2 - .03
    up = [p for p in inner if p[1] > zt + .01]; two = len(up) > 1; k.pane([[(lo, op.z0 + .02), (hi, op.z0 + .02), (hi, zt), (lo, zt)], [(hi, zt)] + [p for p in up] + [(lo, zt)]] if two else [inner], g, kind, dirt)
    b = lambda p, w=.06, h=.055: k.strip(p, w, h, g, tone=tone, mat='HeroWood', caps=False)
    if two: b([(lo, zt), (hi, zt)], .12, .065)
    zt = min(zt, op.top - .03)
    if mull: b([(op.uc, op.z0), (op.uc, zt)], .09, .06)
    for q in (-1, 1): b([(op.uc + q*(op.w/2 - .10), op.z0 + .05), (op.uc + q*(op.w/2 - .10), zt - .05)], .05, .045)
    for z in grid: b([(lo, z), (hi, z)], .035, .035)
    if points: r = op.r - .085; k.strip(k.arc(op.uc, op.zc, r, 0, tau, 33), .05, .05, g, True, tone, 'HeroWood'); k.star(op.uc, op.zc, r - .01, g, tone, points, bar)


def leaf(u0, u1, z0, z1, d, tone=DARK, rows=(.0, .32, .62, 1.), carve=True):
    """A wooden door leaf with sunk, carved fields."""
    m.box(u0, u1, d - .08, d, z0, z1, mat='HeroWood', tone=tone); w, h = u1 - u0, z1 - z0
    for a, b in zip(rows, rows[1:]):
        p = m.rect((u0 + u1)/2, w - .16, z0 + a*h + .07, z0 + b*h - .05); k.strip(p, .05, .028, d, True, tone*1.25, 'HeroWood'); c = (u0 + u1)/2; zc = (p[0][1] + p[2][1])/2; r = min(w - .16, p[2][1] - p[0][1])/2 - .06
        if carve and r > .06: k.strip([(c, zc - r), (c + r, zc), (c, zc + r), (c - r, zc)], .04, .022, d, True, tone*1.35, 'HeroWood')


def small_window(u, z0=9.72, w=.44, top=11.20, d=0., r=.27, seg=7, deep=.20, tone=WOOD, out=.035):
    op = k.bulb(u, w, z0, top - r, r, n=24); k.reveal(op, d, deep, .035, .02, .012, SAND); k.ring(u, op.zc, r + .075, r + .215, rad(-14), rad(194), seg, d, LIGHT, SAND*.95, out=out)
    woodwork(op, d - deep + .10, op.zc - r - .06, 0, tone, mull=False); k.strip([(u - w/2, op.zc - r*.75), (u + w/2, op.zc - r*.75)], .07, .05, d - deep + .03, tone=tone, mat='HeroWood', caps=False); m.box(u - w/2 - .05, u + w/2 + .05, d - deep, d + .035, z0 - .055, z0 + .006, tone=SAND*1.1); return op


def triplet(uc, d, n=3, z0=9.72, top=11.20, half=1.86, step=1.0, roof=11.90):
    """Small horseshoe windows side by side in a sunk field. Returns the hole for the wall."""
    b = d - .09; us = [uc + (i - (n - 1)/2)*step for i in range(n)]; ops = [small_window(u, z0, top=top, d=b, out=.035 + .0025*(i % 2)) for i, u in enumerate(us)]; sill = 9.55 if z0 < 10 else z0 - .12       # on a joint, else a thin slip of stone stays below
    patch(uc - half - .05, uc + half + .05, sill - .02, roof + .02, b, [h for o in ops for h in o.holes(.035)], 'd'); hole = m.rect(uc, 2*half, sill, roof)
    m.around(hole, [(-.004, -.10), (-.004, .0), (.05, .035), (.10, .035), (.13, 0.)], d, skip_foot=False, tone=SAND*1.05); m.box(uc - half + .02, uc + half - .02, b - .02, d + .05, sill - .01, sill + .07, tone=SAND*1.1); return [hole]


def bay(uc, d, door=False, side=1.95, star=8, low=True, floor=0.):
    """The tall field of a pavilion: a doorway or window below, a horseshoe window above, wedge stones round both. Returns holes and panels for the wall."""
    out = k.bulb(uc, 2.56, PL - .03, 7.42, 1.32, neck=(1.94, 5.85, 6.25)); b = d - .15; up = k.bulb(uc, 1.33, 4.20, 7.42, .89); lo = k.box(uc, 1.42, .02 if door else .70, 3.15)
    f.wall(uc - 1.36, uc + 1.36, PL - .08, 8.80, b, up.holes(.10) + (lo.holes(.04) if low else []), zs=ROWS, look=look('d'), seed=seed[0] + int(uc*10) % 97 + 500, bevel=.006, sink=.007, core=(0., 0.))
    m.around(out.line, [(0, -.17), (0, -.045), (.045, -.01), (.045, .03), (.10, .045), (.14, .03), (.15, 0.)], d, tone=SAND*1.08)
    k.ring(uc, 7.42, 1.48, 1.86, rad(-13), rad(193), 19, d, LIGHT, SAND*.95, out=.035); k.reveal(up, b, .24, .10, .05, .03, SAND*1.05)
    woodwork(up, b - .12, 6.38, star, grid=(5.35,), kind=None); m.box(uc - .80, uc + .80, b - .05, b + .11, 4.06, 4.206, tone=SAND*1.2)
    if low:
        k.reveal(lo, b, .22, .04, .03, .015, SAND*.95)
        if door: leaf(uc - .71, uc, .02, 2.45, b - .12, DARK*1.6); leaf(uc, uc + .71, .02, 2.45, b - .12, DARK*1.6); q = k.box(uc, 1.42, 2.45, 3.15); woodwork(q, b - .12, 9., 0, DARK*2, mull=False)
        else: woodwork(lo, b - .12, 2.50, 0, mull=True, grid=(1.6,)); m.box(uc - .8, uc + .8, b - .05, b + .10, .56, .69, tone=SAND*1.15)
    for q in (-1, 1):                                                                                               # brackets under the arch, two stones with a disc between them
        u = uc + q*1.10; m.boxes([(u, b + .06, 5.72), (u, b + .05, 5.52), (u, b + .045, 4.80), (u, b + .045, 5.10), (u, b + .045, 4.62)], [(.24, .13, .20), (.19, .10, .16), (.20, .09, .07), (.20, .09, .07), (.16, .09, .14)], tone=SAND*1.15); m.turned(u, b + .05, [(.02, 4.66), (.055, 4.70), (.055, 5.42), (.075, 5.46), (.02, 5.47)], 8, tone=SAND*1.12)
        m.box(uc + q*.56 - .27, uc + q*.56 + .27, b - .02, b + .04, 3.36, 3.74, tone=LIGHT)
    k.strip(k.arc(uc, 3.55, .17, 0, tau, 17), .05, .05, b, True, LIGHT*1.02); k.ring(uc, 3.55, .012, .15, 0, tau, 3, b, LIGHT, LIGHT, out=.03)
    k.strip([(uc - side, 7.05), (uc - side, 9.30), (uc + side, 9.30), (uc + side, 7.05)], .07, .046, d, tone=SAND*1.15); e = np.arccos(min((side - .06)/1.93, 1.)); k.strip(k.arc(uc, 7.42, 1.945, rad(-6) if side > 1.99 else e, pi - (rad(-6) if side > 1.99 else e)), .06, .0315, d, tone=SAND*1.15)
    for q in (-1, 1): a, z = uc + q*(side - .16), 9.14; k.strip([(a, z), (a, 8.40), (uc + q*(side - .78), z)], .05, .022, d, True, SAND*1.12)
    return out.holes(.0), [(uc - side, uc + side, 7.08, 9.18), (uc - 1.36, uc + 1.36, 6.38, 7.08)]


def lattice(u0, u1, z0, z1, d, step, fine=False):
    """A band of crossing light bars on a sunk ground, with a rim above and below."""
    h = z1 - z0; n = max(1, round((u1 - u0)/step)); w = (u1 - u0)/n; a, b = [], []
    for s in ((0, 1) if not fine else (0, 1, .5, 1.5)):
        p = [(u0 + i*w/2, (z0 if (i + int(s)) % 2 == 0 else z1) if s in (0, 1) else (z0 + h*(.25 if (i + int(s)) % 2 else .75))) for i in range(2*n + 1)]; k.strip(p, .075 if not fine else .05, .032 - .003*(0, .5, 1, 1.5).index(s), d, tone=LIGHT*1.02)
    for z in (z0 - .035, z1 + .035): k.strip([(u0, z), (u1, z)], .07, .045, d, tone=LIGHT*.97 if fine else SAND*1.1)


# --- the wings --------------------------------------------------------------------------------------------------------------------------------------------------------------
def wing(s):
    us = [s*u for u in WINGS]; a, b = sorted((s*MID, s*PAV)); holes, panels, low = [], [], []
    with m.at(0, YW):
        for i, u in enumerate(us):
            door = i == 2; w = 1.62 if door else 1.10; lo = k.bulb(u, w, .015, 2.43, .81, tip=66, neck=(w - .06, 2.12, 2.20)) if door else k.bulb(u, w, .62, 2.64, .57, tip=56, neck=(w - .13, 2.24, 2.32)); up = k.bulb(u, 1.12, 4.76, 7.27, .70)
            holes += lo.holes(.07) + up.holes(.10); low.append((u - w/2 - .13, u + w/2 + .13)); k.reveal(lo, 0., .30, .07, .05, .02, SAND*1.02); k.reveal(up, 0., .26, .10, .05, .03, SAND*1.05)
            p = 1.28 if door else 1.02; panels += [(u - p, u + p, 2.55, 3.95), (u - 1.31, u + 1.31, 6.38, 9.18)]; r = w/2 + .04; t = lo.zc + .06
            k.ring(u, t, r + .06, r + .36, rad(-4), rad(184), 11, 0., LIGHT, SAND*.95, out=.03); q = r + .42; tip = [(u + q*cos(x), t + q*sin(x)) for x in np.linspace(rad(-14), rad(62), 10)]; tip = tip + [(u, t + q*1.13)]; k.strip(tip + [(2*u - x, z) for x, z in tip[-2::-1]], .055, .044, 0., tone=SAND*1.15)
            k.strip([(u - p, 2.60), (u - p, 3.93), (u + p, 3.93), (u + p, 2.60)], .06, .035, 0., tone=SAND*1.12)
            k.ring(u, 7.27, .845, 1.16, rad(-33), rad(213), 17, 0., LIGHT, SAND*.95, out=.032); k.strip(k.arc(u, 7.27, 1.215, rad(-44), rad(224), 34), .06, .042, 0., tone=SAND*1.16)
            for q in (-1, 1):
                k.strip([(u + q*.84, 6.43), (u + q*1.31, 6.43), (u + q*1.31, 8.98), (u + q*.52, 8.98), (u + q*.40, 8.80), (u + q*.17, 8.74), (u + q*.10, 8.52)], .06, .04, 0., tone=SAND*1.16)
            if door:
                for x in (-1, 1): leaf(*sorted((u, u + x*w/2)), .02, 2.18, -.20, DARK)
                q = k.bulb(u, w - .06, 2.21, 2.43, .81, tip=66); woodwork(q, -.17, 9., 0, DARK*1.5, mull=False); k.strip([(u - w/2, 2.20), (u + w/2, 2.20)], .16, .06, -.20, tone=DARK*1.2, mat='HeroWood', caps=False)
            else: woodwork(lo, -.16, 2.28, 0, DARK*1.7, mull=True, grid=(1.15, 1.70)); m.box(u - .66, u + .66, -.25, .07, .50, .615, tone=SAND*1.2)
            woodwork(up, -.14, 6.46, 4, grid=(), bar=.055); m.box(u - .72, u + .72, -.2, .10, 4.61, 4.75, tone=SAND*1.18)
        dr = [(u - .75, u - .55, 4.62, .30, 1.1) for u in us] + [(u + .55, u + .75, 4.62, .30, 1.1) for u in us] + [(a, b, 9.50, .13, .55)]
        face(a, b, 9.58, 0., holes, panels, drips=dr); plinth(a, b, 0., [(us[2], 1.88)]); ledge(a, b, LEDGE, 0., .05, .11, low, .95); ledge(a, b, 4.38, 0., .03, .07); cornice([(a, 0.), (b, 0.)], 9.62, 11.20); 
        k.drainpipe(s*(PAV - .22), 0., .30, 9.75, tone=IRON); k.drainpipe(s*(MID + .20), 0., .30, 9.75, tone=IRON)
    crown((a, YW), (b, YW), 11.50, (False, False))
    # the back, on the platform side
    with m.at(0, YWB, 2):
        hs = []
        for u in us:
            op = k.bulb(-u, 1.50, BACK + .02, BACK + 2.55, .86, neck=None); hs += op.holes(.08); k.reveal(op, 0., .28, .08, .05, .02, SAND); k.ring(-u, op.zc, .98, 1.34, rad(-20), rad(200), 13, 0., LIGHT, SAND*.95); woodwork(op, -.14, BACK + 2.0, 8, DARK*2.4, grid=(BACK + 1.,))
        f.wall(-b, -a, GROUND, BACK + .05, 0., (), zs=np.arange(GROUND, BACK, .45), look=look('d'), seed=61 + s, core=(0., 0.)); patch(-b, -a, BACK + .05, 9.58, 0., hs, 's'); cornice([(-b, 0.), (-a, 0.)], 9.62, 11.20)
    crown((b, YWB), (a, YWB), 11.50, (False, False)); gable(a, b, YW + .24, YWB - .24, 11.05, 13.0)


def gable(x0, x1, y0, y1, z, top, w=.62):
    """A sheet roof with standing seams, its ridge along x."""
    ym = (y0 + y1)/2; n = round((x1 - x0)/w); X = np.linspace(x0, x1, n + 1)
    for s, ya in ((-1, y0), (1, y1)):
        l = hypot(ym - ya, top - z); nz, ny = abs(ym - ya)/l, s*(top - z)/l
        for a, b in zip(X, X[1:]): m.put('HeroRoof', [(a, -ya, z), (b, -ya, z), (b, -ym, top), (a, -ym, top)], [(0, ny*-1, nz)]*4, m.quads(1), [(0, 0), (.3, 0), (.3, 4), (0, 4)], SHEET*(1 + m.rng.normal(0, .05)))
        for a in X[1:-1]: V = [(a - .02, -ya, z), (a + .02, -ya, z), (a + .02, -ym, top), (a - .02, -ym, top)]; T = [(x, y - ny*.045, q + nz*.045) for x, y, q in V]; m.put('HeroRoof', V[:1] + V[3:] + [T[3], T[0]] + V[1:3] + [T[2], T[1]] + T, [(-1, 0, 0)]*4 + [(1, 0, 0)]*4 + [(0, -ny, nz)]*4, m.quads(3), [(0, 0)]*12, SHEET*1.1)
    m.put('HeroRoof', [(x0, -ym, top + .05), (x1, -ym, top + .05), (x1, -ym + .16, top - .02), (x0, -ym + .16, top - .02), (x0, -ym - .16, top - .02), (x1, -ym - .16, top - .02)], [(0, 0, 1)]*6, [[0, 1, 2], [0, 2, 3], [0, 1, 5], [0, 5, 4]], [(0, 0)]*6, SHEET*1.1)


def hip(x0, x1, y0, y1, z, rise, inset):
    """A flat hipped sheet roof: four slopes and a flat top."""
    a = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; b = [(x0 + inset, y0 + inset), (x1 - inset, y0 + inset), (x1 - inset, y1 - inset), (x0 + inset, y1 - inset)]; l = hypot(inset, rise)
    for i, n in enumerate(((0, 1), (1, 0), (0, -1), (-1, 0))): j = (i + 1) % 4; m.put('HeroRoof', [(*(a[i][0], -a[i][1]), z), (a[j][0], -a[j][1], z), (b[j][0], -b[j][1], z + rise), (b[i][0], -b[i][1], z + rise)], [(n[0]*rise/l, n[1]*rise/l, inset/l)]*4, m.quads(1), [(0, 0), (5, 0), (5, 2), (0, 2)], SHEET*(1 + m.rng.normal(0, .04)))
    m.put('HeroRoof', [(x, -y, z + rise) for x, y in b], [(0, 0, 1)]*4, m.quads(1), [(0, 0), (5, 0), (5, 5), (0, 5)], SHEET*1.03)


# --- the pavilions at both ends ----------------------------------------------------------------------------------------------------------------------------------------------
def pavilion(s):
    X = lambda p: s*(END - p); H, H2 = 12.28, 13.70
    def front(p0, p1, i, d, core):
        u0, u1 = sorted((X(p0), X(p1))); uc = X(BAYS[i]); side = min(abs(uc - u0), abs(uc - u1), 1.98 + .06) - .06; hs, ps = bay(uc, d, door=i == 1 or (i == 2 and s > 0), side=side, star=(8, 8, 8) [i] if s < 0 else (7, 5, 8)[i]); hs = hs + triplet(uc, d, half=min(side - .05, 1.86)); w = 1.36
        face(u0, u1, H, d, hs, ps + [(uc - side, uc + side, 9.18, 12.0)], core, drips=[(uc - 1.8, uc + 1.8, 9.55, .16, .8), (u0, u1, 12.2, .12, .5)]); plinth(u0, u1, d, [(uc, 1.5)] if i == 1 or (i == 2 and s > 0) else [], (0., 0.)); ledge(u0, u1, LEDGE, d, .05, .11, [(uc - w, uc + w)], .95); ledge(u0, u1, 4.02, d, .03, .07, [(uc - w, uc + w)])
        return u0, u1
    with m.at(0, YP):
        front(0, RAISED[0], 0, 0., (0., 0.)); front(RAISED[1], END - PAV, 2, 0., (0., 0.)); u0, u1 = front(*RAISED, 1, YP - YM, (-.04, -.04)); d = YP - YM
        patch(u0, u1, H, 13.36, d, (), 'd', (-.04, -.04)); lattice(u0 + .45, u1 - .45, 12.52, 13.08, d, .62); ledge(u0, u1, H + .04, d, .05, .12)
        k.drainpipe(X(RAISED[1] + .13), 0., .30, 12.6, tone=IRON)
    for q, t in ((u0, 3), (u1, 1)):                                                                                       # the two short sides of the raised bay
        with m.at(q, YP if t == 3 else YM, t): L = YP - YM; face(0., L, H, 0.); patch(0., L, H, 13.36, 0., (), 'd'); plinth(0., L, 0.)
    x0, x1 = sorted((X(0), X(END - PAV))); y1 = YM + 5.0
    cornice([(u1, -YP), (x1, -YP), (x1, -YB), (x0, -YB), (x0, -YP), (u0, -YP)], H, H2); cornice([(u0, -YM), (u1, -YM), (u1, -y1), (u0, -y1)], 13.40, 15.10, closed=True)
    crown((x0, YP), (u0, YP), H2 + .30, (True, False)); crown((u1, YP), (x1, YP), H2 + .30, (False, True)); crown((x1, YP), (x1, YB), H2 + .30); crown((x1, YB), (x0, YB), H2 + .30); crown((x0, YB), (x0, YP), H2 + .30)
    q = [(u0, YM), (u1, YM), (u1, y1), (u0, y1)]; [crown(q[i], q[(i + 1) % 4], 15.40, pitch=1.24) for i in range(4)]
    hip(x0 + .2, x1 - .2, YP + .2, YB - .2, 13.20, 1.0, 5.); hip(u0 + .2, u1 - .2, YM + .2, y1 - .2, 14.62, .35, 1.6)
    onion((u0 + u1)/2, (YM + y1)/2 + .1, 14.85, [(2.22, 0.), (2.28, .50), (2.26, .95), (2.12, 1.42), (1.84, 1.90), (1.40, 2.32), (.92, 2.64), (.52, 2.90), (.25, 3.16), (.10, 3.40), (.012, 3.62)], 14, .42)
    # the side that looks to the wing: a short piece in front of it, and what stands above its roof
    inner, outer = (x1, x0) if s < 0 else (x0, x1); t = 1 if s < 0 else 3; Y = (lambda y: y - YP) if t == 1 else (lambda y: YB - y)
    with m.at(inner, YP if t == 1 else YB, t):
        for a, b in ((YP, YW + .02), (YWB - .02, YB)):
            l, r = sorted((Y(a), Y(b))); face(l, r, H, 0.) if a < 0 else (f.wall(l, r, GROUND, BACK, 0., (), zs=np.arange(GROUND, BACK, .45), look=look('d'), seed=71, core=(0., 0.)), patch(l, r, BACK, H, 0., (), 's'))
            if a < 0: plinth(l, r, 0.)
        l, r = sorted((Y(YW + .02), Y(YWB - .02))); patch(l, r, 10.95, H, 0., (), 'd')
    # the outer side: plain on the left, where the new hall is joined to it; windows on the right
    t = 3 if s < 0 else 1; Y = (lambda y: y - YP) if t == 1 else (lambda y: YB - y)
    with m.at(outer, YP if t == 1 else YB, t):
        L = YB - YP; hs, ps = [], []
        if s > 0:
            u = 3.35; op = k.bulb(u, 1.12, 4.20, 7.42, .72); k.reveal(op, 0., .26, .10, .05, .03, SAND*1.05); hs += op.holes(.10); k.ring(u, 7.42, .86, 1.22, rad(-25), rad(205), 15, 0., LIGHT, SAND*.95); woodwork(op, -.14, 6.5, 8, grid=(5.4,)); m.box(u - .72, u + .72, -.2, .10, 4.05, 4.19, tone=SAND*1.18)
            k.strip([(u - 1.38, 6.45), (u - 1.38, 9.05), (u + 1.38, 9.05), (u + 1.38, 6.45)], .07, .04, 0., tone=SAND*1.15); k.strip(k.arc(u, 7.42, 1.29, rad(-30), rad(210)), .05, .035, 0., tone=SAND*1.15); ps.append((u - 1.38, u + 1.38, 6.38, 9.18))
            lo = k.box(u, 1.42, .70, 3.15); k.reveal(lo, 0., .26, .06, .05, .02, SAND); hs += lo.holes(.06); woodwork(lo, -.14, 2.5, 0, grid=(1.6,)); m.box(u - .8, u + .8, -.2, .09, .56, .69, tone=SAND*1.15)
            for x in (-.5, .5): hs += small_window(u + x).holes(.035)
        face(0., L, H, 0., hs, ps, drips=[(0., L, 12.2, .12, .5)]); plinth(0., L, 0.); ledge(0., L, LEDGE, 0., .05, .11, [(3.35 - .78, 3.35 + .78)] if s > 0 else [], .95); ledge(0., L, 4.02, 0., .03, .07)
    # the back, over the platforms
    with m.at((x0 + x1)/2, YB, 2):
        w = (x1 - x0)/2; hs = []
        for u in (-5.6, -2.8, 0., 2.8, 5.6):
            op = k.bulb(u, 1.36, BACK + .02, BACK + 2.45, .78); hs += op.holes(.08); k.reveal(op, 0., .28, .08, .05, .02, SAND); k.ring(u, op.zc, .90, 1.22, rad(-20), rad(200), 13, 0., LIGHT, SAND*.95); woodwork(op, -.14, BACK + 1.95, 8, DARK*2.4, grid=(BACK + 1.,))
        for u in (-5.6, -1.9, 1.9, 5.6):
            for x in (-.5, .5): hs += small_window(u + x, 9.90, top=11.38, out=.035 + .0025*(x > 0)).holes(.035)
        f.wall(-w, w, GROUND, BACK + .05, 0., (), zs=np.arange(GROUND, BACK, .45), look=look('d'), seed=81 + s, core=(0., 0.)); zz = BACK + .05; [patch(a, b, zz, 11.65, 0., hs, q) for a, b, q in ((-w, -w + .95, 's'), (-w + .95, w - .95, 'd'), (w - .95, w, 's'))]; patch(-w, w, 11.65, 11.98, 0., (), 'l'); patch(-w, w, 11.98, H, 0., (), 'd'); ledge(-w, w, 9.55, 0., .04, .09)


def onion(x, y, z, prof, rows, wide):
    """A small dome with a drawn-out tip under metal scales. prof: (radius, height)."""
    P = np.array(prof); g = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); g /= g[-1]; R, Z = f.smooth(np.stack([g, P[:, 0]], 1)), f.smooth(np.stack([g, P[:, 1]], 1)); t = np.linspace(0, 1, 25); q = [(max(float(R(a)), .01), z + float(Z(a))) for a in t]
    m.turned(x, -y, [(P[0, 0] + .02, z - .5), *q], 40, False, mat='HeroZinc', tone=ZINC*.7)
    def S(a, t_): r = np.maximum(R(t_), .012); L = np.maximum(r, .012)*tau; th = a/np.maximum(ln, 1e-6)*tau; return np.stack([x + r*np.cos(th), -y + r*np.sin(th), z + Z(t_)], -1)
    for i in range(rows + 1):
        tt = i/rows; ln = max(tau*float(R(min(tt, 1.))), .05); n = max(6, round(ln/wide)); w = ln/n; a = (np.arange(n) + (.5 if i % 2 else 0.))*w; one(S, a, w, tt, 1/rows)
    m.turned(x, -y, [(.05, q[-1][1] - .25), (.09, q[-1][1] - .12), (.04, q[-1][1]), (.012, q[-1][1] + .35)], 8, mat='HeroZinc', tone=ZINC*.8)


def one(S, a, w, t, dt, lift=.02, tone=ZINC, flip=False):
    """One row of scales at height t of a surface S(a, t)."""
    Q = [S(x, np.clip(np.full(len(a), y), 0, 1)) for x, y in ((a, t - dt), (a + w*.49, t), (a, t + dt*.5), (a - w*.49, t))]; g = np.cross(Q[1] - Q[3], Q[2] - Q[0]); l = np.linalg.norm(g, axis=1); ok = l > 1e-5; g = g/np.maximum(l, 1e-9)[:, None]
    if flip: g = -g
    Q = [q + g*h for q, h in zip(Q, (lift, lift*.6, .003, lift*.6))]; low = [Q[j] - g*lift*.8 for j in (0, 1, 3)]; v = np.stack(Q + low, 1)[ok]; n = len(v)
    if n: m.put('HeroZinc', v.reshape(-1, 3), np.repeat(g[ok], 7, 0), (np.array([[0, 1, 2], [0, 2, 3], [4, 5, 1], [4, 1, 0], [6, 4, 0], [6, 0, 3]])[None] + np.arange(n)[:, None, None]*7).reshape(-1, 3), np.zeros((7*n, 2)), np.repeat(tone*(1 + m.rng.normal(0, .08, n))[:, None], 7, 0))


# --- the middle block --------------------------------------------------------------------------------------------------------------------------------------------------------
def shells(uc, z, d, half):
    """Five small shells under a flat cusped arch."""
    for i in range(5): u = uc + (i - 2)*half*.42; k.ring(u, z, .03, .21, 0, pi, 5, d, LIGHT*.9, LIGHT*.72, out=.05); k.strip(k.arc(u, z, .25, 0, pi, 12), .04, .03, d, tone=SAND*1.1)
    e = half; k.strip([(uc - e, z + .10), (uc - e, z + .42), (uc - e + .16, z + .52), (uc - e + .22, z + .80), (uc + e - .22, z + .80), (uc + e - .16, z + .52), (uc + e, z + .42), (uc + e, z + .10)], .07, .06, d, tone=SAND*1.15)


def strap(uc, z0, z1, d, half):
    """Two bands that cross into long hexagons."""
    h = (z1 - z0)/2; zc = (z0 + z1)/2; k.strip(m.rect(uc, 2*half, z0, z1), .05, .03, d, True, SAND*1.16); q = half*.52
    for c in (-q, q): k.strip([(uc + c - q*.72, zc), (uc + c - q*.5, zc + h*.55), (uc + c + q*.5, zc + h*.55), (uc + c + q*.72, zc), (uc + c + q*.5, zc - h*.55), (uc + c - q*.5, zc - h*.55)], .05, .028, d, True, SAND*1.16)


def tower(s):
    """One of the two towers beside the porch, with a door 8.6 m high."""
    a, b = sorted((s*IN, s*MID)); uc = s*8.95; d = 0.; pr = .11
    op = k.bulb(uc, 2.60, .015, 7.30, 1.30, n=48); k.reveal(op, 0., .42, .10, .07, .03, SAND*1.05); k.ring(uc, 7.30, 1.43, 1.80, rad(-9), rad(189), 21, 0., LIGHT, SAND*.95, out=.035); half = 1.83; e = np.arccos((half - .03)/1.87); k.strip(k.arc(uc, 7.30, 1.87, e, pi - e), .06, .046, 0., tone=SAND*1.15); k.strip([(uc - half, 6.9), (uc - half, 9.20), (uc + half, 9.20), (uc + half, 6.9)], .06, .043, 0., tone=SAND*1.15)
    for q in (-1, 1): x, z = uc + q*(half - .15), 9.07; k.strip([(x, z), (x, 8.42), (uc + q*(half - .72), z)], .05, .022, 0., True, SAND*1.12)
    strap(uc, 9.38, 9.80, 0., half); hs = op.holes(.10) + triplet(uc, 0., z0=10.43, top=11.95, half=1.72, step=.98, roof=12.40)
    l, r = uc - 1.86, uc + 1.86; face(l, r, 13.10, 0., hs, [(l, r, 7.45, 13.1)], drips=[(l, r, 10.2, .12, .6)]); lattice(l + .10, r - .10, 12.62, 12.96, 0., .34, True); patch(l, r, 13.10, 14.30, 0., (), 'd'); shells(uc, 13.42, 0., 1.55); ledge(l, r, 13.20, 0., .05, .10)
    ledge(l, r, LEDGE, 0., .05, .11, [(uc - 1.46, uc + 1.46)], .95); ledge(l, r, 10.12, 0., .04, .09); cornice([(l, 0.), (r, 0.)], 14.32, 14.95, base=.35, out=.22)
    # the door: a lattice of dark wood up to the arch, two leaves at the foot
    g = -.30; q = k.bulb(uc, 2.60, 5.75, 7.30, 1.30, n=48); inner = k.frame(q.line, g + .06, .09, .08, DARK); up = [(uc + 1.21, 6.0)] + [p for p in inner if p[1] > 6.02] + [(uc - 1.21, 6.0)]
    m.solid([p for p in q.line], g - .10, g, 'HeroWood', DARK, back=False); k.strip(k.arc(uc, 7.30, 1.16, 0, tau, 41), .08, .05, g, True, DARK*1.3, 'HeroWood'); k.strip(k.arc(uc, 7.30, 1.00, 0, tau, 37), .035, .03, g, True, DARK*1.3, 'HeroWood')
    v = [(uc, 6.28), (uc + 1.02, 7.30), (uc, 8.32), (uc - 1.02, 7.30)]; k.pane([m.grow(v, -.06).tolist()], g + .012, (0, 1, 8, 9)); k.strip(v, .09, .06, g, True, DARK*1.35, 'HeroWood'); w = [(uc + 1.02*cos(t), 7.30 + 1.02*sin(t)) for t in (pi/4, 3*pi/4, 5*pi/4, 7*pi/4)]
    for i in range(4):
        x, y = np.array(w[i]), np.array(w[(i + 1) % 4])
        for u0, u1 in ((0, .27), (.73, 1)): k.strip([tuple(x + (y - x)*u0), tuple(x + (y - x)*u1)], .06, .045, g, tone=DARK*1.3, mat='HeroWood')
    m.box(uc - 1.30, uc + 1.30, g - .10, g - .001, 2.25, 5.75, mat='HeroWood', tone=DARK)
    for z0, z1, n in ((5.05, 5.62, 2), (4.42, 4.98, 2), (3.45, 4.22, 3), (2.52, 3.18, 2)):
        for i in range(n):
            c = uc - 1.15 + 2.3*(i + .5)/n; hw = 1.15/n - .07; k.strip(m.rect(c, 2*hw, z0, z1), .06, .04, g, True, DARK*1.35, 'HeroWood'); zc = (z0 + z1)/2; h = (z1 - z0)/2 - .07
            if n == 3 or z0 > 4.3:
                for t in range(4): k.strip(k.arc(c + .09*cos(t*pi/2 + .8), zc + .09*sin(t*pi/2 + .8), .085, 0, tau, 9), .03, .022, g, True, DARK*1.45, 'HeroWood')
                for q in (-1, 1): k.strip([(c + q*(hw - .10), zc - h*.8), (c + q*.20, zc), (c + q*(hw - .10), zc + h*.8)], .035, .022, g, tone=DARK*1.4, mat='HeroWood')
            else:
                for j in range(3): x = c + (j - 1)*hw*.62; k.strip([(x, zc - h), (x + hw*.30, zc), (x, zc + h), (x - hw*.30, zc)], .04, .026, g, True, DARK*1.45, 'HeroWood')
    for z in (2.36, 3.32, 4.33, 5.72): k.strip([(uc - 1.30, z), (uc + 1.30, z)], .13, .075, g, tone=DARK*1.15, mat='HeroWood', caps=False)
    for i in range(3): x0 = uc - 1.29 + i*.86; leaf(x0, x0 + .86, .02, 2.28, g + .02, DARK*1.1, rows=(0., .30, .62, 1.)); 
    m.boxes([(uc - .36, g + .07, 1.10), (uc + .50, g + .07, 1.10)], (.05, .06, .30), mat='HeroIron', tone=(.55, .42, .20))
    plinth(l, r, 0., [(uc, 2.86)])


def piers():
    """The four piers of the two towers: stripes to the capital, spreading slabs, a post with a spreading head."""
    pr = .11; W = .86
    for x, w, yb in [(sx*(MID - W/2 + pr/2), W + pr, YP + W) for sx in (-1, 1)] + [(sx*(IN + .42), .84, YP + .6) for sx in (-1, 1)]:
        x0, x1 = x - w/2, x + w/2; y0 = YP - pr; c = (x, -(y0 + (yb - y0)/2)); dy = yb - y0
        for (px, py, t, L) in ((x0, y0, 0, w), (x1, y0, 1, dy), (x0, yb, 3, dy)):
            with m.at(px, py, t): face(0., L, 13.75, 0., core=(-.04, -.04) if t == 0 else (0., 0.)); plinth(0., L, 0.)
        m.box(x0 + .01, x1 - .01, -yb + .003, -yb + .20, PL + .1, 13.74, tone=SAND)                                    # its back, seen from the roofs
        for z0, z1, o in ((13.72, 13.92, .05), (13.92, 14.22, .20), (14.24, 14.42, .10), (14.42, 14.80, .24), (14.82, 15.98, .10), (15.98, 16.12, .02)): spread(x0, x1, y0, yb + .3, z0, z1, o - (.10 if o in (.20, .24) else 0.), o)
        spread(x0, x1, y0, yb + .1, 16.12, 16.52, .0, .14); spread(x0, x1, y0, yb + .1, 16.54, 17.18, .02, .16)


def spread(x0, x1, y0, y1, z0, z1, a, b, tone=None):
    """A block whose sides lean out: a wider than the pier at the foot, b at the top."""
    tone = SAND*1.12*(1 + m.rng.normal(0, .05)) if tone is None else tone; q = lambda o, z: [(x0 - o, -(y0 - o), z), (x1 + o, -(y0 - o), z), (x1 + o, -(y1 + o), z), (x0 - o, -(y1 + o), z)]; A, B = q(a, z0), q(b, z1); V, N = [], []; l = hypot(z1 - z0, b - a); w, h = (z1 - z0)/l, (a - b)/l
    for i, n in enumerate(((0, 1), (1, 0), (0, -1), (-1, 0))): j = (i + 1) % 4; V += [A[i], A[j], B[j], B[i]]; N += [(n[0]*w, n[1]*w, h)]*4
    V += B + A; N += [(0, 0, 1)]*4 + [(0, 0, -1)]*4; m.put('HeroStone', V, N, m.quads(6), [((p[0] + p[1])/m.TILE, p[2]/m.TILE) for p in V], tone)


def middle():
    with m.at(0, YC):
        hs, ps = [], []
        for s in (-1, 1):
            u = s*4.58; op = k.bulb(u, 2.06, 1.86, 7.35, 1.05, neck=(1.56, 5.92, 6.34)); k.reveal(op, 0., .32, .09, .06, .03, SAND*1.05); hs += op.holes(.09); k.ring(u, 7.35, 1.17, 1.60, rad(-24), rad(204), 19, 0., LIGHT, SAND*.95, out=.035); k.strip(k.arc(u, 7.35, 1.67, rad(8), rad(172)), .06, .035, 0., tone=SAND*1.15)
            g = -.24; b = k.bulb(u, 1.56, 5.80, 7.35, 1.05); m.solid(b.line, g - .06, g, 'HeroWood', DARK, back=False); k.strip(k.arc(u, 7.35, .95, 0, tau, 37), .07, .05, g, True, DARK*1.35, 'HeroWood'); v = [(u, 6.52), (u + .83, 7.35), (u, 8.18), (u - .83, 7.35)]; k.pane([m.grow(v, -.05).tolist()], g + .012, (0, 1, 8, 9)); k.strip(v, .08, .055, g, True, DARK*1.35, 'HeroWood'); w = [(u + .84*cos(t), 7.35 + .84*sin(t)) for t in (pi/4, 3*pi/4, 5*pi/4, 7*pi/4)]
            for i in range(4):
                x, y = np.array(w[i]), np.array(w[(i + 1) % 4])
                for t0, t1 in ((0, .27), (.73, 1)): k.strip([tuple(x + (y - x)*t0), tuple(x + (y - x)*t1)], .05, .04, g, tone=DARK*1.3, mat='HeroWood')
            m.box(u - 1.04, u + 1.04, g - .06, g + .03, 5.30, 6.44, mat='HeroWood', tone=DARK*1.1); lo = k.box(u, 2.06, 1.88, 5.32); k.frame(lo.line, g + .02, .09, .10, DARK); k.pane([lo.line], g - .06, (0, 1, 8, 9))
            for x in (-.34, .34): k.strip([(u + x, 1.9), (u + x, 5.3)], .10, .10, g - .05, tone=DARK*1.2, mat='HeroWood', caps=False)
            for z in (3.05, 4.10): k.strip([(u - 1., z), (u + 1., z)], .09, .09, g - .05, tone=DARK*1.2, mat='HeroWood', caps=False)
            m.box(u - 1.2, u + 1.2, -.2, .10, 1.70, 1.855, tone=SAND*1.15); strap(u, 9.30, 9.72, 0., 1.62); hs += triplet(u + s*.12, 0., z0=10.43, top=11.95, half=1.52, step=.98, roof=12.40); lattice(*sorted((s*3.05, s*6.2)), 12.62, 12.96, 0., .34, True)
        face(-IN, IN, 13.30, 0., hs, [(-IN, IN, 7.45, 13.30)], drips=[(-IN, IN, 13.2, .12, .6)]); ledge(-IN, IN, LEDGE, 0., .05, .11, [(-5.68, -3.48), (3.48, 5.68)], .95); ledge(-IN, -2.9, 10.10, 0., .04, .09); ledge(2.9, IN, 10.10, 0., .04, .09); plinth(-IN, IN, 0.); cornice([(-IN, 0.), (IN, 0.)], 13.34, 14.35)
        for s in (-1, 1): k.drainpipe(s*3.50, 0., 11.6, 13.9, tone=IRON)
    crown((-IN, YC), (IN, YC), 14.65, (False, False), pitch=1.40)
    for s in (-1, 1): a, b = sorted((s*(IN + .86), s*(MID - .80))); crown((a, YP), (b, YP), 15.30, (False, False), pitch=2.8, high=.95, widest=1.05)
    # the sides over the roofs of the wings, and the back
    for s, t in ((-1, 3), (1, 1)):
        Y = (lambda y: y - YP) if t == 1 else (lambda y: YB - y)
        with m.at(s*MID, YP if t == 1 else YB, t):
            for a, b in ((YP + .80, YW + .02), (YWB - .02, YB)):
                l, r = sorted((Y(a), Y(b)))
                if a > 0: f.wall(l, r, GROUND, BACK, 0., (), zs=np.arange(GROUND, BACK, .45), look=look('d'), seed=91, core=(0., 0.)); patch(l, r, BACK, 13.36, 0., (), 's')
            l, r = sorted((Y(YP + .80), Y(YWB - .02))); patch(l - .03 if t == 1 else l, r if t == 1 else r + .03, 10.95, 13.36, 0., (), 'd'); q = sorted((Y(YP + .80), Y(YB))); cornice([(q[0], 0.), (q[1], 0.)], 13.40, 14.60)
    crown((MID, YP + .95), (MID, YB), 14.90, (False, True)); crown((-MID, YB), (-MID, YP + .95), 14.90, (True, False)); crown((MID, YB), (-MID, YB), 14.90)
    with m.at(0, YB, 2):
        hs = []
        for u in (-7.6, 0., 7.6):
            op = k.bulb(u, 2.06, BACK + .02, 8.10, 1.15); hs += op.holes(.09); k.reveal(op, 0., .32, .09, .06, .03, SAND*1.05); k.ring(u, 8.10, 1.28, 1.72, rad(-24), rad(204), 19, 0., LIGHT, SAND*.95); woodwork(op, -.16, 6.95, 8, DARK*2.4, grid=(5.6,))
            hs += triplet(u, 0., z0=10.75, top=12.27, half=1.72, step=.98, roof=12.72)
        for u in (-3.8, 3.8): op = k.bulb(u, 1.50, BACK + .02, BACK + 2.55, .86); hs += op.holes(.08); k.reveal(op, 0., .28, .08, .05, .02, SAND); k.ring(u, op.zc, .98, 1.34, rad(-20), rad(200), 13, 0., LIGHT, SAND*.95); woodwork(op, -.14, BACK + 2., 8, DARK*2.4, grid=(BACK + 1.,))
        f.wall(-MID, MID, GROUND, BACK + .05, 0., (), zs=np.arange(GROUND, BACK, .45), look=look('d'), seed=95, core=(0., 0.)); patch(-MID, MID, BACK + .05, 9.18, 0., hs, 's'); patch(-MID, MID, 9.18, 13.36, 0., hs, 'd'); cornice([(-MID, 0.), (MID, 0.)], 13.40, 14.604); ledge(-MID, MID, 10.3, 0., .04, .09)
    for s in (-1, 1): tower_at(s)
    piers(); roof()


def tower_at(s):
    with m.at(0, YP): tower(s)
    x0, x1 = sorted((s*(IN - .13), s*(MID - .1))); m.box(x0, x1, -YC - .5, -YP - .20, 13.9, 14.46, mat='HeroRoof', tone=SHEET)      # the flat roof behind its parapet


def roof():
    """A sheet roof that climbs to a square dome under metal scales, with a small box on its flat top."""
    bx, by, yc, z0 = 5.80, 4.40, .45, 18.40; X, Y0, Y1 = MID - .22, YC + .22, YB - .22; low = 14.12
    a = [(-X, Y0), (X, Y0), (X, Y1), (-X, Y1)]; b = [(-bx, yc - by), (bx, yc - by), (bx, yc + by), (-bx, yc + by)]
    for i in range(4):
        j = (i + 1) % 4; A, B, C, D = [np.array((p[0], -p[1], z)) for p, z in ((a[i], low), (a[j], low), (b[j], z0), (b[i], z0))]; n = np.cross(D - A, B - A); n /= np.linalg.norm(n); c = round(np.linalg.norm(B - A)/.62); t = np.linspace(0, 1, c + 1)
        for p, q in zip(t, t[1:]): m.put('HeroRoof', [A + (B - A)*p, A + (B - A)*q, D + (C - D)*q, D + (C - D)*p], [n]*4, m.quads(1), [(0, 0), (.3, 0), (.3, 4), (0, 4)], SHEET*(1 + m.rng.normal(0, .05)))
        for p in t[1:-1]: P, Q = A + (B - A)*p, D + (C - D)*p; m.put('HeroRoof', *beam(P, Q, n, .035, .045), SHEET*1.12)
        i2 = np.array([np.sign(B[0]), np.sign(B[1]), 0.]); t2 = (C - B)/np.linalg.norm(C - B); up = i2 - t2*(i2@t2) + 0.; up = up/np.linalg.norm(up); B, C = B - up*.06, C - up*.06
        m.put('HeroRoof', *beam(B, C, up, .17, .11), SHEET*1.12)
    prof = f.smooth([(0, 0), (.13, -.07), (.25, .02), (.42, .40), (.60, .98), (.78, 1.72), (.90, 2.35), (1., 2.95)]); high = f.smooth([(0, 0), (.13, .62), (.25, 1.18), (.42, 1.88), (.60, 2.52), (.78, 3.08), (.90, 3.36), (1., 3.55)]); rows = 15
    for i, (n, h) in enumerate((((0, 1), bx), ((1, 0), by), ((0, -1), bx), ((-1, 0), by))):
        o = by if i % 2 == 0 else bx; e = np.array([n[1], -n[0]]); c = np.array([0., -yc]); half = lambda t: h - prof(t)
        def S(a_, t, n=n, o=o, e=e, half=half): r = o - prof(t); return np.concatenate([c + np.asarray(n)*r[..., None] + e*a_[..., None], (z0 + high(t))[..., None]], -1)
        T = np.linspace(0, 1, 29); q = np.stack([S(np.array([-half(t), half(t)]), np.array([t, t])) for t in T]).reshape(-1, 3); m.put('HeroZinc', q, np.repeat(np.stack([np.array([*np.asarray(n)*.8, .6])]*29), 2, 0), m.grid_faces(2, 29), q[:, :2]/2, ZINC*.62)
        for r in range(rows + 1):
            t = r/rows; H = float(half(t)); w = .44; c0 = np.arange(-20, 21)*w + (w/2 if r % 2 else 0.); one(S, c0[np.abs(c0) < H - w*.42], w, t, 1/rows, .024, flip=np.cross([*e, 0], [*(-np.asarray(n)), 0])[2] < 0)
        for t in (0., .245, .60, .90): H = float(half(t)); P, Q = S(np.array([-H, H]), np.array([t, t])); m.put('HeroZinc', *beam(P, Q, np.array([*n, .3])/np.linalg.norm([*n, .3]), .05, .055), ZINC*.85)
        P = np.stack([S(np.array([half(t)]), np.array([t]))[0] for t in np.linspace(0, 1, 15)]); m.tube(P, .05, 6, 'HeroZinc', ZINC*.85)
    zt = z0 + 3.55; bxt, byt = bx - 2.95, by - 2.95; top = [(-bxt, -(yc - byt)), (bxt, -(yc - byt)), (bxt, -(yc + byt)), (-bxt, -(yc + byt))]; r = .42; q = [(-r, -(yc - r)), (r, -(yc - r)), (r, -(yc + r)), (-r, -(yc + r))]
    for i, n in enumerate(((0, .2, 1), (.2, 0, 1), (0, -.2, 1), (-.2, 0, 1))): j = (i + 1) % 4; m.put('HeroRoof', [(*top[i], zt), (*top[j], zt), (*q[j], zt + .32), (*q[i], zt + .32)], [n]*4, m.quads(1), [(0, 0), (1, 0), (1, 1), (0, 1)], SHEET*1.05)
    m.box(-r, r, -yc - r, -yc + r, zt + .1, zt + 1.05, mat='HeroRoof', tone=SHEET*1.25); m.box(-r - .08, r + .08, -yc - r - .08, -yc + r + .08, zt + 1.05, zt + 1.14, mat='HeroRoof', tone=SHEET*1.2)
    m.box(-.24, .24, -yc + r - .01, -yc + r + .012, zt + .48, zt + .92, mat='HeroDark', tone=(.02, .022, .025)); m.tube([(0, -yc, zt + 1.1), (0, -yc, zt + 3.0)], .022, 6, 'HeroIron', (.2, .2, .2))
    # a dormer in the front slope
    y = YC + 1.75; zz = low + (z0 - low)*(y - Y0)/(yc - by - Y0); m.box(-.62, .62, -y - 1.4, -y, zz - .5, zz + .72, mat='HeroRoof', tone=SHEET*1.1); m.box(-.75, .75, -y - 1.5, -y + .12, zz + .72, zz + .80, mat='HeroRoof', tone=SHEET*1.2); m.box(-.38, .38, -y - .01, -y + .015, zz + .02, zz + .60, mat='HeroDark', tone=(.02, .022, .025))


def beam(P, Q, up, w, h):
    """A thin bar from P to Q on a surface that looks along `up`: V, N, F, UV for mason.put."""
    P, Q, up = np.asarray(P, float), np.asarray(Q, float), np.asarray(up, float); t = (Q - P)/np.linalg.norm(Q - P); s = np.cross(t, up); s /= np.linalg.norm(s); u = np.cross(s, t); a = [(-w/2, -.01), (-w/2, h), (w/2, h), (w/2, -.01)]; V, N = [], []
    for (x0, y0), (x1, y1), n in ((a[0], a[1], -s), (a[1], a[2], u), (a[2], a[3], s)): V += [P + s*x0 + u*y0, Q + s*x0 + u*y0, Q + s*x1 + u*y1, P + s*x1 + u*y1]; N += [n]*4
    for e, n in ((P, -t), (Q, t)): V += [e + s*x + u*y for x, y in a]; N += [n]*4
    return np.array(V), np.array(N), m.quads(5), np.zeros((20, 2))


# --- the porch with its steps --------------------------------------------------------------------------------------------------------------------------------------------------
def porch():
    HX, FL = 2.86, .72; C = CREAM
    with m.at(0, YF):
        rose = k.bulb(0., 2.28, 7.42, 7.42, 1.14); disc = m.disc(0., 7.42, 1.30, 48); doors = [k.bulb(s*.98, 1.36, FL, 4.97, .68, n=36) for s in (-1, 1)]; hs = [disc] + [h for o in doors for h in o.holes(.06)]
        zs = np.concatenate([np.linspace(PL, 1.95, 4), np.linspace(1.95, 10.25, 22)[1:]]); f.wall(-HX, HX, PL, 10.25, 0., hs, zs=zs, length=(.6, 1.3), look=lambda n, u, z, r: ((np.where((z < 6.2)[:, None], C, SAND*1.25))*(1 + r.normal(0, .035, n))[:, None], r.normal(0, .0015, n)), seed=301, core=(-.04, -.04), bevel=.005, sink=.005, drips=[(-HX, HX, 10.2, .20, .9)])
        c = [(x, z) for x, z in k.arc(0., 7.42, 1.14, 0, tau, 49)[:-1]]; m.around(c, [(0, -.30), (0, -.07), (.03, -.03), (.10, -.03), (.13, .03), (.20, .03), (.23, 0.)], 0., skip_foot=False, tone=LIGHT*1.02)
        k.pane([[(x*1.02, 7.42 + (z - 7.42)*1.02) for x, z in c]], -.20, (0, 1, 8, 9)); k.strip(k.arc(0., 7.42, 1.09, 0, tau, 49), .10, .09, -.20, True, WOOD, 'HeroWood'); k.star(0., 7.42, 1.05, -.20, WOOD, 8, .06, .06)
        for a in range(8): t = a*pi/4 + pi/8; k.strip([(1.05*cos(t - .12), 7.42 + 1.05*sin(t - .12)), (.80*cos(t), 7.42 + .80*sin(t)), (1.05*cos(t + .12), 7.42 + 1.05*sin(t + .12))], .04, .05, -.20, tone=WOOD, mat='HeroWood')
        k.ring(0., 7.42, 1.56, 1.98, rad(3), rad(177), 21, 0., LIGHT, SAND*1.15, out=.03); hood = [(-2.06, 6.62)] + k.arc(0., 7.42, 2.06, pi, 0, 40) + [(2.06, 6.62)]; k.strip(hood, .08, .055, 0., tone=SAND*1.32); k.strip([(-1.50, 6.75)] + k.arc(0., 7.42, 1.50, pi, 0, 34) + [(1.50, 6.75)], .06, .04, 0., tone=SAND*1.3)
        for s in (-1, 1):
            m.boxes([(s*1.78, .06, 6.50), (s*1.78, .05, 6.36)], [(.72, .12, .12), (.50, .09, .16)], tone=SAND*1.25); u, z = s*2.32, 9.05; k.strip(k.arc(u, z, .29, 0, tau, 21), .06, .05, 0., True, LIGHT); [k.ring(u, z, .05, .24, a*pi/4 + .06, (a + 1)*pi/4 - .06, 1, 0., LIGHT, LIGHT, out=.045) for a in range(8)]
        for o in doors:                                                                                                                                       # two doors under a double arch on slender columns
            k.reveal(o, 0., .40, .06, .05, .03, C*1.02, foot=True); k.ring(o.uc, o.zc, .78, .96, 0, pi, 9, 0., C*1.03, C*.98, out=.045, first=True); g = -.30; b = k.bulb(o.uc, 1.36, 3.42, 4.97, .68); m.solid(b.line, g - .08, g, 'HeroWood', DARK, back=False); v = [(o.uc, 4.50), (o.uc + .42, 4.92), (o.uc, 5.34), (o.uc - .42, 4.92)]; k.pane([m.grow(v, -.04).tolist()], g + .012, (0, 1, 8, 9)); k.strip(v, .07, .05, g, True, DARK*1.4, 'HeroWood'); k.strip(k.arc(o.uc, 4.92, .55, 0, tau, 29), .06, .045, g, True, DARK*1.3, 'HeroWood')
            for a in range(8): k.ring(o.uc, 3.98, .035, .15, a*pi/4 + .08, (a + 1)*pi/4 - .08, 1, g, DARK*1.7, DARK*1.7, out=.04, seg=2) if a % 1 == 0 else None
            k.strip([(o.uc - .68, 3.42), (o.uc + .68, 3.42)], .14, .08, g, tone=DARK*1.3, mat='HeroWood', caps=False)
            for s in (-1, 1):
                a, e = sorted((o.uc, o.uc + s*.675)); leaf(a, e, FL, 1.62, g, DARK, rows=(0., 1.)); m.box(a, e, g - .08, g, 3.14, 3.40, mat='HeroWood', tone=DARK); [m.box(x - .05, x + .05, g - .08, g, 1.62, 3.14, mat='HeroWood', tone=DARK*1.1) for x in (a + .05, e - .05, (a + e)/2)]; k.pane([m.rect((a + e)/2, e - a, 1.60, 3.16)], g - .05, (0, 1, 8, 9)); m.box(o.uc + s*.10 - .02, o.uc + s*.10 + .02, g, g + .07, 1.55, 1.95, mat='HeroIron', tone=(.55, .42, .20))
        for u, zt, r, w in ((0., 4.42, .10, .42), (-1.90, 4.42, .10, .42), (1.90, 4.42, .10, .42), (-2.50, 5.55, .13, .52), (2.50, 5.55, .13, .52)):
            q = .11 + r; m.box(u - w/2, u + w/2, -.02, q + r + .08, FL - .3, 1.86, tone=C*.97); m.box(u - w/2 - .05, u + w/2 + .05, -.02, q + r + .13, 1.86, 1.98, tone=C*1.03)
            m.turned(u, q, [(r*1.5, 1.98), (r*1.5, 2.08), (r*1.12, 2.16), (r, 2.22), (r*.94, zt - .52), (r*1.2, zt - .48), (r*1.2, zt - .42), (r*1.0, zt - .38)], 12, False, tone=C); m.boxes([(u, q - .03, zt - .24), (u, q - .03, zt - .04)], [(w*.80, 2*q + .02, .28), (w*1.0, 2*q + .10, .12)], tone=C*1.02)
            for x in (-1, 1): k.strip([(u + x*w*.28, zt - .36), (u + x*w*.10, zt - .22), (u + x*w*.28, zt - .12)], .04, .03, 2*q - .02, tone=C)
        for s in (-1, 1):                                                                                                                                     # the lobed edge beside the double arch
            k.strip([(s*2.50, 5.62), (s*2.50, 5.98), (s*2.30, 6.02), (s*2.22, 6.24), (s*1.98, 6.28)], .09, .07, 0., tone=C*1.03); k.strip([(s*2.74, 5.62), (s*2.74, 10.1)], .05, .03, 0., tone=SAND*1.3)
        k.strip([(-HX + .08, 9.86), (HX - .08, 9.86)], .07, .04, 0., tone=SAND*1.3)
    for x, t in ((HX, 1), (-HX, 3)):
        L = YC - YF
        with m.at(x, YF if t == 1 else YC, t): f.wall(0., L, PL, 10.25, 0., (), zs=zs, length=(.6, 1.2), look=lambda n, u, z, r: (SAND*1.2*(1 + r.normal(0, .04, n))[:, None], r.normal(0, .0015, n)), seed=303 + t, core=(0., 0.), bevel=.005, sink=.005, drips=[(0, L, 10.2, .2, .9)]); m.moulding([(0, 0), (L, 0)], [(.05, GROUND), (.05, PL), (0, PL + .03)])
    p = [(-HX, -YC), (-HX, -YF), (HX, -YF), (HX, -YC)]; pr = [(0., 10.12), (.06, 10.16), (.06, 10.26), (.14, 10.32), (.14, 10.46), (.24, 10.56), (.24, 10.68), (.36, 10.80), (.36, 10.92), (.46, 11.02), (.46, 11.18), (.30, 11.20), (.30, 11.66), (-.12, 11.66), (-.12, 11.30)]
    m.moulding(p, pr, tint=1.1, wet=.12); 
    with m.at(0, YF): k.tooth(0., 11.66, -.10, .28, w=1.55, high=.92, tone=SAND*1.25); k.corner_tooth(-HX - .29, 11.66, -.10, .28, -1, w=1.15, high=.95, tone=SAND*1.25); k.corner_tooth(HX + .29, 11.66, -.10, .28, 1, w=1.15, high=.95, tone=SAND*1.25)
    for t in (1, 3):
        with m.at(HX if t == 1 else -HX, YF if t == 1 else YC, t): L = YC - YF; k.corner_tooth(-.29 if t == 1 else L + .29, 11.66, -.097, .277, -1 if t == 1 else 1, w=1.0, high=.944, tone=SAND*1.22); k.tooth(L*.62 if t == 1 else L*.38, 11.66, -.10, .28, w=1.0, high=.8, tone=SAND*1.22)
    m.box(-HX + .1, HX - .1, -YC - .02, -YF - .1, 11.0, 11.42, mat='HeroRoof', tone=SHEET); q = [(1.78, 0.), (1.80, .32), (1.70, .80), (1.44, 1.30), (1.02, 1.74), (.50, 2.02), (.012, 2.16)]; onion(0., YF + 1.75, 11.75, q, 9, .46)
    # five steps between two planters
    n = 5; h = FL/n
    for i in range(n): w = 3.45 + .28*(n - 1 - i); y = YF - .55 - .32*(n - 1 - i); m.boxes([((-1 + 2*(j + .5)/6)*w, -(y + (YF - y)/2 + .3), (GROUND if i == 0 else i*h - .08)/2 + ((i + 1)*h)/2) for j in range(6)], (2*w/6 - .004, (YF - y) + .6 - .001*i, (i + 1)*h - (GROUND if i == 0 else i*h - .08)), tone=SAND*1.15*(1 + m.rng.normal(0, .05, 6))[:, None])
    for s in (-1, 1):
        q = [(s*3.45, YF - .30), (s*6.2, YF - .30), (s*6.75, YF - .10), (s*7.0, YF + .45), (s*7.0, YC - .10)]; q = q if s > 0 else q[::-1]; pts = [(x, -y) for x, y in q] if s > 0 else [(x, -y) for x, y in q]
        m.moulding(pts, [(.04, GROUND), (.04, .10), (0, .13), (0, .62), (.07, .66), (.07, .80), (-.22, .80), (-.22, .55)], tint=1.12, stone=.9); t = [(s*3.3, -YC), (s*3.3, -YF + .22), (s*6.16, -YF + .22), (s*6.62, -YF + .04), (s*6.80, -YF - .47), (s*6.80, -YC)]; m.put('HeroDark', [(x, y, .60) for x, y in t], [(0, 0, 1)]*6, [[0, i, i + 1] for i in range(1, 5)], [(0, 0)]*6, (.035, .024, .016)); m.box(*sorted((s*2.8, s*3.50)), -YC - .08, -YF + .29, GROUND, .796, tone=SAND*1.12)


# --- the low house at the north-east end --------------------------------------------------------------------------------------------------------------------------------------------
def annex():
    x0, x1, ya, yb, yc = END, END + 3.45, YP + 9.0, YP + 11.9, YB - 2.3
    with m.at(x0, ya):
        L = x1 - x0; u = L/2; op = k.bulb(u, 1.05, 4.20, 7.10, .66); k.reveal(op, 0., .26, .10, .05, .03, SAND*1.05); k.ring(u, 7.10, .80, 1.12, rad(-28), rad(208), 13, 0., LIGHT, SAND*.95); woodwork(op, -.14, 6.3, 8, grid=(5.4,)); lo = k.box(u, 1.1, .02, 2.55); k.reveal(lo, 0., .26, .06, .05, .02, SAND); leaf(u - .55, u + .55, .02, 2.55, -.16, DARK)
        face(0., L, 9.58, 0., op.holes(.10) + lo.holes(.06), [(u - 1.2, u + 1.2, 6.38, 9.18)], (0., -.04)); plinth(0., L, 0., [(u, 1.22)]); ledge(0., L, LEDGE, 0., .05, .11, [(u - .66, u + .66)], .95); ledge(0., L, 4.02, 0., .03, .07); k.drainpipe(L - .30, 0., .3, 9.7, tone=IRON); k.drainpipe(.14, 0., .3, 12.6, tone=IRON)
    with m.at(x1, ya, 1): L = yb - ya; face(0., L, 9.58, 0.); plinth(0., L, 0.); ledge(0., L, LEDGE, 0., .05, .11, (), .95); ledge(0., L, 4.02, 0., .03, .07)
    x2 = x1 + .22; T = 10.98
    with m.at(x2, yb, 1):
        L = yc - yb; u = L*.52; op = k.bulb(u, 1.62, BACK + .02, 7.25, .98); k.reveal(op, 0., .30, .10, .05, .03, SAND*1.05); k.ring(u, 7.25, 1.12, 1.50, rad(-25), rad(205), 15, 0., LIGHT, SAND*.95); woodwork(op, -.16, 6.45, 7, WOOD*.8, mull=True); hs = op.holes(.10)
        face(0., L, T, 0., hs, [(u - 1.7, u + 1.7, 6.38, 9.18)], (-.04, -.04)); plinth(0., L, 0.); ledge(0., L, LEDGE, 0., .05, .11, (), .95)
    with m.at(x1 - .3, yb): L = x2 - x1 + .3; face(0., L, T, 0., core=(0., 0.)); plinth(0., L, 0.)
    with m.at(x2, yc, 2): L = x2 - x0; f.wall(0., L, GROUND, BACK, 0., (), zs=np.arange(GROUND, BACK, .45), look=look('d'), seed=97, core=(0., 0.)); patch(0., L, BACK, T, 0., (), 's')
    cornice([(x0, -ya), (x1, -ya), (x1, -yb)], 9.62, 11.20); cornice([(x1 - .3, -yb), (x2, -yb), (x2, -yc), (x0, -yc)], T + .04, 12.55)
    crown((x0, ya), (x1, ya), 11.50, (False, True)); crown((x1, ya), (x1, yb), 11.50, (True, False)); crown((x2, yb), (x2, yc), 12.85); crown((x2, yc), (x0, yc), 12.85, (True, False))
    m.box(x0 - .1, x1 - .1, -yb - .1, -ya - .1, 10.6, 11.15, mat='HeroRoof', tone=SHEET); m.box(x0 - .1, x2 - .1, -yc + .1, -yb - .05, 11.9, 12.45, mat='HeroRoof', tone=SHEET)
    with m.at(x1 - 1.6, yb, 0): patch(-1.85, 1.6 - .3, 10.9, T, 0., (), 'd'); cornice([(-1.85, 0.), (1.3, 0.)], T + .04, 12.55, out=.30)
    # the landing before the upper door and the stair down to the street
    u = yb + (yc - yb)*.52; m.boxes([(x2 + 1.25, -(u + q), (GROUND + BACK)/2) for q in (-.8, .8)], (2.5, 1.6 - .004, BACK - GROUND), tone=SAND*1.05); n = 26; h = BACK/n
    for i in range(n - 1): y = u - 1.6 - .30*(i + .5); m.box(x2 + .9, x2 + 2.5, -y - .152, -y + .152, GROUND, BACK - (i + 1)*h, tone=SAND*(1.05 + .1*(i % 2)))
    for x in (x2 + .86, x2 + 2.44):                                                                      # white iron rails
        q = [(x, -(u + 1.5), BACK + .95), (x, -(u - 1.6), BACK + .95), (x, -(u - 1.6 - .30*(n - 1)), .30 + .95)]; q = q if x > x2 + 1 else q[1:]; m.tube(q, .03, 8, 'HeroIron', (.62, .63, .64)); m.tube([(a, b, c - .80) for a, b, c in q], .018, 6, 'HeroIron', (.62, .63, .64))
        for i in range(0, n - 1): y = u - 1.6 - .30*(i + .5); z = BACK - (i + .5)*h; m.tube([(x, -y, z - .1), (x, -y, z + .95)], .013, 5, 'HeroIron', (.62, .63, .64))
    for i in range(11): y = u + 1.5 - i*.30; m.tube([(x2 + 2.44, -y, BACK), (x2 + 2.44, -y, BACK + .95)], .013, 5, 'HeroIron', (.62, .63, .64))


def chimneys():
    for x, y in ((-31.0, 4.5), (-36.5, 8.0), (30.6, 1.5), (34.8, 7.5), (-20., 3.), (18.5, 4.)):
        z = 12.2 if abs(x) < 28 else 13.6; m.box(x - .42, x + .42, -y - .34, -y + .34, z - .6, z + 2.0, tone=SAND*1.1); m.box(x - .50, x + .50, -y - .42, -y + .42, z + 2.0, z + 2.14, tone=SAND*1.2); m.box(x - .28, x + .28, -y - .2, -y + .2, z + 2.14, z + 2.16, mat='HeroDark', tone=(.012, .012, .012))


PARTS = dict(wings=lambda: (wing(-1), wing(1)), left=lambda: pavilion(-1), right=lambda: pavilion(1), middle=middle, porch=porch, annex=annex, chimneys=chimneys)
def life():
    """What the shops in the wings bring along: names over two doors (invented), boxes of the air conditioners, green in the two planters. Places as on the photograph of 2024."""
    with m.at(0, YW):
        for u, t in ((-20.10, 'TELEFON EVİ'), (20.10, 'ƏTİR DÜNYASI')):
            L = f2.letters(t, u, 3.66, .15, .46, .07, (.80, .79, .76), 'HeroSign', middle=True); m.boxes([(u, .10, z) for z in (3.76, 4.02)], (L + .3, .05, .03), 'HeroIron', (.10, .10, .10), bevel=0); m.boxes([(u + x*L*.45, .02, 3.89) for x in (-1, 1)], (.04, .20, .30), 'HeroIron', (.10, .10, .10), bevel=0)
        for u in (-18.75, -17.72, -14.95, 14.95, 21.80):
            m.box(u - .43, u + .43, .10, .43, .10, .74, mat='HeroSign', tone=(.66, .66, .63), bevel=.012); m.boxes([(u - .34, .27, .06), (u + .34, .27, .06)], (.06, .36, .10), 'HeroIron', (.10, .10, .10), bevel=0)
            for r, y in ((.27, .432), (.10, .440)): m.solid(m.disc(u - .10, .42, r, 20), y - .01, y, 'HeroIron', (.05, .05, .055) if r > .2 else (.55, .55, .53), back=False)
    for s in (-1, 1): clipped.shrub(s*4.85, YF + 1.15, .58, 1.05, 2.35, tone=(.050, .085, .026)); [clipped.ball(s*x, y, .60, .26, .42) for x, y in ((3.65, YF + .1), (4.4, YF - .02), (5.2, YF - .02), (5.95, YF + .02), (6.3, YF + .7), (6.35, YF + 1.6))]


PARTS['life'] = life


def build(some=None):
    for n, g in PARTS.items():
        if not some or n in some: g()


def hull():
    """What cars bump into: nothing here is a gate, so all stands closed."""
    b = m.hull_box
    for s in (-1, 1):
        x = sorted((s*END, s*PAV)); b(*x, YP, YB, GROUND, 14.0); x = sorted((s*(END - RAISED[0]), s*(END - RAISED[1]))); b(*x, YM, YM + 5, GROUND, 15.4); b(*sorted((s*(PAV - .0), s*MID)), YW, YWB, GROUND, 11.5); b(*sorted((s*3.45, s*7.0)), YF - .30, YC, GROUND, .80)
    b(-MID, MID, YP, YB, GROUND, 14.9); b(-2.86, 2.86, YF, YC, GROUND, 11.66); m.hull_prism([(-5.8, -3.95), (5.8, -3.95), (5.8, 4.85), (-5.8, 4.85)], 14.9, 21.9)
    m.hull_ramp(-3.45, 3.45, YF - 1.85, YF, GROUND, .05, .72, 'y'); x1 = END + 3.45; b(END, x1, YP + 9., YP + 11.9, GROUND, 11.5); b(END, x1 + .22, YP + 11.9, YB - 2.3, GROUND, 12.85)
    u = YP + 11.9 + (YB - 2.3 - YP - 11.9)*.52; b(x1 + .22, x1 + 2.72, u - 1.6, u + 1.6, GROUND, BACK); m.hull_ramp(x1 + 1.12, x1 + 2.72, u - 1.6 - 7.5, u - 1.6, GROUND, .17, BACK, 'y')
