"""The town wall of Baku in pieces of 10 m, a half-round tower, and what the gates share with them: stones, teeth, crowns.
x runs along the wall to the right seen from outside, y to the back (into the town), z up. The outer face stands at y = 0, the ground at z = 0."""
import numpy as np
from math import cos, sin, pi, radians
import mason as m, relief, ashlar, ramparts
from mason import lin
from relief import noise2, arc, line
from ramparts import Since

FOOT, TOP, LEDGE = -3., 8.6, 6.2                # everything goes on below the ground; top of the wall under the teeth; the walk behind the parapet
THICK, LOWER, BATTER = 1.0, 1.45, .16           # the parapet; the wall under the walk; how much the foot stands out
PITCH, FIRST, LOOP, TOOTH = 10/9, .38, .82, .82          # teeth: distance, middle of the first from the left end, loopholes likewise; height of a tooth
step = lambda x, a, b: np.clip((x - a)/(b - a), 0, 1)

# --- shades of stone, read off the photographs, linear ------------------------------------------------------------------------------------------------
OCHRE, SAND, GREY, BROWN, PALE, DARK, BLUE = [lin(c) for c in ('b39360', 'bda67c', 'a19276', '94754b', 'cbb891', '6f6048', '908a7c')]
SHADES = np.array([OCHRE, SAND, GREY, BROWN, PALE, DARK, BLUE]); MEAN = np.array([.24, .30, .20, .10, .10, .02, .04])@SHADES
MORTAR = lin('b3a07c')*.80; PLASTER = lin('b5a27d')*.86
def mix(rng, n, shares, even=.06, own=.42):
    """A shade for each stone. shares: weights of the seven above. own: how far the stones differ."""
    p = np.broadcast_to(np.asarray(shares, float), (n, 7)); k = (rng.random(n)[:, None] > np.cumsum(p, 1)/p.sum(1)[:, None]).sum(1).clip(0, 6)
    return (SHADES[k]*own + MEAN*(1 - own))*(1 + rng.normal(0, even, n).clip(-.18, .18))[:, None]
OLD, SMOOTH, NEW = [.26, .24, .22, .12, .08, .03, .05], [.34, .24, .16, .14, .06, .01, .05], [.16, .40, .10, .03, .30, 0., .01]
m.TRIM, m.MORTAR, m.TONES = MEAN*1.02, MORTAR, np.array([SAND, OCHRE, GREY, PALE, MEAN])          # the kit's own mouldings in this stone


def old(c, x, y, z, rng, worn=1., salt=0):
    """Uneven courses, every stone a little different: some eaten, some lost, some laid again and flat. Gives how worn each is, 0..1."""
    n = c.n; f = field(x + y, z, 2.9, 31 + salt)*.6 + field(x + y, z, .9, 32 + salt)*.4; w = np.clip(.42 + 1.5*(f - .5) + rng.normal(0, .26, n), 0, 1)*worn
    washed = step(field(x + y, z, 1.4, 34 + salt), .54, .72)          # washed: where the mortar is gone
    c.d[:] = rng.normal(0, .0075, n).clip(-.018, .018); c.lump[:] = .005 + .019*w; c.round[:] = .004 + .010*w; c.ragged[:] = .002 + .013*w; c.joint[:] = .005 + .008*rng.random(n) + .040*w*washed*rng.random(n)
    eaten = rng.random(n) < .16*worn*(.3 + 1.7*w); c.hollow[eaten] = rng.uniform(.025, .075, eaten.sum()); lost = (rng.random(n) < .006*worn) & (f > .5); c.d[lost] -= rng.uniform(.07, .16, lost.sum()); c.lump[lost] = .02
    c.smear[:] = 0.; c.coat = lambda a, b, q, u: mortared(a + b, q, salt)*worn; return w, f, lost
def mortared(x, z, salt=0):
    """0..1: old mortar smeared over joints and stones, in patches with soft edges."""
    return .72*step(field(x, z, 1.7, 33 + salt)*.36 + field(x, z, .42, 35 + salt)*.34 + field(x, z, .13, 36 + salt)*.30, .54, .66)


ENDS = [None]                                    # half the length of a piece that goes on in the next one: near its ends all patches are the same in all pieces
def meet(f, x):
    """f(x) in the middle of a piece, one common pattern towards its ends that goes on over the joint."""
    if not ENDS[0]: return f(x)
    e = ENDS[0]; w = step(e - np.abs(x), .3, 1.6); w = w*w*(3 - 2*w); return f(x)*w + f(np.where(x > 0, x - 2*e, x) + 977.)*(1 - w) if np.any(w < 1) else f(x)
def field(x, z, size, salt): return meet(lambda q: noise2(q, z, size, salt), x)
def crust(x, z, salt=0): return field(x, z, 3.7, 41 + salt)*.55 + field(x, z, 1.1, 42 + salt)*.30 + field(x, z, .4, 43 + salt)*.15
def dirt(x, y, z):
    """0..1: how much dark crust lies on the stones of a piece: most on the old wall, less on the parapet, little on the teeth."""
    return np.where(z > TOP, .16, np.where(z > LEDGE, .40, np.where(y < .4, .74, .55)))
def rough(rng, plain=None, salt=0, z0=0., top=TOP, dark=.5, clean=None):
    """The look of the big faces. plain(x, y, z, run) -> stones nobody sees; dark: how much of the upper part has gone brown; clean(x, y, z): 0..1, laid again."""
    def look(c, x, y):
        n, z = c.n, np.full(c.n, (c.z0 + c.z1)/2); w, f, lost = old(c, x, y, z, rng, salt=salt); h = z - z0; c.mat[:] = 'HeroStone'; base = np.tile(OLD, (n, 1)).astype(float); q = crust(x + y, z, salt)
        up = (.45 + .55*step(h, 1.5, 7.))*dark; base[:, 3] += .9*up*step(q, .42, .60); base[:, 5] += .45*up*step(q, .50, .66); t = mix(rng, n, base)*(1 - .50*up*step(q + rng.normal(0, .10, n), .44, .60))[:, None]
        new = rng.random(n) < .05 + .5*step(field(x + y, z, 2.2, 45 + salt), .62, .75) + (clean(x, y, z) if clean else 0.); c.mat[new & ~lost] = 'HeroDressed'
        for a, v in ((c.lump, .004), (c.round, .006), (c.ragged, .003), (c.joint, .010)): a[new] = v
        c.hollow[new] = 0.; t[new] = mix(rng, n, [.22, .30, .22, .06, .14, .01, .05], .07)[new]; c.tone[:] = t; c.bare[:] = lost
        if plain is not None: c.plain[:] = plain(x, y, z, c.run)
        c.plain |= z < z0 - 2.0; c.d[c.plain] = 0.
    return look
def tidy(rng, plain=None, shares=NEW, worn=.45):
    """Parapets, teeth and tower tops: laid again in our time, smaller and paler, with open joints."""
    def look(c, x, y):
        n, z = c.n, np.full(c.n, (c.z0 + c.z1)/2); w, f, lost = old(c, x, y, z, rng, worn); c.d[lost] = 0.; c.mat[:] = np.where(rng.random(n) < .35, 'HeroDressed', 'HeroStone'); c.joint[:] = np.clip(c.joint, .008, .020); c.round[:] = np.minimum(c.round, .008)
        c.tone[:] = mix(rng, n, [.20, .34, .16, .08, .18, .02, .02] if shares is None else shares, .07)
        if plain is not None: c.plain[:] = plain(x, y, z, c.run); c.d[c.plain] = 0.
    return look
def choose(c, x, y, one, other, first):
    """The stones in `first` look like one, the rest like the other."""
    names = ('d', 'joint', 'lump', 'hollow', 'round', 'ragged', 'smear', 'tone', 'mat', 'bare', 'plain'); fresh = {n: getattr(c, n).copy() for n in names}; other(c, x, y); keep = {n: getattr(c, n).copy() for n in names}
    for n, v in fresh.items(): getattr(c, n)[:] = v
    one(c, x, y)
    for n, v in keep.items(): getattr(c, n)[~first] = v[~first]
PARAPET = [.22, .32, .20, .12, .10, .03, .01]


# --- teeth ----------------------------------------------------------------------------------------------------------------------------------------------
def teeth(xs, y0, y1, z, seed, h=TOOTH, w=.72, halves=None, smooth=False, turn=None, size=(6, 5)):
    for i, x in enumerate(xs):
        rng = np.random.default_rng(seed*100 + i); inner = tidy(rng, None, PARAPET if not smooth else SMOOTH, .75 if not smooth else .2)
        def look(c, a, b):
            inner(c, a, b); c.d[:] *= .8
            if smooth: c.mat[:] = 'HeroDressed'; c.joint[:] = .007; c.smear[:] = 0
        k = 0 if smooth or turn is not None else 1; ramparts.tooth(x + k*rng.normal(0, .018), y0 + .045*(not smooth) + k*rng.normal(0, .006), y1, z - .09, w*(1 + k*rng.normal(0, .025)), h*(1 + k*rng.normal(0, .02)) + .09, look=look, seed=seed*100 + i, half=halves.get(i, 0) if halves else 0, mortar=MORTAR, tone=MEAN*.62, turn=turn, size=size)


# --- a straight piece -----------------------------------------------------------------------------------------------------------------------------------
ROWS = np.round(np.concatenate([ashlar.rows(FOOT, 0, .40, np.random.default_rng(1)), ashlar.rows(0, 1.8, .30, np.random.default_rng(2))[1:], ashlar.rows(1.8, LEDGE, .262, np.random.default_rng(3))[1:]]), 4)
HIGH = np.array([LEDGE, 6.44, 6.70, 6.94, 7.20, 7.42, 7.64, 7.865, 8.09, 8.34, TOP])          # the loopholes lie between 7.64 and 8.09
GRIP = np.random.default_rng(12); LOW_GRIP, HIGH_GRIP = GRIP.uniform(.05, .21, len(ROWS) - 1)*np.where(np.arange(len(ROWS) - 1) % 2, 1, -1), np.array([.12, -.16, .10, -.14, .15, -.12, 0., 0., .10, -.12])
def fine(z, near=5.2): return (6, 5) if z < -1. else (10, 7) if z < 3.2 else (8, 7) if z < near else (7, 5)

def outline(x0, x1, thick, tongue, foot=0., bay=None):
    """The outline of a wall seen from above, corner to corner: (runs, what each is). tongue: a rounded end on the right that fills the wedge when
    the next piece turns away. bay: (x, outer radius, inner radius or None) of a half-round tower; with an inner radius it is a shell open to the town."""
    y0 = -foot
    if bay: c, R, r = bay; R = R + foot*.9; q = np.degrees(np.arcsin(foot/R)); e = R*cos(radians(q)); runs, kind = [line((x0, y0), (c - e, y0)), arc((c, 0.), R, 180 + q, 360 - q, 3.), line((c + e, y0), (x1, y0))], ['front']*3
    else: runs, kind = [line((x0, y0), (x1, y0))], ['front']
    if tongue: t = np.radians(np.linspace(78, 90, 6)); rr = thick - .05*step(90 - np.degrees(t), 0, 3); a = np.stack([x1 + rr*np.cos(t), rr*np.sin(t)], 1); a[-1] = (x1, thick); runs += [line((x1, y0), (x1, .10), .3), line((x1, .10), (x1 + .22, .22), .3), line((x1 + .22, .22), a[0], .3), a]; kind += ['end', 'end', 'end', 'tongue']
    else: runs += [line((x1, y0), (x1, thick), .3)]; kind += ['end']
    if bay and bay[2]: runs += [line((x1, thick), (c + r, thick)), np.concatenate([line((c + r, thick), (c + r, 0.), .2)[:-1], arc((c, 0.), r, 360, 180, 4.)[:-1], line((c - r, 0.), (c - r, thick), .2)]), line((c - r, thick), (x0, thick))]; kind += ['town', 'hollow', 'town']
    else: runs += [line((x1, thick), (x0, thick))]; kind += ['town']
    return runs + [line((x0, thick), (x0, y0), .3)], np.array(kind + ['end'])

def straight(x0=-5., x1=5., seed=1, z=0., grips=(True, True), tongue=True, bay=None, xs=None, loops=None, dark=.5, clean=None, swell=.05, hide=None, down=0., rich=True):
    """A wall from x0 to x1 with its ground at height z. xs: the middles of the teeth, loops: those of the loopholes (None: as in all pieces).
    hide(x, y, z): stones that lie inside something else. down: how much deeper than usual the foot goes."""
    rng = np.random.default_rng(seed); xs = [x0 + FIRST + PITCH*i for i in range(9)] if xs is None else xs; loops = [x0 + LOOP + PITCH*i for i in range(9)] if loops is None else loops; mark = Since(); lean = lambda q: step(q, z + FOOT, z + 6.)
    small = bay and (bay[0], bay[1], None); (lo, kind), (hi, _) = outline(x0, x1, LOWER, tongue, BATTER, small), outline(x0, x1, LOWER, tongue, 1e-4, small); path = relief.Path([(even(p, max(len(p), len(q))), even(q, max(len(p), len(q)))) for p, q in zip(lo, hi)], lean)
    unseen = lambda kind: lambda x, y, q, run: (kind[run] == 'end') | (hide(x, y, q) if hide else False)
    first = rough(rng, unseen(kind), seed, z, z + TOP, dark, clean); behind = rough(rng, unseen(kind), seed + 7, z, z + TOP, .15)
    def low(c, x, y): choose(c, x, y, first, behind, kind[c.run] == 'front'); c.tone[kind[c.run] != 'front'] *= .80 + .10*step((c.z0 + c.z1)/2 - z, 0, 3); q = kind[c.run] == 'end'; c.d[q], c.joint[q], c.hollow[q] = -.05, 0., 0.; q = kind[c.run] == 'tongue'; c.d[q], c.joint[q], c.ragged[q], c.hollow[q] = 0., .006, .001, 0.
    zs = z + ROWS; zs = np.concatenate([[zs[0] - down], zs[1:]]) if down else zs; big = lambda i, q, u: (.30, .72) if q - z > 1.8 else (.36, .85); relief.lay(path, zs, big, low, (), seed, lambda q: fine(q - z) if not bay else (9, 7) if -1. < q < 3.2 else (7, 6) if q < 5.2 else (6, 5), wave=0., who='wall', mortar=MORTAR, plaster=PLASTER); a = relief.lay.top; ends_low = path.ends; relief.lid(relief.lay.foot, zs[0], MORTAR*.5, 'HeroStone', up=False, who='foot')
    # the parapet: outer face goes on, the back steps in at the walk
    runs, kind = outline(x0, x1, THICK, tongue, 0., bay); path = relief.Path([(r, r) for r in runs], lambda q: 0.*q)
    outer, inner = rough(rng, unseen(kind), seed, z, z + TOP, dark, clean), tidy(rng, unseen(kind), PARAPET, .6)
    def high(c, x, y): choose(c, x, y, outer, inner, kind[c.run] == 'front'); q = kind[c.run] == 'end'; c.d[q], c.joint[q], c.hollow[q] = -.05, 0., 0.; q = kind[c.run] == 'tongue'; c.d[q], c.joint[q], c.ragged[q], c.hollow[q] = 0., .006, .001, 0.
    H = []; zh = z + HIGH
    for x in loops: g = .165; u0 = path.nearest(x, 0.); u1 = path.nearest(x, THICK); H += [(u0 - g, u0 + g, zh[6], zh[8], 0., THICK/2), (u1 - g, u1 + g, zh[6], zh[8], 0., THICK/2)]
    if bay:
        c, R, r = bay
        for deg, w, k0, k1 in BAY_LOOPS: p = [(c + q*cos(radians(deg)), q*sin(radians(deg))) for q in (R, r)]; u = [path.nearest(*a) for a in p]; H += [(u[0] - w/2, u[0] + w/2, zh[k0], zh[k1], 0., (R - r)/2), (u[1] - w/2*r/R, u[1] + w/2*r/R, zh[k0], zh[k1], 0., (R - r)/2)]
    open_ = Since(); relief.lay(path, zh, lambda i, q, u: (.28, .62), high, H, seed + 1, lambda q: (7, 6), wave=0., who='parapet', mortar=MORTAR, plaster=PLASTER); b, top = relief.lay.foot, relief.lay.top; ramparts.tunnel(open_, MEAN*.55)
    if bay:
        for deg, w, k0, k1 in BAY_LOOPS:
            if w > .5: tower_arch(bay[0], 0., bay[1], bay[2], deg, w, zh[k0], zh[k1], rng)
    e, f = ends_low, path.ends; marks, to = e, f
    if bay: u = lambda x: e[-3] + (x1 - x); c, r = bay[0], bay[2]; marks, to = [*e[:-2], u(c + r), u(c + .25), u(c - .25), u(c - r), *e[-2:]], [*f[:-3], f[-4] + .04, f[-3] - .04, *f[-3:]]
    relief._zip((np.interp(a[0], marks, to), *a[1:]), b, MEAN*.62, 'walk', 'HeroStone')
    relief.lid(top, z + TOP, MEAN*.66, 'HeroStone', who='wall top')
    f = ramparts.grip(np.concatenate([zs, zh[1:]]), np.concatenate([LOW_GRIP, HIGH_GRIP]), x0 if grips[0] else None, x1 if grips[1] else None)
    def bend(P):
        P = f(P); q = sag3(P, x0, x1, seed)*swell; P[:, 1] += q*step(TOP + z - P[:, 2], 0, 2.5); P[:, 2] += .022*2*(noise2(P[:, 0], P[:, 2], 2.3, 5 + seed) - .5)*np.clip(np.minimum(P[:, 0] - x0, x1 - P[:, 0])/1.2, 0, 1)*step(TOP + z - P[:, 2], .02, .6)*step(P[:, 2] - z, -2.6, -2.); return P
    mark.move(bend)
    slabs(x0, x1, z + LEDGE, seed, bay)
    teeth([x for x in xs if not bay or abs(x - bay[0]) > bay[1] + .42], .012, .012 + .70, z + TOP, seed)
BAY_LOOPS = ((-75., .72, 5, 9), (-28., .34, 6, 8), (-152., .34, 6, 8))          # openings of a tower: degrees, width, from and to which course
def sag3(P, x0, x1, salt): w = np.clip(np.minimum(P[:, 0] - x0, x1 - P[:, 0])/1.5, 0, 1); return w*2*(noise2(P[:, 0], P[:, 2], 3.1, 71 + salt) - .5)
def even(p, n):
    """The same line with n points at even steps, corners kept as well as they can be."""
    p = np.asarray(p); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); t = np.linspace(0, s[-1], n) if n != len(p) else s; return np.stack([np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])], 1)
def slabs(x0, x1, z, seed, bay=None, y0=THICK - .04, y1=LOWER + .055):
    """The pale slabs on the walk."""
    rng = np.random.default_rng(seed + 500); spans = [(x0, x1)]
    for a, b in spans:
        c = np.linspace(a, b, max(2, round((b - a)/.78)) + 1); c[1:-1] += rng.uniform(-.09, .09, len(c) - 2); n = len(c) - 1
        m.boxes(np.stack([(c[:-1] + c[1:])/2, np.full(n, -(y0 + y1)/2), z + .035 + rng.normal(0, .003, n)], 1), np.stack([np.diff(c) - .006, np.full(n, y1 - y0), np.full(n, .09)], 1), 'HeroDressed', mix(rng, n, NEW, .05)*1.02, .012)


# --- the top of a tower ---------------------------------------------------------------------------------------------------------------------------------------
def shell(cx, cy, R, r, back, grow=0.):
    """A tower open to the town: seen from above a horseshoe whose ends lie at y = back."""
    R = R + grow; return [np.concatenate([line((cx - R, back), (cx - R, cy), .2)[:-1], arc((cx, cy), R, 180, 360, 3.)[:-1], line((cx + R, cy), (cx + R, back), .2)]), line((cx + R, back), (cx + r, back), .3), np.concatenate([line((cx + r, back), (cx + r, cy), .2)[:-1], arc((cx, cy), r, 360, 180, 3.)[:-1], line((cx - r, cy), (cx - r, back), .2)]), line((cx - r, back), (cx - R, back), .3)]
def crown(cx, cy, R, r, back, z0, z1, seed, out=.18, holes=(), dark=.4, high=.80, drum=.95, foot=None):
    """From z0 (top of the wall) up: the plain drum to z1, a ring of stepped brackets with dark slots between, the wider rim, its teeth."""
    rng = np.random.default_rng(seed); path = relief.Path([(p, p) for p in shell(cx, cy, R, r, back)], lambda q: 0.*q); zs = np.round(ashlar.rows(z0, z1, .245, np.random.default_rng(seed), .05), 4); snap = lambda q: float(zs[np.argmin(abs(zs - q))]); H = []
    for deg, w, a, b in holes:
        u = [path.nearest(cx + q*cos(radians(deg)), cy + q*sin(radians(deg))) for q in (R, r)]; H += [(u[0] - w/2, u[0] + w/2, snap(a), snap(b), 0., (R - r)/2), (u[1] - w/2*r/R, u[1] + w/2*r/R, snap(a), snap(b), 0., (R - r)/2)]
    face, back_ = rough(rng, None, seed, z0 - 6, z1, dark), tidy(rng, None, PARAPET, .6)
    def look(c, x, y): choose(c, x, y, face, back_, c.run == 0)
    k = Since(); relief.lay(path, zs, lambda i, q, u: (.26, .56), look, H, seed, lambda q: (7, 6) if q < 9 else (6, 5), wave=.006, who='tower', mortar=MORTAR, plaster=PLASTER); ramparts.tunnel(k, MEAN*.5); a = relief.lay.top; relief.lid(a, z1, MEAN*.5, 'HeroStone', who='tower top'); relief.lid(relief.lay.foot, z0, MEAN*.4, 'HeroStone', up=False, who='tower foot')
    for deg, w, lo, hi in holes:
        if w > .5: tower_arch(cx, cy, R, r, deg, w, snap(lo), snap(hi), rng)
    # brackets: four courses, each standing out farther
    n = round((pi*R + 2*(back - cy))/.62); u0, u1 = path.ends[0], path.ends[1]; us = u0 + (u1 - u0)*(np.arange(n) + .5)/n; b = (u1 - u0)/n; m.warp = relief.bend(path)
    try:
        for i in range(4):
            lo, hi = z1 + high*i/4 - (.02 if i == 0 else 0), z1 + high*(i + 1)/4; d = out*(i + 1.2)/4.2 + .012
            for u in us:
                w = b - (.20 if i < 3 else .17) - .006*(i % 2); cut = w*rng.uniform(.38, .62)
                for x0, x1 in ((u - w/2, u - w/2 + cut), (u - w/2 + cut, u + w/2)): m.boxes([((x0 + x1)/2, (d - .16)/2, (lo + hi)/2)], (x1 - x0 - .008, d + .16, hi - lo - .002), 'HeroStone' if rng.random() < .6 else 'HeroDressed', mix(rng, 1, PARAPET, .07)[0]*.96, .012)
    finally: m.warp = None
    inner = relief.Path([(p, p) for p in shell(cx, cy, R, r + .03, back - .03, -.10)], lambda q: 0.*q); relief.lay(inner, [z1 - .03, z1 + high*.5, z1 + high + .04], lambda i, q, u: (.3, .6), lambda c, x, y: (c.tone.__setitem__(slice(None), MEAN*np.where(c.run == 0, .30, .95)[:, None]), c.joint.__setitem__(slice(None), .008)), (), seed + 3, lambda q: (4, 4), wave=0., who='slots', mortar=MORTAR*.4)
    # the rim
    rim = relief.Path([(p, p) for p in shell(cx, cy, R, r, back, out)], lambda q: 0.*q); zr = np.round(ashlar.rows(z1 + high, z1 + high + drum, .235, np.random.default_rng(seed + 4), .05), 4); relief.lay(rim, zr, lambda i, q, u: (.28, .52), tidy(rng, None, PARAPET, .5), (), seed + 4, lambda q: (6, 5), wave=.004, who='rim', mortar=MORTAR, plaster=PLASTER)
    relief.lid(relief.lay.top, zr[-1], MEAN*.66, 'HeroStone', who='rim top'); relief.lid(relief.lay.foot, zr[0], MEAN*.35, 'HeroStone', up=False, who='rim foot')
    # teeth stand round it
    k = max(3, round((rim.ends[1] - rim.ends[0])/1.17)); length = rim.ends[1] - rim.ends[0]
    def turned(at):
        def f(P): p, n_ = rim.at(np.clip(at + P[:, 0], 0, length - 1e-4), 0*P[:, 0], np.zeros(len(P), int)); return np.concatenate([p - n_*P[:, 1:2], P[:, 2:]], 1)
        return f
    for i in range(k): teeth([0.], .012, .012 + .62, zr[-1], seed*10 + i, w=.88, h=.86, turn=turned(length*(i + .5)/k), size=(5, 5))
    return zr[-1]
def tower_arch(cx, cy, R, r, deg, w, z0, z1, rng):
    """The rounded head of a tower's opening, set into the square hole, through the whole wall."""
    a = radians(deg); o, t = np.array([cos(a), sin(a)]), np.array([-sin(a), cos(a)]); half = w/2 - .06; A = ashlar.Arch(0., half, z1 - half*1.0 - .05, half*1.0, 0.); mid = lambda x, q: np.array([cx, cy]) + np.multiply.outer(np.sqrt(np.maximum(q*q - x*x, 0)), o) + np.multiply.outer(x, t)
    for q, way in ((R, 1), (r, -1)):
        S = lambda u, v, d, q=q, way=way: np.concatenate([mid(u, q + way*d), np.asarray(v)[..., None]], -1); cells = ashlar.round_arch(A, w/2 + .07, [z0 - .04, (z0 + A.spring)/2, A.spring, A.spring + half*.30, A.spring + half*.60, A.spring + half*.86, z1 + .06], (6, 6), rng, (.5, .9), ring=0.); ashlar.stones(S, cells, mix(rng, len(cells), PARAPET, .06)*.92, d=.027, deep=.08, gap=.0015, lump=.003, worn=.006, chip=.001, rng=rng, who='opening'); ashlar.sheet(S, ashlar.behind(A, w/2 + .065, z0 - .035, z1 + .055, cols=6), MORTAR, d=-.020)
    L = A.line(z0, 40); s = ashlar.soffit(L, 0.); S = lambda u, v, d: (lambda p: np.concatenate([mid(p[..., 0], R + .002 - p[..., 1]), p[..., 2:]], -1))(s(u, v, d)); us = np.linspace(0, s.length, 9); vs = np.linspace(.012, R - r - .010, 3)
    cells = [ashlar.cell(us[i], us[i + 1], vs[j], vs[j + 1], (4, 4)) for i in range(8) for j in range(2)]; ashlar.stones(S, cells, mix(rng, len(cells), PARAPET, .06)*.8, d=.006, deep=.036, gap=.0015, lump=.003, worn=.004, chip=.001, rng=rng, who='opening'); ashlar.sheet(S, [ashlar.cell(0, s.length, 0, R - r, (2, 40))], MORTAR*.7, d=-.018)


# --- the pieces ------------------------------------------------------------------------------------------------------------------------------------------------------
def piece(name):
    ENDS[0] = 5.; k = 'ABC'.index(name); straight(seed=(31, 32, 36)[k], dark=(.55, .75, .35)[k], clean=(None, lambda x, y, z: .55*step(z, 2.6, 2.2)*step(noise2(x + y, z, 2.6, 91), .35, .5), lambda x, y, z: .6*step(noise2(x + y, z, 3.4, 92), .52, .62))[k], swell=(.05, .06, .045)[k])
    m.hull_prism([(-5, -.10), (5, -.10), (5, LOWER), (-5, LOWER)], FOOT, LEDGE); m.hull_prism([(-5, 0), (5, 0), (5, THICK), (-5, THICK)], LEDGE - .02, TOP + .3)
RADIUS, HOLLOW = 2.5, 1.5
def tower():
    ENDS[0] = 5.; straight(seed=41, dark=.5, bay=(0., RADIUS, HOLLOW), loops=[-5 + LOOP + PITCH*i for i in (0, 1, 7, 8)]); crown(0., 0., RADIUS, HOLLOW, THICK, TOP, 9.62, 43)
    m.hull_prism([(-5, -.10), (5, -.10), (5, LOWER), (-5, LOWER)], FOOT, LEDGE); m.hull_prism(arc((0, 0), RADIUS + .1, 180, 360, 20.), FOOT, LEDGE + .01)
    for a, b in ((-5, -HOLLOW), (HOLLOW, 5)): m.hull_prism([(a, 0), (b, 0), (b, THICK), (a, THICK)], LEDGE - .02, TOP + .3)
    m.hull_prism([(-RADIUS, 0), *arc((0, 0), RADIUS + .1, 180, 360, 20.)[1:-1], (RADIUS, 0)], LEDGE - .02, 11.8)
