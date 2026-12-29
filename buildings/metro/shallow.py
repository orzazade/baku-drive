"""What the stations close under the street share: the end walls beside a narrow platform, the stairs, the low hall with two rows of pillars. Each station gives its own stones and colours.

x runs away from the platform, y to the left, z = 0 the floor of the platform (of the hall for `hall`). Written after the photos of Gənclik and Nəriman Nərimanov."""
import numpy as np
from math import cos, sin, tau, pi, sqrt, atan2, hypot
import track, stations as st
from core import Part, lin, turn, shapes
from stations import wall, flat, rail
from pictures import band, orm

EDGE, TRACK, WALL = 4.2, 5.65, 7.55        # edge of the platform, middle of the track, wall behind it
SIDE, IN, LINTEL = 3.0, 3.35, 2.60         # half width of the stairs, inner end of the tunnel walls, height of the opening
RISE, TREAD, UP = .16, .31, 5.44           # a step; how high the hall lies
HIGH = 2.90                                # height of the hall upstairs
STEEL, BLACK = 'c4c7c9', '232426'


def granite():
    """Granite for worn station floors, 1.2 m, nearly white: grains of 3 to 10 mm that can be told apart, dark and pale specks, an even polish. Takes the place of core's picture in the files that ask for it."""
    n = 1024; a, b, c, big = band(n, 60, 170, 61), band(n, 90, 260, 62), band(n, 200, 480, 63), band(n, 4, 24, 64, 1, 1.5); ramp = lambda v, lo, hi: np.clip((v - lo)/(hi - lo), 0, 1)
    dark, pale = ramp(a, .75, 1.25), ramp(-a, .95, 1.4)*ramp(b, -.6, .2); g = .74 + .055*np.clip(b, -1.5, 1.8) + .035*c + .02*big; g = np.clip(g*(1 - .34*dark) + .20*pale, .12, 1)
    return np.stack([g, g*.985, g*.968], 2), orm(np.ones((n, n)), np.clip(.24 + .012*big + .05*dark + .015*c, .08, 1), 0.), None


def mouths(name, top, tint):
    """The two end walls with the tunnel for a platform of 8.4 m: name and nameLeft."""
    k = dict(y0=IN - TRACK, z1=top, tint=tint, lap=0); return {name: lambda: track.mouth(name, 'TunnelMouth for a narrow platform between the tracks', **k), name + 'Left': lambda: track.mouth_left(name + 'Left', f'The same as {name} with the platform at +y', **k)}


def mouths_of(name, y0, top, tint, mat='Marble', lap=0):
    """The end walls for any platform and in any stone: y0 = where the front begins, seen from the middle of the track; top: its height."""
    def f(left):
        p = track.mouth_left(name + 'Left', f'The same as {name} with the platform at +y', y0=y0, z1=top, tint=tint, lap=lap) if left else track.mouth(name, 'End wall of the platform with the opening for the train', y0=y0, z1=top, tint=tint, lap=lap)
        if mat != 'Marble': p.S[mat] = p.S.pop('Marble')
        return p
    return {name: lambda: f(0), name + 'Left': lambda: f(1)}


def lamps(p, x0, x1, y, z, s, lumen=5200, warm=4300, n=1):
    """n tubes in a row on the wall at y, looking to s."""
    d = (x1 - x0)/n
    for i in range(n): a, b = x0 + i*d + .06, x0 + (i + 1)*d - .06; q = sorted((y, y + s*.07)); p.box('Paint', (a, q[0], z - .03), (b, q[1], z + .05), 'dedfe0'); q = sorted((y + s*.03, y + s*.10)); p.box('Lamp', (a + .04, q[0], z - .075), (b - .04, q[1], z - .031)); p.light(((a + b)/2, y + s*.12, z - .09), (b - a - .1, .08), lumen, warm, look=[0., s*.6, -.8])


def steps_line(flights, land):
    """The steps: list of (x, z of the tread, length of the tread), then the end of it all. flights: number of risers in each."""
    out, x, z = [], 1.0, 0.
    for k, n in enumerate(flights):
        for i in range(n): z += RISE; w = TREAD if i < n - 1 else (land if k < len(flights) - 1 else 0.); out.append((x, z, w)); x += w
    return out, x


def well(name, what, looks, flights=(17, 17), land=1.5, length=15.2, ceiling=5.4, seed=40, limit=30000, art=None, band=None, slope=None):
    """Stairs from the platform (x = 0) up to the hall (x = length). looks: `wall` (material, tint), `end` (material, tint) of the wall over the opening, `step`, `rest` (colours of treads and landings), `rail` (colour of the wooden rails).
    art(p, x, z0, z1): what hangs on the wall over the opening, seen by those who come down. band: height of a slanting dark band over the steps. slope: (x, z) where the ceiling that rises with the stairs begins at x = 1 with height z and ends at x at full height."""
    p = Part(name, what, seed=seed, limit=limit); p.length = length; L, r = length, p.r; S, end = steps_line(flights, land); mw, tw = looks['wall']; me, te = looks['end']; top = UP + HIGH; assert end <= L
    # the wall at the end of the platform with the opening
    for s in (1, -1): flat(p, me, [(0, s*SIDE, -.02), (0, s*IN, -.02), (0, s*IN, LINTEL), (0, s*SIDE, LINTEL)], (-1, 0, 0), te)
    Y = np.linspace(-IN, IN, 5); [flat(p, me, [(0, a, LINTEL), (0, b, LINTEL), (0, b, ceiling), (0, a, ceiling)], (-1, 0, 0), te) for a, b in zip(Y[:-1], Y[1:])]
    flat(p, 'Paint', [(0, -SIDE, LINTEL), (1, -SIDE, LINTEL), (1, SIDE, LINTEL), (0, SIDE, LINTEL)], (0, 0, -1), 'e6e6e4'); [flat(p, 'Paint', [(1, a, LINTEL), (1, b, LINTEL), (1, b, top), (1, a, top)], (1, 0, 0), 'e8e8e6') for a, b in ((-SIDE, 0), (0, SIDE))]; p.hits_box((0, -IN, LINTEL), (1, IN, top))
    if art: art(p, 1., LINTEL, top)
    # floor of the opening, steps, landings
    Yt = np.linspace(-SIDE, SIDE, 6); tone = lambda t: lin(t)*r.uniform(.86, 1.12); rows = [(0., 1., 0.)] + [(x + w, None, z) for x, z, w in S]
    st.lay(p, st.grid(0, 1., -SIDE, SIDE, 1., .75, 0), 0., {}, lambda k: ('Granite', tone(looks['step'])))
    for x, z, w in S:
        for a, b in zip(Yt[:-1], Yt[1:]): flat(p, 'Granite', [(x, a, z - RISE), (x, b, z - RISE), (x, b, z), (x, a, z)], (-1, 0, 0), tone(looks['step'])*.82)
        if w <= TREAD + 1e-6:
            if w: [flat(p, 'Granite', [(x, a, z), (x + w, a, z), (x + w, b, z), (x, b, z)], (0, 0, 1), tone(looks['step'])) for a, b in zip(Yt[:-1], Yt[1:])]
        else: looks['rest'](p, x, x + w, z)
    if L > end: st.lay(p, st.grid(end, L, -SIDE, SIDE, 1., .75, 0), UP, {}, lambda k: ('Granite', tone(looks['step'])))
    # walls: stone up to the ceiling, dark skirting that climbs with the steps
    X = np.unique(np.r_[0, 1., np.linspace(1., L, 7)])
    for s in (1, -1):
        for a, b in zip(X[:-1], X[1:]): flat(p, mw, [(a, s*SIDE, -.02), (b, s*SIDE, -.02), (b, s*SIDE, LINTEL if b <= 1 else top), (a, s*SIDE, LINTEL if b <= 1 else top)], (0, -s, 0), tw)
        q = sorted((s*SIDE, s*(SIDE - .02))); k = 'zxX' + ('Y' if s > 0 else 'y'); p.box('Granite', (0, q[0], 0), (1., q[1], .16), BLACK, skip=k)
        for x, z, w in S: p.box('Granite', (x, q[0], z), (x + (w or L - x), q[1], z + .17), BLACK, skip=k.replace('x', ''))
        line = [(1. - TREAD, 0.)]; x = 1. - TREAD; z = 0.
        for n_, f in enumerate(flights): x += f*TREAD; z += f*RISE; line.append((x, z)); x += land - TREAD if n_ < len(flights) - 1 else 0; line.append((x, z)) if n_ < len(flights) - 1 else None
        if band:          # the slanting dark band
            for (a, za), (b, zb) in zip(line[:-1], line[1:]):
                a_, za_ = (1.02, za + (1.02 - a)*(zb - za)/(b - a)) if a < 1.02 else (a, za); flat(p, 'Granite', [(a_, s*(SIDE - .006), za_ + band), (b, s*(SIDE - .006), zb + band), (b, s*(SIDE - .006), zb + band + .20), (a_, s*(SIDE - .006), za_ + band + .20)], (0, -s, 0), BLACK)
        if looks.get('rail'):          # short wooden rails, two to a flight
            for (a, za), (b, zb) in zip(line[::2], line[1::2]):
                for u, v in ((.12, .42), (.58, .88)):
                    A, B = [np.array([a + (b - a)*t, s*(SIDE - .11), za + (zb - za)*t + .92]) for t in (u, v)]; p.bar('Paint', A, B, .13, .05, (0, -s, 0), looks['rail'], True)
                    for t in (.12, .88): c = A + (B - A)*t; p.rod('Metal', [c - [0, 0, .0], c + [0, s*.11, 0]], .018, 6, '9a9da0')
        lamps(p, slope[0] + .3 if slope else 2.2, L - .4, s*SIDE, top - .25, -s, looks.get('lumen', 6500), looks.get('warm', 4300), 3 if slope else 5); p.hits_box((0, s*SIDE, -.3), (L, s*(SIDE + .35), top)); p.hits_box((-.0, s*SIDE, 0), (.3, s*IN, LINTEL))
    if slope:
        n = np.array([slope[1] - top, 0, slope[0] - 1.]); n = -n/np.linalg.norm(n)
        for a, b in ((-SIDE, 0), (0, SIDE)): flat(p, 'Paint', [(1., a, slope[1]), (slope[0], a, top), (slope[0], b, top), (1., b, slope[1])], n, 'e9e9e7', axes=(0, 1))
    st.lay(p, st.grid(slope[0] if slope else 1., L, -SIDE, SIDE, 2.9, 3., 0), top, {}, lambda k: ('Paint', lin('e9e9e7')), -1); p.hits_box((0, -SIDE, -.3), (1., SIDE, 0))
    x, z = 1. - TREAD, 0.
    for k, n in enumerate(flights):          # what people walk on
        p.ramp((x, 0, z), (x + n*TREAD, 0, z + n*RISE), 2*SIDE); x += n*TREAD; z += n*RISE
        if k < len(flights) - 1: p.hits_box((x - TREAD, -SIDE, z - .3), (x + land - TREAD, SIDE, z)); x += land - TREAD
    for i, (x, z, w) in enumerate(S[:-1]): p.hits_box((x, -SIDE, z - .5), (x + w, SIDE, z)) if w <= TREAD + 1e-6 else None
    p.hits_box((end, -SIDE, UP - .3), (L, SIDE, UP)) if L > end else None; return p


# ---- the hall upstairs
HL, HW, ROW, BEAM = 22., 8.5, 3.24, 2.52          # length, half width, rows of pillars, lower edge of their beams
PILLARS = (3., 6.5, 10., 13.5)
STREET = (17.9, HW, 2.7, 2.30)                    # way in from the passages: x of its middle, wall, width, height
CASH = (-2.6, 2.6, .95, 2.05)                     # windows of the desk in the far wall


def hall(name, what, looks, seed=50, limit=40000, art=None, street_sign=None):
    """22 by 17 m, 2.9 m high: stairs at x = 0, gates across at x = 12.5, desk in the far wall, the way in from the street in the wall at y = 8.5. looks: `wall`, `pillar` (material, tint), `floor`(x, y) -> (material, linear colour), `skirt`, `warm`. art(p, s): pictures on the side wall, s = 1 for y > 0."""
    p = Part(name, what, seed=seed, limit=limit); p.length = HL; r = p.r; mw, tw = looks['wall']; mp, tp = looks['pillar']; H = HIGH; sx, _, sw, sh = STREET; a0, a1 = sx - sw/2, sx + sw/2; skirt = looks.get('skirt', BLACK); warm = looks.get('warm', 4300)
    X = np.array([0, 3., 6., 9., 12., 15., a0, a1, HL])
    for s in (1, -1):
        for a, b in zip(X[:-1], X[1:]):
            gap = s > 0 and a == a0; flat(p, mw, [(a, s*HW, sh if gap else -.02), (b, s*HW, sh if gap else -.02), (b, s*HW, H), (a, s*HW, H)], (0, -s, 0), tw)
            if not gap: q = sorted((s*HW, s*(HW - .015))); p.box('Granite', (a, q[0], -.02), (b, q[1], .20), skirt, skip='z' + ('' if a in (a1,) and s > 0 else 'x') + ('' if b == a0 and s > 0 else 'X') + ('Y' if s > 0 else 'y')); p.hits_box((a, s*HW, 0), (b, s*(HW + .35), H))
        flat(p, mw, [(0, s*SIDE, -.02), (0, s*HW, -.02), (0, s*HW, H), (0, s*SIDE, H)], (1, 0, 0), tw); q = sorted((s*SIDE, s*HW)); p.box('Granite', (0, q[0], -.02), (.015, q[1], .20), skirt, skip='zx'); p.hits_box((-.3, q[0], 0), (0, q[1], H))
        # pillars with their beam, tubes along it
        for x in PILLARS: p.box(mp, (x - .30, s*ROW - .30, -.02), (x + .30, s*ROW + .30, BEAM), tp, skip='zZ'); [p.box('Paint', (x - .302, s*ROW - .302, z - .003), (x + .302, s*ROW + .302, z + .003), '0c0c0d', skip='zZ') for z in (.55, 1.1, 1.65, 2.2)]; p.hits_box((x - .30, s*ROW - .30, 0), (x + .30, s*ROW + .30, H))
        p.box('Paint', (0, s*ROW - .30, BEAM), (HL, s*ROW + .30, H), 'edeceb', skip='ZxX')
        for a in np.arange(.6, HL - 2, 3.2): lamps(p, a, a + 2.9, s*(ROW - .30), H - .12, -s, 8000, warm, 2)
        for a in np.arange(2.2, HL - 2, 6.4): lamps(p, a, a + 2.9, s*(ROW + .30), H - .12, s, 8000, warm, 2)
        for z in (.02, .055): p.rod('Paint', [(.2, s*(ROW - .335), BEAM + z + .05), (HL - .1, s*(ROW - .335), BEAM + z + .05)], .012, 6, 'd2d2d0')
        if art: art(p, s)
    # far wall with the windows of the desk, two brown doors, lit from inside
    c0, c1, z0, z1 = CASH; Y = [-HW, -5.5, c0, c1, 5.5, HW]
    for a, b in zip(Y[:-1], Y[1:]):
        for u, v in (((-.02, z0), (z1, H)) if a == c0 else ((-.02, H),)): flat(p, mw, [(HL, a, u), (HL, b, u), (HL, b, v), (HL, a, v)], (-1, 0, 0), tw)
    p.box('Granite', (HL - .015, -HW, -.02), (HL, HW, .20), skirt, skip='zX'); p.hits_box((HL, -HW, 0), (HL + .3, HW, H)); flat(p, 'Paint', [(HL + .10, c0, z0), (HL + .10, c1, z0), (HL + .10, c1, z1), (HL + .10, c0, z1)], (-1, 0, 0), '93a9b4')
    for a, b, n in (((c0, z0), (c1, z0), (0, 0, 1)), ((c0, z1), (c1, z1), (0, 0, -1)), ((c0, z0), (c0, z1), (0, 1, 0)), ((c1, z0), (c1, z1), (0, -1, 0))): flat(p, 'Metal', [(HL, *a), (HL, *b), (HL + .10, *b), (HL + .10, *a)], n, STEEL)
    for y in np.linspace(c0, c1, 5): y = min(max(y, c0 + .025), c1 - .025); p.box('Metal', (HL - .012, y - .025, z0), (HL + .099, y + .025, z1), STEEL, skip='X')
    for y0, y1 in zip(np.linspace(c0, c1, 5)[:-1], np.linspace(c0, c1, 5)[1:]): [p.box('Paint', (HL + .055, y0 + .05 + i*(y1 - y0 - .1)/8, z0), (HL + .085 + .01*(i % 2), y0 + .05 + (i + 1)*(y1 - y0 - .1)/8, z1), lin('dfe6ea')*r.uniform(.85, 1.05), skip='zZX') for i in range(8)]
    p.box('Granite', (HL - .25, c0 - .05, z0 - .05), (HL, c1 + .05, z0), '3a3b3d', skip='X'); p.box('Lamp', (HL - .10, c0 + .2, z1 + .10), (HL - .02, c1 - .2, z1 + .16), skip='X'); p.light((HL - .14, 0, z1 + .10), (.1, 4.4), 4200, warm, look=[-.4, 0., -.9])
    for y in (4.1, -4.1): p.box('Paint', (HL - .05, y - .50, 0), (HL, y + .50, 2.15), '4a3626', skip='zX'); p.box('Paint', (HL - .065, y - .42, .02), (HL - .049, y + .42, 2.07), '7a5230', .004, skip='zX'); p.box('Metal', (HL - .11, y + .30, 1.0), (HL - .06, y + .36, 1.06), 'b9a56a')
    # the way in: steel frame, glass on both sides, two leaves that stand open
    y = HW; p.box('Metal', (a0, y - .03, sh), (a1, y + .30, sh + .06), STEEL, skip=''); D = .30
    for s, x in ((1, a0), (-1, a1)): flat(p, mw, [(x, y, -.02), (x, y + D, -.02), (x, y + D, sh), (x, y, sh)], (s, 0, 0), tw); q = sorted((x, x + s*.05)); p.box('Metal', (q[0], y + .08, 0), (q[1], y + .16, sh), STEEL, skip='zZ')
    for s, x in ((1, a0 + .05), (-1, a1 - .05)):
        with p.at(turn(z=s*84, at=(x + s*.02, y + .10, 0))):
            q = sorted((0, s*1.18)); [p.box('Metal', (min(u, u + s*.06), -.02, .02), (max(u, u + s*.06), .02, sh - .04), 'dfe2e4') for u in (0, s*1.12)]; [p.box('Metal', (q[0] + .06, -.018, z), (q[1] - .06, .018, z + h), 'dfe2e4', skip='xX') for z, h in ((.03, .22), (1.0, .10), (sh - .14, .09))]; p.box('Glass', (q[0] + .06, -.004, .25), (q[1] - .06, .004, sh - .14), skip='xXzZ')
    st.lay(p, st.grid(a0, a1, y, y + D, 1.3, .3, 0), 0., {}, lambda k: ('Granite', lin('6c6a66'))); p.hits_box((a0, y, sh), (a1, y + D, H)); 
    if street_sign: street_sign(p, sx, y - .001)
    # floor and ceiling
    Yf = [-HW, -ROW - .45, -ROW + .45, ROW - .45, ROW + .45, HW]
    for a, b in zip(Yf[:-1], Yf[1:]): st.lay(p, st.grid(0, HL, a, b, .92, .62 if b - a > 1 else .9), 0., {}, lambda k, a=a, b=b: looks['floor'](r, k, (a + b)/2, a, b))
    for a, b in ((-HW, -ROW - .30), (-ROW + .30, ROW - .30), (ROW + .30, HW)): p.sheet('Paint', lambda u, v: np.stack([u, v, np.full_like(u, H)], -1), *np.meshgrid(np.linspace(0, HL, 7), np.linspace(a, b, 3)), (0, 0, -1, 0), 'eeeeec')
    p.hits_box((0, -HW, -.3), (HL, HW, 0)); return p


def inlay(p, wallpoint, O, look, mat, tint, off=.004):
    """A flat piece of coloured stone let into a wall. O: outline (any shape) in wall coordinates, wallpoint(u, v, out) -> point."""
    O = np.asarray(O, float); F = [f for f in shapes.ears(O) if abs((O[f[1]][0] - O[f[0]][0])*(O[f[2]][1] - O[f[0]][1]) - (O[f[1]][1] - O[f[0]][1])*(O[f[2]][0] - O[f[0]][0])) > 1e-6]; T = shapes.TILE[mat]; k = p.r.random(2)*3; p.oriented(mat, [wallpoint(u, v, off) for u, v in O], [look]*len(O), [((u + k[0])/T, (v + k[1])/T) for u, v in O], F, tint)

