"""Stone and print for the stations close under the street: slabs of any stone in courses, granite with waves, and the printed sheet with signs. A station's own file says which ones it takes: use(...)."""
import numpy as np
from math import pi
import core, posters, shallow
from pictures import band, orm, normal
from draw import Canvas, hexa
from posters import arrow

N = 2048
RED, GREEN, PURPLE, DARK, BLUE = 'd0202c', '1c8f6e', '7a4a9c', '3a3842', '1f56a6'
LINES = {'red': ('İçərişəhər', 'Sahil', '28 May', 'Gənclik', 'Nəriman Nərimanov', 'Ulduz', 'Koroğlu', 'Qara Qarayev', 'Neftçilər', 'Xalqlar Dostluğu', 'Əhmədli', 'Həzi Aslanov'),
         'green': ('Şah İsmayıl Xətai', 'Cəfər Cabbarlı', 'Nizami', 'Elmlər Akademiyası', 'İnşaatçılar', '20 Yanvar', 'Memar Əcəmi', 'Nəsimi', 'Azadlıq prospekti', 'Dərnəgül'), 'purple': ('Xocəsən', 'Avtovağzal', 'Memar Əcəmi', '8 Noyabr')}
COLOUR = dict(red=RED, green=GREEN, purple=PURPLE)


# ---- stone
def slabs(size=3., courses=(.3,), lengths=(.6, .8, 1.), colours=('b9b6b0',), odds=None, swirl='6e6a64', much=.45, scale=(2, 16), stretch=(1, 1.7), cloud=.05, spread=.04, joint=.0012, deep=.38, rough=.24, seed=1, pale='f0eee8', whiten=.25, brick=True):
    """Courses of slabs with swirls. size: metres of one picture; courses, lengths: sizes of the slabs; swirl: colour of the veins, much: how strong; joint: half its width; deep: how dark."""
    def art():
        n = N; r = np.random.default_rng(seed); s = seed*10; A, B, C, D = band(n, 1, 6, s + 1), band(n, *scale, s + 2, *stretch), band(n, 8, 70, s + 3), band(n, 90, 500, s + 4); m = n/size; h = []
        while sum(h) < size - 1e-6: h.append(courses[len(h) % len(courses)])
        H = np.r_[0, np.cumsum(h)]; H = np.round(H/H[-1]*n).astype(int); c = np.zeros((n, n, 3)); J = np.ones((n, n)); odds_ = odds or [1/len(colours)]*len(colours)
        for k in range(len(h)):
            y0, y1 = H[k], H[k + 1]; w = np.cumsum(r.choice(lengths, 40)); w = w[w < size - min(lengths)*.6]; cut = np.r_[0, w, size]; off = r.uniform(0, size) if brick else 0.
            for a, b in zip(cut[:-1], cut[1:]):
                px = (np.arange(n)/m - off - a) % size; on = np.nonzero(px < b - a)[0]; v = np.arange(y0, y1); U, V = np.meshgrid((px[on]*m).astype(int), v); o = r.integers(0, n, 2); q = ((V + o[0]) % n, (U + o[1]) % n)
                if r.random() < .5: q = ((V[::-1] + o[0]) % n, (U + o[1]) % n)
                base = hexa(colours[r.choice(len(colours), p=odds_)]); f = B[q] + .35*C[q]; k_ = np.clip(.5 + .5*A[q] + r.normal(0, .25), 0, 1.2)*much; S = (np.exp(-(f/.12)**2)*k_)[..., None]; P = (np.clip(.5 + .5*B[q], 0, 1)*whiten)[..., None]; g = r.normal(1, spread)*(1 + cloud*A[q] + .02*C[q] + .015*D[q])
                q3 = base*(1 - P) + hexa(pale)*P; c[np.ix_(v, on)] = (q3*(1 - S) + hexa(swirl)*S)*g[..., None]; e = np.minimum(np.minimum(px[on], b - a - px[on])[None], (np.minimum(v - y0, y1 - 1 - v)/m)[:, None]); J[np.ix_(v, on)] = np.clip((e - joint*.7)/(joint*2), 0, 1)
        return np.clip(c*(1 - deep + deep*J[..., None]), 0, 1), orm(.7 + .3*J, np.clip(rough + .03*C + .3*(1 - J), .1, 1), 0.), normal(.6*J + .02*C, .8)
    return art


def waves(dark='454c4d', pale='d6d2c8', warm='b3a283', warmth=.16, seed=3, swirl=.15, lines=(6, 130), rough=.16, much=.92):
    """Granite with dark flowing streaks (Koroğlu); one picture is 3 m, no joints: the slabs are cut from it.
    A row of random dark and pale lines, bent by a soft noise."""
    def art():
        n = N; s = seed*10; A, B, W, F = band(n, 1, 4, s + 1), band(n, 1, 5, s + 2, .5, 1.2), band(n, 5, 20, s + 3, .8, 1.4), band(n, 60, 420, s + 4, .7, 1.3)
        r = np.random.default_rng(s + 5); q = np.arange(n)/n; row = sum(np.sin(2*pi*(k*q + r.random()))*r.normal()/k**.25 for k in range(*lines)); row = np.sort(row).searchsorted(row)/n; B = .8*band(n, 1, 2, s + 7) + .3*B; t = (q[:, None] + q[None, :] + swirl*B + .006*W) % 1.; g = row[(t*n).astype(int) % n]
        soft = np.clip(.68 + .45*band(n, 2, 9, s + 6), .15, 1.); g = np.clip(1 - much*np.clip(1.25*(1 - g) - .25, 0, 1)**1.3*soft + .06*F, 0, 1); w = np.clip(.35 + .7*A, 0, 1)*warmth
        c = hexa(dark)*(1 - g[..., None]) + hexa(pale)*g[..., None]; c = c*(1 - w[..., None]) + hexa(warm)*w[..., None]*(.4 + .75*g[..., None]); return np.clip(c*(1 + .04*F[..., None]), 0, 1), orm(np.ones((n, n)), np.clip(rough + .03*W, .08, 1), 0.), None
    return art


def quilt(n_=8, tint='f3f3f1', depth=1.35, seed=9):
    """White panels of small cushions that stand on their points, n_ by n_ of them on one picture."""
    def art():
        n = N; q = (np.arange(n) + .5)/n*n_; x, y = np.meshgrid(q, q[::-1]); u, v = (x + y) % 1., (x - y) % 1.; h = (np.sin(pi*u)*np.sin(pi*v))**.62; seam = np.clip(np.minimum(np.minimum(u, 1 - u), np.minimum(v, 1 - v))/.035, 0, 1); g = .80 + .16*np.clip(h, 0, 1) + .04*seam; c = hexa(tint)*g[..., None]
        return np.clip(c, 0, 1), orm(.55 + .45*np.clip(h*1.5, 0, 1), np.full((n, n), .36), 0.), normal(h*depth*n/n_/22, 1.)
    return art


def travertine(tints=('d3c3a3', 'c4b08c', 'ddd0b4', 'b9a37d'), seed=17, joints=(8, 3)):
    """Slabs of travertine with upright bands and pores; one picture is 3.2 m by 3.2 m: joints[0] slabs across, joints[1] rows."""
    def art():
        n = N; B, F, P = band(n, 3, 60, seed, 1, .05), band(n, 80, 420, seed + 1, .8, .25), band(n, 60, 260, seed + 2, 1, .35); r = np.random.default_rng(seed); a, b = joints; T = np.array([hexa(t) for t in tints]); k = r.integers(len(T), size=(b, a)); off = r.random((b, a))*.10 + .95; x = (np.arange(n)*a//n)[None, :].repeat(n, 0); y = (np.arange(n)*b//n)[:, None].repeat(n, 1)
        sh = r.integers(n, size=(b, a)); B = np.take_along_axis(B, (np.arange(n)[None, :] + sh[y, x]) % n, 1); u, v = np.arange(n)*a/n % 1, np.arange(n)*b/n % 1; d = np.minimum(np.minimum(u, 1 - u)[None, :]*n/a, np.minimum(v, 1 - v)[:, None]*n/b); j = np.clip(d/2.2, 0, 1); pore = np.clip((P - 1.5)/.5, 0, 1); g = off[y, x]*(1 + .085*B + .025*F)*(1 - .22*pore)*(.72 + .28*j)
        return np.clip(T[k[y, x]]*g[..., None], 0, 1), orm(.8 + .2*j, np.clip(.30 + .05*F + .3*(1 - j) + .2*pore, .1, 1), 0.), None
    return art


def tiger(size=2.88, tile=(.576, .48), pale=('ece8df', 'e2dccf'), dark='7a4c2a', warm='c79a62', brown=.45, patch=.45, angle=.8, swirl=.10, lines=(3, 70), seed=1, joint=.0012, spread=.03, rough=.2):
    """Marble tiles with slanting dark streaks, neighbours cut open like the pages of a book (Memar Əcəmi). size must be a whole number of tiles. brown: how much of the stone is streaked, patch: how much that changes from place to place."""
    def art():
        n = N; r = np.random.default_rng(seed); s = seed*10; A, B, W, F = band(n, 1, 4, s + 1), band(n, 1, 7, s + 2), band(n, 6, 40, s + 3), band(n, 60, 420, s + 4); q = np.arange(n)/n; row = sum(np.sin(2*pi*(k*q + r.random()))*r.normal()/k**.35 for k in range(*lines)); row = np.sort(row).searchsorted(row)/n
        a, b = round(size/tile[0]), round(size/tile[1]); x, y = np.meshgrid((np.arange(n) + .5)/n*a, (np.arange(n) + .5)/n*b); i, j = x.astype(int), y.astype(int); u, v = (x - i)*size/a, (y - j)*size/b; w = np.where((i + j) % 2, size/a - u, u); off = (r.random((b, a//2 + 1)).repeat(2, 1)[:, :a])[j, i]
        t = ((w*np.cos(angle) + v*np.sin(angle))/size + off + swirl*B + .0015*W) % 1.; g = row[(t*n).astype(int) % n]; k = np.clip(brown + patch*A + r.normal(0, .14, (b, a))[j, i], .03, 1.); m = np.clip((g - (1 - k*.75))/.16, 0, 1); d = np.clip((g - (1 - k*.32))/.10, 0, 1); base = np.array([hexa(p) for p in pale])[r.integers(len(pale), size=(b, a))[j, i]]
        c = base*(1 - .75*m[..., None]) + hexa(warm)*.75*m[..., None]; c = c*(1 - .85*d[..., None]) + hexa(dark)*.85*d[..., None]; e = np.minimum(np.minimum(u, size/a - u), np.minimum(v, size/b - v)); J = np.clip((e - joint*.7)/(joint*2), 0, 1); h = r.normal(1, spread, (b, a))[j, i]*(1 + .035*W + .02*F)
        return np.clip(c*h[..., None]*(.62 + .38*J[..., None]), 0, 1), orm(.7 + .3*J, np.clip(rough + .03*W + .3*(1 - J), .1, 1), 0.), normal(.6*J, .8)
    return art


def plain(colour='f0eee9', vein='9aa0a4', much=.3, seed=5, rough=.2, rust=None):
    """Marble without joints, clouds and veins; one picture is 2.4 m."""
    def art():
        n = 1024; s = seed*10; A, B, C, D = band(n, 1, 7, s + 1), band(n, 2, 22, s + 2, 1, 2.2), band(n, 10, 90, s + 3), band(n, 90, 400, s + 4); f = B + .3*C; v = (np.exp(-(f/.07)**2)*np.clip(.6 + .6*A, 0, 1.2)*much)[..., None]; g = (.96 + .03*A + .02*B + .015*C + .01*D)[..., None]; c = g*hexa(colour)*(1 - v) + hexa(vein)*v
        if rust: u = (np.exp(-((f - .8)/.12)**2)*np.clip(A, 0, 1.2)*.4)[..., None]; c = c*(1 - u) + hexa(rust)*u
        return np.clip(c, 0, 1), orm(np.ones((n, n)), np.clip(rough + .03*B + .02*C, .08, 1), 0.), None
    return art


# ---- print
AT = {'screen': (0, 1440, 1000, 2040), 'trains': (1010, 1740, 1900, 2040), 'exit': (1010, 1430, 1900, 1730), 'trains2': (0, 1130, 890, 1430), 'exit2': (900, 1120, 1790, 1420), 'white': (1950, 1750, 1970, 1770), 'reader': (1920, 1900, 2020, 2010), 'guard': (1640, 1000, 2040, 1090)}          # left, foot, right, head
for i in range(16): AT[f'p{i}'] = (i % 8*204, 1020 - i//8*100, i % 8*204 + 192, 1110 - i//8*100)
for i, (k, w, h) in enumerate((('a0', 600, 780), ('a1', 600, 780), ('a2', 600, 780))): AT[k] = (i*612, 10, i*612 + w, 10 + h)          # room for a station's own pictures
uv = lambda k: tuple(q/N for q in AT[k])
def board(k, ground): a = AT[k]; return Canvas(a[2] - a[0], a[3] - a[1], ground)


def plate(k, col, text):
    c = board(k, '26282c'); w, h = c.w, c.h; c.rect(3, 3, w - 3, h - 3, col, 6); [c.ball(x, y, 4, 'c9ccce') for x in (12, w - 12) for y in (12, h - 12)]; t = text.split(' ', 1); L = [text] if len(text) < 11 or len(t) == 1 else t
    for i, q in enumerate(L): c.text(q.replace('i', 'İ').replace('ı', 'I').upper(), w/2, h/2 - 11 + (len(L) - 1)*15 - i*30, 23, 'f4f7f5', True, .5, w - 30)
    return c


def way(k, left, right, col):
    c = board(k, 'f5f5f2'); w, h = c.w, c.h; c.rect(20, h - 74, w - 20, h - 14, col); c.text('QATARA MİNİK', w/2, h - 58, 36, 'ffffff', True, .5); arrow(c, 60, 160, 26, pi, col, 12); [c.text(q, 110, 172 - 42*i, 30, '3b3f45', True, wide=w - 150) for i, q in enumerate(left) if q]; c.line([(20, 112), (w - 20, 112)], 4, col); arrow(c, w - 60, 60, 26, 0, col, 12); [c.text(q, 30, 70 - 42*i, 30, '3b3f45', True, wide=w - 140) for i, q in enumerate(right) if q]; return c


def split_line(name, line):
    L = LINES[line]; i = L.index(name); return L[:i][::-1], L[i + 1:]


def sheet(name, line, exits=((), ()), draw=None, time='14:05'):
    """Everything printed at one station: the screen over the platform, boards over the stairs, plates with the stations on both sides (p0.. those before it, then those after), and what `draw` ({key: function(canvas)}) adds.
    exits: for each end (azerbaijani, english) of what lies outside."""
    before, after = split_line(name, line); col = COLOUR[line]; L = LINES[line]; i = L.index(name); two = lambda q: (', '.join(q[:3]) + (',' if len(q) > 3 else ''), ', '.join(q[3:5] if len(q) > 5 else q[3:]) + (', ' + q[-1] if len(q) > 5 else '')) if q else ('', '')
    def art():
        s = Canvas(N, N, '8a8a88', .4); put = lambda k, c: s.paste(c, AT[k][0], AT[k][1]); c = board('screen', 'f5f7fa'); w, h = c.w, c.h; c.rect(0, h - 70, w, h, 'e6ebf2'); c.text(name, w/2, h - 50, 36, '2a3a55', True, .5); c.text(time, 30, h - 50, 32, '2a3a55', True); n = len(L) - 1; X = lambda j: 60 + j*(w - 120)/n; c.line([(60, 330), (w - 60, 330)], 9, col); [(c.ball(X(j), 330, 12, col), c.ball(X(j), 330, 6, 'ffffff')) for j in range(n + 1)]; c.ball(X(i), 330, 24, BLUE); c.ball(X(i), 330, 12, 'ffffff')
        c.rect(0, 0, w, 120, col); arrow(c, 60, 60, 30, pi, 'ffffff', 11); arrow(c, w - 60, 60, 30, 0, 'ffffff', 11); c.text(L[-1], 110, 66, 32, 'ffffff', True); c.text(L[0], w - 110, 66, 32, 'ffffff', True, 1.); c.text('2 dəq', 110, 22, 28, 'f6e9ec'); c.text('4 dəq', w - 110, 22, 28, 'f6e9ec', align=1.); put('screen', c)
        put('trains', way('trains', two(after), two(before), col)); put('trains2', way('trains2', two(before), two(after), col))
        for k, e in zip(('exit', 'exit2'), exits):
            c = board(k, 'f7f7f5'); w, h = c.w, c.h; c.rect(0, h - 90, w, h, 'f2d13a'); c.ball(54, h - 45, 32, '33363a'); arrow(c, 54, h - 45, 19, pi/2, 'ffffff', 8); c.text('Şəhərə çıxış', 106, h - 62, 42, '2c2f33', True); c.text('Exit to the city', 450, h - 60, 34, '8a7a2e'); [(c.text(a, 60, h - 134 - j*42, 25, '3b3f45', wide=400), c.text(b, 480, h - 134 - j*42, 23, '8d9198', wide=390)) for j, (a, b) in enumerate(e[:4])]; put(k, c)
        for j, t in enumerate(L): put(f'p{j}', plate(f'p{j}', col if j != i else {'red': '8f1424', 'green': '0f5f49', 'purple': '4d2a68'}[line], t))
        c = board('guard', 'f2f3f3'); c.text('Nəzarətçi', c.w/2, 28, 40, '3a4048', True, .5); put('guard', c); c = board('reader', '1f2124'); c.rect(12, 14, c.w - 12, c.h - 12, '3a2a2c', 6); c.rect(22, 40, c.w - 22, c.h - 22, 'c96a6a', 4); c.rect(30, 22, c.w - 30, 30, '7b7f84'); put('reader', c)
        put('white', Canvas(20, 20, 'f4f4f2')); E = np.zeros((N, N, 3)); lit = {'screen': .85, 'trains': .6, 'trains2': .6, 'exit': .45, 'exit2': .45, 'reader': .5}
        for k, f in (draw or {}).items():
            f, glow = f if isinstance(f, tuple) else (f, 0); c = board(k, 'f4f4f2'); f(c); put(k, c)
            if glow: lit[k] = glow
        for k, f in lit.items(): a = AT[k]; E[a[1]:a[3], a[0]:a[2]] = s.c[a[1]:a[3], a[0]:a[2]]*f
        return s.c, orm(np.ones((N, N)), np.clip(s.r, .1, 1), 0.), None, E
    return art


def use(stones, print_, granite=None):
    """The materials of a station: stones {material: (maker of the picture, metres of one picture)} stand in the place of Marble; mosaics stay out."""
    L = {}
    for k, v in core.LOOK.items():
        if k == 'Marble': L.update({m: ('own_' + m.lower(), 1, 1, None, q[1]) for m, q in stones.items()})
        if not k.startswith('Mosaic'): L[k] = v
    core.LOOK = L; core.shapes.TILE.update({m: q[1] for m, q in stones.items()}); core.ART.update({'own_' + m.lower(): q[0] for m, q in stones.items()}, granite=granite or shallow.granite, print=print_); core.shapes.PLAIN['Print'] = uv('white'); assert len(L) <= 11, len(L)
