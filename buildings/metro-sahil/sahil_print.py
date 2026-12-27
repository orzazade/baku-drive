"""The pictures of Sahil: cream stone in plates, dark brown marble with white veins, and one sheet with everything printed (the band of knots too). All drawn here."""
import numpy as np
from math import cos, sin, tau, pi
import core, steel
from pictures import band, orm, normal
from draw import Canvas, hexa
from posters import arrow, mix

ARTIST = 1
N = 2048
AT = {'knot': (0, 1820, 1200, 2040), 'knotsoft': (0, 1590, 1200, 1810), 'knotsand': (0, 1360, 1200, 1580), 'screen': (1210, 1450, 2040, 2040), 'red': (0, 1290, 2040, 1350), 'green': (0, 1220, 2040, 1280), 'bakmil': (0, 1150, 400, 1210), 'xetai': (410, 1150, 810, 1210), 'here': (820, 1150, 1000, 1210), 'nizami': (0, 1080, 2040, 1140), 'purple': (1010, 1150, 1500, 1210),
      'exit': (0, 760, 1000, 1070), 'reader': (1010, 960, 1110, 1070), 'guard': (1010, 860, 1500, 950), 'rules': (1010, 560, 1210, 850), 'n1': (1220, 740, 1330, 850), 'n2': (1340, 740, 1450, 850), 'n3': (1460, 740, 1570, 850), 'n4': (1580, 740, 1690, 850), 'plans': (0, 330, 640, 740), 'seat': (650, 560, 830, 740), 'street': (0, 210, 1400, 320), 'm': (1410, 210, 1610, 410), 'white': (1950, 700, 1970, 720), 'door': (840, 600, 1000, 720), 'open': (1220, 640, 1820, 730)}
uv = lambda k: tuple(q/N for q in AT[k])
RED, GREEN, LIGHT, NIGHT, BLUE = 'd1342a', '147a56', '23a04c', '241726', '2458c0'
PLATE, ROW, FOOT = .534, .566, .57          # width and height of a plate of cream stone; where the first row begins
BROWN = (3.15, 2.44)                        # what one picture of the brown marble covers


def board(k, ground, rough=.45): a = AT[k]; return Canvas(a[2] - a[0], a[3] - a[1], ground, rough)


def stone():
    """Cream limestone, satin: four by four plates with fine open joints."""
    n = 2048; r = np.random.default_rng(320); cloud, mid, fine, flow = band(n, 1, 8, 1, 1, 2.), band(n, 10, 60, 2), band(n, 90, 480, 3), band(n, 2, 26, 4, 1, 3.); t = np.arange(n)/n*4; j = t.astype(int); tone = r.normal(1, .017, (4, 4))[np.ix_(j, j)]; warm = r.uniform(.2, .8, (4, 4))[np.ix_(j, j)]
    e = np.minimum(t - j, 1 - t + j); d = np.minimum(e[:, None]*ROW, e[None]*PLATE); joint = np.clip((d - .0011)/.0012, 0, 1); shell = np.clip(band(n, 60, 260, 5) - 1.6, 0, 1)
    g = tone*(.95 + .008*cloud + .004*mid + .005*fine + .007*flow - .02*shell); w = np.clip(warm + .08*cloud + .06*flow, 0, 1)[..., None]; c = g[..., None]*(hexa('efe5d2')*(1 - w) + hexa('eadcc3')*w)*(.52 + .48*joint[..., None])
    return np.clip(c, 0, 1), orm(.7 + .3*joint, np.clip(.34 + .03*mid + .3*(1 - joint), .1, 1), 0.), normal(.6*joint, .8)


def brown():
    """Dark brown marble, polished: plates of 1.05 by .61 m, a net of white veins like cracked ice and pale broken spots."""
    n = 2048; r = np.random.default_rng(326); base, mid, fine = band(n, 1, 6, 11, 1, 1.4), band(n, 6, 50, 12), band(n, 80, 460, 13); c = np.zeros((n, n, 3)); vein = np.zeros((n, n))
    def cracks(seed, k, w):          # borders between random cells, a little bent: the way the stone broke
        m = n//2; q = np.random.default_rng(seed).random((k, 2)); bx, by = band(n, 4, 60, seed + 1)[::2, ::2]*.0045, band(n, 4, 60, seed + 2)[::2, ::2]*.0045; best = np.full((m, m), 9.); second = best.copy(); h = int(m*2.6/np.sqrt(k))
        for u, v in q:          # only the pixels near each middle
            i, j = int(u*m) + np.arange(-h, h + 1), int(v*m) + np.arange(-h, h + 1); t = np.ix_(j % m, i % m); d = np.hypot(i[None]/m + bx[t] - u, j[:, None]/m + by[t] - v); o = best[t]; second[t] = np.where(d < o, o, np.minimum(second[t], d)); best[t] = np.minimum(o, d)
        e = np.exp(-((second - best)/w)**2); e = np.repeat(np.repeat(e, 2, 0), 2, 1); return (e + np.roll(e, 1, 0) + np.roll(e, 1, 1) + np.roll(e, (1, 1), (0, 1)))/4
    W = [cracks(50, 40, .0024), cracks(60, 150, .0017), cracks(70, 520, .0013)]; xs, ys = (np.arange(n)/n*3).astype(int), (np.arange(n)/n*4).astype(int); fx, fy = np.arange(n)/n*3 % 1, np.arange(n)/n*4 % 1
    for i in range(3):
        for j in range(4):
            q = np.ix_(ys == j, xs == i); h, w = (ys == j).sum(), (xs == i).sum(); oy, ox = r.integers(0, n, 2); pick = np.ix_((np.arange(h) + oy) % n, (np.arange(w) + ox) % n); g = lambda a: np.clip(.45 + .5*a[pick] + r.normal(0, .15), 0, 1); much = g(base)
            v = np.clip(W[0][pick]*(.35 + .65*much) + W[1][pick]*np.clip(much*1.3 - .15 + .35*mid[pick], 0, 1)*.85 + W[2][pick]*np.clip(much*1.6 - .55 + .35*mid[pick], 0, 1)*.7, 0, 1); fog = np.clip(base[pick]*.8 + .25*mid[pick] - .75, 0, 1)
            k = r.uniform(.86, 1.14)*(1 + .10*base[pick] + .07*mid[pick] + .05*fine[pick]); col = k[..., None]*hexa(('6b5644', '5e4b3b', '735e4a')[int(r.integers(3))]); col = col*(1 - fog[..., None]*.5) + hexa('b5a48f')*fog[..., None]*.5; c[q] = col*(1 - v[..., None]*.72) + hexa('e2d8c8')*v[..., None]*.72; vein[q] = v
    d = np.minimum(np.minimum(fx, 1 - fx)[None]*BROWN[0]/3, np.minimum(fy, 1 - fy)[:, None]*BROWN[1]/4); joint = np.clip((d - .0012)/.0014, 0, 1); c = c*joint[..., None] + hexa('6e4a34')*(1 - joint[..., None])
    return np.clip(c, 0, 1), orm(np.ones((n, n)), np.clip(.20 + .04*mid + .05*vein + .3*(1 - joint), .08, 1), 0.), normal(.5*joint, .7)


KNOT = [[(.16, .57), (.05, .69), (.05, .955), (.32, .955), (.66, .62)], [(.50, .955), (.86, .955), (.86, .69), (.60, .36), (.60, .045), (.87, .045), (.98, .16)], [(.42, .70), (.10, .29)], [(-.19, .38), (.16, .045), (.45, .045), (.45, .31), (.35, .43)]]


def knots(k, ground, white, w=.088):
    """Three knots of the band that runs through the whole station: strokes that go over and under each other."""
    c = board(k, ground, .4); P, h = c.w/3, c.h*.80; y0 = c.h*.10
    for i in range(-1, 4):
        for s in KNOT: c.line([(P*(i + u + .02), y0 + h*v) for u, v in s], w*P, white)
    return c


def dots(k, col, names, xs, text=24, two=False):
    """A straight piece of the map of the lines, as it is stuck on the wall."""
    c = board(k, col); h = c.h
    for x, t in zip(xs, names):
        c.ball(x, h/2, h*.30, 'f6f6f2'); c.text(t, x + h*.45, h/2 - text*.36, text, 'ffffff', True)
    return c


def sheet():
    s = Canvas(N, N, '8a8a88', .4); put = lambda k, c: s.paste(c, AT[k][0], AT[k][1])
    put('knot', knots('knot', '6d8f96', 'e3e9ea')); put('knotsoft', knots('knotsoft', '839ca0', '9fb4b7')); put('knotsand', knots('knotsand', 'd3c08c', 'f6f0dc'))
    c = board('screen', 'f1f4fb'); w, h = c.w, c.h; c.rect(0, h - 62, w, h, 'e6ebf6'); c.text('09:01', 90, h - 44, 26, '2a3a55', True); c.text('Sahil', w/2, h - 44, 28, '2a3a55', True, .5); c.ball(38, h - 31, 21, BLUE); c.text('M', 38, h - 41, 22, 'ffffff', True, .5)
    c.text('Qatarlara minik', w*.30, h - 118, 24, '30405a', align=.5); c.text('Train boarding', w*.70, h - 118, 22, '7d879a', align=.5); arrow(c, 60, h - 108, 20, pi, '30405a', 6); arrow(c, w - 60, h - 108, 20, 0, '30405a', 6)
    P = [(50, 300), (430, 300), (500, 350), (600, 350)]; Q = [(110, 230), (250, 230), (330, 292), (430, 292), (520, 240), (w - 60, 240)]; c.line(P, 7, RED); c.line(Q, 7, GREEN)
    for x, y, col in [(50, 300, RED), (120, 300, RED), (190, 300, RED), (260, 300, RED), (500, 350, RED), (600, 350, RED), (110, 230, GREEN), (180, 230, GREEN), (560, 240, GREEN), (620, 240, GREEN), (680, 240, GREEN), (740, 240, GREEN)]: c.ball(x, y, 9, col); c.ball(x, y, 5, 'ffffff')
    c.ball(500, 372, 12, BLUE); c.rect(0, 0, w/2, 110, RED); c.rect(w/2, 0, w, 110, GREEN); arrow(c, 50, 55, 26, pi, 'ffffff', 9); arrow(c, w - 50, 55, 26, 0, 'ffffff', 9); c.text('İçərişəhər', 96, 62, 30, 'ffffff', True); c.text('Icheri Sheher', 96, 22, 24, 'f4d5d2'); c.text('Həzi Aslanov', w - 96, 62, 30, 'ffffff', True, 1.); c.text('Hazi Aslanov', w - 96, 22, 24, 'd3efe6', align=1.); put('screen', c)
    put('red', dots('red', RED, ('Həzi Aslanov', 'Əhmədli', 'Xalqlar Dostluğu', 'Neftçilər', 'Qara Qarayev', 'Koroğlu', 'Ulduz', 'Nərimanov', 'Gənclik'), (30, 285, 470, 770, 965, 1215, 1385, 1525, 1745), 22)); put('green', board('green', GREEN))
    put('bakmil', dots('bakmil', RED, ('Bakmil',), (32,))); put('xetai', dots('xetai', LIGHT, ('Xətai',), (32,))); put('here', dots('here', RED, ('Sahil',), (32,))); put('nizami', dots('nizami', GREEN, ('Nizami', 'Elmlər Akademiyası', 'İnşaatçılar', '20 Yanvar', 'Memar Əcəmi', 'Nəsimi', 'Azadlıq prospekti', 'Dərnəgül'), (32, 210, 560, 780, 1000, 1260, 1430, 1760))); put('purple', dots('purple', NIGHT, ('Avtovağzal', '8 Noyabr'), (32, 300)))
    c = board('exit', 'f7f7f5'); w, h = c.w, c.h; c.rect(0, h - 84, w, h, 'f2c91e'); c.ball(52, h - 42, 28, '2b2d30'); arrow(c, 52, h - 42, 17, pi/2, 'ffffff', 7); c.text('Şəhərə çıxış', 100, h - 57, 38, '2c2f33', True); c.text('Exit to the city', 440, h - 55, 30, '8a7a2e')
    for i, (a, b) in enumerate((('Sahil bağı', 'Sahil garden'), ('Bülbül prospekti', 'Bulbul avenue'), ('Üzeyir Hacıbəyov küçəsi', 'Uzeyir Hajibeyov street'), ('Milli Kitabxana', 'National Library'), ('Zabitlər evi', 'House of officers'))): c.text(a, 60, h - 128 - i*38, 23, '3b3f45'); c.text(b, 540, h - 128 - i*38, 21, '8d9198')
    put('exit', c); c = board('reader', '1f2124', .15); c.rect(12, 14, c.w - 12, c.h - 12, '3a2a2c', 6); c.rect(22, 40, c.w - 22, c.h - 22, 'c96a6a', 4); c.rect(30, 22, c.w - 30, 30, '7b7f84'); put('reader', c)
    c = board('guard', '1c8a55'); c.text('Nəzarətçi', c.w/2, 28, 44, 'ffffff', True, .5); put('guard', c)
    c = board('rules', 'f6f6f4'); w, h = c.w, c.h; [c.rect(20, h - 24 - i*13, w - 20 - (i % 2)*30, h - 18 - i*13, '4a4d50') for i in range(3)]
    for j in range(3):
        for i in range(3): x, y = 38 + i*62, h - 108 - j*66; c.ball(x, y, 25, '26282b' if j == 0 else 'd23a30'); c.ball(x, y, 19, 'f6f6f4'); c.ball(x, y + 8, 5, '26282b'); c.rect(x - 4, y - 14, x + 4, y + 3, '26282b')
    put('rules', c)
    for i in range(4): c = board(f'n{i + 1}', 'c9cacb', .3); c.ball(55, 55, 50, 'f4f4f2'); c.text(str(i + 1), 55, 32, 46, '1f2226', True, .5); put(f'n{i + 1}', c)
    c = board('plans', 'eef2f0'); w, h = c.w, c.h; r = np.random.default_rng(20); c.rect(0, h - 50, w, h, BLUE); c.text('Stansiyanın ətrafı', 20, h - 36, 24, 'ffffff', True); [c.rect(x, y, x + r.uniform(26, 90), y + r.uniform(20, 60), mix('d9cfb8', 'c9d6c0', r.random())) for x, y in r.uniform(0, 1, (60, 2))*[w - 90, h - 120]]; c.line([(0, 90), (w, 150)], 16, 'ffffff'); c.line([(230, 0), (300, h - 50)], 14, 'ffffff'); c.line([(470, 0), (430, h - 50)], 12, 'ffffff'); c.ball(276, 122, 20, RED); c.text('M', 276, 113, 20, 'ffffff', True, .5); put('plans', c)
    c = board('seat', '9da1a5'); c.ball(90, 90, 84, 'f2f3f3'); c.ball(90, 90, 74, '6b7074'); c.ball(90, 90, 70, 'f2f3f3'); [c.line([(52 + i*22, 78), (63 + i*22, 112), (74 + i*22, 78)], 9, q) for i, q in enumerate(('d1342a', 'e8b11c', '3a57a8'))]; c.rect(50, 52, 130, 60, '6b7074'); put('seat', c)
    c = board('street', '16171a'); c.text('SAHİL STANSİYASI', c.w/2, 22, 66, 'ff9a2e', True, .5); put('street', c); c = board('m', '16171a'); c.line([(40, 40), (60, 160), (100, 70), (140, 160), (160, 40)], 24, 'f0322a'); put('m', c)
    c = board('door', 'f2f2f0'); c.rect(10, 60, 150, 110, 'd23a30'); c.text('XİDMƏTİ', 80, 76, 20, 'ffffff', True, .5); [c.rect(20, 16 + i*13, 140 - i*20, 22 + i*13, '55585c') for i in range(3)]; put('door', c); c = board('open', '2d9b4f'); c.text('Giriş   Entrance', c.w/2, 28, 38, 'ffffff', True, .5); put('open', c)
    put('white', Canvas(20, 20, 'f4f4f2')); E = np.zeros((N, N, 3))
    for k, f in (('screen', .85), ('exit', .35), ('guard', .3), ('reader', .5), ('street', 1.), ('m', 1.), ('open', .4)): a = AT[k]; E[a[1]:a[3], a[0]:a[2]] = s.c[a[1]:a[3], a[0]:a[2]]*f
    return s.c, orm(np.ones((N, N)), np.clip(s.r, .1, 1), 0.), None, E


def use():
    """Puts these pictures in the place of those of Metro.glb, for this file only."""
    core.LOOK = {k: v for k, v in core.LOOK.items() if not k.startswith('Mosaic')}; core.LOOK.update({'Stone': ('sahil_stone', 1, 1, None, 1.), 'MarbleBrown': ('sahil_brown', 1, 1, None, 1.)}); core.shapes.TILE.update({'Stone': 1., 'MarbleBrown': 1.}); core.ART.update({'sahil_stone': stone, 'sahil_brown': brown, 'granite': steel.speckles, 'metal': steel.sheets, 'print': sheet}); core.shapes.PLAIN['Print'] = uv('white')
