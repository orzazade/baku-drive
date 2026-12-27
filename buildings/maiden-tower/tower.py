"""The Maiden Tower (Qiz Qalasi), stone by stone. x runs along the spur, y to the back (north-east), z up, zero on the ground at the door.
Sizes: README.md, "How the sizes were found"."""
import numpy as np
from math import sin, cos, pi, radians, degrees, atan2, hypot
import mason as m, relief, around
from mason import lin
from relief import noise2, arc, line

FOOT = -3.                                      # everything goes on this far below the ground at the door
BARE = -2.                                      # stones with relief go down to here; the game's ground lies at -1.3 at the lowest
SEA = -6.                                       # the spur and the old walls stand lower down the slope
ROUND, SPUR, LEDGE, RIBS = 28., 26.4, 15.38, 12.30          # top of the tower, of the spur, of the spur's square foot; where the ribs start
def radius(z): return np.interp(z, [-3, 0, .6, 2.2, 12, 26.4], [8.42, 8.27, 8.05, 7.82, 7.66, 7.52])
def lean(z): return (8.42 - radius(z))/(8.42 - 7.52)


# --- outlines ------------------------------------------------------------------------------------------------------------------------------------
def curve(a, b, c, near=2.2, n=9):
    """From a to c past b, rounded at b."""
    a, b, c = [np.array(p, float) for p in (a, b, c)]; p, q = b + (a - b)/np.linalg.norm(a - b)*near, b + (c - b)/np.linalg.norm(c - b)*near; t = np.linspace(0, 1, n)[:, None]
    return np.concatenate([line(a, p)[:-1], p*(1 - t)**2 + 2*b*t*(1 - t) + q*t**2, line(q, c)[1:]])
def touch(R, c, r):
    """Direction (radians) of the straight wall that touches the tower and a circle r about c, on the side of +y."""
    return atan2(c[1], c[0]) + np.arccos((R - r)/hypot(*c))
def same(p, n):
    """The same line with n points at even steps."""
    p = np.asarray(p); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); t = np.linspace(0, s[-1], n); return np.stack([np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])], 1)

FRONT = -.55                                    # the spur's front leaves the tower here
def lower(R, k):       # square foot of the spur. k: 0 at the ground, 1 at the top
    a = np.arcsin(FRONT/R); A, B = np.array([20.10 - .25*k, -2.15 + .15*k]), np.array([21.60 - .45*k, 2.00 - .05*k]); f = touch(R, B, 0.)
    return [same(curve((R*cos(a), FRONT), (15.0, FRONT - .05), A), 60), same([A, B], 12), np.concatenate([same([B, (R*cos(f), R*sin(f))], 60)[:-1], arc((0, 0), R, degrees(f), 360 + degrees(a), 2.)])]
def upper(R, k):       # the spur ends round
    a = np.arcsin(FRONT/R); E, r = np.array([18.70 - .15*k, .40]), 1.96 - .12*k; f = touch(R, E, r); g = radians(-104.); P = E + r*np.array([cos(g), sin(g)]); t = np.array([-sin(g), cos(g)])
    q = P - t*((P[1] - FRONT)/t[1]) if abs(t[1]) > .05 else np.array([14., FRONT]); q = np.array([max(13.2, min(q[0], 15.)), FRONT])
    return [np.concatenate([same(curve((R*cos(a), FRONT), q, P), 60)[:-1], same(arc(E, r, -104, degrees(f), 3.), 50)[:-1], same([E + r*np.array([cos(f), sin(f)]), (R*cos(f), R*sin(f))], 60)[:-1], arc((0, 0), R, degrees(f), 360 + degrees(a), 2.)])]
def fit(f):            # foot and top with as many points
    out = []
    for lo, hi in zip(f(8.42, 0.), f(7.52, 1.)): n = max(len(lo), len(hi)); out.append((lo, hi) if len(lo) == len(hi) else (same(lo, n), same(hi, n)))
    return out
LOW, HIGH = relief.Path(fit(lower), lean), relief.Path(fit(upper), lean)
def spot(path, deg, z): r = radius(z); return path.nearest(r*cos(radians(deg)), r*sin(radians(deg)), z)


# --- courses -------------------------------------------------------------------------------------------------------------------------------------
def rows(a, b, h, seed, even=.10):
    n = max(1, round((b - a)/h)); w = np.clip(np.random.default_rng(seed).normal(1, even, n), .75, 1.3); return a + (b - a)*np.concatenate([[0], np.cumsum(w)/w.sum()])
def pairs(a, n, up=.27, back=.17): return a + np.concatenate([[0], np.cumsum([up, back]*n)])
Z = np.unique(np.round(np.concatenate([rows(SEA, 0, .37, 1), rows(0, 3.1, .315, 2, .17), rows(3.1, RIBS, .255, 3, .14), pairs(RIBS, 29), rows(RIBS + 29*.44, SPUR, .21, 4, .05)]), 4))
UP = {i: 1 if (round((z - RIBS)/.44, 3) % 1) < .3 else 2 for i, z in enumerate(Z) if RIBS - .01 <= z < RIBS + 28.99*.44}          # 1 stands out, 2 lies back
SPLIT = int(np.argmin(abs(Z - LEDGE))); LEDGE = float(Z[SPLIT])
def snap(z): return float(Z[np.argmin(abs(Z - z))])

# Openings: name -> (degrees round the tower, middle height, height, width, frame, depth)
SLITS = dict(w1=(-30., 25.85, .80, .30, 0., .7), w2=(-27.5, 23.45, 1.30, .32, 0., .7), w3=(-21., 21.5, .66, .26, 0., .7), w4=(-17., 18.7, .66, .26, 0., .7), l1=(-55.5, 16.85, .66, .26, .34, .7), l2=(-55.7, 14.2, 1.30, .30, .40, .7), l3=(-55.8, 11.9, .85, .24, 0., .7), l4=(-55.6, 9.45, 1.35, .24, .40, .7))
WINDOW, DOOR, PLAQUE = (-13.2, 14.30, 1.72, .80), (-158.8, 2.75, 4.95, 1.30), (-133., 14.74, 1.32, 1.02)
RING = .30                                      # how wide the arch stones are
def holes(path):
    out = []
    for a, z, h, w, frame, deep in SLITS.values(): u = spot(path, a, z); out.append((u - w/2, u + w/2, snap(z - h/2), snap(z + h/2), frame, deep))
    a, z, h, w = WINDOW; u = spot(path, a, z); out.append((u - w/2 - .24, u + w/2 + .24, snap(z - h/2), snap(z + h/2 + .24), 0., .62))
    a, z0, z1, w = DOOR; u = spot(path, a, 4.); out.append((u - w/2 - RING, u + w/2 + RING, snap(z0), snap(z1 + RING), 0., 1.25))
    a, z, h, w = PLAQUE; u = spot(path, a, z); out.append((u - w/2, u + w/2, snap(z - h/2), snap(z + h/2), 0., .03)); return out


# --- shades of stone ---------------------------------------------------------------------------------------------------------------------------------
TAN, GREY, DARK, PALE, OCHRE, SAND = [lin(c) for c in ('7c6c5b', '746859', '53493f', '96866f', '86694a', '85755f')]
LIGHT = 1.0
def mix(rng, n, shares, even=.06):
    """A shade for each stone. shares: (n, 6) weights of the six above."""
    p = np.asarray(shares, float); p = np.broadcast_to(p, (n, 6)); c = np.cumsum(p, 1)/p.sum(1)[:, None]; k = (rng.random(n)[:, None] > c).sum(1).clip(0, 5); T = np.array([TAN, GREY, DARK, PALE, OCHRE, SAND])
    a = T[k]*.27 + (T[0]*.6 + T[1]*.4)*.73; return a*(1 + rng.normal(0, even, n).clip(-.2, .2))[:, None]*LIGHT
step = lambda x, a, b: np.clip((x - a)/(b - a), 0, 1)
MORTAR = lin('6a5e50')*.55; PLASTER = lin('82735e')
m.TRIM, m.MORTAR, m.TONES = TAN*1.04, MORTAR, np.array([TAN, SAND, GREY, PALE, TAN*.9])          # the kit's own mouldings in this stone

def old(c, u, z, rng, worn=1.):
    """Common to all old walls: every stone a little different, some eaten, some lost."""
    n = c.n; field = noise2(u, z, 3.1, 31)*.6 + noise2(u, z, .9, 32)*.4; w = np.clip(.35 + 1.3*(field - .5) + rng.normal(0, .28, n), 0, 1)*worn
    c.d[:] = rng.normal(0, .007, n); c.lump[:] = .0008 + .0042*w; c.round[:] = .0008 + .0035*w; c.ragged[:] = .0015 + .008*w; c.joint[:] = .012 + .036*w*rng.random(n)          # cut flat, sharp edges; age shows in the joints and in single eaten stones
    belt_ = step(z, 6.5, 8.) * (1 - step(z, 11., 12.2)); eaten = rng.random(n) < (.10 + .12*belt_)*worn*(.4 + 1.6*w); c.hollow[eaten] = rng.uniform(.03, .10, eaten.sum()); c.d[eaten] -= .012
    slip = rng.random(n) < .05*belt_*worn*(field > .42); c.d[slip] += rng.uniform(-.06, .035, slip.sum()); c.joint[slip] += .015          # stones that have slipped, most of them 7 to 12 m up
    lost = rng.random(n) < (.0035 + .012*belt_)*worn*(field > .5)*2; c.d[lost] -= rng.uniform(.10, .24, lost.sum()); c.lump[lost] = .02; return w, lost

PATCHES = ((-119, 11.3, 3.0, .75), (-131, 9.7, 2.6, 1.0), (-144, 10.2, 1.4, .6), (-160, 6.6, 1.7, .8), (-55, 9.6, 1.0, 2.6), (-55.5, 13.0, .7, 2.2), (-70, 8.2, 1.4, .8), (-95, 7.6, 1.2, .5), (-172, 9.5, 2.2, .9))
PANEL = (-113., -99., 4.3, 6.1)                  # an old doorway, walled up: a smooth field under a ledge
def skin(rng, path, square):
    """The look of the stones of tower and spur. square: this is the part with the square foot of the spur."""
    side = lambda u, x, y: (np.hypot(x, y) < radius(12.) + .75) & (u > path.nearest(3., 7.6))
    H = holes(path)
    def coat(x, y, z, u):
        """Where old mortar was smeared over the stones."""
        deg = np.degrees(np.arctan2(y, x)); tower = side(u, x, y); f = noise2(u, z, 2.1, 51)*.65 + noise2(u, z, .7, 52)*.35; much = np.where(tower & (z < 12.2), step(f, .62, .80)*step(z, 5, 9)*.45, 0)
        for d0, z0, a, b in PATCHES: r = np.sqrt(((deg - d0)*.134/a)**2 + ((z - z0)/b)**2); much = np.where(tower, np.maximum(much, np.clip(.25 + .9*(1 - r) + 1.1*(noise2(u, z, .45, 53) - .5), 0, .8)), much)
        much = np.where(tower & (deg > PANEL[0]) & (deg < PANEL[1]) & (z > PANEL[2]) & (z < PANEL[3]), 1., much)
        if not square: return much
        end = (u > path.ends[1]) & (u < path.ends[2]); front = ~tower & (y < 1.2) & ~end
        much = np.where(front & (z > 9.6), step(f, .28, .52)*.9, much); much = np.where(front & (z > 4) & (z <= 9.6), step(f, .54, .72)*.8, much); return np.where(end & (z > 6), step(f, .55, .75)*.62, much)
    def look(c, x, y):
        n, u, z = c.n, c.u, (c.z0 + c.z1)/2; deg = np.degrees(np.arctan2(y, x)); tower = side(u, x, y); w, lost = old(c, u, np.full(n, z), rng); end = (c.run == 1) if square else np.zeros(n, bool); front = ~tower & (y < 1.2) & ~end; back = ~tower & ~front & ~end
        c.mat[:] = 'HeroStone'; high = step(z, 11, 25); base = np.tile([.52, .16, .01, .07, .04, .20], (n, 1)).astype(float)
        base[tower, 2] += .12*high; base[tower, 1] += .20*high; base[~tower & (z > LEDGE), 2] += .12; base[~tower, 5] += .14; base[~tower, 4] += .05
        kind = UP.get(c.k, 0); low = np.where(tower, np.where((deg > -29) & (deg < 5), 15.8, RIBS), np.where(back, RIBS, LEDGE)); rib = (z > low) & (kind > 0) & ~end
        if square: rib &= ~(front & ~tower)
        if kind == 1:
            q = rib; c.d[q] = .092 + rng.normal(0, .011, q.sum()) - .05*(rng.random(q.sum()) < .06); c.joint[q] = c.joint[q]*.45 + .002; c.round[q] = .001; c.lump[q] *= .6; c.ragged[q] *= .5; c.slant[q] = rng.uniform(-.012, .010, q.sum()); base[q, 2] += .02
            broken = q & (rng.random(n) < .04 + .16*step(noise2(u, np.full(n, z), 1.7, 57), .6, .8)); c.d[broken] -= rng.uniform(.03, .15, broken.sum()); c.hollow[broken] = .06; c.ragged[broken] = .012
        if kind == 2: q = rib; c.d[q] = -.075 + rng.normal(0, .012, q.sum()); c.ragged[q] += .006; base[q, 1] += .2; c.smear[q] = step(noise2(u, np.full(n, z), 1.6, 55), .45, .75)[q]*.7
        t = mix(rng, n, base); t *= np.where(rib, .91, np.where(tower, 1.0, np.where(end, 1.06, 1.0)))[:, None]          
        # courses under the top: thin and even, laid again in our time
        new = np.full(n, z > RIBS + 29*.44); c.d[new] = rng.normal(0, .005, n)[new]; c.lump[new] = .004; c.joint[new] = .015; t[new] = mix(rng, n, [.3, .1, 0, .15, .30, .3])[new]*np.array([1.02, .95, .84])
        # low on the front of the spur the outer skin has fallen off: older, darker, rougher stones lie a hand deeper under a ragged edge
        fell = front & (z < 8.4 + 1.6*(noise2(u, 0*u, 2.2, 58) - .5)) & (x < 18.3 + .8*(noise2(np.full(n, z), 0*u, 1.1, 59) - .5)) & (x > 9.6) & (z > -1.5) if square else np.zeros(n, bool); c.d[fell] -= .085 + .03*rng.random(fell.sum()); c.lump[fell] += .012; c.round[fell] += .006; c.ragged[fell] += .010; c.joint[fell] += .02; t[fell] *= .84; c.d[fell & (rng.random(n) < .12)] += .06
        # dressed stones of the last repairs: a belt over the door, the edges of the spur's foot
        field = noise2(u, np.full(n, z), 2.6, 41); belt = tower & (z > 5.6) & (z < 7.6) & (deg < -100) & (deg > -150) & (field > .30); near = np.minimum(u - path.ends[c.run], path.ends[c.run + 1] - u)
        quoin = square & ~tower & (z > .8) & ((end & (near < 1.0) & (y < 0)) | (front & (near < .9) & (x > 17))) if square else np.zeros(n, bool); some = rng.random(n) < np.where(z < 4, .22, .08)
        mend = tower & (kind > 0) & ((np.hypot((deg + 33)*.134/1.15, (z - 18.3)/1.35) < .92 + .16*rng.random(n)) | (np.hypot((deg + 40)*.134/2.3, (z - 15.1)/.42) < .92 + .16*rng.random(n)))          # two spots of pale new stone, laid level with the wall
        neat = (mend | belt | quoin | (some & (kind == 0))) & ~lost & ~fell; c.mat[neat] = 'HeroDressed'; c.lump[neat] = .0035; c.round[neat] = .006; c.joint[neat] = .014; c.ragged[neat] = .004; c.hollow[neat] = 0; c.d[neat] = rng.normal(0, .004, neat.sum())
        t[neat] = mix(rng, n, [.30, .16, 0, .22, .04, .40], .06)[neat]*np.where(mend, 1.12, np.where(tower, .86, .95))[neat][:, None]
        ledge = tower & (deg > PANEL[0]) & (deg < PANEL[1]) & (abs(z - PANEL[3] - .14) < .14); c.coat = coat; c.bare[:] = fell | mend | lost | ledge | (kind > 0) & rib
        for h in H:             # upright slabs on both sides of the slits
            q = (h[4] > 0) & (((abs(c.u1 - h[0]) < .01) | (abs(c.u0 - h[1]) < .01))) & (z > h[2]) & (z < h[3]); c.d[q] = .03; c.mat[q] = 'HeroDressed'; t[q] = PALE*.92; c.lump[q] = .004; c.hollow[q] = 0; c.joint[q] = .006; c.bare[q] = True
        # a row of holes where beams were, half way up
        beam = tower & (abs(z - 9.3) < .16) & (deg > -112) & (deg < -78) & (rng.random(n) < .45); c.d[beam] -= .22; c.bare[beam] = True; c.d[ledge] = .10; c.hollow[ledge] = 0
        c.tone[:] = t; c.plain[:] = hidden(x, y, z) | (z < BARE); c.d[c.plain] = 0.
    return look


# --- the old walls behind the spur ---------------------------------------------------------------------------------------------------------------------
WALLS = {'long': 9.9, 'middle': 7.35, 'end': 8.9, 'north': 5.95}          # height of the top
def bastion(c, r, axis, long):
    """Straight sides and a round end; `axis` in degrees points outwards."""
    a = radians(axis); t = np.array([cos(a), sin(a)]); s = np.array([sin(a), -cos(a)])*r; c = np.array(c, float); back = c - t*long; return [line(back + s, c + s)[:-1], arc(c, r, axis - 90, axis + 90, 4.)[:-1], line(c - s, back - s)], [back - s, back + s]
def outline(name, k):
    """k: 0 at the ground, 1 at the top. Runs from corner to corner."""
    s = .22*(1 - k)
    if name == 'long': p = [(21.0, 1.2), (21.45 + s, 4.45 + s), (1.2 - s, 10.42 + s), (.6 - s, 6.6)]; return [line(p[0], p[1]), line(p[1], p[2]), line(p[2], p[3]), line(p[3], p[0], 2.)]
    if name == 'north': p = [(2.0, 6.5), (2.0, 10.05 + s), (-8.2, 10.9), (-3.4, 8.9), (-2.8, 6.4)]; e = arc(p[2], 2.5 + s, 68., 254., 4.); return [line(p[0], p[1], 2.), np.concatenate([line(p[1], e[0])[:-1], e]), line(e[-1], p[3]), line(p[3], p[4]), line(p[4], p[0], 2.)]          # with the third bastion, the round end of this wall
    if name == 'middle': run, back = bastion((15.15, 9.15), 2.15 + s, 56., 5.2); return [np.concatenate(run), line(*back)]
    A, C = np.array([29.75 + s, 1.05 - s]), np.array([27.45, 3.85]); r = 2.30 + s; e = arc(C, r, 0, 100., 4.); f = arc((A[0] - .9, A[1] + .9), .9, -92, 0, 9.)
    return [np.concatenate([line((20.6, 1.75 - s), f[0])[:-1], f, line(f[-1], e[0])[1:-1], e, line(e[-1], (25.0, 4.75 + s))[1:]]), line((25.0, 4.75 + s), (20.9, 4.4 + s)), line((20.9, 4.4 + s), (20.6, 1.75 - s))]
def inside(name, x, y, z, by=.25):
    """Well inside one of the old walls?"""
    if name not in inside.p: inside.p[name] = np.concatenate([r[:-1] for r in outline(name, 1.)])
    p = inside.p[name]; q = np.roll(p, -1, 0); x, y = np.asarray(x)[:, None], np.asarray(y)[:, None]; a = (p[:, 1] > y) != (q[:, 1] > y); t = np.where(a, (y - p[:, 1])/np.where(q[:, 1] == p[:, 1], 1, q[:, 1] - p[:, 1]), 0); odd = (a & (x < p[:, 0] + t*(q[:, 0] - p[:, 0]))).sum(1) % 2 == 1
    d = q - p; s = np.clip(((x - p[:, 0])*d[:, 0] + (y - p[:, 1])*d[:, 1])/np.maximum((d**2).sum(1), 1e-9), 0, 1); far = np.hypot(x - p[:, 0] - s*d[:, 0], y - p[:, 1] - s*d[:, 1]).min(1); return odd & (far > by) & (z < WALLS[name] - .35)
inside.p = {}
def hidden(x, y, z): return inside('long', x, y, z, .3) | inside('end', x, y, z, .3)

def wall_skin(rng, name):
    def look(c, x, y):
        n, z = c.n, (c.z0 + c.z1)/2; u = c.u + {'long': 0, 'middle': 100, 'end': 200, 'north': 300}[name]; w, lost = old(c, u, np.full(n, z), rng, .75); wet = step(noise2(u, np.full(n, z), 4., 61), .45, .7)*(name != 'end')
        base = np.tile([.34, .14, .02, .10, .10, .34], (n, 1)).astype(float); base[:, 2] += .20*wet*step(z, 6, 1); base[:, 1] += .2*wet; base[:, 4] += .10*step(z, 5, 8)
        t = mix(rng, n, base)*(1.10 if name == 'end' else 1.)*(1 - (.34 if name in ('middle', 'long', 'north') else .16)*wet)[:, None]; neat = (rng.random(n) < (.45 if name == 'end' else .18)) & ~lost; c.mat[neat] = 'HeroDressed'; c.lump[neat] = .004; c.hollow[neat] = 0; c.joint[neat] = .016; c.round[neat] = .009
        c.bare[:] = lost
        if name in ('end', 'middle'): c.coat = lambda x, y, z, v: step(noise2(v, z, 1.9, 62)*.7 + noise2(v, z, .6, 63)*.3, .64, .78)*.75
        others = np.zeros(n, bool)
        for o in WALLS:
            if o != name: others |= inside(o, x, y, z, .3)
        r = np.hypot(x, y); others |= (r < radius(z) - .5) | ((y < 8.0 - .3036*(x - .94)) & (y > .1) & (x < 20.6) & (x > 0) & (name in ('long', 'north'))); c.tone[:] = t; c.plain[:] = others | (z < BARE); c.d[c.plain] = 0.
    return look


# --- parts ------------------------------------------------------------------------------------------------------------------------------------------------
fine = lambda z: (5, 4) if z < -2.6 else (5, 4) if z > 6 else (6, 5) if z > 4.2 else (8, 6) if -1.2 < z < 3.2 else (7, 5)
def size(z):
    k = int(np.clip(np.searchsorted(Z, z) - 1, 0, len(Z) - 2)); return fine(z) if z < 4.2 else (5, 4) if z > RIBS + 29*.44 else (5, 4) if z > 6 else (6, 5)
def length(i, z, u):
    if z > RIBS + 29*.44: return .32, .62
    if z > RIBS: return .22, .46
    return (.26, .64) if z > 4 else (.30, .74)

def tower_and_spur():
    rng = np.random.default_rng(8); look = skin(rng, LOW, True)
    relief.lay(LOW, Z[:SPLIT + 1], length, look, holes(LOW), 11, size, who='tower low', mortar=MORTAR, plaster=PLASTER); a = relief.lay.top
    look = skin(rng, HIGH, False); shift = lambda c, x, y: (setattr(c, 'k', c.k + SPLIT), look(c, x, y))
    relief.lay(HIGH, Z[SPLIT:], length, shift, holes(HIGH), 12, size, who='tower high', mortar=MORTAR, plaster=PLASTER, under=-.075); b, top = relief.lay.foot, relief.lay.top
    # the ledge: marks that lie over each other on both outlines (front, end, back, round the tower)
    e = LOW.ends; marks = [0, HIGH.nearest(18.2, -1.62, LEDGE), HIGH.nearest(19.4, 2.3, LEDGE), HIGH.nearest(2.4, 7.4, LEDGE), HIGH.length]
    relief._zip((np.interp(a[0], [0, e[1], e[2], LOW.nearest(2.4, 7.4, LEDGE), LOW.length], marks), *a[1:]), b, MORTAR*1.5, 'ledge', 'HeroStone')
    relief.lid(top, SPUR, PALE*.95, 'HeroPave', who='spur top')
    u0, u1 = HIGH.nearest(7.45, FRONT, SPUR), HIGH.nearest(3.2, 7.1, SPUR); relief.sweep(HIGH, 0., u1 + 1.5, [(-.03, SPUR - .02), (.04, SPUR - .02), (.04, SPUR + .04), (-.30, SPUR + .04), (-.30, SPUR - .03)], LEAD, 'HeroIron', SPUR, 'lead edge')

LEAD, IRON, STEEL = lin('5d6062'), (.018, .018, .019), lin('9a9ea0')
def circle(r0, r1=None): r1 = r1 or r0; return relief.Path([(arc((0, 0), r0, 0, 360, 2.), arc((0, 0), r1, 0, 360, 2.))], lambda z: np.clip((z - SPUR)/(ROUND - SPUR), 0, 1))
def crown():
    """Above the spur: a roll of round stones, four thin courses, a second roll, and the terrace inside."""
    path = circle(7.52, 7.48); rng = np.random.default_rng(21)
    def look(c, x, y):
        n = c.n; w, lost = old(c, c.u, c.z, rng, .3); roll = c.k in (0, 5); c.d[:] = rng.normal(0, .005, n); c.hollow[:] = 0
        if roll: c.bulge[:] = .17 + rng.normal(0, .006, n); c.round[:] = .010; c.joint[:] = .02
        c.tone[:] = mix(rng, n, [.42, .22, .10 if c.k == 0 else 0, .12, .03, .22] if roll else [.3, .1, 0, .2, .10, .4]); c.mat[:] = np.where(rng.random(n) < .4, 'HeroDressed', 'HeroStone')
    zs = [SPUR - .06, SPUR + .26, SPUR + .52, SPUR + .78, SPUR + 1.03, SPUR + 1.28, ROUND - .03]
    relief.lay(path, zs, lambda i, z, u: (.24, .36) if z < SPUR + .26 or z > SPUR + 1.28 else (.34, .66), look, (), 22, lambda z: (5, 8) if z < SPUR + .26 or z > SPUR + 1.28 else (6, 5), wave=.004, who='crown', mortar=MORTAR, plaster=PLASTER)
    floor = 26.95; t = PALE*.98
    m.turned(0, 0, [(6.99, ROUND - .10), (7.60, ROUND - .10), (7.63, ROUND - .07), (7.63, ROUND - .015), (7.60, ROUND), (6.95, ROUND), (6.93, ROUND - .03), (6.93, floor)], 120, flat_sides=False, mat='HeroPave', tone=t)
    paving(6.95, floor)
    # what stands on the terrace: a stone disc in the middle, the sloping glass roof of the stairs, the rail
    m.turned(.0, .0, [(.95, floor - .02), (.95, floor + .10), (.78, floor + .12), (.78, floor + .55), (.88, floor + .58), (.88, floor + .70), (.0, floor + .74)], 40, flat_sides=False, mat='HeroPave', tone=PALE*1.05)
    a = radians(-38.); f = lambda s, w: (3.3*cos(a) + s*cos(a + 1.35) - w*sin(a + 1.35), -(3.3*sin(a) + s*sin(a + 1.35) + w*cos(a + 1.35)))      # a box with a sloping top
    lo, hi, L, W = .25, 1.15, 1.9, .75; c = [f(-L, -W), f(L, -W), f(L, W), f(-L, W)]; h = [lo, hi, hi, lo]; V = [(*p, floor - .02) for p in c] + [(*p, floor + q) for p, q in zip(c, h)]
    for i in range(4):
        j = (i + 1) % 4; n = np.array([c[j][1] - c[i][1], c[i][0] - c[j][0], 0]); mid = np.mean(c, 0); n = n if n[:2]@(np.array(c[i]) - mid) > 0 else -n; m.put('HeroPave', [V[i], V[j], V[j + 4], V[i + 4]], [n]*4, m.quads(1), [(0, 0), (1, 0), (1, .5), (0, .5)], PALE*.9)
    q = [np.array(v) for v in V[4:]]; g = np.cross(q[1] - q[0], q[3] - q[0]); g = g*np.sign(g[2]); m.put('HeroGlass', q, [g]*4, m.quads(1), [(0, 0)]*4, lin('5f7f8c')*.5)
    for i in range(48):
        a = 2*pi*i/48; m.turned(6.99*cos(a), 6.99*sin(a), [(.022, ROUND - .02), (.022, ROUND + .52)], 6, mat='HeroIron', tone=STEEL*.6)
    m.tube([(6.99*cos(2*pi*i/96), 6.99*sin(2*pi*i/96), ROUND + .54) for i in range(97)], .021, 6, 'HeroIron', STEEL*.8)
    for deg in (-150, -101, -47, -5, 40, 95, 160): a = radians(deg); r = 7.72; m.boxes([(r*cos(a), -r*sin(a), SPUR + .30)], (.62, .15, .14), 'HeroPave', TAN*.8, .02, turn=-a)

def paving(r, z):
    """Slabs cut to a round floor."""
    rng = np.random.default_rng(5); poly = [(r*cos(2*pi*i/72), r*sin(2*pi*i/72)) for i in range(72)]; V, N, F, U, C, k = [], [], [], [], [], 0; y = -r
    while y < r:
        h = rng.uniform(.5, .62); x = -r - rng.random()*.6
        while x < r:
            w = rng.uniform(.6, 1.1); p = [(x + .004, y + .004), (x + w - .004, y + .004), (x + w - .004, y + h - .004), (x + .004, y + h - .004)]
            for i in range(72):
                p = m.clip(p, poly[i], poly[(i + 1) % 72], True)
                if len(p) < 3: break
            if len(p) > 2 and m.area(p) > 1e-4: o = rng.random(2)*9; V += [(a, -b, z) for a, b in p]; F += [[k, k + t, k + t + 1] for t in range(1, len(p) - 1)]; U += [((a + o[0])/1.7, (b + o[1])/1.7) for a, b in p]; C += [PALE*.9*(1 + rng.normal(0, .06))]*len(p); k += len(p)
            x += w
        y += h
    m.put('HeroPave', V, [(0, 0, 1)]*len(V), F, U, C); m.turned(0, 0, [(r, z - .008), (0, z - .008)], 72, flat_sides=False, mat='HeroPave', tone=PALE*.35)

def old_walls():
    for i, (name, top) in enumerate(WALLS.items()):
        rng = np.random.default_rng(40 + i); lo, hi = outline(name, 0.), outline(name, 1.); path = relief.Path([(a, b) if len(a) == len(b) else (same(a, max(len(a), len(b))), same(b, max(len(a), len(b)))) for a, b in zip(lo, hi)], lambda z, t=top: np.clip(z/t, 0, 1))
        zs = np.concatenate([rows(SEA, 0, .37, 50 + i), rows(0, 3.2, .335, 53 + i)[1:], rows(3.2, top, .295, 56 + i)[1:]])
        relief.lay(path, zs, lambda k, z, u: (.34, .84) if z > 3 else (.38, .92), wall_skin(rng, name), (), 60 + i, lambda z: (6, 5) if z < 2.5 else (5, 4), who='old walls', mortar=MORTAR, plaster=PLASTER); relief.lid(relief.lay.top, top, PALE*.85, 'HeroPave', who='wall top')
        relief.sweep(path, around.START, path.length - around.START, [(-.03, top - .02), (.04, top - .02), (.04, top + .035), (-.25, top + .035), (-.25, top - .03)], LEAD, 'HeroIron', top, 'lead edge', closed=True)

def door():
    a, z0, z1, w = DOOR; z0, z1 = snap(z0), snap(z1 + RING) - RING; u = spot(LOW, a, 4.); r = w/2; m.warp = relief.bend(LOW); m.rng = np.random.default_rng(71)
    try:
        arch = m.arch(u, r, z0, z1 - r, 22); arch_stones(u, r, z0, z1, snap(DOOR[2] + RING), .95, u - r - RING, u + r + RING)
        k = r - .20; inner = m.arch(u, k, z0, z1 - .30 - k, 16); m.around(inner, [(0, -.12), (0, 0), (.24, 0)], -.80, 'HeroStone', skip_foot=True)          # the inner wall with the frame of the door
        wall_round(u, r + .02, z0, z1 + .02, -.82, inner, TAN*.62)
        wood = lin('9a5a26'); leaf(u, k, z0, z1 - .30, -.90, wood); m.box(u - r, u + r, -1.0, .10, z0 - .16, z0 + .02, mat='HeroPave', tone=GREY*.9)
    finally: m.warp = None

def block(p, d, tone, deep=.045):
    """A flat stone with its sides, laid in mortar."""
    p = np.array(p); q = np.roll(p, -1, 0); t = q - p; n = np.stack([t[:, 1], 0*t[:, 0], -t[:, 0]], 1); m.flat(p, d, 'HeroDressed', tone); at = lambda a, y: np.stack([a[:, 0], np.full(len(a), y), a[:, 1]], 1)
    m.put('HeroDressed', np.stack([at(p, d), at(p, -deep), at(q, -deep), at(q, d)], 1).reshape(-1, 3), np.repeat(n/np.linalg.norm(n, axis=1)[:, None], 4, 0), m.quads(len(p))[:, ::-1], np.repeat(p, 4, 0)/1.7, tone*.75)

def arch_stones(u, r, z0, z1, top, deep, left, right):
    """An arch with its own wedge stones, the upright stones under it, and what fills the square round it."""
    spring = z1 - r; rng = np.random.default_rng(int(r*100)); hole = m.arch(u, r, z0, spring, 27); shade = lambda: mix(rng, 1, [.3, .12, 0, .28, .05, .3], .06)[0]
    m.around(hole, [(0, -deep), (0, -.03)], .0, 'HeroDressed', stone=.42)
    c = u, spring; p = lambda k, rr: (c[0] + rr*cos(pi*k/27), c[1] + rr*sin(pi*k/27)); wide = RING - .005
    for k in range(0, 27, 3): block(m.shrink([p(k + i, r + .002) for i in (3, 2, 1, 0)][::-1][:1] + [p(k, r + wide)] + [p(k + i, r + wide) for i in (1, 2, 3)] + [p(k + i, r + .002) for i in (3, 2, 1)], .004), rng.normal(.008, .005), shade())
    zs = np.linspace(z0, spring, max(2, round((spring - z0)/.42)) + 1)
    for lo, hi in zip(zs[:-1], zs[1:]):
        for a, b in ((u - r - wide, u - r - .002), (u + r + .002, u + r + wide)): block([(a, lo + .004), (b, lo + .004), (b, hi - .004), (a, hi - .004)], rng.normal(.008, .005), shade())
    ring = [tuple(q) for q in m.grow(hole, RING)]; ring[0], ring[1] = (ring[0][0], z0 - 1), (ring[1][0], z0 - 1); a, b, e, f = left + .004, right - .004, z0 + .004, top - .004; more = .05
    us = np.linspace(left - more, right + more, 2*round((right - left + 2*more)/.3) + 1); marks = (z0 - .07, z0, z1, top + .07)          # the sheet of mortar behind, in strips narrow enough for a round wall
    for x0, x1 in zip(us[:-1], us[1:]):
        for lo, hi in zip(marks[:-1], marks[1:]):
            for q in m.outside([[(x0, lo), (x1, lo), (x1, hi), (x0, hi)]], [tuple(w) for w in hole]):
                m.flat(q, -.03, 'HeroStone', MORTAR)
    for x, sg in ((left - more, -1.), (right + more, 1.)):          # the ends of the sheet turn into the wall
        for lo, hi in zip(marks[:-1], marks[1:]): v = [(x, -.03, lo), (x, -.03, hi), (x, -.35, hi), (x, -.35, lo)]; m.put('HeroStone', v if sg < 0 else v[::-1], [(sg, 0, 0)]*4, m.quads(1), np.zeros((4, 2)), MORTAR)
    zs = [z for z in Z if e + .05 < z < f - .05]
    for lo, hi in zip([e, *zs], [*zs, f]):              # courses on both sides, cut by the arch
        for x0, x1 in ((a, u), (u, b)):
            for q in m.outside([[(x0 + .003, lo + .004), (x1 - .003, lo + .004), (x1 - .003, hi - .004), (x0 + .003, hi - .004)]], ring):
                if m.area(q) > 1e-3: block(q, rng.normal(0, .004), shade())

def wall_round(u, r, z0, z1, d, hole, tone):
    """The dark inner wall round a door."""
    for p in m.outside([[(u - r, z0), (u + r, z0), (u + r, z1), (u - r, z1)]], [tuple(q) for q in m.grow(hole, .235)]): m.flat(p, d, 'HeroStone', tone)

def leaf(u, k, z0, z1, d, wood):
    """Two leaves of varnished planks with iron bands and nails: the left one shut, the right one open to the dark."""
    p = m.arch(u, k, z0 + .02, z1 - k, 16); half = m.clip([tuple(q) for q in p], (u, 0), (u, 9), True); half = half if m.area(half) > 0 else half[::-1]
    uv = [((x - u + k)/k*.5, (z - z0)/2.4) for x, z in half]; m.flat(half, d, 'HeroWood', wood, uv=np.array(uv)); black = (.012, .012, .013)
    a = [(x + (.035 if x < u - .05 else -.035), z) for x, z in half]; m.rib([q for q in a if q[1] > z0], .055, d, .012, 'HeroIron', black, closed=True)
    for z in (z0 + .30, z0 + 1.35): m.box(u - k + .02, u - .02, d, d + .014, z - .035, z + .035, mat='HeroIron', tone=black, bevel=0); m.boxes([(x, d + .02, z) for x in np.linspace(u - k + .08, u - .08, 6)], (.026, .02, .026), 'HeroIron', black, 0)
    m.turned(u - .16, d + .05, [(.05, z0 + .92), (.06, z0 + .95), (.05, z0 + .98)], 10, mat='HeroIron', tone=black)
    m.flat([(u, z0 + .02), (u + k + .02, z0 + .02), (u + k + .02, z1 + .05), (u, z1 + .05)], d - .28, 'HeroIron', (.006, .0055, .005))                 # the dark behind
    m.boxes([(u + k - .045, d + .36, (z0 + z1 - .25)/2)], (.055, .70, z1 - z0 - .30), 'HeroWood', wood*.8, .008); m.box(u - .01, u + .01, d - .28, d, z0, z1, mat='HeroWood', tone=wood*.4, bevel=0)

def window():
    a, z, h, w = WINDOW; z0, z1 = snap(z - h/2), snap(z + h/2 + .24) - .24; u = spot(LOW, a, z); global RING; keep, RING = RING, .24; path = LOW if z1 < LEDGE else HIGH; m.warp = relief.bend(LOW); m.rng = np.random.default_rng(72)
    try:
        r = w/2; arch_stones(u, r, z0, z1, z1 + .24, .50, u - r - .24, u + r + .24); m.box(u - r - .02, u + r + .02, -.60, .03, z0 - .06, z0 + .015, mat='HeroDressed', tone=PALE*.85, bevel=.008); p = m.arch(u, r, z0, z1 - r, 14)
        m.around(m.shrink(p, .05), [(0, -.05), (0, 0), (.055, 0)], -.42, 'HeroIron', skip_foot=False, tone=lin('8d8577')*.6); m.flat(m.shrink(p, .03), -.47, 'HeroGlass', (.02, .022, .024)); m.box(u - .02, u + .02, -.47, -.42, z0 + .05, z1 - .05, mat='HeroIron', tone=lin('8d8577')*.6, bevel=0); m.box(u - r + .05, u + r - .05, -.47, -.425, z1 - r - .02, z1 - r + .02, mat='HeroIron', tone=lin('8d8577')*.6, bevel=0)
    finally: m.warp = None; RING = keep

def plaque():
    """Two slabs in one frame: a pitted plain one, and the one with the Kufic line."""
    a, z, h, w = PLAQUE; z0, z1 = snap(z - h/2), snap(z + h/2); u = spot(LOW, a, z); m.warp = relief.bend(LOW); m.rng = np.random.default_rng(73); t = PALE*.92
    try:
        L, R = u - w/2 + .003, u + w/2 - .003; b = .12; mid = z0 + (z1 - z0)*.52; m.box(L, R, -.03, .035, z0 + .003, z1 - .003, mat='HeroDressed', tone=t*.85, bevel=.01)
        for x0, x1, y0, y1 in ((L, L + b, z0 + .004, z1 - .004), (R - b, R, z0 + .004, z1 - .004), (L + b, R - b, z1 - .13, z1 - .004), (L + b, R - b, z0 + .004, z0 + .10), (L + b, R - b, mid - .03, mid + .035)): m.box(x0 + .001, x1 - .001, .03, .095, y0, y1, mat='HeroDressed', tone=t*(1 + m.rng.normal(0, .04)), bevel=.014)
        rng = m.rng; P = np.stack([rng.uniform(L + b + .05, R - b - .05, 26), np.full(26, .034), rng.uniform(mid + .07, z1 - .17, 26)], 1); m.boxes(P, (.028, .006, .024), 'HeroStone', DARK*.35, 0)          # the holes in the upper slab
        kufic(L + b + .02, R - b - .02, z0 + .115, mid - .045, t)
    finally: m.warp = None

def kufic(x0, x1, z0, z1, tone):
    """Two lines of angular letters as raised bands. A likeness of the line, not a copy to read."""
    H = (z1 - z0)/2; W = x1 - x0; T = .020
    for r, strokes in enumerate((((0, 0, .30, 0), (.06, 0, .06, .85), (.14, 0, .14, .85), (.24, 0, .24, .45), (.34, 0, .62, 0), (.40, 0, .40, .5), (.40, .5, .50, .5), (.50, .5, .50, 0), (.60, 0, .60, .9), (.66, 0, .98, 0), (.70, 0, .70, .4), (.78, 0, .78, .4), (.86, 0, .86, .55), (.86, .55, .96, .55), (.96, .55, .96, 0)),
                                 ((0, .0, .36, 0), (.04, 0, .04, .5), (.04, .5, .16, .5), (.16, .5, .16, 0), (.24, 0, .24, .9), (.34, 0, .34, .5), (.42, 0, .74, 0), (.46, 0, .46, .9), (.56, 0, .56, .45), (.56, .45, .68, .45), (.68, .45, .68, 0), (.80, 0, .99, 0), (.84, 0, .84, .6), (.96, 0, .96, .85)))):
        base = z1 - H*(r + 1) + .035
        for a, b, c, d in strokes: m.box(x0 + W*min(a, c) - T/2*(a == c), x0 + W*max(a, c) + T/2*(a == c), .034, .056 + .0012*(a == c), base + (H - .07)*min(b, d) - T/2*(b == d), base + (H - .07)*max(b, d) + T/2*(b == d), mat='HeroDressed', tone=tone, bevel=0)

def stair_line():
    """Where the stairs run: from the landing, swinging out from the wall."""
    a, z0, _, w = DOOR; z0 = snap(z0) + .0; t = radians(a); out, along = np.array([cos(t), sin(t)]), np.array([sin(t), -cos(t)]); r = radius(z0); black = (.022, .022, .024)
    P = [out*(r + .75) - along*.80, out*(r + .75) + along*.35]; at_, d = P[1], along.copy(); path = [at_]; n = 15; c, s = cos(radians(46)), sin(radians(46)); d = np.array([d[0]*c - d[1]*s, d[0]*s + d[1]*c])
    for i in range(n): c, s = cos(radians(4.4)), sin(radians(4.4)); d = np.array([d[0]*c - d[1]*s, d[0]*s + d[1]*c]); at_ = at_ + d*.255; path.append(at_)
    path = np.array(path); side = np.gradient(path, axis=0); side /= np.linalg.norm(side, axis=1)[:, None]; side = np.stack([-side[:, 1], side[:, 0]], 1); return t, out, along, r, z0, n, path, side
def stairs():
    """The black steel stairs to the door: treads on two curved cheeks, bent bars, a wooden rail."""
    t, out, along, r, z0, n, path, side = stair_line(); black = (.022, .022, .024); W = .62; drop = z0/n
    flip = lambda p, z: (p[0], -p[1], z)
    c = out*(r + .72) - along*.12; m.boxes([flip(c, z0 - .06)], (1.42, 1.50, .10), 'HeroIron', black, .01, turn=pi/2 - t)                      # the landing
    for i in range(n): c = (path[i] + path[i + 1])/2; g = path[i + 1] - path[i]; m.boxes([flip(c, z0 - drop*(i + .5) - .02)], (.31, W*2, .035), 'HeroIron', (.03, .03, .032), .004, turn=-atan2(g[1], g[0]))
    for s in (-1, 1):
        q = path + side*W*s; z = z0 - drop*np.arange(n + 1); V, N, F, k = [], [], [], 0
        for i in range(n):
            nn = side[i]
            for sg in (-1, 1): o = nn*.012*sg; V += [flip(q[i] + o, z[i] - .30), flip(q[i + 1] + o, z[i + 1] - .30), flip(q[i + 1] + o, z[i + 1] + .02), flip(q[i] + o, z[i] + .02)]; N += [(nn[0]*sg, -nn[1]*sg, 0)]*4
            V += [flip(q[i] - nn*.012, z[i] + .02), flip(q[i + 1] - nn*.012, z[i + 1] + .02), flip(q[i + 1] + nn*.012, z[i + 1] + .02), flip(q[i] + nn*.012, z[i] + .02)]; N += [(0, 0, 1)]*4; V += [flip(q[i] - nn*.012, z[i] - .30), flip(q[i + 1] - nn*.012, z[i + 1] - .30), flip(q[i + 1] + nn*.012, z[i + 1] - .30), flip(q[i] + nn*.012, z[i] - .30)]; N += [(0, 0, -1)]*4
        m.put('HeroIron', V, N, m.quads(len(V)//4), np.zeros((len(V), 2)), black); start = [out*(r + .75 + W*(1 if s*np.dot(side[0], out) > 0 else -1)) - along*.75]
        rail = np.concatenate([start, q]) if s*np.dot(side[0], out) > 0 else q; rz = np.concatenate([[z0], z]) if len(rail) > len(q) else z; m.tube([flip(p, h + .95) for p, h in zip(rail, rz)], .032, 8, 'HeroWood', lin('5a2f1c')); dense = np.linspace(0, len(rail) - 1, 3*(len(rail) - 1) + 1)
        for v in dense: i = min(int(v), len(rail) - 2); f = v - i; p = rail[i]*(1 - f) + rail[i + 1]*f; h = rz[i]*(1 - f) + rz[i + 1]*f; o = side[min(i, n)]*s; m.tube([flip(p + o*b, h + g) for g, b in ((-.02, 0), (.18, .06), (.36, .11), (.55, .06), (.72, -.015), (.94, 0))], .009, 5, 'HeroIron', black)
    c = path[-1] + (path[-1] - path[-2])*.3; g = path[-1] - path[-2]; m.boxes([flip(c, FOOT/2 + .01)], (1.0, 1.6, -FOOT), 'HeroPave', GREY, .02, turn=-atan2(g[1], g[0]))         # the block it stands on, down to the foot
    for k in (6, 11): m.boxes([flip(path[k] + side[k]*s*W*.92, (z0 - drop*k - .25 + FOOT)/2) for s in (-1, 1)], (.07, .07, z0 - drop*k - .25 - FOOT), 'HeroIron', black, 0)

def rock():
    """The bedrock laid bare on the side to the sea, under the tower, the spur and the end wall: worn flat on top, broken off in layers."""
    lo = LOW; u = np.concatenate([np.linspace(lo.nearest(8.4*cos(radians(-175)), 8.4*sin(radians(-175))), lo.length, 170, endpoint=False), np.linspace(0, lo.ends[2] - .2, 170)]); p, n = lo.at(u, 0.*u); along = np.linspace(0, 1, len(u))
    ledge(p, n, .5 + 1.9*step(along, .30, .75), .12 + .55*step(along, .45, .85), 80)
    path = np.concatenate(outline('end', 0.)[:1]); q = same(path[path[:, 1] < 2.6], 90); t = np.gradient(q, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; ledge(q, np.stack([t[:, 1], -t[:, 0]], 1), 1.0 - .5*np.linspace(0, 1, 90), .75 - 1.5*np.linspace(0, 1, 90), 90)

def ledge(p, n, wide, top, salt):
    """A shelf of rock along a wall. p: the foot of the wall, n: out of it, wide and top: metres for each point. Closed all round."""
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); k = np.exp(-(np.linspace(-1.5, 1.5, 25)/.6)**2); n = np.stack([np.convolve(np.pad(n[:, i], 12, 'edge'), k/k.sum(), 'valid') for i in (0, 1)], 1); n /= np.linalg.norm(n, axis=1)[:, None]
    end = step(np.minimum(s, s[-1] - s), 0, 1.6); wide = (wide + 1.5*(noise2(s, 0*s, 2.3, salt) - .4) + .5*(noise2(s, 0*s, .7, salt + 1) - .5)).clip(.25); rows_ = []
    ledge.done.append((p, n, (wide + .40)*end, top))
    def row(d, z): rows_.append(np.concatenate([p + n*(-.6 + (d + .6)*end)[:, None], z[:, None]], 1))
    def height(d):
        q = p + n*d[:, None]; h = top + .55*(noise2(q[:, 0], q[:, 1], 1.5, salt + 2) - .5) + .22*(noise2(q[:, 0], q[:, 1], .5, salt + 3) - .5) - .18*d/wide; t = h/.14
        return .14*(np.floor(t) + step(t - np.floor(t), .7, 1.)) + .07*(noise2(q[:, 0], q[:, 1], .17, salt + 4) - .5) - .16*step(noise2(q[:, 0]*.6 + q[:, 1], q[:, 1]*.5 - q[:, 0], .45, salt + 9), .72, .86)
    for f in np.linspace(0, 1, 11): d = -.6 + (wide + .6)*f; row(d, height(d))
    z = height(wide); m_ = 15; deep = np.cumsum(np.random.default_rng(salt).uniform(.10, .34, m_)); deep *= 4.3/deep[-1]
    for i in range(m_):
        d = wide + .035*i + .42*(noise2(s, 0*s + i*7.3, 1.3, salt + 5) - .45) + .16*(noise2(s, 0*s + i*3.1, .33, salt + 6) - .5) + .07*(noise2(s, 0*s + i*1.7, .16, salt + 10) - .5) - .17*(i % 3 == 1); d = np.maximum(d, wide - (.15 if i else .02)); hi = z - (deep[i - 1] if i else .03) - .02; row(d, hi); row(d + .03, z - deep[i] + .02)
    row(wide + .5, 0*s + SEA); row(0*s - .6, 0*s + SEA); rows_.append(rows_[0]); V = np.stack(rows_); w = len(s); F = m.grid_faces(w, len(V))[:, ::-1]; way = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(V, axis=0), axis=2).mean(1))]); S, T = np.meshgrid(s, way); q = V.reshape(-1, 3)
    shade = .62 + .44*noise2(q[:, 0] + q[:, 1], q[:, 2]*4, .9, salt + 7) + .28*noise2(q[:, 0] - q[:, 1], q[:, 2]*2, .24, salt + 8)
    relief.add('HeroRock', q, relief.face_normals(q, F), F, np.stack([S.ravel(), T.ravel()], 1)/1.7, (GREY*.6 + TAN*.4)*shade[:, None], who='rock')
    for i, turn in ((0, False), (w - 1, True)):          # the two ends lie inside the wall; closed all the same
        c = V[:-1, i]; c = np.concatenate([c, c.mean(0)[None]]); j = np.arange(len(c) - 1); f = np.stack([j, np.roll(j, -1), 0*j + len(c) - 1], 1); f = f[:, ::-1] if turn else f; relief.add('HeroRock', c, relief.face_normals(c, f), f, c[:, 1:]/1.7, TAN*.5, who='rock')

ledge.done = []

def plants():
    """Small tufts of green in the joints of the round tower: most of them 5 to 12 m up and in the west and north, where the wall stays damp."""
    rng = np.random.default_rng(71)
    for _ in range(46):
        a = radians(rng.choice([rng.uniform(-175, -60), rng.uniform(95, 200)])); z = float(rng.choice([rng.uniform(4.5, 12.4), rng.uniform(.3, 2.), rng.uniform(13., 26.)], p=[.62, .16, .22])); big = rng.uniform(.5, 1.25); k = int(rng.integers(9, 20)); o = np.array([cos(a), sin(a), 0.])
        N = o + rng.normal(0, .55, (k, 3)) + [0, 0, .5]; N /= np.linalg.norm(N, axis=1)[:, None]; P = o*(radius(z) + (.06 if z > RIBS else -.005)) + [0, 0, z] + N*rng.uniform(.01, .11, k)[:, None]*big; around.leaves(P, N, rng.uniform(.018, .042, k)*big, around.GREEN[rng.integers(0, 4, k)]*rng.uniform(.8, 1.25), rng)

def build(parts=None):
    for f in (tower_and_spur, crown, old_walls, door, window, plaque, stairs, rock, plants, around.build):
        if not parts or f.__name__ in parts: f()

def hull():
    """What cars bump into."""
    for z0, z1, r in ((SEA, 4., 8.3), (4., ROUND, 7.85)): m.hull_prism(arc((0, 0), r, 0, 360, 15.)[:-1], z0, z1)
    a = lower(8.25, .1); A, B = a[1][0], a[1][-1]; m.hull_prism([(5., FRONT), (15., FRONT), (15., B[1] + (B[0] - 15.)*.3036), (5., 7.0)], SEA, SPUR); m.hull_prism([(14.5, FRONT), A, B, (14.5, B[1] + (B[0] - 14.5)*.3036)], SEA, LEDGE)
    g = arc((18.6, .40), 1.92, -104, 73, 20.); m.hull_prism([(14.5, FRONT), *g, (14.5, 4.0)], LEDGE - .5, SPUR)
    m.hull_prism([(21.2, 1.6), (21.6, 4.5), (1.0, 10.55), (.5, 6.8)], SEA, WALLS['long']); m.hull_prism([(2.0, 6.5), (2.0, 10.2)] + [(-8.2 + 2.6*cos(radians(q)), 10.9 + 2.6*sin(radians(q))) for q in range(74, 255, 30)] + [(-2.8, 6.4)], SEA, WALLS['north'])
    run, back = bastion((15.15, 9.15), 2.3, 56., 5.2); m.hull_prism(np.concatenate(run)[::2], SEA, WALLS['middle'])
    m.hull_prism(m_hull(np.concatenate(outline('end', .3))), SEA, WALLS['end'])
    t = radians(DOOR[0]); o, l = np.array([cos(t), sin(t)]), np.array([sin(t), -cos(t)]); q = lambda a, b: tuple(o*a + l*b); m.hull_prism([q(7.5, -.9), q(9.5, -.9), q(9.5, .7), q(7.5, .7)], FOOT, 2.9); _, _, _, _, z0, n, path, side = stair_line()
    for i, j in ((0, 5), (5, 10), (10, n)): m.hull_prism([path[i] - side[i]*.66, path[j] - side[j]*.66, path[j] + side[j]*.66, path[i] + side[i]*.66], FOOT, [z0*(1 - i/n), z0*(1 - j/n) + .02, z0*(1 - j/n) + .02, z0*(1 - i/n)])
    e = path[-1] - path[-2]; e = path[-1] + e/np.linalg.norm(e)*.85; m.hull_prism([path[-1] - side[-1]*.8, e - side[-1]*.8, e + side[-1]*.8, path[-1] + side[-1]*.8], FOOT, .02)
    for p, n, wide, top in ledge.done:                 # the shelf of rock, in pieces
        cut = [i for i in range(0, len(p), 14)] + [len(p) - 1]
        for i, j in zip(cut[:-1], cut[1:]): q = slice(i, j + 1); m.hull_prism(m_hull(np.concatenate([p[q] - n[q]*.6, p[q] + n[q]*np.maximum(wide[q], .05)[:, None]])), SEA, float(np.mean(top[q])) - .05)
    around.hull()
def m_hull(p):
    """The convex outline round points, against the clock."""
    p = sorted(set(map(tuple, np.round(p, 3)))); out = []
    for q in (p, p[::-1]):
        h = []
        for c in q:
            while len(h) > 1 and (h[-1][0] - h[-2][0])*(c[1] - h[-2][1]) - (h[-1][1] - h[-2][1])*(c[0] - h[-2][0]) <= 0: h.pop()
            h.append(c)
        out += h[:-1]
    return out[::max(1, len(out)//18)]
