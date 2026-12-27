"""Everything printed or lit in the train, drawn here: the lines over the doors, the map, stickers, displays, the lamps of the nose. Two pictures, `sheet` and `screens`; AT says where each thing lies in them (0 to 1)."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, '..', 'kit')]
import math
import numpy as np
from printed import Page

RED = ['İçərişəhər', 'Sahil', '28 May', 'Gənclik', 'Nəriman Nərimanov', 'Ulduz', 'Koroğlu', 'Qara Qarayev', 'Neftçilər', 'Xalqlar Dostluğu', 'Əhmədli', 'Həzi Aslanov']
GREEN = ['Dərnəgül', 'Azadlıq prospekti', 'Nəsimi', 'Memar Əcəmi', '20 Yanvar', 'İnşaatçılar', 'Elmlər Akademiyası', 'Nizami']
R, G, V, INK = (.80, .10, .12), (.05, .50, .24), (.45, .25, .60), (.12, .12, .14)

AT = {k: (x0/2048, y0/2048, x1/2048, y1/2048) for k, (x0, y0, x1, y1) in {'lines': (0, 1872, 2048, 2048), 'map': (0, 720, 640, 1740), 'rules': (650, 720, 1290, 1740), 'nolean': (1300, 1480, 1480, 1740), 'emergency': (1490, 1600, 1750, 1740), 'intercom': (1300, 1100, 1420, 1470), 'warn': (1430, 1340, 1560, 1470), 'seats': (1570, 1400, 1850, 1470), 'usb': (1430, 1000, 1550, 1330), 'plate': (1570, 1250, 1850, 1390), 'chair': (1570, 1000, 1810, 1240), 'speaker': (1860, 1240, 2040, 1420), 'dial': (1850, 1000, 2040, 1190), 'meter': (1850, 700, 1990, 980), 'desk': (0, 200, 900, 700), 'cabinet': (920, 20, 1440, 700), 'exit': (1520, 860, 1800, 990)}.items()}
LIT = {'white': (.02, .02, .12, .30), 'spot': (.14, .02, .24, .12), 'front': (.02, .74, .62, .86), 'logo': (.02, .32, .26, .54), 'route': (.28, .32, .48, .44), 'next': (.02, .88, .72, .98), 'tv': (.52, .42, .98, .72), 'glow': (.30, .04, .33, .28), 'blue': (.35, .04, .38, .28), 'red': (.40, .02, .50, .30), 'instruments': (.52, .04, .98, .38), 'cctv': (.28, .46, .50, .72)}


def zigzag(p, x, y, w, c=((.95, .75, .10), (.20, .35, .75), (.85, .12, .16), (.10, .60, .30)), grey=None):
    """The M of the metro as four slanting bands."""
    h = w*.52; k = w/4.4
    for i, q in enumerate(c): a, b = (0, 1) if i % 2 == 0 else (1, 0); x0 = x + i*k; p.poly([(x0, y + a*h), (x0 + k*1.05, y + a*h), (x0 + k*2.0 - k*.0, y + b*h), (x0 + k*.95, y + b*h)], grey or q)


def lines(p, x, y, w, h):
    """The strip over a door: the green and the red line with their stops."""
    p.rect(x, y, x + w, y + h, (.90, .90, .885)); X = lambda t: x + 40 + t*(w - 80); a, b, mid = y + h*.60, y + h*.30, .40
    for i, n in enumerate(GREEN): q = X(.0 + i*.048); p.disc(q, a, 7, G); p.text(n, q, a + 14 + (i % 2)*18, 14, INK, widest=88)
    p.line([(X(0), a), (X(.345), a), (X(mid), (a + b)/2)], 8, G); p.line([(X(.28), b), (X(.345), b), (X(mid), (a + b)/2), (X(.445), b), (X(1), b)], 8, R); p.disc(X(mid), (a + b)/2, 13, INK); p.disc(X(mid), (a + b)/2, 7, (1, 1, 1)); p.text('28 May', X(mid), (a + b)/2 - 34, 15, INK)
    for i, n in enumerate(RED[:2]): q = X(.28 + i*.055); p.disc(q, b, 7, R); p.text(n, q, b - 26, 13, INK, widest=88)
    for i, n in enumerate(RED[3:]): q = X(.475 + i*.0635); p.disc(q, b, 7, R); p.text(n, q, b - 26 if i % 2 or i == 2 else b + 14, 13, INK, widest=112)
    p.line([(X(.60), b), (X(.60), b + 38)], 6, R); p.disc(X(.60), b + 38, 6, R); p.text('Bakmil', X(.60), b + 50, 12, INK); zigzag(p, x + 26, y + 22, 46); p.text('metro', x + 48, y + 8, 12, INK)


def city(p, x, y, w, h, words=True):
    """The map as a drawing: the bay, three lines, their stops."""
    sea, land = (.70, .85, .95), (.975, .98, .975); p.rect(x, y, x + w, y + h, land); P = lambda u, v: (x + u*w, y + v*h)
    p.poly([P(.18, 0), P(.24, .15), P(.34, .26), P(.50, .24), P(.66, .23), P(.80, .13), P(.90, 0)], sea); p.poly([P(.36, 1), P(.38, .90), P(.50, .86), P(.60, .91), P(.61, 1)], sea); p.poly([P(.84, .98), P(.86, .86), P(.93, .80), P(.95, .90)], sea)
    red = [P(.20, .22), P(.29, .32), P(.40, .45), P(.46, .53), P(.51, .60), P(.56, .67), P(.61, .74), P(.68, .80), P(.74, .73), P(.80, .66), P(.86, .59), P(.92, .52)]; grn = [P(.44, .80), P(.32, .80), P(.20, .78), P(.13, .70), P(.13, .60), P(.13, .50), P(.18, .43), P(.29, .43)]; vio = [P(.02, .74), P(.07, .72), P(.13, .70), P(.20, .66)]
    for q, c in ((vio, V), (grn + [red[2]], G), (red, R)): p.line(q, max(4, w*.012), c)
    p.line([red[2], P(.52, .40)], max(4, w*.012), G)
    for q in red + grn + vio + [P(.52, .40)]: p.disc(*q, max(3, w*.010), (1, 1, 1)); p.ring(*q, max(3, w*.010), max(2, w*.004), INK)
    if words:
        for i, (q, n) in enumerate(zip(red, RED)): p.text(n, q[0] + w*(.02 if i < 10 else -.015), q[1] - h*.022, w*.024, INK, 'left' if i < 10 else 'right')
        for i, (q, n) in enumerate(zip(grn, GREEN)): p.text(n, q[0] + w*(0 if i < 2 else .018), q[1] + h*(-.045 if i in (1, 6) else .022), w*.022, INK, 'left')
        p.text('Xətai', x + w*.535, y + h*.385, w*.022, INK, 'left'); p.text('Xocəsən', x + w*.01, y + h*.765, w*.020, INK, 'left'); p.text('8 Noyabr', x + w*.222, y + h*.660, w*.020, INK, 'left')


def sheet():
    p = Page(2048, 2048, (.93, .93, .92)); r = np.random.default_rng(7); A = {k: [v*2048 for v in q] for k, q in AT.items()}; lines(p, 0, 1872, 2048, 176)
    x, y, X, Y = A['map']; p.rect(x, y, X, Y, (.955, .96, .965)); zigzag(p, x + 34, Y - 84, 70); p.text('Bakı metropoliteni xətlərinin sxemi', x + 125, Y - 62, 25, INK, 'left'); p.text('Baku metro map', x + 125, Y - 92, 18, (.4, .4, .42), 'left'); city(p, x + 26, y + 300, 588, 600)
    for i, (c, n) in enumerate(((R, 'Qırmızı xətt'), (G, 'Yaşıl xətt'), (V, 'Bənövşəyi xətt'))): p.rect(x + 40, y + 252 - i*32, x + 84, y + 262 - i*32, c); p.text(n, x + 96, y + 249 - i*32, 17, INK, 'left')
    for j in range(2):
        for i in range(6): p.rect(x + 320, y + 256 - i*17 - j*120, x + 320 + r.uniform(170, 280), y + 261 - i*17 - j*120, (.52, .53, .55))
    x, y, X, Y = A['rules']; p.rect(x, y, X, Y, (.955, .96, .965)); zigzag(p, x + 34, Y - 84, 70); p.text('Metropolitendən istifadə qaydaları', x + 125, Y - 62, 25, INK, 'left')
    for c in range(2):
        for i in range(38):
            if i % 9 == 8: continue
            p.rect(x + 36 + c*300, Y - 130 - i*14, x + 36 + c*300 + (270 if i % 9 != 7 else r.uniform(80, 200)), Y - 125 - i*14, (.42, .43, .45))
    for i in range(6): u, v = x + 60 + (i % 3)*190, y + 210 - (i//3)*160; p.rect(u, v, u + 140, v + 110, (.78, .86, .92)); p.disc(u + 70, v + 74, 13, (.25, .35, .5)); p.rect(u + 56, v + 18, u + 84, v + 58, (.25, .35, .5))
    x, y, X, Y = A['nolean']; p.rect(x, y, X, Y, (.62, .12, .14)); p.rect(x + 8, y + 8, X - 8, Y - 8, (.10, .11, .12)); w = (.93, .93, .93); m = (x + X)/2; p.disc(m, Y - 55, 17, w); p.rect(m - 17, y + 110, m + 17, Y - 78, w); p.line([(m - 8, y + 112), (m - 16, y + 32)], 14, w); p.line([(m + 8, y + 112), (m + 22, y + 34)], 14, w); p.line([(m + 12, Y - 85), (m + 34, Y - 140)], 10, w); p.line([(x + 14, Y - 14), (X - 14, y + 14)], 11, (.80, .12, .14))
    x, y, X, Y = A['emergency']; p.rect(x, y, X, Y, (.75, .10, .10)); p.rect(x + 7, y + 7, X - 7, Y - 7, (.96, .95, .94))
    for i, t in enumerate(('QƏZA VAXTI', 'QAPILARIN', 'AÇILMASI')): p.text(t, (x + X)/2, Y - 48 - i*38, 32, (.72, .10, .10), widest=230, fat=.8)
    x, y, X, Y = A['intercom']; p.rect(x, y, X, Y, (.86, .86, .85)); p.rect(x + 26, Y - 95, X - 26, Y - 30, (.07, .07, .08)); p.rect(x + 20, Y - 150, X - 20, Y - 120, (.96, .96, .96)); p.text('MAŞİNİSTLƏ', (x + X)/2, Y - 141, 13, INK, widest=74)
    for i in range(7):
        for j in range(7):
            if (i - 3)**2 + (j - 3)**2 < 11: p.disc(x + 36 + i*8, Y - 230 + j*8, 2.6, (.25, .25, .27))
    p.disc(x + 36, y + 50, 11, (.15, .6, .3)); p.disc(X - 36, y + 50, 11, (.75, .15, .15))
    x, y, X, Y = A['warn']; p.rect(x, y, X, Y, (.93, .60, .06)); p.poly([(x + 14, y + 18), (X - 14, y + 18), ((x + X)/2, Y - 12)], (.05, .05, .05)); p.poly([(x + 28, y + 26), (X - 28, y + 26), ((x + X)/2, Y - 30)], (.95, .66, .08)); m = (x + X)/2; p.poly([(m + 6, Y - 44), (m - 12, y + 58), (m, y + 58), (m - 7, y + 32), (m + 13, y + 68), (m + 1, y + 68)], (.05, .05, .05))
    x, y, X, Y = A['seats']; p.rect(x, y, X, Y, (.10, .11, .12))
    for i in range(4): u = x + 6 + i*69; p.rect(u, y + 5, u + 60, Y - 5, (.9, .9, .9)); p.rect(u + 4, y + 9, u + 56, Y - 9, (.12, .13, .14)); p.disc(u + 26, Y - 20, 6, (.9, .9, .9)); p.line([(u + 24, Y - 28), (u + 24, y + 30), (u + 42, y + 30), (u + 42, y + 15)], 7, (.9, .9, .9))
    x, y, X, Y = A['usb']; p.rect(x, y, X, Y, (.80, .81, .83))
    for i in range(4): v = Y - 110 - i*58; p.rect(x + 34, v, X - 34, v + 40, (.10, .22, .75)); p.rect(x + 39, v + 5, X - 39, v + 35, (.92, .94, 1.)); p.rect(x + 50, v + 14, X - 50, v + 26, (.1, .1, .12))
    p.rect(x + 44, Y - 58, X - 44, Y - 14, (.96, .96, .96)); p.rect(x + 55, Y - 52, X - 55, Y - 32, (.1, .1, .1)); p.rect(x + 51, Y - 34, X - 51, Y - 20, (.1, .1, .1))
    x, y, X, Y = A['plate']; p.rect(x, y, X, Y, (.72, .73, .74)); p.text('BAKI METROPOLİTENİ', (x + X)/2, y + 84, 22, INK, widest=250); p.text('0482', (x + X)/2, y + 24, 44, INK)
    x, y, X, Y = A['chair']; p.rect(x, y, X, Y, (.03, .08, .42)); c = (.93, .80, .22); m = (x + X)/2; p.ring(m - 14, y + 88, 52, 13, c); p.rect(m - 40, y + 118, m + 70, y + 170, (.03, .08, .42)); p.disc(m - 22, Y - 34, 14, c); p.line([(m - 20, Y - 52), (m - 14, y + 108), (m + 34, y + 108), (m + 58, y + 44), (m + 80, y + 52)], 14, c); p.line([(m - 17, y + 142), (m + 26, y + 142)], 11, c)
    x, y, X, Y = A['speaker']; p.rect(x, y, X, Y, (.90, .90, .885))
    for i in range(13):
        for j in range(13):
            if (i - 6)**2 + (j - 6)**2 < 40: p.disc(x + 18 + i*12, y + 18 + j*12, 3.6, (.22, .22, .23))
    x, y, X, Y = A['desk']; p.rect(x, y, X, Y, (.10, .105, .11)); col = [(.90, .90, .87), (.80, .10, .08), (.10, .55, .25), (.92, .75, .12), (.93, .93, .90)]
    for u0, u1 in ((20, 210), (230, 640), (660, 880)): p.rect(x + u0, y + 20, x + u1, Y - 20, (.60, .61, .62)); p.rect(x + u0 + 4, y + 24, x + u1 - 4, Y - 24, (.10, .105, .11))
    for i in range(7):
        for j in range(4): u, v = x + 262 + i*58, y + 90 + j*105; p.ring(u, v, 17, 3, (.62, .62, .62)); p.rect(u - 20, v + 28, u + 20, v + 33, (.75, .75, .75))
    for i in range(3):
        for j in range(4): u, v = x + 706 + i*64, y + 90 + j*105; p.ring(u, v, 22, 3, (.75, .75, .74)); p.rect(u - 20, v + 32, u + 20, v + 37, (.75, .75, .75))
    x, y, X, Y = A['cabinet']; w = X - x; page, p = p, Down(p, y, Y); p.rect(x, y, X, Y, (.075, .08, .085)); p.rect(x + 20, y + 24, x + 190, y + 150, (.02, .03, .03)); p.rect(x + 210, y + 24, X - 20, y + 150, (.13, .135, .14))
    for i in range(6): p.disc(x + 245 + i*48, y + 60, 15, [(.85, .70, .20), (.25, .45, .85), (.85, .85, .82), (.20, .70, .35), (.90, .45, .12), (.20, .60, .70)][i]); p.rect(x + 230 + i*48, y + 100, x + 260 + i*48, y + 128, (.10, .32, .16) if i > 2 else (.55, .55, .53))
    for i in range(9): u = x + 42 + i*54; p.disc(u, y + 205, 19, (.30, .31, .32)); p.disc(u, y + 205, 14, (.02, .02, .02)); p.rect(u - 3, y + 190, u + 3, y + 206, (.85, .85, .85)); p.rect(u - 18, y + 232, u + 18, y + 238, (.7, .7, .7))
    for j in range(3):
        v = y + 262 + j*138; p.rect(x + 16, v, X - 16, v + 122, (.13, .135, .14)); p.rect(x + 26, v + 62, X - 26, v + 112, (.80, .80, .77))
        for i in range(18): u = x + 34 + i*25; p.rect(u, v + 70, u + 19, v + 104, (.93, .93, .91)); p.rect(u + 5, v + 80, u + 14, v + 96, (.12, .12, .13) if (i*7 + j*3) % 11 else (.75, .15, .10)); p.line([(u + 9, v + 54), (u + 9, v + 14 + (i*5 + j) % 4*5)], 3, (.72, .72, .72))
    x, y, X, Y = A['dial']; p = Down(page, y, Y); cx, cy = (x + X)/2, (y + Y)/2; p.rect(x, y, X, Y, (.93, .93, .91))
    for i in range(31): a = math.radians(225 - i*9); k = 62 if i % 5 == 0 else 70; p.line([(cx + k*math.cos(a), cy - k*math.sin(a)), (cx + 80*math.cos(a), cy - 80*math.sin(a))], 4 if i % 5 == 0 else 2, (.08, .08, .08))
    p.line([(cx - 14, cy + 20), (cx + 38, cy - 52)], 5, (.75, .10, .08)); p.disc(cx, cy, 9, (.1, .1, .1)); p.text('MPa', cx, cy + 34, 18, (.1, .1, .1))
    x, y, X, Y = A['meter']; p = Down(page, y, Y); p.rect(x, y, X, Y, (.05, .05, .055))
    for v in (y + 14, y + 146): p.rect(x + 12, v, X - 12, v + 120, (.92, .92, .90)); [p.line([(x + 70 + 44*math.cos(a), v + 84 - 44*math.sin(a)), (x + 70 + 53*math.cos(a), v + 84 - 53*math.sin(a))], 3, (.1, .1, .1)) for a in np.linspace(.5, 2.64, 9)]; p.line([(x + 70, v + 84), (x + 40, v + 50)], 3, (.1, .1, .1)); p.text('V' if v < y + 99 else 'A', x + 70, v + 92, 18, (.1, .1, .1))
    p = page; x, y, X, Y = A['exit']; p.rect(x, y, X, Y, (.05, .45, .25)); p.text('ÇIXIŞ', (x + X)/2, y + 44, 56, (1, 1, 1), widest=240)
    return p.done()


class Down:
    """A page's box with y counted downwards from its upper edge (the page itself counts upwards)."""
    def __init__(s, p, y0, y1): s.p = p; s.h = y0 + y1
    def rect(s, x0, y0, x1, y1, c): s.p.rect(x0, s.h - y1, x1, s.h - y0, c)
    def disc(s, x, y, *a): s.p.disc(x, s.h - y, *a)
    def ring(s, x, y, *a): s.p.ring(x, s.h - y, *a)
    def line(s, P, *a): s.p.line([(x, s.h - y) for x, y in P], *a)
    def text(s, w, x, y, size, c): s.p.text(w, x, s.h - y - size, size, c)


def dots(p, words, x, y, w, h, c, back=(.012, .012, .014), step=8, size=None):
    """Words in lamps: letters drawn first, then broken into dots."""
    q = Page(int(w), int(h), (0, 0, 0), 1); q.text(words, w/2, h*.24, size or h*.74, (1, 1, 1), widest=w*.93, fat=1.2, font='Inter.woff2'); a = q.done()[..., 0]; p.rect(x, y, x + w, y + h, back)
    for i in range(int(w)//step):
        for j in range(int(h)//step):
            b = a[j*step:(j + 1)*step, i*step:(i + 1)*step].mean(); p.disc(x + (i + .5)*step, y + (j + .5)*step, step*.40, c if b > .42 else tuple(.03*np.array(c) + .012))


def screens():
    n = 1024; p = Page(n, n, (.01, .01, .012)); A = {k: [v*n for v in q] for k, q in LIT.items()}; box = lambda k: (A[k][0], A[k][1], A[k][2] - A[k][0], A[k][3] - A[k][1]); m = 8
    for k, c in (('white', (1., 1., 1.)), ('glow', (1., .42, .12)), ('blue', (.35, .5, 1.)), ('red', (1., .05, .03))): x, y, w, h = box(k); p.rect(x - m, y - m, x + w + m, y + h + m, c)
    x, y, w, h = box('white'); 
    for i in range(1, 9): p.rect(x - m, y + h*i/9 - 2, x + w + m, y + h*i/9 + 2, (.93, .94, .95))
    x, y, w, h = box('spot'); p.rect(x - m, y - m, x + w + m, y + h + m, (.45, .46, .48)); p.disc(x + w/2, y + h/2, w*.44, (.80, .82, .84)); p.disc(x + w/2, y + h/2, w*.26, (1, 1, 1))
    dots(p, 'İÇƏRİŞƏHƏR', *box('front'), (1., .62, .12), (.05, .055, .06), 6); dots(p, '31', *box('route'), (1., .62, .12), (.05, .05, .05), 8, 118); dots(p, 'Növbəti: Nizami', *box('next'), (.15, 1., .30), (.012, .015, .014), 5)
    x, y, w, h = box('logo'); p.rect(x, y, x + w, y + h, (.05, .055, .06)); zigzag(p, x + w*.13, y + h*.33, w*.78)
    x, y, w, h = box('tv'); p.rect(x, y, x + w, y + h, (.02, .02, .02)); city(p, x + 14, y + 14, w - 28, h - 28, False); p.text('Növbəti stansiya: Nizami', x + w/2, y + h - 48, 24, INK); p.rect(x, y, x + w, y + h, (.02, .03, .05), .45)
    x, y, w, h = box('instruments'); page, p = p, Down(p, y, y + h); p.rect(x, y, x + w, y + h, (.03, .035, .04)); q = [(.90, .42, .08), (.12, .62, .22), (.85, .85, .80), (.80, .10, .06), (.88, .70, .10), (.12, .25, .75), (.10, .11, .12), (.10, .11, .12)]
    p.rect(x + 10, y + 10, x + w - 10, y + h*.50, (.10, .13, .16)); cx, cy = x + w*.79, y + h*.40
    for i in range(25): a = math.radians(200 - i*9.2); p.line([(cx + h*.17*math.cos(a), cy - h*.17*math.sin(a)), (cx + h*.24*math.cos(a), cy - h*.24*math.sin(a))], 5, (.75, .80, .85) if i < 20 else (.85, .25, .15))
    p.text('0', cx, cy - h*.10, 56, (.95, .97, 1.))
    for j in range(3):
        for i in range(5): p.rect(x + 24 + i*52, y + 26 + j*38, x + 68 + i*52, y + 52 + j*38, (.62, .68, .74) if j == 0 else [(.16, .22, .28), (.10, .45, .75), (.80, .72, .35), (.35, .65, .40)][(i*3 + j) % 4])
    for j in range(4):
        for i in range(12): u, v = x + 14 + i*(w - 28)/12, y + h*.55 + j*h*.108; p.rect(u + 3, v, u + (w - 28)/12 - 4, v + h*.080, q[(i*i*3 + i*j + j*5 + i//3) % 8])
    x, y, w, h = box('cctv'); p = Down(page, y, y + h); p.rect(x, y, x + w, y + h, (.10, .22, .10)); p.rect(x, y, x + w, y + h*.62, (.14, .30, .13)); p.text('81-765.B', x + w*.5, y + 22, 20, (.75, .80, .20)); p.rect(x + w*.44, y + h*.68, x + w*.56, y + h*.93, (.80, .84, .80)); zigzag(page, x + w*.70, y + h*.12, w*.22)
    for j in range(4): p.rect(x + w*.46, y + h*(.71 + j*.055), x + w*.54, y + h*(.74 + j*.055), (.20, .30, .22))
    return page.done()
