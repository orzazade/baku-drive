"""The pictures of 28 May: the marble with its golden veins, and one sheet with everything printed. All drawn here."""
import numpy as np
from math import cos, sin, tau, pi
import core, posters
from pictures import band, orm, normal
from draw import Canvas, hexa
from posters import arrow, mix

ARTIST = 1
N = 2048
AT = {'exit': (0, 1700, 1000, 2040), 'change': (1010, 1700, 1610, 2040), 'pillar': (1620, 1700, 1900, 2040), 'screen': (0, 1080, 1000, 1690), 'green': (0, 1010, 2040, 1060), 'red': (0, 950, 1000, 1000), 'black': (1010, 950, 1600, 1000), 'board': (1010, 1080, 2040, 1620), 'rules': (0, 440, 640, 940), 'guard': (650, 860, 1000, 930), 'pin': (1650, 940, 1710, 1005), 'plans': (650, 440, 1290, 850), 'white': (1950, 1750, 1970, 1770), 'open': (1300, 700, 1900, 800), 'way': (1300, 560, 2000, 690)}
uv = lambda k: tuple(q/N for q in AT[k])
YELLOW, GREEN, RED, NIGHT, BLUE = 'f2d13a', '159a7a', 'c21f33', '241726', '1f56a6'


def board(k, ground): a = AT[k]; return Canvas(a[2] - a[0], a[3] - a[1], ground)


def marble():
    """White marble in sheets of .56 by .7 to 1.2 m with slanting golden-brown veins; one picture is 2.24 m."""
    n = 2048; r = np.random.default_rng(281); A, B, C, D = band(n, 1, 7, 1, 1, 3.), band(n, 1, 22, 2, 1, 16.), band(n, 4, 90, 3, 1, 6.), band(n, 90, 500, 4); c = np.zeros((n, n, 3)); joint = np.ones((n, n)); rough = np.zeros((n, n)); m = n/2.24
    Y, X = np.mgrid[0:n, 0:n]
    for k in range(4):
        y0, y1 = k*n//4, (k + 1)*n//4; w = r.choice([.75, .95, 1.1, 1.2], 4); w = np.cumsum(w[:2]); cut = np.r_[0, w[w < 1.7], 2.24]; off = r.uniform(0, 2.24)
        for a, b in zip(cut[:-1], cut[1:]):
            px = ((np.arange(n)/m - off - a) % 2.24); on = np.nonzero(px < b - a)[0]; u = px[on]*m; v = np.arange(y0, y1) - y0; U, V = np.meshgrid(u, v); t = r.uniform(.45, 1.05)*r.choice([1, 1, 1, -1]); o = r.integers(0, n, 2)
            i, j = (np.round(U*sin(t) + V*cos(t)).astype(int) + o[0]) % n, (np.round(U*cos(t) - V*sin(t)).astype(int) + o[1]) % n; q = (j, i)          # the veins of this sheet run its own way
            f = B[q] + .30*C[q]; much = np.clip(A[q]*.45 + .55 + r.normal(0, .3), .1, 1.3); thick = np.clip(.022 + .02*A[q], .008, .08); line = np.clip(np.exp(-(f/thick)**2)*(.45 + .5*C[q]) + .7*np.exp(-((f - .55)/.03)**2)*np.clip(C[q], 0, 1), 0, 1)*np.clip(much, 0, 1); soft = np.clip(np.exp(-((f - .25)/.33)**2)*much, 0, 1)
            g = (.88 + .025*A[q] + .008*C[q] + .006*D[q])*r.normal(1, .022); warm = r.uniform(0, .35); q3 = g[..., None]*(hexa('faf7f1')*(1 - warm) + hexa('f3e6cc')*warm); q3 = q3*(1 - soft[..., None]*.42) + hexa('dcbd88')*soft[..., None]*.42; q3 = q3*(1 - line[..., None]*.7) + hexa('80592c')*line[..., None]*.7
            c[np.ix_(np.arange(y0, y1), on)] = q3; e = np.minimum(np.minimum(px[on], b - a - px[on])[None], (np.minimum(v, y1 - y0 - 1 - v)/m)[:, None]); joint[np.ix_(np.arange(y0, y1), on)] = np.clip((e - .0008)/.0022, 0, 1); rough[np.ix_(np.arange(y0, y1), on)] = .20 + .03*C[q] + .05*line
    c = c*(.60 + .40*joint[..., None]); return np.clip(c, 0, 1), orm(.75 + .25*joint, np.clip(rough + .3*(1 - joint), .08, 1), 0.), normal(.5*joint, .8)


def stops(k, col, names, xs, text=20):
    """A straight piece of a line of the map with white dots and names, as it is stuck on the marble."""
    c = board(k, col); h = c.h
    for x, t in zip(xs, names): c.ball(x, h/2, h*.33, 'f6f6f2'); c.text(t, x + h*.55, h/2 - 9, text, 'ffffff', True)
    return c


def khatam(c, x, y, r, col, w):
    """An eight-cornered star of two squares."""
    for a in (0, pi/4): P = [(x + r*cos(a + i*pi/2), y + r*sin(a + i*pi/2)) for i in range(5)]; c.line(P, w, col)


def sheet():
    s = Canvas(N, N, '8a8a88', .4); put = lambda k, c: s.paste(c, AT[k][0], AT[k][1])
    c = board('exit', 'f7f7f5'); w, h = c.w, c.h; c.rect(0, h - 100, w, h, YELLOW); c.ball(60, h - 50, 34, '33363a'); arrow(c, 60, h - 50, 20, pi/2, 'ffffff', 8); c.text('Şəhərə çıxış', 118, h - 68, 44, '2c2f33', True); c.text('Exit to the city', 480, h - 66, 38, '8a7a2e')
    for i, (a, b) in enumerate((('Dəmiryol vağzalı', 'Railway station'), ('Cəfər Cabbarlı meydanı', 'Jafar Jabbarli square'), ('Azadlıq prospekti', 'Azadlig avenue'), ('Səməd Vurğun bağı', 'Samad Vurgun garden'), ('Dilarə Əliyeva küçəsi', 'Dilara Aliyeva street'))): c.text(a, 130, h - 146 - i*40, 24, '3b3f45'); c.text(b, 560, h - 146 - i*40, 22, '8d9198')
    put('exit', c)
    c = board('change', 'eef1f2'); w, h = c.w, c.h; c.rect(0, h - 46, w, h, GREEN); c.ball(52, h - 130, 34, '1c1e20'); arrow(c, 52, h - 130, 19, 0, 'ffffff', 8); c.text('Cəfər Cabbarlı', 108, h - 122, 40, '26292d', True); c.text('stansiyasına keçid', 108, h - 170, 34, '26292d', True); c.text('Change for Jafar Jabbarly', 40, h - 250, 32, '9aa0a6', wide=w - 70); put('change', c)
    c = board('pillar', 'f3f5f7'); w, h = c.w, c.h; c.rect(0, h - 50, w, h, RED); c.text('28 May', w/2, h/2 - 14, 50, '26292d', True, .5); c.text('28 May', w/2, h/2 - 78, 34, 'a4aab0', align=.5); c.line([(30, 40), (w - 30, 40)], 6, RED); put('pillar', c)
    c = board('screen', 'f4f7fb'); w, h = c.w, c.h; c.rect(0, h - 70, w, h, 'e3ebf5'); c.text('02:17', 30, h - 50, 32, '2a3a55', True); c.text('28 May', w/2, h - 50, 34, '2a3a55', True, .5); c.ball(w - 50, h - 35, 22, BLUE); c.text('M', w - 50, h - 48, 26, 'ffffff', True, .5)
    P = [(60, 330), (260, 330), (360, 300), (560, 300), (660, 360), (w - 60, 360)]; c.line(P, 9, RED); Q = [(120, 220), (360, 220), (470, 290), (560, 296), (680, 230), (w - 90, 230)]; c.line(Q, 9, GREEN)
    for x, y, col in [(60, 330, RED), (160, 330, RED), (700, 360, RED), (780, 360, RED), (860, 360, RED), (940, 360, RED), (120, 220, GREEN), (230, 220, GREEN), (720, 230, GREEN), (800, 230, GREEN), (880, 230, GREEN)]: c.ball(x, y, 11, col); c.ball(x, y, 6, 'ffffff')
    c.ball(515, 298, 20, BLUE); c.ball(515, 298, 11, 'ffffff'); c.rect(0, 0, w, 120, GREEN); arrow(c, 60, 60, 30, pi, 'ffffff', 11); arrow(c, w - 60, 60, 30, 0, 'ffffff', 11); c.text('Həzi Aslanov', 110, 66, 32, 'ffffff', True); c.text('Hazi Aslanov', 110, 22, 28, 'd3efe6'); c.text('İçərişəhər', w - 110, 66, 32, 'ffffff', True, 1.); c.text('Icheri Sheher', w - 110, 22, 28, 'd3efe6', align=1.); put('screen', c)
    put('green', stops('green', GREEN, ('Dərnəgül', 'Azadlıq prospekti', 'Nəsimi', 'Memar Əcəmi', '20 Yanvar', 'İnşaatçılar', 'Elmlər Akademiyası', 'Nizami'), (30, 230, 500, 670, 920, 1120, 1360, 1720)))
    put('red', stops('red', RED, ('İçərişəhər', 'Sahil'), (30, 480), 24)); put('black', stops('black', NIGHT, ('Xocəsən', 'Avtovağzal'), (30, 260), 24)); c = board('pin', 'f1ece2'); c.ball(30, 36, 27, BLUE); c.poly([(8, 24), (52, 24), (30, 0)], BLUE); c.ball(30, 37, 12, 'f6f6f2'); put('pin', c)
    c = board('board', 'cfc028'); w, h = c.w, c.h; X = np.arange(60, w, 120)
    for i in range(12): a = AT['board']; c.rect(0, h*i/12, w, h*(i + 1)/12 + 1, mix('b9b31f', 'e3cf33', i/11))
    for x in X:
        for y in range(60, h, 120): khatam(c, x, y, 44, 'd9cc48', 3); khatam(c, x, y, 24, 'd9cc48', 2)
    c.text('Hər səfər', w/2, h/2 + 40, 62, '3a3a22', True, .5); c.text('bir görüşdür', w/2, h/2 - 50, 62, '3a3a22', True, .5); put('board', c)
    c = board('rules', '1a8f73'); w, h = c.w, c.h
    for j in range(2):
        for i in range(5): x, y = 14 + i*125, 70 + j*215; c.rect(x, y, x + 112, y + 195, 'eef3f1', 6); c.ball(x + 56, y + 120, 34, ('2b6f5e', 'c2403a')[(i + j) % 2]); c.ball(x + 56, y + 120, 25, 'eef3f1'); c.line([(x + 56, y + 134), (x + 56, y + 112), (x + 46, y + 100)], 6, '2a3a35'); c.ball(x + 56, y + 141, 5, '2a3a35'); [c.rect(x + 14, y + 22 + q*16, x + 98 - q*14, y + 28 + q*16, '7f918b') for q in range(3)]
    c.text('Metroda davranış qaydaları', w/2, 24, 24, 'ffffff', True, .5); put('rules', c)
    c = board('guard', 'e8cf3c'); c.text('NƏZARƏTÇİ', c.w/2, 20, 36, '2a2c2e', True, .5); put('guard', c); c = board('open', '2d9b4f'); c.text('Giriş   Entrance', c.w/2, 32, 40, 'ffffff', True, .5); put('open', c)
    c = board('way', 'eef1f2'); c.rect(0, c.h - 24, c.w, c.h, GREEN); arrow(c, 60, 52, 30, 0, '1c1e20', 11); c.text('Cəfər Cabbarlı', 120, 58, 40, '26292d', True); c.text('Jafar Jabbarly', 120, 14, 30, '8f959b'); put('way', c)
    c = board('plans', 'eef2f0'); w, h = c.w, c.h; r = np.random.default_rng(28); c.rect(0, h - 50, w, h, BLUE); c.text('Stansiyanın ətrafı', 20, h - 36, 24, 'ffffff', True); [c.rect(x, y, x + r.uniform(26, 90), y + r.uniform(20, 60), mix('d9cfb8', 'c9d6c0', r.random())) for x, y in r.uniform(0, 1, (60, 2))*[w - 90, h - 120]]; c.line([(0, 90), (w, 150)], 16, 'ffffff'); c.line([(230, 0), (300, h - 50)], 14, 'ffffff'); c.line([(470, 0), (430, h - 50)], 12, 'ffffff'); c.ball(276, 122, 20, RED); c.text('M', 276, 113, 20, 'ffffff', True, .5); put('plans', c)
    put('white', Canvas(20, 20, 'f4f4f2')); E = np.zeros((N, N, 3))
    for k, f in (('screen', .85), ('exit', .35), ('open', .5), ('guard', .4), ('rules', .45)): a = AT[k]; E[a[1]:a[3], a[0]:a[2]] = s.c[a[1]:a[3], a[0]:a[2]]*f
    return s.c, orm(np.ones((N, N)), np.clip(s.r, .1, 1), 0.), None, E


def use():
    """Puts these pictures in the place of those of Metro.glb, for this file only."""
    core.LOOK = {k: v for k, v in core.LOOK.items() if not k.startswith('Mosaic')}; core.LOOK['Marble'] = core.LOOK['Marble'][:4] + (2.4,); L = {}
    for k, v in core.LOOK.items(): L[k] = v; L.update({'MarbleGold': ('marble_gold', 1, 1, None, 2.24)} if k == 'Marble' else {})
    core.LOOK = L; core.shapes.TILE['MarbleGold'] = 2.24; core.ART['marble_gold'] = marble; core.ART['print'] = sheet; core.shapes.PLAIN['Print'] = uv('white')
