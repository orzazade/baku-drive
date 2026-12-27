"""One sheet of 2048 x 2048 with everything printed: pictures for the wall, carpets, signs, shelves of the shops. All invented and drawn here."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'kit')]
import numpy as np
from printed import Page

N = 2048
# name -> (x0, y0, x1, y1) in pixels, y up
SPOT = {'film1': (0, 1688, 480, 2048), 'film2': (480, 1688, 960, 2048), 'film3': (960, 1688, 1440, 2048), 'film4': (1440, 1688, 1920, 2048), 'carpet1': (0, 1140, 340, 1684), 'carpet2': (344, 1140, 684, 1684), 'carpet3': (688, 1140, 1028, 1684),
        'way': (1036, 1424, 1292, 1680), 'metro': (1296, 1424, 1552, 1680), 'exit': (1556, 1552, 2044, 1680), 'board': (1556, 1144, 2044, 1548), 'poster1': (1036, 1024, 1290, 1420), 'poster2': (1294, 1024, 1550, 1420),
        'shelf1': (0, 620, 1020, 1132), 'shelf2': (1024, 508, 2044, 1020), 'sign1': (0, 500, 1020, 616), 'sign2': (0, 380, 1020, 496), 'sign3': (1024, 388, 2044, 504), 'sign4': (1024, 268, 2044, 384), 'papers': (0, 4, 500, 376), 'flowers': (504, 4, 1020, 376), 'passage': (1024, 148, 2044, 264), 'push': (1024, 80, 1300, 140), 'white': (1960, 1980, 2040, 2040), 'dark': (1960, 1700, 2040, 1760)}


def uv(name, pad=1.5): a = SPOT[name]; return ((a[0] + pad)/N, (a[1] + pad)/N, (a[2] - pad)/N, (a[3] - pad)/N)


def film(p, x, y, w, h, k, r):
    """Black mount, white line, an old view of a town, a road, ships or a stage. No people one could know."""
    p.rect(x, y, x + w, y + h, (.045, .045, .05)); a, b, c, d = x + w*.17, y + h*.2, x + w*.83, y + h*.86; p.fade(a, b, c, d, (.55,)*3, (.86,)*3)
    if k == 0:
        for i in range(9): u = a + (c - a)*i/9; t = r.uniform(.25, .75)*(d - b); g = r.uniform(.2, .5); p.rect(u, b, u + (c - a)/8.4, b + t, (g,)*3); [p.rect(u + 6 + 12*q, b + 12 + 18*z, u + 11 + 12*q, b + 22 + 18*z, (g*.4,)*3) for q in range(2) for z in range(int(t/20))]
    if k == 1:
        p.poly([(a, b), (c, b), ((a + c)/2 + 10, b + (d - b)*.55), ((a + c)/2 - 10, b + (d - b)*.55)], (.26,)*3); [p.rect(a + 12 + i*(c - a)/2.3*(1 - .16*i)*.5, b + 40 + 22*i, a + 18 + i*(c - a)/2.3*(1 - .16*i)*.5, b + 150 - 6*i, (.12,)*3) for i in range(4)]; p.disc(c - 46, d - 40, 17, (.97,)*3)
    if k == 2:
        p.rect(a, b, c, b + (d - b)*.38, (.32,)*3); [p.rect(a, b + 6 + 9*i, c, b + 8 + 9*i, (.42,)*3) for i in range(8)]
        for q, s in ((.3, 1.), (.68, .7)): u, v = a + (c - a)*q, b + (d - b)*.34; p.poly([(u - 52*s, v + 14*s), (u + 52*s, v + 14*s), (u + 38*s, v - 10*s), (u - 38*s, v - 10*s)], (.1,)*3); p.poly([(u - 4*s, v + 16*s), (u - 4*s, v + 120*s), (u + 44*s, v + 24*s)], (.93,)*3)
    if k == 3:
        p.rect(a, b, c, d, (.12,)*3); p.poly([(a + 30, d), (a + 70, d), (c - 60, b + 26), (a + 60, b + 26)], (.5,)*3, .6); p.disc((a + c)/2, b + 34, 96, (.8,)*3, 16); [p.rect(u, b, u + 14, d, (.24,)*3) for u in (a + 4, a + 26, c - 40, c - 18)]
    g = r.normal(size=(8, 8)); p.rect(x + w*.4, y + h*.07, x + w*.6, y + h*.12, (.85, .85, .82)); p.rect(x + w*.42, y + h*.088, x + w*.56, y + h*.096, (.3,)*3)


def carpet(p, x, y, w, h, cols, r):
    """A knotted carpet of our own drawing: borders of steps and hooks, a row of stars with eight points in the field."""
    red, blue, cream, gold, dark = cols; p.rect(x, y, x + w, y + h, cream); b = 0
    for wide, c, d in ((10, dark, gold), (22, red, cream), (8, cream, dark), (14, blue, gold), (32, dark, cream), (12, red, gold), (7, cream, dark)):
        p.rect(x + b, y + b, x + w - b, y + h - b, c); s = wide/2
        for a0, a1, fix, up in ((x + b, x + w - b, y + b + s, 0), (x + b, x + w - b, y + h - b - s, 0), (y + b, y + h - b, x + b + s, 1), (y + b, y + h - b, x + w - b - s, 1)):
            m = max(3, int((a1 - a0)/(wide*1.15)))
            for i in range(m):
                q = a0 + (a1 - a0)*(i + .5)/m; k = s*.72; P = [(q - k, fix), (q, fix - k), (q + k, fix), (q, fix + k)] if i % 2 else [(q - k*.4, fix - k), (q + k*.4, fix - k), (q + k*.4, fix + k), (q - k*.4, fix + k)]; p.poly([(v, u) if up else (u, v) for u, v in P], d)
        b += wide
    p.rect(x + b, y + b, x + w - b, y + h - b, red); cx = x + w/2; n = 3; hh = (h - 2*b)/n; s = 17
    for i in range(int((w - 2*b)/s)):            # the field is full of small hooks and diamonds
        for j in range(int((h - 2*b)/s)):
            u, v = x + b + s*(i + .5) + ((w - 2*b) % s)/2, y + b + s*(j + .5) + ((h - 2*b) % s)/2; c = (dark, gold, blue, cream)[(i*3 + j*5 + i*j) % 4]
            if (i + j) % 2: p.poly([(u - 6, v), (u, v - 6), (u + 6, v), (u, v + 6)], c); p.poly([(u - 2.5, v), (u, v - 2.5), (u + 2.5, v), (u, v + 2.5)], red)
            else: p.rect(u - 5, v - 1.5, u + 5, v + 1.5, c); p.rect(u - 5, v - 5, u - 2, v + 1, c); p.rect(u + 2, v - 1, u + 5, v + 5, c)
    for i in range(n):
        cy = y + b + hh*(i + .5); R = min(hh, w - 2*b)*.46
        for k, c in ((1., dark), (.88, gold), (.74, blue), (.5, cream), (.34, red), (.16, gold)):
            q = R*k; p.poly([(cx - q*.71, cy - q*.71), (cx + q*.71, cy - q*.71), (cx + q*.71, cy + q*.71), (cx - q*.71, cy + q*.71)], c); p.poly([(cx - q, cy), (cx, cy - q), (cx + q, cy), (cx, cy + q)], c)
        for u in (-1, 1):
            for v in (-1, 1): a, z = cx + u*(w/2 - b - 14), cy + v*hh*.4; p.poly([(a - 10, z), (a, z - 10), (a + 10, z), (a, z + 10)], cream); p.poly([(a - 5, z), (a, z - 5), (a + 5, z), (a, z + 5)], dark)


def shelf(p, name, r, kind):
    """Boards full of small things, brightly lit."""
    x0, y0, x1, y1 = SPOT[name]; p.rect(x0, y0, x1, y1, (.93, .93, .90)); rows = 5; hh = (y1 - y0)/rows; bright = [(.85, .12, .14), (.10, .42, .75), (.98, .76, .10), (.12, .55, .28), (.92, .45, .10), (.93, .93, .95), (.45, .16, .48), (.20, .70, .74), (.96, .55, .66), (.16, .16, .2)]
    for k in range(rows):
        y = y0 + k*hh; p.rect(x0, y, x1, y + hh, (.80, .81, .80)); p.fade(x0, y + hh*.72, x1, y + hh, (.80, .81, .80), (.62, .63, .63)); x = x0 + 4
        while x < x1 - 30:
            c = bright[int(r.integers(len(bright)))]; d = bright[int(r.integers(len(bright)))]; form = (kind + k + int(r.integers(2))) % 4; w, h = ((30, .62), (22, .74), (44, .5), (36, .70))[form]; m = int(r.integers(2, 6))
            for _ in range(m):
                if x + w > x1 - 4: break
                t = y + 9 + hh*h
                if form == 1: p.rect(x + 2, y + 9, x + w - 2, t - 14, c); p.rect(x + w/2 - 4, t - 14, x + w/2 + 4, t, d); p.rect(x + 2, y + 26, x + w - 2, y + 44, (.95, .95, .93))
                elif form == 2: p.disc(x + w/2, y + 9 + hh*.24, w*.46, c, hh*.24); p.disc(x + w/2, y + 12 + hh*.24, w*.22, d)
                else: p.rect(x + 1, y + 9, x + w - 1, t, c); p.rect(x + 5, y + 9 + hh*.3, x + w - 5, y + 9 + hh*.46, d); p.rect(x + w - 4, y + 9, x + w - 1, t, tuple(v*.7 for v in c))
                x += w + 1
            x += 5
        p.rect(x0, y, x1, y + 9, (.55, .56, .57)); [p.rect(u, y + 1, u + 26, y + 8, (.98, .93, .3)) for u in range(x0 + 14, x1 - 30, 62)]


def sheet():
    p = Page(N, N, (.92, .92, .90)); r = np.random.default_rng(5); w = (1., 1., 1.); S = SPOT
    for k in range(4): a = S[f'film{k + 1}']; film(p, a[0], a[1], a[2] - a[0], a[3] - a[1], k, r)
    p.rect(*S['dark'], (.05, .05, .055)); p.rect(1940, 1960, 2048, 2048, (.95, .95, .94)); C = dict(red=(.50, .06, .08), blue=(.07, .11, .24), cream=(.80, .71, .54), gold=(.72, .45, .14), dark=(.08, .05, .06), green=(.08, .22, .16))
    for n, c in (('carpet1', ('red', 'blue', 'cream', 'gold', 'dark')), ('carpet2', ('blue', 'red', 'cream', 'gold', 'dark')), ('carpet3', ('red', 'green', 'cream', 'gold', 'dark'))): a = S[n]; carpet(p, a[0], a[1], a[2] - a[0], a[3] - a[1], [C[i] for i in c], r)
    x, y, X, Y = S['way']; p.rect(x, y, X, Y, (.02, .22, .62)); p.rect(x + 10, y + 10, X - 10, Y - 10, w); p.rect(x + 16, y + 16, X - 16, Y - 16, (.02, .22, .62)); p.line([(x + 40, y + 190), (x + 86, y + 190), (x + 86, y + 154), (x + 122, y + 154), (x + 122, y + 118), (x + 158, y + 118), (x + 158, y + 82), (x + 194, y + 82), (x + 194, y + 48), (x + 226, y + 48)], 10, w)
    p.disc(x + 150, y + 206, 13, w); p.line([(x + 148, y + 190), (x + 140, y + 156)], 16, w); p.line([(x + 140, y + 158), (x + 116, y + 128)], 10, w); p.line([(x + 142, y + 158), (x + 160, y + 146), (x + 158, y + 124)], 10, w); p.line([(x + 150, y + 188), (x + 170, y + 172)], 8, w)
    x, y, X, Y = S['metro']; p.rect(x, y, X, Y, (.93, .93, .93)); red = (.80, .05, .10); p.poly([(x + 30, y + 40), (x + 66, y + 40), (x + 94, y + 150), (x + 128, y + 78), (x + 162, y + 150), (x + 190, y + 40), (x + 226, y + 40), (x + 176, y + 214), (x + 128, y + 122), (x + 80, y + 214)], red)
    x, y, X, Y = S['exit']; p.rect(x, y, X, Y, (.02, .42, .22)); p.text('ÇIXIŞ', x + 40, y + 40, 62, w, 'left', 250, fat=1.); p.line([(X - 170, y + 62), (X - 50, y + 62)], 14, w); p.poly([(X - 76, y + 28), (X - 28, y + 62), (X - 76, y + 96)], w)
    x, y, X, Y = S['board']; p.rect(x, y, X, Y, (.62, .80, .90)); p.rect(x, Y - 96, X, Y, (.96, .76, .10)); p.text('ŞƏHƏRƏ ÇIXIŞ', x + 24, Y - 70, 46, (.12, .12, .14), 'left', 440, fat=1.)
    for i, t in enumerate(('Bazar meydanı', 'Çinar bağı', 'Avtobus dayanacağı', '3 saylı poliklinika', 'Kitab evi', 'Dəniz küçəsi')): p.disc(x + 40, Y - 136 - 46*i, 13, (.05, .25, .55)); p.text(t, x + 68, Y - 146 - 46*i, 27, (.08, .16, .28), 'left', 400)
    x, y, X, Y = S['poster1']; p.fade(x, y, X, Y, (.95, .55, .12), (.98, .85, .40)); p.disc(x + 126, y + 214, 84, (.86, .20, .14)); p.disc(x + 126, y + 214, 60, (.98, .93, .82)); p.disc(x + 126, y + 214, 44, (.72, .34, .12)); p.text('NAR ÇAYXANASI', x + 127, y + 330, 32, (.35, .08, .06), 'middle', 230, fat=1.); p.text('isti çay, təzə kökə', x + 127, y + 60, 24, (.35, .08, .06), 'middle', 230)
    x, y, X, Y = S['poster2']; p.fade(x, y, X, Y, (.05, .15, .40), (.15, .50, .80)); p.rect(x + 74, y + 100, x + 182, y + 300, (.08, .08, .10)); p.fade(x + 82, y + 116, x + 174, y + 290, (.95, .45, .60), (.55, .85, .95)); p.text('ULAQ MOBİL', x + 128, y + 336, 36, w, 'middle', 230, fat=1.); p.text('ayda 9 manat', x + 128, y + 48, 26, (.98, .86, .30), 'middle', 230)
    shelf(p, 'shelf1', r, 0); shelf(p, 'shelf2', r, 2)
    for n, t, a, b in (('sign1', 'ÇİNAR MARKET', (.05, .45, .22), w), ('sign2', 'LALƏ GÜL EVİ', (.70, .08, .30), w), ('sign3', 'TELEFON TƏMİRİ', (.06, .25, .62), (.98, .90, .25)), ('sign4', 'DƏRMAN  +  SAĞLAM GÜN', (.93, .95, .93), (.05, .50, .25)), ('passage', 'YERALTI PİYADA KEÇİDİ', (.20, .20, .21), (.93, .90, .80))):
        x, y, X, Y = S[n]; p.rect(x, y, X, Y, a); p.text(t, (x + X)/2, y + 34, 66, b, 'middle', X - x - 90, fat=1.)
    x, y, X, Y = S['papers']; p.rect(x, y, X, Y, (.30, .22, .15))
    for i in range(7):
        for k in range(4): a, b = x + 8 + i*70, y + 8 + k*92; c = r.uniform(.2, 1., 3); p.rect(a, b, a + 64, b + 84, c); p.rect(a + 5, b + 62, a + 58, b + 78, w if k % 2 else (.8, .1, .1)); p.disc(a + 32, b + 34, 19, r.uniform(.2, 1., 3)); p.rect(a + 6, b + 6, a + 44, b + 10, (.1, .1, .1))
    x, y, X, Y = S['flowers']; p.rect(x, y, X, Y, (.07, .16, .08))
    for i in range(420): a, b = r.uniform(x + 16, X - 16), r.uniform(y + 16, Y - 16); q = r.uniform(5, 15); c = ((.86, .08, .14), (.96, .70, .78), (.98, .86, .25), (.95, .95, .92), (.62, .20, .60), (.16, .42, .16))[int(r.integers(6))]; p.disc(a, b, q, c); p.disc(a + 1, b + 1, q*.45, tuple(v*.7 for v in c))
    x, y, X, Y = S['push']; p.rect(x, y, X, Y, (.92, .92, .92)); p.text('Giriş   Entrance', (x + X)/2, y + 18, 26, (.2, .2, .22), 'middle', 240)
    return p.done()
