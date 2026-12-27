"""All pieces of Baku's road tunnels and pedestrian underpasses, in one go:
blender -b --factory-startup --python-exit-code 1 -P tunnels/build.py -- out=<dir>/Tunnels.glb
Also writes tunnels/pieces.json. What each piece is for and how to lay it: README.md."""
import bpy, json, os, sys, tempfile, time
import numpy as np
from math import cos, sin, pi
from mathutils import Vector
from mathutils.geometry import tessellate_polygon
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'kit')]
import textures
from yard import Piece, write
from glb import options

HIGH = 5.2                      # from the road to the underside of the roof
L = 5.
PAINT = dict(blue=(.27, .47, .50), orange=(.62, .29, .11), green=(.15, .27, .20), yellow=(.68, .47, .20))
PIECES = []


def piece(*a, **k): p = Piece(*a, **k); PIECES.append(p); return p


def grime(seed, foot, top, amp=.10, tint=1., long=L, low=.30, high=.16):
    """Dirt at the foot, soot below the roof, and spots that fade out at both ends, so that any two lengths meet."""
    r = np.random.default_rng(seed); a, b, c = r.normal(0, .5, 5), r.uniform(0, 6.3, 5), r.uniform(-1.2, 1.2, 5); tint = np.asarray(tint, float)
    def col(p):
        x, z = p[0]/long, p[2]; n = sum(a[i]*sin(2*pi*(i + 1)*x + b[i] + c[i]*z) for i in range(5))*max(0., 1 - (2*x)**4)
        return tint*float(np.clip(.94 + amp*n - low*np.exp(-max(z - foot, 0)/.45) - high*np.exp(-max(top - z, 0)/.4), .2, 1))
    return col


def cap(p, line, x, side, mat, col=1.):
    """Closes the end of a strip that ran along x. side 1: looks to +x."""
    for t in tessellate_polygon([[Vector((y, z, 0)) for y, z in line]]):
        q = [(x, *line[i]) for i in t]; up = np.cross(np.subtract(q[1], q[0]), np.subtract(q[2], q[0]))[0]; p.face(q if up*side > 0 else q[::-1], mat, col)


# ------------------------------------------------------------------ inside walls
FEET = dict(walk=[(-.75, -.3), (-.75, .22), (-.71, .25)], barrier=[(-.72, -.3), (-.72, .10), (-.60, .28), (-.50, .82), (-.45, .87)], ledge=[(y - .55, z) for y, z in [(-.72, -.3), (-.72, .10), (-.60, .28), (-.50, .82), (-.45, .87)]], pave=[(-1.5, -.3), (-1.5, .12), (-1.47, .15)])


def wall(name, kind, what, seed=1, hole=None, paint=('blue', 'blue'), **more):
    foot = 'barrier' if kind in ('Metal', 'Warm') else 'ledge' if kind == 'Columns' else 'pave' if kind == 'Concrete' else 'walk'; F = FEET[foot]; z0 = F[-1][1]; ledge = -F[0][0]
    p = piece(name, what, L, 400, hit=[dict(size=[L, round(ledge, 2), round(z0 + .3, 2)], middle=[0, round(-ledge/2, 3), round(z0/2 - .15, 3)]), dict(size=[L, .5, 5.5], middle=[0, .25, 2.45])], kind='wall', like=more.pop('like', None), **more)
    con, xs = grime(seed + 40, -9, 5.4, .08), [-2.5, -1.25, 0, 1.25, 2.5]; soft = (3,) if foot in ('barrier', 'ledge') else (1,)
    if hole: a, b, h = hole; h += z0; xs = sorted({-2.5, -1.6, a, b, 1.6, 2.5})
    if kind in ('Panel', 'Tile'):
        mat = dict(Panel='Enamel', Tile='Tile')[kind]; yf = -.05; dark = (.05, .06, .07) if kind == 'Panel' else (.10, .055, .03); up = [(yf, z0), (yf, .90), (0, .90), (0, 1.6), (0, 2.6), (0, 4.65), (.06, 4.65), (.06, 5.25)]
        mats, cols = [mat, '+steel', mat, mat, mat, 'Concrete', 'Concrete'], [grime(seed, z0, 9, .02, dark, low=.1), .7] + [grime(seed, .7, 4.8, .10)]*3 + [.4, con]; cut = (0, 1, 2, 3)
    elif kind == 'Metal': yf = 0.; up = [(0, z0), (0, .95), (-.05, .95), (-.05, 4.62), (.06, 4.62), (.06, 5.25)]; mats, cols = ['Concrete', '+zinc', None, '+zinc', 'Concrete'], [.5, .6, 1, .6, con]; cut = (0, 1, 2)
    elif kind == 'Relief':      # cast panels, a flat strip under the roof
        yf = 0.; up = [(0, z0), (0, 1.0), (0, 2.6), (0, 5.0), (-.85, 5.0), (-.85, 5.25)]; g = grime(seed, z0, 5.2, .07, .92); mats, cols = ['Relief']*3 + ['+zinc']*2, [g]*3 + [.95, .9]; cut = (0, 1)
    elif kind == 'Warm':        # stone slabs over a dark green band, slanting corner under the roof
        yf = -.04; up = [(yf, z0), (yf, 1.5), (0, 1.5), (0, 3.22), (0, 4.2), (-.95, 5.15), (-.95, 5.25)]; g, d = grime(seed, 1.2, 9, .06, (.78, .57, .42), low=.12), grime(seed, z0, 9, .05, (.085, .13, .11), low=.2); mats, cols = ['Marble']*5 + ['+zinc'], [d, .4, g, g, lambda q: .86*g(q), .6]; cut = (0, 1, 2)
    elif kind == 'Concrete': yf = 0.; up = [(0, z0), (0, .7), (0, 2.5), (0, 4.9), (0, 5.25)]; g = grime(seed, z0, 5.0, .10); mats, cols = 'Concrete', [g]*4; cut = (0, 1)
    else:                       # boards of concrete behind the columns
        yf = 0.; up = [(0, z0)]; cols = []; g = grime(seed, z0, 4.9, .08, .62)
        for z in np.arange(1.45, 5.2, .62): up += [(0, z - .03), (.035, z), (0, z + .03)]; cols += [g, .22, .3]
        up += [(0, 5.25)]; cols += [g]; mats, xs = 'Concrete', [-2.5, 0, 2.5]; cut = ()
    n = len(F); line = F + up; mats = ['Concrete']*n + ([mats]*(len(up) - 1) if isinstance(mats, str) else mats); base = grime(seed + 9, -.2, 9, .06, low=.22); cols = [base]*(n - 1) + [lambda q: base(q)*(.62 if q[1] > yf - .01 else .95)] + cols
    skip = {(j, n + i) for j in range(len(xs) - 1) for i in cut if hole and a - .01 < xs[j] < b - .01}; p.strip('x', line, xs, mats, cols, skip, soft, shift=(0, -.90))
    if kind == 'Metal':         # two paints that meet in a slanting line
        rows = [.95, 1.5, 3.22, 4.0, 4.62]; m = (lambda z: (1 if seed % 2 else -1)*1.1*(z - 2.8)/1.8); cA, cB = (grime(seed + i, .75, 4.75, .07, PAINT[k], low=.22, high=.2) for i, k in enumerate(paint))
        for z, u in zip(rows, rows[1:]):
            if hole:
                for s, t in zip(xs, xs[1:]):
                    if not (a - .01 < s < b - .01 and u < h + .01): p.face([(s, -.05, z), (t, -.05, z), (t, -.05, u), (s, -.05, u)], 'Corrugated', cA)
                continue
            q, r = m(z), m(u)
            for s, t, v, w, c in ((-2.5, -1.25, -1.25, -2.5, cA), (-1.25, q, r, -1.25, cA), (q, 1.25, 1.25, r, cB), (1.25, 2.5, 2.5, 1.25, cB)): p.face([(s, -.05, z), (t, -.05, z), (t if t in (-1.25, 1.25, 2.5) else v, -.05, u), (s if s in (-2.5, -1.25, 1.25) else w, -.05, u)], 'Corrugated', c)
    if kind == 'Columns':
        p.box((-2.5, -.95, 4.55), (2.5, 0, 5.25), 'Concrete', 'x-x+y+z+', con); C = [(-1.25, -.62), (1.25, -.62)]
        for c in C: p.tube((*c, z0), (*c, z0 + .16), .33, 12, 'Concrete', .5); p.tube((*c, z0 + .16), (*c, z0 + .20), .33, 12, 'Concrete', .6, r2=.27); p.tube((*c, z0 + .20), (*c, 4.55), .27, 12, 'Concrete', lambda q: .92 if q[2] < 2 else .7)
    elif kind not in ('Relief', 'Warm'):      # cable tray
        yb = .06 if kind != 'Concrete' else 0.; p.box((-2.5, -.24, 4.80), (2.5, yb, 4.86), '+zinc', 'x-x+y+z+', .8); p.spot([(-2.5, -.21, 4.86), (2.5, -.21, 4.86), (2.5, -.21, 4.95), (-2.5, -.21, 4.95)], 'cables'); p.plain([(-2.5, -.21, 4.95), (2.5, -.21, 4.95), (2.5, yb, 4.95), (-2.5, yb, 4.95)], 'dark'); p.plain([(-2.5, -.24, 4.86), (2.5, -.24, 4.86), (2.5, -.21, 4.86), (-2.5, -.21, 4.86)], 'zinc')
    if kind == 'Concrete':      # the seats of the beams
        for x in (-2, -1, 0, 1, 2): p.box((x - .19, -.16, 5.02), (x + .19, 0, 5.24), 'Concrete', 'y+z+', .8)
    if hole:
        deep = .58 if more['inside'] == 'sos' else .30; d = .1; y1 = .1
        for lo, hi, s in (((a - d, -.11, z0), (a, y1, h + d), 'y+z-'), ((b, -.11, z0), (b + d, y1, h + d), 'y+z-'), ((a, -.11, h), (b, y1, h + d), 'y+x-x+')): p.box(lo, hi, '+orange' if more['inside'] == 'sos' else '+zinc', s)
        w = 'Concrete'; p.face([(a, yf, z0), (b, yf, z0), (b, deep, z0), (a, deep, z0)], w, .55); p.face([(a, y1, z0), (a, deep, z0), (a, deep, h), (a, y1, h)], w, .8); p.face([(b, deep, z0), (b, y1, z0), (b, y1, h), (b, deep, h)], w, .8); p.face([(a, deep, h), (b, deep, h), (b, y1, h), (a, y1, h)], w, .5)
        if more['inside'] == 'sos':
            p.face([(a, deep, z0), (b, deep, z0), (b, deep, h), (a, deep, h)], w, .85); p.box((-.85, deep - .22, z0 + .85), (-.15, deep, z0 + 1.95), '+orange', 'y+', spots={'y-': 'sos'}); p.box((.2, deep - .22, z0 + .85), (.8, deep, z0 + 1.95), '+red', 'y+', spots={'y-': 'fire'})
            p.box((-.45, -.16, h + .22), (.45, yf, h + .67), '+dark', 'y+', spots={'y-': 'away'})
        else:
            p.spot([(a, deep, z0), (b, deep, z0), (b, deep, h), (a, deep, h)], 'door'); p.box((-.55, -.18, h + .2), (.55, yf, h + .75), '+dark', 'y+', spots={'y-': 'exit'}); p.box((b + .3, -.80, h + .1), (b + .36, yf, h + .48), '+dark', 'y+', spots={'x-': 'exit', 'x+': 'exit'})
    return p


def walls():
    for i, v in enumerate('ABC'): wall('WallPanel' + v, 'Panel', 'light enamel panels over a dark band, raised kerb walk, cable tray', 10 + i, like='WallPanelA')
    order = ['blue', 'orange', 'green', 'yellow']
    for i, v in enumerate('ABCD'): wall('WallMetal' + v, 'Metal', f'ribbed sheet metal in the paint {order[i]} that turns to {order[(i + 1) % 4]}, high barrier; lay A B C D A ...', 20 + i, paint=(order[i], order[(i + 1) % 4]), follow='WallMetal' + 'BCDA'[i])
    for i, v in enumerate('AB'): wall('WallColumns' + v, 'Columns', 'side towards the other direction: round columns on a high barrier before boarded concrete', 30 + i, like='WallColumnsA')
    for i, v in enumerate('ABC'): wall('WallConcrete' + v, 'Concrete', 'cast concrete with the seats of the roof beams, low kerb and a walk of 1.5 m', 50 + i, like='WallConcreteA')
    for i, v in enumerate('AB'): wall('WallTile' + v, 'Tile', 'small glazed tiles, brown band at the foot, raised kerb walk, cable tray', 60 + i, like='WallTileA')
    for i, v in enumerate('AB'): wall('WallRelief' + v, 'Relief', 'cast grey panels with upright bars and small pyramids, as in the tunnels of 2014, kerb walk, light strip under the roof', 100 + i, like='WallReliefA')
    for i, v in enumerate('AB'): wall('WallWarm' + v, 'Warm', 'sand coloured stone slabs over a dark green band, high barrier, slanting corner under the roof', 110 + i, like='WallWarmA')
    for i, k in enumerate(('Panel', 'Metal', 'Concrete', 'Tile', 'Relief', 'Warm')):
        end = 'Wall' + k + ('A' if k != 'Metal' else 'D'); extra = dict(follow='WallMetalA', after='WallMetalD') if k == 'Metal' else dict(like=end)
        wall('Niche' + k, k, f'length of Wall{k} with the niche of the emergency telephone and the extinguisher, one every 50 m; do not stretch', 70 + i, (-1.05, 1.05, 2.35), inside='sos', **extra)
        wall('Exit' + k, k, f'length of Wall{k} with an emergency exit and its green signs; do not stretch', 80 + i, (-.75, .75, 2.35), inside='door', **extra)
    # what closes the kerb in front of the portal; Left lies left of the row as one looks at its front, Right on the right
    for name, foot, what in (('EndWalk', 'walk', 'the raised kerb walk sinks into the road'), ('EndBarrier', 'barrier', 'the high barrier of WallMetal, WallWarm and RampFoot sinks into the road'), ('EndLedge', 'ledge', 'the wide high barrier of WallColumns sinks into the road')):
        F = FEET[foot] + [(0, FEET[foot][-1][1])]; z0 = F[-1][1]; S = [(-1, .02), (-.8, .5 if foot == 'walk' else .28), (1, 1.)]; n = len(F) - 1; Y0 = F[0][0] if foot != 'ledge' else F[0][0]
        for side, k in (('Left', 1), ('Right', -1)):
            p = piece(name + side, f'{what}; closes the {side.lower()} end of a row, its high end at x = {k}', 2., 120, kind='wall', hit=[dict(size=[1.2, -Y0, round(z0 + .3, 2)], middle=[.4*k, Y0/2, round(z0/2 - .15, 3)])]); put = lambda q, c: p.face([(k*x, y, z) for x, y, z in q][::k], 'Concrete', c)
            for (x, f), (u, g) in zip(S, S[1:]):
                for a, b in zip(F, F[1:]):
                    h = lambda q, f: q[1]*f if q[1] > 0 else q[1]; y = lambda q, f: q[0]*(.7 + .3*f); put([(x, y(a, f), h(a, f)), (u, y(a, g), h(a, g)), (u, y(b, g), h(b, g)), (x, y(b, f), h(b, f))], lambda q: .9 if q[2] > .05 else .7)
                put([(u, 0, -.3), (x, 0, -.3), (x, 0, z0*f), (u, 0, z0*g)], .8)
            x, f = S[0]; q = [(x, (.7 + .3*f)*a, b*f if b > 0 else b) for a, b in F] + [(x, 0, -.3)]
            for i in range(1, len(q) - 1): put([q[0], q[i + 1], q[i]], .7)


# ------------------------------------------------------------------ ceiling and what hangs there
def flat_ceiling(w):
    h = w/2 + .3
    p = piece(f'CeilingFlat{w}', f'flat panels between two concrete edges, for an opening of {w} m', L, 400, kind='ceiling', wide=w); e = {8: 1.5, 11: 1.75, 13: 1.5, 15: 2.5}[w]; k = h - e; g = grime(90 + w, -99, 99, .09); inner = grime(93 + w, -99, 99, .08, .92)
    p.strip('x', [(h, 0), (k + .06, 0), (k, .14), (k - .5, .14), (-k + .5, .14), (-k, .14), (-k - .06, 0), (-h, 0)], [-2.5, -1.25, 0, 1.25, 2.5], ['Concrete', '+zinc', 'Enamel', 'Enamel', 'Enamel', '+zinc', 'Concrete'], [lambda q: .72*g(q), .6, lambda q: .9*inner(q), inner, lambda q: .9*inner(q), .6, lambda q: .72*g(q)], shift=(0, (k % 1.25)))
    for y in ((-1.25, 1.25) if w > 12 else (0,)): p.box((-2.5, y - .11, .06), (2.5, y + .11, .15), '+zinc', 'x-x+z+', .85)


def ceilings():
    for w in (8, 11, 15):
        h = w/2 + .3; ys = [-h, -h + 1.4, h - 1.4, h]
        p = piece(f'CeilingBeams{w}', f'concrete beams side by side with dark gaps, for an opening of {w} m', L, 400, kind='ceiling', wide=w); line = [(-2.5, .5)]; cols = []; dark = lambda k: (lambda q: k*(.62 if abs(q[1]) > w/2 - .5 else 1.))
        for i in range(5): a = i - 2.5; line += [(a + .16, .5), (a + .16, .04), (a + .20, 0), (a + .80, 0), (a + .84, .04), (a + .84, .5)]; cols += [dark(.10), dark(.40), dark(.70), dark(.82 + .05*sin(i*2.3)), dark(.70), dark(.40)]
        p.strip('y', line + [(2.5, .5)], ys, 'Concrete', cols + [dark(.10)])
        for a, b in zip([-2.5] + [i - 1.66 for i in range(5)], [i - 2.34 for i in range(5)] + [2.5]): p.face([(a, h, 0), (b, h, 0), (b, h, .5), (a, h, .5)], 'Concrete', .12); p.face([(b, -h, 0), (a, -h, 0), (a, -h, .5), (b, -h, .5)], 'Concrete', .12)
        flat_ceiling(w)
    flat_ceiling(13)
    p = piece('LampsLong', 'two long lamps on a conduit; one row on each side, 0.9 m from the wall', L, 400, kind='hang'); p.box((-2.5, -.05, -.05), (2.5, .05, .02), '+zinc', 'x-x+z+', .7)
    for x in (-1.25, 1.25):
        a, b = x - .72, x + .72; line = [(.15, -.10), (.17, -.22), (.12, -.255), (-.12, -.255), (-.17, -.22), (-.15, -.10), (.15, -.10)][::1]; p.strip('x', line, [a, b], ['+zinc', '+zinc', 'Glow', '+zinc', '+zinc', '+zinc'], [.9, .9, 1, .9, .9, .6]); [cap(p, line[:-1], q, s, '+x') if 0 else [p.plain([(q, *line[i]) for i in t], 'zinc', .8) for t in ([(0, 5, 4, 1), (1, 4, 3, 2)] if s > 0 else [(1, 4, 5, 0), (2, 3, 4, 1)])] for q, s in ((a, -1), (b, 1))]
        for q in (-.5, .5): p.box((x + q - .03, -.04, -.10), (x + q + .03, .04, -.05), '+zinc', 'z+z-', .7)
    p = piece('LampsStrip', 'flat light strip 0.8 m wide with two round lamps, runs below the beams along the road; two to four rows', L, 100, kind='hang'); p.strip('x', [(.4, .02), (.4, -.12), (-.4, -.12), (-.4, .02)], [-2.5, 2.5], '+white', [.6, .8, .6])
    for x in (-1.25, 1.25): T = [2*pi*(i + .5)/10 for i in range(10)]; p.face([(x + .11*cos(t), -.11*sin(t), -.126) for t in T], 'Glow'); p.tube((x, 0, -.12), (x, 0, -.126), .11, 10, '+steel')
    p = piece('LampsSquare', 'one square lamp in 5 m, in the gap between two beams; two rows, a quarter of the width from each wall', L, 100, kind='hang', alone=True); p.box((-.3, -.3, -.03), (.3, .3, .22), '+zinc', 'z-z+', .8); s, t = .3, .25
    for a, b in (((-s, -s), (s, -s)), ((s, -s), (s, s)), ((s, s), (-s, s)), ((-s, s), (-s, -s))): p.plain([(*b, -.03), (*a, -.03), (a[0]*t/s, a[1]*t/s, -.015), (b[0]*t/s, b[1]*t/s, -.015)], 'zinc', .9)
    p.face([(-t, t, -.015), (t, t, -.015), (t, -t, -.015), (-t, -t, -.015)], 'Glow'); p.plain([(-s, -s, .22), (s, -s, .22), (s, s, .22), (-s, s, .22)], 'zinc', .5)
    p = piece('JetFans', 'a pair of jet fans that blow along the road, 4.55 m stay free below them', 3.4, 400, kind='hang', alone=True)
    for y in (-.42, .42):
        z = -.34; r = .29; p.tube((-1.5, y, z), (1.5, y, z), r, 12, '+zinc')
        for s in (-1, 1):
            p.tube((s*1.5, y, z), (s*1.62, y, z), r, 12, '+zinc', .8, r2=r + .02); p.tube((s*1.62, y, z), (s*1.5, y, z), r + .02, 12, '+dark', .9, r2=r - .05, inside=True); T = [2*pi*(i + .5)/8 for i in range(8)]; q = [(s*1.5, y - s*(r - .03)*cos(t), z + (r - .03)*sin(t)) for t in T]; x0, y0, x1, y1 = np.array(textures.SPOTS['fan'])/1024
            p.face(q[::-1], 'Fittings', 1., [((x0 + x1)/2 + cos(t)*(x1 - x0)*.47, (y0 + y1)/2 + sin(t)*(y1 - y0)*.47) for t in T][::-1])
        for x in (-.9, .9): p.box((x - .05, y - .2, -.08), (x + .05, y + .2, .02), '+zinc', 'z+', .6)
    p = piece('LaneSigns', 'signs above two lanes 3.5 m apart: green arrow and red cross; the front faces the driver', None, 200, kind='sign')
    for x, k in ((-1.75, 'g'), (1.75, 'r')):
        p.box((x - .32, -.09, -.66), (x + .32, .09, -.03), '+dark', 'z+'); p.box((x - .32, -.25, -.05), (x + .32, -.09, -.03), '+dark', 'y+'); p.box((x - .2, -.03, -.03), (x + .2, .03, .02), '+zinc', 'z+z-'); y, c = -.10, -.35; put = lambda q, col: p.face([(x + a, y, c + b) for a, b in q], 'GlowSign', col)
        p.plain([(x - .32, -.09, -.03), (x + .32, -.09, -.03), (x + .32, .09, -.03), (x - .32, .09, -.03)], 'dark')
        if k == 'g': G = (.02, .95, .22); put([(-.05, -.02), (.05, -.02), (.05, .23), (-.05, .23)], G); put([(-.17, -.02), (0, -.24), (.17, -.02)], G)
        else:
            R = (1., .03, .02); e, f = .05, .22; put([(-e, 0), (0, -e), (e, 0), (0, e)], R)
            for i in range(4): t = pi/2*i; q = lambda a, b: (a*cos(t) - b*sin(t), a*sin(t) + b*cos(t)); put([q(0, e), q(e, 0), q(f, f - e), q(f - e, f)][::-1] if 0 else [q(e, 0), q(f, f - e), q(f - e, f), q(0, e)], R)


# ------------------------------------------------------------------ between the two directions
def middle():
    con = grime(7, 0, 5.3, .07); B = [(-.62, -.3), (-.62, .10), (-.50, .28), (-.40, .82), (-.36, .87)]
    p = piece('MiddlePillars', 'open row between the two directions: one pillar in 5 m on a barrier, beam on top', L, 400, kind='middle', hit=[dict(size=[L, 1.24, 1.17], middle=[0, 0, .285]), dict(size=[.7, .6, 4.4], middle=[0, 0, 3.05])]); line = B + [(-y, z) for y, z in B[::-1]]; p.strip('x', line, [-2.5, 0, 2.5], 'Concrete', con, soft=(3, 5))
    a, b, c = .35, .27, .06; Q = [(-a + c, -b), (a - c, -b), (a, -b + c), (a, b - c), (a - c, b), (-a + c, b), (-a, b - c), (-a, -b + c), (-a + c, -b)]; p.strip('z', Q, [.87, 1.3, 4.6], 'Concrete', lambda q: .6 if q[2] < 1 else .72 if q[2] > 4 else .92, soft=(1, 3, 5, 7))
    p.strip('x', [(.36, 5.25), (.36, 4.65), (.31, 4.6), (-.31, 4.6), (-.36, 4.65), (-.36, 5.25)], [-2.5, 0, 2.5], 'Concrete', .72, soft=(1, 3))
    p = piece('MiddleFlared', 'pillars with a head that widens towards both roads, sand coloured slabs with a green foot, one in 5 m', L, 400, kind='middle', hit=[dict(size=[L, 1.24, 1.17], middle=[0, 0, .285]), dict(size=[1.1, .8, 4.4], middle=[0, 0, 3.05])]); p.strip('x', B + [(-y, z) for y, z in B[::-1]], [-2.5, 0, 2.5], 'Concrete', con, soft=(3, 5)); a = .5; warm, green = (.74, .54, .40), (.085, .13, .11)
    for s in (-1, 1):
        up = [(.34, .87), (.34, 1.5), (.32, 1.5), (.32, 3.9), (.95, 4.75), (.95, 5.25)]
        for (y, z), (u, v) in zip(up, up[1:]): q = [(-a, -y, z), (a, -y, z), (a, -u, v), (-a, -u, v)]; q = q if s < 0 else [(-x, -y_, z_) for x, y_, z_ in q]; p.face(q, 'Marble', green if v <= 1.5 else np.multiply(warm, .85 if v > 4 else 1.))
        for z, v, y, u, c in ((.87, 1.5, .34, .34, green), (1.5, 3.9, .32, .32, warm), (3.9, 4.75, .32, .95, np.multiply(warm, .85)), (4.75, 5.25, .95, .95, np.multiply(warm, .75))): q = [(a, -y, z), (a, y, z), (a, u, v), (a, -u, v)]; p.face(q if s > 0 else [(-x, -y_, z_) for x, y_, z_ in q], 'Marble', c)
    p = piece('MiddleWall', 'wall between the two directions with an opening of 2.6 m in 5 m', L, 400, kind='middle', hit=[dict(size=[L, 1.24, 1.17], middle=[0, 0, .285]), dict(size=[L, .6, 4.4], middle=[0, 0, 3.05])]); Z = [.87, 1.45, 3.75, 4.2, 5.25]; xs = [-2.5, -1.3, -.9, .9, 1.3, 2.5]; f = .28
    p.strip('x', B + [(-f, z) for z in Z], xs, 'Concrete', con, {(j, len(B) + i) for i in (1,) for j in (1, 2, 3)} | {(j, len(B) + 2) for j in (1, 2, 3)}, soft=(3,)); p.strip('x', [(f, z) for z in Z[::-1]] + [(-y, z) for y, z in B[::-1]], xs, 'Concrete', con, {(j, i) for i in (1, 2) for j in (1, 2, 3)}, soft=(5,))
    O = [(-1.3, 1.45), (1.3, 1.45), (1.3, 3.75), (.9, 4.2), (-.9, 4.2), (-1.3, 3.75), (-1.3, 1.45)]
    for (x, z), (u, v) in zip(O, O[1:]): p.face([(x, -f, z), (u, -f, v), (u, f, v), (x, f, z)], 'Concrete', .75 if z < 2 else .5)
    for s in (-1, 1):
        for y, k in ((-f, 1), (f, -1)): p.face([(s*1.3, y, 3.75), (s*1.3, y, 4.2), (s*.9, y, 4.2)][::s*k], 'Concrete', .8)


# ------------------------------------------------------------------ iron and stone rail
def bend(q, n=5):
    """A bar bent softly through the points (Catmull-Rom)."""
    q = [q[0]] + list(q) + [q[-1]]; out = []
    for a, b, c, d in zip(q, q[1:], q[2:], q[3:]):
        for i in range(n):
            t = i/n; out.append(tuple(.5*(2*b[k] + (c[k] - a[k])*t + (2*a[k] - 5*b[k] + 4*c[k] - d[k])*t*t + (3*b[k] - a[k] - 3*c[k] + d[k])*t**3) for k in (0, 1)))
    return out + [q[-2]]


def rail(p, x0, x1, z, bays, y=0., posts='all', high=.95, fine=1.):
    """Stone posts with balls and iron scrolls between them, as above the ramps of 2007. fine: 1 at eye level, less for a rail high over a portal."""
    d = (x1 - x0)/bays; turns = round(16*fine); circle = lambda x, h, r, n=round(20*fine), a=0., b=2*pi: [(x + r*cos(a + (b - a)*i/n), z + h + r*sin(a + (b - a)*i/n)) for i in range(n + 1)]
    X = [x0 + i*d for i in range(bays + 1)] if posts == 'all' else [x0 + (i + .5)*d for i in range(bays)]
    for h, w in ((.10, .035), (.66, .025), (.82, .05)): p.iron([(x0, z + h), (x1, z + h)], w, .03, y, ends=False)
    for i in range(bays):
        m = x0 + (i + .5)*d if posts == 'all' else x0 + i*d; k = [m] if posts == 'all' else [m, m + d]
        for s in (-1, 1):
            c = (m if posts == 'all' or s > 0 else m + d) + s*.3; p.iron(circle(c, .38, .26), .03, .02, y, flat=True); t = 1 if s > 0 else -1
            p.iron([(c + t*.17*cos(q)*(1 - .6/(turns - 1)*j), z + .38 + .17*sin(q)*(1 - .6/(turns - 1)*j)) for j, q in enumerate(np.linspace(-1.2, 4.2, turns))], .028, .02, y, flat=True)
            if d > 1.7: e = c + s*.45; p.iron(bend([(e - s*.13, z + .10), (e + s*.08, z + .28), (e - s*.06, z + .48), (e + s*.12, z + .66)], round(5*fine)), .028, .02, y, flat=True)
            p.iron([(c, z + .12), (c, z + .64)], .018, .018, y, ends=False)
    for x in X:
        a = .11; p.box((x - a, y - a, z - .02), (x + a, y + a, z + high), 'Stone', 'z+', lambda q: .72 if q[2] < z + .1 else .95); p.box((x - a - .03, y - a - .03, z + high), (x + a + .03, y + a + .03, z + high + .06), 'Stone', ''); p.ball((x, y, z + high + .15), .105, 'Stone', .95, 8, 4, .5)


def wings():
    top = 3.; how = 'top edge at 3.0 m; to stretch: see README'
    for name, mat, what in (('WingRibbed', 'Ribbed', 'broken ribs, sand coloured, joints every 1.25 m'), ('WingStone', 'Stone', 'sawn limestone'), ('WingConcrete', 'Concrete', 'cast concrete'), ('WingRough', 'Roughcast', 'rough cream plaster with smooth strips'), ('WingRelief', 'Relief', 'cast panels with bars and small pyramids, as WallRelief')):
        p = piece(name, f'wall beside the ramp, {what}; {how}', L, 200, kind='wing', stretch=dict(rest=top, least=.5, most=6.), hit=[dict(size=[L, .4, 3.3], middle=[0, .2, 1.35])]); g = lambda q: .62 if q[2] < 0 else .97 if q[2] < 2.5 else .80
        J = [(-2.5, 0)] + [q for x in (-1.875, -.625, .625, 1.875) for q in ((x - .025, 0), (x, .04), (x + .025, 0))] + [(2.5, 0)]; p.strip('z', J, [-3., -.3, top - .5, top - .2], mat, [g if i % 3 == 0 else .45 for i in range(len(J) - 1)])
        cm = dict(Concrete='Concrete', Relief='Concrete', Roughcast='Roughcast').get(mat, 'Stone'); p.strip('x', [(.4, top - .2), (-.07, top - .2), (-.07, top - .03), (-.04, top), (.40, top)][0:], [-2.5, 0, 2.5], cm, [.5, .9, .95, .95], soft=(2,)); p.strip('x', [(.40, top), (.40, -.3)], [-2.5, 2.5], cm, .8)
        p.face([(-2.5, 0, top - .2), (2.5, 0, top - .2), (2.5, 0, top - .2), (-2.5, 0, top - .2)], cm)
        p = piece('End' + name, f'post that closes the row of {name}, 0.5 m wide; {how}', None, 60, kind='wing', stretch=dict(rest=top, least=.5, most=6.), hit=[dict(size=[.5, .55, 3.3], middle=[0, .175, 1.35])]); a, b, c, d = -.25, .25, -.1, .45
        for lo, hi in ((-3., -.3), (-.3, top - .2)): p.box((a, c, lo), (b, d, hi), mat, 'z+z-', g)
        p.box((a - .05, c - .05, top - .2), (b + .05, d + .05, top), cm, '', .92)
    p = piece('RampFoot', 'concrete barrier at the foot of WingRibbed, ends as the barrier of WallMetal', L, 60, kind='wall', hit=[dict(size=[L, .72, 1.17], middle=[0, -.36, .285])]); F = FEET['barrier']; base = grime(29, -.2, 9, .06, low=.22); p.strip('x', F + [(0, .87)], [-2.5, -1.25, 0, 1.25, 2.5], 'Concrete', base, soft=(3,)); r = .06
    x, z = 0., .20; y = lambda z: -.72 + (z - .10)*(.12/.18) - .006; p.plain([(x + r*cos(t), y(z + r*sin(t)), z + r*sin(t)) for t in [2*pi*i/8 for i in range(8)]], 'dark', .4)
    p = piece('RampRail', 'stone posts with balls and iron scrolls, stands on the cap of a wing wall or on the edge of the street above', L, 2200, kind='rail', hit=[dict(size=[L, .25, 1.1], middle=[0, 0, .55])]); rail(p, -2.5, 2.5, 0., 2, posts='middle')


# ------------------------------------------------------------------ portals
def lintel(p, line, x0, x1, mats, cols, n=4, closed=True):
    p.strip('x', line, list(np.linspace(x0, x1, n + 1)), mats, cols)
    if closed: k = mats if isinstance(mats, str) else mats[2]; cap(p, line, x0, -1, k, .85); cap(p, line, x1, 1, k, .85)


def pier(p, a, b, y0, mat, col, z1=HIGH, deep=1., skip='', low=-3.):
    for lo, hi in ((low, 0), (0, .9), (.9, z1)): p.box((a, y0, lo), (b, deep, hi), mat, 'z-z+y+' + skip, col)


def drops(k=1., top=HIGH, long=.5):
    """Dark streaks below the cap."""
    return lambda q: k*(1. - .28*max(0., 1 - abs(top - q[2])/long) - (.25 if q[2] < .1 else 0))


def portals():
    for w in (8, 11, 15):
        o, e = w/2, w/2 + .6; hit = [dict(size=[.6, 1.2, 8.2], middle=[s*(o + .3), .4, 1.1]) for s in (-1, 1)] + [dict(size=[w + 1.2, 1.2, 1.], middle=[0, .4, 5.72])]; common = dict(kind='portal', wide=w, depth=1., hit=hit)
        p = piece(f'PortalStone{w}', f'limestone front with piers, cap and iron rail, for an opening of {w} m', None, 3000, **common); n = round(w/2.5)
        lintel(p, [(1., HIGH), (0, HIGH), (0, 5.42), (-.05, 5.42), (-.05, 5.92), (-.13, 5.98), (-.22, 6.04), (-.22, 6.20), (-.19, 6.23), (.45, 6.23), (.45, 5.7), (1., 5.7)], -e, e, 'Stone', [.45, .9, .6, lambda q: .74 if q[2] > 5.8 else .97, .6, .75, 1, 1, .85, .7, .5], n)
        for s in (-1, 1):
            a, b = sorted((s*o, s*e)); pier(p, a, b, -.16, 'Stone', drops(.96)); p.box((a - .04, -.21, -.3), (b + .04, .6, .75), 'Stone', 'z-', .72); p.box((a - .04, -.22, 4.78), (b + .04, .6, 5.38), 'Stone', '', .95); p.box((a + .13, -.20, 1.1), (b - .13, -.16, 4.5), 'Stone', 'y+', drops(1., 4.5)); p.box((a + .1, -.27, 4.86), (b - .1, -.22, 5.3), 'Stone', 'y+', 1.)
        p.box((-.42, -.28, 5.2), (.42, 0, 6.04), 'Stone', 'y+z+', .97); p.box((-.30, -.33, 5.32), (.30, -.28, 5.9), 'Stone', 'y+', 1.); rail(p, -e + .11, e - .11, 6.23, max(3, round(w/2.3)), .12, fine=.6)
        p = piece(f'PortalConcrete{w}', f'smooth concrete beam with a glass rail, for an opening of {w} m', None, 3000, **common); lintel(p, [(1., HIGH), (.06, HIGH), (0., 5.23), (0., 5.3), (0, 6.32), (.03, 6.35), (.45, 6.35), (.45, 5.7), (1., 5.7)], -e, e, 'Concrete', [.45, .7, .85, lambda q: .86 if q[2] > 6 else .98, .95, 1, .8, .5], n)
        for s in (-1, 1): a, b = sorted((s*o, s*e)); pier(p, a, b, .10, 'Concrete', drops(.95))
        m = round((2*e)/1.5); d = 2*e/m
        for i in range(m): x = -e + i*d; p.box((x + .02, .14, 6.40), (x + d - .02, .16, 7.36), 'Glass'); [p.box((x + q - .03, .11, 6.34), (x + q + .03, .19, 6.52), '+steel', 'z-') for q in (d*.25, d*.75)]
        p.tube((-e, .15, 7.38), (e, .15, 7.38), .03, 6, '+steel', caps=(True, True))
        p = piece(f'PortalMetal{w}', f'light metal panels with a blue line, for an opening of {w} m', None, 3000, **common); lintel(p, [(1., HIGH), (-.12, HIGH), (-.12, 5.50), (-.12, 6.75), (-.12, 6.82), (.3, 6.82), (.3, 5.7), (1., 5.7)], -e, e, ['Concrete', 'Enamel', 'Enamel', '+zinc', '+zinc', '+zinc', 'Concrete'], [.45, (.05, .17, .36), lambda q: .86 if q[2] > 6.5 else .97, 1, 1, .7, .5], n)
        for s in (-1, 1): a, b = sorted((s*o, s*e)); pier(p, a, b, -.10, 'Enamel', drops(.96), 5.2); p.box((a - .03, -.14, -.3), (b + .03, .5, .5), 'Concrete', 'z-', .8); p.box((s*(o + .3) - .012, -.106, .9), (s*(o + .3) + .012, -.10, 5.2), '+dark', 'y+z+z-', .5)
        p = piece(f'HeightBar{w}', f'gate 8 m before a portal of {w} m: striped bar on chains and round signs, 4.5 m stay free', None, 700, kind='gate', wide=w, hit=[dict(size=[.3, .3, 6.], middle=[s*(o + .2), 0, 3.]) for s in (-1, 1)]); q = o + .2
        for s in (-1, 1): p.box((s*q - .09, -.09, -.6), (s*q + .09, .09, 5.75), '+zinc', 'z-', .9); p.box((s*q - .2, -.2, -.6), (s*q + .2, .2, .12), 'Concrete', 'z-', .8)
        p.box((-q + .09, -.08, 5.5), (q - .09, .08, 5.72), '+zinc', 'x-x+', .9); z, u = 4.52, 4.80; a = -o + .25; b = -a; c = (b - a)/4.
        for y, k in ((-.05, 1), (.05, -1)):
            m = max(1, round(c)); d = (b - a)/m
            for i in range(m): Q = [(a + i*d, y, z), (a + i*d + d, y, z), (a + i*d + d, y, u), (a + i*d, y, u)]; p.spot([Q[1], Q[0], Q[3], Q[2]] if k < 0 else Q, 'bar')
        p.plain([(a, .05, z), (b, .05, z), (b, -.05, z), (a, -.05, z)], 'red'); p.plain([(a, -.05, u), (b, -.05, u), (b, .05, u), (a, .05, u)], 'white'); [p.plain([(x, s*.05, z), (x, -s*.05, z), (x, -s*.05, u), (x, s*.05, u)], 'white') for x, s in ((a, 1), (b, -1))]
        for x in np.linspace(a + .4, b - .4, 4): p.box((x - .015, -.015, u), (x + .015, .015, 5.5), '+dark', 'z-z+')
        T = [2*pi*(i + .5)/12 for i in range(12)]; X0, Y0, X1, Y1 = np.array(textures.SPOTS['height'])/1024
        for x in ((0,) if w == 8 else (-w/4, w/4)): r = .44; p.face([(x + r*cos(t), -.13, 5.62 + r*sin(t)) for t in T], 'Fittings', 1., [((X0 + X1)/2 + cos(t)*(X1 - X0)*.5, (Y0 + Y1)/2 + sin(t)*(Y1 - Y0)*.5) for t in T]); p.plain([(x + r*cos(t), -.115, 5.62 + r*sin(t)) for t in T][::-1], 'zinc', .7); p.tube((x, -.115, 5.62), (x, -.13, 5.62), r, 12, '+zinc', turn=.5)
    # the double front of 2007 on the road past the film studio
    w, g = 15, 1.2; e = g/2 + w + .6; p = piece('PortalCarvedTwin15', 'carved limestone front over two openings of 15 m with a pier of 1.2 m between them; years, crest, pomegranates, iron rail', None, 3000, kind='portal', wide=w, depth=1., twin=g, hit=[dict(size=[2*e, 1.2, 1.4], middle=[0, .4, 5.9]), dict(size=[g, 1.2, 8.2], middle=[0, .4, 1.1])] + [dict(size=[.6, 1.2, 8.2], middle=[s*(e - .3), .4, 1.1]) for s in (-1, 1)])
    G, top, up = 7.0, 6.6, lambda x: 7.45 + 1.0*(1 - (x/7.0)**2); line = [(1., HIGH), (0, HIGH), (0, 5.36), (-.05, 5.36), (-.05, top - .16), (-.14, top - .1), (-.14, top - .02), (-.12, top), (.45, top), (.45, 5.7), (1., 5.7)]; cols = [.4, .85, .6, lambda q: .74 if q[2] > 6 else .95, .6, .9, 1, .95, .8, .5]
    p.strip('x', line, list(np.linspace(-e, e, 9)), 'Stone', cols); [cap(p, line, s*e, s, 'Stone', .85) for s in (-1, 1)]
    X = np.linspace(-G, G, 17); y0, y1 = -.16, .35
    for a, b in zip(X, X[1:]):
        f = lambda q: (.70 if q[2] > 7.2 and q[2] > up(q[0]) - .3 else .97); m = lambda x: up(x) - .55
        p.face([(a, y0, 5.62), (b, y0, 5.62), (b, y0, m(b)), (a, y0, m(a))], 'Stone', f); p.face([(a, y0, m(a)), (b, y0, m(b)), (b, y0, up(b) - .14), (a, y0, up(a) - .14)], 'Stone', f); p.face([(a, y0 - .1, up(a) - .14), (b, y0 - .1, up(b) - .14), (b, y0 - .1, up(b)), (a, y0 - .1, up(a))], 'Stone', .95); p.face([(a, y0, up(a) - .14), (b, y0, up(b) - .14), (b, y0 - .1, up(b) - .14), (a, y0 - .1, up(a) - .14)], 'Stone', .5)
        p.face([(a, y0 - .1, up(a)), (b, y0 - .1, up(b)), (b, y1, up(b)), (a, y1, up(a))], 'Stone', 1.); p.face([(b, y1, top - .1), (a, y1, top - .1), (a, y1, up(a)), (b, y1, up(b))], 'Stone', .85)
    p.face([(-G, 0, 5.62), (G, 0, 5.62), (G, y0, 5.62), (-G, y0, 5.62)], 'Stone', .5)
    for s in (-1, 1): z = up(G); p.face([(s*G, -s*-y0 if 0 else (y0 if s > 0 else y1), 5.62), (s*G, (y1 if s > 0 else y0), 5.62), (s*G, (y1 if s > 0 else y0), z), (s*G, (y0 if s > 0 else y1), z)], 'Stone', .85); p.face([(s*G, (y0 - .1 if s > 0 else y0), z - .14), (s*G, (y0 if s > 0 else y0 - .1), z - .14), (s*G, (y0 if s > 0 else y0 - .1), z), (s*G, (y0 - .1 if s > 0 else y0), z)], 'Stone', .9)
    def panel(x0, x1, z0, z1, y, name, part=(0, 0, 1, 1), up=False, out=.03):
        p.box((x0, y - out, z0), (x1, y, z1), 'Stone', 'y+y-', .8); p.spot([(x0, y - out, z0), (x1, y - out, z0), (x1, y - out, z1), (x0, y - out, z1)], name, 'Carving', part=part, up=up)
    panel(-4.2, 4.2, 6.02, 7.58, y0, 'crest', out=.06); c = (0, 6.76); T = [2*pi*i/16 for i in range(17)]
    for r, q, a, b in ((.56, .50, y0 - .06, y0 - .18), (.50, .40, y0 - .18, y0 - .18), (.40, .36, y0 - .18, y0 - .11), (.36, .18, y0 - .11, y0 - .18), (.18, .0, y0 - .18, y0 - .20)):
        for t, u in zip(T, T[1:]): p.face([(c[0] + r*cos(t), a, c[1] + r*sin(t)), (c[0] + r*cos(u), a, c[1] + r*sin(u)), (c[0] + q*cos(u), b, c[1] + q*sin(u)), (c[0] + q*cos(t), b, c[1] + q*sin(t))][:4 if q else 3], 'Stone', .95 if a > b or r > .4 else .7)
    for s, k in ((-1, 0), (1, .5)): a, b = sorted((s*7.1, s*9.8)); panel(a, b, 5.42, 6.40, -.05, 'years', (k, 0, k + .5, 1), out=.05)
    for s in (-1, 1):
        a, b = sorted((s*9.9, s*(e - .15))); panel(a, a + (b - a)/2, 5.56, 6.24, -.05, 'fruit', (0, 0, .75, 1)); panel(a + (b - a)/2, b, 5.56, 6.24, -.05, 'fruit', (0, 0, .75, 1)); rail(p, *sorted((s*(G + .4), s*(e - .11))), top, 3, .12, fine=.6); a, b = sorted((s*(e - .6), s*e)); pier(p, a, b, .06, 'Stone', drops(.9))
    pier(p, -g/2, g/2, -.12, 'Stone', drops(.96)); p.box((-g/2 - .06, -.2, -.3), (g/2 + .06, .6, .55), 'Stone', 'z-', .75); p.box((-g/2 - .06, -.2, 4.72), (g/2 + .06, .6, 5.42), 'Stone', '', .95); panel(-.38, .38, .85, 4.55, -.12, 'pier', up=True); p.box((-.3, -.25, 4.84), (.3, -.2, 5.3), 'Stone', 'y+', 1.)
    portal_years()
    p = piece('PortalGap', 'plain stone between two portals side by side, 1 m wide, may be stretched from 0.3 to 8 m across', 1., 60, kind='portal', depth=1., stretch_x=[.3, 8.], hit=[dict(size=[1., .8, 9.2], middle=[0, .4, 1.6])]); p.strip('x', [(.02, -3.), (.02, 0), (.02, 5.6), (.02, 6.0), (-.06, 6.0), (-.06, 6.2), (.45, 6.2), (.45, 5.7)], [-.5, .5], 'Stone', drops(.95, 6.))


def portal_years():
    """The double front of 2011 to 2014 where the avenue dives under Narimanov street."""
    w, g = 13, 1.0; e = g/2 + w + .6; p = piece('PortalYearsTwin13', 'sand coloured front over two openings of 13 m with a pillar of 1 m between them; years 2011 and 2014, stars in rhombs, board with lane signs, iron rail', None, 3000, kind='portal', wide=w, depth=1., twin=g, hit=[dict(size=[2*e, 1.2, 2.], middle=[0, .4, 6.2]), dict(size=[g, 1.2, 8.2], middle=[0, .4, 1.1])] + [dict(size=[.6, 1.2, 8.2], middle=[s*(e - .3), .4, 1.1]) for s in (-1, 1)])
    T = np.array((.86, .66, .48)); top = 7.6; lintel(p, [(1., HIGH), (0, HIGH), (0, 5.36), (0, top - .2), (-.10, top - .2), (-.10, top), (.45, top), (.45, 5.7), (1., 5.7)], -e, e, 'Marble', [T*.45, T*.8, lambda q: T*(.82 if q[2] > 7 else .98), T*.5, T, T*1.1, T*.8, T*.5], 8)
    for s in (-1, 1): a, b = sorted((s*(e - .6), s*e)); pier(p, a, b, .04, 'Marble', lambda q: T*(.95 if q[2] > .1 else .7))
    pier(p, -g/2, g/2, -.02, 'Marble', lambda q: T*(.95 if q[2] > .1 else .6))
    for s in (-1, 1): p.face([(s*g/2, -.02, 4.2), (s*g/2, 1., 4.2), (s*1.4, 1., HIGH), (s*1.4, -.02, HIGH)][::s], 'Marble', T*.6); q = [(s*g/2, -.02, 4.2), (s*1.4, -.02, HIGH), (s*g/2, -.02, HIGH)]; p.face(q[::s], 'Marble', T*.9); p.face([(s*g/2, 1., 4.2), (s*g/2, 1., HIGH), (s*1.4, 1., HIGH)][::s], 'Marble', T*.5); p.face([(s*1.4, -.02, HIGH), (s*1.4, .001, HIGH), (s*g/2, .001, HIGH), (s*g/2, -.02, HIGH)][::s], 'Marble', T)
    p.face([(-g/2, -.02, HIGH), (g/2, -.02, HIGH), (g/2, .001, HIGH), (-g/2, .001, HIGH)], 'Marble', T); z = 6.36
    for s in (-1, 1):                    # rhomb with a star, plate with a pointed end below the years
        c = s*10.1; r = .74; f = -.06; R = [(c - r, z), (c, z - r), (c + r, z), (c, z + r)]; p.face([(x, f, v) for x, v in R], 'Marble', T*.86); [p.face([(x, 0, v), (u, 0, t), (u, f, t), (x, f, v)], 'Marble', T*.7) for (x, v), (u, t) in zip(R, R[1:] + R[:1])]
        q = [2*pi*i/16 for i in range(16)]; p.tube((c, f, z), (c, f - .05, z), .44, 16, '+white'); p.plain([(c + .44*cos(t), f - .05, z + .44*sin(t)) for t in q], 'white'); star = [(c + (.34 if i % 2 == 0 else .19)*cos(t), z + (.34 if i % 2 == 0 else .19)*sin(t)) for i, t in enumerate(q)]
        for i in range(16): a, b = star[i], star[(i + 1) % 16]; p.plain([(a[0], f - .05, a[1]), (b[0], f - .05, b[1]), (c, f - .10, z)], 'bronze', 1.)
        P = [(s*9.2, z), (s*8.6, z - .62), (s*.0, z - .62), (s*.0, z + .62), (s*8.6, z + .62)]; P = P if s < 0 else P[::-1]; p.face([(x, f, v) for x, v in P], 'Marble', T*.88)
        for (x, v), (u, t) in zip(P, P[1:] + P[:1]):
            if x or u: p.face([(x, 0, v), (u, 0, t), (u, f, t), (x, f, v)], 'Marble', T*.7)
        for i, ch in enumerate('2011' if s < 0 else '2014'):
            for path in textures.STROKES[ch]: p.iron([((-7.9 if s < 0 else 5.35) + .68*i + .74*a, z - .36 + .72*b) for a, b in path], .13, .09, f - .05, '+white')
    p.box((-4.9, -.34, z - .46), (4.9, -.06, z + .46), 'Marble', 'y+y-', T*.9); b = .10
    p.spot([(-4.9 + b, -.30, z - .46 + b), (4.9 - b, -.30, z - .46 + b), (4.9 - b, -.30, z + .46 - b), (-4.9 + b, -.30, z + .46 - b)], 'board'); O, I = [(-4.9, z - .46), (4.9, z - .46), (4.9, z + .46), (-4.9, z + .46)], [(-4.9 + b, z - .46 + b), (4.9 - b, z - .46 + b), (4.9 - b, z + .46 - b), (-4.9 + b, z + .46 - b)]
    for i in range(4): j = (i + 1) % 4; p.face([(O[i][0], -.34, O[i][1]), (O[j][0], -.34, O[j][1]), (I[j][0], -.30, I[j][1]), (I[i][0], -.30, I[i][1])], 'Marble', T*.95)
    for h in (.10, .80): p.iron([(-e, top + h), (e, top + h)], .05, .03, .15)
    n = 8; d = 2*(e - .15)/n
    for i in range(n + 1):
        x = -e + .15 + i*d; p.box((x - .15, .0, top), (x + .15, .3, top + .98), '+orange' if 0 else 'Marble', 'z-z+', T*.95); p.box((x - .2, -.05, top + .98), (x + .2, .35, top + 1.08), 'Marble', '', T)
        if i < n:
            for k in range(1, 4): c = x + d*k/4; p.iron([(c + .36*cos(t), top + .45 + .3*sin(t)) for t in [2*pi*j/8 for j in range(9)]], .03, .02, .15, flat=True)


# ------------------------------------------------------------------ stairs down from the pavement
def stairs(name, what, old=False, roof=True):
    """The flight goes down to +x. Outer size 8.8 x 2.5 m, 24 steps of 15 cm with a landing, floor at -3.6."""
    x0, x1, W, t, low, H = -4.2, 4.2, 1.25, .2, -3.6, .95; i = W - t; rise, tread = .15, .30; z = lambda n: -rise*n
    p = piece(name, what, None, 3000, kind='stairs', hole=[-4.2, 4.2, -1.05, 1.05], down='+x', drop=3.6, hit=[dict(size=[8.6, .2, 1.25], middle=[.1, s*(W - .1), .32]) for s in (-1, 1)] + [dict(size=[.2, 2.5, 1.25], middle=[4.3, 0, .32])])
    M = 'Stone' if old else 'Granite'; light, dark, step = ((.95, .60, .70) if old else ((.90, .88, .84), (.075, .065, .06), (.42, .40, .38)))
    # steps: a line from the pavement to the floor
    S, x = [(x0, 0.)], x0
    for n in range(24):
        S.append((x, z(n + 1))); x += tread + (.9 if n == 11 else 0); S.append((min(x, x1) if n < 23 else x1 + 2., z(n + 1)))
    foot = lambda a: np.interp(a, [x0, x0 + 12*tread, x0 + 12*tread + .9, x0 + 24*tread + .9, x1 + 3], [-.35, z(12) - .35, z(12) - .35, low - .35, low - .35])
    for (a, b), (c, d) in zip(S, S[1:]):
        if a == c: p.face([(a, i, d), (a, -i, d), (a, -i, b), (a, i, b)][::1] if 0 else [(a, -i, d), (a, i, d), (a, i, b), (a, -i, b)], M if not old else 'Concrete', np.multiply(step, .55)); continue
        dim = lambda q: np.multiply(step, 1. if q[0] < x1 else .35); m = M if not old else 'Concrete'; e = c - .045 if c < x1 else c; p.face([(a, -i, b), (e, -i, b), (e, i, b), (a, i, b)], m, dim); e < c and p.face([(e, -i, b), (c, -i, b), (c, i, b), (e, i, b)], m, np.multiply(step, .30 if not old else .45))
    # inner sides, down to just below the steps, darker towards the passage
    X = [x0, x0 + 12*tread, x0 + 12*tread + .9, x0 + 24*tread + .9, x1]; shade = lambda q: np.multiply(light, np.clip(1.02 + .17*q[2] + (-.12 if q[0] > 3.5 and q[2] < -1.2 else 0), .3, 1))
    for a, b in zip(X, X[1:]):
        for s in (-1, 1): Q = [(a, s*i, foot(a)), (b, s*i, foot(b)), (b, s*i, H - .1), (a, s*i, H - .1)]; p.face(Q if s > 0 else [Q[1], Q[0], Q[3], Q[2]], M, shade)
    # passage: a short dark stretch, closed
    q, r, h = x1, x1 + 2., -1.2; d = np.multiply(light, .30)
    p.face([(q, i, low), (r, i, low), (r, i, h), (q, i, h)], M, lambda v: np.multiply(light, .5 if v[0] < r - .1 else .12)); p.face([(r, -i, low), (q, -i, low), (q, -i, h), (r, -i, h)], M, lambda v: np.multiply(light, .5 if v[0] < r - .1 else .12)); p.face([(r, -i, low), (r, -i, h), (r, i, h), (r, i, low)], M, np.multiply(light, .10)); p.face([(q, i, h), (r, i, h), (r, -i, h), (q, -i, h)], M, np.multiply(light, .2)); p.face([(q, -i, h), (q, -i, H - .1), (q, i, H - .1), (q, i, h)], M, shade)
    if not old: p.plain([(q - .012, .45, h + .15), (q - .012, -.45, h + .15), (q - .012, -.45, h + .33), (q - .012, .45, h + .33)], 'steel')
    # outer sides and cap
    out = lambda v: np.multiply(light, .70 if v[2] < .1 else .97); A, B = x0, x1 + t
    if old:
        for lo, hi in ((-3., 0), (0, H - .1)): p.face([(A, -W, lo), (B, -W, lo), (B, -W, hi), (A, -W, hi)], M, out); p.face([(B, W, lo), (A, W, lo), (A, W, hi), (B, W, hi)], M, out); p.face([(B, -W, max(lo, -1.2)), (B, W, max(lo, -1.2)), (B, W, hi), (B, -W, hi)], M, out)
    else:
        P = [A, -2.05, .08, 2.2, B]                          # dark posts, light panels set back 3 cm between them
        def side(at, n, a, b, deep=-3.):
            k = .17
            for lo, hi, da, db, m, y in ((deep, 0, a, b, .5, 0.), (0, .12, a, b, 1, 0.), (.12, H - .1, a, a + k, 1, 0.), (.12, H - .1, b - k, b, 1, 0.)): Q = [at(da, y, lo), at(db, y, lo), at(db, y, hi), at(da, y, hi)]; p.face(Q, M, np.multiply(dark, m))
            Q = [at(a + k, -.03, .12), at(b - k, -.03, .12), at(b - k, -.03, H - .1), at(a + k, -.03, H - .1)]; p.face(Q, M, out)
            for u, s in ((a + k, 1), (b - k, -1)): Q = [at(u, 0, .12), at(u, -.03, .12), at(u, -.03, H - .1), at(u, 0, H - .1)]; p.face(Q[::s], M, np.multiply(dark, 1.))
            p.face([at(a + k, 0, .12), at(b - k, 0, .12), at(b - k, -.03, .12), at(a + k, -.03, .12)], M, np.multiply(dark, 1.2))
        for a, b in zip(P, P[1:]): side(lambda u, y, v: (u, -W - y, v), 0, a, b); side(lambda u, y, v: (-u + A + B, W + y, v), 0, A + B - b, A + B - a)
        side(lambda u, y, v: (B + y, u, v), 0, -W, W, -1.2)
    c = np.multiply(dark if not old else light, 1. if not old else .92); o = .04; Mc = M; hz = H - .1
    ring = [((A, -W - o), (B + o, -W - o), (B + o, -W + t + o), (A, -W + t + o)), ((A, W - t - o), (B + o, W - t - o), (B + o, W + o), (A, W + o)), ((B - t - o, -W + t + o), (B + o, -W + t + o), (B + o, W - t - o), (B - t - o, W - t - o))]
    for n, R in enumerate(ring):
        (a, b), (e, f) = R[0], R[2]; p.box((a, b, hz), (e, f, H), Mc, '' if n < 2 else 'y-y+', c)
    for s in (-1, 1): p.box((A - .06, min(s*(W - t - .03), s*(W + .03)), -3.), (A + .28, max(s*(W - t - .03), s*(W + .03)), H + .12), M, 'z-', np.multiply(dark if not old else light, 1. if not old else .85)); p.box((A - .09, min(s*(W - t - .07), s*(W + .07)), H + .12), (A + .31, max(s*(W - t - .07), s*(W + .07)), H + .20), M, '', c)
    # handrails: over the flight, along the landing, over the second flight
    metal = '+steel' if not old else '+dark'; R = [(x0 + .15, .90), (x0 + 12*tread, z(12) + .9), (x0 + 12*tread + .9, z(12) + .9), (x1 - .25, low + .9)]
    for s in (-1, 1):
        y = s*(i - .09)
        for (a, b), (c_, d_) in zip(R, R[1:]): p.tube((a, y, b), (c_, y, d_), .024, 6, metal, caps=(True, True))
        for a in (x0 + .4, -2.2, -.15, 1.2, 2.6, x1 - .5): b = np.interp(a, *zip(*R)); p.box((a - .012, min(y, s*i), b - .05), (a + .012, max(y, s*i), b - .025), metal, 'y+' if s > 0 else 'y-')
    # sign on a pole beside the entrance
    if not roof: p.tube((A - .3, W - .1, -.3), (A - .3, W - .1, 2.75), .03, 6, '+zinc', caps=(False, True)); p.box((A - .345, W - .43, 2.1), (A - .335, W + .23, 2.76), '+zinc', '', spots={'x-': 'under'})
    if roof and not old:                                 # steel frames and a glass roof that falls to one side
        for x in (-4.0, -1.25, 1.5, 4.25):
            for s in (-1, 1): y = s*(W - .1); p.box((x - .04, y - .04, H), (x + .04, y + .04, 2.72 if s > 0 else 2.52), metal, 'z-z+', .95)
            Q = [(-W - .25, 2.50), (W + .25, 2.70)]; f = .05; q = [(x - f, Q[0][0], Q[0][1]), (x + f, Q[0][0], Q[0][1]), (x + f, Q[1][0], Q[1][1]), (x - f, Q[1][0], Q[1][1])]; u = [(a, b, c + .12) for a, b, c in q]
            for F in (q[::-1], u, [q[0], q[1], u[1], u[0]], [q[1], q[2], u[2], u[1]], [q[2], q[3], u[3], u[2]], [q[3], q[0], u[0], u[3]]): p.plain(F, 'steel', .95)
        g = lambda y: 2.62 + (y + W + .25)/(2*W + .5)*.2 + .012
        for a, b in zip((-4.55, -2.62, -1.25, .12, 1.5, 2.87), (-2.64, -1.27, .10, 1.48, 2.85, 4.75)):
            for c1, d1 in ((-W - .3, -.01), (.01, W + .3)):
                q = [(a, c1, g(c1)), (b, c1, g(c1)), (b, d1, g(d1)), (a, d1, g(d1))]; u = [(x, y, v + .02) for x, y, v in q]
                for F in (q[::-1], u, [q[0], q[1], u[1], u[0]], [q[1], q[2], u[2], u[1]], [q[2], q[3], u[3], u[2]], [q[3], q[0], u[0], u[3]]): p.face(F, 'Glass')
        for a, b in ((-4.0, -1.25), (-1.25, 1.5), (1.5, 4.25)):
            for s in (-1, 1): y = s*(W - .1); p.box((a + .08, y - .01, H + .10), (b - .08, y + .01, H + .85), 'Glass')
        p.box((4.24, -W + .16, H + .10), (4.26, W - .16, H + .85), 'Glass'); p.box((-4.62, -.45, 2.42), (-4.58, .45, 2.86), '+dark', '', spots={'x-': 'under'}) if 0 else p.box((-4.60, .35, 2.10), (-4.57, .95, 2.62), '+zinc', '', spots={'x-': 'under'})
    if roof and old:                                     # four posts and a flat roof with a sheet metal edge
        for x in (-3.95, .1, 4.1):
            for s in (-1, 1): p.box((x - .11, s*(W - .1) - .10, H), (x + .11, s*(W - .1) + .10, 2.6), 'Concrete', 'z-z+', lambda q: .95 if q[2] < 2 else .75)
        a, b, c, d = -4.6, 4.75, -W - .35, W + .35; p.box((a, c, 2.6), (b, d, 2.74), 'Concrete', 'z+', .75); e = .05; zr = 2.98
        for Q in ([(a - e, c - e, 2.70), (b + e, c - e, 2.70), (b + e, c - e, zr), (a - e, c - e, zr)], [(b + e, d + e, 2.70), (a - e, d + e, 2.70), (a - e, d + e, zr), (b + e, d + e, zr)], [(a - e, d + e, 2.70), (a - e, c - e, 2.70), (a - e, c - e, zr), (a - e, d + e, zr)], [(b + e, c - e, 2.70), (b + e, d + e, 2.70), (b + e, d + e, zr), (b + e, c - e, zr)]): p.spot(Q, 'roof', part=(0, .1, 1 if abs(Q[0][0] - Q[1][0]) > 1 else .375, .5))
        m = 3.16; p.spot([(a - e, c - e, zr), (b + e, c - e, zr), (b + e, 0, m), (a - e, 0, m)], 'roof'); p.spot([(b + e, d + e, zr), (a - e, d + e, zr), (a - e, 0, m), (b + e, 0, m)], 'roof')
        for x, s in ((a - e, 1), (b + e, -1)): p.plain([(x, d + e, zr), (x, c - e, zr), (x, 0, m)][::s], 'zinc', .7)
        for Q in ([(a, c - e, 2.70), (a, c, 2.70)],): pass
        p.face([(a - e, c - e, 2.70), (a - e, d + e, 2.70), (b + e, d + e, 2.70), (b + e, c - e, 2.70)], 'Concrete', .6); p.box((a - e - .03, -.33, 2.05), (a - e, .33, 2.68), '+zinc', '', spots={'x-': 'under'})


def all_stairs():
    stairs('StairModern', 'underpass entrance since about 2008: dark granite posts, light panels, steel and glass roof; goes down to +x')
    stairs('StairOpen', 'the same without a roof, the commonest one in the centre; goes down to +x', roof=False)
    stairs('StairSoviet', 'old underpass entrance: limestone sides, concrete steps, flat roof on posts with a sheet metal edge; goes down to +x', old=True)
    stairs('StairSovietOpen', 'the old one without a roof; goes down to +x', old=True, roof=False)


def table(p):
    V = p.points(); lo, hi = V.min(0), V.max(0); r = lambda v: [round(float(x), 3) for x in v]
    d = dict(what=p.what, length=p.length, height=round(float(hi[2]), 3), depth=round(float(hi[1] - lo[1]), 3), box=[r(lo), r(hi)], triangles=p.triangles(), limit=p.limit, materials=sorted(p.parts), hit=p.hit or None); d.update({k: v for k, v in p.more.items() if v is not None and k != 'inside'}); return d


def main():
    _, o = options(sys.argv); out = os.path.abspath(o.get('out', 'Tunnels.glb')); t = time.time(); os.makedirs(os.path.dirname(out), exist_ok=True)
    walls(); ceilings(); middle(); wings(); portals(); all_stairs(); [p.done() for p in PIECES]
    if 'pictures' in o: size = write(out, PIECES, o['pictures'])
    else:
        with tempfile.TemporaryDirectory() as d: textures.make(d); size = write(out, PIECES, d)
    T = {p.name: table(p) for p in PIECES}
    with open(o.get('table', os.path.join(HERE, 'pieces.json')), 'w') as f: f.write('{\n' + ',\n'.join(f'{json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}' for k, v in T.items()) + '\n}\n')
    for k, v in T.items(): print(f"{k:20s} {v['triangles']:5d} of {v['limit']:4d}  {' '.join(v['materials'])}")
    print(out, len(PIECES), 'pieces', sum(v['triangles'] for v in T.values()), 'triangles', round(size/1e6, 1), 'MB', round(time.time() - t), 's')


if __name__ == '__main__': main()
