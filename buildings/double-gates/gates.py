"""The Double Gates (Qosa Qala qapilari). x to the right seen from the square, y into the town, z up; zero on the ground between the gates.
The outer face of the wall stands at y = FACE. Where the numbers come from: README.md, "How the sizes were found"."""
import numpy as np
from math import cos, sin, pi
import mason as m, relief, ashlar, wall
from ashlar import Arch, cell, stones, sheet
from relief import line, arc
from wall import mix, rough, tidy, teeth, MEAN, MORTAR, PLASTER, SMOOTH, NEW, PARAPET, step

FACE, BACK, WALK = -.70, 1.40, 6.10             # outer face, back of the thick wall, the walk on it
GATES, TOWERS = (-5.35, 4.85), (-15.40, 12.60)
TOP, FOOT, RAMP = 8.85, -3., .80                # top of the wall under the teeth, how deep it all goes, how thick the parapet is
WIDE, HEAD = 2.47, 6.12                         # half a gate front of smooth stone, and its height
ROUND, HOLLOW = 2.68, 1.70                      # the towers, outside and inside
LEFT, RIGHT = (-20.60, wall.TOP - 3.35 - wall.TOP), (18.40, .50)          # where the next piece of wall begins, and the height of its ground
DOOR = lambda c: Arch(c, 1.62, 2.45, 1.83)
VAULT = lambda c: Arch(c, 1.95, 3.85, 1.30, 1.5)
tight = lambda A: Arch(A.c, A.half + .003, A.spring, A.rise + .003, A.low)          # the mortar behind an arch reaches as far as this
TEETH = [-11.95, -10.95, -10.02, -9.10, -8.12] + [-2.40, -1.32, -.24, .86, 1.96] + [7.92, 9.06]
WINDOWS = [-8.70, -7.98, -2.67, -1.93, 1.35, 2.11, 7.64, 8.40]


def bodies():
    """The thick wall between and beside the gates, and the parapet that runs over them."""
    for i, (a, b) in enumerate(((TOWERS[0], GATES[0] - WIDE + .03), (GATES[0] + WIDE - .03, GATES[1] - WIDE + .03), (GATES[1] + WIDE - .03, TOWERS[1]))):
        rng = np.random.default_rng(60 + i); p = [(a, FACE), (b, FACE), (b, BACK), (a, BACK)]; path = relief.Path([(line(p[k], p[(k + 1) % 4], .5),)*2 for k in range(4)], lambda z: 0.*z)
        hidden = lambda x, y, z, run: (run % 2 == 1) | (np.hypot(x - TOWERS[0], y - FACE) < ROUND - .5) | (np.hypot(x - TOWERS[1], y - FACE) < ROUND - .5)
        zs = np.concatenate([ashlar.rows(FOOT, 0, .40, rng), ashlar.rows(0, 2., .275, rng)[1:], ashlar.rows(2., WALK, .245, rng)[1:]]); one, two = rough(rng, hidden, 3*i, 0., TOP, .45), rough(rng, hidden, 3*i + 40, 0., TOP, .8)
        def look(c, x, y): wall.choose(c, x, y, one, two, c.run == 0); c.d[c.run % 2 == 1] = -.05; c.tone[c.run == 2] *= 1.05
        relief.lay(path, zs, lambda k, z, u: (.26, .58), look, (), 70 + i, wall.fine, wave=.022, who='wall', mortar=MORTAR, plaster=PLASTER); relief.lid(relief.lay.top, WALK, MEAN*.62, 'HeroStone', who='walk'); relief.lid(relief.lay.foot, FOOT, MORTAR*.5, 'HeroStone', up=False, who='foot')
    a, b = TOWERS[0] + .6, TOWERS[1] - .6; p = [(a, FACE), (b, FACE), (b, FACE + RAMP), (a, FACE + RAMP)]; path = relief.Path([(line(p[k], p[(k + 1) % 4], .5),)*2 for k in range(4)], lambda z: 0.*z); rng = np.random.default_rng(64)
    zs = np.array([WALK, 6.35, 6.61, 6.86, 7.12, 7.36, 7.64, 7.93, 8.165, 8.40, 8.63, TOP]); H = []; u = lambda x, y: path.nearest(x, y)
    for x in WINDOWS: H += [(u(x, FACE) - .165, u(x, FACE) + .165, zs[7], zs[9], 0., .42), (u(x, FACE + RAMP) - .055, u(x, FACE + RAMP) + .055, zs[7], zs[9], 0., .38)]
    for c in GATES:
        for i in range(7): v = u(c + .19 + (i - 3)*.583, FACE + RAMP); H.append((v - .185, v + .185, zs[5], zs[7], 0., .55))
    hidden = lambda x, y, z, run: (run % 2 == 1) | (np.hypot(x - TOWERS[0], y - FACE) < ROUND - .4) | (np.hypot(x - TOWERS[1], y - FACE) < ROUND - .4) | ((y < FACE + .1) & (np.minimum(abs(x - GATES[0]), abs(x - GATES[1])) < 1.7) & (z < 8.3))
    one, two = rough(rng, hidden, 11, 0., TOP, .55), tidy(rng, hidden, PARAPET, .8); look = lambda c, x, y: wall.choose(c, x, y, one, two, c.run == 0)
    from ramparts import Since, tunnel
    k = Since(); relief.lay(path, zs, lambda i, z, u: (.26, .56), look, H, 75, lambda z: (7, 6), wave=.012, who='parapet', mortar=MORTAR, plaster=PLASTER); tunnel(k, MEAN*.5, reach=.25)
    relief.lid(relief.lay.top, TOP, MEAN*.66, 'HeroStone', who='wall top'); relief.lid(relief.lay.foot, WALK + .004, MORTAR*.4, 'HeroStone', up=False, who='foot'); teeth(TEETH, FACE + .01, FACE + .69, TOP, 21, h=.80)
    for c in GATES: teeth([c + .19 - 1.62, c + .19 - .54, c + .19 + .54, c + .19 + 1.62][:0], 0, 1, TOP, 1); m.box(c - WIDE - .02, c + WIDE + .02, -BACK - .02, -FACE - .06, WALK - .16, WALK + .012, mat='HeroStone', tone=MEAN*.62, bevel=0)


def portal(c, seed):
    """One gate: the smooth front with its pointed arch and two inscriptions, the passage, and the higher vault on the side of the town."""
    rng = np.random.default_rng(seed); D, Vt = DOOR(c), VAULT(c); smooth = lambda n, k=1.: mix(rng, n, SMOOTH, .045, .36)*k; n = (6, 9); y0, y1, y2 = FACE - .10, .40, BACK + .06
    zs = np.concatenate([ashlar.rows(FOOT, 0, .40, rng), ashlar.rows(0, D.spring, .25, rng)[1:], ashlar.rows(D.spring, 4.86, .235, rng)[1:], [5.07, 5.28, 5.50, 5.72, 5.92, HEAD]]); S = ashlar.front(y0)
    G = ashlar.round_arch(D, WIDE, zs, n, rng, (.34, .72)); mid = G[:, :, :, 0].mean((1, 2)) - c, G[:, :, :, 1].mean((1, 2)); plaque = ((abs(mid[0] + .0) < .40) & (mid[1] > 4.86) & (mid[1] < 5.28)) | ((abs(mid[0]) < .66) & (mid[1] > 5.28) & (mid[1] < 5.72))
    # the stones beside the inscriptions are cut to them
    rest = [q for q, k in zip(G, (mid[1] > 4.86) & (mid[1] < 5.72)) if not k]
    for a, b, h in ((4.86, 5.07, .40), (5.07, 5.28, .40), (5.28, 5.50, .66), (5.50, 5.72, .66)):
        for s in (-1, 1): q = ashlar.cuts(h, WIDE, .34, .72, rng); rest += [cell(c + s*u, c + s*v, a, b, n) for u, v in zip(q[:-1], q[1:])]
    G = np.array(rest); low = G[:, :, :, 1].mean((1, 2)); stones(S, G, smooth(len(G)), d=rng.normal(0, .002, len(G)), deep=.13, gap=.0022, lump=.0045, worn=.0035, chip=.003, rng=rng, who='gate front')
    ashlar.carved(S, c - .66, c + .66, 5.28, 5.72, ashlar.writing(1.26, .38, 2, rng, .010), MEAN*1.04, .0095, deep=.06, rng=rng); ashlar.carved(S, c - .40, c + .40, 4.86, 5.28, ashlar.writing(.70, .34, 3, rng, .0065), MEAN*.92, .0085, deep=.06, rng=rng)
    sheet(S, ashlar.behind(tight(D), WIDE - .006, FOOT, HEAD - .006), MORTAR)
    for s in (-1, 1): sheet(ashlar.side(c + s*(WIDE - .022), s), [cell(y0 + .018, y0 + .13, FOOT, HEAD - .004, (2, 2))], MORTAR, d=0.)
    m.box(c - WIDE + .03, c + WIDE - .03, -y0 - .13, -y0 - .010, HEAD - .10, HEAD - .02, mat='HeroStone', tone=MORTAR, bevel=0)
    # the passage
    L = D.line(FOOT, 40); T = ashlar.soffit(L, y0); us = np.concatenate([zs[zs < D.spring - .01] - FOOT, D.spring - FOOT + np.linspace(0, T.length - 2*(D.spring - FOOT), 19), T.length - (zs[zs < D.spring - .01] - FOOT)[::-1]]); passage(T, us, y1 - y0, rng, smooth, 'passage', .014)
    # the wall over the door, seen from inside, and the vault before it
    B = ashlar.back(y1); zb = np.concatenate([ashlar.rows(FOOT, 0, .5, rng), ashlar.rows(0, D.spring, .27, rng)[1:], ashlar.rows(D.spring, 5.25, .25, rng)[1:]]); G = ashlar.round_arch(D, 2.02, zb, (5, 7), rng, (.3, .6)); stones(B, G, smooth(len(G), .96), d=rng.normal(0, .003, len(G)), rng=rng, who='gate inside'); sheet(B, ashlar.behind(tight(D), 2.02, FOOT, 5.25), MORTAR)
    L = Vt.line(FOOT, 40); T = ashlar.soffit(L, y1 - .03); us = np.concatenate([zs[zs < Vt.spring - .1] - FOOT, Vt.spring - FOOT + np.linspace(0, T.length - 2*(Vt.spring - FOOT), 17), T.length - (zs[zs < Vt.spring - .1] - FOOT)[::-1]]); passage(T, us, y2 - y1 + .03, rng, smooth, 'vault')
    I = ashlar.back(y2); zi = np.concatenate([ashlar.rows(FOOT, 0, .45, rng), ashlar.rows(0, Vt.spring, .27, rng)[1:], ashlar.rows(Vt.spring, 5.42, .27, rng)[1:], [5.57, 5.83, WALK + .01]]); G = ashlar.round_arch(Vt, WIDE + .04, zi, (6, 8), rng, (.34, .74), ring=.30, stone=.34); keep = np.ones(len(G), bool); tiles = [c - 1.72, c, c + 1.72] if c < 0 else []
    q = G[:, :, :, 0].mean((1, 2)), G[:, :, :, 1].mean((1, 2)); keep = ~((q[1] > 5.57) & (q[1] < 5.83)) if tiles else keep; G = list(G[keep])
    if tiles:
        x = [c - WIDE - .04] + [t + s*.14 for t in tiles for s in (-1, 1)] + [c + WIDE + .04]
        for a, b in zip(x[::2], x[1::2]): k = ashlar.cuts(a, b, .34, .8, rng); G += [cell(u, v, 5.57, 5.83, (6, 8)) for u, v in zip(k[:-1], k[1:])]
        for t in tiles: ashlar.carved(I, t - .14, t + .14, 5.57, 5.83, ashlar.writing(.25, .23, 2, rng, .006), MEAN*.95, .009, rng=rng)
    G = np.array(G); stones(I, G, smooth(len(G), 1.05), d=rng.normal(0, .003, len(G)), deep=.10, rng=rng, who='town front'); sheet(I, ashlar.behind(tight(Vt), WIDE + .034, FOOT, WALK), MORTAR)
    for s in (-1, 1): sheet(ashlar.side(c + s*(WIDE + .018), s), [cell(y2 - .10, y2 - .018, FOOT, WALK, (2, 2))], MORTAR, d=0.)
    # an iron lantern on its chain
    iron = (.02, .02, .021); x, y, z = c, -(y1 + .55), 5.10; m.tube([(x, y, z), (x, y, z - .28)], .008, 5, 'HeroIron', iron); m.turned(x, y, [(.0, z - .60), (.075, z - .58), (.085, z - .55), (.115, z - .38), (.12, z - .36), (.03, z - .28), (.0, z - .26)], 8, mat='HeroIron', tone=iron)


def passage(T, us, deep, rng, smooth, who, start=0.):
    """Stones under an arch, laid in rows across it."""
    G = []; us = us + .005*np.sign(T.length/2 - us)*((us > .01) & (us < T.length - .01))       # its rows do not end in one plane with those of the front
    for i, (a, b) in enumerate(zip(us[:-1], us[1:])): k = ashlar.cuts(.012, deep - .012, .34, .62, rng); G += [cell(a, b, u, v, (6, 6)) for u, v in zip(k[:-1], k[1:])]
    G = np.array(G); stones(T, G, smooth(len(G), .95), d=.007 + rng.normal(0, .003, len(G)).clip(-.004, .006), deep=.057, lump=.006, worn=.008, rng=rng, who=who); sheet(T, [cell(0., T.length, start, deep - .014, (2, 160))], MORTAR)


# --- the box over each gate ---------------------------------------------------------------------------------------------------------------------------------
BOX, OUT, SILL, LID = 2.17, .55, 6.77, 8.54     # half its width, how far it stands out, its foot and its top
SLOT, PIER = .352, .235; BAY = SLOT + PIER
def lobes(x):
    """How high the head of a slot is, x from its middle: a small round leaf on top, two at its sides."""
    x = np.abs(x); top = np.where(x < .070, 7.11 + np.sqrt(np.maximum(.072**2 - x*x, 0)), 0.); leaf = np.where((x >= .05) & (x < .150), 7.035 + np.sqrt(np.maximum(.046**2 - (x - .104)**2, 0)), 0.); hip = np.where((x >= .13) & (x < SLOT/2), 6.93 - .05*(x > .158), 0.); return np.maximum(np.maximum(top, leaf), np.maximum(hip, 0))
def lion(way):
    """A lion that walks towards `way`, its tail over its back."""
    p = [(-.15, .03, .070, .13, .05, .080), (.13, .05, .085, .20, .10, .085), (.23, .12, .072, .27, .12, .060), (.27, .10, .045, .315, .085, .030), (.21, .19, .022, .23, .205, .012), (.27, .185, .020, .285, .20, .012),
         (.14, .0, .046, .19, -.11, .030), (.19, -.11, .028, .25, -.17, .022), (.25, -.175, .024, .295, -.175, .020), (.08, .0, .040, .07, -.12, .026), (.07, -.12, .026, .10, -.19, .022), (.10, -.195, .023, .145, -.195, .019),
         (-.15, .02, .056, -.13, -.09, .034), (-.13, -.09, .030, -.20, -.16, .023), (-.20, -.175, .024, -.145, -.18, .019), (-.19, .02, .046, -.24, -.08, .030), (-.24, -.08, .028, -.29, -.14, .022), (-.29, -.155, .024, -.24, -.16, .019)]
    t = np.linspace(0, 1, 7); q = [(-.21 - .10*np.sin(k*2.5), .05 + .20*k) for k in t] + [(-.25, .265)]; p = [(a, b, r*1.28, c, d, s*1.28) for a, b, r, c, d, s in p] + ashlar.polyline(q, .020); f = ashlar.limbs(p, .022, .016, .70, .009); g = ashlar.limbs(ashlar.polyline([(.17, .20), (.155, .12), (.17, .04), (.21, .0)], .012) + ashlar.polyline([(-.06, .09), (.02, .06), (.07, .02)], .009), .012, .008)
    return lambda u, v: f(u*way, v) - .6*g(u*way, v)*(f(u*way, v) > .010)
def bull():
    """A bull's head from the front, with the sun and the moon beside its muzzle."""
    p = [(0, .09, .105, 0, .02, .095), (0, .02, .092, 0, -.12, .062), (0, -.13, .066, 0, -.155, .060), (-.10, .055, .026, -.17, .03, .014), (.10, .055, .026, .17, .03, .014)]
    for s in (-1, 1): p += ashlar.polyline([(s*.07, .13), (s*.125, .155), (s*.150, .20), (s*.135, .255), (s*.115, .275)], .021)
    p += [(-.165, -.115, .034, -.165, -.115, .034), (.165, -.115, .034, .165, -.115, .034)]; f = ashlar.limbs(p, .022, .014, .70, .009); g = ashlar.limbs([(-.045, .035, .014, -.045, .035, .014), (.045, .035, .014, .045, .035, .014), (-.02, -.135, .009, -.02, -.135, .009), (.02, -.135, .009, .02, -.135, .009), (.180, -.10, .026, .180, -.10, .026)], .016, .008); return lambda u, v: f(u, v) - g(u, v)

def box(c, seed):
    """The box over the gate from which it was defended: brackets, seven slots, lions and a bull's head, a moulding, teeth."""
    rng = np.random.default_rng(seed); y = FACE - OUT; F = -FACE; S = ashlar.front(y); smooth = lambda n, k=1.: mix(rng, n, [.18, .30, .30, .06, .10, .02, .04], .045, .36)*k; sheets = []
    # brackets
    xs = c + (np.arange(8) - 3.5)*BAY; edges = [6.14, 6.31, 6.47, 6.625, SILL + .10]; d = [.17, .30, .425, OUT - .012]
    for i in range(4):
        lo, hi = edges[i], edges[i + 1]; n = len(xs); w = PIER - .022; m.boxes(np.stack([xs, np.full(n, F + (d[i] + .10 - .25)/2), np.full(n, (lo + hi)/2)], 1), (w, d[i] + .10 + .05, hi - lo - .012), 'HeroDressed', smooth(n, .98), .012); m.boxes(np.stack([xs, np.full(n, F + d[i] - .10), np.full(n, hi - .030)], 1), (w + .005, .20 + .036, .034), 'HeroDressed', smooth(n, .92), .006)
    m.boxes(np.stack([xs, np.full(len(xs), F + (OUT - .26)/2 - .05), np.full(len(xs), 7.23)], 1), (PIER - .06, OUT - .16, .74), 'HeroStone', MEAN*.5, 0)          # behind the plate the brackets go on as walls between the slots
    m.box(c - BOX + .035, c + BOX - .035, F - .05, F + OUT - .03, 7.34, 7.42, mat='HeroStone', tone=MEAN*.10, bevel=0)          # the dark roof of the slots
    # the plate with the heads of the slots, one stone to each bracket
    G = []
    for i, x in enumerate(xs): a, b = max(x - BAY/2, c - BOX), min(x + BAY/2, c + BOX); u = np.linspace(a, b, 34); near = c + np.clip(np.round((u - c)/BAY), -3, 3)*BAY; q = np.abs(u - near); G.append(cell(a, b, np.where(q < SLOT/2, lobes(np.minimum(q, SLOT/2 - 1e-4)), SILL - .01), 7.32, (9, 34)))
    stones(S, G, smooth(8, 1.02), d=.013, deep=.20, gap=.002, worn=.005, chip=.0015, rng=rng, who='slots')
    # above it plain courses, and three carved slabs
    zs = [7.32, 7.58, 7.88, 8.18, 8.36, LID]; G = []; P = [(-.80, .36, lion(1)), (.0, .25, bull()), (.80, .36, lion(-1))]
    for k, (a, b) in enumerate(zip(zs[:-1], zs[1:])):
        x = [-BOX, BOX] if k not in (1, 2) else [-BOX] + [p + s*w for p, w, _ in P for s in (-1, 1)] + [BOX]
        for u, v in zip(x[::2], x[1::2]): q = ashlar.cuts(u, v, .32, .74, rng) if v - u > .5 else np.array([u, v]); G += [cell(c + e, c + f, a, b, (6, 8)) for e, f in zip(q[:-1], q[1:])]
    G = np.array(G); stones(S, G, smooth(len(G)), d=rng.normal(0, .003, len(G)), rng=rng, who='box'); sheet(S, [cell(c - BOX + .006, c + BOX - .006, 7.25, LID, (2, 2))], MORTAR)
    for p, w, h in P: ashlar.carved(S, c + p - w, c + p + w, 7.58, 8.18, h, MEAN*1.06, .0115, rng=rng)
    for s in (-1, 1):
        T = ashlar.side(c + s*BOX, s); z = [SILL + .10, 7.08, 7.32, 7.58, 7.88, 8.18, 8.36, LID]; G = np.array([cell(u, v, a, b, (6, 7)) for i, (a, b) in enumerate(zip(z[:-1], z[1:])) for k in [[y, y + (.30, .24)[i % 2], FACE + .03]] for u, v in zip(k[:-1], k[1:])]); stones(T, G, smooth(len(G)), rng=rng, deep=.05, who='box'); sheet(T, [cell(y + .006, FACE + .02, SILL + .10, LID, (2, 2))], MORTAR)
    # the moulding and the lid
    for lo, hi, e in ((LID - .004, LID + .05, .030), (LID + .046, LID + .145, .058)):
        q = np.linspace(-BOX - e, BOX + e, 6); q[1:-1] += rng.uniform(-.1, .1, 4); m.boxes(np.stack([c + (q[:-1] + q[1:])/2, np.full(5, F + (OUT + e - .35)/2), np.full(5, (lo + hi)/2)], 1), np.stack([np.diff(q) - .005, np.full(5, OUT + e + .35), np.full(5, hi - lo)], 1), 'HeroDressed', smooth(5, .95), .012)
    e = BOX - .02; teeth([c - e, c - 1.08, c, c + 1.08, c + e], y + .01, y + .55, LID + .14, seed + 5, h=.77, w=.72, halves={0: -1, 4: 1}, smooth=True, size=(8, 6))


def town_side():
    """What is let into the back of the wall between the gates: three slabs with writing in one frame, and a long carved bar."""
    c = -.30; S = ashlar.back(BACK); rng = np.random.default_rng(88); t = MEAN*1.02; m.warp = None
    F = [(c - .42, c + .42, 5.79, 5.95), (c - .42, c - .25, 4.86, 5.79), (c + .25, c + .42, 4.86, 5.79), (c - .42, c + .42, 4.72, 4.86), (c - .92, c + .92, 3.99, 4.08), (c - .92, c + .92, 3.732, 3.83), (c - .92, c - .82, 3.83, 3.99), (c + .82, c + .92, 3.83, 3.99)]
    stones(S, [cell(*f, (5, 9)) for f in F], mix(rng, len(F), SMOOTH, .05, .4), d=.030, deep=.06, rng=rng, who='frames')
    for i in range(3): ashlar.carved(S, c - .25, c + .25, 4.86 + .31*i, 4.86 + .31*(i + 1), ashlar.writing(.46, .27, 2, rng, .008), t*(.98, .94, 1.0)[i], .0095, d=.018, deep=.06, rng=rng)
    ashlar.carved(S, c - .82, c + .82, 3.83, 3.99, lambda u, v: .055*np.sqrt(np.clip(1 - (v/.075)**2, 0, 1)) + .5*ashlar.writing(1.6, .12, 1, np.random.default_rng(5), .007)(u, v), t, .011, d=.010, deep=.06, rng=rng)


FLOOR = WALK + .02                              # the floor of a tower lies a little over the walk, not in one plane with it
def towers():
    for i, cx in enumerate(TOWERS):
        rng = np.random.default_rng(80 + i); a = lambda R: [np.concatenate([line((cx - R, BACK - .3), (cx - R, FACE), .3)[:-1], arc((cx, FACE), R, 180, 360, 3.)[:-1], line((cx + R, FACE), (cx + R, BACK - .3), .3)]), np.linspace((cx + R, BACK - .3), (cx - R, BACK - .3), 12)]; path = relief.Path([(p, q) for p, q in zip(a(ROUND + .16), a(ROUND))], lambda z: step(z, -2., 7.)); foot = FOOT - (1.5 if i == 0 else 0.)
        base = 0. if i else -1.2; hidden = lambda x, y, z, run: (run == 1) | (y > FACE + .55) | ((y > FACE + .15) & (z < (FLOOR if (i == 0) else 6.4)))
        zs = np.concatenate([ashlar.rows(foot, base, .40, rng), ashlar.rows(base, 3., .30, rng)[1:], ashlar.rows(3., FLOOR, .25, rng)[1:]]); look = rough(rng, hidden, 21 + i, base, TOP, .30, lambda x, y, z: .5*step(z, 3., 1.5)); relief.lay(path, zs, lambda k, z, u: (.34, .66) if z < 3 else (.26, .56), look, (), 90 + i, wall.fine, wave=.02, who='tower', mortar=MORTAR, plaster=PLASTER)
        relief.lid(relief.lay.top, FLOOR, MEAN*.62, 'HeroStone', who='tower floor'); relief.lid(relief.lay.foot, foot, MORTAR*.5, 'HeroStone', up=False, who='foot'); flank = -3. if i == 0 else -177.
        z = wall.crown(cx, FACE, ROUND, HOLLOW, FACE + RAMP + .03, FLOOR, 10.17, 82 + i, holes=((-86., 1.0, 8.22, 9.42), (flank, .34, 7.75, 8.2)), dark=.35, high=.80, drum=.95)
        m.tube([(cx - .3, -FACE + 1.75, FLOOR), (cx - .3, -FACE + 1.75, z + 3.6)], .035, 8, 'HeroIron', (.55, .55, .54))          # the flagpole


def ends():
    """A few metres of the wall that goes on, made like all other pieces, so the next piece fits."""
    x, z = LEFT; m.here.append((np.array([0., FACE, 0.]), *m.here[-1][1:]))
    from ramparts import Since
    k = Since(); a = lambda x, y, z: np.hypot(x - TOWERS[0], y) < ROUND - .35; wall.straight(x, TOWERS[0] - .6, 51, z, (True, False), False, None, [x + wall.FIRST + wall.PITCH*i for i in range(3)], [x + wall.LOOP + wall.PITCH*i for i in range(2)], .45, None, .03, a)
    x, z = RIGHT; b = lambda x, y, z: np.hypot(x - TOWERS[1], y) < ROUND - .35; wall.straight(TOWERS[1] + .6, x, 52, z, (False, True), True, None, [x - 10 + wall.FIRST + wall.PITCH*i for i in range(6, 9)], [x - 10 + wall.LOOP + wall.PITCH*i for i in range(6, 9)], .8, None, .03, b)
    k.move(lambda P: P + [0, FACE, 0]); m.here.pop()


def dirt(x, y, z):
    """0..1: how much dark crust lies on the stones."""
    near = np.minimum(abs(x - GATES[0]), abs(x - GATES[1])); front = y < 0; a = np.where(front, .36 + .22*step(z, 5., 8.), np.where(z < WALK, np.where(near < WIDE + .05, .22 + .26*step(z, 5., 6.1), .52), .16)); a = np.where(front & (near < WIDE) & (z < HEAD), .14 + .34*step(z, 4.8, 6.1), a); a = np.where((y < FACE - .2) & (near < BOX + .1) & (z > 6.1), .42, a)
    a = np.where(front & (x > TOWERS[1] + 1.) & (z < RIGHT[1] + TOP), .85, a); return np.where(z > np.where((np.abs(x - TOWERS[0]) < 3) | (np.abs(x - TOWERS[1]) < 3), 11., TOP + (x > TOWERS[1])*.4), .16, a)


def shade(x, y, z):
    """Soot and dark in the slots of the two boxes."""
    near = np.minimum(abs(x - GATES[0]), abs(x - GATES[1])); return 1 - .72*((y > FACE - OUT + .13) & (y < FACE + .12) & (near < BOX - .02))*step(z, 6.2, 6.9)*(z < 7.7)


def build():
    wall.ENDS[0] = None; bodies(); towers(); ends(); town_side()
    for i, c in enumerate(GATES): portal(c, 100 + i); box(c, 110 + i)
    hull()


def hull():
    """What cars bump into: open where one drives through."""
    a, b = TOWERS
    for x0, x1 in ((a, GATES[0] - 1.60), (GATES[0] + 1.60, GATES[1] - 1.60), (GATES[1] + 1.60, b)): m.hull_prism([(x0, FACE - .10), (x1, FACE - .10), (x1, BACK + .06), (x0, BACK + .06)], FOOT, 2.6)
    for c in GATES:                                # the arch in steps, over the cars
        D = DOOR(c); z = [2.58, 3.1, 3.6, 4.0]
        for lo, hi in zip(z[:-1], z[1:]):
            w = float(D.wide(hi)) - .02
            for s in (-1, 1): m.hull_prism([(c + s*w, FACE - .10), (c + s*2.6, FACE - .10), (c + s*2.6, BACK), (c + s*w, BACK)], lo, hi)
        m.hull_prism([(c - BOX, FACE - OUT), (c + BOX, FACE - OUT), (c + BOX, FACE + .1), (c - BOX, FACE + .1)], 6.7, 9.2)
    for x0, x1 in ((a, GATES[0] - 2.58), (GATES[0] + 2.58, GATES[1] - 2.58), (GATES[1] + 2.58, b)): m.hull_prism([(x0, FACE), (x1, FACE), (x1, BACK), (x0, BACK)], 2.58, 4.02)
    m.hull_prism([(a, FACE), (b, FACE), (b, BACK), (a, BACK)], 4.0, WALK); m.hull_prism([(a, FACE), (b, FACE), (b, FACE + RAMP), (a, FACE + RAMP)], WALK - .02, 9.2)
    for i, x in enumerate(TOWERS): p = [(x - ROUND - .1, FACE + RAMP), *arc((x, FACE), ROUND + .12, 180, 360, 15.), (x + ROUND + .1, FACE + RAMP)]; m.hull_prism(p, FOOT - (1.5 if i == 0 else 0), 12.2)
    for x0, x1, z in ((LEFT[0], a, LEFT[1]), (b, *RIGHT)): m.hull_prism([(x0, FACE - .1), (x1, FACE - .1), (x1, FACE + wall.LOWER), (x0, FACE + wall.LOWER)], z + wall.FOOT, z + wall.LEDGE); m.hull_prism([(x0, FACE), (x1, FACE), (x1, FACE + wall.THICK), (x0, FACE + wall.THICK)], z + wall.LEDGE - .02, z + wall.TOP + .3)
