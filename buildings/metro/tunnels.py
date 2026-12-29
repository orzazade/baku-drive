"""What the game lays between the stations: tunnel and track that can be bent, portals, track in the open. And track.json, the numbers of it all, from the same constants (track.py and here).

Axes as in track.py: x along the track, y = 0 its middle, z = 0 the floor of the platforms, top of the rail at z = -1.1. Every piece named ...Bend is 10 m long, has a cut every half metre and the same cut at both ends.
Round tunnel: track.py, as in the deep stations. Ribbed tunnel: after the photo of the tunnel at Xocəsən (SOURCES.md). Box: no photo; the usual box for one track of the lines close under the street."""
import json, os
import numpy as np
from math import cos, sin, tau, pi, sqrt, hypot
import track as t
from track import RAIL, GAUGE, BED, LOW, ROUND, UP, RUST
from core import Part, lin, turn, shapes

L, STEP = 10., .5
RIB, DEPTH, RIBW, CELLS = 2.55, .20, .07, 36            # ribbed rings: radius inside the ribs, how deep the fields lie, thickness of a rib, fields in a ring
BOXW, BOXTOP, BOXWALL, BOXROOF = 2.08, 3.00, .30, .40   # the box: half its width, its ceiling over the platform, walls, roof
YELLOW, ORANGE = 'd8a21e', 'd9822b'
PY, PHALF, PTOP, PWING = 4.5, 9.4, 7.2, 1.0             # portal for two tubes: middle of a tube from the middle of the front, half the front, its top over the platform, its depth
THIRD = 1.45                                            # third rail: middle, from the middle of the track
CUTS = np.linspace(0, L, 21)


def line(p, mat, a, b, look, tint, X=CUTS, T=None):
    """A flat strip along the track between the points a and b (y, z) of the cut."""
    T = T or shapes.TILE[mat]; d = hypot(b[0] - a[0], b[1] - a[1]); s = a[0]*.7 + a[1]*.3; p.sheet(mat, lambda A, B: np.stack([A, a[0] + (b[0] - a[0])*B, a[1] + (b[1] - a[1])*B], -1), *np.meshgrid(X, [0, 1.]), (0, *look, 0), tint, lambda A, B: np.stack([A/T, (B*d + s)/T], 2))


def outline(p, mat, Q, tint, X=CUTS):
    """A closed outline drawn along the track; it looks outwards."""
    Q = np.asarray(Q, float); s = np.sign(sum(Q[i - 1][0]*Q[i][1] - Q[i][0]*Q[i - 1][1] for i in range(len(Q))))
    for a, b in zip(Q, np.roll(Q, -1, 0)): line(p, mat, a, b, (s*(b[1] - a[1]), -s*(b[0] - a[0])), tint, X)


def rails(p):
    H = [(-.066, -.152), (.066, -.152), (.066, -.142), (.012, -.122), (.009, -.042), (.035, -.032), (.035, -.006), (.028, 0), (-.028, 0), (-.035, -.006), (-.035, -.032), (-.009, -.042), (-.012, -.122), (-.066, -.142)]
    for y in (-GAUGE/2 - .035, GAUGE/2 + .035):
        for i in range(1, len(H)): a, b = H[i], H[(i + 1) % len(H)]; top = i in (6, 7, 8); line(p, 'Metal' if top else 'Paint', (y + a[0], RAIL + a[1]), (y + b[0], RAIL + b[1]), (b[1] - a[1], a[0] - b[0]), 'c9c8c6' if i == 7 else '8c8782' if top else RUST)


def third(p, tint, foot):
    """The third rail under its cover, on brackets every 2.5 m; the train takes the current from below."""
    y, z = THIRD, RAIL + .16
    outline(p, 'Metal', [(y - .04, z - .02), (y + .04, z - .02), (y + .04, z), (y + .01, z + .02), (y + .01, z + .08), (y - .01, z + .08), (y - .01, z + .02), (y - .04, z)], 'a9a6a2')
    outline(p, 'Paint', [(y - .10, z + .02), (y - .085, z + .02), (y - .085, z + .10), (y + .085, z + .10), (y + .085, z + .02), (y + .10, z + .02), (y + .10, z + .115), (y - .10, z + .115)], tint)
    for i in range(4): x = 1.25 + 2.5*i; p.box('Paint', (x - .028, y + .10, foot), (x + .028, y + .158, z + .14), '8f9496', skip='z'); p.box('Paint', (x - .03, y - .11, z + .115), (x + .03, y + .16, z + .145), '8f9496'); p.box('Paint', (x - .04, y - .02, z + .07), (x + .04, y + .02, z + .10), '7b3a26')


OLD = dict(bed='3b3733', ditch='2a2725', block='4d3a2b', cover='c8bfa6')          # colours: brake dust of fifty years; the purple line
NEW = dict(bed='9a968e', ditch='4a4743', block='c2beb6', cover=YELLOW)


def track_bend(name='TrackBend', what='Ten metres of track in concrete to be bent along a curve: the same as Track, cut every half metre', c=OLD):
    p = Part(name, what, seed=11, limit=9000); p.length = L; r = p.r
    Q = [(-1.95, LOW), (-1.95, BED), (-.44, BED), (-.40, BED - .32), (.40, BED - .32), (.44, BED), (1.95, BED), (1.95, LOW)]
    for a, b in zip(Q[1:-2], Q[2:-1]): line(p, 'Concrete', a, b, (a[1] - b[1], b[0] - a[0]), c['bed'] if abs(a[0] + b[0]) > .5 else c['ditch'])
    rails(p)
    for i in range(16):
        x = (i + .5)*L/16
        for y in (-.795, .795):
            p.box('Concrete', (x - .125, y - .33, BED - .02), (x + .125, y + .33, BED + .035), lin(c['block'])*r.uniform(.7, 1.2), skip='z'); p.box('Paint', (x - .08, y - .17, BED + .03), (x + .08, y + .17, BED + .055), '3d342d', skip='z')
            for s in (-1, 1): p.box('Paint', (x - .035, y + s*.10 - .035, BED + .05), (x + .035, y + s*.10 + .035, BED + .085), '55483c', skip='z')
    third(p, c['cover'], BED - .02); p.hits_box((0, -1.95, LOW), (L, 1.95, BED)); p.hits_box((0, THIRD - .1, BED), (L, THIRD + .16, RAIL + .305)); p.more['rail_top'] = RAIL; return p


def track_short(name='TrackShort', what='Two metres of Track: fills up what is left between the station and the end of its tunnel', c=OLD):
    p = Part(name, what, seed=11, limit=2500); p.length = 2.; r = p.r; X = np.array([0, 2.])
    Q = [(-1.95, BED), (-.44, BED), (-.40, BED - .32), (.40, BED - .32), (.44, BED), (1.95, BED)]
    for a, b in zip(Q[:-1], Q[1:]): line(p, 'Concrete', a, b, (a[1] - b[1], b[0] - a[0]), c['bed'] if abs(a[0] + b[0]) > .5 else c['ditch'], X)
    for y in (-.795, .795): t.rail(p, 2., y)
    for x in (.3125, .9375, 1.5625):
        for y in (-.795, .795): p.box('Concrete', (x - .125, y - .33, BED - .02), (x + .125, y + .33, BED + .035), lin(c['block'])*r.uniform(.7, 1.2), skip='z'); p.box('Paint', (x - .08, y - .17, BED + .03), (x + .08, y + .17, BED + .055), '3d342d', skip='z'); [p.box('Paint', (x - .035, y + s*.10 - .035, BED + .05), (x + .035, y + s*.10 + .035, BED + .085), '55483c', skip='z') for s in (-1, 1)]
    y, z = THIRD, RAIL + .16
    outline(p, 'Metal', [(y - .04, z - .02), (y + .04, z - .02), (y + .04, z), (y + .01, z + .02), (y + .01, z + .08), (y - .01, z + .08), (y - .01, z + .02), (y - .04, z)], 'a9a6a2', X); outline(p, 'Paint', [(y - .10, z + .02), (y - .085, z + .02), (y - .085, z + .10), (y + .085, z + .10), (y + .085, z + .02), (y + .10, z + .02), (y + .10, z + .115), (y - .10, z + .115)], c['cover'], X)
    p.hits_box((0, -1.95, LOW), (2., 1.95, BED)); p.hits_box((0, y - .1, BED), (2., y + .16, z + .145)); p.more['rail_top'] = RAIL; return p


SHOULDER = [(-2.75, -1.95), (-1.75, -1.32), (-1.30, -1.27), (-.70, -1.27), (0., -1.285), (.70, -1.27), (1.30, -1.27), (1.75, -1.32), (2.75, -1.95)]          # the gravel bed in the open


def track_open():
    p = Part('TrackOpenBend', 'Ten metres of track in the open: rails on concrete sleepers in grey gravel, third rail under its orange-yellow cover; cut every half metre, bends like TrackBend', seed=21, limit=9000); p.length = L; r = p.r
    Q = np.array(SHOULDER); u = np.arange(len(Q)); bump = np.clip(r.normal(-.004, .010, (len(CUTS), len(Q))), -.03, .006); bump[0] = bump[-1] = 0; bump[:, [0, -1]] = 0
    p.sheet('Concrete', lambda A, B: np.stack([A, np.interp(B, u, Q[:, 0]), np.interp(B, u, Q[:, 1]) + bump[np.clip(np.round(A/STEP).astype(int), 0, 20), np.clip(np.round(B).astype(int), 0, len(Q) - 1)]*(np.abs(B - np.round(B)) < .01)], -1), *np.meshgrid(CUTS, u), (0, 0, 1, 0), None, lambda A, B: np.stack([A/.8, np.interp(B, u, Q[:, 0])/.8], 2), tints=np.array([lin('8d8983')*k for k in r.uniform(.82, 1.1, len(CUTS)*len(Q))]))
    rails(p)
    for i in range(16):
        x = (i + .5)*L/16; p.box('Concrete', (x - .13, -1.30, -1.32), (x + .13, 1.30, BED + .040), lin('b9b5ad')*r.uniform(.88, 1.08), skip='z')
        for y in (-.795, .795): p.box('Paint', (x - .08, y - .145, BED + .035), (x + .08, y + .145, BED + .055), '3d342d', skip='z'); [p.box('Paint', (x - .035, y + s*.10 - .03, BED + .05), (x + .035, y + s*.10 + .03, BED + .085), '6b4a35', skip='z') for s in (-1, 1)]
    third(p, ORANGE, -1.36); p.hits_box((0, -1.75, LOW), (L, 1.75, BED)); p.hits_box((0, THIRD - .1, BED), (L, THIRD + .16, RAIL + .305)); p.more['rail_top'] = RAIL; return p


def fence():
    p = Part('TrackFenceBend', 'Ten metres of the green fence beside track in the open, y = 0 its middle, foot at the ground (z = -1.95); cut every half metre', seed=22, limit=2500); p.length = L; g = '1f6b47'
    for z in (-1.55, -.55): outline(p, 'Paint', [(-.02, z - .02), (.02, z - .02), (.02, z + .02), (-.02, z + .02)], g)
    for x in np.arange(.125, L, .25): p.box('Paint', (x - .035, .02, -1.85), (x + .035, .032, -.35), g, skip='zy')
    for x in (1.25, 3.75, 6.25, 8.75): p.box('Paint', (x - .03, -.07, LOW - .4), (x + .03, -.02, -.32), '18543a', skip='z')
    p.hits_box((0, -.1, LOW), (L, .05, -.32)); return p


# ---- tunnels
def lamps_(p, spots, wall):
    for x, s in spots: t.wall_lamp(p, x, s*(wall(1.35) - .05), 1.35)


def round_():
    p = Part('TunnelBend', 'Ten metres of round tunnel for one track, 5.1 m wide inside, to be bent along a curve: concrete rings, cables, a pipe, one lamp, as Tunnel, cut every half metre. Put TrackBend inside', seed=12, limit=16000); p.length = L
    r = np.random.default_rng(12); g, n = .022, 28; A = t.ring_angles(n); T = shapes.TILE['Concrete']
    for i in range(10):
        prof = [(i, .05), (i + .006, .05), (i + g, 0), (i + .5, 0), (i + 1 - g, 0), (i + 1 - .006, .05), (i + 1, .05)]; tone = r.normal(1, .10, 7)
        for (a, da), (b, db) in zip(prof[:-1], prof[1:]):
            f = lambda q, w: np.stack([a + (b - a)*w, (ROUND + da + (db - da)*w)*np.cos(q), UP + (ROUND + da + (db - da)*w)*np.sin(q)], -1); Q, B = np.meshgrid(A, [0, 1.]); deep = da > 0 and db > 0
            k = np.where(np.sin(Q) < -.3, .55, .8 + .2*np.sin(Q))*tone[(np.arange(n + 1)*7//n) % 7]; p.sheet('Concrete', f, Q, B, ((a + b)/2, 0, UP), None, lambda q, w: np.stack([q*ROUND/T, (a + (b - a)*w)/T], 2), tints=k[..., None]*lin('201d1b' if deep else '77706a'))
        for k in range(7):
            q = (k + (i % 2)*.5)/7*tau; c, s = cos(q), sin(q)
            if s < -.55: continue
            u = np.array([0, c, s]); v = np.array([0, -s, c]); m = np.array([0, 0, UP]) + u*(ROUND - .004)
            for a, b in ((.03, .5), (.5, .97)): p.poly('Concrete', [m + [i + a, 0, 0] - v*.007, m + [i + a, 0, 0] + v*.007, m + [i + b, 0, 0] + v*.007, m + [i + b, 0, 0] - v*.007], None, '1d1b19')
    t.cables(p, L, 1, -.35, 6, wall=t.curve); t.cables(p, L, -1, .15, 4, wall=t.curve); pipe(p, -2.02, -.62, .055, '6e2f22'); [p.box('Paint', (x - .02, -2.32, -.70), (x + .02, -1.95, -.67), '47423d') for x in (2.5, 7.5)]
    lamps_(p, [(5., -1)], t.curve); sides(p, 1.95, ROUND + .3, UP + ROUND); return p


def pipe(p, y, z, rad, tint, X=CUTS):
    for q in range(8): a, b = q/8*tau, (q + 1)/8*tau; p.sheet('Paint', lambda A, B: np.stack([A, y + rad*np.cos(B), z + rad*np.sin(B)], -1), *np.meshgrid(X, [a, b]), (0, cos((a + b)/2), sin((a + b)/2), 0), tint)


def sides(p, y0, y1, top, l=L): [p.hits_box((0, min(s*y0, s*y1), LOW), (l, max(s*y0, s*y1), top)) for s in (-1, 1)]


def ribs(p, n):
    """n metres of ribbed rings: every metre a ring of 36 sunken fields with a bolt, ribs between the rings (half of each belongs to its neighbour) and between the fields."""
    A = np.linspace(0, tau, CELLS + 1); O = RIB + DEPTH; T = shapes.TILE['Paint']; h = RIBW/2; r = np.random.default_rng(31); P = lambda x, rad, q: np.array([x, rad*cos(q), UP + rad*sin(q)])
    for i in range(n):
        tone = np.repeat(r.normal(1, .05, 9), 4)
        for x0, x1, a0, a1 in ((i, i + h, RIB, RIB), (i + h, i + h + .02, RIB, O), (i + h + .02, i + .5, O, O), (i + .5, i + 1 - h - .02, O, O), (i + 1 - h - .02, i + 1 - h, O, RIB), (i + 1 - h, i + 1, RIB, RIB)):
            Q, B = np.meshgrid(A, [0, 1.]); k = np.where(np.sin(Q) < -.45, .72, .92 + .08*np.sin(Q))*np.r_[tone, tone[0]]*(1. if a0 == a1 else .8); at = ((x0 + x1)/2, 0, UP) if a0 == a1 else (1 if a1 > a0 else -1, 0, 0, 0)
            p.sheet('Paint', lambda q, w: np.stack([x0 + (x1 - x0)*w, (a0 + (a1 - a0)*w)*np.cos(q), UP + (a0 + (a1 - a0)*w)*np.sin(q)], -1), Q, B, at, None, lambda q, w: np.stack([q*RIB/T, (x0 + (x1 - x0)*w + (a0 + (a1 - a0)*w))/T], 2), tints=k[..., None]*lin('a3a5a6'))
        for c in range(CELLS):          # ribs between the fields, thicker where two blocks of the ring meet
            q = (c + (i % 2)*2)/CELLS*tau
            if sin(q) < -.62: continue
            w = (.030 if c % 4 == 0 else .014)/RIB
            for a, b in ((i + h + .012, i + .5), (i + .5, i + 1 - h - .012)):
                U, V = [np.array([0, s*-sin(q), s*cos(q)]) for s in (1, -1)]; top = [P(a, RIB + .03, q - w), P(b, RIB + .03, q - w), P(b, RIB + .03, q + w), P(a, RIB + .03, q + w)]; f = lin('9b9d9e')*(.72 if sin(q) < -.45 else .95)
                p.oriented('Paint', top, [(0, -cos(q), -sin(q))]*4, [(v[0]/T, v[1]/T) for v in top], [(0, 1, 2), (0, 2, 3)], f)
                for s, d in ((1, U), (-1, V)): F = [P(a, RIB + .03, q + s*w), P(b, RIB + .03, q + s*w), P(b, O, q + s*w), P(a, O, q + s*w)]; p.oriented('Paint', F, [d]*4, [(v[0]/T, (v[1] + v[2])/T) for v in F], [(0, 1, 2), (0, 2, 3)], f*.85)


def wall_ribs(z): return sqrt(max(RIB**2 - (z - UP)**2, .01))


def ribbed():
    p = Part('TunnelRibBend', 'Ten metres of round tunnel of ribbed grey rings, 5.1 m wide inside the ribs (the purple line): cables on both sides, a pipe, a walkway of concrete, a lamp on each side. Cut every half metre. Put TrackNewBend inside', seed=31, limit=24000); p.length = L; ribs(p, 10)
    t.cables(p, L, 1, .30, 4, wall=wall_ribs); t.cables(p, L, -1, 1.55, 2, wall=wall_ribs); pipe(p, -2.36, -.05, .06, '8c9094'); [p.box('Paint', (x - .02, -2.52, -.13), (x + .02, -2.28, -.10), '6d7276', skip='y') for x in (1.25, 3.75, 6.25, 8.75)]
    walkway(p); lamps_(p, [(2.5, -1), (7.5, 1)], wall_ribs); sides(p, 1.95, RIB + .3, UP + RIB); return p


def walkway(p, X=CUTS):
    """The low bench of concrete between track and wall, on the side of the platform (-y)."""
    y, z = -1.72, BED + .42; line(p, 'Concrete', (y, BED), (y, z), (1, 0), '8b877f', X); line(p, 'Concrete', (y, z), (-wall_ribs(z) - .12, z), (0, 1), '9a968e', X); p.hits_box((0, -2.2, LOW), (X[-1], y, z))


def boxes(p, X):
    for s in (-1, 1): line(p, 'Concrete', (s*BOXW, LOW), (s*BOXW, .4), (-s, 0), '625c56', X); line(p, 'Concrete', (s*BOXW, .4), (s*BOXW, BOXTOP - .22), (-s, 0), '77716a', X); line(p, 'Concrete', (s*BOXW, BOXTOP - .22), (s*(BOXW - .22), BOXTOP), (-s, -1), '77716a', X)
    line(p, 'Concrete', (-BOXW + .22, BOXTOP), (BOXW - .22, BOXTOP), (0, -1), '6f6963', X); [line(p, 'Concrete', (s*1.95, BED), (s*BOXW, BED), (0, 1), '3b3733', X) for s in (-1, 1)]


def wall_box(z): return BOXW


def box():
    p = Part('TunnelBoxBend', 'Ten metres of tunnel close under the street: a box of concrete for one track, 4.16 m wide, 4.1 m from the rail to the ceiling, joints every 5 m, cables, a pipe, one lamp. Cut every half metre. Put TrackBend inside', seed=41, limit=9000); p.length = L; boxes(p, CUTS); O = [(-BOXW, BED), (-BOXW, BOXTOP - .22), (-BOXW + .22, BOXTOP), (BOXW - .22, BOXTOP), (BOXW, BOXTOP - .22), (BOXW, BED)]
    for x in (2.5, 7.5):          # joints between the lengths, painted dark
        for a, b in zip(O[:-1], O[1:]): d = np.array([b[0] - a[0], b[1] - a[1]]); n = np.array([d[1], -d[0]])/np.hypot(*d); p.oriented('Concrete', [(x + k, a[0] + n[0]*.004, a[1] + n[1]*.004) if j == 0 else (x + k, b[0] + n[0]*.004, b[1] + n[1]*.004) for j, k in ((0, -.02), (1, -.02), (1, .02), (0, .02))], [(0, *n)]*4, [(0, 0), (1, 0), (1, .02), (0, .02)], [(0, 1, 2), (0, 2, 3)], '1f1c1a')
    t.cables(p, L, 1, -.35, 6, wall=wall_box); t.cables(p, L, -1, .15, 4, wall=wall_box); pipe(p, -1.99, -.62, .055, '6e2f22'); lamps_(p, [(5., -1)], wall_box); sides(p, 1.95, BOXW + .3, BOXTOP); return p


def stop(name, what, make, half, top):
    def f():
        p = Part(name, what, seed=14, limit=4000); p.length = 2.; make(p); q = [(2., -half, LOW), (2., half, LOW), (2., half, top), (2., -half, top)]; p.oriented('Concrete', q, [(-1, 0, 0)]*4, [(v[1]/2, v[2]/2) for v in q], [(0, 1, 2), (0, 2, 3)], '050505'); p.hits_box((2, -half, LOW), (2.3, half, top)); return p
    return f


# ---- the portal
def portal():
    """Two tubes side by side come out of the slope: a grey front, a little narrower at the top, as at Xocəsən. x = 0 is the end of the tunnels, the open lies at +x."""
    p = Part('PortalPair', 'Front where two round tunnels come out into the open: 18.8 m wide, holes at y = -4.5 and 4.5. x = 0 meets the end of the tunnels, the open is at +x; the slope lies behind', seed=51, limit=6000); X0, X1 = 0., PWING; foot = LOW - 1.; r = ROUND + .05; n = 28; A = np.linspace(-pi/2, 3*pi/2, n + 1); c = '9fa6aa'; lean = lambda z: X1 - .06*(z - LOW)
    for s in (-1, 1):
        y = s*PY; C = lambda q, x=None: (lean(UP + r*sin(q)) if x is None else x, y + r*cos(q), UP + r*sin(q)); B = [(0, foot), (PHALF, foot), (PHALF, PTOP), (0, PTOP)] if s > 0 else [(-PHALF, foot), (0, foot), (0, PTOP), (-PHALF, PTOP)]; yl, yr = B[0][0], B[1][0]
        def out(q):          # the frame seen from the middle of the hole
            u, v = cos(q), sin(q); k = min([(yr - y)/u if u > 1e-9 else 1e9, (yl - y)/u if u < -1e-9 else 1e9, (PTOP - UP)/v if v > 1e-9 else 1e9, (foot - UP)/v if v < -1e-9 else 1e9]); return (y + u*k, UP + v*k)
        corner = sorted({round(float(np.arctan2(b[1] - UP, b[0] - y)), 9) for b in B} | {round(((a + pi) % tau) - pi, 9) for a in A[:-1]}); Q = corner + [corner[0] + tau]
        for a, b in zip(Q[:-1], Q[1:]):
            if b - a < 1e-6: continue
            for x, look in ((None, (1, 0, .06)), (X0, (-1, 0, 0))): f = [C(a, x), (lean(out(a)[1]) if x is None else x, *out(a)), (lean(out(b)[1]) if x is None else x, *out(b)), C(b, x)]; N = np.array(look, float)/np.linalg.norm(look); p.oriented('Paint', f, [N]*4, [(v[1]/2, v[2]/2) for v in f], [(0, 1, 2), (0, 2, 3)], c)
            m = (a + b)/2; f = [C(a, 0.), C(b, 0.), C(b), C(a)]; p.oriented('Paint', f, [(0, -cos(m), -sin(m))]*4, [(a*1.3, 0), (b*1.3, 0), (b*1.3, .5), (a*1.3, .5)], [(0, 1, 2), (0, 2, 3)], '7d8285')
        for a, b in zip(A[:-1], A[1:]): f = [(lean(UP + k*sin(q)) + .02, y + k*cos(q), UP + k*sin(q)) for q, k in ((a, r), (a, r + .28), (b, r + .28), (b, r))]; p.oriented('Paint', f, [(1, 0, .06)]*4, [(v[1]/2, v[2]/2) for v in f], [(0, 1, 2), (0, 2, 3)], '868c90')          # a darker ring round the hole
        p.poly('Paint', [(0, y - 1.95, BED - .33), (X1, y - 1.95, BED - .33), (X1, y + 1.95, BED - .33), (0, y + 1.95, BED - .33)], None, '3b3733')
        e = s*PHALF; f = [(0, e, foot), (lean(foot), e, foot), (lean(PTOP), e, PTOP), (0, e, PTOP)]; p.oriented('Paint', f, [(0, s, 0)]*4, [(v[0]/2, v[2]/2) for v in f], [(0, 1, 2), (0, 2, 3)], c)
    p.box('Paint', (-.25, -PHALF - .15, PTOP), (lean(PTOP) + .15, PHALF + .15, PTOP + .30), 'b4babd')
    for a, b in ((-PHALF, -PY - 2.1), (-PY + 2.1, PY - 2.1), (PY + 2.1, PHALF)): p.hits_box((0, a, foot), (X1, b, PTOP))
    p.hits_box((0, -PHALF, UP + 2.4), (X1, PHALF, PTOP)); return p


def wall_bend():
    p = Part('CuttingWallBend', 'Ten metres of retaining wall beside the track where it climbs out of the ground: y = 0 is its face, it looks to -y, from below the track to 2.6 m over the platform, a rail on top. Cut every half metre; let the ground hide what is too high', seed=52, limit=2500); p.length = L; line(p, 'Concrete', (0, LOW - 1), (0, 2.6), (-1, 0), 'a39d93'); line(p, 'Concrete', (-.06, 2.6), (.40, 2.6), (0, -1), 'a39d93'); outline(p, 'Concrete', [(-.06, 2.6), (.40, 2.6), (.40, 2.78), (-.06, 2.78)], 'b8b3aa'); line(p, 'Concrete', (.34, 2.6), (.34, LOW - 1), (1, 0), '7a756c')
    for z in (3.25, 3.75): outline(p, 'Metal', [(.15, z), (.19, z), (.19, z + .04), (.15, z + .04)], '9aa0a3')
    for x in (1.25, 3.75, 6.25, 8.75): p.box('Metal', (x - .02, .153, 2.78), (x + .02, .187, 3.785), '9aa0a3', skip='z')
    p.hits_box((0, 0, LOW - 1), (L, .4, 3.8)); return p


def seg(p): ribs(p, 2); walkway(p, np.array([0, 2.]))
PIECES = {'TrackShort': track_short, 'TrackBend': track_bend, 'TrackNewShort': lambda: track_short('TrackNewShort', 'TrackShort in the colours of the purple line', NEW), 'TrackNewBend': lambda: track_bend('TrackNewBend', 'TrackBend in the colours of the purple line: pale concrete, yellow cover over the third rail', NEW), 'TrackOpenBend': track_open, 'TrackFenceBend': fence, 'TunnelBend': round_, 'TunnelRibBend': ribbed, 'TunnelBoxBend': box,
          'TunnelRibEnd': stop('TunnelRibEnd', 'Two more metres of ribbed tunnel and a black wall: stands where no tunnel is joined yet', seg, 2.8, UP + 2.8), 'TunnelBoxEnd': stop('TunnelBoxEnd', 'Two more metres of box tunnel and a black wall: stands where no tunnel is joined yet', lambda p: boxes(p, np.array([0, 2.])), BOXW, BOXTOP), 'PortalPair': portal, 'CuttingWallBend': wall_bend}


# ---- the numbers for the game
def numbers(train):
    """track.json: lengths in metres in the cut of the track. y = 0 the middle of the track, +y the side of the third rail (away from the platform), z = 0 the TOP OF THE RAIL."""
    Z = lambda z: round(z - RAIL, 4); R = lambda q: [round(float(q[0]), 3), round(float(q[1]), 3)]; circle = lambda r: [R((r*cos(a), Z(UP) + r*sin(a))) for a in np.linspace(0, tau, 57)[:-1]]
    rect = lambda w, lo, hi: [R(q) for q in ((-w, lo), (w, lo), (w, hi), (-w, hi))]; lamp = lambda *side: [dict(what='lamp', piece_has_it=True, every=10. if len(side) == 1 else 5., side=k, z=Z(1.35), lumen=1600, kelvin=3000) for k in side]
    cab = lambda side, z, n: dict(what='cables', side=side, z=[Z(z), Z(z + .13*(n - 1))], number=n, brackets_every=1.)
    import importlib.util; m = importlib.util.spec_from_file_location('train_sizes', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'metro-train', 'sizes.py')); sizes = importlib.util.module_from_spec(m); m.loader.exec_module(sizes); free = [[0., .05], [1.54, .05], [1.54, .60]] + [[round(a + .10, 3), round(b + .02, 3)] for a, b in sizes.PROFILE if 1. < b < 2.1] + [[1.60, 2.10], [1.60, 3.10]] + [[round(a + .10*(a > .3), 3), round(b + (.13 if b > 3.5 else .08), 3)] for a, b in sizes.PROFILE[-1:] + sizes.ROOF[1:]]
    size = {t_['name']: t_['size'] for t_ in train}; w = max(abs(v) for v in size['HeadCar']['y']); hi = size['HeadCar']['z'][1]
    return dict(about='The track and its tunnels in numbers, written by metro/build.py from the constants the pieces are made of. Metres, in the cut across the track: y = 0 its middle, +y the side of the third rail, which is away from the platform; z = 0 is the TOP OF THE RAIL here. In the pieces and in every station.json z = 0 is the floor of the platform: subtract `rail_top_under_platform` there.',
        rail_top_under_platform=-RAIL, gauge=GAUGE, rail_middles=[-GAUGE/2 - .035, GAUGE/2 + .035], sleepers_every=.625, bed=Z(BED), platform_edge_from_middle=1.45, side_wall_behind_track=1.9,
        third_rail=dict(y=THIRD, contact=Z(RAIL + .14), contact_from='below', cover_top=Z(RAIL + .275), brackets_every=2.5, brackets_to_y=THIRD + .16, sides='+y in the pieces; turn the piece by 180 degrees for the other side. In stations always away from the platform'),
        train=dict(kind='81-765, metro-train/', cars=5, pitch=20.04, length=round(4*20.04 + 2*size['HeadCar']['x'][1], 2), nose_from_middle_of_head_car=size['HeadCar']['x'][1], half_width=w, half_width_body=1.343, half_width_note='the wide part are the two mirrors at the nose, 2.1 to 3.1 m over the rail', height=hi, floor=1.16, bogies_from_middle=[-6.3, 6.3],
            free=dict(note='what must stay empty on straight track: the train and 10 cm of play. In a curve of radius R add 20/R m inside and 35/R m outside (middle and ends of a car that swing out)', half_outline=free), smallest_radius=dict(value=200, sure='guess', how='with it the train still keeps 20 cm to everything in all three tunnels')),
        kinds=[dict(name='round', where='the deep lines', sure='guess, no photo: concrete rings as in the stations built so far', piece='TunnelBend', stopper='TunnelEnd', material='Concrete', inner=circle(ROUND), thickness=.20, outer=circle(ROUND + .20), middle=[0, Z(UP)], radius=ROUND, repeats=lamp(-1) + [cab(1, -.35, 6), cab(-1, .15, 4), dict(what='pipe', side=-1, z=Z(-.62)), dict(what='joint between rings', every=1.)]),
               dict(name='ribs', where='the purple line, Xocəsən to 8 Noyabr', sure='photo, metro.gov.az station 24 picture 2', piece='TunnelRibBend', stopper='TunnelRibEnd', material='Concrete', inner=circle(RIB), thickness=.25, outer=circle(RIB + .25), middle=[0, Z(UP)], radius=RIB, repeats=lamp(-1, 1) + [cab(1, .30, 4), cab(-1, 1.55, 2), dict(what='pipe', side=-1, z=Z(-.05)), dict(what='walkway', side=-1, y=[-2.2, -1.72], z=Z(BED + .42)), dict(what='rib', every=1.)]),
               dict(name='box', where='the lines close under the street', sure='guess, no photo: the usual box for one track', piece='TunnelBoxBend', stopper='TunnelBoxEnd', material='Concrete', inner=[R((y, Z(z))) for y, z in ((-BOXW, LOW), (BOXW, LOW), (BOXW, BOXTOP - .22), (BOXW - .22, BOXTOP), (-BOXW + .22, BOXTOP), (-BOXW, BOXTOP - .22))], thickness=BOXWALL, roof=BOXROOF, outer=rect(BOXW + BOXWALL, Z(LOW) - .40, Z(BOXTOP) + BOXROOF), repeats=lamp(-1) + [cab(1, -.35, 6), cab(-1, .15, 4), dict(what='pipe', side=-1, z=Z(-.62)), dict(what='joint', every=5.)])],
        no_double_box='no photo shows two tracks in one box; where two tracks run side by side lay two single boxes, 4.76 m apart or more',
        open=dict(piece='TrackOpenBend', bed=[R((y, Z(z))) for y, z in SHOULDER], fence='TrackFenceBend', walls='CuttingWallBend, 2.4 m or more from the middle of the track'), portal=dict(piece='PortalPair', sure='photo, metro.gov.az station 24 picture 3', tracks_apart=2*PY, holes=[-PY, PY], front_half=PHALF, top=Z(PTOP), for_kinds=['round', 'ribs'], note='x = 0 of the piece meets the end of both tunnels'),
        track=dict(piece='TrackBend', short='TrackShort', purple_line='TrackNewBend', purple_line_short='TrackNewShort', open='TrackOpenBend'), bend=dict(length=L, cut_every=STEP, note='both ends of a ...Bend are equal corner by corner: bend it by moving every corner along the curve, x becomes the way along it'))


def write(home):
    train = json.load(open(os.path.join(home, '..', 'metro-train', 'pieces.json'))); q = numbers(train); f = lambda v: json.dumps(v, ensure_ascii=False)
    with open(os.path.join(home, 'track.json'), 'w') as o: o.write('{' + ',\n '.join(f'{f(k)}: ' + ('[\n  ' + ',\n  '.join(f(e) for e in v) + ']' if k == 'kinds' else f(v)) for k, v in q.items()) + '}\n')
