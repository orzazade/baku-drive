"""The lit pictures of 28 Mall: big screens, shop windows, the panes over them, the cafe on the terrace, the white boards of the towers. All drawn here; every name is invented, no real brand.
The picture is 2048 x 2048, cells are pixels from its lower left corner (x0, y0, x1, y1)."""
import numpy as np

LOWER = [(341*(i % 6), 512*(1 - i//6), 341*(i % 6) + 341, 512*(1 - i//6) + 512) for i in range(12)]          # shop windows, 4.3 x 6.7 m; the last four are open shops with goods
SCREEN = [(379*i, 1024, 379*i + 379, 2048) for i in range(3)]          # big screens, 4.3 x 11.7 m
UPPER = [(1240 + 404*(i % 2), 1260 + 394*(1 - i//2), 1644 + 404*(i % 2), 1654 + 394*(1 - i//2)) for i in range(4)]          # pairs of panes over the windows, 4.3 x 3.7 m
BOARD, LAMP, CAFE = (1140, 1024, 1236, 2048), (1140, 1500, 1236, 1520), (1240, 1024, 2048, 1260)
W, K, CREAM = (1., 1., 1.), (.06, .06, .08), (.98, .94, .86)


def uv(cell, a0=0., a1=1., b0=0., b1=1., edge=2):
    """Corners of a piece of a cell, low left first, against the clock."""
    x0, y0, x1, y1 = cell; x0, y0, x1, y1 = x0 + edge, y0 + edge, x1 - edge, y1 - edge; X = lambda t: (x0 + (x1 - x0)*t)/2048; Y = lambda t: (y0 + (y1 - y0)*t)/2048; return [(X(a0), Y(b0)), (X(a1), Y(b0)), (X(a1), Y(b1)), (X(a0), Y(b1))]


def draw(save):
    from printed import Page
    P = Page(2048, 2048, (.1, .1, .1)); r = np.random.default_rng(2812)

    class Cell:
        """Draws into one cell, in shares of its width and height; what is round stays round."""
        def __init__(s, c): s.c = c; s.w, s.h = c[2] - c[0], c[3] - c[1]
        def x(s, u): return s.c[0] + u*s.w
        def y(s, v): return s.c[1] + v*s.h
        def rect(s, a, b, c, d, col, much=1.): P.rect(max(s.x(a), s.c[0]), max(s.y(b), s.c[1]), min(s.x(c), s.c[2]), min(s.y(d), s.c[3]), col, much)
        def fade(s, lo, hi, b=0., d=1.): P.fade(s.c[0], s.y(b), s.c[2], s.y(d), lo, hi)
        def disc(s, u, v, q, col, ry=None, turn=0., much=1.): P.disc(s.x(u), s.y(v), q*s.w, col, None if ry is None else ry*s.w, turn, much)
        def ring(s, u, v, q, wide, col): P.ring(s.x(u), s.y(v), q*s.w, wide*s.w, col)
        def poly(s, pts, col, much=1.): P.poly([(s.x(u), s.y(v)) for u, v in pts], col, much)
        def line(s, pts, wide, col): P.line([(s.x(u), s.y(v)) for u, v in pts], wide*s.w, col)
        def text(s, t, v, size, col, u=.5, widest=.86, fat=0., side='middle'): P.text(t, s.x(u), s.y(v), size*s.w, col, side, widest*s.w, fat)
        def lamps(s, n=6):
            s.rect(0, .972, 1, 1, (.90, .93, .92))
            for i in range(n): s.disc((i + .5)/n, .972, .022, W)

    def tree(c, u, v, k, leaf, trunk):
        c.line([(u, v), (u, v + .30*k)], .035*k, trunk); [c.line([(u, v + .16*k), (u + d*k, v + .34*k)], .020*k, trunk) for d in (-.20, -.1, .1, .20)]
        for i in range(44): t, q = r.uniform(0, 6.28), np.sqrt(r.random()); c.disc(u + .33*k*q*np.cos(t), v + .40*k + .33*k*q*np.sin(t)*c.w/c.h, .050*k*r.uniform(.6, 1.2), np.clip(np.array(leaf)*r.uniform(.75, 1.3), 0, 1))
    def balloon(c, u, v, q, col): c.line([(u, v), (u + .04, v - .36)], .006, (.4, .4, .4)); c.disc(u, v, q, col, q*1.18); c.disc(u - q*.35, v + q*.45*c.w/c.h, q*.18, W, q*.28, .5, .7); c.poly([(u - .025, v - q*1.30*c.w/c.h), (u + .025, v - q*1.30*c.w/c.h), (u, v - q*1.1*c.w/c.h)], col)
    def plate(c, u, v, q, rim, mid): c.disc(u, v, q, rim); [c.disc(u + q*.80*np.cos(t), v + q*.80*np.sin(t)*c.w/c.h, q*.11, [(.90, .25, .20), (.98, .75, .20), (.20, .55, .75), W][i % 4]) for i, t in enumerate(np.linspace(0, 6.28, 17)[:-1])]; c.disc(u, v, q*.64, mid); c.ring(u, v, q*.64, .008, rim)
    def shoe(c, u, v, k, col, sole=W): f = lambda q: [(u + a*k, v + b*k*c.w/c.h) for a, b in q]; c.poly(f([(-.5, 0), (.5, 0), (.52, .08), (-.5, .08)]), sole); c.poly(f([(-.5, .08), (.52, .08), (.50, .17), (.34, .24), (.12, .30), (-.02, .46), (-.16, .50), (-.22, .42), (-.40, .42), (-.50, .48)]), col); [c.line(f([(.02 + .07*i, .42 - .055*i), (.10 + .07*i, .33 - .05*i)]), .018*k, sole) for i in range(4)]
    def watch(c, u, v, q, face, col): c.rect(u - q*.45, v - q*2.1*c.w/c.h, u + q*.45, v + q*2.1*c.w/c.h, tuple(np.array(col)*.55)); c.disc(u, v, q*1.12, col); c.disc(u, v, q*.92, face); [c.line([(u + q*.72*np.cos(t), v + q*.72*np.sin(t)*c.w/c.h), (u + q*.86*np.cos(t), v + q*.86*np.sin(t)*c.w/c.h)], .012, col) for t in np.linspace(0, 6.28, 13)[:-1]]; c.line([(u, v), (u + q*.45, v + q*.30*c.w/c.h)], .020, col); c.line([(u, v), (u - q*.20, v + q*.68*c.w/c.h)], .013, col)
    def person(c, u, v, k, coat, skin=(.86, .70, .58), hair=(.16, .10, .08), legs=(.12, .12, .18), dress=False):
        """A figure as in a fashion poster, flat: k is its height in shares of the cell."""
        q = k*c.h/c.w; f = lambda pts: [(u + a*q, v + b*k) for a, b in pts]; c.poly(f([(-.075, 0), (-.02, 0), (0, .46), (.02, 0), (.075, 0), (.085, .5), (-.085, .5)]), skin if dress else legs); c.poly(f([(-.16, .24), (.16, .24), (.075, .60), (.11, .80), (-.11, .80), (-.075, .60)] if dress else [(-.10, .42), (.10, .42), (.125, .80), (-.125, .80)]), coat); [c.line(f([(s*.115, .78), (s*.185, .60), (s*.10, .50)]), .05*q, coat) for s in (-1, 1)]; c.rect(u - .025*q, v + .78*k, u + .025*q, v + .86*k, skin); c.disc(u, v + .915*k, .068*q, hair); c.disc(u + .008*q, v + .905*k, .052*q, skin, .062*q)

    C = [Cell(c) for c in LOWER]
    c = C[0]; c.fade((.98, .55, .70), (.80, .22, .52)); [balloon(c, *b) for b in ((.24, .62, .13, (.98, .82, .20)), (.72, .70, .15, (.25, .65, .88)), (.50, .50, .12, W))]; c.rect(0, 0, 1, .20, W); c.text('TUMURCUQ', .085, .17, (.80, .22, .52), fat=1.); c.text('oyuncaqlar', .025, .10, (.35, .35, .4)); c.text('GƏL OYNAYAQ!', .86, .13, W, fat=1.); c.lamps()
    c = C[1]; c.fade((.93, .97, .80), (.70, .90, .62)); tree(c, .5, .24, 1.05, (.28, .58, .16), (.36, .26, .14)); c.rect(0, 0, 1, .17, (.55, .74, .10)); c.text('YAŞIL ÇARŞI', .065, .15, W, fat=1.); [(c.disc(u, .86, .10, W), c.disc(u + .11, .85, .085, W), c.disc(u - .11, .85, .085, W)) for u in (.27, .74)]; c.text('təzə', .845, .085, (.2, .5, .5), .27); c.text('hər gün', .845, .085, (.2, .5, .5), .74); c.lamps()
    c = C[2]; c.fade((.16, .30, .16), (.10, .20, .12)); [plate(c, *b) for b in ((.32, .58, .25, (.96, .95, .90), (.99, .99, .97)), (.74, .40, .24, (.20, .55, .62), (.98, .95, .86)), (.70, .78, .20, (.86, .30, .20), (.99, .96, .9)), (.27, .28, .19, (.97, .80, .25), W))]; c.rect(0, 0, 1, .12, W); c.text('SÜFRƏ EVİ', .04, .14, (.12, .28, .16), fat=1.); c.lamps()
    c = C[3]; c.fade((.93, .90, .86), (.76, .80, .84)); person(c, .34, .10, .74, (.72, .16, .16), dress=True, hair=(.30, .16, .08)); person(c, .68, .10, .78, (.16, .20, .34)); c.rect(0, 0, 1, .10, K); c.text('ŞƏLALƏ', .025, .14, W, fat=1.); c.text('YAZ', .895, .13, K, .82, .3); c.lamps()
    c = C[4]; c.fade((1., .62, .12), (.96, .34, .08)); shoe(c, .50, .42, .86, (.12, .30, .66)); shoe(c, .50, .20, .62, (.95, .95, .95), (.12, .30, .66)); c.text('ADDIM', .78, .26, W, fat=2.); c.text('idman ayaqqabısı', .72, .09, W); c.text('-30%', .06, .20, W, fat=1.5); c.lamps()
    c = C[5]; c.fade((.05, .06, .09), (.15, .17, .22)); watch(c, .50, .52, .27, (.93, .92, .88), (.80, .64, .32)); c.text('DƏQİQƏ', .86, .15, (.88, .74, .42), fat=.7); c.text('saatlar', .08, .10, (.88, .74, .42)); c.lamps()
    c = C[6]; c.fade((.10, .46, .30), (.16, .66, .40)); c.rect(.30, .22, .72, .72, K); c.rect(.325, .25, .695, .70, (.65, .88, .98)); [c.rect(.37 + .11*(i % 3), .60 - .085*(i//3), .44 + .11*(i % 3), .645 - .085*(i//3), [(.95, .4, .3), (.98, .8, .2), (.3, .5, .9), (.3, .8, .5), W, (.7, .4, .8)][i % 6]) for i in range(12)]; c.text('SƏDA', .82, .24, W, fat=2.); c.text('telefon və texnika', .77, .085, W); c.text('12 ay  0%', .09, .14, (1., .9, .3), fat=1.); c.lamps()
    c = C[7]; c.fade((.95, .88, .92), (.82, .66, .84)); [(c.rect(u - .09*k, .24, u + .09*k, .24 + .28*k, col, .85), c.rect(u - .035*k, .24 + .28*k, u + .035*k, .24 + .36*k, (.82, .70, .40)), c.rect(u - .055*k, .30, u + .055*k, .30 + .06*k, W)) for u, k, col in ((.28, 1.0, (.85, .45, .60)), (.54, 1.3, (.62, .42, .75)), (.80, .85, (.95, .70, .45)))]; [c.disc(r.random(), r.uniform(.62, .80), .035, (.96, .60, .72), .018, r.uniform(0, 3)) for _ in range(26)]; c.text('LƏÇƏK', .85, .19, (.42, .22, .48), fat=1.); c.text('ətir və kosmetika', .10, .09, (.42, .22, .48)); c.lamps()
    # open shops: back wall, lit shelves, goods, people or dummies before them
    for k, (name, back, floor, sign) in enumerate((('KİTAB', (.86, .76, .60), (.50, .36, .24), (.55, .16, .14)), ('GEYİM', (.90, .89, .86), (.62, .58, .54), (.10, .10, .12)), ('ŞİRNİYYAT', (.98, .86, .74), (.66, .46, .34), (.70, .24, .36)), ('EV ÜÇÜN', (.84, .88, .88), (.52, .50, .46), (.10, .36, .42)))):
        c = C[8 + k]; c.fade(tuple(np.array(floor)*.8), floor, 0, .20); c.fade(back, tuple(np.minimum(np.array(back)*1.12, 1)), .20, .80); c.rect(0, .80, 1, 1, sign); c.text(name, .855, .19, W, fat=1.); [c.disc(u, .79, .05, W, .015) for u in (.2, .5, .8)]
        for j in range(5):
            y = .26 + .105*j; c.rect(.05, y - .012, .95, y, tuple(np.array(floor)*.7)); x = .07
            while x < .91:
                w = r.uniform(.018, .04) if k == 0 else r.uniform(.05, .10); h = r.uniform(.05, .085); col = np.clip(np.array([(.75, .25, .2), (.2, .4, .6), (.9, .75, .3), (.3, .55, .35), (.9, .9, .85), (.5, .3, .5)][r.integers(0, 6)])*r.uniform(.8, 1.2), 0, 1)
                if k == 2 and j < 3: c.disc(x + w/2, y + .022, w*.48, col, .03)
                else: c.rect(x, y, min(x + w, .94), y + h, col)
                x += w + r.uniform(.004, .03)
        if k == 1: [person(c, u, .06, .50, col, (.93, .90, .87), (.93, .90, .87), lg, d) for u, col, lg, d in ((.22, (.20, .34, .50), (.2, .2, .22), False), (.52, (.80, .30, .24), K, True), (.80, (.86, .72, .40), (.25, .22, .2), False))]
        else: person(c, .36, .03, .46, W); c.rect(.10, .04, .62, .19, tuple(np.array(sign)*.85)); c.rect(.08, .185, .64, .205, W); person(c, .80, .05, .46, [(.25, .3, .4), 0, (.85, .85, .88), (.6, .25, .2)][k])
    # big screens
    c = Cell(SCREEN[0]); c.fade((.95, .16, .42), (.86, .05, .30)); c.disc(.5, .46, .33, (.98, .80, .25)); person(c, .5, .16, .56, (.16, .62, .70), dress=True, hair=(.35, .12, .06)); c.text('NARDAN', .87, .20, W, fat=2.); c.text('yay geldi!'.replace('geldi', 'gəldi'), .82, .11, W); c.text('28', .04, .20, W, fat=2.); [c.disc(r.random(), r.uniform(.70, .80), .02, W) for _ in range(12)]
    c = Cell(SCREEN[1]); c.fade((.04, .08, .24), (.16, .30, .62)); c.disc(.70, .74, .13, (.98, .95, .80)); [c.poly([(u, .20), (u + w, .20), (u + w, .20 + h), (u + w/2, .20 + h + .04), (u, .20 + h)], tuple(np.array((.05, .07, .16))*q)) for u, w, h, q in ((0, .2, .24, 1.6), (.18, .16, .34, 1.2), (.32, .22, .20, 1.8), (.52, .14, .40, 1.3), (.64, .2, .26, 1.7), (.82, .2, .33, 1.2))]; [c.rect(u, v, u + .02, v + .008, (1., .85, .45)) for u, v in zip(r.uniform(.02, .96, 90), r.uniform(.21, .42, 90))]; c.text('GECƏ', .635, .24, W, fat=1.5); c.text('ŞƏHƏRİ', .545, .24, W, fat=1.5); c.rect(0, 0, 1, .19, (.90, .20, .12)); c.text('KİNO', .10, .20, W, fat=1.5); c.text('hər axşam 20:00', .045, .10, W)
    c = Cell(SCREEN[2]); c.fade((.10, .60, .72), (.60, .88, .92)); [c.disc(u, v, q, W, much=.35) for u, v, q in zip(r.random(16), r.uniform(.25, .8, 16), r.uniform(.03, .09, 16))]; c.poly([(.30, .20), (.70, .20), (.78, .62), (.22, .62)], (.98, .97, .92)); c.poly([(.312, .22), (.688, .22), (.752, .55), (.248, .55)], (.96, .52, .12)); c.disc(.5, .55, .252, (.99, .66, .22), .05); c.line([(.52, .54), (.66, .74)], .035, (.90, .20, .20)); c.disc(.80, .62, .13, (.99, .78, .15)); c.disc(.80, .62, .105, (.99, .60, .10)); c.text('SƏRİN', .885, .24, W, fat=2.); c.text('SƏHƏR', .80, .20, W, fat=1.); c.text('3-cü mərtəbə', .07, .13, W, fat=.5)
    # panes over the windows: a pair is one picture, its middle hides behind the pier
    c = Cell(UPPER[0]); c.fade((.80, .10, .12), (.92, .16, .16)); [(c.text(t, .62, .13, W, u, .40, 1.2), c.text(q, .50, .07, W, u, .38)) for u, t, q in ((.23, 'KİTAB', 'dəftər'), (.77, 'OYUN', 'hədiyyə'))]; [c.rect(u - .13 + .05*i, .14, u - .095 + .05*i, .14 + h, col) for u in (.23, .77) for i, (h, col) in enumerate(((.22, W), (.27, (.98, .80, .25)), (.20, (.2, .3, .5)), (.25, W), (.23, (.35, .65, .5)), (.18, (.98, .80, .25))))]; c.lamps(8)
    c = Cell(UPPER[1]); c.fade((.70, .84, .10), (.12, .22, .14)); [tree(c, u, .30, .52, (.60, .80, .15), (.7, .85, .3)) for u in (.24, .76)]; [c.text('YAŞIL', .12, .11, (.1, .25, .1), u, .4, .7) for u in (.24, .76)]; c.lamps(8)
    c = Cell(UPPER[2]); c.fade((.88, .86, .82), (.70, .74, .78)); person(c, .24, .02, .90, (.20, .22, .26), hair=(.12, .08, .06)); person(c, .76, .02, .88, (.82, .62, .30), dress=True); c.lamps(8)
    c = Cell(UPPER[3]); c.fade((.20, .48, .70), (.55, .80, .90)); [(c.text('BULUD', .54, .12, W, u, .40, 1.2), c.text(q, .43, .07, W, u, .40)) for u, q in ((.23, 'uşaq geyimi'), (.77, 'beşik  araba'))]; [(c.disc(u, v, .09, W), c.disc(u + .08, v - .01, .07, W), c.disc(u - .08, v - .01, .07, W)) for u, v in ((.22, .22), (.76, .24), (.24, .82), (.74, .80))]; c.lamps(8)
    # the boards of the towers: pale, brightest at the head and the foot
    x0, y0, x1, y1 = BOARD; P.fade(x0 - 1, y0, x1 + 4, y1, (.80, .90, .95), (.80, .90, .95)); P.fade(x0, y0, x1, y0 + 170, (1., 1., 1.), (.80, .90, .95)); P.fade(x0, y1 - 170, x1, y1, (.80, .90, .95), (1., 1., 1.))
    # the cafe behind the glass of the terrace
    c = Cell(CAFE); c.fade((.42, .30, .22), (.95, .90, .82), 0, .30); c.fade((.93, .89, .82), (.80, .80, .80), .30, .86); c.fade((.62, .62, .63), (.72, .72, .74), .86, 1.); [c.rect(u, .1, u + .022, .9, (.55, .56, .58)) for u in (.13, .38, .63, .88)]; [(c.rect(u, .48, u + .052, .68, (.30, .26, .22)), c.rect(u + .003, .495, u + .049, .665, col)) for u, col in ((.05, (.52, .56, .46)), (.27, (.66, .50, .42)), (.52, (.48, .54, .60)), (.78, (.74, .66, .48)))]
    for i in range(17): u = (i + .5)/17 + r.uniform(-.012, .012); c.line([(u, 1), (u, .80)], .0012, K); c.disc(u, .78, .008, (1., .95, .75), .010)
    for i in range(13): u = (i + .4)/13; c.rect(u - .020, .20, u + .020, .225, (.36, .20, .12)); c.rect(u - .002, .02, u + .002, .20, K); [(c.rect(u + s*.026 - .008, .06, u + s*.026 + .008, .34, col), c.disc(u + s*.026, .38, .0072, (.80, .64, .52))) for s, col in ((-1, np.clip(r.uniform(.1, .8, 3), 0, 1)), (1, np.clip(r.uniform(.1, .8, 3), 0, 1))) if r.random() < .75]
    a = P.done(); save('lit_color', a*.86 + .14*(a@np.array([.3, .59, .11]))[..., None], 91)          # printed paper is never as loud as a screen
    save('lit_orm', np.stack([np.ones((64, 64)), np.full((64, 64), .16), np.zeros((64, 64))], 2), 90)
