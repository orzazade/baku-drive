"""The pictures of İçərişəhər: split stone, punched bronze sheets, and one sheet with everything printed. The eight views of old Baku are drawn here, after no photo; they stand where the station has photos on tiles."""
import numpy as np
from math import cos, sin, tau, pi
import core, steel
from pictures import band, orm, normal
from draw import Canvas, hexa
from posters import arrow, mix

ARTIST = 1
N = 2048
PW, PH = 500, 384                       # one view, in pixels
AT = {**{f'old{i}': (4 + (i % 4)*510, 1270 + (i//4)*392, 4 + (i % 4)*510 + PW, 1270 + (i//4)*392 + PH) for i in range(8)}, 'screen': (0, 780, 800, 1260), 'sos': (810, 900, 1010, 1260), 'info': (1020, 1000, 1220, 1260), 'exit': (1230, 960, 2040, 1260), 'carpet': (0, 0, 768, 768), 'beam': (780, 640, 2040, 760), 'guard': (780, 540, 1180, 630), 'reader': (1190, 520, 1290, 630), 'rules': (1300, 340, 1500, 630), 'plans': (780, 120, 1290, 510), 'emblem': (1510, 260, 2040, 630), 'white': (1950, 200, 1970, 220), 'seal': (1300, 120, 1500, 320), 'line': (810, 790, 2040, 850)}
uv = lambda k: tuple(q/N for q in AT[k])
RED, GREEN, BLUE = 'c21f33', '147a56', '1f56a6'


def board(k, ground, rough=.45): a = AT[k]; return Canvas(a[2] - a[0], a[3] - a[1], ground, rough)


def split():
    """Face of split stone, nearly white, 1 m: hollows and edges as the chisel leaves them. The corner colours make it sand, or grey-green slate."""
    n = 1024; a, b, c, d = band(n, 3, 26, 1, 1, 2.2), band(n, 14, 90, 2, 1, 1.6), band(n, 90, 420, 3), band(n, 1, 7, 4); edge = np.abs(a*.7 + .5*b); g = .80 + .05*d + .05*np.clip(a, -2, 2) + .035*b + .035*c - .05*np.exp(-(edge/.12)**2); w = np.clip(.5 + .3*d + .2*b, 0, 1)[..., None]
    return np.clip(g[..., None]*(hexa('fffdf8')*(1 - w) + hexa('f6ead6')*w), 0, 1), orm(np.clip(.9 + .06*a, .5, 1), np.clip(.80 + .04*c, 0, 1), 0.), normal(1.1*a + .9*b + .35*c, 1.6)


def bronze():
    """Bronze sheet punched with rows of small round holes in broad bands, 1 m; between the bands it is smooth."""
    n = 1024; k = 36; y, x = np.mgrid[0:n, 0:n]/n*k; row = np.floor(y*2/np.sqrt(3)*np.sqrt(3)/2).astype(int); u = (x + .5*(row % 2)) % 1 - .5; v = y % 1 - .5; hole = np.clip((.30 - np.hypot(u, v))/.10, 0, 1); cloud, warm, brush = band(n, 1, 5, 11), band(n, 1, 4, 12), band(n, 30, 420, 13, 1, .06)
    zone = np.clip(np.sin(np.arange(n)/n*tau*2 + .4)*4 + 1.2, 0, 1)[:, None]; hole = hole*zone; g = (.90 + .015*cloud + .012*brush)[..., None]*(hexa('f4ead9')*(1 - np.clip(.5 + .13*warm, 0, 1)[..., None]) + hexa('ead4b2')*np.clip(.5 + .13*warm, 0, 1)[..., None])
    return np.clip(g*(1 - .80*hole[..., None]), 0, 1), orm(1 - .5*hole, np.clip(.30 + .02*cloud + .4*hole, .1, 1), .72*(1 - hole)), normal(-.8*hole, .7)


# ---- old Baku on tiles
def ground(seed, sky=(.86, .62), at=.42):
    c = Canvas(PW, PH, 'ffffff', .22); h, w = PH, PW; y = np.linspace(0, 1, h)[:, None]; g = np.where(y > at, sky[1] + (sky[0] - sky[1])*(1 - (y - at)/(1 - at))*.9, .60); c.c[:] = np.repeat(g, w, 1)[..., None]*np.ones(3); return c


G = lambda v: '%02x%02x%02x' % ((int(max(0, min(1, v))*255),)*3)


def houses(c, r, y0, x0, x1, low, high, dark=.45):
    """A street front of flat-roofed houses with rows of windows."""
    x = x0
    while x < x1:
        w = r.uniform(38, 84); h = r.uniform(low, high); t = dark + r.uniform(-.10, .16); c.rect(x, y0, x + w - 2, y0 + h, G(t)); c.rect(x - 2, y0 + h - 6, x + w, y0 + h, G(t + .16)); n = max(2, int(w//18))
        for j in range(int(h//34)):
            for i in range(n): u = x + (i + .5)*w/n; c.rect(u - 3.5, y0 + 10 + j*32, u + 3.5, y0 + 26 + j*32, G(t - .26)); c.rect(u - 5, y0 + 26 + j*32, u + 5, y0 + 28 + j*32, G(t + .14))
        x += w


def wall(c, x0, x1, y0, h, t=.38, step=15):
    """Fortress wall with its round-topped battlements."""
    c.poly([(x0, y0), (x1, y0), (x1, y0 + h), (x0, y0 + h)], G(t)); [(c.rect(x + 2, y0 + h - 1, x + step - 4, y0 + h + 9, G(t)), c.ball(x + step/2 - 1, y0 + h + 9, (step - 6)/2, G(t))) for x in np.arange(x0, x1 - 4, step)]; [c.line([(x0, y), (x1, y)], 1, G(t - .10)) for y in np.arange(y0 + 9, y0 + h - 4, 10)]


def tower(c, x, y0, w, h, t=.34): wall(c, x - w/2, x + w/2, y0, h, t, 13); c.rect(x - w/2 - 3, y0 + h - 14, x + w/2 + 3, y0 + h, G(t + .06)); c.rect(x + w*.18, y0, x + w/2, y0 + h - 14, G(t - .08))


def camel(c, x, y, s, t=.12):
    P = lambda q: [(x + s*a, y + s*b) for a, b in q]; c.ball(x, y + s*.95, s*.52, G(t), s*.26); c.ball(x + s*.02, y + s*1.22, s*.20, G(t), s*.20); c.line(P([(.42, 1.0), (.66, .92), (.80, 1.25), (.86, 1.48)]), s*.13, G(t)); c.line(P([(.84, 1.48), (1.08, 1.40)]), s*.12, G(t)); [c.line(P([(a, .85), (a + b, 0)]), s*.085, G(t)) for a, b in ((-.40, -.05), (-.28, .06), (.26, -.05), (.38, .06))]; c.rect(x - s*.36, y + s*.98, x + s*.30, y + s*1.18, G(t + .28)); c.line(P([(-.50, 1.0), (-.60, .6)]), s*.05, G(t))


def person(c, x, y, s, t=.10): c.poly([(x - s*.16, y), (x + s*.16, y), (x + s*.11, y + s*.72), (x - s*.11, y + s*.72)], G(t)); c.ball(x, y + s*.84, s*.10, G(t + .1)); c.rect(x - s*.09, y + s*.89, x + s*.09, y + s*1.0, G(t))


def dome(c, x, y, r, t): c.rect(x - r, y, x + r, y + r*.5, G(t)); c.ball(x, y + r*.5, r, G(t + .05), r*.95); c.rect(x + r*.35, y, x + r, y + r*.5, G(t - .10)); c.line([(x, y + r*1.4), (x, y + r*1.75)], 2, G(t))


def view(k):
    r = np.random.default_rng(700 + k)
    if k == 0:          # the round tower at the sea
        c = ground(k, at=.36); c.rect(0, 0, PW, 140, G(.52)); [c.line([(r.uniform(0, 380), y), (r.uniform(400, PW), y)], 1.3, G(.62)) for y in np.arange(66, 138, 7)]; houses(c, r, 96, 250, PW, 40, 92, .50); w = 74; c.rect(120, 84, 120 + 2*w, 320, G(.36)); c.rect(120 + 2*w, 84, 120 + 2*w + 40, 300, G(.28)); c.rect(120 + w*1.25, 84, 120 + 2*w, 320, G(.29)); [c.line([(120, y), (120 + 2*w, y)], 2.2, G(.25 if y > 190 else .31)) for y in np.arange(92, 318, 8)]; [c.rect(150 + (i % 2)*50, 120 + i*42, 159 + (i % 2)*50, 136 + i*42, G(.12)) for i in range(4)]; c.rect(0, 0, PW, 86, G(.66)); [person(c, x, 34 + r.uniform(-12, 14), 30) for x in (60, 84, 330, 352, 420)]
    elif k == 1:          # camels before the fortress wall
        c = ground(k, at=.40); wall(c, 0, 330, 120, 118, .40); tower(c, 350, 112, 128, 176); wall(c, 410, PW, 116, 140, .36); c.rect(0, 0, PW, 122, G(.70)); [c.line([(r.uniform(0, 300), y), (r.uniform(320, PW), y)], 1.2, G(.60)) for y in np.arange(8, 116, 9)]; [camel(c, x, y, s) for x, y, s in ((70, 62, 54), (162, 54, 60), (262, 46, 66), (372, 40, 70))]; [person(c, x, 30, 46) for x in (22, 318, 452)]
    elif k == 2:          # a street with the town house and its spire
        c = ground(k, at=.30); houses(c, r, 104, 0, 120, 60, 120, .52); x = 168; c.rect(130, 96, 460, 262, G(.42)); [(c.rect(150 + i*38, 118 + j*48, 166 + i*38, 148 + j*48, G(.16)), c.ball(158 + i*38, 148 + j*48, 8, G(.16)), c.rect(146 + i*38, 112 + j*48, 170 + i*38, 116 + j*48, G(.62))) for i in range(8) for j in range(3)]; c.rect(124, 258, 466, 268, G(.62)); c.rect(262, 96, 330, 300, G(.48)); c.poly([(262, 300), (330, 300), (318, 330), (274, 330)], G(.34)); c.rect(282, 330, 310, 348, G(.46)); c.poly([(280, 348), (312, 348), (296, 382)], G(.30)); c.rect(0, 0, PW, 98, G(.68)); c.poly([(0, 0), (210, 0), (330, 98), (180, 98)], G(.76)); [(c.line([(q, 60), (q, 150)], 4, G(.2)), [c.ball(q + r.uniform(-18, 18), 150 + r.uniform(-8, 40), r.uniform(9, 16), G(r.uniform(.14, .26))) for _ in range(16)]) for q in (44, 92, 480)]; [person(c, q, 40, 34) for q in (250, 274, 392)]
    elif k == 3:          # domes and a minaret over flat roofs
        c = ground(k, at=.34); c.rect(0, 0, PW, 150, G(.55)); houses(c, r, 60, 0, PW, 60, 130, .46); c.rect(320, 120, 352, 330, G(.40)); c.rect(340, 120, 352, 330, G(.32)); c.rect(312, 306, 360, 318, G(.52)); dome(c, 336, 322, 15, .40); [dome(c, x, 160 + r.uniform(0, 14), q, .52) for x, q in ((130, 44), (215, 34), (420, 36))]; houses(c, r, 0, 0, PW, 40, 96, .38)
    elif k == 4:          # derricks
        c = ground(k, at=.30); c.rect(0, 0, PW, 116, G(.44)); [c.line([(r.uniform(0, 200), y), (r.uniform(240, PW), y)], 2, G(r.uniform(.34, .54))) for y in np.arange(6, 112, 8)]
        for x, h, y in sorted(((r.uniform(10, 490), r.uniform(90, 210), r.uniform(50, 110)) for _ in range(17)), key=lambda q: -q[2]):
            t = .16 + (y - 50)/60*.26; w = h*.17; [c.line([(x + s*w, y), (x + s*w*.22, y + h)], 3, G(t)) for s in (-1, 1)]; [(c.line([(x - w*(1 - .78*a), y + h*a), (x + w*(1 - .78*(a + .16)), y + h*(a + .16))], 1.5, G(t)), c.line([(x + w*(1 - .78*a), y + h*a), (x - w*(1 - .78*(a + .16)), y + h*(a + .16))], 1.5, G(t))) for a in np.arange(0, .84, .16)]; c.rect(x - w*.3, y + h, x + w*.3, y + h + 7, G(t)); c.rect(x + w*.6, y, x + w*2.2, y + h*.16, G(t + .08))
    elif k == 5:          # the quay with sails
        c = ground(k, at=.44); c.rect(0, 0, PW, 170, G(.50)); [c.line([(r.uniform(0, 240), y), (r.uniform(250, PW), y)], 1.4, G(r.uniform(.56, .74))) for y in np.arange(64, 168, 6)]; houses(c, r, 168, 0, 260, 22, 48, .56)
        for x, y, q in ((310, 120, 1.), (420, 142, .7), (170, 104, 1.15)): c.poly([(x - 46*q, y), (x + 50*q, y), (x + 36*q, y - 16*q), (x - 34*q, y - 16*q)], G(.16)); c.line([(x, y), (x, y + 104*q)], 3, G(.2)); c.poly([(x + 3, y + 8), (x + 44*q, y + 12*q), (x + 3, y + 98*q)], G(.88)); c.poly([(x - 3, y + 8), (x - 32*q, y + 12*q), (x - 3, y + 80*q)], G(.80))
        c.poly([(0, 0), (PW, 0), (PW, 40), (0, 72)], G(.62)); [person(c, x, 26, 42) for x in (40, 66, 250, 404, 446)]
    elif k == 6:          # gate of the old town
        c = ground(k, at=.30); wall(c, 0, PW, 90, 176, .42, 17); tower(c, 62, 84, 108, 216); tower(c, 440, 84, 108, 216)
        for q, t in ((96, .54), (84, .10)): c.rect(250 - q*.62, 90, 250 + q*.62, 90 + q, G(t)); c.poly([(250 - q*.62, 90 + q), (250 + q*.62, 90 + q), (250 + q*.40, 90 + q*1.42), (250, 90 + q*1.72), (250 - q*.40, 90 + q*1.42)], G(t))
        c.rect(0, 0, PW, 92, G(.68)); c.poly([(150, 0), (390, 0), (292, 92), (212, 92)], G(.78)); [person(c, x, y, s) for x, y, s in ((230, 84, 34), (270, 78, 38), (330, 40, 52), (120, 46, 48))]; camel(c, 420, 30, 56)
    else:          # carriages on the boulevard
        c = ground(k, at=.32); houses(c, r, 108, 150, PW, 84, 156, .50); c.rect(0, 0, PW, 110, G(.70)); [(c.line([(q, 80), (q, 190)], 5, G(.2)), [c.ball(q + r.uniform(-30, 30), 190 + r.uniform(-10, 70), r.uniform(10, 20), G(r.uniform(.14, .28))) for _ in range(26)]) for q in (30, 104)]
        for x, q in ((250, 1.), (392, .8)): c.poly([(x - 30*q, 58), (x + 26*q, 58), (x + 30*q, 76), (x - 34*q, 80)], G(.12)); c.poly([(x - 34*q, 80), (x - 40*q, 104), (x - 12*q, 108), (x - 10*q, 80)], G(.16)); [(c.ball(x + a*q, 48, 15*q, G(.12)), c.ball(x + a*q, 48, 11*q, G(.66))) for a in (-22, 20)]; c.ball(x + 66*q, 72, 24*q, G(.14), 11*q); c.line([(x + 84*q, 76), (x + 98*q, 98)], 8*q, G(.14)); [c.line([(x + a*q, 70), (x + a*q, 34)], 4, G(.14)) for a in (48, 58, 78, 86)]
        [person(c, x, 28, 40) for x in (170, 192, 330, 470)]
    g = c.c[..., 0]; h, w = g.shape; grain, cloud = band(1024, 120, 480, 720 + k)[:h, :w], band(1024, 2, 9, 740 + k)[:h, :w]; mid = band(1024, 70, 260, 760 + k)[:h, :w]; far = np.pad(g, 48, mode='edge'); fy, fx = np.fft.fftfreq(far.shape[0]), np.fft.fftfreq(far.shape[1]); far = np.real(np.fft.ifft2(np.fft.fft2(far)*np.exp(-2*(pi*15)**2*(fy[:, None]**2 + fx[None]**2))))[48:-48, 48:-48]; v, u = np.linspace(-1, 1, h)[:, None], np.linspace(-1, 1, w)[None]; g = g + (.010 + .018*np.clip((.75 - g)/.4, 0, 1))*mid + .30*(g - far) - .09*(u*u + v*v)*.5          # walls and ground get a surface, light falls off to the corners, as in an old photo
    soft = (g + np.roll(g, 1, 0) + np.roll(g, 1, 1) + np.roll(g, (1, 1), (0, 1)))/4; g = np.clip(soft*1.04 + .022*grain + .025*cloud, .03, .97); yy, xx = np.arange(h)/h*6, np.arange(w)/w*8; g = np.clip((g - .5)*1.42 + .47, .03, .97); tone = r.normal(0, .022, (6, 8))[np.ix_(yy.astype(int), xx.astype(int))]; g = np.clip(g + tone, 0, 1)
    c.c = np.stack([g*.90 + .02, g*.97 + .012, g*1.0 + .03], 2); e = np.minimum(np.minimum(yy % 1, 1 - yy % 1)[:, None], np.minimum(xx % 1, 1 - xx % 1)[None]); c.c = np.clip(c.c*np.clip(.62 + e*28, 0, 1)[..., None], 0, 1); return c


def star(c, x, y, r, col, w):
    for a in (0, pi/4): c.line([(x + r*cos(a + i*pi/2), y + r*sin(a + i*pi/2)) for i in range(5)], w, col)


def carpet():
    """Under the roof over the doors: rows of eight-cornered stars between two borders, black and grey on white."""
    c = board('carpet', 'eef0ef', .4); n = c.w; ink, mid = '3c4144', '87908f'; b = 96
    for q, w, col in ((10, 10, mid), (b - 14, 8, ink), (b, 4, mid)): c.line([(q, q), (n - q, q), (n - q, n - q), (q, n - q), (q, q)], w, col)
    for i in range(16):          # hooks in the border
        t = 26 + (i + .5)*(n - 52)/16
        for x, y, a in ((t, 48, 0), (t, n - 48, pi), (48, t, -pi/2), (n - 48, t, pi/2)): R = lambda u, v: (x + u*cos(a) - v*sin(a), y + u*sin(a) + v*cos(a)); c.line([R(-15, -14), R(-15, 12), R(4, 12), R(4, -4), R(-5, -4)], 5, ink); c.poly([R(9, -14), R(18, -14), R(18, 12)], mid)
    m = 9; s = (n - 2*b - 16)/m
    for i in range(m):
        for j in range(m):
            x, y = b + 8 + (i + .5)*s, b + 8 + (j + .5)*s
            if 2 < i < 6 and 3 < j < 7: continue
            [c.poly([(x + q*cos(a + k*pi/2), y + q*sin(a + k*pi/2)) for k in range(4)], ink) for q, a in ((s*.40, 0), (s*.40, pi/4))]; c.ball(x, y, s*.20, 'eef0ef'); star(c, x, y, s*.15, ink, 3)
            if i < m - 1 and j < m - 1: u, v = x + s/2, y + s/2; c.poly([(u - 7, v), (u, v - 7), (u + 7, v), (u, v + 7)], ink); [c.line([(u + a*10, v + d*10), (u + a*16, v + d*16), (u + a*16, v + d*9)], 3, mid) for a in (-1, 1) for d in (-1, 1)]
    x0, x1, y0, y1 = b + 8 + 3*s, b + 8 + 6*s, b + 8 + 4*s, b + 8 + 7*s; c.rect(x0, y0, x1, y1, 'e6ecec'); wall(c, x0 + 14, x1 - 14, y0 + 16, 44, .62, 15); c.text('İçərişəhər', (x0 + x1)/2, y1 - 44, 24, '5e6a6c', True, .5); [c.poly([(x0 + 20 + 50*i, y0 + 80), (x0 + 60 + 50*i, y0 + 80), (x0 + 40 + 50*i, y0 + 112)], '9fb0b2') for i in range(3)]; return c


def sheet():
    s = Canvas(N, N, '8a8a88', .4); put = lambda k, c: s.paste(c, AT[k][0], AT[k][1]); [put(f'old{i}', view(i)) for i in range(8)]; put('carpet', carpet())
    c = board('screen', 'fbfbfb'); w, h = c.w, c.h; c.ball(36, h - 34, 22, BLUE); c.text('M', 36, h - 44, 22, 'ffffff', True, .5); c.text('02:17', 150, h - 44, 24, '333a48', True); c.text('İçərişəhər', w*.6, h - 44, 24, '333a48', True, .5); arrow(c, 170, h - 100, 18, pi, '333a48', 6); c.text('Buraxılış sayğacı', 210, h - 110, 24, '333a48', True); arrow(c, w - 150, h - 100, 18, 0, '333a48', 6); c.text('Get-in counter', w - 390, h - 110, 22, '8a90a0'); c.line([(80, 240), (420, 240), (500, 290), (620, 290), (700, 240)], 7, RED); [(c.ball(x, y, 10, RED), c.ball(x, y, 5, 'ffffff')) for x, y in ((80, 240), (170, 240), (260, 240), (350, 240), (500, 290), (620, 290), (700, 240))]
    c.rect(w*.5, 0, w, 104, RED); c.text('Minik yalnız', w - 100, 60, 28, 'ffffff', True, 1.); c.text('No boarding here', w - 100, 20, 24, 'f6d2d4', align=1.); c.ball(w - 48, 52, 30, 'ffffff'); arrow(c, w - 48, 52, 18, 0, RED, 7); put('screen', c)
    c = board('sos', 'a51f35'); w, h = c.w, c.h; c.text('SOS', w/2, h - 70, 48, 'ffffff', True, .5); [(c.ball(40 + i*60, h - 130, 24, 'ffffff'), c.rect(34 + i*60, h - 142, 46 + i*60, h - 118, 'a51f35')) for i in range(3)]; c.text('Kömək / Help', w/2, h - 200, 20, 'ffffff', True, .5); c.text('Təcili hallarda', w/2, h - 236, 16, 'f0c8cc', align=.5); c.text('düyməni basın', w/2, h - 260, 16, 'f0c8cc', align=.5); put('sos', c)
    c = board('info', '1c62c4'); w, h = c.w, c.h; c.rect(30, 90, w - 30, h - 30, 'f4f7fb', 8); c.rect(70, 110, 92, 190, '1c62c4'); c.ball(81, 208, 14, '1c62c4'); c.rect(118, 110, 140, 190, '1c62c4'); c.ball(129, 208, 14, '1c62c4'); c.text('LİFT', w/2, 40, 32, 'ffffff', True, .5); put('info', c)
    c = board('exit', 'f7f7f5'); w, h = c.w, c.h; c.rect(0, h - 84, w, h, 'f2c91e'); c.ball(52, h - 42, 28, '2b2d30'); arrow(c, 52, h - 42, 17, pi/2, 'ffffff', 7); c.text('Şəhərə çıxış', 100, h - 57, 38, '2c2f33', True); c.text('Exit to the city', 440, h - 55, 30, '8a7a2e')
    for i, (a, b) in enumerate((('İstiqlaliyyət küçəsi', 'Istiglaliyyat street'), ('Şeyx Şamil küçəsi', 'Sheikh Shamil street'), ('İçərişəhər', 'Old City'), ('Dövlət Filarmoniyası', 'State Philharmonic'), ('İqtisad Universiteti', 'University of Economics'))): c.text(a, 40, h - 126 - i*38, 23, '3b3f45'); c.text(b, 430, h - 126 - i*38, 21, '8d9198')
    put('exit', c); c = board('beam', 'd9d5c9'); w, h = c.w, c.h; c.text('BAKI METROPOLİTENİ', 60, 46, 27, '55585a', True); c.ball(w/2, h/2, 46, 'f4f4f2'); [c.line([(w/2 - 30 + i*20, 48), (w/2 - 20 + i*20, 78), (w/2 - 10 + i*20, 48)], 8, q) for i, q in enumerate(('d1342a', 'e8b11c', '3a57a8'))]; c.text('“İÇƏRİŞƏHƏR” STANSİYASI', w - 60, 46, 27, '55585a', True, 1.); put('beam', c)
    c = board('guard', 'f2f3f3'); c.text('Nəzarətçi', c.w/2, 28, 40, '3a4048', True, .5); put('guard', c); c = board('reader', '1f2124', .15); c.rect(12, 14, c.w - 12, c.h - 12, '3a2a2c', 6); c.rect(22, 40, c.w - 22, c.h - 22, 'c96a6a', 4); c.rect(30, 22, c.w - 30, 30, '7b7f84'); put('reader', c)
    c = board('rules', 'f6f6f4'); w, h = c.w, c.h; [c.rect(20, h - 24 - i*13, w - 20 - (i % 2)*30, h - 18 - i*13, '4a4d50') for i in range(3)]
    for j in range(3):
        for i in range(3): x, y = 38 + i*62, h - 108 - j*66; c.ball(x, y, 25, '26282b' if j == 0 else 'd23a30'); c.ball(x, y, 19, 'f6f6f4'); c.ball(x, y + 8, 5, '26282b'); c.rect(x - 4, y - 14, x + 4, y + 3, '26282b')
    put('rules', c); c = board('plans', 'eef2f0'); w, h = c.w, c.h; r = np.random.default_rng(21); c.rect(0, h - 50, w, h, BLUE); c.text('Stansiyanın ətrafı', 20, h - 36, 24, 'ffffff', True); [c.rect(x, y, x + r.uniform(26, 80), y + r.uniform(20, 54), mix('d9cfb8', 'c9d6c0', r.random())) for x, y in r.uniform(0, 1, (54, 2))*[w - 80, h - 110]]; c.line([(0, 80), (w, 150)], 16, 'ffffff'); c.line([(200, 0), (260, h - 50)], 14, 'ffffff'); c.poly([(270, 120), (330, 130), (296, 176)], '7fb3c4'); c.ball(276, 110, 18, RED); c.text('M', 276, 102, 18, 'ffffff', True, .5); put('plans', c)
    put('emblem', Canvas(530, 370, 'e6ecec')); c = board('seal', 'f2f3f3'); c.ball(100, 100, 92, '6b7074'); c.ball(100, 100, 86, 'f2f3f3'); [c.line([(58 + i*26, 84), (71 + i*26, 124), (84 + i*26, 84)], 10, q) for i, q in enumerate(('d1342a', 'e8b11c', '3a57a8'))]; put('seal', c); c = board('line', RED); [(c.ball(36 + i*196, 30, 17, 'f6f6f2'), c.text(t, 60 + i*196, 21, 20, 'ffffff', True)) for i, t in enumerate(('İçərişəhər', 'Sahil', '28 May', 'Gənclik', 'N. Nərimanov', 'Ulduz'))]; put('line', c)
    put('white', Canvas(20, 20, 'f4f4f2')); E = np.zeros((N, N, 3))
    for k, f in (('screen', .85), ('exit', .3), ('reader', .5), ('info', .5), ('sos', .25)): a = AT[k]; E[a[1]:a[3], a[0]:a[2]] = s.c[a[1]:a[3], a[0]:a[2]]*f
    return s.c, orm(np.ones((N, N)), np.clip(s.r, .1, 1), 0.), None, E


def use():
    """Puts these pictures in the place of those of Metro.glb, for this file only."""
    core.LOOK = {k: v for k, v in core.LOOK.items() if not k.startswith('Mosaic')}; core.LOOK.update({'Split': ('icher_split', 1, 1, None, 1.), 'Bronze': ('icher_bronze', 1, 1, None, 1.)}); core.shapes.TILE.update({'Split': 1., 'Bronze': 1.}); core.ART.update({'icher_split': split, 'icher_bronze': bronze, 'metal': steel.sheets, 'granite': steel.speckles, 'print': sheet}); core.shapes.PLAIN['Print'] = uv('white')
