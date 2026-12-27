"""One sheet with everything printed or lit: the tall mosaic, the map of the lines, signs, screens, pictures in frames. All drawn here; the advertised things do not exist."""
import numpy as np
from math import cos, sin, tau, pi
import core, scenes, mosaic
from pictures import orm
from draw import Canvas, hexa

N = 2048
# name -> x0, y0, x1, y1 in pixels, y up
AT = {'poet': (0, 0, 820, 1254), 'map': (830, 1650, 2042, 2042), 'exit': (830, 1530, 1430, 1640), 'station': (1440, 1530, 2042, 1640), 'screen': (830, 1180, 1430, 1518), 'clock': (1440, 1400, 2042, 1518), 'ad1': (830, 870, 1430, 1170), 'ad2': (1440, 1090, 2042, 1390), 'ad3': (1440, 780, 2042, 1080), 'machine': (830, 440, 1130, 860), 'nostep': (1140, 740, 1260, 860), 'arrow': (1270, 740, 1390, 860), 'cross': (1140, 610, 1260, 730), 'cash': (1270, 610, 1430, 730), 'trains': (1440, 660, 2042, 770), 'ad4': (0, 1270, 420, 1870), 'ad5': (430, 1270, 820, 1870), 'sos': (1140, 440, 1260, 600), 'staff': (1270, 530, 1430, 600), 'plan': (1440, 440, 1840, 650), 'white': (1860, 450, 1880, 470), 'black': (1890, 450, 1910, 470)}
uv = lambda k: tuple(q/N for q in AT[k])
RED, GREEN, PURPLE, BLUE, NIGHT = 'c8302c', '2f8f4e', '7d3f8f', '1f5fa8', '0d1420'
# the lines as they run in 2026: names from metro-list/stations.json
LINE1 = ['İçərişəhər', 'Sahil', '28 May', 'Gənclik', 'Nəriman Nərimanov', 'Bakmil', 'Ulduz', 'Koroğlu', 'Qara Qarayev', 'Neftçilər', 'Xalqlar Dostluğu', 'Əhmədli', 'Həzi Aslanov']
LINE2 = ['Şah İsmayıl Xətai', 'Cəfər Cabbarlı', 'Nizami', 'Elmlər Akademiyası', 'İnşaatçılar', '20 Yanvar', 'Memar Əcəmi', 'Nəsimi', 'Azadlıq prospekti', 'Dərnəgül']
LINE3 = ['Xocəsən', 'Avtovağzal', 'Memar Əcəmi-2', '8 Noyabr']


def board(k, ground): a = AT[k]; return Canvas(a[2] - a[0], a[3] - a[1], ground)


def line_map():
    c = board('map', 'f7f7f4'); w, h = c.w, c.h; c.rect(0, h - 44, w, h, BLUE); c.text('Metro xətlərinin sxemi', 24, h - 33, 21, 'ffffff', True)
    def line(P, col): c.line(P, 11, col)
    def stop(x, y, t, col, up, big=False): c.ball(x, y, 11 if big else 8, col); c.ball(x, y, 7 if big else 4.5, 'ffffff'); c.text(t, x, y + (17 if up else -30), 13, '22262c', align=.5, wide=118)
    x = np.linspace(70, w - 70, 13); y1 = 130; line([(x[0], y1), (x[-1], y1)], RED); [stop(q, y1, t, RED, i % 2 == 0, t == '28 May') for i, (q, t) in enumerate(zip(x, LINE1))]
    x2 = x[2] + (np.arange(10) - 1)*(w - 90 - x[2])/8; y2 = 225; line([(x[2], y1 + 38), (x[2], y2 - 34)], '9a9a96'); line([(x2[0], y2), (x2[-1], y2)], GREEN); [stop(q, y2, t, GREEN, i % 2 == 1, i in (1, 6)) for i, (q, t) in enumerate(zip(x2, LINE2))]
    y3 = 305; x3 = [x2[6] - 330, x2[6] - 165, x2[6], x2[6] + 190]; line([(x2[6], y2 + 14), (x2[6], y3)], '9a9a96'); line([(x3[0], y3), (x3[-1], y3)], PURPLE); [stop(q, y3, t, PURPLE, True, i == 2) for i, (q, t) in enumerate(zip(x3, LINE3))]
    for i, (n, col) in enumerate((('1', RED), ('2', GREEN), ('3', PURPLE))): c.ball(40 + i*62, 40, 15, col); c.text(n, 40 + i*62, 32, 17, 'ffffff', True, .5)
    c.text('sıxlıq saatları: 07:30 - 09:30, 17:30 - 19:30', 240, 33, 14, '4a5058'); return c


def arrow(c, x, y, r, a, col='ffffff', w=6): d = np.array([cos(a), sin(a)]); m = np.array([-d[1], d[0]]); p = np.array([x, y]); c.line([p - d*r, p + d*r], w, col); c.line([p + d*r - d*r*.55 + m*r*.55, p + d*r, p + d*r - d*r*.55 - m*r*.55], w, col)


def screen():
    c = board('screen', NIGHT); r = np.random.default_rng(4); w, h = c.w, c.h
    for i in range(60): a = r.uniform(0, w); c.line([(a, 0), (a + r.uniform(-90, 90), h)], r.uniform(1, 5), mix('16233a', '2a3f63', r.random()))
    c.rect(0, h - 52, w, h, '123c6e'); c.text('NİZAMİ', 20, h - 38, 23, 'ffffff', True); c.text('12:46', w - 20, h - 38, 23, 'ffd75a', True, 1.)
    for i, (t, m) in enumerate((('Dərnəgül', '2 dəq'), ('Şah İsmayıl Xətai', '3 dəq'), ('Dərnəgül', '8 dəq'))): y = h - 112 - i*58; c.rect(16, y - 12, w - 16, y + 34, '1c2c49', 6); arrow(c, 42, y + 11, 11, 0 if i != 1 else pi, '6fd08a', 4); c.text(t, 70, y + 1, 21, 'ffffff'); c.text(m, w - 32, y + 1, 21, 'ffd75a', align=1.)
    c.rect(0, 0, w, 30, '0a1a30'); c.text('Ağ xətti keçməyin. Qatar dayanana qədər gözləyin.', 14, 9, 14, 'b9cbe0'); return c


mix = lambda a, b, t: hexa(a)*(1 - t) + hexa(b)*t


def led(t, col='ff9a3c'):
    c = board('clock', '090908'); c.rect(0, 0, c.w, c.h, '0c0b0a'); G = {'0': '01110100011001110101110011000101110', '1': '00100011000010000100001000010001110', '2': '01110100010000100010001000100011111', '3': '11111000100010000010000011000101110', '4': '00010001100101010010111110001000010', '5': '11111100001111000001000011000101110', '6': '00110010001000011110100011000101110', '7': '11111000010001000100010000100001000', ':': '00000001000010000000001000010000000', ' ': '0'*35}
    x = 22.
    for ch in t:
        g = G[ch]
        for j in range(7):
            for i in range(5): on = g[j*5 + i] == '1'; c.ball(x + i*7.6, c.h - 28 - j*10.4, 3.4, col if on else '241d17')
        x += 43.5 if ch != ':' else 26
    return c


def poster(k, ground, seed, words, small, how):
    c = board(k, ground); r = np.random.default_rng(seed); w, h = c.w, c.h
    if how == 'tea': 
        for i in range(12): c.ball(w*.74, h*.45, h*(.62 - i*.045), mix(ground, 'f4c265', i/12))
        c.ball(w*.74, h*.17, w*.13, 'f3efe4', h*.05); G = lambda k, top: scenes.spline([(w*.74 + q*k*w, h*r) for q, r in ((-.045, .19), (-.068, .28), (-.052, .42), (-.040, .50), (-.058, .62), (-.066, top), (.066, top), (.058, .62), (.040, .50), (.052, .42), (.068, .28), (.045, .19))], 6); c.poly(G(1.12, .76), 'f6e6c8'); c.poly(G(1., .66), 'b23a12'); c.poly(G(.62, .62), 'd8621f'); c.ball(w*.90, h*.22, h*.07, 'e8d24a')
    if how == 'sea':
        for i in range(14): y = h*.62 - i*h*.05; X = np.linspace(0, w, 40); c.poly(np.concatenate([np.stack([X, y + 9*np.sin(X/w*tau*2 + i*.9)], 1), [(w, 0), (0, 0)]]), mix('8fd3d6', '12507a', i/14))
        c.ball(w*.80, h*.78, h*.12, 'fbe39a'); c.poly([(w*.55, h*.44), (w*.78, h*.44), (w*.74, h*.34), (w*.58, h*.34)], 'fbfbf6'); c.poly([(w*.66, h*.46), (w*.66, h*.88), (w*.76, h*.50)], 'fbfbf6')
    if how == 'books':
        for i in range(9): x = w*(.50 + i*.052); q = h*r.uniform(.45, .78); c.rect(x, h*.12, x + w*.046, q, ('b8413a', 'e0a93c', '2f7f86', 'efe4cc', '5a4a7a')[i % 5], 2); c.rect(x + 4, q*.8, x + w*.046 - 4, q*.8 + 5, 'ffffff')
    if how == 'city':
        for i in range(24): x = r.uniform(0, w); q = h*r.uniform(.12, .46); b = r.uniform(18, 46); c.rect(x, 0, x + b, q, mix('2a3350', '6a78a4', r.random())); [c.rect(x + 5 + 9*u, 8 + 14*v, x + 9 + 9*u, 15 + 14*v, 'ffe29a') for u in range(int(b/9) - 1) for v in range(int(q/14) - 1) if r.random() < .6]
        c.ball(w*.72, h*.72, w*.10, 'f7ecc4')
    if how == 'fruit':
        for i in range(9): x, y = w*(.2 + .3*(i % 3)) + r.normal(0, 6), h*(.16 + .13*(i//3)); [c.ball(x + 3*q, y + 4*q, w*.12*(1 - q*.2), mix('8f1f2a', 'e2665a', q/4)) for q in range(5)]; c.poly([(x - 10, y + w*.10), (x, y + w*.16), (x + 10, y + w*.10)], '7f2a2a')
    for i, t in enumerate(words): c.text(t, w*.06, h*(.80 - i*.16) if w > h else h*(.90 - i*.085), h*.095 if w > h else h*.05, 'ffffff', True, wide=w*.88 if w < h else w*.5)
    c.text(small, w*.06, h*.08 if w > h else h*.04, h*.042 if w > h else h*.018, 'ffffff', wide=w*.86 if w < h else w*.45); return c


def sheet():
    s = Canvas(N, N, '80807c', .4); put = lambda k, c: s.paste(c, AT[k][0], AT[k][1])
    normals = np.tile([.5, .5, 1.], (N, N, 1)); q = AT['poet']; k = (q[2] - q[0])/2.56; sc = scenes.Scene(2.56, (q[3] - q[1])/k, k, 'e8dfbc', 990); scenes.poet(sc); C, R, M = mosaic.stones(sc.c.c, 991, 4.6); s.c[q[1]:q[3], q[0]:q[2]] = C; s.r[q[1]:q[3], q[0]:q[2]] = R; normals[q[1]:q[3], q[0]:q[2]] = M
    put('map', line_map()); put('screen', screen()); put('clock', led('12:46:20 02:35'))
    c = board('exit', BLUE); arrow(c, 50, c.h/2, 26, pi/2); c.text('ŞƏHƏRƏ ÇIXIŞ', 100, 52, 36, 'ffffff', True, wide=470); c.text('Exit to the city', 102, 18, 19, 'cfe0f2'); put('exit', c)
    c = board('station', 'f4f4f1'); c.rect(0, 0, 18, c.h, GREEN); c.text('NİZAMİ', c.w/2 + 9, 34, 46, '1d2b3a', True, .5, 540); put('station', c)
    c = board('trains', BLUE); arrow(c, 46, c.h/2, 22, pi); c.text('Dərnəgül', 84, 42, 26, 'ffffff', True, wide=170); arrow(c, c.w - 46, c.h/2, 22, 0); c.text('Şah İsmayıl Xətai', c.w - 84, 42, 26, 'ffffff', True, 1., 250); put('trains', c)
    c = board('nostep', '9b9da0'); c.ball(60, 60, 56, 'b8262a'); c.ball(60, 60, 44, 'f6f6f4'); c.ball(60, 86, 7, '202020'); c.line([(60, 78), (60, 54), (50, 30)], 9, '202020'); c.line([(60, 54), (72, 32)], 8, '202020'); c.line([(46, 62), (60, 72), (74, 62)], 6, '202020'); c.line([(26, 94), (94, 26)], 10, 'b8262a'); put('nostep', c)
    for k, col in (('arrow', '39b54a'), ('cross', 'd8322c')): c = board(k, '101312'); arrow(c, 60, 60, 34, pi/2, col, 13) if k == 'arrow' else (c.line([(30, 30), (90, 90)], 13, col), c.line([(90, 30), (30, 90)], 13, col)); put(k, c)
    c = board('cash', BLUE); c.text('KASSA', 80, 46, 30, 'ffffff', True, .5); put('cash', c); c = board('staff', 'd9dbd8'); c.text('Xidməti giriş', 80, 38, 17, '2a2f36', True, .5); c.text('Staff only', 80, 14, 13, '5a6068', align=.5); put('staff', c)
    c = board('sos', 'c8242a'); c.text('SOS', 60, 100, 34, 'ffffff', True, .5); c.ball(60, 52, 22, 'f2f2ee'); c.ball(60, 52, 14, 'c8242a'); put('sos', c)
    c = board('machine', 'dfe3e6'); w, h = c.w, c.h; c.rect(0, h - 60, w, h, BLUE); c.text('Kart yüklə', w/2, h - 42, 24, 'ffffff', True, .5); c.rect(30, 190, w - 30, h - 80, '0e1626', 8); c.text('Dil seçin', w/2, h - 118, 17, 'ffffff', align=.5); [(c.rect(56, h - 170 - i*38, w - 56, h - 140 - i*38, ('2f7fd0', '3f9a5a', 'c98a2a')[i], 5), c.text(t, w/2, h - 162 - i*38, 14, 'ffffff', align=.5)) for i, t in enumerate(('Azərbaycan', 'English', 'Русский'))]; c.rect(40, 110, 130, 165, '2a2d32', 6); c.rect(52, 134, 118, 142, '0a0a0a'); c.rect(160, 100, 260, 170, '3a3e45', 6); [c.rect(172 + 28*i, 108 + 20*j, 192 + 28*i, 122 + 20*j, 'c9ced4', 2) for i in range(3) for j in range(3)]; c.rect(60, 30, 240, 80, '24272c', 8); put('machine', c)
    c = board('plan', 'eef1ee'); r = np.random.default_rng(9); [c.rect(x, y, x + r.uniform(20, 60), y + r.uniform(14, 36), 'd9cfb8') for x, y in r.uniform(0, 1, (40, 2))*[380, 190]]; c.line([(0, 70), (400, 110)], 12, 'ffffff'); c.line([(150, 0), (190, 210)], 10, 'ffffff'); c.line([(300, 0), (260, 210)], 8, 'ffffff'); c.ball(170, 88, 12, GREEN); c.text('M', 170, 82, 12, 'ffffff', True, .5); put('plan', c)
    put('ad1', poster('ad1', 'a8531f', 1, ('Dağ çayı', 'hər səhər'), 'Ləpə çay evi', 'tea')); put('ad2', poster('ad2', '3f9ac0', 2, ('Yay dənizdə', 'başlayır'), 'Mavi Yelkən gəzintiləri', 'sea')); put('ad3', poster('ad3', '33506a', 3, ('Oxu,', 'gedənə kimi'), 'Vərəq kitab evi', 'books')); put('ad4', poster('ad4', '1a2240', 4, ('Gecə', 'şəhəri'), 'Ulduzlu Teatr, yeni tamaşa', 'city')); put('ad5', poster('ad5', 'e0a53a', 5, ('Nar', 'bayramı'), 'Bağ Meyvə bazarı', 'fruit'))
    put('white', Canvas(20, 20, 'f4f4f2')); put('black', Canvas(20, 20, '101010')); E = np.zeros((N, N, 3))
    for k, f in (('screen', .9), ('clock', 1.), ('arrow', .9), ('cross', .9), ('sos', .35), ('exit', .45), ('trains', .45)): a = AT[k]; E[a[1]:a[3], a[0]:a[2]] = s.c[a[1]:a[3], a[0]:a[2]]*f
    return s.c, orm(np.ones((N, N)), np.clip(s.r, .1, 1), 0.), normals, E


core.ART['print'] = sheet
core.shapes.PLAIN['Print'] = uv('white')
