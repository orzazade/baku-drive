"""The pictures of Gənclik: rose-beige stone of the walls, grey marble of the columns, one printed sheet. All drawn here."""
import numpy as np
from math import cos, sin, tau, pi
import core, posters, shallow
from pictures import band, orm, normal
from draw import Canvas, hexa
from posters import arrow, mix

ARTIST = 1
N = 2048
RED, GREEN, DARK, BLUE = 'd0202c', '1c8f6e', '3a3842', '1f56a6'
GREENS = ('Dərnəgül', 'Azadlıq prospekti', 'Nəsimi', 'Memar Əcəmi', '20 Yanvar', 'İnşaatçılar', 'Elmlər Akademiyası', 'Nizami', 'Cəfər Cabbarlı', 'Şah İsmayıl Xətai'); REDS = ('İçərişəhər', 'Sahil', '28 May', 'Gənclik')
AT = {'screen': (0, 1440, 1000, 2040), 'trains': (1010, 1740, 1900, 2040), 'exit': (1010, 1430, 1900, 1730), 'trains2': (0, 270, 890, 570), 'white': (1950, 1750, 1970, 1770), 'open': (1010, 1320, 1610, 1420), 'keep': (1920, 1500, 2040, 1620)}
for i in range(10): AT[f'g{i}'] = (i*200, 1200, i*200 + 192, 1290)
for i in range(4): AT[f'r{i}'] = (i*200, 1100, i*200 + 192, 1190)
AT['kecid'] = (800, 1100, 992, 1190)
for i in range(4): AT[f'round{i}'] = (i*505, 590, i*505 + 490, 1080)
uv = lambda k: tuple(q/N for q in AT[k])


def board(k, ground): a = AT[k]; return Canvas(a[2] - a[0], a[3] - a[1], ground)


def rose():
    """Beige and rose stone with brown swirls, in courses of uneven height; one picture is 3 m."""
    n = 2048; r = np.random.default_rng(101); A, B, C, D = band(n, 1, 6, 1), band(n, 2, 16, 2, 1, 1.7), band(n, 8, 70, 3), band(n, 90, 500, 4); m = n/3.; H = np.cumsum([0, .42, .50, .34, .56, .40, .46, .32]); H = np.round(H/H[-1]*n).astype(int); c = np.zeros((n, n, 3)); joint = np.ones((n, n))
    for k in range(7):
        y0, y1 = H[k], H[k + 1]; w = np.cumsum(r.choice([.55, .7, .85, 1.0], 6)); cut = np.r_[0, w[w < 2.55], 3.]; off = r.uniform(0, 3)
        for a, b in zip(cut[:-1], cut[1:]):
            px = (np.arange(n)/m - off - a) % 3.; on = np.nonzero(px < b - a)[0]; v = np.arange(y0, y1); U, V = np.meshgrid((px[on]*m).astype(int), v); o = r.integers(0, n, 2); q = ((V + o[0]) % n, (U + o[1]) % n); kind = r.choice(5, p=[.38, .20, .16, .16, .10]); base = hexa(('d9c6a6', 'cdb48c', 'd8bda6', 'b7ab98', 'c3a47c')[kind]); f = B[q] + .35*C[q]; much = np.clip(.5 + .5*A[q] + r.normal(0, .25), 0, 1.2)
            swirl = np.exp(-(f/.10)**2)*much; pale = np.clip(.5 + .5*B[q], 0, 1); g = r.normal(1, .035)*(1 + .035*A[q] + .02*C[q] + .015*D[q]); q3 = base*(1 - .30*pale[..., None]) + hexa('eee2cd')*.30*pale[..., None]; q3 = q3*(1 - .52*swirl[..., None]) + hexa('80603c' if kind != 3 else '5f5c58')*.52*swirl[..., None]; c[np.ix_(v, on)] = q3*g[..., None]
            e = np.minimum(np.minimum(px[on], b - a - px[on])[None], (np.minimum(v - y0, y1 - 1 - v)/m)[:, None]); joint[np.ix_(v, on)] = np.clip((e - .0009)/.0025, 0, 1)
    return np.clip(c*(.62 + .38*joint[..., None]), 0, 1), orm(.7 + .3*joint, np.clip(.24 + .03*C + .3*(1 - joint), .1, 1), 0.), normal(.6*joint + .02*C, .8)


def grey():
    """Pale grey marble without joints: clouds, bluish and rusty veins; one picture is 2.4 m."""
    n = 1024; A, B, C, D = band(n, 1, 7, 11), band(n, 2, 22, 12, 1, 2.2), band(n, 10, 90, 13), band(n, 90, 400, 14); f = B + .3*C; vein = np.exp(-(f/.045)**2)*np.clip(.6 + .6*A, 0, 1.2); rust = np.exp(-((f - .8)/.10)**2)*np.clip(A, 0, 1.2); g = .90 + .028*A + .018*B + .015*C + .010*D
    c = g[..., None]*hexa('f3f3f0'); c = c*(1 - .42*vein[..., None]) + hexa('6e767c')*.42*vein[..., None]; c = c*(1 - .35*rust[..., None]) + hexa('b08d6a')*.35*rust[..., None]; return np.clip(c, 0, 1), orm(np.ones((n, n)), np.clip(.20 + .03*B + .02*C, .08, 1), 0.), None


def plate(k, col, text):
    c = board(k, '26282c'); w, h = c.w, c.h; c.rect(3, 3, w - 3, h - 3, col, 6); [c.ball(x, y, 4, 'c9ccce') for x in (12, w - 12) for y in (12, h - 12)]; t = text.split(' ', 1); L = [text] if len(text) < 11 or len(t) == 1 else t
    for i, q in enumerate(L): c.text(q.replace('i', 'İ').replace('ı', 'I').upper(), w/2, h/2 - 11 + (len(L) - 1)*15 - i*30, 23, 'f4f7f5', True, .5, w - 30)
    return c


def rounds(k, i):
    """Patterns for the round niches, in the place where the station shows photos of films."""
    c = board(k, ('14161c', '201a16', '161c1a', '1c161e')[i]); w = c.w; m = w/2; pal = (('d9b45a', 'e9e4d6', '7fa6b8'), ('c9693a', 'efd9a8', '8c2f2a'), ('6fae8c', 'e8efe2', 'c9a24a'), ('b77fb0', 'f0e2ee', '6c86c4'))[i]
    for q in range(6, 0, -1):
        r = q*34; n = 4 + 2*(i % 2)
        for a in range(2): P = [(m + r*cos(tau*j/n + a*pi/n), m + r*sin(tau*j/n + a*pi/n)) for j in range(n + 1)]; c.line(P, 5, pal[q % 3])
    for j in range(8 + 4*i): a = tau*j/(8 + 4*i); c.ball(m + 215*cos(a), m + 215*sin(a), 9, pal[0]); c.line([(m + 60*cos(a), m + 60*sin(a)), (m + 200*cos(a), m + 200*sin(a))], 2, pal[1])
    c.ball(m, m, 22, pal[1]); return c


def way(k, left, right):
    """The board over the stairs: which side for which stations."""
    c = board(k, 'f5f5f2'); w, h = c.w, c.h; c.rect(20, h - 74, w - 20, h - 14, RED); c.text('QATARA MİNİK', w/2, h - 58, 36, 'ffffff', True, .5); arrow(c, 60, 160, 26, pi, RED, 12); [c.text(q, 110, 172 - 42*i, 30, '9c2430', True, wide=w - 150) for i, q in enumerate(left)]; c.line([(20, 112), (w - 20, 112)], 4, RED); arrow(c, w - 60, 60, 26, 0, RED, 12); [c.text(q, 30, 70 - 42*i, 30, '9c2430', True, wide=w - 140) for i, q in enumerate(right)]; return c


def sheet():
    s = Canvas(N, N, '8a8a88', .4); put = lambda k, c: s.paste(c, AT[k][0], AT[k][1])
    c = board('screen', 'f5f7fa'); w, h = c.w, c.h; c.rect(0, h - 70, w, h, 'e6ebf2'); c.text('Gənclik', w/2, h - 50, 36, '2a3a55', True, .5); c.text('14:05', 30, h - 50, 32, '2a3a55', True); P = [(60, 330), (w - 60, 330)]; c.line(P, 9, RED); [(c.ball(60 + i*(w - 120)/12, 330, 12, RED), c.ball(60 + i*(w - 120)/12, 330, 6, 'ffffff')) for i in range(13)]; x = 60 + 3*(w - 120)/12; c.ball(x, 330, 24, BLUE); c.ball(x, 330, 12, 'ffffff')
    c.rect(0, 0, w, 120, 'c23a46'); arrow(c, 60, 60, 30, pi, 'ffffff', 11); arrow(c, w - 60, 60, 30, 0, 'ffffff', 11); c.text('Həzi Aslanov', 110, 66, 32, 'ffffff', True); c.text('İçərişəhər', w - 110, 66, 32, 'ffffff', True, 1.); c.text('2 dəq', 110, 22, 28, 'f6d9dc'); c.text('4 dəq', w - 110, 22, 28, 'f6d9dc', align=1.); put('screen', c)
    E_, W_ = ('Nəriman Nərimanov, Ulduz, Koroğlu,', 'Neftçilər, Həzi Aslanov'), ('28 May, Sahil, İçərişəhər,', 'keçid: Cəfər Cabbarlı'); put('trains', way('trains', E_, W_)); put('trains2', way('trains2', W_, E_))
    c = board('exit', 'f7f7f5'); w, h = c.w, c.h; c.rect(0, h - 90, w, h, 'f2d13a'); c.ball(54, h - 45, 32, '33363a'); arrow(c, 54, h - 45, 19, pi/2, 'ffffff', 8); c.text('Şəhərə çıxış', 106, h - 62, 42, '2c2f33', True); c.text('Exit to the city', 450, h - 60, 34, '8a7a2e'); [(c.text(a, 60, h - 134 - i*42, 25, '3b3f45'), c.text(b, 480, h - 134 - i*42, 23, '8d9198')) for i, (a, b) in enumerate((('Stadion', 'Stadium'), ('Atatürk parkı', 'Ataturk park'), ('Atatürk prospekti', 'Ataturk avenue'), ('Koroğlu Rəhimov küçəsi', 'Koroglu Rahimov street')))]; put('exit', c)
    for i, t in enumerate(GREENS): put(f'g{i}', plate(f'g{i}', GREEN, t))
    for i, t in enumerate(REDS): put(f'r{i}', plate(f'r{i}', RED if i < 3 else '8f1424', t))
    put('kecid', plate('kecid', DARK, 'Keçid')); [put(f'round{i}', rounds(f'round{i}', i)) for i in range(4)]
    c = board('open', '2d9b4f'); c.text('Giriş   Entrance', c.w/2, 32, 40, 'ffffff', True, .5); put('open', c); put('white', Canvas(20, 20, 'f4f4f2')); E = np.zeros((N, N, 3))
    for k, f in (('screen', .85), ('trains', .6), ('trains2', .6), ('exit', .45), ('open', .5)): a = AT[k]; E[a[1]:a[3], a[0]:a[2]] = s.c[a[1]:a[3], a[0]:a[2]]*f
    return s.c, orm(np.ones((N, N)), np.clip(s.r, .1, 1), 0.), None, E


def use():
    L = {}
    for k, v in core.LOOK.items():
        if k == 'Marble': L['MarbleRose'] = ('marble_rose', 1, 1, None, 3.); L['MarbleGrey'] = ('marble_grey', 1, 1, None, 2.4)
        if not k.startswith('Mosaic'): L[k] = v
    core.LOOK = L; core.shapes.TILE.update(MarbleRose=3., MarbleGrey=2.4); core.ART.update(marble_rose=rose, marble_grey=grey, granite=shallow.granite, print=sheet); core.shapes.PLAIN['Print'] = uv('white')
