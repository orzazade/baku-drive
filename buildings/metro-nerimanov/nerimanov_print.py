"""The pictures of Nəriman Nərimanov: white marble in courses, white marble with fire-coloured veins, the glaze of the columns, one printed sheet with the mosaic. All drawn here."""
import numpy as np
from math import cos, sin, tau, pi
import core, posters, shallow
from pictures import band, orm, normal
from draw import Canvas, hexa
from posters import arrow, mix

N = 2048
RED, GREEN, DARK, BLUE = 'd0202c', '1c8f6e', '3a3842', '1f56a6'
EAST = ('Həzi Aslanov', 'Əhmədli', 'Xalqlar Dostluğu', 'Neftçilər', 'Qara Qarayev', 'Koroğlu', 'Ulduz', 'Nəriman Nərimanov'); WEST = ('İçərişəhər', 'Sahil', '28 May', 'Gənclik'); GREENS = ('Dərnəgül', 'Azadlıq prospekti', 'Nəsimi', 'Memar Əcəmi', '20 Yanvar', 'İnşaatçılar', 'Elmlər Akademiyası', 'Nizami')
AT = {'mosaic': (0, 0, 1500, 650), 'screen': (0, 1440, 1000, 2040), 'trains': (1010, 1740, 1900, 2040), 'exit': (1010, 1430, 1900, 1730), 'trains2': (1510, 0, 2040, 178), 'open': (1010, 1310, 1610, 1410), 'white': (1950, 1750, 1970, 1770), 'kecid': (1800, 1200, 1992, 1316), 'bakmil': (1800, 1080, 1992, 1196)}
for i in range(8): AT[f'e{i}'] = (i*200, 1180, i*200 + 192, 1296); AT[f'g{i}'] = (i*200, 1060, i*200 + 192, 1176)
for i in range(4): AT[f'w{i}'] = (i*200, 1310, i*200 + 192, 1426); AT[f'look{i}'] = (i*450, 670, i*450 + 440, 1040)
uv = lambda k: tuple(q/N for q in AT[k])
COURSES = (.49, .22, .80, .24, .80, .18, .42)          # of the wall behind the track, from below: 3.15 m
FOOT, HIGH = -.10, 3.05


def board(k, ground): a = AT[k]; return Canvas(a[2] - a[0], a[3] - a[1], ground)


def white():
    """White marble in broad and narrow courses, soft grey clouds; one picture is 3.15 m."""
    n = 2048; r = np.random.default_rng(211); A, B, C, D = band(n, 1, 7, 21), band(n, 3, 26, 22, 1, 1.8), band(n, 12, 90, 23), band(n, 90, 500, 24); m = n/3.15; H = np.round(np.cumsum((0,) + COURSES)*m).astype(int); c = np.zeros((n, n, 3)); joint = np.ones((n, n))
    for k in range(7):
        y0, y1 = H[k], H[k + 1]; w = np.cumsum(r.choice([.85, 1.0, 1.1, 1.25] if COURSES[k] < .3 else [.70, .80, .95, 1.05], 6)); cut = np.r_[0, w[w < 2.6], 3.15]; off = r.uniform(0, 3.15)
        for a, b in zip(cut[:-1], cut[1:]):
            px = (np.arange(n)/m - off - a) % 3.15; on = np.nonzero(px < b - a)[0]; v = np.arange(y0, y1); U, V = np.meshgrid((px[on]*m).astype(int), v); o = r.integers(0, n, 2); q = ((V + o[0]) % n, (U + o[1]) % n); f = B[q] + .3*C[q]; vein = np.exp(-(f/.07)**2)*np.clip(.4 + .6*A[q], 0, 1.1); g = r.normal(.93, .016) + .020*A[q] + .018*B[q] + .008*C[q] + .006*D[q]; col = g[..., None]*hexa(('f7f5f1', 'f1f0ee', 'f6f2ea')[int(r.integers(3))]); c[np.ix_(v, on)] = col*(1 - .20*vein[..., None]) + hexa('8d8f92')*.20*vein[..., None]
            e = np.minimum(np.minimum(px[on], b - a - px[on])[None], (np.minimum(v - y0, y1 - 1 - v)/m)[:, None]*(.55 if k == 5 else 1)); joint[np.ix_(v, on)] = np.clip((e - .0014)/.0024, 0, 1)
    return np.clip(c*(.38 + .62*joint[..., None]), 0, 1), orm(.7 + .3*joint, np.clip(.24 + .02*C + .3*(1 - joint), .1, 1), 0.), normal(.6*joint + .01*C, .8)


def fire():
    """White and pale green marble with orange veins that run aslant, slabs of 60 cm; one picture is 2.4 m."""
    n = 2048; r = np.random.default_rng(223); A, B, C, D = band(n, 1, 5, 31), band(n, 1, 7, 32, 1, 1.7), band(n, 8, 80, 33), band(n, 80, 500, 34); m = n/2.4; c = np.zeros((n, n, 3)); joint = np.ones((n, n)); h = n//4; v = np.arange(h)
    for k in range(4):
        w = np.cumsum(r.choice([.62, .8, .95, 1.1], 5)); cut = np.r_[0, w[w < 1.9], 2.4]; off = r.uniform(0, 2.4)
        for a, b in zip(cut[:-1], cut[1:]):
            px = (np.arange(n)/m - off - a) % 2.4; on = np.nonzero(px < b - a)[0]; U, V = np.meshgrid((px[on]*m).astype(int), v); o = r.integers(0, n, 2); s = 1 if r.random() < .5 else -1; q = ((V + s*U//2 + o[0]) % n, (U//2 + o[1]) % n); f = B[q] + .05*C[q]; much = np.clip(.55 + .6*A[q] + r.normal(0, .5), 0, 1); vein = np.clip((f - .15)/.9, 0, 1)*np.clip(1.9 - f, .3, 1)*much; thin = np.exp(-((f - .30)/.05)**2)*np.clip(much, 0, 1); green = np.clip(.25 - B[q]*.6, 0, 1)*.7
            col = hexa('f4f1ea')*(1 - green[..., None]) + hexa('dbe4da')*green[..., None]; col = col*(1 - .85*vein[..., None]) + hexa(('e6a552', 'd88a42', 'ecbd78')[int(r.integers(3))])*.85*vein[..., None]; col = col*(1 - .40*thin[..., None]) + hexa('a8623a')*.40*thin[..., None]; c[np.ix_(v + k*h, on)] = col*(r.normal(.97, .02) + .015*C[q] + .008*D[q])[..., None]
            e = np.minimum(np.minimum(px[on], b - a - px[on])[None], (np.minimum(v, h - 1 - v)/m)[:, None]); joint[np.ix_(v + k*h, on)] = np.clip((e - .0009)/.0022, 0, 1)
    return np.clip(c*(.6 + .4*joint[..., None]), 0, 1), orm(.7 + .3*joint, np.clip(.22 + .02*C + .3*(1 - joint), .1, 1), 0.), None


def glaze():
    """Glazed ceramic, 1 m, pale: the glaze ran and stands thicker here and there, green and brown in it."""
    n = 1024; A, B, C = band(n, 1, 5, 41), band(n, 2, 24, 42, .3, 1.6), band(n, 40, 300, 43); g = .93 + .014*A + .014*B + .008*C; green = np.clip(.16*A + .07*B, 0, 1)[..., None]; brown = np.clip(-.14*A - .07*B, 0, 1)[..., None]; c = g[..., None]*(1 - green*[.20, .05, .14])*(1 - brown*[.08, .18, .24])
    return np.clip(c, 0, 1), orm(np.ones((n, n)), np.clip(.16 + .02*B + .01*C, .06, 1), 0.), None


def plate(k, col, text):
    c = board(k, '26282c'); w, h = c.w, c.h; c.rect(3, 3, w - 3, h - 3, col, 6); [c.ball(x, y, 4, 'c9ccce') for x in (12, w - 12) for y in (12, h - 12)]; t = text.split(' ', 1); L = [text] if len(text) < 9 or len(t) == 1 else t
    for i, q in enumerate(L): c.text(q.replace('i', 'İ').replace('ı', 'I').upper(), w/2, h/2 - 11 + (len(L) - 1)*16 - i*32, 25, 'f4f7f5', True, .5, w - 28)
    return c


def stones(c, size, seed):
    """Turns a drawing into a mosaic: every stone in one colour, a little off its neighbours, dark lines between."""
    r = np.random.default_rng(seed); h, w = c.c.shape[:2]; y, x = np.mgrid[0:h, 0:w]; row = y//size; x2 = x + (row % 2)*(size//2) + (3*np.sin(row*1.7)).astype(int); col = x2//size; my, mx = np.minimum(row*size + size//2, h - 1), np.clip(col*size + size//2 - (row % 2)*(size//2), 0, w - 1); k = r.normal(1, .13, (h//size + 2, w//size + 4)); hue = r.normal(0, .035, (h//size + 2, w//size + 4, 3)); g = ((y % size == 0) | (x2 % size == 0))[..., None]
    c.c[:] = np.clip((c.c[my, mx]*k[row, col][..., None] + hue[row, col])*np.where(g, .55, 1.), 0, 1); return c


def mosaic():
    """Our own picture for the place over the stairs: folded cloths and leaves to both sides of a sun on red. The real one shows a portrait, which is left out."""
    c = board('mosaic', '8a2a1c'); w, h = c.w, c.h; r = np.random.default_rng(7)
    swath = lambda x, b, col, s, a=26: c.poly([(x + a*sin(q*3.1 + s) + s*8*q, q*h) for q in np.linspace(0, 1, 14)] + [(x + b + a*sin(q*3.1 + s + .5) + s*8*q, q*h) for q in np.linspace(1, 0, 14)], col)
    for x, b, col, s in ((-30, 80, '5a3a24', 1.), (40, 80, 'c4522a', 1.2), (110, 60, '3f8a3a', 1.), (165, 70, '8fc04a', 1.3), (230, 50, '2f6b3a', .8), (275, 70, 'e08a3a', .6), (340, 60, '5f6a78', .9), (395, 60, 'a86a34', .4), (450, 60, 'd9a45a', .3), (505, 40, '6b4426', .2)): swath(x, b, col, s); swath(w - x - b, b, col if col[0] != '8' else 'b5402a', -s)
    c.rect(545, 0, w - 545, h, 'c8321e'); m = (w/2, h*.52)
    for k in range(24): a = tau*k/24; b = .085; R = 300 if k % 2 else 235; c.poly([(m[0] + 120*cos(a - b), m[1] + 120*sin(a - b)), (m[0] + R*cos(a), m[1] + R*sin(a)), (m[0] + 120*cos(a + b), m[1] + 120*sin(a + b))], ('e9a03a', 'f0c860')[k % 2])
    for q, col in ((128, '7a1f18'), (112, 'f2d27a'), (84, 'd9642a'), (56, 'f0b84a'), (26, '7a1f18')): c.ball(*m, q, col)
    for s in (1, -1):
        for k in range(5): a = pi/2 - s*(.95 + k*.30); x, y = m[0] + s*(172 + 6*k), 40 + k*118; c.poly([(x, y), (x + s*26, y + 34), (x + s*14, y + 92), (x - s*6, y + 60)], ('4f8f3e', '2f6b3a')[k % 2])
        c.rect(m[0] + s*200 - 5, 0, m[0] + s*200 + 5, h, '6b4426')
    return stones(c, 9, 3)


def looks(k, i):
    """Pictures for the slanting niches, where the station shows photos of films: four plain landscapes of shapes."""
    c = board(k, ('16181e', '1d1a18', '151b1c', '1b1720')[i]); w, h = c.w, c.h; P = (('e8c46a', '3f6f8f', '274a63', 'e9e4d6'), ('e08a4a', '8c3b2f', '4f2a2a', 'f0d9b0'), ('d9e4dc', '4f8f6e', '2a5a4a', 'c9a24a'), ('d8a8c8', '6c5a94', '3d3560', 'f0e2ee'))[i]; c.rect(70, 50, w - 70, h - 50, mix(P[1], 'ffffff', .55)); c.ball(w*(.35 + .1*i), h*.62, 44, P[0])
    for j, col in enumerate(P[1:3]): c.poly([(70, 50)] + [(70 + (w - 140)*q, 50 + (h - 100)*(.42 - .16*j + .13*sin(q*(5 + i + 2*j) + i*1.3 + j))) for q in np.linspace(0, 1, 24)] + [(w - 70, 50)], col)
    [c.line([(w*.5 + 26*q, 70), (w*.5 + 26*q, 120 + 14*((q*q + i) % 5))], 5, P[3]) for q in range(-4, 5)]; return c


TO_E, TO_W = ('Bakmil, Ulduz, Koroğlu, Qara Qarayev,', 'Neftçilər, Həzi Aslanov'), ('Gənclik, 28 May, Sahil,', 'İçərişəhər')


def way(k, left, right):
    """The board over the stairs: which side for which stations. Drawn 890 wide, for the second end made smaller."""
    a = AT[k]; g = (a[2] - a[0])/890; c = board(k, 'f5f5f2'); w, h = c.w, c.h; c.rect(20*g, h - 74*g, w - 20*g, h - 14*g, RED); c.text('QATARA MİNİK', w/2, h - 58*g, 36*g, 'ffffff', True, .5); arrow(c, 60*g, 160*g, 26*g, pi, RED, 12*g); [c.text(q, 110*g, (172 - 42*i)*g, 30*g, '9c2430', True, wide=w - 150*g) for i, q in enumerate(left)]; c.line([(20*g, 112*g), (w - 20*g, 112*g)], 4*g, RED); arrow(c, w - 60*g, 60*g, 26*g, 0, RED, 12*g); [c.text(q, 30*g, (70 - 42*i)*g, 30*g, '9c2430', True, wide=w - 140*g) for i, q in enumerate(right)]; return c


def sheet():
    s = Canvas(N, N, '8a8a88', .4); put = lambda k, c: s.paste(c, AT[k][0], AT[k][1]); put('mosaic', mosaic()); [put(f'look{i}', looks(f'look{i}', i)) for i in range(4)]
    c = board('screen', 'f5f7fa'); w, h = c.w, c.h; c.rect(0, h - 70, w, h, 'e6ebf2'); c.text('Nəriman Nərimanov', w/2, h - 50, 36, '2a3a55', True, .5); c.text('14:05', 30, h - 50, 32, '2a3a55', True); c.line([(60, 330), (w - 60, 330)], 9, RED); [(c.ball(60 + i*(w - 120)/12, 330, 12, RED), c.ball(60 + i*(w - 120)/12, 330, 6, 'ffffff')) for i in range(13)]; x = 60 + 4*(w - 120)/12; c.ball(x, 330, 24, BLUE); c.ball(x, 330, 12, 'ffffff')
    c.rect(0, 0, w, 120, 'c23a46'); arrow(c, 60, 60, 30, pi, 'ffffff', 11); arrow(c, w - 60, 60, 30, 0, 'ffffff', 11); c.text('Həzi Aslanov', 110, 66, 32, 'ffffff', True); c.text('İçərişəhər', w - 110, 66, 32, 'ffffff', True, 1.); c.text('3 dəq', 110, 22, 28, 'f6d9dc'); c.text('5 dəq', w - 110, 22, 28, 'f6d9dc', align=1.); put('screen', c)
    for k, L, R in (('trains', TO_E, TO_W), ('trains2', TO_W, TO_E)): put(k, way(k, L, R))
    c = board('exit', 'f7f7f5'); w, h = c.w, c.h; c.rect(0, h - 90, w, h, 'f2d13a'); c.ball(54, h - 45, 32, '33363a'); arrow(c, 54, h - 45, 19, pi/2, 'ffffff', 8); c.text('Şəhərə çıxış', 106, h - 62, 42, '2c2f33', True); c.text('Exit to the city', 450, h - 60, 34, '8a7a2e'); [(c.text(a, 60, h - 134 - i*42, 25, '3b3f45'), c.text(b, 480, h - 134 - i*42, 23, '8d9198')) for i, (a, b) in enumerate((('Təbriz küçəsi', 'Tabriz street'), ('Nərimanov parkı', 'Narimanov park'), ('Heydər Əliyev Mərkəzi', 'Heydar Aliyev Centre'), ('Ağa Nemətulla küçəsi', 'Aga Nematulla street')))]; put('exit', c)
    for i, t in enumerate(EAST): put(f'e{i}', plate(f'e{i}', RED if i < 7 else '7d1626', t))
    for i, t in enumerate(GREENS): put(f'g{i}', plate(f'g{i}', GREEN, t))
    for i, t in enumerate(WEST): put(f'w{i}', plate(f'w{i}', RED, t))
    put('kecid', plate('kecid', DARK, 'Keçid')); put('bakmil', plate('bakmil', RED, 'Bakmil')); c = board('open', 'dfe3e6'); c.text('Giriş   Entrance', c.w/2, 32, 40, '2f6f74', True, .5); put('open', c); put('white', Canvas(20, 20, 'f4f4f2')); E = np.zeros((N, N, 3))
    for k, f in (('screen', .85), ('trains', .6), ('trains2', .6), ('exit', .45)): a = AT[k]; E[a[1]:a[3], a[0]:a[2]] = s.c[a[1]:a[3], a[0]:a[2]]*f
    return s.c, orm(np.ones((N, N)), np.clip(s.r, .1, 1), 0.), None, E


def use():
    L = {}
    for k, v in core.LOOK.items():
        if k == 'Marble': L['MarbleWhite'] = ('marble_white', 1, 1, None, 3.15); L['MarbleFire'] = ('marble_fire', 1, 1, None, 2.4); L['Glaze'] = ('glaze', 1, 1, None, 1.)
        elif not k.startswith('Mosaic'): L[k] = v
        if k == 'Marble': L[k] = v
    core.LOOK = L; core.shapes.TILE.update(MarbleWhite=3.15, MarbleFire=2.4, Glaze=1.); core.ART.update(marble_white=white, marble_fire=fire, glaze=glaze, granite=shallow.granite, print=sheet); core.shapes.PLAIN['Print'] = uv('white')
