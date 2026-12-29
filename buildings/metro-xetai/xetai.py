"""Şah İsmayıl Xətai (1968, as rebuilt in 2017): three tubes; white quilted panels over brown granite, two thick tubes along the crown with lines of light, a wall of art, four escalators in steel, a round hall. x along the track, z = 0 the platform. Sizes: README.md."""
import numpy as np
from math import cos, sin, pi, sqrt, radians, tau
import core, stones, steel, columns as c, pylons as py, stations as st
from core import Part, lin, shapes, turn
from stations import flat, rail
from pylons import run, curve, oval, M
from stones import uv

ARTIST = 1
NAMES = ('Dərnəgül', 'Azadlıq prospekti', 'Nəsimi', 'Memar Əcəmi', '20 Yanvar', 'İnşaatçılar', 'Elmlər Akademiyası', 'Nizami', '28 May', 'Cəfər Cabbarlı', 'Ş. İ. Xətai')
for i in range(11): stones.AT[f'n{i}'] = (612 if i > 5 else 0, 20 + (i % 6)*42, 612*(1 + (i > 5)) - 12, 20 + (i % 6)*42 + 36)
stones.AT.update(net=(0, 300, 512, 428), rules=(1230, 20, 1800, 340), lines=(1230, 360, 1800, 790), n12=(612, 230, 1212, 266), n13=(0, 440, 600, 476), n14=(612, 440, 1212, 476))


def net(k):
    """The golden net of the round hall: two rows of crossing lines with stars, on cream."""
    c_ = k; w, h = c_.w, c_.h; g = 'b8923f'; n = 4; d = w/n
    for i in range(-1, n + 1):
        for a, b in (((i*d, 14), (i*d + d, h - 14)), ((i*d + d, 14), (i*d, h - 14)), ((i*d + d/2, 14), (i*d + d, h/2)), ((i*d + d/2, 14), (i*d, h/2)), ((i*d + d/2, h - 14), (i*d + d, h/2)), ((i*d + d/2, h - 14), (i*d, h/2))): c_.line([a, b], 7, g)
    c_.rect(0, 0, w, 12, g); c_.rect(0, h - 12, w, h, g)


def station(k, name, dark):
    k.text(name, 10, 8, 25, 'ffffff', True)


def rules(k):
    w, h = k.w, k.h; k.rect(0, h - 60, w, h, '2f6fb0'); k.text('Eskalatorda təhlükəsizlik', w/2, h - 46, 30, 'ffffff', True, .5)
    for i in range(10): x, y = w*(i % 5 + .5)/5, 190 - (i//5)*110; col = '2b2f36' if i < 3 else 'c8323a'; k.ball(x, y, 40, col); k.ball(x, y, 33, 'ffffff' if i >= 3 else col); k.ball(x, y + 14, 7, 'ffffff' if i < 3 else '2b2f36'); k.line([(x, y + 6), (x, y - 14)], 9, 'ffffff' if i < 3 else '2b2f36'); i >= 3 and k.line([(x - 24, y + 24), (x + 24, y - 24)], 6, col)


def lines(k):
    w, h = k.w, k.h; k.rect(0, h - 50, w, h, '1c8f6e'); k.text('Şah İsmayıl Xətai', w/2, h - 38, 28, 'ffffff', True, .5)
    for i, (a, b) in enumerate((('Qatara', 'To the trains'), ('Dərnəgül', 'Darnagul'), ('Keçid: 28 May', 'Change at 28 May'), ('İş vaxtı 06:00 - 00:00', 'Open 06:00 - 00:00'))): k.text(a, 24, h - 110 - i*80, 30, '2b3038', True); k.text(b, 24, h - 142 - i*80, 24, '868c94')


stones.use({'Quilt': (stones.quilt(8), 1.5), 'Marble': (stones.travertine(), 3.2)},
           stones.sheet('Şah İsmayıl Xətai', 'green', ((('Xocalı prospekti', 'Khojaly avenue'), ('Xocalı parkı', 'Khojaly park'), ('Neft məktəbi', 'Oil school')), ()),
                        {'net': net, 'rules': rules, 'lines': lines, **{f'n{i}': (lambda k, i=i: station(k, NAMES[i], 0)) for i in range(11)}, 'n12': lambda k: station(k, 'Memar Əcəmi', 0), 'n13': lambda k: station(k, 'Avtovağzal', 0), 'n14': lambda k: station(k, 'İçərişəhər', 0)}), steel.speckles)
core.ART['metal'] = steel.sheets
BROWN = ('bdb19a', 'b3a68e', 'c6baa4', 'b8ab93')
S = py.Section(W=(3.55, 3.30), O=(5.90, 5.80), FOOT=.72, TOP=2.78, face=('Quilt', 'ffffff'), foot=('Granite', BROWN), soffit=('Paint', 'e4e4e2'))
WALL, SPRING, CROWN = 12.40, 3.0, 4.90                     # wall behind the track, foot and crown of the vault of the hall
SIDE = (9.10, 2.07, 3.30, 2.10)                            # vault over the platform: middle, foot, half width, height
hall = oval(0., SPRING, 3.42, CROWN - SPRING)
def side(q): q = np.asarray(q, float); far = q <= pi/2; return SIDE[0] + np.where(far, SIDE[2], 3.25)*np.cos(q), np.where(far, SIDE[1] + SIDE[3]*np.sin(q), 2.95 + (SIDE[1] + SIDE[3] - 2.95)*np.sin(q))          # flatter towards the pylon
WARM = 4600


def cornice(p, X, x0, x1):
    """The white cornices on both sides of the pylons, with light on top and a thin line below, y > 0."""
    a, b = float(S.inner(S.TOP)), float(S.outer(S.TOP)); n = max(1, round((x1 - x0)/1.55)); d = (x1 - x0)/n
    for y, k, top in ((a, -1, 3.42), (b, 1, 5.82)):
        L = [(y, S.TOP), (y + k*.36, S.TOP - .03), (y + k*.29, 3.16), (y + k*.23, 3.17)]; run(p, 'Paint', X, L, (y + k*2, 2.0), 'f0f0ee'); run(p, 'Paint', X, [(y + k*.23, 3.17), (y + k*.23, 3.08), (top, 3.08)], (y - k*.05 if k < 0 else y + .05, 4.), 'e6e6e4')
        q = sorted((y + k*.20, y + k*.15)); p.box('Lamp', (x0, q[0], 3.08), (x1, q[1], 3.115), skip='zxX'); q = sorted((y + k*.35, y + k*.362)); p.box('Lamp', (x0, q[0], S.TOP - .012), (x1, q[1], S.TOP + .008), skip='xX' + ('Y' if k < 0 else 'y')); q = sorted((y + k*.012, y + k*.05)); p.box('Lamp', (x0, q[0], S.TOP - .018), (x1, q[1], S.TOP - .001), skip='ZxX')
        for i in range(n): x = x0 + (i + .5)*d; p.light((x, y + k*.17, 3.14), (d*.92, .05), 4800, WARM, look=[0., k*.50, .86]); p.light((x, y + k*.06, S.TOP - .03), (d*.92, .03), 420, WARM, look=[0., k*.4, -.9])


def crown(p, X, x0, x1):
    """The two tubes and three lines of light along the crown of the hall; half of them for y > 0."""
    tube(p, X, .50, CROWN - .27, .27); p.box('Lamp', (x0, .20, CROWN - .30), (x1, .235, CROWN - .24), skip='xX')


def tube(p, X, y, z, r, tint='ebeae8'):
    T = shapes.TILE['Paint']; q = np.linspace(0, tau, 21); A, B = np.meshgrid(X, q); f = lambda a, b: np.stack([a, y + r*np.cos(b), z + r*np.sin(b)], -1); P = f(A, B); N = np.stack([0*A, np.cos(B), np.sin(B)], -1); w = len(X)
    F = [t for i in range(len(q) - 1) for j in range(w - 1) for t in ((i*w + j, i*w + j + 1, (i + 1)*w + j + 1), (i*w + j, (i + 1)*w + j + 1, (i + 1)*w + j))]
    p.oriented('Paint', P.reshape(-1, 3), N.reshape(-1, 3), np.stack([A/T, B*r/T], -1).reshape(-1, 2), F, tint)


def along(p, x0, x1, floor=True, inner=True):
    """Everything that runs through: vaults, cornices, tubes, lights, floor; both sides."""
    X = np.linspace(x0, x1, max(2, round((x1 - x0)/2.4) + 1)); n = max(1, round((x1 - x0)/1.55)); d = (x1 - x0)/n
    for y in (1, -1):
        with p.at(M(1, y)):
            cornice(p, X, x0, x1)
            if inner: crown(p, X, x0, x1)
            platform(p, X, x0, x1)
    if inner:
        curve(p, 'Paint', X, hall, np.linspace(0, pi, 29), (0., 2.), 'f3f3f1'); p.box('Lamp', (x0, -.03, CROWN - .035), (x1, .03, CROWN - .008), skip='xX'); [p.light((x0 + (i + .5)*d, 0, CROWN - .06), (d*.9, .05), 5600, WARM) for i in range(n)]
    if floor: floor_(p, x0, x1)


def platform(p, X, x0, x1):
    """Vault over the platform with the half tube at its crown, y > 0."""
    q = np.linspace(0, pi - .107, 27); curve(p, 'Paint', X, side, q, (9.0, 1.4), 'eef0f0'); z = SIDE[1] + SIDE[3]; tube(p, X, 8.95, z - .16, .20, 'dcdcda'); p.box('Lamp', (x0, 8.70, z - .16), (x1, 8.735, z - .10), skip='xX'); n = max(1, round((x1 - x0)/1.55)); d = (x1 - x0)/n
    for i in range(n): p.light((x0 + (i + .5)*d, 8.66, z - .17), (d*.92, .06), 4600, WARM, look=[0., -.45, -.9])
    for a in (.38, .88): y, h = side(a); m = np.array([-cos(a)/SIDE[2], -sin(a)/SIDE[3]]); m = m/np.linalg.norm(m)*.002; t = np.array([-m[1], m[0]])*4; run(p, 'Paint', X, [(y + m[0] - t[0], h + m[1] - t[1]), (y + m[0] + t[0], h + m[1] + t[1])], (9., 1.4), '3c3e40')


def floor_(p, x0, x1): c.floor(p, x0, x1, ('d9d2c0', 'd0c8b5', 'e0dac9', 'd4ccb9'), (.90, .60), S.FLOOR, mat='Granite', lo=.94, hi=1.05)


PASS, PYLON, LONG, SOLID, STUB, REST, LEN = 2.3, 5.4, 7.7, 4.7, 1.2, 2.1, 4.875


def both(p, f):
    for y in (1, -1):
        with p.at(M(1, y)): f(y)


def bay():
    p = Part('XetaiBay', 'One bay of the hall, 7.7 m: a way through on both sides, then a pylon of 5.4 m with white quilted panels over granite', seed=1); p.length = LONG; along(p, 0, LONG)
    both(p, lambda y: (py.passage(p, S, 0, PASS), py.solid(p, S, PASS, LONG), py.tactile(p, (PASS/2, .15), (PASS/2, S.FLOOR)))); py.tactile(p, (0, 0), (PASS/2 - .15, 0)); py.tactile(p, (PASS/2 + .15, 0), (LONG, 0)); [p.light((PASS/2, y*4.6, S.TOP - .02), (.9, .9), 900, WARM) for y in (1, -1)]; return p


def middle():
    p = Part('XetaiMiddle', 'Hall without ways through, 4.7 m: two of them lengthen the pylons in the middle', seed=2); p.length = SOLID; along(p, 0, SOLID); both(p, lambda y: py.solid(p, S, 0, SOLID)); py.tactile(p, (0, 0), (SOLID, 0)); return p


def arch(p, x, look, W0, spr, top, mat='Granite', tint='c3b69e', n=25):
    """The end wall of the hall, granite round an opening with a flat arch (W0 = 0: none)."""
    a = np.linspace(0, pi, n); Y = sorted({round(float(v), 5) for v in 3.42*np.cos(a)} | {round(float(v), 5) for v in W0*np.cos(a)} | {-3.55, 3.55, -W0, W0}); up = lambda y: SPRING + (CROWN - SPRING)*sqrt(max(0., 1 - (y/3.42)**2)); low = lambda y: spr + (top - spr)*sqrt(max(0., 1 - (y/W0)**2)) if W0 else 0.
    for u, v in zip(Y[:-1], Y[1:]):
        if v - u < 1e-4: continue
        z = (low(u), low(v)) if abs(u + v)/2 < W0 else (-.01, -.01); flat(p, mat, [(x, u, z[0]), (x, v, z[1]), (x, v, up(v)), (x, u, up(u))], (look, 0, 0), tint)


W0, SPR, TOPO = 2.75, 3.0, 3.52


def end_escalators():
    p = Part('XetaiEndEscalators', 'End of the hall towards the escalators: x = 0 is the wall of granite with its flat arch, 1.2 m of pylon after it', seed=3); p.length = STUB; along(p, 0, STUB); both(p, lambda y: (py.solid(p, S, 0, STUB), p.hits_box((-.3, W0, 0), (0, S.O[0], 3.2)))); arch(p, 0, 1, W0, SPR, TOPO); py.tactile(p, (.02, 0), (STUB, 0)); return p


def vessel(p, x, y, z, h, k=0):
    """A jug of bronze in half relief on a wall that looks to -x: our own, in place of the figures."""
    pr = ((.0, .16), (.04, .20), (.07, .10), (.30, .30), (.52, .36), (.70, .24), (.80, .10), (.93, .11), (1., .17)) if k == 0 else ((.0, .22), (.06, .24), (.10, .12), (.24, .16), (.44, .30), (.62, .34), (.80, .22), (.90, .20), (1., .27)); q = np.linspace(-pi/2, pi/2, 9)
    Z = np.array([v[0]*h + z for v in pr]); R = np.interp(np.linspace(0, 1, 25), np.linspace(0, 1, len(pr)), [v[1]*h for v in pr]); Z = np.interp(np.linspace(0, 1, 25), np.linspace(0, 1, len(pr)), Z); A, B = np.meshgrid(q, np.arange(25)); T = 1.
    p.sheet('Metal', lambda a, b: np.stack([x - np.interp(b, np.arange(25), R)*np.cos(a)*.55, y + np.interp(b, np.arange(25), R)*np.sin(a), np.interp(b, np.arange(25), Z)], -1), A, B, (-1, 0, 0, 0), 'a07a3c', lambda a, b: np.stack([a*.1, b*.03], 2))
    if k == 0: p.rod('Metal', [(x - .04, y + .10*h, z + .90*h), (x - .04, y + .32*h, z + .82*h), (x - .04, y + .36*h, z + .62*h), (x - .04, y + .27*h, z + .50*h)], .018*h/.6, 6, 'a07a3c')


def branch(p, x, y, z, h, s=1):
    """A stem of bronze with leaves and three fruits."""
    p.rod('Metal', [(x - .03, y, z), (x - .03, y + s*.05*h, z + .35*h), (x - .03, y - s*.04*h, z + .7*h), (x - .03, y, z + h)], .012, 6, '8f6d35')
    for i in range(7):
        a = z + h*(.14 + i*.12); k = 1 if i % 2 else -1; L = .20*h*(1 - i*.07); u = [(x - .035, y, a), (x - .06, y + k*L*.5, a + L*.62), (x - .035, y + k*L, a + L*.72), (x - .05, y + k*L*.62, a + L*.30)]; flat(p, 'Metal', u, (-1, 0, 0), 'a98544' if i % 3 else '96753a')
    p.box('Metal', (x - .09, y - .04, z + h - .02), (x, y + .04, z + h + .06), 'b98f48', .012, skip='X')


def end_art():
    """The wall at the far end: brown granite with two doors, between them a lit field with stepped plates of dark stone, golden arches, jugs and branches of bronze."""
    L = REST; p = Part('XetaiEndArt', 'The far end of the hall: the last piece of the pylons, a wall of granite with two doors and a lit relief of plates, arches, jugs and branches', seed=4); p.length = L; along(p, 0, L); both(p, lambda y: (py.solid(p, S, 0, L), p.hits_box((L, 0, 0), (L + .3, S.O[0], 3.2)))); arch(p, L, -1, 0, 0, 0, tint='c3b69e'); py.tactile(p, (0, 0), (L - .6, 0))
    b = lambda y0, y1, z0, z1, d, t, m='Granite', d0=0., **k: p.box(m, (L - d, min(y0, y1), z0), (L - d0, max(y0, y1), z1), t, skip='X', **k)
    b(-1.62, 1.62, .80, 3.72, .05, 'efe3c8', 'Paint'); b(-1.70, 1.70, .02, .80, .10, 'b3a68e'); [b(y - .04, y + .04, .8, 3.74, .10, 'c9a55c', 'Metal') for y in (-1.66, 1.66)]; b(-1.70, 1.70, 3.72, 3.80, .10, 'c9a55c', 'Metal')
    for y in (1, -1):
        for y0, y1, z0, z1, d in ((.52, .98, 1.55, 3.42, .12), (.98, 1.42, 1.30, 3.02, .10), (.24, .52, 2.62, 3.60, .14), (.62, 1.20, .96, 1.40, .13)): b(y*y0, y*y1, z0, z1, d, '3a322d', d0=.045)
        for cy, z0, h, w, dd in ((.75, 2.35, .86, .17, .125), (1.20, 1.62, 1.10, .16, .105), (.75, 1.62, .62, .17, .125)): niche(p, L - dd, y*cy, z0, h, w); vessel(p, L - dd - .012, y*cy, z0 + .07, h*.62, int(cy > 1)) if cy != .75 or z0 > 2 else branch(p, L - dd - .012, y*cy, z0 + .05, h*.72, y)
        d = p.box('Paint', (L - .05, min(y*2.02, y*2.74), 0), (L, max(y*2.02, y*2.74), 2.05), '6d6a68', skip='zX'); [b(y*a, y*e, 0, 2.12, .09, '8c785f') for a, e in ((1.94, 2.02), (2.74, 2.82))]; b(y*1.94, y*2.82, 2.05, 2.16, .09, '8c785f'); p.box('Metal', (L - .10, min(y*2.10, y*2.14), .98), (L - .05, max(y*2.10, y*2.14), 1.12), 'c9ccce', skip='X')
    niche(p, L - .055, 0, .84, .74, .56, 'fff4d8'); niche(p, L - .055, 0, 1.75, 1.60, .24); branch(p, L - .067, 0, 1.80, 1.15); [b(-w, w, z, z + .05, .15, 'c9a55c', 'Metal', d0=.05) for w, z in ((.50, 1.66), (.38, 3.42))]
    p.light((L - .9, 0, 3.6), (2.6, .2), 5200, 4200, look=[.75, 0., -.66], along=[0., 1., 0.]); p.light((L - .12, 0, 1.2), (.9, .5), 900, 4200, look=[-1., 0., 0.], along=[0., 1., 0.]); return p


def niche(p, x, y, z, h, w, tint='f3dfae'):
    """A lit field with a round head on a wall that looks to -x, in a thin golden frame."""
    a = np.linspace(0, pi, 11); O = [(y + w*cos(t), z + h - w + w*sin(t)) for t in a]; P = [(y - w, z), (y + w, z), *O]; P = [q for i, q in enumerate(P) if i == 0 or np.hypot(q[0] - P[i - 1][0], q[1] - P[i - 1][1]) > 1e-6]; flat(p, 'Paint', [(x - .004, *q) for q in P], (-1, 0, 0), tint); G = [(y + w, z), *O[1:-1], (y - w, z)]
    for u, v in zip([(y + w, z), *O], [*O, (y - w, z)]):
        if np.hypot(u[0] - v[0], u[1] - v[1]) > 1e-6: p.bar('Metal', (x - .012, *u), (x - .012, *v), .022, .024, (-1, 0, 0), 'cfa95a')


def side_piece():
    p = Part('XetaiSide', 'Platform beyond the hall, 4.875 m, for y > 0; turn it by 180 degrees for the other side', seed=5, limit=20000); p.length = LEN; X = np.linspace(0, LEN, 3); platform(p, X, 0, LEN); m, t = S.face; q = lambda z: float(S.outer(z)); b = q(S.TOP); n = 3; d = LEN/n; Xs = np.linspace(0, LEN, 5)
    T = shapes.TILE[m]; p.sheet(m, lambda A, B: np.stack([A, S.outer(S.FOOT + (S.TOP - S.FOOT)*B), S.FOOT + (S.TOP - S.FOOT)*B], -1), *np.meshgrid(Xs, [0, 1.]), (0, 1, 0, 0), 'ffffff', lambda A, B: np.stack([A/T, B*(S.TOP - S.FOOT)/T], 2))
    for u, v in zip(Xs[:-1], Xs[1:]): flat(p, 'Granite', [(u, q(0) + .02, -.01), (v, q(0) + .02, -.01), (v, q(S.FOOT) + .02, S.FOOT), (u, q(S.FOOT) + .02, S.FOOT)], (0, 1, 0), py.pick(p, BROWN)); flat(p, 'Granite', [(u, q(S.FOOT), S.FOOT), (v, q(S.FOOT), S.FOOT), (v, q(S.FOOT) + .02, S.FOOT), (u, q(S.FOOT) + .02, S.FOOT)], (0, 0, 1), 'cfc4ae')
    run(p, 'Paint', X, [(b, S.TOP), (b + .36, S.TOP - .03), (b + .29, 3.16), (b + .23, 3.17)], (b + 2, 2.), 'f0f0ee'); run(p, 'Paint', X, [(b + .23, 3.17), (b + .23, 3.08), (5.82, 3.08)], (b + .05, 4.), 'e6e6e4'); p.box('Lamp', (0, b + .15, 3.08), (LEN, b + .20, 3.115), skip='zxX'); p.box('Lamp', (0, b + .35, S.TOP - .012), (LEN, b + .362, S.TOP + .008), skip='xXy'); p.box('Lamp', (0, b + .012, S.TOP - .018), (LEN, b + .05, S.TOP - .001), skip='ZxX')
    for i in range(n): p.light(((i + .5)*d, b + .17, 3.14), (d*.92, .05), 4800, WARM, look=[0., .5, .86]); p.light(((i + .5)*d, b + .06, S.TOP - .03), (d*.92, .03), 420, WARM, look=[0., .4, -.9])
    c.floor(p, 0, LEN, ('d9d2c0', 'd0c8b5', 'e0dac9', 'd4ccb9'), (.90, .60), S.FLOOR, y0=S.O[0], lo=.94, hi=1.05); p.hits_box((0, S.O[1] - .3, 0), (LEN, S.O[0] + .02, 3.)); return p


def trackwall():
    def more(p):
        for x in (0., 1.2, 2.4, 3.6, 4.8): p.box('Paint', (x - .003, -.0215, .10), (x + .003, -.019, 2.06), 'b9bcbc', skip='YxX')
    return c.trackwall('XetaiWall', 'Six metres of the wall behind the track: brown granite, white panels over it up to the vault', [(-.62, .08, 0., 'Granite', 'a99c84'), (.08, 2.07, -.02, 'Paint', 'f2f3f2')], more=more)


def edge(): return c.edge('XetaiEdge', 'Six metres of the platform edge: granite, behind it yellow ribbed plates', [(-.60, -.30, 'Paint', ('d9a53c', 'd4a038', 'dfac45'), True), (-.30, 0, 'Granite', ('d9d2c0', 'e0dac9'))])


def name(): p = Part('XetaiName', 'The name in steel letters, 3.2 m wide; x = 0 is its middle, z = 0 the foot of the letters; it hangs on a wall and looks to -y', seed=6, limit=9000); [p.writing(k, ((i - 7.5)*.2, 0, 0), .20, 'Metal', 'b4b7ba', .03) for i, k in enumerate('ŞAH İSMAYIL XƏTAI') if k != ' ']; return p


GREEN, RED, BLACK = '1c8f6e', 'd0202c', '2e2f33'


def map_():
    """The lines of the metro as coloured straps on the wall, white dots for the stations, their names printed on the straps."""
    p = Part('XetaiMap', 'The lines of the metro in coloured straps on the white wall behind the track, 3.7 m wide: x = 0 its middle, z = 0 the middle of the green strap', seed=7, limit=9000); w = .15; d = .03
    with p.at(np.diag([.62, .62, .62, 1.])): straps(p, w, d)
    return p


def straps(p, w, d):
    def strap(pts, col, y=0.):
        for i, (a, b) in enumerate(zip(pts[:-1], pts[1:])): y_ = y + (i % 2)*.0014; p.bar('Paint', (a[0], -d/2 - y_, a[1]), (b[0], -d/2 - y_, b[1]), w - (i % 2)*.002, d, (0, -1, 0), col, caps=True)
        for q in pts[1:-1]: O = shapes.circle(w/2 + .001, 14, *q); p.oriented('Paint', [(a, -d - y - .0022, b) for a, b in O], [(0, -1, 0)]*14, O, [(0, i, i + 1) for i in range(1, 13)], col)
    def dot(x, z, y=0.): O = shapes.circle(.055, 14, x, z); p.oriented('Paint', [(a, -d - y - .003, b) for a, b in O], [(0, -1, 0)]*14, O, [(0, i, i + 1) for i in range(1, 13)], 'f6f6f2')
    def tag(k, x, z, L, y=0.): u = uv(k); u = (u[0], u[1], u[0] + (u[2] - u[0])*min(1, L/1.75), u[3]); p.oriented('Print', [(x, -d - y - .003, z - .05), (x + L, -d - y - .003, z - .05), (x + L, -d - y - .003, z + .05), (x, -d - y - .003, z + .05)], [(0, -1, 0)]*4, [(u[0], u[1]), (u[2], u[1]), (u[2], u[3]), (u[0], u[3])], [(0, 1, 2), (0, 2, 3)], 'ffffff')
    X0 = -2.95; stops = [X0 + i*.64 for i in range(8)]; strap([(X0 - .06, 0), (stops[-1] + .10, 0), (stops[-1] + .42, -.42), (stops[-1] + 1.45, -.42)], GREEN); strap([(stops[-1] + .42, -.70), (stops[-1] + .62, -.96), (stops[-1] + 1.45, -.96)], GREEN, -.004)
    strap([(X0 + .95, -1.02), (X0 + 1.75, -.86), (X0 + 2.1, -.42), (X0 + 2.95, -.42)], BLACK); strap([(X0 + 2.7, -1.45), (X0 + 4.0, -1.30), (stops[-1] + .16, -.60), (stops[-1] + 1.45, -.58)], RED, -.002)
    for i, x in enumerate(stops): dot(x, 0); tag(f'n{i}', x + .065, 0, .50)
    for k, x, z in (('n12', X0 + 2.12, -.42), ('n13', X0 + .98, -1.01), ('n8', stops[-1] + .48, -.42), ('n9', stops[-1] + .66, -.96), ('n14', X0 + 2.74, -1.44)): dot(x, z, -.002 if k == 'n14' else 0); tag(k, x + .07, z, .50) if k not in ('n13', 'n14') else None
    dot(stops[-1] + 1.40, -.96)


def seat(): return c.seat('XetaiSeat', 'Three steel seats on one foot each, at the pylons', 3, .52, 'a9aeb1')


def screen(n, k, what, side=1):
    p = Part(n, what + '. On an arm from the cornice; z = 0 is its lower edge, it looks to -y', seed=8, limit=120); w, h = 1.30, .76; p.box('Paint', (-w/2 - .02, -.09, -.02), (w/2 + .02, 0, h + .02), '1d1e20'); st.picture(p, uv(k), -w/2, w/2, 0, h, -.0915); p.light((0, -.14, h/2), (1.2, .7), 420, 6500, look=[0., -1., 0.])
    for x in (.70,): [p.bar('Metal', (side*(x - .06), -.02, z), (side*(x + .20), .10, z + .02), .03, .03, (0, -1, 0), 'cfd1d3', caps=True) for z in (.28, .55)]
    return p


FOOT, HTOP = (.16, 'Granite', '6e6f70'), 2.75
XC, RR = 1.65, 8.0
DOORS = [(-128.5, 1.7), (51.5, 1.7)]


def top(): return py.rotunda('XetaiTop', 'Round hall upstairs, 16 m across: niche of the escalators, white dome with a ring of light, travertine, a band of golden net; two ways to the street',
    dict(XC=XC, RR=RR, BOT=2.80, TOP=3.20, DOME=5.0, doors=DOORS, wall=('Marble', ('ffffff', 'f4f0e8')), foot=FOOT, band=('Print', 'fff8e6', uv('net')), ring=(3.35, 3.85, 3.75, .22), halo=5200, floor=('Granite', ('b4b8b9', 'aeb2b4', 'bcc0c0', 'a7acae')), warm=5200, cove=3000))


def way(): return py.way('XetaiWay', 'Way between the round hall and the street, 4.48 m: frame of steel, travertine, lamps in the ceiling; open at both ends', 4.48, 2.80, 1.7, ('Marble', ('ffffff', 'f4f0e8')), FOOT, ('Granite', ('b4b8b9', 'aeb2b4', 'bcc0c0', 'a7acae')), warm=5200)
def low(): return py.low('XetaiFoot', 'Low hall between the platform and the escalators, 8 m: a flat arch of granite, then a vault of polished steel', S, W0, SPR, TOPO, 8., ('Granite', ('8d8b8a', '868483')), ('7d7f82', '76787b', '84868a'), warm=5000, frame=('Granite', 'c3b69e'))


N = 'Xetai'
PIECES = {'XetaiBay': bay, 'XetaiMiddle': middle, 'XetaiEndEscalators': end_escalators, 'XetaiEndArt': end_art, 'XetaiSide': side_piece, 'XetaiWall': trackwall, 'XetaiEdge': edge, 'XetaiFoot': low, **py.slopes(N, look=dict(steel='aeb2b8', seam='d2d4d8', ring='c9ccd0')), 'XetaiTop': top, 'XetaiWay': way, 'XetaiName': name, 'XetaiMap': map_, 'XetaiSeat': seat,
          'XetaiScreen': lambda: screen('XetaiScreen', 'rules', 'Screen in the hall: rules of the escalators'), 'XetaiScreen2': lambda: screen('XetaiScreen2', 'lines', 'Screen in the hall: trains and opening hours', -1), **c.steel_goods(N)}
