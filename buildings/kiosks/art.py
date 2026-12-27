"""Draws the pictures of the kiosks: goods, papers, signs. From formulas and fixed dice; every name, title and show is invented."""
import numpy as np
from math import sin, cos, pi, tau
from pictures import band, orm
from draw import Canvas, hexa
import textures

N = 2048
# parts of the picture of goods: (x0, y0, cell width, cell height, columns, rows), pixels, y up
CELLS = dict(boxes=(0, 0, 192, 128, 10, 4), packs=(0, 512, 104, 160, 19, 1), bags=(0, 672, 192, 256, 10, 1), drinks=(0, 928, 128, 256, 16, 1), tins=(0, 1184, 128, 128, 16, 1), covers=(0, 1312, 240, 320, 8, 1), news=(0, 1632, 240, 320, 8, 1), row=(0, 1952, 2048, 96, 1, 1))
PLAIN = {'KioskGoods': (1940, 20, 2030, 110), 'KioskGoodsInside': (1940, 20, 2030, 110), 'KioskSign': (1940, 20, 2030, 110), 'KioskPoster': (1940, 20, 2030, 110), 'KioskPrint': (1940, 20, 2030, 110), 'KioskCanvas': (100, 2024, 124, 2042)}
SPOTS = {}                    # parts of the picture of signs, filled by the kind that is built: name -> (x0, y0, x1, y1)
BRIGHT = ('d23b2a', 'f0b91e', '2f6db3', '3f9a52', 'e6e0d0', '9a3f8c', 'e47f22', '17324f', '7a1c1c', '5bb0c9', 'e887ac', '6b3b22')
NAMES = ('ŞƏFƏQ', 'NƏRGİZ', 'XƏZRİ', 'BADAM', 'KƏPƏNƏK', 'LALƏ', 'NƏNƏM', 'ÇİNAR', 'GİLAVAR', 'SƏDƏF', 'BULUD', 'TURAC', 'CEYRAN', 'SÜNBÜL', 'NOVBAR', 'ŞİRİN')


def cell(k, n, pad=2.):
    x, y, w, h, c, r = CELLS[k]; i, j = n % c, n//c % r; return (x + i*w + pad)/N, (y + j*h + pad)/N, (x + (i + 1)*w - pad)/N, (y + (j + 1)*h - pad)/N


CELLS['canvas'] = (0, 0, 512, 504, 4, 4)


def pick(k, r):
    k = 'covers' if k == 'books' else k; return cell(k, int(r.integers(CELLS[k][4]*CELLS[k][5])))


def spot(k, mat=None, pad=1.5):
    if k == 'plain': a = PLAIN[mat]; return a[0]/N, a[1]/N, a[2]/N, a[3]/N
    x0, y0, x1, y1 = SPOTS[k]; return (x0 + pad)/N, (y0 + pad)/N, (x1 - pad)/N, (y1 - pad)/N


def dusty(c, seed, much=.07):
    d = np.clip(.5 + .3*band(N, 1, 14, seed), 0, 1)*much; c.c = c.c*(1 - d[..., None]) + hexa('b9ab93')*d[..., None]; c.r = np.clip(c.r + d, 0, 1); return c.c, orm(np.ones((N, N)), c.r, 0.), None


def scene(p, x0, y0, x1, y1, r, kind=None):
    """A small picture for a cover or a paper: sea and town, hills, a stadium, flowers, a car. No people."""
    k = int(r.integers(5)) if kind is None else kind; w, h = x1 - x0, y1 - y0; sky = [hexa(q) for q in (('7fb2dc', 'e9eef0'), ('f0a860', 'f6e3bd'), ('3b5f94', 'c9d6e6'))[int(r.integers(3))]]
    for i in range(12): p.rect(x0, y0 + h*i/12, x1, y0 + h*(i + 1)/12 + .5, sky[1]*(1 - i/11) + sky[0]*i/11)
    if k == 0:
        p.rect(x0, y0, x1, y0 + h*.35, '2f6e92')
        for i in range(9): q = x0 + w*(i + r.uniform(0, .5))/9; p.rect(q, y0 + h*.33, min(q + w*r.uniform(.05, .11), x1), y0 + h*r.uniform(.42, .72), np.array([.80, .72, .58])*r.uniform(.6, 1.05))
    elif k == 1: P = [(x0, y0)] + [(x0 + w*i/8, y0 + h*r.uniform(.30, .75)) for i in range(9)] + [(x1, y0)]; p.poly(P, '6d7f56'); p.rect(x0, y0, x1, y0 + h*.18, 'a99a5e')
    elif k == 2:
        p.rect(x0, y0, x1, y0 + h*.55, '3f8f3c')
        for i in range(0, 6, 2): p.rect(x0 + w*i/6, y0, x0 + w*(i + 1)/6, y0 + h*.55, '378236')
        p.rect(x0, y0 + h*.55, x1, y0 + h*.70, '6c6a78'); p.ball(x0 + w*.5, y0 + h*.25, h*.09, 'f6f4ee'); p.ball(x0 + w*.5, y0 + h*.25, h*.035, '1c1c1c')
    elif k == 3:
        p.rect(x0, y0, x1, y1, ('f4e7d8', 'dfe9ef', 'f3dbe0')[int(r.integers(3))])
        for i in range(9):
            q, z, R = x0 + w*r.uniform(.12, .88), y0 + h*r.uniform(.15, .85), min(w, h)*r.uniform(.07, .13); c = BRIGHT[int(r.integers(12))]
            for a in range(5): p.ball(q + R*.75*cos(a*tau/5), z + R*.75*sin(a*tau/5), R*.55, c)
            p.ball(q, z, R*.4, 'f2c531')
    else: p.rect(x0, y0, x1, y0 + h*.3, '55585c'); q = x0 + w*.5; z = y0 + h*.24; L = w*.36; c = BRIGHT[int(r.integers(3))]; p.poly([(q - L, z), (q + L, z), (q + L, z + h*.16), (q + L*.55, z + h*.20), (q + L*.3, z + h*.34), (q - L*.45, z + h*.34), (q - L*.75, z + h*.18), (q - L, z + h*.15)], c); [p.ball(q + s*L*.58, z, h*.075, '17181a') for s in (-1, 1)]


def goods():
    c = Canvas(N, N, 'f4f4f2', .45); r = np.random.default_rng(311)
    for n in range(40):      # boxes and packets of sweets, biscuits, tea
        p = Canvas(192, 128, 'ffffff', .35); a, b = [hexa(BRIGHT[i]) for i in r.choice(12, 2, False)]; p.rect(0, 0, 192, 128, a*.92); m = n % 5; light = np.minimum(a*1.35 + .06, 1)
        if m == 0: p.poly([(0, 0), (192, 0), (192, 36), (0, 78)], b*.9); p.ball(150, 40, 26, light); p.ball(150, 40, 18, b)
        elif m == 1: p.rect(0, 40, 192, 92, 'f6f1e4'); p.rect(0, 36, 192, 40, b); p.rect(0, 92, 192, 96, b)
        elif m == 2:
            for i in range(-2, 9): p.poly([(i*28, 0), (i*28 + 12, 0), (i*28 + 52, 128), (i*28 + 40, 128)], light)
            p.rect(20, 42, 172, 90, b*.85, 10)
        elif m == 3: p.ball(96, 64, 78, light, 52); p.ball(96, 64, 70, b*.9, 44)
        else:
            p.rect(0, 0, 192, 40, 'efe6d2'); [p.ball(18 + i*26, 20, 12, (b, a)[i % 2]*.8) for i in range(7)]
        dark = (a if m == 4 else b).mean() < .55 if m != 1 else False; p.text(NAMES[int(r.integers(16))], 96, 52 if m != 4 else 66, 25, 'fdf8ea' if dark else '2a1410', True, .5, 140); p.text(('şirniyyat', 'peçenye', 'çay', 'saqqız', 'vafli', 'şokolad')[int(r.integers(6))], 96, 24 if m in (1, 2) else 104, 10, 'fdf8ea' if m != 1 else b*.7, False, .5); c.paste(p, n % 10*192, n//10*128)
    for n in range(19):      # small upright packs without a name
        p = Canvas(104, 160, 'f3f1ec', .3); a = hexa(('b3202a', '1d4a8c', 'e9e6dd', '1f6a3c', 'c9a24a', '26282c', '5a7fa8', '7a4a2a')[n % 8]); p.rect(0, 62, 104, 160, a); p.rect(0, 116, 104, 119, a*.7); p.ball(52, 92, 17, np.minimum(a*1.5 + .12, 1)); p.ball(52, 92, 11, a*.8); p.rect(18, 132, 86, 144, 'f3efe2' if a.mean() < .6 else '9a2a2a', 3); p.rect(6, 6, 98, 58, '3a3a38'); [p.rect(12, 14 + i*11, 92 - i*7, 19 + i*11, 'd9d7d0') for i in range(4)]; c.paste(p, n*104, 512)
    for n in range(10):      # crisps, seeds, popcorn
        p = Canvas(192, 256, 'ffffff', .22); a, b = hexa(('e3b21c', 'c8281c', '2f8f46', 'e47f22', '7a3f9a', '1f5fa8', 'd8437a', '2f2a26', '8fbf3a', 'c78a3a')[n]), hexa(('b8201c', 'f4c63a', 'f0e6c8', '8a1f1a', 'f2c531', 'f3efe2', 'fff2d0', 'e0a52a', '1f5a2a', '5a2a12')[n]); p.rect(0, 0, 192, 256, a)
        for i in range(24): q = r.uniform(0, 192); p.line([(q, r.uniform(0, 80)), (q + r.uniform(-14, 14), r.uniform(120, 256))], r.uniform(2, 7), np.minimum(a*r.uniform(.8, 1.22), 1))
        p.ball(96, 150, 78, b, 44); p.text(NAMES[(n*3 + 2) % 16], 96, 138, 26, a*.75 if b.mean() > .5 else 'fdf6e2', True, .5, 134); p.text(('çips', 'tum', 'qarğıdalı', 'fıstıq')[n % 4], 96, 196, 14, 'fdf6e2', False, .5)
        for i in range(12): p.ball(r.uniform(20, 172), r.uniform(26, 86), r.uniform(10, 17), np.array([.93, .74, .32])*r.uniform(.75, 1.05), r.uniform(7, 12))
        p.rect(0, 0, 192, 12, np.minimum(a*1.3 + .1, 1)); p.rect(0, 244, 192, 256, np.minimum(a*1.3 + .1, 1)); c.paste(p, n*192, 672)
    for n in range(16):      # bottles: drink, label, neck, cap (laid once round)
        p = Canvas(128, 256, 'ffffff', .12); a = hexa(('5a1a10', 'e88a12', 'bfe0ea', '2f8f46', 'f0d23a', 'c8281c', 'cfe6ec', '8a5a24')[n % 8]); l = hexa(('c4161c', 'f6f1e4', '1f63b0', 'f0e33a', '2f8f46', 'ffffff', '2a8fb8', 'f0b91e')[n % 8]); p.rect(0, 0, 128, 256, a*.9); p.rect(0, 60, 128, 122, l); p.rect(0, 58, 128, 62, l*.7); p.rect(0, 226, 128, 256, ('c4161c', '1f63b0', 'f4f4f0', '2f8f46')[n//4])
        for q in (10, 74): p.text(NAMES[(n*5 + 1) % 16], q, 82, 15, '1c1c1c' if l.mean() > .5 else 'ffffff', True, 0, 48)
        for q in (22, 86): p.rect(q, 4, q + 5, 56, np.minimum(a*1.6 + .15, 1)); p.rect(q, 126, q + 5, 180, np.minimum(a*1.6 + .15, 1))
        c.paste(p, n*128, 928)
        p = Canvas(128, 128, 'ffffff', .22, .4); a = hexa(BRIGHT[(n*5 + 1) % 12]); b = hexa(BRIGHT[(n*7 + 4) % 12]); p.rect(0, 0, 128, 116, a); p.rect(0, 116, 128, 128, 'c9ccce'); p.poly([(0, 20), (64, 60), (128, 20), (128, 48), (64, 88), (0, 48)], b)
        for q in (8, 72): p.text(NAMES[(n*3) % 16], q, 90, 13, 'ffffff', True, 0, 48)
        c.paste(p, n*128, 1184)
    for n, t in enumerate(('BAĞBAN', 'MODA EVİ', 'AVTO YOL', 'KROSVORD', 'SƏYAHƏT', 'MƏTBƏX', 'NAĞIL', 'TİKİŞ')):
        p = Canvas(240, 320, 'ffffff', .25); a = hexa(BRIGHT[(n*5 + 2) % 12]); scene(p, 0, 0, 240, 320, r, (3, 3, 4, None, 0, 3, 1, 3)[n]); p.rect(0, 252, 240, 320, a*.9)
        p.text(t, 120, 268, 36, 'ffffff', True, .5, 220)
        if n == 3:
            p.rect(24, 30, 216, 222, 'ffffff')
            for i in range(12):
                for j in range(12): p.rect(25 + i*16, 31 + j*16, 39 + i*16, 45 + j*16, '1c1c1c' if (i*7 + j*5 + i*j) % 4 == 0 else 'f6f4ec')
        for i in range(3): p.rect(12, 20 + i*26, 12 + r.uniform(80, 140), 36 + i*26, ('ffffff', 'f4c63a', a)[i], 2); p.rect(18, 25 + i*26, 80, 30 + i*26, '3a3a3a' if i < 2 else 'ffffff')
        c.paste(p, n*240, 1312)
    for n, t in enumerate(('ŞƏHƏR SƏSİ', 'SAHİL', 'XƏZRİ XƏBƏR', 'YENİ GÜN', 'İDMAN MEYDANI', 'HƏFTƏNİN SÖZÜ', 'ABŞERON', 'MƏHƏLLƏ')):
        p = Canvas(240, 320, 'e9e4d6', .85); k = ('b3121c', '1c1c1c', '1a4a90', '1c1c1c', '1f6a3c', 'b3121c', '1c1c1c', '1a4a90')[n]; inv = n in (0, 4, 5)
        if inv: p.rect(6, 270, 234, 314, k)
        p.text(t, 120, 280, 26, 'f6f2e6' if inv else k, True, .5, 216); p.rect(6, 263, 234, 265, '2a2a2a'); p.text(f'№ {n*13 + 21}    qiyməti 50 qəpik', 120, 254, 6, '3a3a38', False, .5)
        scene(p, 10, 140, 150, 216, r); p.text(('Bulvarda yeni park açıldı', 'Dənizdə hava sakitdir', 'Metroda yeni qatarlar', 'Bazarda qiymətlər', 'Final bu axşam', 'Küçələr təmir olunur', 'Üzüm bol olacaq', 'Həyətdə bayram')[n], 10, 228, 15, '1c1c1c', True, 0, 220)
        for x, y0, y1, w in ((158, 140, 216, 72), (10, 12, 130, 70), (86, 12, 130, 70), (162, 12, 130, 68)):
            y = y0
            while y < y1: q = .93 if r.random() < .85 else .5; p.rect(x, y, x + w*q, y + 2.2, '8b867a'); y += 5.2
        p.rect(86, 80, 156, 130, np.array([.55, .52, .47])); c.paste(p, n*240, 1632)
    p = Canvas(2048, 96, '6a645a', .3); x = 0      # a shelf from far away
    while x < 2048: w = r.uniform(14, 40); p.rect(x, 0, x + w - 2, r.uniform(45, 88), hexa(BRIGHT[int(r.integers(12))])*.9); p.rect(x + 2, 18, x + w - 4, 34, 'efe9da'); x += w
    c.paste(p, 0, 1952); c.rect(1920, 0, 2048, 512, 'f6f6f4'); return dusty(c, 312, .05)


# ---- handwriting: strokes of a round pen, thin going up, thick coming down. x-height = 1
HAND = {'M': (2.55, [[(-.35, .25), (0, -.02), (.28, .3), (.58, 1.5), (.75, 2.15)], [(.75, 2.15), (.88, 1.2), (1.0, .02)], [(1.0, .02), (1.4, 1.3), (1.72, 2.15)], [(1.72, 2.15), (1.76, 1.), (1.9, .15), (2.15, 0), (2.5, .35)]]),
        'ə': (.98, [[(.08, .78), (.33, 1.0), (.66, .86), (.77, .5), (.66, .12), (.38, 0), (.12, .14), (.08, .46), (.4, .54), (.76, .53)], [(.68, .15), (.82, .06), (1.02, .30)]]),
        't': (.72, [[(-.1, .28), (.2, .9), (.42, 1.65)], [(.42, 1.65), (.3, .7), (.3, .14), (.48, 0), (.76, .32)], [(.05, 1.1), (.35, 1.06), (.68, 1.14)]]),
        'b': (.98, [[(-.1, .30), (.15, .9), (.42, 1.9), (.37, 2.2), (.22, 2.0), (.12, 1.0), (.12, .22), (.35, 0), (.65, .25), (.68, .75), (.5, .92), (.62, .80), (1.0, .88)]]),
        'u': (1.02, [[(-.08, .55), (.1, .95)], [(.1, .95), (.02, .3), (.2, 0), (.5, .25), (.68, .95)], [(.68, .95), (.62, .25), (.76, 0), (1.05, .34)]]),
        'a': (1.02, [[(.68, .85), (.4, 1.0), (.08, .6), (.1, .12), (.32, 0), (.6, .35), (.7, .95)], [(.7, .95), (.64, .25), (.78, 0), (1.05, .34)]]),
        'K': (1.55, [[(-.05, 1.8), (.25, 2.1), (.62, 2.15)], [(.62, 2.15), (.45, 1.2), (.25, .1), (-.02, -.02), (-.2, .25)], [(1.5, 2.0), (1.3, 2.15), (.95, 1.55), (.42, 1.08)], [(.42, 1.08), (.8, 1.0), (1.02, .4), (1.22, .02), (1.55, .34)]]),
        'ö': (1.0, [[(.5, 1.0), (.15, .8), (.08, .25), (.35, 0), (.68, .25), (.7, .75), (.5, 1.0), (.62, .84), (1.02, .9)], [(.3, 1.42), (.3, 1.5)], [(.62, 1.42), (.62, 1.5)]]),
        'ş': (.80, [[(-.1, .55), (.2, .8), (.38, 1.12)], [(.38, 1.12), (.5, .6), (.55, .2), (.3, 0), (.02, .12)], [(.5, .1), (.84, .34)], [(.32, 0), (.40, -.2), (.26, -.38), (.08, -.3)]]),
        'k': (.98, [[(-.1, .32), (.2, 1.1), (.44, 1.95), (.38, 2.2), (.24, 2.0), (.08, 0)], [(.1, .5), (.4, .95), (.6, .88), (.55, .6), (.2, .5)], [(.26, .5), (.5, .1), (.7, 0), (1.0, .34)]])}
HAND['ü'] = (HAND['u'][0], HAND['u'][1] + [[(.22, 1.42), (.22, 1.5)], [(.56, 1.42), (.56, 1.5)]]); HAND[' '] = (.9, [])


def script(c, text, x, y, high, colour, slant=.36, fat=.17, align=.5):
    """Handwritten words, small letters `high` pixels tall, foot at y; x is the middle."""
    L = sum(HAND[k][0] for k in text); x = x - align*L*high; u = 0.
    for k in text:
        for P in HAND[k][1]:
            P = np.array(P, float); Q = np.concatenate([[2*P[0] - P[1]], P, [2*P[-1] - P[-2]]]); n = max(6, int(np.linalg.norm(np.diff(P, axis=0), axis=1).max()*high/3)); D = []
            for i in range(len(P) - 1):
                t = np.linspace(0, 1, n, endpoint=False)[:, None]; a, b, d, e = Q[i:i + 4]; D.append(.5*(2*b + (d - a)*t + (2*a - 5*b + 4*d - e)*t**2 + (3*b - a - 3*d + e)*t**3))
            D = np.concatenate(D + [P[-1:]]); g = np.gradient(D, axis=0); down = np.clip(-g[:, 1]/np.maximum(np.hypot(g[:, 0], g[:, 1]), 1e-9), 0, 1); w = fat*(.30 + .70*down); w = np.convolve(np.pad(w, 3, 'edge'), np.ones(7)/7, 'valid')
            for (px, py), q in zip(D, w): c.ball(x + (u + px + py*slant)*high, y + py*high, max(q*high/2, 1.1), colour)
        u += HAND[k][0]


def poster(p, kind):
    """An invented show, 512 x 768."""
    W, H = p.w, p.h; r = np.random.default_rng(500 + kind)
    if kind == 0:
        for i in range(48): t = i/47; p.rect(0, i*16, W, i*16 + 17, hexa('f08a3a')*(1 - t) + hexa('5a1a4a')*t)
        p.ball(256, 330, 120, 'fbdca0'); p.poly([(0, 190), (110, 300), (190, 220), (320, 340), (420, 240), (512, 290), (512, 0), (0, 0)], '2a1236'); [p.line([(256 + i*9 - 40, 250), (256 + i*9 - 40, 430)], 1.5, '3a1a30') for i in range(10)]; p.poly([(200, 230), (312, 230), (330, 330), (300, 420), (212, 420), (182, 330)], '6b2a1a'); p.ball(256, 325, 24, '1c0c10'); p.rect(246, 420, 266, 600, '4a1c14'); p.text('TAR AXŞAMI', 256, 660, 54, 'fff2d6', True, .5, 440); p.text('Filarmoniya bağı', 256, 616, 24, 'fbdca0', False, .5); p.text('14 fevral   19:00', 256, 60, 34, 'ffffff', True, .5); p.text('biletlər kassada', 256, 26, 18, 'fbdca0', False, .5)
    elif kind == 1:
        p.rect(0, 0, W, H, '1b6f66'); [p.poly([(256, 380), (256 + 700*cos(i*tau/24), 380 + 700*sin(i*tau/24)), (256 + 700*cos((i + .5)*tau/24), 380 + 700*sin((i + .5)*tau/24))], '238579') for i in range(24)]; p.ball(256, 380, 150, 'f3ead2'); p.ball(200, 410, 28, '1c1c1c'); p.ball(312, 410, 28, '1c1c1c'); p.ball(256, 360, 26, 'c8281c'); p.poly([(170, 330), (342, 330), (300, 280), (212, 280)], 'c8281c'); p.poly([(150, 500), (256, 640), (362, 500)], 'f2b521'); p.text('SİRK GƏLDİ', 256, 672, 58, 'f2b521', True, .5, 460); p.text('Hər şənbə və bazar', 256, 130, 34, 'ffffff', True, .5); p.text('uşaqlar 5 AZN', 256, 80, 28, 'f3ead2', False, .5)
    elif kind == 2:
        p.rect(0, 0, W, H, '101725'); [p.ball(r.uniform(0, W), r.uniform(300, H), r.uniform(1, 3), 'dfe6f2') for i in range(120)]; [p.poly([(q, 120), (q + w, 120), (q + w*.8, 120 + h), (q + w*.3, 120 + h*1.08)], k) for q, w, h, k in ((90, 110, 360, 'd8501c'), (210, 120, 440, 'e8892a'), (330, 100, 320, 'b8301c'))]; p.rect(0, 0, W, 130, '0a0e18'); p.text('OD ŞƏHƏRİ', 256, 664, 62, 'f7f2df', True, .5, 440); p.text('yeni film', 256, 624, 26, 'e8892a', False, .5); p.text('3 marta qədər kinolarda', 256, 60, 28, 'f7f2df', True, .5, 440)
    elif kind == 3:
        p.rect(0, 0, W, H, 'f2efe6'); p.rect(0, 0, W, 210, 'c4162a'); [p.ball(256 + 120*cos(i*tau/9), 440 + 120*sin(i*tau/9), 58, ('e04a5a', 'd8334a')[i % 2]) for i in range(9)]; p.ball(256, 440, 70, 'f2c531'); p.text('YAZ ENDİRİMİ', 256, 664, 48, 'c4162a', True, .5, 450); p.text('-40%', 256, 84, 92, 'ffffff', True, .5); p.text('bütün ayaqqabılar', 256, 38, 24, 'f6d9d6', False, .5)
    elif kind == 4:
        p.rect(0, 0, W, H, '2456a4'); p.poly([(0, 0), (512, 0), (512, 330), (0, 170)], 'f4f4f0'); p.ball(256, 420, 130, 'f4f4f0'); [p.poly([(256 + 46*cos(i*tau/5 + k*pi/5 + pi/2)*(1 if k == 0 else .85), 420 + 46*sin(i*tau/5 + k*pi/5 + pi/2)) for i in range(5) for k in (0, 1)], '1c1c1c')]; p.text('BÖYÜK OYUN', 256, 664, 58, 'ffffff', True, .5, 450); p.text('SAHİL – ABŞERON', 256, 80, 38, '2456a4', True, .5, 440); p.text('stadion   20:00', 256, 34, 26, '2456a4', False, .5)
    else:
        p.rect(0, 0, W, H, 'e8d9b8'); p.rect(26, 26, W - 26, H - 26, '7a2430'); p.rect(40, 40, W - 40, H - 40, 'e8d9b8'); p.poly([(60, 620), (452, 620), (452, 300), (400, 420), (256, 560), (112, 420), (60, 300)], '9a2a36'); p.rect(60, 180, 452, 200, '7a2430'); p.text('KÖHNƏ EV', 256, 230, 50, '3a1a14', True, .5, 380); p.text('komediya, iki pərdə', 256, 120, 26, '3a1a14', False, .5); p.text('Gənclər səhnəsi', 256, 76, 26, '7a2430', True, .5)


def note(p, lines, ink='1c1c1c', high=.2):
    """A price card written with a thick pen."""
    n = len(lines)
    for i, t in enumerate(lines): p.text(t, p.w/2, p.h*(1 - (i + .85)/(n + .25)), p.h/(n + .6)*.62, ink, True, .5, p.w*.9)


def press():
    """Signs of the domed press kiosk."""
    c = Canvas(N, N, 'f4f4f2', .35); SPOTS.clear()
    for k, y in enumerate((1792, 1536)):
        p = Canvas(2048, 256, '0f4a34', .3); p.rect(0, 0, 2048, 10, '0b3627'); p.rect(0, 246, 2048, 256, '0b3627'); script(p, 'Mətbuat Köşkü', 940, 42, 90, 'eef0ea', fat=.21); p.text(('№ 118', '№ 47')[k], 1950, 40, 26, 'dfe4dc', True, .5); c.paste(p, 0, y); SPOTS[f'band{k}'] = (0, y, 2048, y + 256)
    for i in range(4): p = Canvas(512, 768, 'ffffff', .2); poster(p, i); c.paste(p, i*512, 768); SPOTS[f'poster{i}'] = (i*512, 768, i*512 + 512, 1536)
    for i in range(2): p = Canvas(512, 768, 'ffffff', .2); poster(p, i + 4); c.paste(p, i*512, 0); SPOTS[f'poster{i + 4}'] = (i*512, 0, i*512 + 512, 768)
    x = 1024
    for k, w, h, back, L in (('coffee', 256, 192, 'fdfcf6', ('ÇAY 50 qəpik', 'KOFE 1 manat', 'SU 60 qəpik')), ('change', 256, 192, 'f7ec9a', ('KONTUR', 'VAR')), ('open', 256, 192, '1f5a3c', ('AÇIQDIR', '08:00 – 23:00'))): p = Canvas(w, h, back, .7); note(p, L, 'f4f1e4' if k == 'open' else '1b1c5a' if k == 'coffee' else '1c1c1c'); c.paste(p, x, 384); SPOTS[k] = (x, 384, x + w, 384 + h); x += w
    p = Canvas(512, 96, '1c4f9e', .3); p.text('SƏRİN İÇKİLƏR', 256, 30, 40, 'ffffff', True, .5, 470); c.paste(p, 1024, 640); SPOTS['cold'] = (1024, 640, 1536, 736); p = Canvas(384, 256, 'cfd1ce', .5)
    for j in range(16): p.rect(14, 10 + j*15, 370, 18 + j*15, '3a3e40'); p.rect(14, 18 + j*15, 370, 21 + j*15, 'eceeec')
    c.paste(p, 1024, 64); SPOTS['vent'] = (1024, 64, 1408, 320); p = Canvas(256, 256, 'f2f1ec', .5); p.ball(128, 128, 118, 'c9ccca'); [p.ball(128, 128, 112 - i*14, ('3c4042', 'aeb2b0')[i % 2]) for i in range(8)]; c.paste(p, 1440, 64); SPOTS['fan'] = (1440, 64, 1696, 320)
    p = Canvas(192, 256, 'f2c21c', .3); p.rect(8, 8, 184, 248, 'c4201c', 12); p.ball(96, 150, 74, 'f2c21c', 40); p.text('XIRÇ', 96, 134, 38, 'c4201c', True, .5); p.text('duzlu çips', 96, 54, 22, 'fff4d2', True, .5, 160); c.paste(p, 1712, 64); SPOTS['snack'] = (1712, 64, 1904, 320)
    c.rect(1920, 0, 2048, 384, 'f6f6f4'); return dusty(c, 411, .06)


def painted(p, seed, stroke=9., rough=.10):
    """Turns a drawing into brushwork: short strokes that carry their own colour, thick and thin."""
    H, W = p.c.shape[:2]; n = max(H, W); a, b, t = band(n, 7, 30, seed)[:H, :W], band(n, 7, 30, seed + 1)[:H, :W], band(n, 24, 150, seed + 2, .35, 1)[:H, :W]; Y, X = np.mgrid[:H, :W]; ang = band(n, 1, 5, seed + 3)[:H, :W]*1.2
    x = np.clip(X + stroke*(a*np.cos(ang) + .3*b), 0, W - 1).astype(int); y = np.clip(Y + stroke*(a*np.sin(ang) - .3*b), 0, H - 1).astype(int); p.c = np.clip(p.c[y, x]*(1 + rough*.55*t[..., None]) + .02*t[..., None], 0, 1); p.r = np.clip(.45 + .08*t, 0, 1)


def painting(n):
    """Sixteen things painters sell on the square: pomegranates, the tower by the sea, horses, flowers, lanes of the Old City. No faces."""
    p = Canvas(512, 504, 'e9e2d2'); r = np.random.default_rng(900 + n); P = p.poly
    def wash(y0, y1, lo, hi, m=30):
        for i in range(m): t = i/(m - 1); p.rect(0, y0 + (y1 - y0)*i/m, 512, y0 + (y1 - y0)*(i + 1)/m + 1, hexa(lo)*(1 - t) + hexa(hi)*t)
    def fruit(x, y, R, c='a8201f'):
        p.ball(x + R*.2, y - R*.75, R*1.1, hexa('4a3a30'), R*.3); p.ball(x, y, R, c); p.ball(x - R*.3, y + R*.3, R*.45, np.minimum(hexa(c)*1.55 + .05, 1)); P([(x - R*.22, y + R*.9), (x - R*.3, y + R*1.3), (x, y + R*1.1), (x + R*.3, y + R*1.3), (x + R*.22, y + R*.9)], hexa(c)*.75)
    def tower(x, y, w, h, c='b98d5a'):
        p.rect(x, y, x + w, y + h, c); p.rect(x + w*.62, y, x + w, y + h, hexa(c)*.68); p.rect(x + w*.95, y, x + w*1.35, y + h*.9, hexa(c)*.55); [p.rect(x, y + h*k/14, x + w, y + h*k/14 + 3, hexa(c)*.8) for k in range(7, 14)]; p.rect(x + w*.3, y + h*.55, x + w*.38, y + h*.65, '2a1c14')
    def horse(x, y, s, c):
        P([(x - 60*s, y), (x - 40*s, y + 26*s), (x + 30*s, y + 24*s), (x + 52*s, y + 62*s), (x + 66*s, y + 84*s), (x + 96*s, y + 62*s), (x + 92*s, y + 50*s), (x + 72*s, y + 56*s), (x + 60*s, y + 14*s), (x + 44*s, y - 14*s), (x - 40*s, y - 14*s)], c); P([(x - 58*s, y + 16*s), (x - 100*s, y + 22*s), (x - 118*s, y - 6*s), (x - 80*s, y + 4*s)], hexa(c)*.6); P([(x + 34*s, y + 30*s), (x + 62*s, y + 88*s), (x + 38*s, y + 74*s), (x + 18*s, y + 40*s)], hexa(c)*.55)
        for a, b, d in ((-46, -84, -70), (-34, -26, -72), (38, 74, -40), (30, 40, -78)): p.line([(x + a*s, y - 8*s), (x + (a + b)/2*s + 6*s, y - 40*s), (x + b*s, y + d*s)], 9*s, hexa(c)*.85)
    def bunch(x, y, R, cols, m, size):
        for i in range(m//2): a = r.uniform(0, tau); q = R*r.random()**.5; p.ball(x + q*cos(a)*1.15, y + q*sin(a), size*1.1, hexa('4d6b3a')*r.uniform(.6, 1.2))
        for i in range(m): a = r.uniform(0, tau); q = R*r.random()**.5; c = hexa(cols[i % len(cols)])*r.uniform(.8, 1.15); p.ball(x + q*cos(a), y + q*sin(a), size*r.uniform(.7, 1.2), np.minimum(c, 1)); p.ball(x + q*cos(a) + size*.15, y + q*sin(a) + size*.2, size*.35, np.minimum(c*1.35, 1))
    def vase(x, y, c): P([(x - 34, y), (x + 34, y), (x + 52, y + 60), (x + 24, y + 118), (x - 24, y + 118), (x - 52, y + 60)], c); P([(x + 8, y + 4), (x + 32, y + 4), (x + 48, y + 60), (x + 22, y + 112), (x + 10, y + 112)], hexa(c)*.7)
    if n in (0, 5, 10):
        wash(0, 190, '8a6a4a' if n else '5d7a86', 'c9a878' if n else '9fb6b4'); wash(190, 504, ('d8c9a6', '6b8f94', '2f4a5a')[n//5], ('efe6cc', 'cfe0d8', '7fa8a4')[n//5]); [fruit(70 + (i % 5)*88 + r.uniform(-14, 14), 120 + (i//5)*70 + r.uniform(-14, 14), r.uniform(40, 54), ('a8201f', 'b8301f', '8f1a24')[i % 3]) for i in range((8, 6, 10)[n//5])]
        if n == 5: x, y = 400, 130; p.ball(x, y, 62, 'c8a03a', 44); [p.ball(x + r.uniform(-44, 44), y + r.uniform(-26, 26), 8, 'b0141c') for i in range(34)]
    elif n in (1, 11):      # the tower and the sea
        wash(230, 504, ('f2b07a', 'bcd6e0')[n > 1], ('5f4a8c', '5f98c8')[n > 1]); wash(0, 240, '24477a' if n == 1 else '2f7a96', '6f8fb8' if n == 1 else '7fbcc4'); P([(0, 90), (200, 130), (512, 110), (512, 0), (0, 0)], 'a8783f' if n == 1 else '8a9a5a'); [p.rect(230 + i*44, 100, 268 + i*44, 100 + r.uniform(60, 130), hexa('c99a5c')*r.uniform(.6, 1.05)) for i in range(6)]; tower(110, 100, 90, 270); [p.line([(r.uniform(0, 300), y), (r.uniform(300, 512), y)], 3, 'dfe6ea') for y in range(150, 235, 14)] if n == 11 else [p.ball(r.uniform(0, 512), r.uniform(340, 490), r.uniform(30, 70), 'e87a5a', 14) for i in range(9)]
    elif n in (2, 13): wash(0, 504, ('cbb58e', 'e7d3a8')[n > 2], ('efe3c6', 'd9905a')[n > 2]); [p.ball(r.uniform(60, 460), r.uniform(60, 110), 50, 'c9ad80', 16) for i in range(12)]; [horse(x, y, s, c) for x, y, s, c in ((180, 240, 1.3, 'e9e2d6'), (300, 220, 1.35, '2a2020'), (390, 250, 1.1, '7a3f24'))[:3 if n == 2 else 2]]
    elif n in (3, 8, 14): wash(0, 504, ('b9a88a', '27324a', 'dfe6e2')[(3, 8, 14).index(n)], ('e9e2ce', '5a6f96', 'b9ccd6')[(3, 8, 14).index(n)]); vase(256, 60, ('e6e0d0', 'b89a5a', '3f6f8a')[(3, 8, 14).index(n)]); bunch(256, 310, 150, (('9a7fc0', 'c3b0e0', '7a5fa8'), ('4a3fa8', '6a5fd0', '8f86e8'), ('c8281c', 'e0502c', 'e8e0d0'))[(3, 8, 14).index(n)], 90, 21)
    elif n in (4, 7):      # a lane of the Old City with a wooden balcony
        wash(300, 504, 'cfe0ea', '6fa4cc' if n == 4 else 'e8b070'); P([(0, 0), (512, 0), (330, 170), (200, 170)], 'b8a68c'); P([(0, 0), (200, 170), (200, 400), (0, 504)], 'c9a878'); P([(512, 0), (330, 170), (330, 380), (512, 504)], '9a7a56'); p.rect(200, 170, 330, 350, 'b08a5c'); P([(60, 250), (190, 260), (190, 350), (60, 380)], '6b4024'); [P([(70 + i*24, 258), (86 + i*24, 259), (86 + i*24, 345), (70 + i*24, 350)], 'a9c0c4') for i in range(5)]; P([(236, 170), (292, 170), (292, 240), (264, 266), (236, 240)], '3a2618'); P([(400, 90), (460, 40), (460, 210), (400, 230)], '4a2f1c'); [p.line([(150, 420 - i*30), (420, 440 - i*34)], 2, '4a4a4a') for i in range(2)]
    elif n == 6: wash(0, 250, '1f5f8a', '3f9ab4'); wash(250, 504, 'f3e3b0', 'e8936a'); p.ball(330, 262, 44, 'fff0c0'); [p.line([(330 - w + r.uniform(-9, 9), 245 - i*13), (330 + w, 245 - i*13)], 6, 'f7d89a') for i, w in enumerate(range(20, 160, 9))]; P([(120, 215), (260, 215), (236, 180), (146, 180)], '3a2418'); P([(186, 222), (186, 380), (120, 236)], 'f2ead8'); P([(194, 226), (194, 360), (250, 236)], 'd8cbb0')
    elif n == 9:      # a sheet of circles and lines
        wash(0, 504, 'd9d0b8', 'c0b690')
        for i in range(26): x, y, R = r.uniform(30, 480), r.uniform(30, 474), r.uniform(16, 62); c = ('6b6a3a', '8f8a5a', 'e9e4d2', '4a4a2e', 'b89a5a')[i % 5]; p.ball(x, y, R, c); p.ball(x, y, R*.72, 'e4dcc4'); p.line([(x, y), (x + r.uniform(-120, 120), y + r.uniform(-120, 120))], 5, c)
    elif n == 12: wash(0, 210, '7a8f3a', 'a9b85a'); wash(210, 504, 'e9efe8', '7fb0d0'); P([(0, 210), (120, 300), (240, 230), (380, 330), (512, 220)], '7a8fa8'); [(p.ball(x, y, 8 + (190 - y)*.11, 'd02a1c', 6 + (190 - y)*.09), p.ball(x, y - 2, 2.5 + (190 - y)*.03, '1c1414')) for x, y in sorted(r.uniform((0, 6), (512, 190), (70, 2)).tolist(), key=lambda q: -q[1])]
    else:      # a carpet
        p.rect(0, 0, 512, 504, '7a1c22'); p.rect(30, 30, 482, 474, '1c2a4a'); p.rect(60, 60, 452, 444, '9a2a28')
        for q in range(3): y = 130 + q*122; P([(256, y + 58), (360, y), (256, y - 58), (152, y)], 'd9b870'); P([(256, y + 40), (326, y), (256, y - 40), (186, y)], '1c2a4a'); P([(256, y + 20), (290, y), (256, y - 20), (222, y)], 'c8502c')
        for i in range(13):
            for y in (45, 459): p.rect(36 + i*34, y - 8, 56 + i*34, y + 8, ('d9b870', 'c8502c')[i % 2])
            for x in (45, 467): p.rect(x - 8, 36 + i*33, x + 8, 54 + i*33, ('d9b870', '4f8a7a')[i % 2])
    painted(p, 950 + 5*n, (5., 3.)[n in (9, 15)]); return p


def canvas():
    c = Canvas(N, N, 'ece6d8', .6)
    for n in range(16): c.paste(painting(n), n % 4*512, n//4*504)
    return c.c, orm(np.ones((N, N)), c.r, 0.), None


def painters():
    """Cards of the painters."""
    c = Canvas(N, N, 'f4f1e6', .7); SPOTS.clear()
    for k, x, y, w, h, back, L in (('order', 0, 0, 512, 384, 'f7f3e2', ('PORTRET', 'sifarişi', '30 dəqiqə')), ('sale', 512, 0, 512, 384, '2c1d14', ('RƏSM', 'ƏSƏRLƏRİ', 'SATILIR'))): p = Canvas(w, h, back, .7); note(p, L, '3a1c12' if k == 'order' else 'ecd9a8'); c.paste(p, x, y); SPOTS[k] = (x, y, x + w, y + h)
    return dusty(c, 431, .05)


def stencil(p, t, x, y, high, colour, r, wide=None):
    """Letters cut from sheet and glued on by hand: each one a little higher, lower, larger. No two alike."""
    from draw import word, cap
    L = [word(q)[0][:, 0].max()*high/cap() if q != ' ' else high*.45 for q in t]; k = min(1., (wide or 1e9)/(sum(L) + high*.16*len(t))); u = x - (sum(L) + high*.16*(len(t) - 1))*k/2
    for q, w in zip(t, L):
        if q != ' ': h = high*r.uniform(.92, 1.06); p.text(q, u, y + r.uniform(-.05, .05)*high, h, colour, True, 0, w*k)
        u += (w + high*.16)*k


def hood():
    """Signs of the kiosks with a hood: five facets with yellow letters, the barrel with white ones, the board with the names of the papers."""
    c = Canvas(N, N, 'f4f4f2', .5); SPOTS.clear(); r = np.random.default_rng(441)
    for i, t in enumerate(('QƏZET', 'MƏTBUAT', 'YAYIMI', 'KÖŞK – № 48', 'JURNAL')):
        p = Canvas(512, 200, '1d5145', .6); stencil(p, t, 256, 66, 74, 'e8b81f', r, 430); x, y = i % 4*512, 1848 - i//4*200; c.paste(p, x, y); SPOTS[f'facet{i}'] = (x, y, x + 512, y + 200)
    p = Canvas(512, 200, '4d7266', .7); stencil(p, 'KÖŞK', 256, 50, 92, 'dfe3dc', r, 400); c.paste(p, 512, 1648); SPOTS['roof'] = (512, 1648, 1024, 1848)
    p = Canvas(2048, 480, '1f4a3a', .6); p.text('QƏZET KÖŞKÜ-68', 1024, 62, 150, 'f1f1ea', True, .5, 1720); c.paste(p, 0, 1168); SPOTS['barrel'] = (0, 1168, 2048, 1648); SPOTS['green'] = (20, 1180, 100, 1260)
    p = Canvas(1536, 512, 'f0efe9', .5); p.rect(0, 0, 1536, 6, '8a8a86'); p.rect(0, 506, 1536, 512, '8a8a86'); p.text('ELANLARIN QƏBULU MƏNTƏQƏSİ', 768, 430, 50, '1c1c1c', True, .5, 1480)
    for t, x, y, h, w, k, back in (('ŞƏHƏR SƏSİ', 40, 330, 62, 440, '1c1c1c', None), ('yeni gün', 560, 325, 60, 400, 'a3182a', None), ('İDMAN MEYDANI', 1010, 330, 50, 490, 'f4f4f0', '1f6a3c'), ('SAHİL', 40, 225, 74, 400, '1a4a90', None), ('Xəzri Xəbər', 500, 230, 58, 460, '1c1c1c', None), ('MƏHƏLLƏ', 1010, 225, 66, 480, '1c1c1c', None), ('Həftənin Sözü', 40, 130, 54, 440, 'f4f4f0', 'b3121c'), ('ABŞERON', 540, 122, 68, 420, '1c1c1c', None), ('KROSVORD', 1010, 126, 58, 480, '6a2a8a', None), ('ev · maşın · iş', 40, 36, 48, 420, '1c1c1c', None), ('İTKİ ELANLARI', 520, 36, 46, 440, '1c1c1c', 'e2e0d8'), ('AVTO YOL', 1010, 30, 62, 480, 'c4401c', None)):
        if back: p.rect(x - 12, y - 14, x + w + 12, y + h + 14, back)
        p.text(t, x, y, h, k, True, 0, w)
    c.paste(p, 0, 640); SPOTS['names'] = (0, 640, 1536, 1152); p = Canvas(256, 384, 'fbfaf6', .7)
    for i, (s, m) in enumerate((('ÇAY', '50 q'), ('KOFE', '60 q'), ('KAPUÇİNO', '1 AZN'), ('PİROJKİ', '60 q'), ('SU', '50 q'))): p.text(s, 12, 312 - i*68, 30, '3a1a5a', True, 0, 132); p.text(m, 246, 312 - i*68, 26, 'b3121c', True, 1, 84)
    c.paste(p, 1568, 720); SPOTS['prices'] = (1568, 720, 1824, 1104); p = Canvas(384, 256, 'cfd1ce', .5)
    for j in range(16): p.rect(14, 10 + j*15, 370, 18 + j*15, '3a3e40'); p.rect(14, 18 + j*15, 370, 21 + j*15, 'eceeec')
    c.paste(p, 0, 340); SPOTS['vent'] = (0, 340, 384, 596); p = Canvas(512, 512, 'b9bbb6', .45)
    for j in range(32): p.rect(0, j*16, 512, j*16 + 3, '6f716d'); p.rect(0, j*16 + 12, 512, j*16 + 16, 'd3d5d0')
    c.paste(p, 420, 100); SPOTS['roller'] = (420, 100, 932, 612); p = Canvas(256, 128, 'f4f2ea', .6); p.text('SU  •  SAQQIZ', 128, 46, 34, '1f63b0', True, .5, 230); c.paste(p, 960, 480); SPOTS['small'] = (960, 480, 1216, 608)
    c.rect(1900, 0, 2048, 300, 'f6f6f4'); return dusty(c, 442, .10)


def corn(p, x, y, s, r):
    """A paper cup of corn: striped cup, heaped yellow grains."""
    p.poly([(x - 40*s, y + 90*s), (x + 40*s, y + 90*s), (x + 30*s, y), (x - 30*s, y)], 'f6f2e6'); [p.poly([(x + (i*16 - 40)*s, y + 90*s), (x + (i*16 - 32)*s, y + 90*s), (x + (i*12 - 24)*s, y), (x + (i*12 - 30)*s, y)], 'c8281c') for i in range(5)]
    for i in range(60): u = r.uniform(-42, 42); p.ball(x + u*s, y + (92 + r.uniform(0, 26)*(1 - (u/46)**2))*s, 6.5*s, hexa('f2bc1c')*r.uniform(.82, 1.08), 5*s)


def cone(p, x, y, s, c):
    p.poly([(x - 34*s, y + 110*s), (x + 34*s, y + 110*s), (x, y)], 'd19a4e'); [p.line([(x + i*17*s, y + 108*s), (x + i*4*s + 14*s*(1 if i < 0 else -1), y + 50*s)], 3*s, 'a56f2c') for i in (-1, 0, 1)]
    for j, w in enumerate((44, 34, 23, 11)): p.ball(x, y + (124 + j*25)*s, w*s, c, 18*s); p.ball(x - w*.3*s, y + (130 + j*25)*s, w*.4*s, np.minimum(hexa(c)*1.2 + .04, 1), 6*s)


def sweets():
    """Light boxes and cards of the sweets kiosk on the Boulevard."""
    c = Canvas(N, N, 'f4f4f2', .35); SPOTS.clear(); r = np.random.default_rng(451)
    p = Canvas(768, 768, 'f3c831', .25); [p.poly([(384, 330), (384 + 800*cos(i*tau/20), 330 + 800*sin(i*tau/20)), (384 + 800*cos((i + .5)*tau/20), 330 + 800*sin((i + .5)*tau/20))], 'f7d75a') for i in range(20)]; [corn(p, 190 + i*190, 180 + 50*(i == 1), 1.75, r) for i in range(3)]; p.rect(0, 0, 768, 130, '2f8f46'); p.text('QARĞIDALI', 384, 556, 88, 'ffffff', True, .5, 660); p.text('QARĞIDALI', 388, 562, 88, 'c8281c', True, .5, 660); p.text('isti, yağlı, duzlu', 384, 66, 44, 'fff6d8', True, .5); c.paste(p, 0, 1280); SPOTS['corn'] = (0, 1280, 768, 2048)
    p = Canvas(1024, 768, 'bfe3f2', .25)
    for i in range(40): t = i/39; p.rect(0, i*20, 1024, i*20 + 20, hexa('f4fafc')*(1 - t) + hexa('5fb4dc')*t)
    p.poly([(0, 0), (1024, 0), (1024, 150), (700, 230), (300, 130), (0, 210)], 'f7f4ec'); [cone(p, 130 + i*128, 170 + 26*(i % 2), 1.75, ('f6e6c0', 'ef9cb8', '7a4426', 'bfe3a4', 'f4f1e6', 'd8432f', 'f2b64a')[i]) for i in range(7)]; p.text('DONDURMA', 516, 554, 100, '1f5fa8', True, .5, 900); p.text('DONDURMA', 512, 560, 100, 'ffffff', True, .5, 900); p.text('doqquz dad  ·  1 AZN', 512, 80, 50, '1f5fa8', True, .5); c.paste(p, 768, 1280); SPOTS['ice'] = (768, 1280, 1792, 2048)
    p = Canvas(768, 768, 'f6c9dc', .25); [p.ball(r.uniform(0, 768), r.uniform(0, 768), r.uniform(8, 26), 'fbe0ea') for i in range(50)]
    for x, k in ((200, 'f2a0c0'), (400, 'a9d4ee'), (590, 'f7e2a0')): p.line([(x, 90), (x, 360)], 12, 'f4f1e6'); [p.ball(x + r.uniform(-70, 70), 400 + r.uniform(-76, 76), r.uniform(40, 60), np.minimum(hexa(k)*r.uniform(.93, 1.06), 1)) for i in range(20)]
    p.text('PAMBIQ ŞƏKƏR', 384, 584, 72, 'b8346a', True, .5, 690); p.text('uşaqlar üçün', 384, 66, 40, 'b8346a', True, .5); c.paste(p, 0, 512); SPOTS['cotton'] = (0, 512, 768, 1280)
    p = Canvas(512, 128, 'c4201c', .25); p.text('SOYUQ SU', 256, 40, 60, 'ffffff', True, .5, 460); c.paste(p, 768, 1152); SPOTS['cold'] = (768, 1152, 1280, 1280); p = Canvas(384, 512, '2a1d15', .7); p.rect(8, 8, 376, 504, '1f1510')
    for i, (s, m) in enumerate((('Qarğıdalı', '2'), ('Popkorn', '2'), ('Pambıq şəkər', '3'), ('Dondurma', '1'), ('Limonad', '2'), ('Çay', '1'), ('Şar', '4'))): p.text(s, 28, 436 - i*62, 32, 'f2e8d0', False, 0, 250); p.text(m, 350, 436 - i*62, 34, 'f0b91e', True, 1)
    c.paste(p, 768, 640); SPOTS['menu'] = (768, 640, 1152, 1152); p = Canvas(384, 192, 'b8201c', .3); p.text('POPKORN', 192, 66, 62, 'f7e2a0', True, .5, 340); p.rect(0, 0, 384, 12, 'f0b91e'); p.rect(0, 180, 384, 192, 'f0b91e'); c.paste(p, 1152, 960); SPOTS['pop'] = (1152, 960, 1536, 1152)
    p = Canvas(256, 256, 'f2c43a', .8); [p.ball(r.uniform(0, 256), r.uniform(0, 256), r.uniform(7, 13), hexa(('f7e9b8', 'fbf4dc', 'f2d277')[i % 3])*r.uniform(.85, 1.02)) for i in range(420)]; c.paste(p, 1152, 700); SPOTS['popped'] = (1152, 700, 1408, 956); p = Canvas(256, 256, 'c98a1c', .5); [p.ball(r.uniform(0, 256), r.uniform(0, 256), r.uniform(5, 8), hexa('f4b81c')*r.uniform(.8, 1.1), 5) for i in range(700)]; c.paste(p, 1412, 700); SPOTS['grains'] = (1412, 700, 1668, 956)
    c.rect(1900, 0, 2048, 300, 'f6f6f4'); return dusty(c, 452, .05)


SIGNS = {'press': press, 'things': press, 'painters': painters, 'hood': hood, 'sweets': sweets}


def layout(kind):
    """Fills SPOTS without keeping the picture: the bodies need the places first."""
    if kind not in _made: _made[kind] = SIGNS[kind](), dict(SPOTS)
    SPOTS.clear(); SPOTS.update(_made[kind][1])


_made = {}


def draw(k, kind):
    if k == 'goods': return goods()
    if k == 'canvas': return canvas()
    if k == 'signs': layout(kind); return _made[kind][0]
    return textures.ALL[k]()
