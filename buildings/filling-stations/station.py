"""One filling station: flat roof on posts, pumps on islands, a glass shop, a car wash, the price board. Everything is a closed body. `lay(name)` lays one of places.P, `hull(name)` what cars bump into."""
import bpy
import numpy as np
from math import cos, sin, tau
import mason, bodies as b, pipes
from curtain import lay as put
from places import P

lin = lambda h: np.array([((int(h[i:i + 2], 16)/255 + .055)/1.055)**2.4 for i in (0, 2, 4)])
WHITE, GREY, DARK, BLACK, SHEET, KERB = lin('d9dad6'), lin('9a9d9c'), lin('2a2d2f'), lin('111315'), lin('8d9190'), lin('b5b0a6')
# main colour, line on it, colour of the shop's walls, made-up name, how the edge is drawn
BRAND = {'green': (lin('1a9a45'), WHITE, WHITE, 'AZNUR', 'line'), 'deep': (lin('0f5a37'), WHITE, WHITE, 'AZNUR', 'line'), 'red': (lin('c8161d'), WHITE, WHITE, 'ODLAR', 'red'),
         'navy': (lin('1c3f86'), lin('f0b41c'), WHITE, 'ULDUZ', 'line'), 'orange': (lin('e2701a'), lin('3a3e42'), lin('c9cac6'), 'XƏZRİ', 'line'), 'blue': (lin('1f5f9c'), WHITE, lin('cbb999'), 'DƏNİZ', 'line')}
ISLE, HIGH = (6.2, 1.15), .15          # an island: length, width, height over the ground
FOOT = -3.2
PRICES = (('AI-92', '1.15'), ('AI-95', '1.60'), ('DİZEL', '1.10'), ('QAZ', '0.85'))
dice = np.random.default_rng(92)


# --- letters ----------------------------------------------------------------------------------------------------------------------------------------------
_cut = {}
def _letters(text):
    """The text as a closed mesh one unit high, its middle at 0, half a unit thick from -.5 to .5."""
    if text not in _cut:
        c = bpy.data.curves.new('t', 'FONT'); c.body = text; c.extrude = .5; c.resolution_u = 4; c.offset = .012; c.space_character = 1.12; o = bpy.data.objects.new('t', c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update()
        m = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); m.calc_loop_triangles(); V = np.array([v.co for v in m.vertices]); F = np.array([t.vertices for t in m.loop_triangles]); bpy.data.objects.remove(o)
        low, high = 0., .70; V[:, 0] -= (V[:, 0].min() + V[:, 0].max())/2; V[:, 1] -= low; V[:, :2] /= high - low; _cut[text] = V, F
    return _cut[text]


def write(text, at, right, high, tone, mat='HeroPaint', out=.03, most=None):
    """Letters `high` metres tall, middle of their foot at `at`; right: the way the line runs. They stand `out` from the wall and reach as far into it."""
    V, F = _letters(text); r = np.asarray(right, float); up = np.array([0, 0, 1.]); n = np.cross(r, up); w = np.ptp(V[:, 0])*high; k = min(1., most/w) if most else 1.
    W = np.asarray(at, float) + V[:, :1]*high*k*r + V[:, 1:2]*high*k*up + V[:, 2:]*2*out*n; q = W[F].reshape(-1, 3); g = np.cross(q[1::3] - q[::3], q[2::3] - q[::3]); l = np.linalg.norm(g, axis=1); ok = l > 1e-10; q = q.reshape(-1, 3, 3)[ok].reshape(-1, 3); g = np.repeat(g[ok]/l[ok][:, None], 3, 0)
    put(mat, q, g, np.arange(len(q)).reshape(-1, 3), np.zeros((len(q), 2)), np.broadcast_to(tone, (len(q), 3)))


def rod(x, y, r, z0, z1, mat, tone, n=28):
    """An upright round post."""
    a = np.arange(n + 1)*tau/n; N = np.stack([np.cos(a), np.sin(a), 0*a], 1); lo, hi = [np.stack([x + r*np.cos(a), y + r*np.sin(a), np.full(n + 1, z)], 1) for z in (z0, z1)]; i = np.arange(n)
    put(mat, np.concatenate([lo, hi]), np.concatenate([N, N]), np.concatenate([np.stack([i, i + 1, i + n + 2], 1), np.stack([i, i + n + 2, i + n + 1], 1)]), np.zeros((2*n + 2, 2)), np.broadcast_to(tone, (2*n + 2, 3)))
    for z, s in ((z0, -1.), (z1, 1.)):
        V = np.stack([x + r*np.cos(a[:-1]), y + r*np.sin(a[:-1]), np.full(n, z)], 1); F = np.stack([np.zeros(n - 2, int), i[1:-1], i[2:]], 1); put(mat, V, np.tile([0, 0, s], (n, 1)), F if s > 0 else F[:, ::-1], np.zeros((n, 2)), np.broadcast_to(tone, (n, 3)))


def cuts(a, c, step, gap=.008):
    """From a to c in pieces of about `step` with open joints between them: (starts, ends)."""
    n = max(1, round((c - a)/step)); e = np.linspace(a, c, n + 1); return e[:-1] + gap/2*(np.arange(n) > 0), e[1:] - gap/2*(np.arange(n) < n - 1)


def tones(t, n, by=.03): return np.asarray(t)*(1 + dice.normal(0, by, n))[:, None]


# --- the roof over the pumps -------------------------------------------------------------------------------------------------------------------------------
def ring(x0, x1, y0, y1, z0, z1, out, tone, side=None, step=2.4, inn=.12):
    """A band of plates round an oblong, `out` before its edge. side: another colour for the two narrow ends."""
    side = tone if side is None else side; a, c = cuts(x0 - out, x1 + out, step)
    for u, v in ((y0 - out, y0 + inn), (y1 - inn, y1 + out)): b.box(a, c, u, v, z0, z1, 'HeroPaint', tones(tone, len(a), .015))
    a, c = cuts(y0 + inn + .004, y1 - inn - .004, step)
    for u, v in ((x0 - out, x0 + inn), (x1 - inn, x1 + out)): b.box(u, v, a, c, z0, z1, 'HeroPaint', tones(side, len(a), .015))


def roof(q, brand, word):
    x0, x1, y0, y1, u, h = q; main, line, _, name, kind = brand; o = .08; e = o + .09          # everything stays inside the given oblong
    x0, x1, y0, y1 = x0 + e, x1 - e, y0 + e, y1 - e
    b.box(x0 + .10, x1 - .10, y0 + .10, y1 - .10, u + .035, u + h - .22, 'HeroPaint', SHEET)
    a, c = cuts(x0 + .125, x1 - .125, .40, .014); b.box(a, c, y0 + .125, y1 - .125, u, u + .05, 'HeroPaint', tones(WHITE*1.05, len(a), .012))          # planks of the ceiling
    nx, ny = max(2, round((x1 - x0)/3.1)), max(1, round((y1 - y0)/3.1)); X, Y = np.meshgrid(x0 + (np.arange(nx) + .5)*(x1 - x0)/nx, y0 + (np.arange(ny) + .5)*(y1 - y0)/ny); X, Y = X.ravel(), Y.ravel()
    b.box(X - .36, X + .36, Y - .36, Y + .36, u - .035, u + .02, 'HeroPaint', GREY); b.box(X - .31, X + .31, Y - .31, Y + .31, u - .05, u + .0, 'HeroLamp', (1., .98, .93))
    if kind == 'red':
        ring(x0, x1, y0, y1, u - .06, u + h*.24, o - .03, main); ring(x0, x1, y0, y1, u + h*.24, u + h*.92, o, main, WHITE); ring(x0, x1, y0, y1, u + h*.92, u + h, o + .05, WHITE)
        for x, s in ((x0 - o, -1), (x1 + o, 1)):           # three slanting strokes on the white ends
            for k in range(3):
                y = (y0 + y1)/2 + (k - 1)*.42; z = u + h*.58; L = [(-.17, -.26), (.0, -.26), (.17, 0), (.0, .26), (-.17, .26), (.0, 0)]
                pipes.plate_x(L, x, y, z, s, .014, 'HeroPaint', main)
    else:
        ring(x0, x1, y0, y1, u - .06, u + h*.10, o + .03, WHITE); ring(x0, x1, y0, y1, u + h*.10, u + h*.30, o, main); ring(x0, x1, y0, y1, u + h*.30, u + h*.37, o + .02, line); ring(x0, x1, y0, y1, u + h*.37, u + h*.93, o, main); ring(x0, x1, y0, y1, u + h*.93, u + h, o + .05, WHITE)
    t = h*.42; z = u + h*.44; w = (x1 - x0)*.8
    write(word or name, ((x0 + x1)/2 - (x1 - x0)*.22*(word is None), y0 - o, z), (1, 0, 0), t, WHITE*1.1, most=w); write(word or name, ((x0 + x1)/2, y1 + o, z), (-1, 0, 0), t, WHITE*1.1, most=w)
    if kind != 'red' and y1 - y0 > 4: write(word or name, (x1 + o, (y0 + y1)/2, z), (0, 1, 0), t, WHITE*1.1, most=(y1 - y0)*.7); write(word or name, (x0 - o, (y0 + y1)/2, z), (0, -1, 0), t, WHITE*1.1, most=(y1 - y0)*.7)
    # on top: seams of the sheet, a rain outlet, a grey box
    a = np.arange(x0 + .7, x1 - .5, .62); b.box(a, a + .03, y0 + .16, y1 - .16, u + h - .24, u + h - .185, 'HeroPaint', SHEET*.92)


def post(x, y, z, top, kind, main, mark):
    if kind == 'chrome': rod(x, y, .29, z, top, 'HeroSteel', (.86, .87, .88)); rod(x, y, .34, z, z + .28, 'HeroPaint', DARK); rod(x, y, .325, top - .30, top, 'HeroPaint', WHITE)
    elif kind == 'white':
        b.box(x - .26, x + .26, y - .26, y + .26, z, top, 'HeroPaint', WHITE)
        for s in (-1, 1): b.box(x - .10, x + .10, y + s*.268 - .02, y + s*.268 + .02, z + .9, top - .25, 'HeroPaint', main); b.box(x + s*.268 - .02, x + s*.268 + .02, y - .10, y + .10, z + .9, top - .25, 'HeroPaint', main)
        b.box(x - .29, x + .29, y - .29, y + .29, z, z + .42, 'HeroPaint', GREY*.8)
    else: rod(x, y, .21, z, top, 'HeroPaint', GREY); rod(x, y, .26, z, z + .55, 'HeroPaint', DARK); rod(x, y, .268, z + .16, z + .28, 'HeroPaint', lin('d8b32a')); rod(x, y, .27, top - .12, top, 'HeroPaint', GREY*.85)
    if mark is not None:
        w = .30; b.box(x - w/2, x + w/2, y - .36, y + .36, 3.05, 3.40, 'HeroPaint', main)
        for s in (-1, 1): write(str(mark), (x, y + s*.36, 3.13), (-s, 0, 0), .19, WHITE, out=.012)


# --- an island with its pump ----------------------------------------------------------------------------------------------------------------------------------
def isle(x, y, n, u, spec, main):
    L, W = ISLE; z = HIGH; c = .22
    b.prism([(x + i, y + j) for i, j in ((-L/2 + c, -W/2), (L/2 - c, -W/2), (L/2, -W/2 + c), (L/2, W/2 - c), (L/2 - c, W/2), (-L/2 + c, W/2), (-L/2, W/2 - c), (-L/2, -W/2 + c))], FOOT, z, 'HeroConcrete', KERB*.86, below=True)
    b.box(x - L/2 + .24, x + L/2 - .24, y - W/2 + .12, y + W/2 - .12, z - .02, z + .012, 'HeroConcrete', KERB*1.05)
    for k, s in enumerate((-1, 1)): post(x + s*(L/2 - 1.35), y, z, u + .04, spec['posts'], main, 2*n + k + 1)
    for s in (-1, 1): pipes.tube([(x + s*(L/2 - .28), y - .38, z - .02), (x + s*(L/2 - .28), y - .38, z + .62), (x + s*(L/2 - .28), y - .30, z + .74), (x + s*(L/2 - .28), y + .30, z + .74), (x + s*(L/2 - .28), y + .38, z + .62), (x + s*(L/2 - .28), y + .38, z - .02)], .035, 'HeroPaint', main)          # hoop that guards the end
    pump(x, y, z, n, main)
    b.box(x + .84, x + 1.12, y - .16, y + .16, z, z + .72, 'HeroPaint', DARK*1.6); b.box(x + .82, x + 1.14, y - .18, y + .18, z + .72, z + .80, 'HeroPaint', main)          # bin
    b.box(x - 1.10, x - .88, y - .12, y + .12, z, z + .58, 'HeroPaint', lin('b3201d')); b.box(x - 1.12, x - .86, y - .14, y + .14, z + .58, z + .62, 'HeroPaint', WHITE)          # fire box


def pump(x, y, z, n, main):
    w, d = .56, .26
    b.box(x - w, x + w, y - d - .03, y + d + .03, z, z + .12, 'HeroPaint', BLACK*2); b.box(x - w + .02, x + w - .02, y - d, y + d, z + .12, z + 1.02, 'HeroPaint', WHITE); b.box(x - w, x + w, y - d - .015, y + d + .015, z + 1.02, z + 1.72, 'HeroPaint', DARK); b.box(x - w - .02, x + w + .02, y - d - .04, y + d + .04, z + 1.72, z + 2.02, 'HeroPaint', main)
    b.box(x - w - .05, x - w + .14, y - d - .03, y + d + .03, z + .12, z + 1.72, 'HeroPaint', main)
    for s in (-1, 1):
        r = (-s, 0, 0); f = y + s*(d + .015); X = lambda q: x - s*q
        i, j = sorted((X(-.36), X(.10))); b.box(i, j, *sorted((f, f + s*.012)), z + 1.18, z + 1.62, 'HeroPaint', BLACK)
        for k, t in enumerate(('24.60', '15.38', f'{PRICES[n % 3][1]}')): write(t, (X(-.13), f + s*.012, z + 1.50 - k*.135), r, .085, (1., .55, .18), 'HeroGlow', .006)
        write(str(2*n + (s > 0) + 1), (X(.38), f - s*.002, z + 1.78), r, .16, WHITE, out=.03); write('AI-95', (X(-.12), f + s*.024, z + 1.80), r, .12, WHITE, out=.006)
        for k in range(3):           # nozzles in their holsters and hoses that hang to the ground and back up
            a = X(-.02 + .20*k); c = [lin('2b2f33'), lin('c8161d'), lin('d8b32a')][k]; g = y + s*d
            b.box(a - .065, a + .065, *sorted((g - s*.01, g + s*.05)), z + .62, z + .98, 'HeroPaint', BLACK*1.5); b.box(a - .03, a + .03, *sorted((g + s*.03, g + s*.13)), z + .74, z + .94, 'HeroPaint', c); b.box(a - .02, a + .02, *sorted((g + s*.06, g + s*.11)), z + .56, z + .76, 'HeroPaint', GREY)
            t = np.linspace(0, 1, 13); P_ = np.stack([a + s*0 + .05*np.sin(t*np.pi), g + s*(.085 + .10*np.sin(t*np.pi)), z + .60 - .42*np.sin(t*np.pi)*1.0 + t*.38], 1); pipes.tube(P_, .016, 'HeroPaint', BLACK*1.3, 7)


# --- shop, car wash, price board --------------------------------------------------------------------------------------------------------------------------------
def pane(x0, x1, y, z0, z1, k):
    """One pane that looks to the front; the picture behind it is number k of 32."""
    cx, cy = k % 8, k//8; put('HeroPane', [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], np.tile([0, -1., 0], (4, 1)), [[0, 1, 2], [0, 2, 3]], [((cx + p)/8, (cy + q)/4) for p, q in ((.02, .02), (.98, .02), (.98, .98), (.02, .98))], np.full((4, 3), .9))


def walls(x0, x1, y0, y1, z0, z1, tone, front=False, step=1.5):
    """Plates on three (or four) sides of a body, 6 cm before it."""
    t = .06
    for u, v in ((x0, x0 + t), (x1 - t, x1)): a, c = cuts(y0 + (.0 if not front else t), y1 - t, step); b.box(u, v, a, c, z0, z1, 'HeroPaint', tones(tone, len(a), .012))
    a, c = cuts(x0, x1, step); b.box(a, c, y1 - t, y1, z0, z1, 'HeroPaint', tones(tone, len(a), .012))
    if front: b.box(a, c, y0, y0 + t, z0, z1, 'HeroPaint', tones(tone, len(a), .012))


def plinth(x0, x1, y0, y1, step):
    b.box(x0 - .10, x1 + .10, y0 - step, y1 + .02, FOOT, .13, 'HeroConcrete', KERB*.92)


def shop(q, brand, stone):
    x0, x1, y0, y1, h = q; main, line, wall, name, kind = brand; g = 3.05 if h < 4.8 else 3.5; y0 += 1.0; plinth(x0 + .12, x1 - .12, y0, y1 - .04, 1.0); f = .13
    b.box(x0 + .05, x1 - .05, y0 + .16, y1 - .05, f - .05, h - .30, 'HeroPaint', DARK*.5); walls(x0, x1, y0 + .10, y1, f, h - .10, wall)
    n = max(4, round((x1 - x0 - .6)/1.45)); e = np.linspace(x0 + .30, x1 - .30, n + 1); d = n//2; frame = main if stone else DARK
    for a, c in ((x0, x0 + .30), (x1 - .30, x1)): b.box(a, c, y0, y0 + .10, f, g, 'HeroPaint', main if stone else wall)
    b.box(e[1:-1] - .035, e[1:-1] + .035, y0 + .02, y0 + .15, f, g, 'HeroPaint', frame)
    for i in range(n):
        a, c = e[i] + .03, e[i + 1] - .03; k = int(dice.choice([0, 1, 8, 9, *range(16, 32)])); door = i in (d - 1, d)
        if door: b.box(a, c, y0 + .03, y0 + .14, 2.28, 2.36, 'HeroPaint', frame); b.box(a, c, y0 + .03, y0 + .14, f, f + .10, 'HeroPaint', GREY); m = c - .12 if i == d - 1 else a + .12; pipes.tube([(m, y0 - .02, .95), (m, y0 - .02, 1.75)], .017, 'HeroSteel', (.8, .8, .8)); b.box(m - .012, m + .012, y0 - .03, y0 + .10, 1.05, 1.08, 'HeroSteel', (.8,)*3); b.box(m - .012, m + .012, y0 - .03, y0 + .10, 1.62, 1.65, 'HeroSteel', (.8,)*3)
        else: b.box(a, c, y0 + .03, y0 + .14, f, f + .30, 'HeroPaint', frame); b.box(a, c, y0 + .04, y0 + .13, 2.44, 2.49, 'HeroPaint', frame)
        pane(a - .02, c + .02, y0 + .12, f + .05, g + .02, k)
    b.box(x0 + .10, x1 - .10, y0 + .20, y1 - .12, h - .31, h - .27, 'HeroPaint', SHEET*.8)
    # the band over the glass with the words, and what lies on the roof
    a, c = cuts(x0 - .06, x1 + .06, 2.6); b.box(a, c, y0 - .14, y0 + .10, g, h, 'HeroPaint', tones(main, len(a), .012)); b.box(x0 - .08, x1 + .08, y0 - .165, y0 - .02, g - .05, g + .05, 'HeroPaint', line if kind != 'red' else WHITE); b.box(x0 - .08, x1 + .08, y0 - .165, y0 + .12, h, h + .06, 'HeroPaint', WHITE)
    t = min(.46, (h - g)*.42); z = g + (h - g - t)/2 + .02; W = x1 - x0; words = ('KAFE', 'MARKET', 'OFİS') if W > 11 else ('MARKET',)
    for i, w in enumerate(words): write(w, (x0 + W*(i + .5)/len(words), y0 - .14, z), (1, 0, 0), t, WHITE*1.1)
    for u, v in ((x0, x0 + .12), (x1 - .12, x1)): b.box(u - .02*(u == x0), v + .02*(v == x1), y0 + .13, y1 + .02, h - .10, h + .04, 'HeroPaint', main)
    b.box(x0 + .13, x1 - .13, y1 - .12, y1 + .02, h - .10, h + .04, 'HeroPaint', main)
    for k in range(2 if W > 12 else 1): cooler(x0 + W*(.3 + .4*k), y1 - 1.5, h - .32)
    for k in np.linspace(x0 + .9, x1 - .9, 4 if W > 9 else 3): rod(k, y0 - .74, .07, .1, .95, 'HeroSteel', (.72, .73, .74), 14)


def cooler(x, y, z):
    b.box(x - .75, x + .75, y - .5, y + .5, z, z + .98, 'HeroPaint', WHITE*.9); b.box(x - .70, x + .70, y - .515, y - .49, z + .25, z + .80, 'HeroPaint', DARK); rod(x - .34, y, .27, z + .97, z + 1.02, 'HeroPaint', DARK, 20); rod(x + .34, y, .27, z + .97, z + 1.02, 'HeroPaint', DARK, 20)


def wash(q, brand):
    """A row of bays with roller doors."""
    x0, x1, y0, y1, h = q; main, line, wall, _, kind = brand; b.box(x0 + .05, x1 - .05, y0 + .36, y1 - .05, .05, h - .28, 'HeroPaint', DARK*.6); plinth(x0 + .12, x1 - .12, y0 + .06, y1 - .04, .04); walls(x0, x1, y0 + .36, y1, .12, h - .1, wall); n = 2 if x1 - x0 < 11 else 3; w = (x1 - x0)/n
    for i in range(n + 1): u = x0 + i*w; b.box(max(x0, u - .3), min(x1, u + .3), y0, y0 + .36, .12, 3.0, 'HeroPaint', main if kind != 'red' else WHITE)
    for i in range(n):
        a, c = x0 + i*w + (.3 if i else .3), x0 + (i + 1)*w - .3; z = np.arange(.14, 2.98, .118); b.box(a - .02, c + .02, y0 + .26, y0 + .34, z, z + .108, 'HeroPaint', tones(WHITE*.95, len(z), .012))
    b.box(x0 - .04, x1 + .04, y0 - .10, y0 + .32, 3.0, h, 'HeroPaint', main); b.box(x0 - .06, x1 + .06, y0 - .12, y0 + .34, h, h + .06, 'HeroPaint', WHITE); write('AVTOYUMA', ((x0 + x1)/2, y0 - .10, 3.28), (1, 0, 0), .42, WHITE*1.1, most=(x1 - x0)*.8)


def board(x, y, brand):
    """The price board: it shows its two broad sides to the cars that pass along the front."""
    main, line, _, name, _ = brand; t, w, top = .26, .78, 6.4; b.box(x - .40, x + .40, y - .95, y + .95, FOOT, .28, 'HeroConcrete', KERB*.95); b.box(x - t, x + t, y - w, y + w, .28, 4.55, 'HeroPaint', WHITE); b.box(x - t - .02, x + t + .02, y - w - .02, y + w + .02, 4.55, top, 'HeroPaint', main); b.box(x - t - .012, x + t + .012, y - w - .012, y - w + .09, .28, 4.55, 'HeroPaint', main)
    for s in (-1, 1):
        f, r = x + s*(t + .02), (0, s, 0); write(name, (f, y, 4.75), r, .30, WHITE*1.1, most=1.35)
        k = np.arange(16)*tau/16; q = [((.40 if i % 2 == 0 else .19)*sin(a), (.40 if i % 2 == 0 else .19)*cos(a)) for i, a in enumerate(k)]; pipes.plate_x(q, f, y, 5.75, s, .03, 'HeroPaint', line)          # a plain star of eight points, nobody's mark
        for i, (fuel, price) in enumerate(PRICES):
            z = 3.72 - i*.62; g = x + s*t; b.box(*sorted((g - s*.01, g + s*.02)), *sorted((y + s*.02, y + s*.70)), z, z + .44, 'HeroPaint', BLACK); write(price, (g + s*.02, y + s*.36, z + .09), r, .26, (1., .26, .10), 'HeroGlow', .008, most=.58); write(fuel, (g, y - s*.33, z + .13), r, .17, main if i != 2 else DARK, out=.012, most=.54)


def lay(name):
    global dice
    dice = np.random.default_rng(92); p = P[name]; brand = BRAND[p['brand']]; under = lambda x, y: next(q[4] for q in p['roofs'] if q[0] < x < q[1] and q[2] < y < q[3])
    for i, q in enumerate(p['roofs']): roof(q, brand, 'DİZEL' if i else None)
    for n, (x, y) in enumerate(p['isles']): isle(x, y, n, under(x, y), p, brand[0])
    if p['shop']: shop(p['shop'], brand, p['brand'] == 'blue')
    if p.get('wash'): wash(p['wash'], brand)
    if p['board']: board(*p['board'], brand)


def hull(name):
    """Posts, islands, pumps, shop, wash and board; not the roof: it hangs over cars, and lanes of the map run under some."""
    p = P[name]; h = mason.hull_box; L, W = ISLE; mason.hull.clear(); under = lambda x, y: next(q[4] for q in p['roofs'] if q[0] < x < q[1] and q[2] < y < q[3])
    for x, y in p['isles']:
        h(x - L/2, x + L/2, y - W/2, y + W/2, FOOT, HIGH); h(x - .60, x + .60, y - .32, y + .32, -.5, 2.1)
        for s in (-1, 1): a = x + s*(L/2 - 1.35); h(a - .28, a + .28, y - .28, y + .28, -.5, under(x, y))
    for q in (p['shop'], p.get('wash')):
        if q: h(q[0], q[1], q[2] + (1. if q is p['shop'] else 0.), q[3], FOOT, q[4])
    if p['board']: x, y = p['board']; h(x - .40, x + .40, y - .95, y + .95, FOOT, 6.4)
