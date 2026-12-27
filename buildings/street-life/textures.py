"""Draws all pictures of the street pieces, from formulas and fixed dice. Returns {name: (colour, orm, normal or None)} as arrays; build.py packs them.
Neutral pictures (metal, stone, cloth, wood) are nearly white: the corner colour of a piece gives the paint."""
import numpy as np
from math import sin, cos, pi, tau
from pictures import band, normal, orm
from draw import Canvas, hexa

N = 1024
S = lambda a, lo, hi: np.clip((a - lo)/(hi - lo), 0, 1)**2*(3 - 2*np.clip((a - lo)/(hi - lo), 0, 1))
tint = lambda a, h: a[..., None]*hexa(h)


def metal():
    """Painted sheet and pipe, 1 m: dust, fine runs downwards, a few chips."""
    cloud, fine, run = band(N, 1, 8, 1), band(N, 40, 300, 2), band(N, 6, 90, 3, .02, 1); chip = S(band(N, 12, 70, 4) + .4*band(N, 90, 300, 5), 3.0, 3.5)
    g = .93 + .018*cloud + .008*fine + .016*run; c = tint(g, 'fffdf8'); c = c*(1 - chip[..., None]*.55) + hexa('7a5a42')*chip[..., None]*.35
    return c, orm(np.ones((N, N)), np.clip(.46 + .05*cloud + .03*run + .3*chip, 0, 1), 0.), normal(.018*band(N, 4, 30, 6) - .5*chip, 1.)


def steel():
    """Zinc-coated and brushed steel, 1 m: flowers of zinc, dull patches."""
    cloud, spark, brush = band(N, 1, 8, 11), band(N, 20, 60, 12), band(N, 30, 400, 13, .06, 1); g = .70 + .02*cloud + .035*np.sign(spark)*np.abs(spark)**.5 + .012*brush
    return tint(g, 'fafbff'), orm(np.ones((N, N)), np.clip(.40 + .05*cloud + .03*spark, 0, 1), 1.), normal(.05*brush, 1.)


def stone():
    """Sawn stone with grain, 1 m: for granite, limestone, concrete and sand, by corner colour."""
    cloud, mid, fine = band(N, 1, 7, 21), band(N, 8, 40, 22), band(N, 90, 400, 23); pit = S(band(N, 50, 160, 24), 2.0, 2.8); dark = S(band(N, 120, 330, 25), 1.2, 2.2)
    g = .86 + .025*cloud + .02*mid + .035*fine - .16*pit - .10*dark; return tint(g, 'fffcf6'), orm(1 - .4*pit, np.clip(.80 + .03*cloud - .08*dark, 0, 1), 0.), normal(.25*mid + .22*fine - 1.6*pit, .9)


def ashlar():
    """Sawn limestone blocks of the city, 39 x 19 cm, 1.56 x 1.52 m: grey mortar, chipped edges, no two stones alike."""
    r = np.random.default_rng(81); cols, rows = 4, 8; y = np.arange(N)/N*rows; j = y.astype(int); X = np.arange(N)/N*cols; fy = np.minimum(y - j, 1 - (y - j))[:, None]*.19; wob = .0016*band(N, 10, 80, 82); c = np.zeros((N, N, 3)); g = np.zeros((N, N)); tone = r.uniform(.86, 1.05, (rows, cols)); hue = r.uniform(0, 1, (rows, cols)); lift = r.uniform(-.5, .5, (rows, cols))
    x = (X[None] + (j % 2)[:, None]*.5 + .06*np.sin(j*2.4)[:, None]) % cols; i = x.astype(int); fx = np.minimum(x - i, 1 - (x - i))*.39; e = np.minimum(fx, fy) + wob; stone_ = S(e, .003, .0065); jj = np.broadcast_to(j[:, None], i.shape); fine, mid, saw = band(N, 90, 400, 83), band(N, 6, 40, 84), band(N, 20, 200, 85, .05, 1); shell = S(band(N, 40, 120, 86), 1.9, 2.7)
    col = hexa('e8dcc2')*(1 - hue[jj, i][..., None]) + hexa('dccaa6')*hue[jj, i][..., None]; v = tone[jj, i]*(1 + .035*mid + .03*fine + .015*saw - .20*shell); c = col*v[..., None]*stone_[..., None] + hexa('9b9285')*(1 + .05*fine[..., None])*(1 - stone_[..., None]); z = stone_*(1 + .25*lift[jj, i]) - .5*shell + .05*fine
    return c, orm(.6 + .4*stone_, np.clip(.86 + .03*fine, 0, 1), 0.), normal(z, 1.6)


def wood():
    """Five boards of 20 cm lying along x, 1 m."""
    y = np.arange(N)/N*5; k = y.astype(int); e = np.minimum(y - k, 1 - y + k)[:, None]*.2; r = np.random.default_rng(31); tone, slide = r.uniform(.82, 1.0, 5), r.integers(0, N, 5)
    long_, knot = band(N, 1, 14, 33, 1, .12), S(band(N, 5, 16, 34), 2.7, 3.3); grain = band(N, 12, 260, 32, 5, .12)
    g = np.stack([np.roll(grain[j], slide[k[j]]) for j in range(N)]); gap = S(e, .0012, .004)*np.ones((1, N)); c = tint(tone[k][:, None]*(.86 + .045*g + .02*long_)*(1 - .35*knot), 'fff6ea')*(.25 + .75*gap[..., None])
    return c, orm(gap, np.clip(.66 + .04*g, 0, 1), 0.), normal(.25*g + 6*gap, .9)


def cloth():
    """Awning cloth and carpets' back, 1 m: thread, soft folds that hang down."""
    x = np.arange(N); w = .5 + .5*np.cos(x/N*tau*170); weave = w[None]*w[:, None]; fold = band(N, 2, 9, 41, .12, 1); cloud = band(N, 1, 9, 42)
    return tint(.90 + .02*weave + .025*fold + .02*cloud, 'fffefb'), orm(np.ones((N, N)), np.full((N, N), .82), 0.), normal(.35*fold + .12*weave, .7)


def leaf():
    """A thick clipped hedge from outside, .5 m: leaves of 2 to 3 cm lying over each other, dark between them."""
    c = Canvas(N, N, '141c0c', .8); r = np.random.default_rng(51)
    for i in range(3400):
        x, y = r.random(2)*N; a = r.random()*tau; L = r.uniform(17, 30); W = L*r.uniform(.42, .6); t = i/3400; g = np.array([.36, .50, .20])*(.42 + .75*t)*r.uniform(.8, 1.2) + np.array([.05, .03, 0])*r.random(); d = np.array([cos(a), sin(a)]); n = np.array([-d[1], d[0]])
        P = np.array([d*L*cos(q) + n*W*sin(q)*(1 - .3*cos(q)) for q in np.linspace(0, tau, 9)[:-1]])
        for ox in (0, N) if x < 40 else (0, -N) if x > N - 40 else (0,):
            for oy in (0, N) if y < 40 else (0, -N) if y > N - 40 else (0,):
                p = P + [x + ox, y + oy]; c.poly(p, g, height=t*.9, rough=.52); h = p[[0, 1, 2, 3, 4]]; c.poly(h, np.minimum(g*1.22, 1), height=t*.9 + .10)
    return c.c, orm(.5 + .5*np.clip(c.z*1.6, 0, 1), c.r, 0.), normal(c.z, 3.)


# ---- goods: four rows that repeat along x (1024 px = 1.2 m), and single things
GOODS = {'balls': (0, 0, 1024, 256), 'herbs': (0, 256, 1024, 512), 'flowers': (0, 512, 1024, 768), 'melon': (0, 768, 1024, 896), 'board': (0, 896, 128, 1024), 'domino': (128, 896, 256, 1024), 'skin': (130, 998, 154, 1022), 'bread': (256, 896, 512, 1024), 'grapes': (512, 896, 768, 1024), 'rug': (768, 896, 1024, 1024)}


def goods():
    c = Canvas(N, N, '20180f', .6); r = np.random.default_rng(61)
    def tiled(x, y, y0, y1, size, f):
        for o in (-N, 0, N):
            if -size < x + o < N + size: f(x + o, y)
    balls = Canvas(N, 256, '6a625c', .5); keep = balls
    for lay in range(2):
        for j in range(-1, 6):
            for i in range(20):
                x, y, R = (i + (j % 2)*.5)*51.2 + r.normal(0, 4), j*46 + 10 + r.normal(0, 4) + lay*22, r.uniform(25, 30); t = r.uniform(.86, 1.)
                for o in (-N, 0, N):
                    X = x + o + lay*14
                    if not -40 < X < N + 40: continue
                    for k in range(7): q = k/6; balls.ball(X + 5*q, y + 7*q, R*(1 - q*.86), np.array([1, .985, .96])*t*(.60 + .40*q**.55), height=.5 + lay*.35 + .5*(1 - (1 - q*.86)**2)**.5, rough=.3)
                    balls.ball(X + r.uniform(-9, 9), y + r.uniform(-7, 9), 3.2, '6d6a3a')
    c.paste(balls, 0, 0)
    herbs = Canvas(N, 256, '16200c', .7)
    for i in range(1500):
        x, y, L, a = r.random()*N, r.random()*256, r.uniform(12, 34), r.normal(pi/2, .8); g = np.array([.32, .56, .18])*r.uniform(.6, 1.25)*(.5 + .6*i/1500) + np.array([.06, .04, 0])*r.random()
        for o in (-N, 0, N): d = np.array([cos(a), sin(a)]); n = np.array([-d[1], d[0]])*L*.3; p = np.array([x + o, y]); herbs.poly([p, p + d*L*.5 + n, p + d*L, p + d*L*.5 - n], g, height=i/1500, rough=.55)
    c.paste(herbs, 0, 256)
    fl = Canvas(N, 256, '2c3f1a', .7)
    for i in range(520):
        x, y, L, a = r.random()*N, r.random()*256, r.uniform(20, 42), r.random()*tau; g = np.array([.26, .46, .18])*r.uniform(.7, 1.2)
        for o in (-N, 0, N): d = np.array([cos(a), sin(a)]); n = np.array([-d[1], d[0]])*L*.2; p = np.array([x + o, y]); fl.poly([p, p + d*L*.5 + n, p + d*L, p + d*L*.5 - n], g, height=.3)
    for i in range(330):
        x, y, R = r.random()*N, r.random()*256, r.uniform(13, 21); col = hexa(('b3122a', 'd8234a', 'f2eee6', 'f4c21b', 'e887ac', 'f0eadf', '8d2a7c', 'e2621e')[int(x/N*8 + r.normal(0, .35)) % 8])
        for o in (-N, 0, N):
            if not -30 < x + o < N + 30: continue
            fl.ball(x + o, y, R, col*.7, height=.7)
            for k in range(9): a = k*2.4; q = 1 - k/9; fl.ball(x + o + cos(a)*R*.45*q, y + sin(a)*R*.45*q, R*(.25 + .35*q), np.minimum(col*(.72 + .055*k), 1), height=.75 + .04*k)
    c.paste(fl, 0, 512)
    m = Canvas(N, 128, 'ffffff', .35); x = np.arange(N); y = np.arange(128)[:, None]; w = band(N, 3, 40, 62)[:128]
    phase = (x[None]/N*64 + .32*w*np.sin(y/128*pi)); s = S(np.cos(phase*tau) + .35*band(N, 10, 90, 63)[:128], -.05, .45); m.c = (1 - s[..., None])*np.array([.60, .70, .36])*(1 + .05*w[..., None]) + s[..., None]*np.array([.10, .20, .08]); m.c = np.where((x[None, :, None] > 640), np.array([.86, .66, .22])*(1 + .06*w[..., None] - .10*S(band(N, 30, 140, 64)[:128], .6, 1.6)[..., None]), m.c); c.paste(m, 0, 768)
    b = Canvas(128, 128, '4a2814', .4); b.rect(8, 8, 61, 120, 'c08a4c'); b.rect(67, 8, 120, 120, 'c08a4c')
    for i in range(6):
        for x0 in (8, 67): h = 112/6; Y = 8 + i*h; b.poly([(x0, Y), (x0 + 22, Y + h/2), (x0, Y + h)], ('5a2d16', 'e9d3a0')[i % 2]); b.poly([(x0 + 53, Y), (x0 + 31, Y + h/2), (x0 + 53, Y + h)], ('e9d3a0', '5a2d16')[i % 2])
    for i in range(11): b.ball(r.choice([13, 23, 48, 56, 72, 82, 107, 115]), 17 + r.integers(0, 6)*18.7, 5, ('f3ead2', '20120a')[i % 2], height=.5, rough=.2)
    c.paste(b, 0, 896); d = Canvas(128, 128, '6b4a2e', .5)
    for i, (X, Y, u) in enumerate(((18, 60, 0), (43, 60, 0), (68, 60, 0), (87, 66, 1), (87, 42, 1), (68, 30, 0), (30, 92, 0), (60, 98, 1), (100, 100, 0))):
        w, h = (6, 12) if u else (12, 6); d.rect(X - w, Y - h, X + w, Y + h, 'f4efdf', 2, height=.5, rough=.3); d.rect(X - (w if u else .6), Y - (.6 if u else h), X + (w if u else .6), Y + (.6 if u else h), '222222')
        for q in (-1, 1):
            for z in range(1 + (i + q) % 3): d.ball(X + (0 if u else q*6) + (z - 1)*2.4, Y + (q*6 if u else 0) + (z - 1)*2.4, 1.1, '222222')
    d.rect(0, 100, 28, 128, 'efece6', rough=.35); c.paste(d, 128, 896); b = Canvas(256, 128, '7a5b3a', .8)
    for X, Y in ((44, 40), (120, 34), (200, 44), (80, 88), (165, 92)):
        for q in range(8): b.ball(X, Y, 40*(1 - q*.09), np.array([.78, .52, .24])*(.72 + .06*q), 27*(1 - q*.09), height=.3 + .06*q)
        for q in range(26): a = r.random()*tau; z = r.random()**.5; b.ball(X + 30*z*cos(a), Y + 19*z*sin(a), 1.3, 'f0dcae')
        for q in (-1, 0, 1): b.line([(X - 26, Y + q*7), (X + 26, Y + q*7)], 1.6, '9a6430')
    c.paste(b, 256, 896); g = Canvas(256, 128, '17200d', .5)
    for i in range(420):
        X, Y = r.random()*256, r.random()*128; R = r.uniform(6, 8); k = np.array([.36, .13, .30]) if X < 128 else np.array([.62, .70, .30])
        for q in range(4): g.ball(X + q, Y + q*1.4, R*(1 - q*.27), np.minimum(k*(.5 + .22*q), 1), height=i/420*.5 + .1*q, rough=.3)
    c.paste(g, 512, 896); g = Canvas(256, 128, '7d1a22', .9)
    for q, h in ((5, '1b2347'), (12, 'd9b873'), (15, '7d1a22'), (22, '1b2347')): g.rect(q, q, 256 - q, 128 - q, h)
    g.rect(24, 24, 232, 104, '8c1f27')
    for X in (62, 128, 194):
        for q, h in ((34, 'd9b873'), (30, '1b2347'), (22, 'efe2c2'), (17, '8c1f27'), (9, 'd9b873')): g.poly([(X - q*.85, 64), (X, 64 - q), (X + q*.85, 64), (X, 64 + q)], h)
    for i in range(30): X = 8 + i*8.3; g.poly([(X - 3, 8), (X, 5), (X + 3, 8), (X, 11)], 'efe2c2'); g.poly([(X - 3, 120), (X, 117), (X + 3, 120), (X, 123)], 'efe2c2')
    c.paste(g, 768, 896); return c.c, orm(.5 + .5*np.clip(c.z*1.5, 0, 1), c.r, 0.), normal(c.z, 2.2)


# ---- signs and faces, in pixels (x0, y0, x1, y1), y up
SIGNS = {'poster0': (0, 736, 192, 1024), 'poster1': (192, 736, 384, 1024), 'poster2': (384, 736, 576, 1024), 'poster3': (576, 736, 768, 1024), 'menu': (768, 864, 896, 1024), 'P': (896, 928, 992, 1024), 'pay': (896, 864, 992, 928), 'cam': (768, 768, 864, 864), 'works': (864, 768, 960, 864), 'warn': (960, 800, 1024, 864), 'gas': (960, 736, 1024, 768), 'meter': (768, 640, 864, 768), 'fridge': (864, 608, 1024, 736),
         'way0': (0, 536, 340, 736), 'way1': (340, 536, 680, 736), 'way2': (0, 336, 340, 536), 'shelf': (340, 280, 680, 536), 'shelf2': (680, 280, 1024, 536), 'bandA': (680, 536, 1024, 608), 'bandB': (0, 272, 340, 336), 'news': (0, 80, 256, 272), 'crate': (256, 176, 384, 272), 'price': (384, 176, 512, 272), 'stripes': (512, 216, 1024, 280), 'chevron': (512, 152, 1024, 216), 'plain': (384, 80, 512, 176), 'vent': (256, 80, 384, 176), 'bin': (608, 80, 704, 152), 'screen': (704, 80, 832, 152), 'kebab': (832, 80, 1024, 152), 'cases': (0, 0, 512, 80), 'papers': (512, 0, 704, 80), 'bandC': (704, 0, 1024, 80), 'thirty': (680, 640, 768, 728), 'dig': (512, 80, 600, 152)}
size = lambda k: (SIGNS[k][2] - SIGNS[k][0], SIGNS[k][3] - SIGNS[k][1])


def spot(k, pad=1.5):
    """Corners of one picture for box(faces=) and poly(uv=)."""
    if k in SCREENS: x0, y0, x1, y1 = SCREENS[k]; return (x0 + 1)/512, (y0 + 1)/256, (x1 - 1)/512, (y1 - 1)/256
    A = SIGNS if k in SIGNS else GOODS; x0, y0, x1, y1 = A[k]; return (x0 + pad)/N, (y0 + pad)/N, (x1 - pad)/N, (y1 - pad)/N


def bottles(c, x0, y0, x1, y1, r, cans=False):
    """A shelf of drinks without names."""
    x = x0 + 2
    while x < x1 - 8:
        k = r.integers(3, 7); col = hexa(('c4161c', '1e7a3a', 'e88a12', '123f8c', 'e8e4da', '5a2a12', 'f0c419', '2b8fb8', '7a1c5a')[r.integers(9)]); w, h = (7, r.uniform(.45, .55)) if cans else (r.uniform(7, 9), r.uniform(.68, .92)); H = (y1 - y0)*h
        for i in range(k):
            if x > x1 - w - 1: break
            c.rect(x, y0, x + w, y0 + H*(1 if cans else .68), col*.8, 1.5, rough=.2); c.rect(x + 1.2, y0 + 1, x + 3, y0 + H*.6, np.minimum(col*1.5 + .1, 1))
            if not cans: c.poly([(x + .5, y0 + H*.66), (x + w - .5, y0 + H*.66), (x + w*.68, y0 + H*.86), (x + w*.32, y0 + H*.86)], col*.7); c.rect(x + w*.3, y0 + H*.86, x + w*.7, y0 + H, 'e9e6df' if r.random() < .5 else 'b8171c')
            c.rect(x, y0 + H*.22, x + w, y0 + H*.44, 'f3efe4' if col.mean() < .6 else '274a8a'); x += w + .8
        x += 2


def signs():
    c = Canvas(N, N, 'd9d7d0', .5); r = np.random.default_rng(71)
    # posters: invented shows and wares
    p = Canvas(192, 288, '0f5c6e'); 
    for i in range(48): t = i/47; p.rect(0, i*6, 192, i*6 + 6, np.array([.95, .55, .22])*(1 - t) + np.array([.08, .22, .45])*t)
    p.ball(96, 128, 44, 'fbe3a0'); p.poly([(0, 60), (40, 110), (74, 78), (120, 128), (192, 66), (192, 0), (0, 0)], '1a2b45'); p.poly([(0, 34), (60, 58), (130, 40), (192, 60), (192, 0), (0, 0)], '101a2c'); p.text('XƏZƏR', 96, 232, 26, 'ffffff', True, .5); p.text('YAY AXŞAMLARI', 96, 208, 11, 'ffffff', False, .5); p.text('12 iyul  20:00', 96, 14, 11, 'fbe3a0', False, .5); c.paste(p, 0, 736)
    p = Canvas(192, 288, 'f3ede1'); p.rect(0, 0, 192, 70, 'a3182a'); p.ball(96, 150, 62, 'e4cfa8'); p.ball(96, 150, 50, 'ffffff')
    P = [(-24, 46), (-19, 20), (-10, 2), (-13, -12), (-22, -28), (-18, -44), (18, -44), (22, -28), (13, -12), (10, 2), (19, 20), (24, 46)]; p.poly([(96 + x, 150 + y) for x, y in P], 'd8e2e2'); p.poly([(96 + x*.86, 150 + y*.92) for x, y in P[2:10]] + [(96 + 14, 165), (96 - 14, 165)], 'a5400f'); p.text('ÇAY', 96, 236, 34, 'a3182a', True, .5); p.text('dağların ətri', 96, 40, 14, 'ffffff', False, .5); p.text('hər gün təzə', 96, 18, 12, 'f0d9a8', False, .5); c.paste(p, 192, 736)
    p = Canvas(192, 288, '1c8f5c'); p.poly([(0, 288), (192, 288), (192, 170), (0, 90)], '1aa36a'); p.text('30%', 96, 178, 58, 'ffffff', True, .5); p.text('PAYIZ ENDİRİMİ', 96, 148, 12, 'fff2b0', True, .5)
    for i in range(16): x, y = r.uniform(10, 180), r.uniform(12, 120); a = r.random()*tau; L = r.uniform(12, 24); d, n = np.array([cos(a), sin(a)])*L, np.array([-sin(a), cos(a)])*L*.45; q = np.array([x, y]); p.poly([q - d, q + n, q + d, q - n], ('e7a21c', 'd9531e', 'b9301c', 'f0c94a')[i % 4])
    c.paste(p, 384, 736); p = Canvas(192, 288, '1d2a6b'); p.rect(0, 0, 192, 84, 'ffffff'); p.text('BAKI', 96, 236, 26, 'ffffff', True, .5); p.text('KİTAB GÜNLƏRİ', 96, 212, 12, 'f4c63a', True, .5)
    for i, (h, w) in enumerate(((70, 20), (84, 16), (62, 24), (92, 15), (76, 20), (66, 18), (88, 17))): x = 20 + sum((20, 16, 24, 15, 20, 18, 17)[:i]) + i*2; p.rect(x, 96, x + w, 96 + h, ('d8433b', 'f4c63a', '3aa6a0', 'e8e4da', '8c4a9a', 'e9812b', '4b8fd8')[i]); p.rect(x, 96 + h*.7, x + w, 96 + h*.76, 'ffffff')
    p.text('3 – 9 oktyabr', 96, 48, 14, '1d2a6b', True, .5); p.text('Bulvar, giriş azaddır', 96, 22, 10, '1d2a6b', False, .5); c.paste(p, 576, 736)
    p = Canvas(128, 160, '23302a', .8); p.rect(3, 3, 125, 157, '7a5230', 0); p.rect(8, 8, 120, 152, '1f2b26'); p.text('MENYU', 64, 130, 14, 'f2efe4', True, .5)
    for i, (a, b) in enumerate((('Çay', '3'), ('Limonad', '4'), ('Qutab', '2'), ('Dönər', '5'), ('Plov', '8'), ('Kabab', '9'))): p.text(a, 16, 110 - i*17, 9, 'f2efe4'); p.text(b, 112, 110 - i*17, 9, 'f4c63a', False, 1)
    c.paste(p, 768, 864)
    p = Canvas(96, 96, 'f5f6f7'); p.rect(3, 3, 93, 93, '1353a4', 6); p.text('P', 48, 21, 54, 'ffffff', True, .5); c.paste(p, 896, 928); p = Canvas(96, 64, '1353a4'); p.rect(3, 3, 93, 61, 'f5f6f7', 4); p.text('ÖDƏNİŞLİ', 48, 38, 12, '1c1c1c', True, .5, 82); p.text('09:00 – 20:00', 48, 16, 9, '1c1c1c', False, .5, 80); c.paste(p, 896, 864)
    p = Canvas(96, 96, '1353a4'); p.rect(3, 3, 93, 93, 'f5f6f7', 6); p.rect(20, 40, 62, 64, '1c1c1c', 5); p.poly([(62, 48), (78, 40), (78, 64), (62, 56)], '1c1c1c'); p.ball(34, 52, 7, 'f5f6f7'); p.text('RADAR', 48, 14, 13, '1c1c1c', True, .5); c.paste(p, 768, 768)
    p = Canvas(96, 96, 'f6c51c', .4); p.poly([(5, 10), (91, 10), (48, 86)], 'c81e1e'); p.poly([(18, 17), (78, 17), (48, 70)], 'fbfaf4'); p.rect(44.5, 34, 51.5, 56, '1c1c1c', 2); p.ball(48, 26, 4, '1c1c1c'); c.paste(p, 864, 768)
    p = Canvas(64, 64, 'e9e7e0'); p.poly([(4, 6), (60, 6), (32, 58)], '1c1c1c'); p.poly([(9, 9), (55, 9), (32, 52)], 'f6c51c'); p.poly([(35, 44), (24, 26), (31, 27), (28, 13), (41, 31), (33, 30)], '1c1c1c'); c.paste(p, 960, 800); p = Canvas(64, 32, 'f3c417'); p.text('QAZ', 32, 9, 14, 'b01818', True, .5); c.paste(p, 960, 736)
    p = Canvas(96, 128, '31363b', .4); p.rect(10, 78, 86, 118, '9db59a', 3, rough=.15); p.text('2 saat', 48, 100, 9, '1e2a1e', False, .5); p.text('1.00 AZN', 48, 85, 9, '1e2a1e', True, .5)
    for i in range(12): p.rect(12 + i % 3*14, 60 - i//3*14, 22 + i % 3*14, 70 - i//3*14, 'c9ccce', 2)
    p.ball(72, 60, 9, '2f9e44'); p.ball(72, 36, 9, 'c62828'); p.rect(58, 14, 86, 19, '0c0d0e'); c.paste(p, 768, 640)
    p = Canvas(160, 128, 'eef4f8', .3)
    for i in range(26): t = i/25; p.rect(0, i*5, 160, i*5 + 5, np.array([.30, .62, .86])*(1 - t) + np.array([.90, .96, .99])*t)
    p.text('DONDURMA', 80, 98, 17, 'c4162a', True, .5, 145)
    for i, k in enumerate(('f6d7a8', 'f0a7bd', '6b3b22', 'c9e6a8')): x = 28 + i*35; p.poly([(x - 11, 46), (x + 11, 46), (x, 12)], 'd19a4e'); p.ball(x, 52, 13, k); p.ball(x - 4, 57, 4, np.minimum(hexa(k)*1.15, 1)); p.line([(x - 6, 44), (x + 3, 22)], 1, 'a06a28')
    c.paste(p, 864, 608)
    # signs over the lanes: blue in the city, green towards the airport
    def way(back, rows, arrow):
        p = Canvas(340, 200, 'f4f6f7', .4); p.rect(4, 4, 336, 196, back, 8)
        for i, (t, h) in enumerate(rows): p.text(t, 24, 150 - i*44, h, 'ffffff', True, 0, 220)
        x = 286
        if arrow == 'up': p.line([(x, 34), (x, 130)], 13, 'ffffff'); p.poly([(x - 27, 118), (x, 168), (x + 27, 118)], 'ffffff')
        elif arrow == 'right': p.line([(x - 18, 34), (x - 18, 84), (x - 4, 108)], 13, 'ffffff'); p.poly([(x - 22, 116), (x + 14, 90), (x + 28, 142)], 'ffffff')
        else: p.line([(x, 160), (x, 80)], 13, 'ffffff'); p.poly([(x - 27, 90), (x, 38), (x + 27, 90)], 'ffffff')
        return p
    c.paste(way('0f4fa0', (('Mərkəz', 30), ('Bulvar', 24), ('Dəniz vağzalı', 24)), 'up'), 0, 536); c.paste(way('0f4fa0', (('Sahil yolu', 28), ('Bağlar', 24), ('Stadion', 24)), 'right'), 340, 536); c.paste(way('10733f', (('Hava limanı', 28), ('Şəhər çıxışı', 24), ('14 km', 24)), 'up'), 0, 336)
    # kiosk windows
    p = Canvas(340, 256, '1a1c1e', .15); p.rect(4, 4, 336, 252, '3b3f42')
    for j in range(5): y = 8 + j*48; p.rect(4, y, 336, y + 46, np.array([.62, .60, .54])*(.62 + .09*j)); bottles(p, 6, y + 3, 334, y + 45, r, j == 1); p.rect(4, y - 1, 336, y + 3, 'c9cccc'); p.rect(4, y + 42, 336, y + 46, np.array([.25, .24, .22]))
    c.paste(p, 340, 280); p = Canvas(344, 256, '15110d', .2)
    for j in range(4):
        y = 8 + j*61; p.rect(4, y, 340, y + 58, np.array([.42, .33, .22])*(.7 + .1*j)); x = 8
        while x < 322:
            w, h = r.uniform(14, 30), r.uniform(26, 48); k = hexa(('d23b2a', 'f0b91e', '2f6db3', '3f9a52', 'e6e0d0', '9a3f8c', 'e47f22', '17324f')[r.integers(8)]); p.rect(x, y + 3, min(x + w, 336), y + h, k*.85, 1); p.rect(x + 2, y + h*.55, min(x + w - 2, 334), y + h*.75, 'f3efe2'); p.rect(x + 3, y + h*.2, min(x + w - 3, 333), y + h*.42, np.minimum(k*1.4, 1)); x += w + 2
        p.rect(4, y - 2, 340, y + 3, 'a88a60')
    c.paste(p, 680, 280); p = Canvas(344, 72, 'b4202a', .4); p.rect(0, 0, 344, 5, 'f1c232'); p.text('SU  ÇAY  QƏZET', 172, 24, 26, 'ffffff', True, .5, 310); c.paste(p, 680, 536); p = Canvas(340, 64, '1a1c1e', .4); p.text('KÖŞK', 205, 16, 32, 'f7f2df', True, .5); p.ball(92, 32, 25, 'e9e6dc'); p.text('24/7', 92, 24, 15, '1a1c1e', True, .5)
    for x in (8, 18, 28, 306, 316, 326): p.rect(x, 5, x + 5, 59, 'e9e6dc')
    c.paste(p, 0, 272)
    p = Canvas(256, 192, '2b2f33', .6)
    for i in range(20):
        x, y = 6 + i % 5*50, 8 + i//5*46; k = hexa(('f1ece0', 'e8e2d2', 'd8433b', 'f0c94a', '4b8fd8', 'e3dccb')[r.integers(6)]); p.rect(x, y, x + 45, y + 42, k); p.rect(x + 3, y + 32, x + 42, y + 39, ('b3121c', '1c1c1c', '1a4a90')[i % 3]); p.rect(x + 3, y + 12, x + 22, y + 29, np.array([.45, .42, .40])*r.uniform(.6, 1.5))
        for q in range(6): p.rect(x + 25, y + 27 - q*3, x + 41, y + 28.4 - q*3, '777069')
        p.rect(x + 3, y + 3, x + 41, y + 9, np.array([.6, .58, .55]))
    c.paste(p, 0, 80); p = Canvas(128, 96, 'c79a5e', .8)
    for j in range(4): p.rect(0, j*24 + 2, 128, j*24 + 21, np.array([.80, .62, .38])*r.uniform(.85, 1.08), height=.5); p.rect(0, j*24 + 21, 128, j*24 + 26, '2a1c10')
    for x in (6, 64, 122): p.rect(x - 5, 0, x + 5, 96, 'b98a50', height=.8)
    c.paste(p, 256, 176); p = Canvas(128, 96, 'f7f3e6', .7); p.rect(3, 3, 125, 93, 'fffdf4'); p.text('2.50', 64, 34, 34, 'c01820', True, .5); p.text('təzə', 64, 76, 11, '1e5c2a', False, .5); p.text('kq', 64, 12, 12, '333333', False, .5); c.paste(p, 384, 176)
    p = Canvas(512, 64, 'f4f2ec', .5)
    for i in range(4): p.rect(i*128, 0, i*128 + 64, 64, 'c8202a')
    c.paste(p, 512, 216); p = Canvas(512, 64, 'f4f2ec', .4)
    for i in range(-1, 5): p.poly([(i*128, 0), (i*128 + 64, 0), (i*128 + 128, 64), (i*128 + 64, 64)], 'c8202a')
    c.paste(p, 512, 152); c.rect(384, 80, 512, 176, 'f4f4f2'); p = Canvas(128, 96, 'c9ccca', .5)
    for j in range(8): p.rect(8, 6 + j*11, 120, 12 + j*11, '34383a', height=-.5); p.rect(8, 11 + j*11, 120, 14 + j*11, 'e6e8e6', height=.4)
    c.paste(p, 256, 80); p = Canvas(88, 88, 'f6f5f0'); p.ball(44, 44, 43, 'c81e1e'); p.ball(44, 44, 34, 'fbfaf4'); p.text('30', 44, 30, 28, '1c1c1c', True, .5); c.paste(p, 680, 640)
    p = Canvas(88, 72, 'fbfaf4', .4); p.poly([(-6, -4), (94, -4), (44, 76)], 'c81e1e'); p.poly([(9, 5), (79, 5), (44, 61)], 'fbfaf4'); p.ball(41, 44, 4, '1c1c1c'); p.line([(40, 38), (34, 27)], 6, '1c1c1c'); p.line([(34, 27), (40, 18), (37, 8)], 4, '1c1c1c'); p.line([(34, 27), (30, 17), (24, 8)], 4, '1c1c1c'); p.line([(39, 36), (47, 28)], 3, '1c1c1c'); p.line([(43, 31), (56, 14)], 2, '1c1c1c'); p.poly([(50, 7), (72, 7), (62, 17)], '1c1c1c'); c.paste(p, 512, 80); p = Canvas(96, 72, '2c6a3c', .6); p.ball(48, 36, 24, 'f1efe6'); p.poly([(36, 24), (60, 24), (48, 48)], '2c6a3c'); c.paste(p, 608, 80); p = Canvas(128, 72, '0a0c10', .1); p.rect(4, 4, 124, 68, '14304a', 3); p.text('SÜRƏT', 64, 42, 14, 'f4c63a', True, .5); p.text('60', 64, 12, 22, 'ffffff', True, .5); c.paste(p, 704, 80)
    p = Canvas(192, 72, 'f0ae1c', .4); p.text('TƏZƏ MEYVƏ', 96, 24, 20, '7a1414', True, .5, 175); c.paste(p, 832, 80)
    p = Canvas(512, 80, '2a2018', .6); x = 0
    while x < 512: w = r.uniform(26, 52); k = hexa(('d9b070', 'c99a58', 'e8d8b0', 'b8482e', '4b7fa8', 'e0a52a')[r.integers(6)]); p.rect(x, 0, x + w - 1.5, 76, k*.9); p.rect(x + 4, 24, x + w - 5, 48, np.minimum(k*1.3, 1)); p.rect(x + w*.45, 0, x + w*.55, 76, k*.75); x += w
    c.paste(p, 0, 0); p = Canvas(512, 80, 'e8e4d8', .8)
    for i in range(34): p.rect(0, i*2.4, 512, i*2.4 + 1.1, np.array([.72, .70, .64])*r.uniform(.75, 1.1))
    p.w = 192; p.c, p.z, p.r, p.m = p.c[:, :192], p.z[:, :192], p.r[:, :192], p.m[:, :192]; c.paste(p, 512, 0); p = Canvas(320, 80, '1f5a3c', .5); p.text('QƏZET  JURNAL', 160, 28, 30, 'f2cf1f', True, .5, 296); c.paste(p, 704, 0); d = np.clip(.5 + .3*band(N, 1, 14, 72), 0, 1)*.10; c.c = c.c*(1 - d[..., None]) + hexa('b9ab93')*d[..., None]; c.r = np.clip(c.r + d, 0, 1); return c.c, orm(np.ones((N, N)), c.r, 0.), None


SCREENS = {'lane100': (0, 0, 96, 128), 'lane80': (96, 0, 192, 128), 'lane60': (192, 0, 288, 128), 'news1': (0, 136, 512, 248), 'dark': (300, 10, 500, 120)}


def screens():
    """Boards of small lights over the lanes, 512 x 256: speed, arrow, news of the road."""
    c = Canvas(512, 256, '0b0c0d', .3)
    for i, t in enumerate(('100', '80', '60')):
        x = 48 + i*96; [c.ball(x + 34*cos(a), 84 + 34*sin(a), 2.6, 'ff2a1a') for a in np.arange(36)*tau/36]; [c.ball(x + 30*cos(a), 84 + 30*sin(a), 2.2, 'ff2a1a') for a in np.arange(32)*tau/32]; c.text(t, x, 73, 21, 'fff6e0', True, .5, 46); c.line([(x, 40), (x, 14)], 5, '2bff6a'); c.line([(x - 13, 25), (x, 11), (x + 13, 25)], 5, '2bff6a')
    c.text('YOL', 16, 208, 20, 'fff0d0', True); c.text('28°C', 16, 160, 20, 'fff0d0', True); c.text('MƏRKƏZ', 250, 214, 20, 'fff0d0', True, .5); c.text('SAHİL YOLU', 250, 184, 20, 'fff0d0', True, .5); c.text('BAĞLAR', 446, 198, 20, 'fff0d0', True, .5, 110)
    for x in (170, 220, 270, 320): c.line([(x, 146), (x, 170)], 4, 'fff0d0'); c.line([(x - 8, 162), (x, 172), (x + 8, 162)], 4, 'fff0d0')
    c.line([(436, 146), (452, 168)], 4, 'fff0d0'); c.line([(440, 168), (453, 169), (455, 156)], 4, 'fff0d0')
    y, x = np.mgrid[0:256, 0:512]; grid = np.where((x % 3 == 2) | (y % 3 == 2), .35, 1.)[..., None]; lit = c.c.max(2, keepdims=True) > .2; c.c = np.where(lit, c.c*grid, c.c); return c.c, None, None


def lens():
    """A lamp of many small lights behind clear glass, 256: white, the material gives the colour."""
    c = Canvas(256, 256, '8c8c8c', .2)
    for q in range(1, 9):
        for i in range(q*6): a = i/(q*6)*tau; c.ball(128 + q*14*cos(a), 128 + q*14*sin(a), 5.6, 'ffffff')
    c.ball(128, 128, 5.6, 'ffffff'); return c.c, None, None


def count():
    """The countdown plate, 256 x 256: two numbers of small lights. The game puts its own picture here."""
    c = Canvas(256, 256, '060606', .2); seg = {'2': ('111', '001', '111', '100', '111'), '7': ('111', '001', '001', '001', '001')}
    for k, x0 in (('2', 30), ('7', 138)):
        for j in range(17):
            for i in range(9):
                on = (seg[k][min(j//4, 4) if j % 4 else j//4][1] == '1' and j % 4 == 0 and True) or (i in (0, 8) and seg[k][min((j + (1 if k == '7' else 0))//4, 4)][0 if i == 0 else 2] == '1')
                if k == '2': on = j in (0, 8, 16) or (i == 8 and j < 8) or (i == 0 and j > 8)
                else: on = j == 0 or i == 8
                c.ball(x0 + i*11, 224 - j*12, 4.4, 'ffffff' if on else '1a1a1a')
    return c.c, None, None


ALL = dict(ashlar=ashlar, metal=metal, steel=steel, stone=stone, wood=wood, cloth=cloth, leaf=leaf, goods=goods, signs=signs, lens=lens, count=count, screens=screens)
